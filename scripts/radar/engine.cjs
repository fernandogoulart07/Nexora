'use strict';
// NEXORA radar engine: shared quote collection (every few minutes) and the hourly
// market/risk review. Runs on the backend scheduler (GitHub Actions), never in the
// browser. It writes DATA only (radar/*.json on the state branch), never code.
//
// Rules kept from risk-intelligence/policy.json and LIVE_RADAR.md:
// - observation key = network:contract:pool; never a symbol, never a silent pool swap;
// - missing/stale/invalid data is unknown, never zero, and never advances a peak or score;
// - approval is a separate decision from the score and needs every policy gate;
// - a gap in the policy (weight, threshold or mandatory check not defined) keeps the
//   token EM_OBSERVACAO and is reported, never filled with generic values.

const {createMarketFeed} = require('../../api/_market_data.cjs');

const ADDRESS = /^0x[0-9a-f]{40}$/i;
const POOL = /^0x(?:[0-9a-f]{40}|[0-9a-f]{64})$/i;
const DECISIONS = ['APROVADO', 'EM_OBSERVACAO', 'DESCARTADO'];
const finite = v => typeof v === 'number' && Number.isFinite(v);
const lc = s => String(s).toLowerCase();
const tokenKey = t => t.chain + ':' + lc(t.address);            // key used by /api/radar
const obsKey = t => tokenKey(t) + ':' + lc(t.pool);               // observation key
const hourOf = ms => new Date(ms).toISOString().slice(0, 13);      // "2026-12-17T15"
const dayOf = ms => new Date(ms).toISOString().slice(0, 10);

// ---------------------------------------------------------------- fetch with backoff
// DEX Screener /tokens/v1 is rate limited; 429, 5xx and timeouts are retried with
// exponential backoff. After the last try the error surfaces as provider_error.
function backoffFetcher(fetcher = (...a) => fetch(...a), {tries = 3, baseMs = 1500, sleep = ms => new Promise(r => setTimeout(r, ms))} = {}) {
  const wrapped = async (url, opts) => {
    let last;
    for (let i = 0; i < tries; i++) {
      try {
        // A fresh timeout per try: the caller's signal may already have expired.
        const r = await fetcher(url, {...(opts || {}), signal: AbortSignal.timeout(8000)});
        if (r.status !== 429 && r.status < 500) return r;
        last = r;
      } catch (e) { last = e; }
      if (i < tries - 1) await sleep(baseMs * 2 ** i);
    }
    if (last instanceof Error) throw last;
    return last;
  };
  wrapped.backoff = true;
  return wrapped;
}

// --------------------------------------------------------------------- collection
// One shared server-side read for the whole lot, batched by network (<=30 per call,
// done by createMarketFeed). Quotes are pinned to the exact pool of the lot.
async function collectQuotes(tokens, {fetcher, now = Date.now} = {}) {
  const active = tokens.filter(t => ADDRESS.test(t.address) && POOL.test(t.pool));
  const feed = createMarketFeed(active, fetcher && fetcher.backoff ? fetcher : backoffFetcher(fetcher), now);
  const res = await feed();
  const out = {}, status = {};
  for (const t of active) {
    const q = res.quotes[tokenKey(t)];
    const k = obsKey(t);
    status[k] = res.status[tokenKey(t)] || 'unavailable';
    // Defence in depth: chain, contract and pool must match exactly.
    if (q && q.chain === t.chain && lc(q.address) === lc(t.address) && q.pairAddress && lc(q.pairAddress) === lc(t.pool) && finite(q.priceUsd) && q.priceUsd > 0) {
      out[k] = q;
    } else if (q) {
      status[k] = 'off_pool';
    }
  }
  return {queriedAt: res.queriedAt, quotes: out, status};
}

function quoteRecord(q) {
  return {
    quotedAt: new Date(q.queriedAt).toISOString(), source: q.source || 'dexscreener', pool: q.pairAddress,
    priceUsd: q.priceUsd, liquidityUsd: q.liquidityUsd ?? null,
    marketCap: q.marketCap ?? null, fdv: q.fdv ?? null,   // labelled separately, never merged
    volume24h: q.volume24h ?? null, volume1h: q.volume1h ?? null,
    change1h: q.change1h ?? null, change6h: q.change6h ?? null, change24h: q.change24h ?? null,
    pairCreatedAt: q.pairCreatedAt ?? null,
    poolAgeDays: finite(q.pairCreatedAt) ? Math.max(0, (q.queriedAt - q.pairCreatedAt) / 864e5) : null,
  };
}

// Applies one collection to the quotes document (radar/quotes.json).
function applyCollection(prev, tokens, col, {trigger = 'schedule', keepRuns = 48} = {}) {
  const doc = prev && prev.version === 1 ? structuredClone(prev) : {version: 1, latest: {}, lastValid: {}, runs: []};
  const at = new Date(col.queriedAt).toISOString();
  let available = 0, unavailable = 0, errors = 0;
  for (const t of tokens) {
    const k = obsKey(t), q = col.quotes[k], st = col.status[k] || 'unavailable';
    if (q) { available++; doc.latest[k] = {status: 'available', ...quoteRecord(q)}; doc.lastValid[k] = doc.latest[k]; }
    else {
      if (st === 'provider_error') errors++; else unavailable++;
      // Keep the last valid quote, visibly dated, instead of a zero.
      doc.latest[k] = {status: st === 'provider_error' ? 'provider_error' : st === 'off_pool' ? 'off_pool' : 'no_quote', checkedAt: at};
    }
  }
  doc.collectedAt = at;
  doc.source = 'dexscreener /tokens/v1 (exact pool)';
  doc.runs = [...(doc.runs || []), {at, trigger, available, unavailable, errors}].slice(-keepRuns);
  return doc;
}

// ------------------------------------------------------------------ market score
// Generic: every weight, metric and bound comes from policy.market_score. The current
// policy defines none of them, so the score is null with a reported gap.
const METRICS = {
  liquidityUsd: q => q.liquidityUsd,
  valuationUsd: q => q.marketCap ?? q.fdv,
  volumeToLiquidity: q => finite(q.volume24h) && finite(q.liquidityUsd) && q.liquidityUsd > 0 ? q.volume24h / q.liquidityUsd : null,
  poolAgeDays: q => q.poolAgeDays,
  absChange24h: q => finite(q.change24h) ? Math.abs(q.change24h) : null,
  drawdownPct: (q, ctx) => ctx.drawdownPct,
  change6h: q => q.change6h,
  change24h: q => q.change24h,
};
function marketScore(q, ctx, policy) {
  const ms = policy && policy.market_score;
  if (!ms || !ms.weights || !ms.components) return {score: null, gap: 'POLICY_MARKET_SCORE_WEIGHTS_UNDEFINED'};
  let sum = 0, wsum = 0;
  for (const [name, w] of Object.entries(ms.weights)) {
    const c = ms.components[name];
    if (!c || !METRICS[c.metric] || !finite(c.lo) || !finite(c.hi) || c.lo === c.hi || !finite(w) || w < 0) return {score: null, gap: 'POLICY_COMPONENT_UNDEFINED:' + name};
    const v = METRICS[c.metric](q, ctx);
    if (!finite(v)) return {score: null, gap: 'MISSING_METRIC:' + c.metric};
    const x = Math.max(0, Math.min(1, (v - c.lo) / (c.hi - c.lo)));
    sum += w * x * 100; wsum += w;
  }
  if (!wsum) return {score: null, gap: 'POLICY_MARKET_SCORE_WEIGHTS_UNDEFINED'};
  return {score: Math.round(sum / wsum), gap: null, version: ms.version || null};
}

// ------------------------------------------------------------------- the decision
// security evidence (radar/security.json, optional): {"<obsKey>": {honeypotChecks:[{provider,
// passed, checkedAt, chain, pool}], sellImpactPct, independentBuyers, confirmedRug,
// confirmedHoneypot, refs:[]}}. Nothing in the repo produces it yet: approval stays closed.
function decideToken(t, ctx) {
  const {quote, prev, lot, policy, security, now} = ctx;
  const hour = hourOf(now);
  const th = policy.thresholds || {};
  const k = obsKey(t);
  const p = prev && prev.pool && lc(prev.pool) === lc(t.pool) ? prev : null;   // never mix pools
  const maxAge = (th.max_data_age_seconds || 120) * 1000;
  const fresh = !!quote && now - Date.parse(quote.quotedAt) <= maxAge;
  const peakPrev = p && finite(p.peakPrice) && p.peakPrice > 0 ? p.peakPrice : null;
  const peak = fresh ? Math.max(peakPrev || 0, quote.priceUsd) : peakPrev;
  const drawdownPct = fresh && peak ? Math.max(0, 100 * (1 - quote.priceUsd / peak)) : null;
  const sec = security && security[k] || null;
  const gaps = [];
  let decision = 'EM_OBSERVACAO', reason = 'UNDER_REVIEW';

  if (lot && lot.status === 'DESCARTADO') { decision = 'DESCARTADO'; reason = lot.reason || 'DISCARDED_IN_LOT'; }
  else if (p && p.excluded === true) { decision = 'DESCARTADO'; reason = p.reason || 'EXCLUDED_AT_REVIEW'; }
  else if (sec && (sec.confirmedRug === true || sec.confirmedHoneypot === true) && Array.isArray(sec.refs) && sec.refs.length) { decision = 'DESCARTADO'; reason = sec.confirmedRug ? 'RUG_CONFIRMED' : 'HONEYPOT_CONFIRMED'; }
  else if (drawdownPct !== null && drawdownPct >= (th.critical_drawdown_pct || 90) - 1e-9) { decision = 'DESCARTADO'; reason = 'PRICE_DROP_90_FROM_VALIDATED_PEAK'; }

  const ms = fresh ? marketScore(quote, {drawdownPct}, policy) : {score: null, gap: quote ? 'STALE_QUOTE' : 'NO_FRESH_EXACT_POOL_QUOTE'};
  if (decision !== 'DESCARTADO') {
    // Every gate below must pass; any missing evidence keeps the token in observation.
    if (!fresh) gaps.push(quote ? 'STALE_QUOTE' : 'NO_FRESH_EXACT_POOL_QUOTE');
    if (ms.gap && !gaps.includes(ms.gap)) gaps.push(ms.gap);
    if (fresh) {
      if (!finite(quote.liquidityUsd) || quote.liquidityUsd < (th.min_liquidity_usd ?? Infinity)) gaps.push('LOW_LIQUIDITY');
      const val = quote.marketCap ?? quote.fdv;
      if (!finite(val) || val <= 0 || !finite(th.min_liquidity_to_valuation_ratio)) gaps.push('VALUATION_UNKNOWN');
      else if (quote.liquidityUsd / val < th.min_liquidity_to_valuation_ratio) gaps.push('LIQUIDITY_TO_VALUATION_LOW');
      if (!finite(th.max_drawdown_pct) || drawdownPct === null || drawdownPct > th.max_drawdown_pct) gaps.push('DRAWDOWN_ABOVE_LIMIT');
    }
    const holds = (policy.honeypot_holds || []).some(h => h.chain_id === t.chain && lc(h.token_address) === lc(t.address) && h.verification !== 'cleared');
    if (holds) gaps.push('HONEYPOT_HOLD');
    const checks = (sec && Array.isArray(sec.honeypotChecks) ? sec.honeypotChecks : [])
      .filter(c => c && c.passed === true && c.chain === t.chain && lc(c.pool || '') === lc(t.pool) && now - Date.parse(c.checkedAt) <= 864e5);
    if (new Set(checks.map(c => c.provider)).size < 3) gaps.push('R02_HONEYPOT_THREE_CHECKS_REQUIRED');
    if (!sec || !finite(sec.sellImpactPct) || !finite(th.max_sell_impact_pct) || sec.sellImpactPct > th.max_sell_impact_pct) gaps.push('SELL_IMPACT_UNVERIFIED');
    if (!sec || !finite(sec.independentBuyers) || !finite(th.min_independent_buyers) || sec.independentBuyers < th.min_independent_buyers) gaps.push('INDEPENDENT_BUYERS_UNVERIFIED');
    if (!gaps.length) { decision = 'APROVADO'; reason = 'ALL_POLICY_GATES_PASSED'; }
    else reason = gaps[0];
  }
  const prevDecision = p ? (p.hour === hour ? (p.previous && p.previous.decision) || null : p.decision || null) : null;
  return {
    pool: lc(t.pool), symbol: t.symbol, decision, reason, gaps,
    marketScore: ms.score, scoreGap: ms.gap || null, scoreVersion: ms.version || null,
    peakPrice: peak || null, drawdownPct,
    quote: fresh ? quote : null, lastValidQuote: !fresh && quote ? quote : (p && p.lastValidQuote) || null,
    excluded: decision === 'DESCARTADO',
    revokedAt: prevDecision === 'APROVADO' && decision !== 'APROVADO' ? new Date(now).toISOString() : (p && p.revokedAt) || null,
    hour,
    // A same-hour rerun keeps the previous hour's reference instead of pointing at itself.
    previous: p ? (p.hour === hour ? p.previous || null : {decision: prevDecision, marketScore: p.marketScore ?? null, at: p.lastReviewAt || null}) : null,
  };
}

// ---------------------------------------------------------------- the hourly review
// Returns {state, history} for the hour. Idempotent: the same hour rewrites the same
// history keys; it never appends duplicates.
function review({tokens, wallets, lot, prevState, prevHistory, quotes, policy, security, now, policyVersion, trigger = 'schedule', collectionOk = true}) {
  const at = new Date(now).toISOString(), hour = hourOf(now);
  const state = {
    version: 1, reviewedAt: at, source: 'NEXORA radar engine (backend scheduler); security approval requires every policy gate',
    engine: {name: 'nexora-radar', policyVersion, trigger, hour, status: collectionOk ? 'ok' : 'degraded'},
    tokens: {}, wallets: {}, walletReviews: prevState && prevState.walletReviews || {},
    coverage: {}, decisions: {APROVADO: 0, EM_OBSERVACAO: 0, DESCARTADO: 0},
  };
  const history = prevHistory && prevHistory.version === 1 ? structuredClone(prevHistory) : {version: 1, day: dayOf(now), records: {}};
  let fresh = 0, stale = 0, none = 0;
  for (const t of tokens) {
    const k = obsKey(t), prev = prevState && prevState.tokens && prevState.tokens[tokenKey(t)];
    const qd = quotes && quotes.lastValid && quotes.lastValid[k] || null;
    const quote = qd && lc(qd.pool) === lc(t.pool) ? qd : null;
    const d = decideToken(t, {quote, prev, lot: lot && lot[k], policy, security, now});
    if (d.quote) fresh++; else if (quote) stale++; else none++;
    state.decisions[d.decision]++;
    state.tokens[tokenKey(t)] = {
      ...d, lastReviewAt: at, security: d.decision === 'APROVADO' ? 'VERIFIED' : 'UNVERIFIED',
      // Fields read by the current /api/radar (kept compatible):
      hourlyMarketPoints: d.marketScore, hourlyScoredAt: d.marketScore === null ? null : at, hourlyReviewedAt: at,
    };
    const hk = k + '@' + hour, old = history.records[hk];
    history.records[hk] = {
      key: k, hour, decision: d.decision, reason: d.reason, gaps: d.gaps, marketScore: d.marketScore, scoreGap: d.scoreGap,
      peakPrice: d.peakPrice, drawdownPct: d.drawdownPct, priceUsd: d.quote ? d.quote.priceUsd : null, quotedAt: d.quote ? d.quote.quotedAt : null,
      previous: d.previous, policyVersion, evidence: ['https://dexscreener.com/' + t.chain + '/' + lc(t.pool)],
      firstRecordedAt: old ? old.firstRecordedAt : at, recordedAt: at,
    };
  }
  for (const w of wallets) {
    state.wallets[w.chain + ':' + lc(w.address)] = w.excludedReason
      ? {status: 'DESCARTADO', reason: w.excludedReason, category: w.category || null, reviewedAt: at}
      : {status: 'EM_OBSERVACAO', category: w.category || null, reviewedAt: at};
  }
  const activeWallets = wallets.filter(w => !w.excludedReason).length;
  state.coverage = {tokens: tokens.length, freshQuotes: fresh, staleQuotes: stale, noQuote: none, wallets: activeWallets, walletsDiscarded: wallets.length - activeWallets};
  return {state, history};
}

module.exports = {backoffFetcher, collectQuotes, applyCollection, review, decideToken, marketScore, obsKey, tokenKey, hourOf, dayOf, DECISIONS};
