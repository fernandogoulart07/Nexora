// Identity pack for the site: runs the same classifier and convergence code the agents use (risk-intelligence/),
// so the home page, Bubble Map, panels, terminal, Mandy and cabals read ONE decision per wallet.
// Input (stdin, JSON):  {now_ms, mode, records:[wallet identity evidence], positions:[{token, address, position}],
//                        tokens:{tokenAddrLower:{observation?|status?, cabal_warning?}}, mentions:{token:[...]}, cabal_addrs:[...]}
// Output (stdout, JSON): {ids:[walletIdentity + extras], conv:{tokenAddrLower: tokenConvergence result}}
// Called by scripts/wallet_identity.py; no network.
import { readFileSync } from 'node:fs';
import { walletIdentity } from '../risk-intelligence/wallet-labels.mjs';
import { tokenConvergence } from '../risk-intelligence/convergence.mjs';
import { evaluateToken } from '../risk-intelligence/filter.mjs';

const cfg = JSON.parse(readFileSync(new URL('../risk-intelligence/identity-config.json', import.meta.url), 'utf8'));
const input = JSON.parse(readFileSync(0, 'utf8'));
const nowMs = input.now_ms;
if (!Number.isFinite(nowMs)) throw new Error('identity_pack: now_ms required');
const lc = a => String(a || '').toLowerCase();

const ids = (input.records || []).map(r => ({...walletIdentity(r, cfg, {nowMs}), cluster_id: typeof r.cluster_id === 'string' ? r.cluster_id : null,
  avatar_file: typeof r.avatar_file === 'string' ? r.avatar_file : null, avatar_cache_allowed: r.avatar_cache_allowed === true,
  demo: r.demo === true}));
const byAddr = new Map(ids.filter(x => x.address).map(x => [x.address, x]));
const cabal = new Set((input.cabal_addrs || []).map(lc));

const perToken = new Map();
for (const p of input.positions || []) {
  const k = lc(p.token);
  if (!perToken.has(k)) perToken.set(k, []);
  const id = byAddr.get(lc(p.address));
  perToken.get(k).push({address: lc(p.address), labels: id ? id.labels : [], trader_id: id ? id.trader_id : null,
    cluster_id: id ? id.cluster_id : null, cabal: cabal.has(lc(p.address)), position: p.position});
}
const conv = {};
const toks = new Set([...perToken.keys(), ...Object.keys(input.tokens || {}).map(lc)]);
for (const k of toks) {
  const t = (input.tokens || {})[k] || {};
  // Positive indicators require re-evaluation of the source evidence, including fresh honeypot checks.
  let status = 'UNKNOWN', reasons = [];
  if (t.observation && lc(t.observation.token_address) === k) {
    const d = evaluateToken(t.observation, {nowMs}); status = d.status; reasons = d.reasons;
  }
  else if (t.decision_export === true && ['QUARANTINE', 'REJECTED'].includes(t.status)) status = t.status;
  const r = tokenConvergence({status, cabal_warning: t.cabal_warning === true}, perToken.get(k) || [], cfg, {nowMs, mentions: (input.mentions || {})[k] || []});
  r.token_reasons = reasons.slice(0, 6);
  conv[k] = r;
}
// recent accumulation per wallet (fresh paid net buy still held), for the "Recent accumulation" filter
const recent = (cfg.convergence.recent_buy_window_hours ?? 24) * 3600e3, maxAge = (cfg.convergence.max_position_age_hours ?? 6) * 3600e3;
const acc = {};
for (const p of input.positions || []) {
  const q = p.position || {};
  if (q.status !== 'ACCUMULATING' || q.transfer_only === true || q.airdrop === true || !(q.paid_net_buy_usd > 0)) continue;
  if (!(nowMs - q.observed_at_ms <= maxAge) || !(nowMs - q.last_buy_ms <= recent)) continue;
  const a = lc(p.address);
  acc[a] = Math.max(acc[a] || 0, Math.min(q.last_buy_ms + recent, q.observed_at_ms + maxAge));
}
process.stdout.write(JSON.stringify({policy_version: cfg.version, ids, conv, acc}));
