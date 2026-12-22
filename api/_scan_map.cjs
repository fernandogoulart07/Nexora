'use strict';
// CARTEIRA DO DEV for the tokens the community scans (22/12/2026, owner: a rejected token must build the bubble map of its
// dev's wallet). Port of scripts/radar/dev_map.py for the queue worker: the same facts, the same file format, so the page
// draws it with the same screen (scripts/dev_wallet.js). Resumable: each part is saved in s.mp and goes on in the next tick.
const L = require('./_scan_lib.cjs');
const DATA = require('./_scan_data.json');

const D = DATA.deep;
const MAX_EVENTS = 200, MAX_LOOKUPS = 16, MAX_ROWS = 300;
const PONS = '0x134216de473810945cd63d6c874e7a5c42e64ced';
const PONS_CREATED = '0x842c5bda411a0e2bd89d5c6ff6127908991b5ace838b8ffea29341800846f331';
const PONS_START = 120000000;
const KNOWN = { [L.A.WETH]: 'WETH', [L.A.USDG]: 'USDG', [L.A.POOL_MANAGER]: 'Uniswap v4', [PONS]: 'Pons' };
const lc = a => String(a || '').toLowerCase();
const rnd = (v, d) => Math.round(v * 10 ** d) / 10 ** d;
const units = (raw, dec) => Number(raw) / 10 ** dec;
const eth = v => rnd(units(L.big(v || '0x0'), 18), 6);
const data = lg => L.big(lg.data === '0x' || !lg.data ? '0x0' : lg.data);
function pct(raw, total) {
  if (!total || raw == null) return null;
  const v = rnd(100 * Number(raw) / Number(total), 4);
  return raw > 0n && v === 0 ? 0.0001 : v;                 // a tiny move is never shown as 0%
}
function complete(list, what) {
  if (list.some(x => x == null)) throw new L.Incomplete(what + ' missing');
  return list;
}
async function receipts(hashes) {
  const list = [...new Set(hashes)];
  const res = complete(await L.batch(list.map(h => ['eth_getTransactionReceipt', [h]]), { workers: 3 }), 'receipt');
  return Object.fromEntries(list.map((h, i) => [h, res[i]]));
}
const received = (rc, wallet) => ((rc && rc.logs) || []).filter(lg => (lg.topics || []).length === 3 && lg.topics[0] === L.T.TRANSFER &&
  L.unpad(lg.topics[2]) === wallet).map(lg => [lc(lg.address), data(lg)]);
const hasSwap = rc => ((rc && rc.logs) || []).some(lg => L.SWAPS.has((lg.topics || [])[0]));
async function symbols(tokens) {
  const list = [...new Set(tokens)];
  const res = list.length ? await L.batch(list.map(t => ['eth_call', [{ to: t, data: '0x95d89b41' }, 'latest']]), { workers: 2, tries: 2 }) : [];
  return Object.fromEntries(list.map((t, i) => [t, L.cleanSymbol(L.decodeString(res[i]))]));
}

// The ETH the dev sent or received around the launch. The window read keeps no hashes: the few blocks are read again.
async function ethRows(rows, dev) {
  const cut = rows.slice(0, MAX_ROWS), blocks = [...new Set(cut.map(r => r[0]))];
  const res = complete(await L.batch(blocks.map(b => ['eth_getBlockByNumber', [L.hex(b), true]]), { size: 20, workers: 4 }), 'block');
  const out = [];
  res.forEach((b, i) => {
    for (const tx of b.transactions || []) {
      const f = lc(tx.from), t = lc(tx.to);
      if ((f === dev || t === dev) && f !== t && t && L.big(tx.value || '0x0') >= BigInt(D.DUST_WEI)) out.push([blocks[i], f, t, tx.value, tx.hash]);
    }
  });
  return out;
}

async function core(job, ctx, rows, members, soldIn) {
  const s = job.s, d = s.dev, mint = d.mint, dev = mint.signer, token = job.address, head = s.head;
  const lo = s.mp.lo, total = s.meta && s.meta.supply ? BigInt(s.meta.supply) : null, me = L.pad(dev);
  const opt = a => ({ address: a, span: D.TOKEN_SPAN, deadline: ctx.deadline, memo: s.memo || (s.memo = {}) });
  let tok = [...await L.logs(mint.block, head, [L.T.TRANSFER, me], opt(token)), ...await L.logs(mint.block, head, [L.T.TRANSFER, null, me], opt(token))];
  let erc = [];
  for (const a of [L.A.WETH, L.A.USDG]) {
    erc.push(...await L.logs(lo, head, [L.T.TRANSFER, me], opt(a)), ...await L.logs(lo, head, [L.T.TRANSFER, null, me], opt(a)));
  }
  const byPlace = (a, b) => L.int(a.blockNumber) - L.int(b.blockNumber) || L.int(a.logIndex) - L.int(b.logIndex);
  tok = tok.filter(lg => lg.topics.length === 3).sort(byPlace);
  erc = erc.filter(lg => lg.topics.length === 3).sort(byPlace);
  const dropped = Math.max(0, tok.length - MAX_EVENTS);
  tok = tok.slice(-MAX_EVENTS);
  erc = erc.slice(-MAX_EVENTS);
  const eths = await ethRows(rows, dev);
  const rc = await receipts([mint.tx, ...eths.filter(r => r[1] === dev).map(r => r[4]), ...tok.map(l => l.transactionHash), ...erc.map(l => l.transactionHash)]);
  const [usdg, mtx] = await L.batch([['eth_call', [{ to: L.A.USDG, data: '0x313ce567' }, 'latest']], ['eth_getTransactionByHash', [mint.tx]]], { workers: 1 });
  const usdgDec = usdg && usdg.length > 2 ? L.int(usdg) : 6;
  const events = [];
  const mineOf = h => received(rc[h], dev).filter(x => x[0] === token).reduce((a, x) => a + x[1], 0n);
  for (const [b, f, t, v, h] of eths) {
    const e = { b, tx: h, a: t, eth: eth(v) };
    if (t === dev) { events.push({ k: 'eth_in', ...e, a: f }); continue; }
    const back = received(rc[h], dev), mine = mineOf(h);
    if (h === mint.tx) events.push({ k: 'launch', ...e, pct: mine ? pct(mine, total) : null });
    else if (mine) events.push({ k: 'buy', ...e, pct: pct(mine, total) });
    else if (t === L.A.WETH) events.push({ k: 'wrap', ...e });
    else if (back.length && ![L.A.WETH, L.A.USDG].includes(back[0][0])) events.push({ k: 'buy_other', ...e, tk: back[0][0] });
    else events.push({ k: t in members ? 'fund' : 'eth_out', ...e });
  }
  if (!events.some(e => e.k === 'launch')) {              // a launch paid with no ETH: still the launch
    const mine = mineOf(mint.tx);
    events.push({ k: 'launch', b: mint.block, tx: mint.tx, a: lc(mtx && mtx.to) || mint.factory || token, eth: eth(mtx && mtx.value), pct: mine ? pct(mine, total) : null });
  }
  const tokTx = new Set(tok.map(l => l.transactionHash)), paid = new Set(events.filter(e => e.k === 'launch' || e.k === 'buy').map(e => e.tx));
  for (const lg of tok) {
    const f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]), h = lg.transactionHash, raw = data(lg), r = rc[h];
    if (f === t || (t === dev && paid.has(h))) continue;   // the token of a buy already counted with the ETH it cost
    let k;
    if (t === dev) k = h === mint.tx ? 'launch_tok' : hasSwap(r) ? 'tok_buy' : f === L.A.NATIVE ? 'tok_mint' : 'tok_in';
    else k = L.BURN.has(t) ? 'burn' : soldIn(r, dev) ? 'sell' : t in members ? 'tok_side' : 'tok_out';
    events.push({ k, b: L.int(lg.blockNumber), tx: h, a: t === dev ? f : t, pct: pct(raw, total) });
  }
  const wraps = new Set(events.filter(e => e.k === 'wrap').map(e => e.tx)), grouped = {};
  for (const lg of erc) {
    const h = lg.transactionHash;
    if (tokTx.has(h) || paid.has(h) || wraps.has(h)) continue;
    const f = L.unpad(lg.topics[1]), t = L.unpad(lg.topics[2]), weth = lc(lg.address) === L.A.WETH, side = t === dev ? 'in' : 'out', swap = hasSwap(rc[h]);
    const g = [h, side, weth, ...(swap ? [] : [f, t])].join();
    if (weth && side === 'in' && !swap && /^0x0{40}$/.test(f)) {      // ETH wrapped from a smart wallet (as in dev_map.py)
      events.push({ k: 'wrap', b: L.int(lg.blockNumber), tx: h, a: L.A.WETH, eth: rnd(units(data(lg), 18), 6) });
      continue;
    }
    if (!grouped[g]) {
      events.push(grouped[g] = { k: (swap ? 'swap_' : weth ? 'weth_' : 'usdg_') + side, b: L.int(lg.blockNumber), tx: h, a: side === 'in' ? f : t, asset: weth ? 'WETH' : 'USDG', amt: 0 });
    }
    grouped[g].amt += units(data(lg), weth ? 18 : usdgDec);
    if (swap && (f === L.A.POOL_MANAGER || t === L.A.POOL_MANAGER)) grouped[g].a = L.A.POOL_MANAGER;
  }
  for (const g of Object.values(grouped)) g.amt = rnd(g.amt, g.asset === 'WETH' ? 6 : 2);
  // Sales by the wallets of the dev's group.
  const seen = new Set(events.filter(e => e.k === 'sell').map(e => e.tx));
  const sales = [...((s.deep || {}).sold || []), ...(d.sold || [])].filter(x => x.wallet && x.wallet !== dev && x.tx && x.via !== 'lp' && x.via !== 'rug');      // liquidity taken out is not a sale
  const side = {};
  for (const x of sales) {
    const h = x.tx.split(':')[0];
    if (!seen.has(h)) { seen.add(h); side[h] = x; }
  }
  const hs = Object.keys(side);
  const sr = hs.length ? await receipts(hs) : {};
  for (const h of hs) {
    const w = side[h].wallet, m = members[w];
    const raw = sr[h].logs.filter(lg => lc(lg.address) === token && (lg.topics || []).length === 3 && L.unpad(lg.topics[1]) === w).reduce((a, lg) => a + data(lg), 0n);
    events.push({ k: 'side_sell', b: L.int(sr[h].blockNumber), tx: h, a: w, pct: pct(raw, total), via: m && m.via !== 'seed' ? m.via : 'token' });
    if (!m) members[w] = { via: 'token', hop: 1 };
  }
  // ETH paid in the later buys (the value of the transaction; a buy paid in WETH shows none).
  const late = [...new Set(events.filter(e => e.k === 'tok_buy').map(e => e.tx))];
  const ltx = late.length ? await L.batch(late.map(h => ['eth_getTransactionByHash', [h]]), { workers: 3 }) : [];
  for (const e of events) if (e.k === 'tok_buy') {
    const tx = ltx[late.indexOf(e.tx)];
    if (tx && lc(tx.from) === dev && L.big(tx.value || '0x0') > 0n) e.eth = eth(tx.value);
  }
  return { events, dropped, members, cut: rows.length > MAX_ROWS };
}

async function places(job, c) {
  const s = job.s, mint = s.dev.mint, dev = mint.signer, token = job.address, total = s.meta && s.meta.supply ? BigInt(s.meta.supply) : null;
  const services = new Set((s.deep || {}).services || []);
  const side = Object.entries(c.members).filter(([a]) => a !== dev).map(([a, m]) => ({ a, via: m.via === 'seed' ? 'token' : m.via,
    from: m.from || (m.hop === 1 ? dev : null), eth: m.eth ?? null, b: m.block ?? null, tx: m.tx || null }));
  const addrs = [...new Set([...c.events.map(e => e.a), ...side.map(x => x.a), ...side.map(x => x.from)])].filter(a => a && a !== dev && !L.BURN.has(a));
  const kinds = await L.codeKinds(addrs), eoas = addrs.filter(a => kinds[a] === 'eoa');
  const nn = eoas.length ? await L.batch(eoas.map(a => ['eth_getTransactionCount', [a, 'latest']]), { workers: 3 }) : [];
  const bals = await L.batch([dev, ...side.map(x => x.a)].map(a => ['eth_call', [{ to: token, data: '0x70a08231' + a.slice(2).padStart(64, '0') }, 'latest']]), { workers: 3 });
  side.forEach((x, i) => { x.pct = bals[i + 1] ? pct(L.big(bals[i + 1]), total) : null; });
  const nodes = {};
  for (const a of addrs) {
    const i = eoas.indexOf(a), n = i >= 0 && nn[i] ? L.int(nn[i]) : null;
    nodes[a] = { k: a in c.members ? 'side' : services.has(a) || (n != null && n >= D.SERVICE_NONCE) ? 'service' : kinds[a] === 'contract' ? 'contract' : 'wallet' };
    if (n != null) nodes[a].n = n;
    const label = KNOWN[a] || (a === token && s.meta && s.meta.symbol) || (a === mint.factory && 'launchpad');
    if (label) nodes[a].l = label;
  }
  for (const e of c.events) {
    if (e.k === 'tok_out') e.k = nodes[e.a] && nodes[e.a].k === 'contract' ? 'tok_contract' : 'tok_wallet';
    if (L.BURN.has(e.a)) nodes[e.a] = nodes[e.a] || { k: 'burn' };
  }
  // Who already launched tokens on Pons: the dev, then who sent him money (biggest first), his funder's wallets, the later senders.
  const ins = c.events.filter(e => ['eth_in', 'usdg_in', 'weth_in'].includes(e.k) && !L.BURN.has(e.a))
    .sort((x, y) => (x.b >= mint.block) - (y.b >= mint.block) || (y.eth || y.amt || 0) - (x.eth || x.amt || 0));
  const look = [dev, ...ins.filter(e => e.b < mint.block).map(e => e.a), ...side.filter(x => x.via === 'funder' || x.via === 'sibling').map(x => x.a),
    ...ins.filter(e => e.b >= mint.block).map(e => e.a)];
  return { side, nodes, held: bals[0] ? pct(L.big(bals[0]), total) : null,
    look: [...new Set(look)].filter(a => a === dev || kinds[a] === 'eoa').slice(0, MAX_LOOKUPS), launches: {} };
}

async function closing(job, c, p) {
  const s = job.s, mint = s.dev.mint, dev = mint.signer, token = job.address, { lo, hi } = s.mp;
  const others = a => (p.launches[a] || []).filter(t => t !== token);
  const mine = others(dev);
  const names = await symbols([...c.events.filter(e => e.tk).map(e => e.tk), ...Object.keys(p.launches).flatMap(a => others(a).slice(-6))]);
  const label = t => names[t] || t.slice(0, 8);
  for (const a of Object.keys(p.launches)) if (a !== dev && p.nodes[a] && others(a).length) {
    p.nodes[a].lc = others(a).length;
    p.nodes[a].lt = others(a).slice(-6).map(label);
  }
  const times = await L.blockTimes([...c.events.map(e => e.b), ...p.side.map(x => x.b).filter(Boolean), mint.block, lo, hi]);
  for (const e of c.events) { e.ts = times[e.b] ?? null; if (e.tk) e.sym = names[e.tk] || null; }
  for (const x of p.side) x.ts = x.b ? times[x.b] ?? null : null;
  c.events.sort((a, b) => a.b - b.b || (a.tx < b.tx ? -1 : 1));
  const [bal, nonce] = await L.batch([['eth_getBalance', [dev, 'latest']], ['eth_getTransactionCount', [dev, 'latest']]], { workers: 1 });
  const dp = s.deep || {}, sym = (s.meta || {}).symbol;
  return {
    v: 1, token, sym: '$' + String(sym || token.slice(0, 8)).replace(/^\$/, ''), dev, builtAt: Math.round(Date.now() / 1000), head: s.head,
    launch: { b: mint.block, ts: times[mint.block] ?? null, tx: mint.tx, factory: mint.factory || null },
    win: { lo, hi, loTs: times[lo] ?? null, hiTs: times[hi] ?? null, pre: D.PRE_HOURS, post: D.POST_HOURS },
    now: { eth: bal ? eth(bal) : null, nonce: nonce ? L.int(nonce) : null, pct: p.held },
    deep: { status: dp.status || null, holdPct: dp.holdPct ?? null, linked: dp.linked ?? null },
    sold: c.events.filter(e => e.k === 'sell').length, sideSold: c.events.filter(e => e.k === 'side_sell').length, dropped: c.dropped,
    events: c.events, side: p.side, nodes: p.nodes, devLaunches: { n: mine.length, sym: mine.slice(-6).map(label) },
  };
}

// One tick of the map. `rows` = the dev's ETH moves of the launch window. Returns 'more' or the finished map.
async function step(job, ctx, rows, win, soldIn) {
  const s = job.s, mp = s.mp || (s.mp = { lo: win.lo, hi: win.hi });
  if (!mp.core) {
    if (ctx.deadline.over(25000)) return 'more';
    const members = JSON.parse(JSON.stringify((s.deep && s.deep.members && Object.fromEntries(Object.entries(s.deep.members).slice(0, D.MAX_MEMBERS + 1))) ||
      Object.fromEntries(Object.entries(s.dev.cluster).map(([a, hop]) => [a, { via: 'seed', hop }]))));
    mp.core = await core(job, ctx, rows, members, soldIn);
    delete s.memo;
    if (ctx.save) ctx.save();
  }
  if (!mp.places) {
    if (ctx.deadline.over(15000)) return 'more';
    mp.places = await places(job, mp.core);
    if (ctx.save) ctx.save();
  }
  const p = mp.places;
  for (const a of p.look) {
    if (p.launches[a]) continue;
    if (ctx.deadline.over(8000)) return 'more';
    const got = await L.logs(PONS_START, s.head, [PONS_CREATED, null, L.pad(a)], { address: PONS, span: D.TOKEN_SPAN, deadline: ctx.deadline });
    p.launches[a] = [...new Set(got.sort((x, y) => L.int(x.blockNumber) - L.int(y.blockNumber)).map(lg => L.unpad(lg.topics[1])))];
  }
  if (ctx.deadline.over(10000)) return 'more';
  return closing(job, mp.core, p);
}

module.exports = { step, core, pct };
