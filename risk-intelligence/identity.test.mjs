// node --test risk-intelligence/*.test.mjs   (wallet labels V0.2, public profiles and influencer convergence)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { walletLabels, walletIdentity, verifiedLinks } from './wallet-labels.mjs';
import { tokenConvergence } from './convergence.mjs';

const cfg = JSON.parse(readFileSync(new URL('./identity-config.json', import.meta.url), 'utf8'));
const now = 1796160659000, h = 3600e3;
const addr = '0x' + 'a'.repeat(40);
const creator = {
  chain: 'base', address: addr, public_identity_verified: true, identity_verified_at_ms: now - h, public_creator_verified: true,
  public_followers: 5000, followers_observed_at_ms: now - h, trader_id: 'fomo:alpha', display_name: 'Alpha',
  fomo_wallet_match_verified: true, fomo_profile_url: 'https://fomo.family/alpha', fomo_handle: '@alpha',
};

test('labels are independent and cumulative', () => {
  const w = {...creator, wallet_quality_status: 'APPROVED', wallet_quality_verified_at_ms: now - h, portfolio_verified: true, portfolio_verified_at_ms: now - h, liquid_portfolio_usd: 250000};
  assert.deepEqual(walletIdentity(w, cfg, {nowMs: now}).labels, ['SMART_MONEY', 'WHALE', 'INFLUENCER', 'FOMO']);
});
test('influencer or whale is never smart money by itself', () => {
  const w = {...creator, portfolio_verified: true, portfolio_verified_at_ms: now - h, liquid_portfolio_usd: 9e6};
  assert.ok(!walletIdentity(w, cfg, {nowMs: now}).labels.includes('SMART_MONEY'));
});
test('stale evidence produces no label', () => {
  const w = {...creator, identity_verified_at_ms: now - 25 * h};
  const r = walletIdentity(w, cfg, {nowMs: now});
  assert.deepEqual(r.labels, []);
  assert.equal(r.fomo_profile_url, null);
});
test('conflicting association is quarantined', () => {
  const r = walletIdentity({...creator, association_status: 'CONFLICT'}, cfg, {nowMs: now});
  assert.equal(r.status, 'QUARANTINE');
  assert.deepEqual(r.labels, []);
  assert.deepEqual(r.links, []);
});
test('FOMO profile must be a verified fomo.family profile, never an invite or home page', () => {
  for (const u of ['https://fomo.family/r/alpha', 'https://fomo.family/', 'http://fomo.family/alpha', 'https://fomo.family.evil.com/alpha', 'https://fomo.family/alpha?ref=x']) {
    assert.equal(walletIdentity({...creator, fomo_profile_url: u}, cfg, {nowMs: now}).fomo_profile_url, null, u);
  }
  assert.equal(walletIdentity({...creator, fomo_wallet_match_verified: false}, cfg, {nowMs: now}).fomo_profile_url, null);
  assert.equal(walletIdentity(creator, cfg, {nowMs: now}).fomo_profile_url, 'https://fomo.family/alpha');
});
test('below follower threshold is not an influencer', () => {
  assert.ok(!walletIdentity({...creator, public_followers: 999}, cfg, {nowMs: now}).labels.includes('INFLUENCER'));
});
test('only verified links on the platform domain are kept', () => {
  const links = [
    {platform: 'x', url: 'https://x.com/alpha', verified: true, verified_at_ms: now - h},
    {platform: 'x', url: 'https://x.com.evil.io/alpha', verified: true, verified_at_ms: now - h},
    {platform: 'x', url: 'https://x.com/intent/follow?screen_name=a', verified: true, verified_at_ms: now - h},
    {platform: 'okx', url: 'https://web3.okx.com/portfolio/' + addr, verified: false, verified_at_ms: now - h},
    {platform: 'coingecko', url: 'https://www.coingecko.com/en/portfolios/public/abc', verified: true, verified_at_ms: now - h},
    {platform: 'unknown', url: 'https://example.com/a', verified: true, verified_at_ms: now - h},
    {platform: 'debank', url: 'https://debank.com/', verified: true, verified_at_ms: now - h},
  ];
  const r = verifiedLinks(links, {domains: cfg.link_domains, selfReported: cfg.self_reported_platforms, nowMs: now});
  assert.deepEqual(r.map(x => x.platform), ['x', 'coingecko']);
  assert.equal(r[1].self_reported, true);
});
test('referral needs owner link and verified permission; profile link stays separate', () => {
  const off = walletLabels(creator, {nowMs: now, referralUrl: 'https://fomo.family/r/nexora'});
  assert.equal(off.referral_url, null);
  const on = walletLabels(creator, {nowMs: now, referralUrl: 'https://fomo.family/r/nexora', referralPermissionVerified: true});
  assert.equal(on.referral_url, 'https://fomo.family/r/nexora');
  assert.equal(on.fomo_profile_url, 'https://fomo.family/alpha');
});
test('stats only when verified by the source', () => {
  assert.equal(walletIdentity({...creator, stats: {realized_roi_pct: 300, observed_at_ms: now - h}}, cfg, {nowMs: now}).stats, null);
  const r = walletIdentity({...creator, stats: {verified: true, realized_roi_pct: 300, observed_at_ms: now - h}}, cfg, {nowMs: now});
  assert.equal(r.stats.realized_roi_pct, 300);
  assert.equal(r.high_roi, true);
});

// ---- convergence
const pos = (o = {}) => ({status: 'ACCUMULATING', paid_net_buy_usd: 500, last_buy_ms: now - h, first_buy_ms: now - 2 * h, observed_at_ms: now - 600e3, entry_valuation_usd: 20000, ...o});
const inf = (id, extra = {}) => ({address: '0x' + id.padStart(40, '0'), trader_id: 't' + id, labels: ['INFLUENCER'], position: pos(), ...extra});
const approved = {status: 'APPROVED'};

test('two independent creators buying => influencer convergence', () => {
  const r = tokenConvergence(approved, [inf('1'), inf('2')], cfg, {nowMs: now});
  assert.ok(r.indicators.includes('INFLUENCER_CONVERGENCE'));
  assert.equal(r.counts.influencer_creators, 2);
});
test('two wallets of the same creator count once', () => {
  const r = tokenConvergence(approved, [inf('1'), inf('2', {trader_id: 't1'})], cfg, {nowMs: now});
  assert.equal(r.counts.influencer_creators, 1);
  assert.ok(!r.indicators.includes('INFLUENCER_CONVERGENCE'));
});
test('same funding cluster counts once', () => {
  const r = tokenConvergence(approved, [inf('1', {cluster_id: 'f1'}), inf('2', {cluster_id: 'f1'})], cfg, {nowMs: now});
  assert.equal(r.counts.influencer_independent_clusters, 1);
  assert.ok(!r.indicators.includes('INFLUENCER_CONVERGENCE'));
});
test('promotion without purchase never adds conviction', () => {
  const r = tokenConvergence(approved, [inf('1')], cfg, {nowMs: now, mentions: [{trader_id: 't9', observed_at_ms: now - h}, {trader_id: 't8', observed_at_ms: now - h}]});
  assert.ok(!r.indicators.includes('INFLUENCER_CONVERGENCE'));
  assert.equal(r.social_mentions_only, 2);
});
test('transfers, airdrops and sold positions are not support', () => {
  const r = tokenConvergence(approved, [inf('1', {position: pos({transfer_only: true})}), inf('2', {position: pos({airdrop: true})}), inf('3', {position: pos({status: 'EXITED', last_swap_ms: now - h})})], cfg, {nowMs: now});
  assert.equal(r.counts.influencer_creators, 0);
  assert.ok(r.risk_flags.includes('DISTRIBUTION_ALERT'));
});
test('social convergence cannot override a failed safety filter', () => {
  for (const status of ['QUARANTINE', 'REJECTED', undefined]) {
    const r = tokenConvergence({status}, [inf('1'), inf('2')], cfg, {nowMs: now});
    assert.deepEqual(r.indicators, []);
    assert.equal(r.suppressed[0].code, 'INFLUENCER_CONVERGENCE');
  }
});
test('stale positions are ignored', () => {
  const r = tokenConvergence(approved, [inf('1', {position: pos({observed_at_ms: now - 7 * h})}), inf('2')], cfg, {nowMs: now});
  assert.equal(r.counts.stale_positions, 1);
  assert.ok(!r.indicators.includes('INFLUENCER_CONVERGENCE'));
});
test('smart money, whale, early and cabal flags', () => {
  const r = tokenConvergence(approved, [
    {address: '0x1', labels: ['SMART_MONEY'], position: pos({entry_valuation_usd: 12000})},
    {address: '0x2', labels: ['SMART_MONEY', 'WHALE'], position: pos({paid_net_buy_usd: 4000})},
    {address: '0x3', labels: [], cabal: true, position: pos()},
  ], cfg, {nowMs: now});
  assert.deepEqual(r.indicators.sort(), ['EARLY_CONVICTION', 'SMART_MONEY_CONVERGENCE', 'WHALE_ACCUMULATION']);
  assert.ok(r.risk_flags.includes('CABAL_WARNING'));
  assert.equal(r.overlap.smart_money_and_whale, 1);
});
test('no holders => nothing, zero is valid', () => {
  const r = tokenConvergence(approved, [], cfg, {nowMs: now});
  assert.deepEqual(r.indicators, []);
  assert.deepEqual(r.risk_flags, []);
});
