'use strict';
// Tests of the real scan (Fase AG): queue order, positions, locks, limits, timeouts, and the pure parts of the token and
// wallet analysis. No network: the queue runs on an in-memory Redis and fake analysis modules.
//   node --test risk-intelligence/scan-queue.test.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { createMockRedis } = require('./scan-mock-redis.cjs');

const API = path.join(__dirname, '..', 'api');
const L = require(path.join(API, '_scan_lib.cjs'));
const Q = require(path.join(API, '_scan_queue.cjs'));
const TOKEN = require(path.join(API, '_scan_token.cjs'));
const WALLET = require(path.join(API, '_scan_wallet.cjs'));
const DATA = require(path.join(API, '_scan_data.json'));

const A = n => '0x' + String(n).padStart(40, '0');

async function withQueue(fn, fake) {
  const redis = createMockRedis();
  const url = await redis.listen();
  const saved = { ...Q.MOD };
  if (fake) Object.assign(Q.MOD, fake);
  try {
    const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' });
    await fn(q, redis);
  } finally {
    Object.assign(Q.MOD, saved);
    await redis.close();
  }
}

// A fake analysis that needs `n` ticks.
const fakeMod = (n = 2, result = { verdict: 'QUARANTINE', passed: false, reasons: ['VOLUME_24H_LOW'] }) => ({
  step: async job => {
    job.s = job.s || { ticks: 0 };
    job.s.ticks++;
    return job.s.ticks >= n ? { done: true, result: { kind: job.kind, address: job.address, ...result } } : { done: false };
  },
  progress: job => (job.s ? job.s.ticks / n : 0),
});

test('queue: first come, first served, with positions and waiting time', async () => {
  await withQueue(async (q, redis) => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: '1.1.1.1' });
    const b = await q.submit({ address: A(2), kind: 'wallet', ip: '2.2.2.2' });
    const c = await q.submit({ address: A(3), kind: 'token', ip: '3.3.3.3' });
    const before = redis.commands;
    let snap = await q.snapshot();
    // Upstash bills per command: a look at the queue costs 6 of them, however many jobs it holds.
    assert.equal(redis.commands - before, 6);
    assert.deepEqual(snap.busy, { work: true, locked: false });
    assert.equal('busy' in JSON.parse(JSON.stringify(snap)), false);
    assert.equal(snap.running, null);
    assert.deepEqual(snap.waiting.map(w => w.id), [a.job.id, b.job.id, c.job.id]);
    assert.deepEqual(snap.waiting.map(w => w.position), [1, 2, 3]);
    assert.equal(snap.waiting[0].startsInSec, 0);
    assert.ok(snap.waiting[2].startsInSec > snap.waiting[1].startsInSec);
    await q.tick(new L.Deadline(20000));
    snap = await q.snapshot();
    assert.equal(snap.running.id, a.job.id);
    assert.equal((await q.status(a.job.id)).position, 0);
    assert.equal((await q.status(b.job.id)).position, 1);
    assert.equal((await q.status(c.job.id)).position, 2);
  }, { token: fakeMod(3), wallet: fakeMod(3) });
});

test('queue: one job at a time, state kept between ticks, result saved', async () => {
  await withQueue(async q => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    const b = await q.submit({ address: A(2), kind: 'token', ip: 'y' });
    let r = await q.tick(new L.Deadline(20000));
    assert.equal(r.done, false);
    r = await q.tick(new L.Deadline(20000));
    assert.equal(r.done, true);
    assert.equal(r.more, true);
    const done = await q.status(a.job.id);
    assert.equal(done.status, 'done');
    assert.equal(done.result.verdict, 'QUARANTINE');
    assert.equal((await q.status(b.job.id)).position, 1);
    await q.tick(new L.Deadline(20000));
    assert.equal((await q.snapshot()).running.id, b.job.id);
    const snap = await q.snapshot();
    assert.equal(snap.recent[0].id, a.job.id);
    assert.deepEqual(snap.recent[0].result.reasons, ['VOLUME_24H_LOW']);
  }, { token: fakeMod(2) });
});

test('queue: the same address returns the job already there', async () => {
  await withQueue(async q => {
    const a = await q.submit({ address: A(7), kind: 'token', ip: 'x' });
    const b = await q.submit({ address: A(7), kind: 'token', ip: 'z' });
    assert.equal(b.reused, true);
    assert.equal(b.job.id, a.job.id);
    assert.equal((await q.snapshot()).waiting.length, 1);
  }, { token: fakeMod(2) });
});

test('queue: a tick does not run while another holds the lock', async () => {
  await withQueue(async (q, redis) => {
    await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    redis.run(['SET', q.k('lock'), 'other', 'PX', 60000]);
    const r = await q.tick(new L.Deadline(20000));
    assert.equal(r.busy, true);
    assert.equal((await q.snapshot()).running, null);
  }, { token: fakeMod(2) });
});

test('queue: limits per visitor and queue size', async () => {
  await withQueue(async q => {
    for (let i = 0; i < 6; i++) assert.ok((await q.submit({ address: A(100 + i), kind: 'token', ip: '9.9.9.9' })).job);
    assert.equal((await q.submit({ address: A(200), kind: 'token', ip: '9.9.9.9' })).error, 'rate_limited');
    assert.ok((await q.submit({ address: A(201), kind: 'token', ip: '8.8.8.8' })).job);
  }, { token: fakeMod(2) });
});

test('queue: a job that runs too long ends as quarantine, and a crashing one as failed', async () => {
  const slow = { step: async job => { job.s = { t: 1 }; return { done: false }; }, progress: () => 0.5,
    abort: job => ({ kind: job.kind, address: job.address, verdict: 'QUARANTINE', passed: false, reasons: ['SCAN_TIMEOUT'] }) };
  await withQueue(async (q, redis) => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    await q.tick(new L.Deadline(20000));
    const job = JSON.parse(redis.run(['GET', q.k('job:' + a.job.id)]));
    job.startedAt = Date.now() - 60 * 60 * 1000;
    redis.run(['SET', q.k('job:' + a.job.id), JSON.stringify(job)]);
    await q.tick(new L.Deadline(20000));
    const st = await q.status(a.job.id);
    assert.equal(st.status, 'done');
    assert.deepEqual(st.result.reasons, ['SCAN_TIMEOUT']);
  }, { token: slow });
  const crash = { step: async () => { throw new Error('boom'); }, progress: () => 0 };
  await withQueue(async q => {
    const a = await q.submit({ address: A(2), kind: 'token', ip: 'x' });
    for (let i = 0; i < 3; i++) await q.tick(new L.Deadline(20000));
    const st = await q.status(a.job.id);
    assert.equal(st.status, 'done');
    assert.deepEqual(st.result.reasons, ['SCAN_FAILED']);
    assert.equal(st.result.verdict, 'QUARANTINE');
  }, { token: crash });
});

test('queue: preview and production never share a queue', async () => {
  await withQueue(async q => {
    const prod = new Q.Queue(q.store, { VERCEL_ENV: 'production' });
    await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    assert.equal((await prod.snapshot()).waiting.length, 0);
    assert.equal(q.k('blk:1', true), prod.k('blk:1', true));
  }, { token: fakeMod(2) });
});

test('token rules: the same market cuts as the radar (token_gate.market_reasons)', () => {
  const good = { token: A(1), priceUsd: 0.0001, fdv: 200000, marketCap: 200000, liquidity: 30000,
    volume: { h24: 40000, h6: 9000 }, txns: { h1: { buys: 3, sells: 1 }, h6: { buys: 40, sells: 30 } }, change: { m5: 1, h1: -5, h6: 3, h24: 10 },
    drawdownPct: 20 };
  assert.deepEqual(TOKEN.marketReasons(good), []);
  assert.ok(TOKEN.marketReasons({ ...good, fdv: 20e6, marketCap: 20e6 }).includes('VALUATION_ABOVE_MAX'));
  assert.ok(TOKEN.marketReasons({ ...good, liquidity: 3 }).includes('LIQUIDITY_BELOW_MIN'));
  assert.ok(TOKEN.marketReasons({ ...good, txns: { h1: { buys: 0 }, h6: { buys: 40, sells: 30 } } }).includes('NO_BUYS_LAST_60_MIN'));
  assert.ok(TOKEN.marketReasons({ ...good, volume: { h24: 40000, h6: 1200 }, txns: { h1: { buys: 3 }, h6: { buys: 300, sells: 30 } } }).includes('WASH_TRADING'));
  assert.ok(TOKEN.marketReasons({ ...good, change: { h1: -45 } }).includes('PRICE_COLLAPSE'));
  assert.ok(TOKEN.marketReasons({ ...good, drawdownPct: 85 }).includes('DRAWDOWN_ABOVE_MAX'));
  for (const r of ['LIQUIDITY_BELOW_MIN', 'PRICE_COLLAPSE', 'DEV_SIDE_WALLET_SOLD', 'HONEYPOT']) assert.ok(TOKEN.VETO.has(r));
  for (const r of ['VOLUME_24H_LOW', 'VALUATION_ABOVE_MAX', 'GOPLUS_NO_DATA', 'DEEP_INCOMPLETE']) assert.ok(!TOKEN.VETO.has(r));
});

test('token rules: a sale is a transfer out in a swap or paid in WETH / USDG', () => {
  const w = A(5);
  assert.equal(TOKEN.soldIn({ logs: [{ address: A(9), topics: [L.T.SWAP_V4, '0x' + '1'.repeat(64)], data: '0x' }] }, w), true);
  assert.equal(TOKEN.soldIn({ logs: [{ address: L.A.WETH, topics: [L.T.TRANSFER, L.pad(A(9)), L.pad(w)], data: '0x' }] }, w), true);
  assert.equal(TOKEN.soldIn({ logs: [{ address: L.A.WETH, topics: [L.T.TRANSFER, L.pad(w), L.pad(A(9))], data: '0x' }] }, w), false);
  assert.equal(TOKEN.soldIn({ logs: [{ address: A(3), topics: [L.T.TRANSFER, L.pad(w), L.pad(A(9))], data: '0x' }] }, w), false);
});

test('token rules: real sellers outside the dev group', () => {
  const now = Math.floor(Date.now() / 1000);
  const rows = [];
  for (let i = 0; i < 20; i++) rows.push({ at: now - 60, kind: i % 2 ? 'sell' : 'buy', from: A(1000 + i), usd: 10 });
  assert.deepEqual(TOKEN.tradeReasons({ last: now - 60, rows }, new Set()), []);
  assert.ok(TOKEN.tradeReasons({ last: now - 7200, rows }, new Set()).includes('NO_TRADES_LAST_60_MIN'));
  const dev = new Set([A(1001)]);
  assert.ok(TOKEN.tradeReasons({ last: now - 60, rows }, dev).includes('DEV_SOLD'));
  assert.deepEqual(TOKEN.tradeReasons(null, new Set()), ['TRADES_UNAVAILABLE']);
});

// The deep check reads the 4-hour window as a stream and keeps only the rows the ETH graph needs. Whatever the order in
// which wallets show up, the kept rows must include every row a full read would use (seeds, 2 hops, the dev's funders).
test('deep check: the streamed window keeps every row the full graph uses', () => {
  const D = DATA.deep;
  for (let trial = 0; trial < 200; trial++) {
    let seed = trial * 7919 + 1;
    const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
    const dev = A(1), people = Array.from({ length: 40 }, (_, i) => A(10 + i));
    const rows = [];
    for (let i = 0; i < 160; i++) {
      const f = rnd() < 0.15 ? dev : people[Math.floor(rnd() * people.length)];
      let t = rnd() < 0.1 ? dev : people[Math.floor(rnd() * people.length)];
      if (t === f) continue;
      rows.push([1000 + Math.floor(rnd() * 4000), f, t, '0x1']);
    }
    rows.sort((a, b) => a[0] - b[0]);
    // Full graph (all wallets, no services), as eth_cluster sees it.
    const outBy = {};
    for (const r of rows) (outBy[r[1]] || (outBy[r[1]] = [])).push(r);
    const need = new Set([dev]);
    let frontier = [dev];
    for (let hop = 1; hop <= D.ETH_HOPS; hop++) {
      const nxt = [];
      for (const m of frontier) for (const r of outBy[m] || []) if (!need.has(r[2])) { need.add(r[2]); nxt.push(r[2]); }
      frontier = nxt;
    }
    for (const r of rows) if (r[2] === dev) need.add(r[1]);
    const fanOk = Object.values(outBy).every(l => new Set(l.map(r => r[2])).size <= D.SERVICE_FANOUT);
    if (!fanOk) continue;
    const wanted = rows.filter(r => need.has(r[1]) || r[2] === dev);
    // Streamed read in chunks + backfill passes.
    const dp = { lo: 1000, hi: 5000, dev, infra: [], tracked: { [dev]: [0, 0, 'seed'] }, rows: [], fan: {}, back: [], pass: null };
    for (let s = 0; s < 5000; s += 500) TOKEN.eat(dp, rows.filter(r => r[0] >= s && r[0] < s + 500));
    for (let guard = 0; guard < 50; guard++) {
      const todo = dp.back.filter(a => dp.tracked[a] && dp.tracked[a][1] > dp.lo);
      dp.back = [];
      if (!todo.length) break;
      const only = new Set(todo);
      for (let s = 0; s < 5000; s += 500) TOKEN.eat(dp, rows.filter(r => r[0] >= s && r[0] < s + 500), only);
    }
    const kept = new Set(dp.rows.map(r => r.join('|')));
    for (const r of wanted) assert.ok(kept.has(r.join('|')), `trial ${trial}: missing row ${r.join(' ')}`);
  }
});

test('wallet score: same number as wallet_history.py for a scored wallet', () => {
  const st = { closed: 9, wins: 8, x2: 5, closed_multiple: 4.13, entry_delay_min: 0.0, realized_pnl_usd: 6075.29,
    heavy_losses: 0, positions_paid: 9, positions_sold: 9, profit_exits: 7 };
  assert.equal(WALLET.walletScore(st), 93.7);
  assert.equal(WALLET.walletScore({ ...st, closed: 0 }), null);
});

test('wallet pricing: a token priced through WETH legs', () => {
  const tok = A(77);
  const s = { meta: { [tok]: { sym: 'TOK', dec: 18 }, [L.A.WETH]: { sym: 'WETH', dec: 18 }, [L.A.NATIVE]: { sym: 'ETH', dec: 18 } },
    eth: { [String(Math.floor(1700000000 / 3600) * 3600)]: 3000 }, pairs: {}, v4: {} };
  const P = WALLET.makePricer(s);
  // 1000 TOK for 0.5 WETH -> 1.5 US$ each at 3000 US$ / ETH
  assert.equal(P.usdPrice(tok, [[tok, 1000, L.A.WETH, 0.5]], 1700000000), 1.5);
  assert.equal(P.usdPrice(L.A.WETH, [[tok, 1000, L.A.WETH, 0.5]], 1700000000), null);
});

test('scan data: the radar numbers are exported for the server', () => {
  assert.equal(DATA.gate.MAX_FDV, 1000000);
  assert.ok(DATA.policy.min_liquidity_usd > 0);
  assert.equal(DATA.deep.PRE_HOURS, 3);
  assert.ok(Object.keys(DATA.knownTokens).length > 0);
});

test('time limit: a token closed early can never pass, a wallet closed early has no score', () => {
  for (const stage of [0, 2, 4, 5]) {
    const job = { address: A(9), s: { stage, reasons: { market: [], contract: [], trades: [], dev: [], deep: [] }, meta: { symbol: 'X' } } };
    const r = TOKEN.abort(job);
    assert.equal(r.passed, false);
    assert.ok(r.reasons.includes('SCAN_TIMEOUT'));
    assert.notEqual(r.verdict, 'APPROVED');
  }
  const fresh = TOKEN.abort({ address: A(9) });
  assert.equal(fresh.passed, false);
  const w = WALLET.abort({ address: A(9), stage: 'discover' });
  assert.equal(w.score, null);
  assert.equal(w.status, 'NO_DATA');
  assert.deepEqual(w.reasons, ['SCAN_TIMEOUT']);
});

// MANDY AO VIVO: the facts read so far go with ?id= (status), saved after each stage, never with the queue snapshot.
test('live panel: facts saved mid-tick, sent with ?id= only, kept with the result', async () => {
  await withQueue(async q => {
    const a = await q.submit({ address: A(5), kind: 'token', ip: 'x' });
    let mid = null;
    const mod = {
      STAGES: ['one', 'two', 'finish'],
      step: async (job, ctx) => {
        job.s = job.s || { stage: 0 };
        job.s.stage = 1;
        await ctx.saveLive();                               // a stage ended: the public job is saved with the facts so far
        mid = await q.status(job.id);
        job.s.stage = 2;
        await ctx.saveLive();                               // under 4 s later: skipped (one command at most every 4 s)
        return job.s.ticks2 ? { done: true, result: { kind: 'token', address: job.address, verdict: 'QUARANTINE', passed: false, reasons: [] } }
          : (job.s.ticks2 = 1, { done: false });
      },
      progress: job => (job.s ? job.s.stage / 2 : 0),
      live: job => ({ at: ['one', 'two', 'finish'][job.s.stage], seen: job.s.stage }),
    };
    Q.MOD.token = mod;
    await q.tick(new L.Deadline(20000));
    assert.equal(mid.status, 'running');
    assert.equal(mid.stage, 'two');
    assert.deepEqual(mid.live, { at: 'two', seen: 1 });
    const full = await q.status(a.job.id);
    assert.deepEqual(full.live, { at: 'finish', seen: 2 });   // the end of the tick overwrites the mid-tick save
    const snap = await q.snapshot();
    assert.equal('live' in snap.running, false);
    await q.tick(new L.Deadline(20000));
    const done = await q.status(a.job.id);
    assert.equal(done.status, 'done');
    assert.ok(done.live);
    assert.equal('live' in (await q.snapshot()).recent[0], false);
  });
});

test('live panel: token and wallet facts are public numbers only, stage by stage', () => {
  const now = Math.floor(Date.now() / 1000);
  const rows = [];
  for (let i = 0; i < 20; i++) rows.push({ at: now - 60, kind: i % 2 ? 'sell' : 'buy', from: A(2000 + i), usd: 10 });
  const s = {
    stage: TOKEN.STAGES.indexOf('dev'), reasons: { market: [], contract: [], trades: [], dev: [], deep: [] },
    meta: { symbol: 'OVRD', name: 'Overdrive' },
    market: { fdv: 27738, liquidity: 14748, volume: { h24: 42067, h6: 8582 }, txns: { h1: { buys: 21, sells: 12 } }, drawdownPct: 43.6, createdAt: now - 86400, dex: 'uniswap' },
    gp: { holders: 250, tax: [0, 0] }, trades: { last: now - 60, rows },
    dev: { mint: { block: 123, signer: A(77) }, dev: A(77), cluster: { [A(77)]: 1 } },
  };
  let o = TOKEN.live({ s });
  assert.equal(o.at, 'dev');
  assert.equal(o.meta.symbol, 'OVRD');
  assert.equal(o.market.fdv, 27738);
  assert.equal(o.market.buys1h, 21);
  assert.equal(o.contract.holders, 250);
  assert.equal(o.trades.sellers24h, 10);
  assert.deepEqual(o.trades.flags, []);
  assert.equal(o.dev.address, A(77));
  assert.equal(o.dev.done, false);                         // the dev stage is still running: no verdict on the dev yet
  assert.equal('deep' in o, false);
  s.stage = TOKEN.STAGES.indexOf('deep');
  s.dev.devStatus = 'CLEAN'; s.dev.burned = 2;
  s.deep = { phase: 'scan', lo: 100, hi: 140100, scanned: 70000, members: { [A(77)]: { via: 'seed' }, [A(78)]: { via: 'eth' } } };
  o = TOKEN.live({ s });
  assert.deepEqual([o.dev.done, o.dev.status, o.dev.burns], [true, 'CLEAN', 2]);
  assert.deepEqual([o.deep.scanned, o.deep.of, o.deep.found, o.deep.status], [70000, 140000, 1, null]);
  const txt = JSON.stringify(o);
  for (const bad of ['weight', 'peso', 'threshold', 'MIN_', 'MAX_', 'cut']) assert.equal(txt.includes(bad), false, bad);
  // a token that failed before the dev: the side wallets are not checked
  const f = TOKEN.live({ s: { stage: TOKEN.STAGES.indexOf('finish'), skipDeep: 'failed', reasons: { market: ['NO_PAIR'], contract: [], trades: [], dev: [], deep: [] } } });
  assert.deepEqual(f.market.flags, ['NO_PAIR']);
  assert.deepEqual(f.deep, { skipped: true });
  // wallet: what was read so far; the score only comes with the result
  const w = WALLET.live({ s: { stage: WALLET.STAGES.indexOf('meta'), kind: 'eoa', start: 0, end: 1000, cursor: 499, rows: [[0, 0, 0, '0xa'], [0, 0, 0, '0xa'], [0, 0, 0, '0xb']],
    meta: { '0xa': { sym: 'XSTR' }, '0xb': { sym: 'WETH' } }, tokens: ['0xa', '0xb'], txs: [1, 2, 3] } });
  assert.equal(w.at, 'meta');
  assert.equal(w.transfers, 3);
  assert.deepEqual(w.symbols, ['XSTR']);
  assert.equal('score' in w, false);
});
