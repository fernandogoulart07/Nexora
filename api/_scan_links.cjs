'use strict';
// FASE 2 of the scan queue (24/12/2026, owner: "se o token passar no filtro, de uma atencao a ele, veja se ele esta ligado a
// wallets do site, e acrescente o na lista [...] fora do top 10, [...] gere o dev wallet e depois veja se o cabe no top 10").
// For a token that passed the filter: which wallets of the site's map really traded it (their own swaps, valued like
// _scan_wallet.cjs does), the list of accepted tokens the top 10 job reads (scripts/radar/top10.py), and where the token
// would sit on the TOP TOKENS list. A wallet is linked only by a trade it signed; an airdrop never links it.
const L = require('./_scan_lib.cjs');
const W = require('./_scan_wallet.cjs');
const DATA = require('./_scan_data.json');

const SITE = new Map(DATA.site || []);          // wallet of the map -> score (the score never leaves the server)
const MIN_USD = DATA.wallet.MIN_PAID_USD;       // smaller buys are dust (project rule)
const ONE_SPAN = 10000000, LIST_SPAN = 100000;  // blocks per eth_getLogs: one value per topic, a list of wallets
const PER_TASK = 6;                             // windows of a list read per step (the state is saved between steps)
const MAX_TX = 400;                             // transactions looked at, newest first
const BUDGET_MS = Number(process.env.SCAN_LINKS_MS || 6 * 60 * 1000);   // then it goes on with what was read
const KEEP_S = 7 * 86400, KEEP_N = 60;          // the list of accepted tokens
const TOP = 10;
const lc = a => String(a || '').toLowerCase();
const cents = v => Math.round(v * 100) / 100;

// How to read the token's transfers with the fewest requests: all of them (a quiet token) or only those that reached a
// wallet of the map (a busy one). `est` = transfers expected in the token's life.
function readPlan(from, to, est) {
  const range = Math.max(1, to - from + 1);
  const span = Math.max(LIST_SPAN, Math.min(ONE_SPAN, Math.floor(range * 6000 / Math.max(1, est))));
  const all = Math.ceil(range / span), list = Math.ceil(range / LIST_SPAN);
  const mode = all * 1.5 <= list ? 'all' : 'list', step = mode === 'all' ? span : LIST_SPAN * PER_TASK;
  const tasks = [];
  for (let hi = to; hi >= from; hi -= step) tasks.push([Math.max(from, hi - step + 1), hi]);
  return { mode, tasks, i: 0, rows: [], from, to };
}

const row = lg => [L.int(lg.blockNumber), L.int(lg.logIndex), lg.transactionHash, lc(lg.address), L.unpad(lg.topics[1]), L.unpad(lg.topics[2]), lg.data];

async function transfers(token, k, ctx) {
  const who = [...SITE.keys()].map(L.pad);
  while (k.i < k.tasks.length) {
    if (k.spent >= BUDGET_MS) { k.cut = true; break; }
    if (ctx.deadline.over(6000)) return 'more';
    const [lo, hi] = k.tasks[k.i], t0 = Date.now();
    let got;
    try {
      got = await L.logs(lo, hi, k.mode === 'all' ? [L.T.TRANSFER] : [L.T.TRANSFER, null, who],
        { address: token, span: k.mode === 'all' ? ONE_SPAN : LIST_SPAN, deadline: ctx.deadline });
    } finally { k.spent = (k.spent || 0) + Date.now() - t0; }
    for (const lg of got) {
      if (lg.topics.length !== 3) continue;
      const r = row(lg);
      if (SITE.has(r[4]) || SITE.has(r[5])) k.rows.push(r);
    }
    k.i++;
    k.seen = new Set(k.rows.flatMap(r => [r[4], r[5]]).filter(a => SITE.has(a))).size;
    if (ctx.save) ctx.save();
  }
  k.readFrom = k.i >= k.tasks.length ? k.from : k.tasks[k.i][1] + 1;
  if (k.mode === 'list') {                        // what these wallets sent out (their sales)
    const got = k.outs || (k.outs = []);
    for (const w of new Set(k.rows.map(r => r[5]))) {
      if (got.includes(w)) continue;
      if (ctx.deadline.over(6000)) return 'more';
      const out = await L.logs(k.readFrom, k.to, [L.T.TRANSFER, L.pad(w)], { address: token, span: ONE_SPAN, deadline: ctx.deadline });
      k.rows.push(...out.filter(lg => lg.topics.length === 3).map(row));
      got.push(w);
    }
  }
}

// ETH in US$ hour by hour; without the hourly history, the price of now (a buy's value then is off by ETH's own move).
async function prices(sub, ctx) {
  try { return await W.steps.prices(sub, ctx); } catch (e) {
    if (e.soft) throw e;
    const d = await L.fetchJson(`https://api.dexscreener.com/tokens/v1/${L.CHAIN}/${L.A.WETH}`, { timeout: 6000, tries: 2 });
    const best = (Array.isArray(d) ? d : []).filter(p => lc(p.baseToken && p.baseToken.address) === L.A.WETH && L.num(p.priceUsd))
      .sort((a, b) => ((b.liquidity || {}).usd || 0) - ((a.liquidity || {}).usd || 0))[0];
    if (!best) throw e;
    const s = sub.s, blocks = [...new Set(Object.values(s.rc).map(r => r.block))];
    s.eth = { [String(Math.floor(Date.now() / 3600000) * 3600)]: L.num(best.priceUsd) };
    s.times = await L.blockTimes(blocks);
    if (blocks.some(b => !s.times[b])) throw new L.Incomplete('block times missing');
  }
}

// The trades of each wallet of the map in this token, from the transfers, the receipts and the pools they went through.
function positions(token, s, price, liquidity, held) {
  const P = W.makePricer(s), byTx = {}, pos = {};
  for (const r of s.rows) (byTx[r[2]] || (byTx[r[2]] = [])).push(r);
  for (const [h, list] of Object.entries(byTx)) {
    const rc = s.rc[h];
    if (!rc || !rc.ok || !SITE.has(rc.from)) continue;          // a trade is a swap the wallet itself signed
    const legs = P.legs(rc.logs), ts = s.times[rc.block], w = rc.from;
    if (ts == null || !legs.some(x => x[0] === token || x[2] === token)) continue;
    let d = 0n;
    for (const r of list) { const v = L.big(r[6]); if (r[4] === w) d -= v; if (r[5] === w) d += v; }
    const px = d === 0n ? null : P.usdPrice(token, legs, ts);
    if (px == null) continue;
    const usd = Math.abs(Number(d)) / 10 ** ((s.meta[token] || { dec: 18 }).dec) * px;
    const p = pos[w] || (pos[w] = { a: w, u: 0, s: 0, b: 0, n: 0, at: null, last: 0, tx: null });
    if (d > 0n) { p.u += usd; p.b++; if (!p.at || ts < p.at) { p.at = ts; p.tx = h; } } else { p.s += usd; p.n++; }
    p.last = Math.max(p.last, ts);
  }
  const out = [];
  for (const p of Object.values(pos)) {
    if (!p.b) continue;
    const now = Math.min(held[p.a] * (price || 0), liquidity || 0);     // never worth more than the pool can pay
    p.h = now >= MIN_USD ? cents(now) : 0;
    p.u = cents(p.u); p.s = cents(p.s);
    if (p.u >= MIN_USD || p.h) out.push(p);
  }
  return out.sort((a, b) => (b.h > 0) - (a.h > 0) || b.u - a.u).slice(0, 40);
}

// One step. k = the saved state; ends with k.links (possibly empty) or throws like the other stages.
async function step(token, k, m, ctx) {
  if (!k.tasks) Object.assign(k, readPlan(k.from, k.to, m.est));
  if (!k.sub) {
    if (await transfers(token, k, ctx) === 'more') return 'more';
    const rows = [...new Map(k.rows.map(r => [r[2] + ':' + r[1], r])).values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const txs = [...new Set(rows.map(r => r[2]).reverse())].slice(0, MAX_TX), keep = new Set(txs);
    k.sub = { s: { rows: rows.filter(r => keep.has(r[2])), txs, end: k.to } };
    k.rows = undefined; k.outs = undefined;
    if (ctx.save) ctx.save();
  }
  const s = k.sub.s;
  if (s.rows.length) {
    k.at = k.at || 0;
    const steps = [W.steps.receipts, W.steps.pools, W.steps.meta, prices];
    for (; k.at < steps.length; k.at++) {
      if (ctx.deadline.over(6000) || await steps[k.at](k.sub, ctx) === 'more') return 'more';
      if (ctx.save) ctx.save();
    }
    const who = [...new Set(s.rows.flatMap(r => [r[4], r[5]]).filter(a => SITE.has(a)))];
    const bal = await L.batch(who.map(a => ['eth_call', [{ to: token, data: '0x70a08231' + L.pad(a).slice(2) }, 'latest']]), { workers: 2 });
    if (bal.some(b => b == null)) throw new L.Incomplete('balance missing');
    const dec = (s.meta[token] || { dec: 18 }).dec;
    k.touched = who.length;
    k.links = positions(token, s, m.price, m.liquidity, Object.fromEntries(who.map((a, i) => [a, Number(L.big(bal[i])) / 10 ** dec])));
  } else { k.touched = 0; k.links = []; }
  k.sub = undefined; k.tasks = undefined; k.done = 1;
}

// ---------------------------------------------------------------- where it would sit on the TOP TOKENS list
// Same order as the radar list (wallets_v3.relevance): the wallets of the map first, then the token's own market.
function relevance(m, links, now = Date.now() / 1000) {
  const value = m.fdv || m.marketCap, [early, alpha] = DATA.bands || [];
  const conv = links.filter(x => now - x.at <= 72 * 3600).reduce((a, x) => a + (SITE.get(x.a) || 50) / 100, 0);
  const band = value && value <= early ? 1 : value && value <= alpha ? 0.7 : 0.2;
  const h1 = (m.txns || {}).h1 || {}, flow = Math.max(-20, Math.min(20, (h1.buys || 0) - (h1.sells || 0)));
  const cats = (m.createdAt && now - m.createdAt <= 48 * 3600 ? 1 : 0) + (m.high ? 1 : 0);
  return 3 * conv + 1.2 * links.filter(x => x.h > 0).length + 2 * band + 0.6 * Math.log10(1 + ((m.volume || {}).h24 || 0)) + 0.4 * cats + 0.05 * flow;
}
// Its place on the scale of the radar list (`o` of radar/top10.json), as wallets_v3.base_places.
const radarPlace = (v, scale = DATA.rel || []) => scale.filter(x => x > v).length - 1 + Math.round(1e4 * (0.9 - Math.min(v, 100) / 200)) / 1e4;
// Its seat among the clean tokens of the live list right now: {p: 1…, n: tokens on the list with it}.
function seat(top, token, o) {
  const list = ((top && top.list) || []).filter(x => x && x.mk === 1 && x.token !== token);
  return { p: 1 + list.filter(x => x.o < o).length, n: list.length + 1, top: TOP };
}

// ---------------------------------------------------------------- the accepted tokens (one hash in Redis)
const slim = x => ({ a: x.a, u: x.u, s: x.s, b: x.b, n: x.n, h: x.h, at: x.at, tx: x.tx });
// Written when the token passes, and again as its wallets and its dev map become known.
async function accept(job, ctx) {
  if (!ctx.store) return;
  const s = job.s, m = s.market || {}, d = s.dev || {}, map = s.map && s.map.at ? { map: s.map.at, dv: d.dev || (d.mint || {}).signer || null } : {};
  await ctx.store.cmd('HSET', ctx.k('acc'), job.address, JSON.stringify({ sym: (s.meta || {}).symbol || null, at: Math.floor(s.p2 || Date.now() / 1000),
    id: job.id || null, auto: job.auto ? 1 : 0, fdv: m.fdv ?? null, ...map, links: ((s.lk || {}).links || []).slice(0, 20).map(slim) }));
}
async function accepted(store, key, now = Date.now() / 1000) {
  const flat = (await store.cmd('HGETALL', key)) || [], out = [];
  for (let i = 0; i + 1 < flat.length; i += 2) {
    let v; try { v = JSON.parse(flat[i + 1]); } catch { continue; }
    if (v && L.ADDRESS.test(flat[i])) out.push({ token: flat[i], ...v });
  }
  out.sort((a, b) => b.at - a.at);
  const keep = out.filter((x, i) => i < KEEP_N && now - x.at < KEEP_S);
  return { keep, old: out.filter(x => !keep.includes(x)).map(x => x.token) };
}

module.exports = { SITE, MIN_USD, readPlan, step, positions, relevance, radarPlace, seat, accept, accepted, TOP };
