// Independent wallet metadata layer. No score changes, no auto-approval.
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
  const publicIdentity = w.public_identity_verified === true && fresh(w.identity_verified_at_ms);
  if (publicIdentity && w.public_creator_verified === true && finite(w.public_followers) && w.public_followers >= minFollowers) labels.push('INFLUENCER');
  const profile = officialUrl(w.fomo_profile_url);
  // Never guess a profile URL, never confuse another user's invite with our referral.
  const fomoVerified = publicIdentity && w.fomo_wallet_match_verified === true && profile && !profile.pathname.startsWith('/r/') && profile.pathname !== '/';
  if (fomoVerified) labels.push('FOMO');
  const ref = officialUrl(referralUrl);
  const referral = referralPermissionVerified === true && ref && /^\/r\/[A-Za-z0-9_.-]+\/?$/.test(ref.pathname) && !ref.search && !ref.hash ? ref.href : null;
  return {labels, fomo_handle: fomoVerified ? (w.fomo_handle || null) : null, fomo_profile_url: fomoVerified ? profile.href : null, referral_url:referral, referral_disclosure:referral?'Nexora may earn a commission from eligible referred trading fees.':null};
}
