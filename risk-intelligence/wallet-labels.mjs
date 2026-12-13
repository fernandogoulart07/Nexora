// Independent wallet metadata layer. No score changes, no auto-approval.
// V0.2 (13/12/2026): verified public links, trader identity, label expiry and a single walletIdentity() used by every surface.
const finite = v => typeof v === 'number' && Number.isFinite(v);
function officialUrl(value) {
  try {
    const u = new URL(value);
    return u.origin === 'https://fomo.family' && !u.username && !u.password ? u : null;
  } catch { return null; }
}
export function walletLabels(w, { whaleMinUsd = 100000, minFollowers = 1000, maxEvidenceAgeMs = 86400000, nowMs = Date.now(), referralUrl = null, referralPermissionVerified = false } = {}) {
  const labels = [];
  const fresh = v => finite(v) && v <= nowMs && nowMs - v <= maxEvidenceAgeMs;
  if (w.wallet_quality_status === 'APPROVED' && fresh(w.wallet_quality_verified_at_ms)) labels.push('SMART_MONEY');
  if (w.portfolio_verified === true && fresh(w.portfolio_verified_at_ms) && finite(w.liquid_portfolio_usd) && w.liquid_portfolio_usd >= whaleMinUsd) labels.push('WHALE');
  const publicIdentity = w.public_identity_verified === true && fresh(w.identity_verified_at_ms) && w.association_status !== 'CONFLICT';
  if (publicIdentity && w.public_creator_verified === true && finite(w.public_followers) && w.public_followers >= minFollowers) labels.push('INFLUENCER');
  const profile = officialUrl(w.fomo_profile_url);
  // Never guess a profile URL, never confuse another user's invite with our referral.
  const fomoVerified = publicIdentity && w.fomo_wallet_match_verified === true && profile && !profile.pathname.startsWith('/r/') && profile.pathname !== '/' && !profile.search && !profile.hash;
  if (fomoVerified) labels.push('FOMO');
  const ref = officialUrl(referralUrl);
  const referral = referralPermissionVerified === true && ref && /^\/r\/[A-Za-z0-9_.-]+\/?$/.test(ref.pathname) && !ref.search && !ref.hash ? ref.href : null;
  return {labels, fomo_handle: fomoVerified ? (w.fomo_handle || null) : null, fomo_profile_url: fomoVerified ? profile.href : null, referral_url:referral, referral_disclosure:referral?'Nexora may earn a commission from eligible referred trading fees.':null};
}

// Secondary public profiles (X, BasedBot, CoinGecko, OKX, DeBank, explorer, others). Only https URLs on the platform's own
// domains, explicitly verified as belonging to this trader, with a timestamp. CoinGecko portfolios are self-reported.
export function verifiedLinks(links, { domains = {}, selfReported = [], nowMs = Date.now(), maxEvidenceAgeMs = Infinity } = {}) {
  const out = [], seen = new Set();
  for (const l of Array.isArray(links) ? links : []) {
    if (!l || l.verified !== true || typeof l.platform !== 'string' || typeof l.url !== 'string') continue;
    if (!finite(l.verified_at_ms) || l.verified_at_ms > nowMs || nowMs - l.verified_at_ms > maxEvidenceAgeMs) continue;
    const allowed = domains[l.platform];
    if (!Array.isArray(allowed) || !allowed.length) continue;
    let u; try { u = new URL(l.url); } catch { continue; }
    if (u.protocol !== 'https:' || u.username || u.password || u.port || !allowed.includes(u.hostname)) continue;
    if (u.pathname === '/' || u.pathname === '') continue;            // a bare home page is not a profile
    if (l.platform === 'x' && /^\/(i|intent|share|search|home)\b/.test(u.pathname)) continue;
    if (seen.has(u.href)) continue;
    seen.add(u.href);
    out.push({platform: l.platform, url: u.href, self_reported: selfReported.includes(l.platform), source: typeof l.source === 'string' ? l.source : null, verified_at_ms: l.verified_at_ms});
  }
  return out;
}

const numOrNull = v => finite(v) ? v : null;

// Everything the site needs about one wallet, decided in one place. Unknown, stale or conflicting evidence => no label,
// no profile, no link. Statistics are only passed through when the source marked them verified.
export function walletIdentity(w, cfg = {}, { nowMs = Date.now() } = {}) {
  const L = cfg.labels || {}, maxAge = (L.max_evidence_age_hours ?? 24) * 3600e3;
  const ref = (cfg.fomo && cfg.fomo.referral) || {};
  const base = walletLabels(w, {whaleMinUsd: L.whale_min_liquid_usd ?? 100000, minFollowers: L.influencer_min_followers ?? 1000,
    maxEvidenceAgeMs: maxAge, nowMs, referralUrl: ref.url, referralPermissionVerified: ref.permission_verified === true});
  const conflict = w.association_status === 'CONFLICT';
  const until = {};
  const exp = t => finite(t) ? t + maxAge : null;
  for (const lab of base.labels) {
    until[lab] = lab === 'SMART_MONEY' ? exp(w.wallet_quality_verified_at_ms) : lab === 'WHALE' ? exp(w.portfolio_verified_at_ms) : exp(w.identity_verified_at_ms);
  }
  const publicOk = !conflict && w.public_identity_verified === true && finite(w.identity_verified_at_ms) && w.identity_verified_at_ms <= nowMs && nowMs - w.identity_verified_at_ms <= maxAge;
  const links = publicOk ? verifiedLinks(w.links, {domains: cfg.link_domains || {}, selfReported: cfg.self_reported_platforms || [], nowMs}) : [];
  const traderId = publicOk && typeof w.trader_id === 'string' && /^[A-Za-z0-9:_.-]{3,64}$/.test(w.trader_id) ? w.trader_id : null;
  let avatar = null;
  if (publicOk && typeof w.avatar_url === 'string') {
    try { const u = new URL(w.avatar_url); if (u.protocol === 'https:' && (cfg.avatar_domains || []).includes(u.hostname)) avatar = u.href; } catch { /* invalid */ }
  }
  const s = w.stats && w.stats.verified === true && finite(w.stats.observed_at_ms) && w.stats.observed_at_ms <= nowMs ? w.stats : null;
  const stats = s ? {realized_roi_pct: numOrNull(s.realized_roi_pct), realized_pnl_usd: numOrNull(s.realized_pnl_usd), win_rate: numOrNull(s.win_rate),
    closed_positions: numOrNull(s.closed_positions), source: typeof s.source === 'string' ? s.source : null, observed_at_ms: s.observed_at_ms} : null;
  const followers = publicOk && finite(w.public_followers) && finite(w.followers_observed_at_ms) ? {count: w.public_followers, observed_at_ms: w.followers_observed_at_ms, source: w.followers_source || null} : null;
  const name = publicOk && typeof w.display_name === 'string' ? w.display_name.slice(0, 40) : null;
  const evidence = [w.wallet_quality_verified_at_ms, w.portfolio_verified_at_ms, w.identity_verified_at_ms, s && s.observed_at_ms].filter(finite);
  return {
    chain: w.chain || null, address: typeof w.address === 'string' ? w.address.toLowerCase() : null,
    status: conflict ? 'QUARANTINE' : base.labels.length ? 'LABELED' : 'UNLABELED',
    labels: base.labels, label_until_ms: until, fomo_handle: base.fomo_handle, fomo_profile_url: base.fomo_profile_url,
    trader_id: traderId, display_name: name, avatar_url: avatar, links, stats, followers,
    high_roi: !!(stats && finite(stats.realized_roi_pct) && stats.realized_roi_pct >= (L.high_roi_min_realized_pct ?? 100)),
    updated_at_ms: evidence.length ? Math.max(...evidence) : null,
    referral_url: base.referral_url, referral_disclosure: base.referral_disclosure,
  };
}
