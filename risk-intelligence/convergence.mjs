// Influencer / smart money convergence per token (V0.2 design in WALLET_LABELS_FOMO.md). Pure function, no network.
// - People, not wallets: wallets with the same verified trader_id are one creator; wallets with the same cluster_id
//   (shared funding / coordination under review) are one independent cluster.
// - Only fresh, paid, net buys that are still held count as support. Transfers, airdrops, mentions and sold positions don't.
// - Social mentions are reported separately and never change an indicator.
// - Positive indicators only light up when the token passed the safety filter (evaluateToken status APPROVED);
//   otherwise they are listed as suppressed. Risk flags (distribution, cabal) are always shown.
const finite = v => typeof v === 'number' && Number.isFinite(v);
const HOLDING = new Set(['ACCUMULATING', 'HOLDING']);
const SELLING = new Set(['DISTRIBUTING', 'EXITED']);

export const POSITIVE = ['SMART_MONEY_CONVERGENCE', 'INFLUENCER_CONVERGENCE', 'WHALE_ACCUMULATION', 'EARLY_CONVICTION'];
export const RISK = ['DISTRIBUTION_ALERT', 'CABAL_WARNING'];

export function tokenConvergence(token, holders, cfg = {}, { nowMs = Date.now(), mentions = [] } = {}) {
  const C = cfg.convergence || {};
  const recent = (C.recent_buy_window_hours ?? 24) * 3600e3, maxAge = (C.max_position_age_hours ?? 6) * 3600e3;
  const people = new Map();   // independent key -> {labels:Set, wallets:Set, buyUsd, firstBuy, entryVal, cabal}
  let stale = 0, ignored = 0;
  const sellers = new Map();
  for (const h of Array.isArray(holders) ? holders : []) {
    const p = h && h.position;
    if (!p || typeof h.address !== 'string') { ignored++; continue; }
    if (!finite(p.observed_at_ms) || p.observed_at_ms > nowMs || nowMs - p.observed_at_ms > maxAge) { stale++; continue; }
    const labels = new Set((h.labels || []).filter(l => l === 'SMART_MONEY' || l === 'WHALE' || l === 'INFLUENCER'));
    const indep = h.cluster_id ? 'c:' + h.cluster_id : h.trader_id ? 't:' + h.trader_id : 'w:' + h.address.toLowerCase();
    if (SELLING.has(p.status) && labels.size && finite(p.last_swap_ms) && nowMs - p.last_swap_ms <= recent) {
      const s = sellers.get(indep) || {labels: new Set(), wallets: new Set()};
      labels.forEach(l => s.labels.add(l)); s.wallets.add(h.address.toLowerCase()); sellers.set(indep, s);
    }
    const paid = p.transfer_only !== true && p.airdrop !== true && finite(p.paid_net_buy_usd) && p.paid_net_buy_usd > 0;
    const fresh = finite(p.last_buy_ms) && p.last_buy_ms <= nowMs && nowMs - p.last_buy_ms <= recent;
    if (!HOLDING.has(p.status) || !paid || !fresh) { ignored++; continue; }
    const q = people.get(indep) || {labels: new Set(), wallets: new Set(), traders: new Set(), buyUsd: 0, firstBuy: Infinity, entryVal: Infinity, cabal: false};
    labels.forEach(l => q.labels.add(l));
    q.wallets.add(h.address.toLowerCase());
    if (h.trader_id) q.traders.add(h.trader_id);
    q.buyUsd += p.paid_net_buy_usd;
    if (finite(p.first_buy_ms)) q.firstBuy = Math.min(q.firstBuy, p.first_buy_ms);
    if (finite(p.entry_valuation_usd)) q.entryVal = Math.min(q.entryVal, p.entry_valuation_usd);
    if (h.cabal === true) q.cabal = true;
    people.set(indep, q);
  }
  const with_ = lab => [...people.values()].filter(q => q.labels.has(lab));
  const sm = with_('SMART_MONEY'), inf = with_('INFLUENCER'), wh = with_('WHALE');
  const creators = new Set(inf.flatMap(q => [...q.traders]));
  const whalesAcc = wh.filter(q => q.buyUsd >= (C.whale_min_net_buy_usd ?? 1000));
  const early = sm.filter(q => finite(q.entryVal) && q.entryVal <= (C.early_entry_max_valuation_usd ?? 25000));
  const raw = [];
  if (sm.length >= (C.min_independent_smart_money ?? 2)) raw.push('SMART_MONEY_CONVERGENCE');
  if (inf.length >= (C.min_independent_influencers ?? 2)) raw.push('INFLUENCER_CONVERGENCE');
  if (whalesAcc.length >= (C.min_independent_whales ?? 1)) raw.push('WHALE_ACCUMULATION');
  if (early.length >= 1) raw.push('EARLY_CONVICTION');
  const risk = [];
  if (sellers.size) risk.push('DISTRIBUTION_ALERT');
  const bigCluster = [...people.values()].some(q => q.wallets.size >= (C.cabal_cluster_min_wallets ?? 3));
  if ([...people.values()].some(q => q.cabal) || bigCluster || token && token.cabal_warning === true) risk.push('CABAL_WARNING');
  const need = C.positive_indicators_require_token_status || 'APPROVED';
  const tokenStatus = token && typeof token.status === 'string' ? token.status : 'UNKNOWN';
  const gate = tokenStatus === need;
  const both = (a, b) => [...people.values()].filter(q => q.labels.has(a) && q.labels.has(b)).length;
  const mentionTraders = new Set((Array.isArray(mentions) ? mentions : []).filter(m => m && typeof m.trader_id === 'string' && finite(m.observed_at_ms) && nowMs - m.observed_at_ms <= recent).map(m => m.trader_id));
  return {
    token_status: tokenStatus,
    indicators: gate ? raw : [],
    suppressed: gate ? [] : raw.map(code => ({code, reason: 'TOKEN_NOT_' + need + ':' + tokenStatus})),
    risk_flags: risk,
    counts: {
      independent_participants: people.size,
      smart_money_independent: sm.length,
      influencer_creators: creators.size,
      influencer_independent_clusters: inf.length,
      whales_independent: wh.length,
      whales_accumulating: whalesAcc.length,
      early_smart_money: early.length,
      sellers_independent: sellers.size,
      stale_positions: stale,
      ignored_positions: ignored,
    },
    overlap: {smart_money_and_influencer: both('SMART_MONEY', 'INFLUENCER'), smart_money_and_whale: both('SMART_MONEY', 'WHALE'), influencer_and_whale: both('INFLUENCER', 'WHALE')},
    // creators who only talked about the token (no qualifying on-chain purchase): never conviction
    social_mentions_only: [...mentionTraders].filter(t => !creators.has(t)).length,
    buyers: [...people.values()].map(q => ({wallets: [...q.wallets], traders: [...q.traders], labels: [...q.labels], paid_net_buy_usd: Math.round(q.buyUsd), first_buy_ms: finite(q.firstBuy) ? q.firstBuy : null, entry_valuation_usd: finite(q.entryVal) ? q.entryVal : null})),
    sellers: [...sellers.values()].map(s => ({wallets: [...s.wallets], labels: [...s.labels]})),
  };
}
