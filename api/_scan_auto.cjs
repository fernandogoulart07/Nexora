'use strict';
// Scan queue on its own (22/12/2026, owner: "deixe as tvs sempre ativas, de 1 em 1 hora, de 5 em 5 tokens e wallets mistos").
// When someone looks at the side TVs and the queue is empty, the server puts BATCH addresses in it, at most once an hour:
// tokens by asymmetry (cheap, liquid, smart wallets in them, market alive right now) and scored wallets not on the map, in
// turns. Nothing runs while nobody has the site open (Upstash bills each command). A visitor's address always goes first:
// see Queue.next(). SCAN_AUTO=0 on Vercel turns it off.
const L = require('./_scan_lib.cjs');
const { marketReasons, pairRow, marketSlow, marketStandard } = require('./_scan_token.cjs');
let DATA = {};
try { DATA = require('./_scan_data.json'); } catch { DATA = {}; }

const EVERY_S = Math.max(600, Number(process.env.SCAN_AUTO_EVERY_S || 3600));
const BATCH = 5;
// Owner, 24/12/2026: "de 5 em 5 wallets e tokens para ser escaneados nas mini tvs durante 12 horas". While a round is on, the next five
// enter as soon as the last five end (never two batches in less than ROUND_GAP_S); after it, one batch an hour as before. To run
// another round: a new name here (or SCAN_ROUND on Vercel; SCAN_ROUND=0 = no round).
const ROUND = process.env.SCAN_ROUND === '0' ? '' : String(process.env.SCAN_ROUND || '2026-12-24').replace(/[^\w-]/g, '').slice(0, 24);
const ROUND_MS = 12 * 3600 * 1000, ROUND_GAP_S = 300;
const KEEP_MS = 24 * 3600 * 1000;              // how long an address counts as seen (seen ones come after the new ones)
const AGAIN_MS = { token: 4 * 3600 * 1000, wallet: 12 * 3600 * 1000 };   // and never again before this
const PER_CALL = 30;                           // DEX Screener: addresses per request
const MAX_TOKENS = 1500;                       // 50 requests once an hour (DEX Screener allows 300 a minute)

// Higher = more asymmetric: smart wallets in it, low valuation, liquidity to get out.
function asymmetry(row, smart) {
  const v = row.fdv || row.marketCap || 1e6;
  return 1.5 * Math.log2(1 + (smart || 0)) + Math.max(0, 6 - Math.log10(v)) * 2 + Math.min(1, (row.liquidity || 0) / v / 0.3);
}

// Fresh and trending tokens, besides the ones the radar already knows.
async function freshTokens() {
  const base = `https://api.geckoterminal.com/api/v2/networks/${L.CHAIN}/`;
  const got = await Promise.all(['trending_pools?page=1', 'trending_pools?page=2', 'new_pools?page=1', 'pools?page=1&sort=h24_tx_count_desc'].map(u => L.fetchJson(base + u, { timeout: 4000, tries: 1 }).catch(() => null)));
  return got.flatMap(d => ((d && d.data) || []).map(p => String((((p.relationships || {}).base_token || {}).data || {}).id || '').split('_').pop().toLowerCase()))
    .filter(a => /^0x[0-9a-f]{40}$/.test(a));
}

async function tokenRows(list) {
  const chunks = [];
  for (let i = 0; i < list.length; i += PER_CALL) chunks.push(list.slice(i, i + PER_CALL));
  const best = new Map();
  await Promise.all(chunks.map(async c => {
    const d = await L.fetchJson(`https://api.dexscreener.com/tokens/v1/${L.CHAIN}/${c.join(',')}`, { timeout: 5000, tries: 1 }).catch(() => null);
    for (const p of Array.isArray(d) ? d : []) {
      const a = String((p && p.baseToken && p.baseToken.address) || '').toLowerCase();
      if (!c.includes(a) || !p.pairAddress) continue;
      const row = { ...pairRow(p, p.pairCreatedAt), token: a };
      if (!best.has(a) || best.get(a).liquidity < row.liquidity) best.set(a, row);
    }
  }));
  const [slow, std] = await Promise.all([marketSlow(), marketStandard()]);
  for (const r of best.values()) Object.assign(r, { slow, std });
  return [...best.values()];
}

// The next addresses: 3 tokens and 2 wallets, then 2 and 3, and so on. `state` = {n, w, seen: {address: ms}}.
async function pick(state, now = Date.now(), src = { freshTokens, tokenRows }, data = DATA) {
  const auto = data.auto || { tokens: [], wallets: [], skip: [] };
  const smart = new Map(auto.tokens);
  const seen = Object.fromEntries(Object.entries(state.seen || {}).filter(([, t]) => now - t < KEEP_MS));
  const rest = (a, kind) => seen[a] && now - seen[a] < AGAIN_MS[kind];
  const skip = new Set(auto.skip || []);
  const n = Number(state.n) || 0;
  const want = n % 2 ? 2 : 3;
  const list = [...new Set([...await src.freshTokens(), ...smart.keys()])].filter(a => !rest(a, 'token') && !skip.has(a)).slice(0, MAX_TOKENS);
  const tokens = (await src.tokenRows(list)).filter(r => !marketReasons(r).length)
    .sort((a, b) => (seen[a.token] ? 1 : 0) - (seen[b.token] ? 1 : 0) || asymmetry(b, smart.get(b.token)) - asymmetry(a, smart.get(a.token)))
    .slice(0, want).map(r => ({ kind: 'token', address: r.token, symbol: r.symbol || null }));
  // Wallets: one that is not on the map (it may enter) and one of the map (is it still good?), in turns. The rotation of the map
  // reads both (scripts/radar/wallet_rotation.py).
  const turn = (line, at) => {
    let i = Number(at) || 0;
    return { next() {
      for (let k = 0; k < line.length; k++) {
        const a = line[i % line.length];
        i = (i + 1) % line.length;
        if (!rest(a, 'wallet') && !wallets.some(x => x.address === a)) return a;
      }
      return null;
    }, get at() { return i; } };
  };
  const wallets = [], fresh = turn(auto.wallets, state.w), again = turn(auto.review || [], state.r);
  while (wallets.length < BATCH - tokens.length) {
    const first = (n + wallets.length) % 2 ? again : fresh, a = first.next() || (first === again ? fresh : again).next();
    if (!a) break;
    wallets.push({ kind: 'wallet', address: a, symbol: null });
  }
  const items = [];
  for (let i = 0; i < BATCH; i++) { if (tokens[i]) items.push(tokens[i]); if (wallets[i]) items.push(wallets[i]); }
  for (const x of items) seen[x.address] = now;
  return { items, state: { n: n + 1, w: fresh.at, r: again.at, seen } };
}

module.exports = { pick, asymmetry, EVERY_S, BATCH, ROUND, ROUND_MS, ROUND_GAP_S, on: () => process.env.SCAN_AUTO !== '0' };
