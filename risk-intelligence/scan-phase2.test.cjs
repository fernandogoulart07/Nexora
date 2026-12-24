'use strict';
// FASE 2 of the scan queue (24/12/2026): what happens to a token that passed. The wallets of the site that really traded it,
// the list of accepted tokens, the dev's map, its seat on the TOP TOKENS list and the messages of the process.
const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs');
const T = require('../api/_scan_token.cjs');
const Q = require('../api/_scan_queue.cjs');
const K = require('../api/_scan_links.cjs');
const MAP = require('../api/_scan_map.cjs');
const { createMockRedis } = require('./scan-mock-redis.cjs');

const A = n => '0x' + n.toString(16).padStart(40, '0');
const TOKEN = A(50), DEV = A(9), POOL = A(77), OTHER = A(5000);
const [W1, W2, W3] = [...K.SITE.keys()];
const pad = a => '0x' + a.slice(2).padStart(64, '0'), hx = n => '0x' + BigInt(n).toString(16), word = v => BigInt.asUintN(256, BigInt(v)).toString(16).padStart(64, '0');
const E18 = 10n ** 18n, now = Math.floor(Date.now() / 1000), HEAD = 1000000;
async function swap(obj, fn) {
  const keep = Object.fromEntries(Object.keys(obj).map(k => [k, L[k]]));
  Object.assign(L, obj);
  try { return await fn(); } finally { Object.assign(L, keep); }
}

test('reading plan: a quiet token whole, a busy one only what reached the wallets of the map, newest first', () => {
  const quiet = K.readPlan(1, 30e6, 1000), busy = K.readPlan(1, 1e6, 500000);
  assert.equal(quiet.mode, 'all');
  assert.equal(quiet.tasks.length, 3);
  assert.equal(busy.mode, 'list');
  for (const p of [quiet, busy]) {
    assert.equal(p.tasks[0][1], p.to);
    assert.equal(p.tasks.at(-1)[0], p.from);
    for (let i = 1; i < p.tasks.length; i++) assert.equal(p.tasks[i][1], p.tasks[i - 1][0] - 1);
  }
});

// A V2 pair TOKEN/WETH, ETH at 2,000 dollars, 1 token = 0.0005 ETH = 1 dollar.
function chain(trades) {
  const logs = [], rc = {};
  let i = 0;
  for (const t of trades) {
    const v = BigInt(t.qty) * E18, eth = v / 2000n, h = '0x' + String(++i).padStart(64, '0'), block = HEAD - 1000 * i;
    const buy = t.to !== undefined, w = buy ? t.to : t.from;
    const tr = { address: TOKEN, topics: [L.T.TRANSFER, pad(buy ? (t.src || POOL) : w), pad(buy ? w : POOL)], data: hx(v), blockNumber: hx(block), logIndex: '0x1', transactionHash: h };
    logs.push(tr);
    const sw = { address: POOL, topics: [L.T.SWAP_V2, pad(OTHER), pad(w)], logIndex: '0x2',
      data: '0x' + (buy ? [0n, eth, v, 0n] : [v, 0n, 0n, eth]).map(word).join('') };
    rc[h] = { status: '0x1', from: t.signer || w, blockNumber: hx(block), gasUsed: '0x1', effectiveGasPrice: '0x1', logs: t.airdrop ? [tr] : [tr, sw] };
  }
  const calls = { logs: 0 };
  return { calls, rc, fake: {
    logs: async (lo, hi, topics) => { calls.logs++; return logs.filter(l => { const b = L.int(l.blockNumber); const f = topics[1], to = topics[2];
      return b >= lo && b <= hi && (!f || l.topics[1] === f) && (!to || [].concat(to).includes(l.topics[2])); }); },
    batch: async reqs => reqs.map(([m, p]) => {
      if (m === 'eth_getTransactionReceipt') return rc[p[0]];
      if (m === 'eth_getBlockByNumber') return { timestamp: hx(now - 3600), number: p[0] };
      const d = p[0].data, to = p[0].to;
      if (to === POOL && d.startsWith('0x0dfe1681')) return pad(TOKEN);
      if (to === POOL && d.startsWith('0xd21220a7')) return pad(L.A.WETH);
      if (d.startsWith('0x70a08231')) return hx(trades.filter(t => t.hold && L.pad(t.to).slice(2) === d.slice(10)).reduce((a, t) => a + BigInt(t.hold) * E18, 0n));
      if (d.startsWith('0x313ce567')) return '0x12';
      return '0x';
    }),
    blockTimes: async list => Object.fromEntries(list.map(b => [b, now - 3600])),
    fetchJson: async url => { if (String(url).includes('geckoterminal')) throw new Error('429'); return [{ baseToken: { address: L.A.WETH }, priceUsd: '2000', liquidity: { usd: 1e6 } }]; },
  } };
}
async function links(trades, extra = {}) {
  const c = chain(trades), k = { from: 1, to: HEAD };
  await swap(c.fake, async () => {
    for (let n = 0; n < 5; n++) if (await K.step(TOKEN, k, { est: 1000, price: 1, liquidity: 50000, ...extra }, { deadline: new L.Deadline(60000), store: null, k: x => x }) !== 'more') break;
  });
  return k;
}

test('links: only trades the wallet signed, with 20 dollars or more; an airdrop or dust never links it', async () => {
  const k = await links([{ to: W1, qty: 100, hold: 60 }, { from: W1, qty: 40 }, { to: W2, qty: 500, airdrop: true, hold: 500 },
    { to: W3, qty: 5 }, { to: OTHER, qty: 900 }, { to: W2, qty: 300, signer: OTHER }]);
  assert.equal(k.done, 1);
  assert.equal(k.touched, 3);
  assert.deepEqual(k.links.map(x => x.a), [W1]);
  const x = k.links[0];
  assert.ok(Math.abs(x.u - 100) < 0.5 && Math.abs(x.s - 40) < 0.5 && Math.abs(x.h - 60) < 0.5, JSON.stringify(x));
  assert.equal(x.b, 1);
  assert.equal(x.n, 1);
});

test('links: what a wallet holds is never worth more than the pool can pay', async () => {
  const k = await links([{ to: W1, qty: 100000, hold: 100000 }], { liquidity: 2500 });
  assert.equal(k.links[0].h, 2500);
});

test('links: no wallet of the site in the token = an empty list, not an error', async () => {
  const k = await links([{ to: OTHER, qty: 900 }]);
  assert.deepEqual(k.links, []);
  assert.equal(k.touched, 0);
});

test('seat on the list: more wallets of the site and holding it go up, the server list decides the place', () => {
  const m = { fdv: 20000, volume: { h24: 10000 }, txns: { h1: { buys: 5, sells: 2 } }, createdAt: now - 10 * 86400 };
  const l = (a, h) => ({ a, u: 100, h, at: now - 3600 });
  const none = K.relevance(m, []), some = K.relevance(m, [l(W1, 0), l(W2, 0)]), held = K.relevance(m, [l(W1, 50), l(W2, 50)]);
  assert.ok(none < some && some < held);
  const scale = [30, 20, 10, 5, 1];
  assert.ok(K.radarPlace(25, scale) > 0 && K.radarPlace(25, scale) < 1);
  assert.ok(K.radarPlace(26, scale) < K.radarPlace(25, scale));
  const top = { list: Array.from({ length: 14 }, (_, i) => ({ token: A(100 + i), o: i * 5, mk: i === 3 ? 0 : 1 })) };
  assert.deepEqual(K.seat(top, TOKEN, 12), { p: 4, n: 14, top: 10 });
  assert.deepEqual(K.seat(top, TOKEN, 999), { p: 14, n: 14, top: 10 });
});

// ---------------------------------------------------------------- the whole phase 2 of a job
const passedJob = auto => ({ id: 'j1', address: TOKEN, auto, ts: {}, s: {
  stage: T.STAGES.indexOf('links'), meta: { symbol: 'ABC', supply: '1000000' }, head: HEAD,
  market: { pool: POOL, priceUsd: 1, fdv: 50000, liquidity: 9000, volume: { h24: 40000, h6: 9000 }, txns: { h1: { buys: 3, sells: 1 }, h24: { buys: 90, sells: 60 } }, change: {}, createdAt: now - 86400 },
  trades: { last: now - 30, rows: Array.from({ length: 40 }, (_, i) => ({ at: now - 60, kind: i % 2 ? 'sell' : 'buy', from: A(2000 + i), usd: 20 })) },
  reasons: { market: [], contract: [], trades: [], dev: [], deep: [] },
  dev: { status: 'DONE', devStatus: 'CLEAN', dev: DEV, mint: { signer: DEV, block: 500, tx: '0xm' }, cluster: { [DEV]: 0 }, sold: [], moved: [], burned: 0 },
  deep: { status: 'CLEAN', linked: 0, devRows: [] },
} });
async function play(job, trades, top) {
  const c = chain(trades), cmds = [], step = MAP.step;
  MAP.step = async () => ({ token: TOKEN, dev: DEV, builtAt: '2026-12-24', events: [{ k: 'launch' }, { k: 'burn' }], side: [] });
  const ctx = { deadline: new L.Deadline(60000), k: x => 'nx:' + x, readTop: async () => top, store: { cmd: async (...a) => { cmds.push(a); return null; } } };
  try {
    return await swap(c.fake, async () => { for (let n = 0; n < 6; n++) { const r = await T.step(job, ctx); if (r.done) return { r: r.result, cmds }; } });
  } finally { MAP.step = step; }
}

test('phase 2: every accepted token (also the hourly ones) is linked, listed, mapped and seated, with its messages', async () => {
  for (const auto of [false, true]) {
    const job = passedJob(auto), top = { list: [{ token: A(100), o: -5, mk: 1 }], rejected: [] };
    const { r, cmds } = await play(job, [{ to: W1, qty: 100, hold: 60 }], top);
    assert.equal(r.passed, true);
    assert.equal(r.verdict, 'QUARANTINE');
    assert.deepEqual(r.phase2.links.map(x => x.a), [W1]);
    assert.equal(r.phase2.place.st, 'fit');
    assert.equal(r.phase2.place.p, 2);
    assert.ok(r.map && r.map.at);
    assert.ok(cmds.some(c => c[0] === 'SET' && c[1] === 'nx:map:' + TOKEN));
    const acc = cmds.filter(c => c[0] === 'HSET' && c[1] === 'nx:acc');
    assert.equal(acc.length, 3);                                 // on the list first, then the wallets and the dev map as they are known
    assert.equal(JSON.parse(acc[0][3]).links.length, 0);
    assert.equal(JSON.parse(acc[1][3]).links[0].a, W1);
    const all = JSON.parse(acc[2][3]);
    assert.equal(all.links[0].a, W1);
    assert.equal(all.map, r.map.at);
    assert.equal(all.dv, r.dev.address);
    assert.equal(all.at, Math.floor(job.s.p2));
    assert.deepEqual(job.log.map(x => x.c), ['p2', 'add', 'links0', 'link', 'links', 'map', 'place']);
    const lv = T.live(job);
    assert.equal(lv.p2, 1);
    assert.deepEqual(lv.ph.slice(6).map(p => p.st), ['ok', 'ok', 'ok']);
    assert.equal(lv.f.lk.n, 1);
  }
});

test('phase 2: a token that did not pass has none of it', async () => {
  const job = passedJob(true);
  job.s.reasons.market = ['VOLUME_24H_LOW'];
  const { r, cmds } = await play(job, [], null);
  assert.equal(r.passed, false);
  assert.equal(r.phase2, undefined);
  assert.equal(r.mapWhy, null);
  assert.ok(!cmds.some(c => c[1] === 'nx:acc'));
  assert.ok(!(job.log || []).some(x => ['p2', 'links', 'place'].includes(x.c)));
  assert.equal(T.live(job).p2, undefined);
});

test('phase 2: running out of time in it keeps the verdict, and the minutes it takes never turn a pass into a fail', () => {
  const job = passedJob(false);
  Object.assign(job.s, { p2: now - 3000, lk: { done: 1, links: [] } });
  job.s.trades.last = now - 3000 - 50 * 60;                       // 50 min old when it passed, more than an hour now
  const r = T.abort(job);
  assert.equal(r.passed, true);
  assert.equal(r.mapWhy, 'analysis timed out');
});

test('phase 2: a token the server had already put out for good is not offered a seat', async () => {
  const job = passedJob(false);
  const { r } = await play(job, [], { list: [], rejected: [{ token: TOKEN, rk: 'perm', why: ['DEV_SOLD'] }] });
  assert.deepEqual(r.phase2.place, { st: 'gone', why: ['DEV_SOLD'] });
});

test('messages: each phase of the filter says how it really ended (a clean dev is never "not finished")', async () => {
  const job = passedJob(false);
  job.s.stage = T.STAGES.indexOf('deep');
  await play(job, [{ to: W1, qty: 100, hold: 60 }], null).catch(() => {});
  const deep = job.log.find(x => x.c === 'deep');
  assert.equal(deep.f.st, 'ok');
  assert.equal(deep.f.lk, 0);
});

test('messages: a repeated step does not say the same thing twice, and the list never grows without end', () => {
  const job = {};
  T.say(job, null, 'market', { st: 'ok' }); T.say(job, null, 'market', { st: 'ok' }); T.say(job, null, 'market', { st: 'no' });
  assert.equal(job.log.length, 2);
  for (let i = 0; i < 100; i++) T.say(job, null, 'x', { i });
  assert.equal(job.log.length, 40);
});

test('accepted list: newest first, old entries leave, one read per look', async () => {
  const redis = createMockRedis(), url = await redis.listen();
  try {
    const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' });
    const put = (n, at) => q.cmd('HSET', q.k('acc'), A(n), JSON.stringify({ sym: 'T' + n, at, links: [] }));
    await put(1, now - 60); await put(2, now - 10); await put(3, now - 8 * 86400);
    const r = await q.passed();
    assert.deepEqual(r.tokens.map(x => x.token), [A(2), A(1)]);
    assert.equal((await q.cmd('HGETALL', q.k('acc'))).length, 4);
  } finally { await redis.close(); }
});
