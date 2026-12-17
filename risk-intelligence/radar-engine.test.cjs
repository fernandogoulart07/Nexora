'use strict';
// Fixtures for the backend radar engine (scripts/radar/engine.cjs). No network.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');
const {execFileSync} = require('child_process');
const E = require('../scripts/radar/engine.cjs');

const A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40);
const POOL_A = '0x' + '1'.repeat(40), POOL_B = '0x' + '2'.repeat(40), POOL_X = '0x' + '9'.repeat(40);
const QUOTE = '0x' + 'c'.repeat(40);
const T0 = Date.parse('2026-12-17T15:00:30Z');
const policy = JSON.parse(fs.readFileSync(path.join(__dirname, 'policy.json'), 'utf8'));
// Fixture-only policy with market-score weights, to exercise the approval path.
// The real policy defines none, so in production the score stays null (reported gap).
const fixturePolicy = {...policy, version: 'fixture', market_score: {version: 'fixture-1',
  weights: {liquidity: 1, trend: 1},
  components: {liquidity: {metric: 'liquidityUsd', lo: 0, hi: 100000}, trend: {metric: 'change24h', lo: -50, hi: 50}}}};

const pair = (token, pool, price, extra = {}) => ({chainId: 'base', pairAddress: pool, baseToken: {address: token}, quoteToken: {address: QUOTE},
  priceUsd: String(price), liquidity: {usd: 50000}, marketCap: 400000, fdv: 500000, volume: {h24: 9000, h1: 300},
  priceChange: {h1: 1, h6: 2, h24: 5}, pairCreatedAt: T0 - 10 * 864e5, ...extra});
const res = (status, body) => ({ok: status >= 200 && status < 300, status, json: async () => body});
const quoteAt = (price, at, pool = POOL_A, extra = {}) => ({quotedAt: new Date(at).toISOString(), source: 'dexscreener', pool, priceUsd: price,
  liquidityUsd: 50000, marketCap: 400000, fdv: 500000, volume24h: 9000, change24h: 5, change6h: 2, poolAgeDays: 10, ...extra});
const fullSecurity = (pool = POOL_A, at = T0) => ({honeypotChecks: ['honeypot.is', 'goplus', 'quote-sim'].map(provider => ({provider, passed: true, chain: 'base', pool, checkedAt: new Date(at - 60e3).toISOString()})),
  sellImpactPct: 1.2, independentBuyers: 4, refs: ['fixture']});
const tA = {chain: 'base', address: A, pool: POOL_A, symbol: 'SAME'};
const tB = {chain: 'base', address: B, pool: POOL_B, symbol: 'SAME'};
const noSleep = {sleep: async () => {}};

test('same symbol on two contracts stays two observations, each on its own pool', async () => {
  const fetcher = async () => res(200, [pair(A, POOL_A, 1), pair(B, POOL_B, 7)]);
  const col = await E.collectQuotes([tA, tB], {fetcher, now: () => T0});
  assert.equal(col.quotes[E.obsKey(tA)].priceUsd, 1);
  assert.equal(col.quotes[E.obsKey(tB)].priceUsd, 7);
  assert.notEqual(E.obsKey(tA), E.obsKey(tB));
});

test('a quote from another pool is rejected, never a silent pool swap', async () => {
  const fetcher = async () => res(200, [pair(A, POOL_X, 3)]);
  const col = await E.collectQuotes([tA], {fetcher, now: () => T0});
  assert.equal(col.quotes[E.obsKey(tA)], undefined);
  const doc = E.applyCollection(null, [tA], col);
  assert.equal(doc.latest[E.obsKey(tA)].status, 'no_quote');
  assert.equal(doc.lastValid[E.obsKey(tA)], undefined);
});

test('empty answer and 429 never become a zero; the last valid quote stays dated', async () => {
  const ok = await E.collectQuotes([tA], {fetcher: async () => res(200, [pair(A, POOL_A, 2)]), now: () => T0});
  let doc = E.applyCollection(null, [tA], ok);
  const empty = await E.collectQuotes([tA], {fetcher: async () => res(200, []), now: () => T0 + 60e3});
  doc = E.applyCollection(doc, [tA], empty);
  assert.equal(doc.latest[E.obsKey(tA)].status, 'no_quote');
  assert.equal(doc.lastValid[E.obsKey(tA)].priceUsd, 2);
  let calls = 0;
  const limited = E.backoffFetcher(async () => { calls++; return res(429, {}); }, {tries: 3, ...noSleep});
  const col = await E.collectQuotes([tA], {fetcher: limited, now: () => T0 + 120e3});
  doc = E.applyCollection(doc, [tA], col);
  assert.equal(calls, 3, 'retried with backoff');
  assert.equal(doc.latest[E.obsKey(tA)].status, 'provider_error');
  assert.equal(doc.lastValid[E.obsKey(tA)].priceUsd, 2);
  assert.equal(doc.lastValid[E.obsKey(tA)].quotedAt, new Date(T0).toISOString());
  assert.deepEqual(doc.runs.map(r => r.errors), [0, 0, 1]);
});

test('429 then success recovers inside the same collection', async () => {
  let n = 0;
  const f = E.backoffFetcher(async () => (++n === 1 ? res(429, {}) : res(200, [pair(A, POOL_A, 5)])), noSleep);
  const col = await E.collectQuotes([tA], {fetcher: f, now: () => T0});
  assert.equal(col.quotes[E.obsKey(tA)].priceUsd, 5);
});

test('stale data advances neither the peak nor the score', () => {
  const prev = {pool: POOL_A, peakPrice: 1, decision: 'EM_OBSERVACAO'};
  const d = E.decideToken(tA, {quote: quoteAt(9, T0 - 10 * 60e3), prev, policy: fixturePolicy, security: {[E.obsKey(tA)]: fullSecurity()}, now: T0});
  assert.equal(d.peakPrice, 1);
  assert.equal(d.marketScore, null);
  assert.equal(d.decision, 'EM_OBSERVACAO');
  assert.equal(d.reason, 'STALE_QUOTE');
  assert.equal(d.lastValidQuote.priceUsd, 9);
});

test('a checkpoint from another pool is ignored (no peak mixing)', () => {
  const d = E.decideToken(tA, {quote: quoteAt(1, T0), prev: {pool: POOL_X, peakPrice: 100}, policy, now: T0});
  assert.equal(d.peakPrice, 1);
  assert.notEqual(d.decision, 'DESCARTADO');
});

test('a verified 90% drop from the validated peak in the same pool discards', () => {
  const d = E.decideToken(tA, {quote: quoteAt(0.1, T0), prev: {pool: POOL_A, peakPrice: 1}, policy, now: T0});
  assert.equal(d.decision, 'DESCARTADO');
  assert.equal(d.reason, 'PRICE_DROP_90_FROM_VALIDATED_PEAK');
  assert.ok(Math.abs(d.drawdownPct - 90) < 1e-9);
  const near = E.decideToken(tA, {quote: quoteAt(0.11, T0), prev: {pool: POOL_A, peakPrice: 1}, policy, now: T0});
  assert.notEqual(near.decision, 'DESCARTADO');
});

test('real policy: no market-score weights -> score null, gap reported, stays in observation', () => {
  const d = E.decideToken(tA, {quote: quoteAt(1, T0), prev: null, policy, security: {[E.obsKey(tA)]: fullSecurity()}, now: T0});
  assert.equal(d.marketScore, null);
  assert.equal(d.scoreGap, 'POLICY_MARKET_SCORE_WEIGHTS_UNDEFINED');
  assert.equal(d.decision, 'EM_OBSERVACAO');
});

test('incomplete review: two of three honeypot checks keep it in observation', () => {
  const sec = fullSecurity(); sec.honeypotChecks.pop();
  const d = E.decideToken(tA, {quote: quoteAt(1, T0), policy: fixturePolicy, security: {[E.obsKey(tA)]: sec}, now: T0});
  assert.equal(d.decision, 'EM_OBSERVACAO');
  assert.ok(d.gaps.includes('R02_HONEYPOT_THREE_CHECKS_REQUIRED'));
  assert.equal(typeof d.marketScore, 'number', 'score is independent from approval');
  const otherPool = E.decideToken(tA, {quote: quoteAt(1, T0), policy: fixturePolicy, security: {[E.obsKey(tA)]: fullSecurity(POOL_X)}, now: T0});
  assert.ok(otherPool.gaps.includes('R02_HONEYPOT_THREE_CHECKS_REQUIRED'), 'checks must be for the exact pool');
});

test('fixture: every gate passes -> APROVADO; losing a requirement revokes it', () => {
  const sec = {[E.obsKey(tA)]: fullSecurity()};
  const ok = E.decideToken(tA, {quote: quoteAt(1, T0), policy: fixturePolicy, security: sec, now: T0});
  assert.equal(ok.decision, 'APROVADO');
  assert.equal(ok.marketScore, Math.round((50 + 55) / 2));
  const later = T0 + 3600e3;
  const lost = E.decideToken(tA, {quote: quoteAt(1, later, POOL_A, {liquidityUsd: 500}), prev: {...ok, lastReviewAt: new Date(T0).toISOString()}, policy: fixturePolicy, security: {[E.obsKey(tA)]: fullSecurity(POOL_A, later)}, now: later});
  assert.equal(lost.decision, 'EM_OBSERVACAO');
  assert.ok(lost.revokedAt);
  assert.equal(lost.previous.decision, 'APROVADO');
});

test('confirmed rug with evidence discards; the lot discards stay discarded', () => {
  const rug = E.decideToken(tA, {quote: quoteAt(1, T0), policy, security: {[E.obsKey(tA)]: {confirmedRug: true, refs: ['tx']}}, now: T0});
  assert.equal(rug.decision, 'DESCARTADO');
  const lot = E.decideToken(tA, {quote: null, policy, lot: {status: 'DESCARTADO', reason: 'HISTORICAL_DAILY_CLOSE_DRAWDOWN_90_PERCENT'}, now: T0});
  assert.equal(lot.decision, 'DESCARTADO');
});

test('same-hour rerun rewrites the checkpoint without duplicate history records', () => {
  const quotes = {lastValid: {[E.obsKey(tA)]: quoteAt(1, T0)}};
  const args = {tokens: [tA, tB], wallets: [], lot: {}, quotes, policy, security: {}, policyVersion: policy.version};
  const r1 = E.review({...args, prevState: null, prevHistory: null, now: T0});
  const r2 = E.review({...args, prevState: r1.state, prevHistory: r1.history, now: T0 + 60e3});
  assert.equal(Object.keys(r2.history.records).length, 2);
  const rec = r2.history.records[E.obsKey(tA) + '@2026-12-17T15'];
  assert.equal(rec.firstRecordedAt, new Date(T0).toISOString());
  assert.equal(rec.recordedAt, new Date(T0 + 60e3).toISOString());
  assert.equal(rec.policyVersion, policy.version);
  const r3 = E.review({...args, prevState: r2.state, prevHistory: r2.history, now: T0 + 3600e3});
  assert.equal(Object.keys(r3.history.records).length, 4, 'a new hour adds one record per observation');
  assert.equal(r3.history.records[E.obsKey(tA) + '@2026-12-17T16'].previous.decision, 'EM_OBSERVACAO');
});

test('state stays readable by the current /api/radar validator', () => {
  const {validState} = require('../api/_radar_core.cjs');
  const {state} = E.review({tokens: [tA], wallets: [], lot: {}, quotes: null, policy, security: {}, policyVersion: 'x', prevState: null, prevHistory: null, now: T0});
  assert.equal(validState(state), true);
});

test('a failed review keeps the previous state and flags the failure', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'radar-'));
  fs.mkdirSync(path.join(dir, 'radar'));
  const prev = {version: 1, reviewedAt: '2026-12-17T14:00:00.000Z', tokens: {'base:x': {decision: 'EM_OBSERVACAO'}}};
  fs.writeFileSync(path.join(dir, 'radar/state.json'), JSON.stringify(prev));
  const bad = path.join(dir, 'missing-policy.json');
  assert.throws(() => execFileSync(process.execPath, [path.join(__dirname, '../scripts/radar/run.cjs'), 'review', dir, '--policy', bad], {stdio: 'pipe'}));
  const after = JSON.parse(fs.readFileSync(path.join(dir, 'radar/state.json'), 'utf8'));
  assert.equal(after.engine.status, 'failed');
  assert.deepEqual(after.tokens, prev.tokens);
  assert.equal(after.reviewedAt, prev.reviewedAt);
});
