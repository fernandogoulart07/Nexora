'use strict';
// The ETH moves of a few wallets in the launch window, without reading its ~140 000 blocks (22/12/2026, owner: "Sim").
// The Robinhood nodes have no "transaction by sender and nonce", but two public ones keep old state: the nonce of a wallet goes
// up with everything it signs, and with the same nonce its balance can only go up. So (nonce, balance) is equal at the two ends of
// a range only when the wallet neither sent nor received ETH there: halving the ranges that differ gives the exact blocks, and
// only those are read. Same rows as the full read of the window (deepScan in _scan_token.cjs), which stays as the plan B.
const L = require('./_scan_lib.cjs');
const DATA = require('./_scan_data.json');

const D = DATA.deep;
const lc = a => String(a || '').toLowerCase();
const URLS = (process.env.SCAN_RPC_STATE || 'https://rpc.nodeflare.app/robinhood/public,https://robinhood.api.pocket.network')
  .split(',').map(s => s.trim()).filter(Boolean);
const MAX_MOVES = 2500;                                  // one wallet that moved more than this in 4 hours: read the blocks instead
const MAX_WALLETS = 800;
const GROUP = 12;                                        // wallets read together (what was read is saved after each group)

class TooMany extends Error {}                           // not worth it, or the nodes do not agree: the caller reads every block

// [nonce, balance or null] of each [address, block, withBalance].
async function states(list, urls = URLS) {
  const calls = [];
  for (const [a, b, bal] of list) {
    calls.push(['eth_getTransactionCount', [a, L.hex(b)]]);
    if (bal) calls.push(['eth_getBalance', [a, L.hex(b)]]);
  }
  const res = await L.batch(calls, { size: 50, workers: 6, timeout: 12000, urls });
  if (res.some(r => r == null)) throw new L.Incomplete('old state unread');
  let k = 0;
  return list.map(([, , bal]) => [L.int(res[k++]), bal ? L.big(res[k++]) : null]);
}

// Last block, on a grid of `span` blocks, where the token did not exist yet (no code): its first mint is after it. Null when
// the nodes do not answer or do not agree. One small batch instead of reading every log window since block 0.
async function before(token, head, span) {
  const at = [];
  for (let b = span; b < head; b += span) at.push(b);
  if (!at.length) return 0;
  const calls = at.map(b => ['eth_getCode', [token, L.hex(b)]]);
  const got = await Promise.all((URLS.length > 1 ? URLS.slice(0, 2) : URLS).map(u => L.batch(calls, { workers: 1, tries: 2, timeout: 8000, urls: [u] })));
  const has = got.map(r => r.map(c => (c == null ? null : c.length > 2)));
  if (has.some(r => r.some(v => v == null)) || (has[1] && has[0].some((v, i) => v !== has[1][i]))) return null;
  const n = has[0].indexOf(true), none = n < 0 ? at.length : n;
  if (has[0].slice(none).some(v => !v)) return null;     // code that came and went: read everything
  return none ? at[none - 1] : 0;
}
const same = (x, y) => x[0] === y[0] && x[1] === y[1];

// Blocks in [lo, hi] where each wallet moved: {address: {blocks, sent}}. wants = [[address, withBalance]].
async function moves(wants, lo, hi) {
  const edges = wants.flatMap(([a, bal]) => [[a, Math.max(0, lo - 1), bal], [a, hi, bal]]);
  const both = await Promise.all((URLS.length > 1 ? URLS.slice(0, 2) : URLS).map(u => states(edges, [u])));
  if (both.length > 1 && both[0].some((s, k) => !same(s, both[1][k]))) throw new TooMany('the two nodes disagree');
  const out = {};
  let open = [];
  wants.forEach(([a, bal], k) => {
    const s0 = both[0][2 * k], s1 = both[0][2 * k + 1];
    out[a] = { blocks: [], sent: s1[0] - s0[0] };
    if (out[a].sent > MAX_MOVES) throw new TooMany('too many transactions: ' + a + ' ' + out[a].sent);
    if (!same(s0, s1)) open.push([a, bal, Math.max(0, lo - 1), s0, hi, s1]);
  });
  while (open.length) {
    const parts = open.length > 60 ? 3 : 8, ask = [], next = [];
    const cuts = open.map(([a, bal, b0, , b1]) => {
      const c = [];
      for (let i = 1; i < parts; i++) { const b = b0 + Math.floor((b1 - b0) * i / parts); if (b > b0 && b < b1 && b !== c[c.length - 1]) c.push(b); }
      c.forEach(b => ask.push([a, b, bal]));
      return c;
    });
    const got = ask.length ? await states(ask) : [];
    let k = 0;
    open.forEach(([a, bal, b0, s0, b1, s1], i) => {
      const pts = [[b0, s0], ...cuts[i].map(b => [b, got[k++]]), [b1, s1]];
      for (let j = 1; j < pts.length; j++) {
        const [p, sp] = pts[j - 1], [q, sq] = pts[j];
        if (sq[0] < sp[0]) throw new TooMany('the state goes backwards');
        if (same(sp, sq)) continue;
        if (q - p === 1) out[a].blocks.push(q); else next.push([a, bal, p, sp, q, sq]);
      }
      if (out[a].blocks.length > MAX_MOVES * 2) throw new TooMany('too many moves');
    });
    open = next;
  }
  return out;
}

// Rows [block, from, to, value, place] of the ETH sent by the wallets, and received by those asked with the balance.
async function rowsOf(wants, lo, hi) {
  const mv = await moves(wants, lo, hi);
  const nums = [...new Set(Object.values(mv).flatMap(m => m.blocks))].sort((a, b) => a - b);
  const res = await L.batch(nums.map(n => ['eth_getBlockByNumber', [L.hex(n), true]]), { size: 25, workers: 6, timeout: 12000 });
  if (res.some(b => b == null)) throw new L.Incomplete('blocks missing');
  const blocks = new Map(nums.map((n, i) => [n, res[i].transactions || []]));
  const rows = [], from = new Set(wants.map(w => w[0])), into = new Set(wants.filter(w => w[1]).map(w => w[0]));
  for (const [a] of wants) {
    // Every transaction the nonce counts must be in the blocks found (an EIP-7702 authorization counts too, without being one).
    let seen = 0, auth = false;
    for (const n of mv[a].blocks) for (const tx of blocks.get(n)) { if (lc(tx.from) === a) seen++; if (tx.type === '0x4') auth = true; }
    if (seen > mv[a].sent || (seen < mv[a].sent && !auth)) throw new TooMany('transactions missing');
  }
  for (const n of nums) blocks.get(n).forEach((tx, i) => {
    const f = lc(tx.from), t = lc(tx.to), v = tx.value || '0x0';
    if (t && (from.has(f) || into.has(t)) && L.big(v) >= BigInt(D.DUST_WEI)) rows.push([n, f, t, v, i]);
  });
  return rows;
}

// The rows the ETH graph needs: seeds, the wallets they paid (2 hops) and the wallets that paid the dev. Resumable: false = out of time.
async function scan(dp, ctx, { seeds, kinds, nonces }) {
  const q = dp.fast || (dp.fast = { step: 0, todo: dp.devOnly ? [[dp.dev, true]] : [...new Set([dp.dev, ...seeds])].map(a => [a, a === dp.dev]), done: [], rows: [], tries: 0 });
  const infra = new Set(dp.infra), of = dp.hi - dp.lo + 1;
  for (;;) {
    while (q.todo.length) {
      if (ctx.deadline.over(15000)) return false;
      if (++q.tries > 4) throw new TooMany('no progress');
      if (ctx.save) ctx.save();
      const part = q.todo.slice(0, q.step ? GROUP : 4);
      q.rows.push(...await rowsOf(part, dp.lo, dp.hi));
      q.done.push(...part.map(w => w[0]));
      q.todo = q.todo.slice(part.length);
      q.tries = 0;
      dp.scanned = Math.round(of * Math.min(0.97, (q.step + q.done.length / (q.done.length + q.todo.length)) / 3));
      if (ctx.save) ctx.save();
    }
    if (dp.devOnly || q.step >= D.ETH_HOPS) break;
    // Who comes next: paid by a seed (or by a side wallet that is not a service), and whoever paid the dev.
    const done = new Set(q.done), next = new Set(), out = {};
    for (const [, f, t] of q.rows) (out[f] || (out[f] = new Set())).add(t);
    for (const [, f, t] of q.rows) {
      const paid = done.has(f) && !(q.funders || []).includes(f) && (seeds.includes(f) || out[f].size <= D.SERVICE_FANOUT) ? t : null;
      for (const a of [paid, q.step === 0 && t === dp.dev && !seeds.includes(f) ? f : null]) if (a && !done.has(a) && !infra.has(a) && !L.BURN.has(a)) next.add(a);
    }
    if (next.size > MAX_WALLETS) throw new TooMany('too many wallets');
    if (ctx.deadline.over(15000)) return false;
    const k = await kinds([...next]), eoas = [...next].filter(a => k[a] === 'eoa');
    const n = eoas.length ? await nonces(eoas) : {};
    if (q.step === 0) {
      const paid = new Set(q.rows.filter(r => seeds.includes(r[1])).map(r => r[2]));
      q.funders = eoas.filter(a => !paid.has(a));
    }
    q.todo = eoas.filter(a => (n[a] || 0) < D.SERVICE_NONCE).map(a => [a, false]);
    q.step++;
  }
  const uniq = new Map(q.rows.map(r => [r[0] + ':' + r[4], r]));
  dp.rows = [...uniq.values()].sort((a, b) => a[0] - b[0] || a[4] - b[4]).map(r => r.slice(0, 4));
  if (dp.devOnly) dp.rows = dp.rows.filter(r => r[1] === dp.dev || r[2] === dp.dev);
  dp.scanned = of;
  dp.fast = undefined;
  dp.method = 'state';
  return true;
}

module.exports = { before, scan, moves, rowsOf, states, TooMany, URLS };
