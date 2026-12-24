'use strict';
// Tests of the real scan (Fase AG): queue order, positions, locks, limits, timeouts, and the pure parts of the token and
// wallet analysis. No network: the queue runs on an in-memory Redis and fake analysis modules.
//   node --test risk-intelligence/scan-queue.test.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { createMockRedis } = require('./scan-mock-redis.cjs');
process.env.SCAN_LIVE_MS = '40';                 // the live save of a running job, fast enough to see inside a test tick

const API = path.join(__dirname, '..', 'api');
const L = require(path.join(API, '_scan_lib.cjs'));
const Q = require(path.join(API, '_scan_queue.cjs'));
const TOKEN = require(path.join(API, '_scan_token.cjs'));
const WALLET = require(path.join(API, '_scan_wallet.cjs'));
const DATA = require(path.join(API, '_scan_data.json'));

const A = n => '0x' + String(n).padStart(40, '0');

async function withQueue(fn, fake, env) {
  const redis = createMockRedis();
  const url = await redis.listen();
  const saved = { ...Q.MOD };
  if (fake) Object.assign(Q.MOD, fake);
  try {
    const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview', ...(env || {}) });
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
  }, { token: fakeMod(3), wallet: fakeMod(3) }, { SCAN_SLOTS: '1' });
});

test('queue: up to 5 at the same time, one per slot (side TV); the 6th waits for the first slot to free up', async () => {
  await withQueue(async (q, redis) => {
    assert.equal(q.slots, 5);
    const jobs = [];
    for (let i = 0; i < 7; i++) jobs.push((await q.submit({ address: A(10 + i), kind: i % 2 ? 'wallet' : 'token', ip: 'ip' + i })).job);
    let snap = await q.snapshot();
    assert.deepEqual(snap.waiting.slice(0, 5).map(w => w.startsInSec), [0, 0, 0, 0, 0]);   // five free slots
    assert.ok(snap.waiting[5].startsInSec > 0);
    const r1 = await q.tick(new L.Deadline(20000));
    assert.equal(r1.slot, 0);
    assert.equal(r1.fanout, true);                       // others wait and other slots are free: start one more chain
    const ticks = [r1];
    for (let i = 0; i < 4; i++) ticks.push(await q.tick(new L.Deadline(20000)));
    // each tick prefers a started job nobody holds: lock the started slots as if their chains were working on them
    snap = await q.snapshot();
    assert.ok(snap.runs.length >= 1);
    for (let i = 0; i < 5; i++) redis.run(['SET', q.lockK(i), 'busy', 'PX', 60000]);
    assert.equal((await q.tick(new L.Deadline(20000))).busy, true);
    for (let i = 0; i < 5; i++) redis.run(['DEL', q.lockK(i)]);
  }, { token: fakeMod(4), wallet: fakeMod(4) });
  // five chains at once (as five invocations would run): five jobs running, each on its own slot
  await withQueue(async (q, redis) => {
    const jobs = [];
    for (let i = 0; i < 6; i++) jobs.push((await q.submit({ address: A(20 + i), kind: 'token', ip: 'ip' + i })).job);
    const hold = [];
    const slow = { step: async job => { job.s = job.s || { ticks: 0 }; job.s.ticks++; await new Promise(ok => setTimeout(ok, 120)); return { done: false }; },
      progress: () => 0.2 };
    Object.assign(Q.MOD, { token: slow });
    const rs = await Promise.all([0, 1, 2, 3, 4, 5].map(() => q.tick(new L.Deadline(20000))));
    const slots = rs.filter(r => r.slot != null).map(r => r.slot).sort();
    assert.deepEqual(slots, [0, 1, 2, 3, 4]);
    assert.equal(rs.filter(r => r.busy).length, 1);     // the sixth found every slot taken
    const snap = await q.snapshot();
    assert.equal(snap.runs.length, 5);
    assert.deepEqual(snap.runs.map(r => r.slot), [0, 1, 2, 3, 4]);
    assert.deepEqual(new Set(snap.runs.map(r => r.id)).size, 5);
    assert.equal(snap.running.id, snap.runs.slice().sort((a, b) => a.startedAt - b.startedAt)[0].id);
    assert.equal(snap.waiting.length, 1);
    assert.ok(snap.waiting[0].startsInSec > 0);
    assert.deepEqual(snap.busy, { work: true, locked: false });
    const tv = (await q.tv()).tv;
    assert.equal(tv.runs.length, 5);
    assert.equal(tv.slots, 5);
    assert.equal(tv.waiting, 1);
    hold.length = 0;
  }, { token: fakeMod(4) });
});

test('queue: a running job is saved with its phase while the step works (live screen), never after the tick ends', async () => {
  const phased = {
    step: async job => {
      job.s = job.s || { n: 0 };
      job.stage = 'market';
      job.s.n = 1;
      await new Promise(ok => setTimeout(ok, 160));
      job.stage = 'dev';
      job.s.n = 2;
      await new Promise(ok => setTimeout(ok, 160));
      return { done: true, result: { kind: 'token', address: job.address, verdict: 'REJECTED', passed: false, reasons: ['DEV_SOLD'] } };
    },
    progress: job => (job.s ? job.s.n / 3 : 0),
    live: job => ({ ph: [{ k: 'market', st: job.s.n > 1 ? 'ok' : 'run' }, { k: 'dev', st: job.s.n > 1 ? 'run' : 'wait' }], f: { n: job.s.n } }),
  };
  await withQueue(async (q, redis) => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    const seen = [];
    const spy = setInterval(() => {
      const raw = redis.run(['GET', q.k('job:' + a.job.id)]);
      if (raw) { const j = JSON.parse(raw); if (j.status === 'running') seen.push(j.stage + ':' + (j.live ? j.live.f.n : '-')); }
    }, 15);
    const r = await q.tick(new L.Deadline(20000));
    clearInterval(spy);
    assert.equal(r.done, true);
    assert.ok(seen.includes('market:1'), seen.join(','));
    assert.ok(seen.includes('dev:2'), seen.join(','));
    await new Promise(ok => setTimeout(ok, 120));       // no late live save overwrites the finished job
    const done = JSON.parse(redis.run(['GET', q.k('job:' + a.job.id)]));
    assert.equal(done.status, 'done');
    assert.equal('s' in done, false);
    assert.deepEqual(done.live.ph.map(p => p.st), ['ok', 'cut']);       // the phase still running when it ended was cut
    const peek = await q.peek(a.job.id);
    assert.equal(peek.status, 'done');
    assert.deepEqual(peek.live.ph.map(p => p.k), ['market', 'dev']);
    const snap = await q.snapshot();
    assert.equal(snap.recent[0].p, 'oc');                // short code in the lists
    assert.equal('live' in snap.recent[0], false);
    assert.equal((await q.tv()).tv.recent[0].p, 'oc');
  }, { token: phased });
});

test('queue: the side TVs read one shared copy (one command per look)', async () => {
  await withQueue(async (q, redis) => {
    let before = redis.commands;
    let r = await q.tv();
    assert.equal(r.tv.idle, true);
    assert.equal(r.tv.running, null);
    assert.ok(redis.commands - before <= 8);            // GET tv (empty) + at most the 6 of the queue + SET tv
    before = redis.commands;
    r = await q.tv();
    assert.equal(redis.commands - before, 1);           // fresh copy: one GET
    assert.equal(r.busy, null);
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    await q.submit({ address: A(2), kind: 'wallet', ip: 'y' });
    redis.run(['DEL', q.k('tv')]);
    await q.tick(new L.Deadline(20000));
    r = await q.tv();
    assert.equal(r.tv.idle, false);
    assert.equal(r.tv.running.id, a.job.id);
    assert.equal(r.tv.waiting, 1);
    assert.equal(r.tv.next[0].kind, 'wallet');
    assert.deepEqual(r.busy, { work: true, locked: false });
    while ((await q.tick(new L.Deadline(20000))).more) {}
    redis.run(['DEL', q.k('tv')]);
    r = await q.tv();
    assert.deepEqual(r.tv.recent.map(j => j.v), ['q', 'watch']);   // newest first: wallet without data, token outside the filter
    assert.equal('result' in r.tv.recent[1], false);                 // only the verdict travels to the TVs
  }, { token: fakeMod(2), wallet: fakeMod(1, { verdict: 'QUARANTINE', status: 'NO_DATA', passed: false, reasons: [] }) });
});

test('queue: a new job and a finished one drop the shared copy (the TVs and the terminal panel see them at once)', async () => {
  await withQueue(async (q, redis) => {
    let r = await q.tv();
    assert.equal(r.tv.waiting, 0);
    const a = await q.submit({ address: A(7), kind: 'token', ip: 'x' });
    r = await q.tv();                                        // no manual DEL: submit dropped the copy
    assert.equal(r.tv.waiting, 1);
    assert.equal(r.tv.next[0].id, a.job.id);
    const again = await q.submit({ address: A(7), kind: 'token', ip: 'x' });
    assert.equal(again.reused, true);
    while ((await q.tick(new L.Deadline(20000))).more) {}
    r = await q.tv();                                        // the finished job is in the latest results right away
    assert.equal(r.tv.waiting, 0);
    assert.equal(r.tv.running, null);
    assert.equal(r.tv.recent[0].id, a.job.id);
    assert.equal(r.tv.recent[0].v, 'watch');                  // token outside the filter
  }, { token: fakeMod(2), wallet: fakeMod(2) });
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

test('queue: a tick does not run on a slot another tick holds, and with every slot held it does nothing', async () => {
  await withQueue(async (q, redis) => {
    await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    redis.run(['SET', q.k('lock'), 'other', 'PX', 60000]);
    let r = await q.tick(new L.Deadline(20000));
    assert.equal(r.slot, 1);                             // slot 0 held: the job starts on the next free slot
    assert.equal((await q.snapshot()).runs[0].slot, 1);
  }, { token: fakeMod(2) });
  await withQueue(async (q, redis) => {
    await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    for (let i = 0; i < 5; i++) redis.run(['SET', q.lockK(i), 'other', 'PX', 60000]);
    const r = await q.tick(new L.Deadline(20000));
    assert.equal(r.busy, true);
    assert.equal((await q.snapshot()).running, null);
    assert.deepEqual(await q.hasWork(), { work: true, locked: true });
  }, { token: fakeMod(2) });
  await withQueue(async (q, redis) => {
    await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    redis.run(['SET', q.k('lock'), 'other', 'PX', 60000]);
    const r = await q.tick(new L.Deadline(20000));
    assert.equal(r.busy, true);                          // one slot only (SCAN_SLOTS=1): held = nothing to do
    assert.equal((await q.snapshot()).running, null);
  }, { token: fakeMod(2) }, { SCAN_SLOTS: '1' });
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

test('queue: a step that hangs past its deadline is dropped with the last saved state, and never holds the queue', async () => {
  let calls = 0;
  const hang = { progress: job => (job.s ? 0.3 : 0), abort: () => ({ verdict: 'QUARANTINE', passed: false, reasons: ['SCAN_TIMEOUT'] }),
    step: job => {
      calls++;
      if (!job.s) { job.s = { t: 1 }; return Promise.resolve({ done: false }); }
      job.s.t = 99;                                          // half-done work of a step that never answers
      return new Promise(() => {});
    } };
  await withQueue(async (q, redis) => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    const b = await q.submit({ address: A(2), kind: 'token', ip: 'x' });
    await q.tick(new L.Deadline(20000));
    const t0 = Date.now();
    const r = await q.tick(new L.Deadline(50));
    assert.ok(Date.now() - t0 < 5000);
    assert.equal(r.more, true);
    assert.equal(L.unpack(redis.run(['GET', q.k('st:' + a.job.id)])).t, 1);
    const job = JSON.parse(redis.run(['GET', q.k('job:' + a.job.id)]));
    job.startedAt = Date.now() - 41 * 60 * 1000;
    redis.run(['SET', q.k('job:' + a.job.id), JSON.stringify(job)]);
    await q.tick(new L.Deadline(20000));
    assert.equal(calls, 2);                                   // past the limit: closed without working on it again
    assert.deepEqual((await q.status(a.job.id)).result.reasons, ['SCAN_TIMEOUT']);
    assert.equal(redis.run(['GET', q.k('avg:token')]) || null, null);
    await q.tick(new L.Deadline(20000));
    assert.equal((await q.status(b.job.id)).status, 'running');
  }, { token: hang });
});

test('queue: a dropped step keeps what it had finished, so the next tick goes on from there', async () => {
  const slow = { progress: () => 0.3, step: (job, ctx) => {
    job.s = job.s || { n: 0 };
    job.s.n++;
    ctx.save();                                             // whole up to here
    job.s.half = true;                                      // half-done work: never saved
    return job.s.n >= 3 ? Promise.resolve({ done: true, result: { verdict: 'QUARANTINE', passed: false, reasons: [] } }) : new Promise(() => {});
  } };
  await withQueue(async (q, redis) => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    await q.tick(new L.Deadline(20));
    const st = L.unpack(redis.run(['GET', q.k('st:' + a.job.id)]));
    assert.equal(st.n, 1);
    assert.equal(st.half, undefined);
    await q.tick(new L.Deadline(20));
    await q.tick(new L.Deadline(20));
    assert.equal((await q.status(a.job.id)).status, 'done');
  }, { token: slow });
});

test('queue: the limit is 40 minutes of work; time with nobody moving the queue does not count', async () => {
  const slow = { step: async job => { job.s = { t: 1 }; return { done: false }; }, progress: () => 0.5,
    abort: () => ({ verdict: 'QUARANTINE', passed: false, reasons: ['SCAN_TIMEOUT'] }) };
  await withQueue(async (q, redis) => {
    const a = await q.submit({ address: A(1), kind: 'token', ip: 'x' });
    await q.tick(new L.Deadline(20000));
    const set = f => { const j = JSON.parse(redis.run(['GET', q.k('job:' + a.job.id)])); f(j); redis.run(['SET', q.k('job:' + a.job.id), JSON.stringify(j)]); };
    set(j => { j.startedAt = Date.now() - 30 * 60000; });
    await q.tick(new L.Deadline(20000));
    assert.equal((await q.status(a.job.id)).status, 'running');
    set(j => { j.startedAt = Date.now() - 100 * 60000; j.workedAt = Date.now() - 80 * 60000; });
    await q.tick(new L.Deadline(20000));
    assert.equal((await q.status(a.job.id)).status, 'running');
    set(j => { j.startedAt = Date.now() - 41 * 60000; });
    await q.tick(new L.Deadline(20000));
    assert.equal((await q.status(a.job.id)).status, 'done');
  }, { token: slow });
});

test('rpc: a busy node stops at the end of the tick as "goes on later", and windows already read are kept', async () => {
  const real = global.fetch;
  let busy = false, asked = 0;
  global.fetch = async () => { asked++; return busy ? { status: 429, ok: false } : { status: 200, ok: true, json: async () => ({ result: [{ address: A(1), topics: ['0x1'], data: '0x', blockNumber: '0x1', logIndex: '0x0', transactionHash: '0x9' }] }) }; };
  try {
    const memo = {};
    await L.logs(1, 100, ['0x1'], { span: 100, memo });
    assert.equal(asked, 1);
    assert.equal((await L.logs(1, 100, ['0x1'], { span: 100, memo })).length, 1);
    assert.equal(asked, 1);
    busy = true;
    const t0 = Date.now();
    await assert.rejects(L.within(new L.Deadline(1500), () => L.logs(1, 200, ['0x1'], { span: 200 })), e => e.soft === true);
    assert.ok(Date.now() - t0 < 3000);
  } finally { global.fetch = real; }
});

test('deep check: a sale by the dev is the dev selling, not a side wallet', () => {
  const x = TOKEN.splitSales([{ wallet: A(1), via: 'seed' }, { wallet: A(2), via: 'eth' }, { wallet: A(3), via: 'token' }]);
  assert.deepEqual(x.own.map(y => y.wallet), [A(1)]);
  assert.deepEqual(x.side.map(y => y.wallet), [A(2), A(3)]);
});

test('time limit: a sale by the dev already read stays as the reason', () => {
  const r = TOKEN.abort({ address: A(9), s: { stage: 4, reasons: { market: [], contract: [], trades: [], dev: [], deep: [] }, meta: {},
    dev: { mint: { signer: A(1), block: 1, tx: '0x1' }, cluster: { [A(1)]: 0 }, sold: [{ tx: '0x2:1', wallet: A(1) }] } } });
  assert.equal(r.verdict, 'REJECTED');
  assert.ok(r.reasons.includes('DEV_SOLD') && !r.reasons.includes('DEV_CHECK_FAILED'));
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

test('live phases: a token shows each phase with what failed, and the deep check as skipped once it cannot run', () => {
  const now = Math.round(Date.now() / 1000);
  const rows = [];
  for (let i = 0; i < 20; i++) rows.push({ at: now - 60 * i, kind: i % 2 ? 'sell' : 'buy', from: A(500 + i), usd: 50 });
  const job = { address: A(1), stage: 'dev', ts: { meta: 1, market: 2, contract: 3, trades: 4, dev: 5 }, s: {
    stage: TOKEN.STAGES.indexOf('dev'), meta: { symbol: 'ABC', name: 'Abc', decimals: 18, supply: '1' },
    reasons: { market: ['LIQUIDITY_BELOW_MIN'], contract: [], trades: [], dev: [], deep: [] },
    market: { fdv: 12345.6, liquidity: 900, volume: { h24: 7000, h6: 1500 }, txns: { h1: { buys: 3, sells: 1 } }, drawdownPct: 12.34, createdAt: 99 },
    gp: { holders: 210, tax: [0, 0.05] }, trades: { last: now - 30, rows }, head: 100,
    dev: { status: null, dev: A(9), mint: { signer: A(9), block: 5 }, cluster: { [A(9)]: 0, [A(8)]: 1 }, scannedTo: { [A(9)]: 100 }, sold: [], moved: [], burned: 1 },
  } };
  let lv = TOKEN.live(job);
  assert.deepEqual(lv.ph.map(p => p.k), ['meta', 'market', 'contract', 'trades', 'dev', 'deep', 'links', 'map', 'place']);
  assert.deepEqual(lv.ph.map(p => p.st), ['ok', 'no', 'ok', 'ok', 'run', 'wait', 'wait', 'wait', 'wait']);
  assert.deepEqual(lv.ph[1].r, ['LIQUIDITY_BELOW_MIN']);
  assert.equal(lv.ph[4].t, 5);
  assert.equal(lv.f.sym, 'ABC');
  assert.equal(lv.f.m.fdv, 12346);
  assert.equal(lv.f.m.dd, 12.3);
  assert.equal(lv.f.c.h, 210);
  assert.equal(lv.f.tr.sel, 10);
  assert.equal(lv.f.dv.a, A(9));
  assert.equal(lv.f.dv.cl, 2);
  assert.equal(lv.f.dv.read, 1);
  assert.equal(Q.phaseCode(lv), 'oxoor....');
  job.s.skipDeep = 'failed earlier checks';
  lv = TOKEN.live(job);
  assert.equal(lv.ph[5].st, 'skip');
  assert.equal(lv.ph[5].w, 'failed earlier checks');
  // a JSON round trip (what Redis keeps) changes nothing
  assert.deepEqual(JSON.parse(JSON.stringify(lv)), lv);
});

test('live phases: a wallet in five phases, with the days read so far', () => {
  const job = { address: A(2), ts: { kind: 10, window: 20, discover: 30 }, s: { stage: WALLET.STAGES.indexOf('discover'), kind: 'eoa',
    end: 1000, start: 0, cursor: 500, inRows: [[1, 0, '0xa'], [2, 0, '0xb'], [3, 1, '0xb']] } };
  const lv = WALLET.live(job);
  assert.deepEqual(lv.ph.map(p => p.k), ['addr', 'days', 'sales', 'txs', 'prices']);
  assert.deepEqual(lv.ph.map(p => p.st), ['ok', 'run', 'wait', 'wait', 'wait']);
  assert.equal(lv.ph[1].t, 20);
  assert.equal(lv.f.days, 15);
  assert.equal(lv.f.txs, 2);
  const c = WALLET.live({ address: A(3), s: { stage: 1, kind: 'contract', stop: 'contract' } });
  assert.deepEqual(c.ph.map(p => p.st), ['no', 'skip', 'skip', 'skip', 'skip']);
  assert.deepEqual(c.ph[0].r, ['CONTRACT']);
});

test('auto: an empty queue is filled once an hour, and a visitor takes the slot of an automatic analysis', async () => {
  await withQueue(async (q, redis) => {
    const pick = async s => ({ items: [1, 2, 3, 4, 5, 6].map(i => ({ kind: i % 2 ? 'token' : 'wallet', address: A(900 + i) })), state: { n: (s.n || 0) + 1 } });
    assert.equal(await q.auto(pick), 6);
    assert.equal(await q.auto(pick), 0);                    // not again within the hour
    await Promise.all([0, 1, 2, 3, 4].map(() => q.tick(new L.Deadline(20000))));
    let snap = await q.snapshot();
    assert.ok(snap.runs.length === 5 && snap.runs.every(r => Q.isAuto(r.id)));
    const v = (await q.submit({ address: A(990), kind: 'token', ip: 'visitor' })).job;
    snap = await q.snapshot();
    assert.equal(snap.waiting[0].id, v.id);                 // ahead of the automatic one that was already waiting
    assert.ok(snap.waiting[0].startsInSec <= 50);
    const r = await q.tick(new L.Deadline(20000));
    assert.equal(r.id, v.id);
    snap = await q.snapshot();
    assert.equal(new Set([...snap.runs, ...snap.waiting].map(x => x.id)).size, 7);   // nobody lost
    for (let i = 0; i < 60; i++) await q.tick(new L.Deadline(20000));
    snap = await q.snapshot();
    assert.equal(snap.recent.length, 7);
    assert.equal(snap.runs.length + snap.waiting.length, 0);
  }, { token: fakeMod(4), wallet: fakeMod(4) });
});

test('auto: sources that do not answer are tried again in 5 minutes', async () => {
  await withQueue(async (q, redis) => {
    assert.equal(await q.auto(async () => ({ items: [], state: {} })), 0);
    assert.ok(redis.data.get(q.k('auto:due')).exp - Date.now() <= 300000);
  });
});

test('auto: mixed batch of 5, tokens by asymmetry with a live market, nothing twice in a row', async () => {
  const AUTO = require(path.join(API, '_scan_auto.cjs'));
  const row = (n, fdv, extra) => ({ token: A(n), symbol: 'T' + n, priceUsd: 1, fdv, liquidity: fdv * 0.3, volume: { h6: 5000, h24: 20000 },
    change: {}, txns: { h1: { buys: 5, sells: 1 }, h6: { buys: 40, sells: 20 } }, ...extra });
  const rows = [row(1, 900000), row(2, 30000), row(3, 30000), row(4, 50000), row(5, 5e6), row(6, 20000, { txns: {} })];
  const src = { freshTokens: async () => [A(1), A(9)], tokenRows: async l => rows.filter(r => l.includes(r.token)) };
  const data = { auto: { tokens: [[A(2), 1], [A(3), 20], [A(4), 0], [A(5), 50], [A(6), 50]], wallets: [51, 52, 53, 54, 55, 56].map(A), skip: [A(9)] } };
  const a = await AUTO.pick({}, 1e12, src, data);
  assert.deepEqual(a.items.map(x => x.kind), ['token', 'wallet', 'token', 'wallet', 'token']);
  assert.deepEqual(a.items.filter(x => x.kind === 'token').map(x => x.address), [A(3), A(2), A(4)]);
  const b = await AUTO.pick(a.state, 1e12 + 3600e3, src, data);
  assert.equal(b.items.length, 5);                          // only one token left: wallets fill the batch
  assert.ok(b.items.every(x => !a.items.some(y => y.address === x.address)));
});

test('slow market: a few hours without a buy do not reject, liquidity and volume still do', () => {
  const pools = (h1, n = 20) => Array.from({ length: n }, () => ({ attributes: { volume_usd: { h1: String(h1), h24: '2400' } } }));
  assert.equal(TOKEN.slowVolume(pools(60)), true);
  assert.equal(TOKEN.slowVolume(pools(150)), false);
  assert.equal(TOKEN.slowVolume(pools(0, 3)), false);       // too little to tell: strict rule
  const r = { priceUsd: 1, fdv: 50000, liquidity: 15000, volume: { h6: 3000, h24: 9000 }, change: {}, txns: { h1: { buys: 0, sells: 0 }, h6: { buys: 12, sells: 9 }, h24: { buys: 30, sells: 20 } } };
  // nothing in the last 6 hours, trades earlier in the day
  const still = { ...r, slow: true, volume: { h6: 0, h24: 9000 }, txns: { h1: {}, h6: {}, h24: { buys: 30, sells: 20 } } };
  assert.deepEqual(TOKEN.marketReasons(still), []);
  assert.deepEqual(TOKEN.marketReasons({ ...still, slow: false }), ['VOLUME_6H_LOW', 'NO_BUYS_LAST_60_MIN', 'LOW_ACTIVITY_6H']);
  assert.deepEqual(TOKEN.marketReasons(r), ['NO_BUYS_LAST_60_MIN']);
  assert.deepEqual(TOKEN.marketReasons({ ...r, slow: true }), []);
  // the daily volume follows the market (token_gate.market_standard): not measured = the floor
  assert.deepEqual(TOKEN.marketReasons({ ...r, slow: true, std: { low: 9100, high: 20000 } }), ['VOLUME_24H_LOW']);
  assert.deepEqual(TOKEN.marketReasons({ ...r, slow: true, volume: { h6: 3000, h24: 900 } }), ['VOLUME_24H_LOW']);
  assert.deepEqual(TOKEN.marketReasons({ ...r, slow: true, liquidity: 500 }), ['LIQUIDITY_BELOW_MIN', 'LIQUIDITY_TO_VALUATION_LOW']);
  assert.ok(TOKEN.marketReasons({ ...r, slow: true, txns: { h1: {}, h6: {}, h24: { buys: 0, sells: 12 } } }).includes('NO_BUYS_LAST_60_MIN'));
  const rows = [], at = h => ({ last: Date.now() / 1000 - h * 3600, rows });
  assert.ok(!TOKEN.tradeReasons(at(20), new Set(), true).includes('NO_TRADES_LAST_60_MIN'));
  assert.ok(TOKEN.tradeReasons(at(3), new Set(), false).includes('NO_TRADES_LAST_60_MIN'));
  assert.ok(TOKEN.tradeReasons(at(25), new Set(), true).includes('NO_TRADES_LAST_60_MIN'));
});

// ---------------------------------------------------------------- the dev's bubble map of a token that did not pass
const failedJob = auto => ({ address: A(1), auto, ts: {}, s: {
  stage: TOKEN.STAGES.indexOf('deep'), meta: { symbol: 'ABC', supply: '1000000' }, head: 1000, market: null, trades: null, skipDeep: 'no pair',
  reasons: { market: ['NO_PAIR'], contract: [], trades: [], dev: [], deep: [] },
  dev: { status: 'DONE', devStatus: 'CLEAN', dev: A(9), mint: { signer: A(9), block: 500, tx: '0xm' }, cluster: { [A(9)]: 0 }, sold: [], moved: [], burned: 0 },
} });

test('dev map: an analysis the server started by itself keeps the short way (no window read, no map)', async () => {
  const job = failedJob(true);
  const r = await TOKEN.step(job, { deadline: new L.Deadline(20000), store: null, k: x => x });
  assert.equal(r.done, true);
  assert.equal(r.result.checks.deepSkipped, 'no pair');
  assert.equal(r.result.map, null);
  assert.equal(r.result.mapWhy, 'automatic');
});

test('dev map: running out of time while only the map is missing keeps the verdict as it was', () => {
  for (const name of ['deep', 'map']) {
    const job = failedJob(false);
    Object.assign(job.s, { stage: TOKEN.STAGES.indexOf(name), mapOnly: true, skipDeep: null, deep: { status: null, phase: 'scan' } });
    const r = TOKEN.abort(job);
    assert.deepEqual(r.reasons.filter(x => x !== 'TRADES_UNAVAILABLE'), ['NO_PAIR']);
    assert.equal(r.map, null);
    assert.equal(r.mapWhy, 'analysis timed out');
    assert.equal(r.checks.deepSkipped, 'failed earlier checks');
  }
});

test('dev map: launch, burn, sale and a side wallet sale, read from the chain records', async () => {
  const MAP = require(path.join(API, '_scan_map.cjs'));
  const dev = A(9), tok = A(1), side = A(7), pool = A(5), pad = a => '0x' + a.slice(2).padStart(64, '0'), hx = n => '0x' + n.toString(16);
  const tr = (h, b, i, from, to, v, address = tok) => ({ address, transactionHash: h, blockNumber: hx(b), logIndex: hx(i), data: hx(v), topics: [L.T.TRANSFER, pad(from), pad(to)] });
  const swap = { address: pool, topics: [[...L.SWAPS][0]], data: '0x' };
  const burnTo = [...L.BURN][1];
  const all = [tr('0xm', 500, 1, L.A.NATIVE, dev, 50000), tr('0xb', 600, 1, dev, burnTo, 10000), tr('0xs', 700, 1, dev, pool, 20000)];
  const rc = { '0xm': { blockNumber: hx(500), logs: [all[0]] }, '0xb': { blockNumber: hx(600), logs: [all[1]] }, '0xs': { blockNumber: hx(700), logs: [all[2], swap] },
    '0xv': { blockNumber: hx(800), logs: [tr('0xv', 800, 1, side, pool, 5000), swap] } };
  const txs = [{ from: A(3), to: dev, value: hx(10 ** 17), hash: '0xi' }, { from: dev, to: side, value: hx(5 * 10 ** 16), hash: '0xf' }, { from: dev, to: pool, value: hx(10 ** 16), hash: '0xm' }];
  rc['0xf'] = { blockNumber: hx(450), logs: [] };
  const old = { logs: L.logs, batch: L.batch };
  L.logs = async (lo, hi, t, o) => all.filter(l => o.address === tok && (!t[1] || l.topics[1] === t[1]) && (!t[2] || l.topics[2] === t[2]));
  L.batch = async calls => calls.map(([m, p]) => (m === 'eth_getTransactionReceipt' ? rc[p[0]] : m === 'eth_getBlockByNumber' ? { transactions: L.int(p[0]) === 450 ? txs.slice(0, 2) : txs.slice(2) } : '0x6'));
  try {
    const job = failedJob(false);
    job.s.mp = { lo: 400 };
    job.s.deep = { sold: [{ wallet: side, tx: '0xv' }] };
    const c = await MAP.core(job, { deadline: new L.Deadline(20000) }, [[450, A(3), dev, '0x1'], [450, dev, side, '0x1'], [500, dev, pool, '0x1']],
      { [dev]: { via: 'seed', hop: 0 }, [side]: { via: 'eth', from: dev, hop: 1 } }, TOKEN.soldIn);
    assert.deepEqual(c.events.map(e => [e.k, e.a, e.eth ?? null, e.pct ?? null]), [
      ['eth_in', A(3), 0.1, null], ['fund', side, 0.05, null], ['launch', pool, 0.01, 5], ['burn', burnTo, null, 1], ['sell', pool, null, 2], ['side_sell', side, null, 0.5]]);
  } finally { Object.assign(L, old); }
});

// ---------------------------------------------------------------- the trade list did not load (GeckoTerminal 429)
const POOL = A(77);
const quietJob = auto => { const j = failedJob(auto); Object.assign(j.s, { skipDeep: null, market: { pool: POOL, volume: {}, txns: { h1: {} }, change: {} } }); j.s.reasons.market = []; return j; };
const withFetch = async (answer, fn) => {
  const real = globalThis.fetch; let n = 0;
  globalThis.fetch = async url => { assert.ok(String(url).includes('/trades')); return answer(++n); };
  try { await fn(() => n); } finally { globalThis.fetch = real; }
};
const no429 = () => new Response('{}', { status: 429 });
const list = () => new Response(JSON.stringify({ data: Array.from({ length: 30 }, (_, i) => ({ attributes: {
  block_timestamp: new Date(Date.now() - 60000).toISOString(), kind: i % 2 ? 'sell' : 'buy', tx_from_address: A(2000 + i), volume_in_usd: '20' } })) }), { status: 200 });
const ctx0 = ms => ({ deadline: new L.Deadline(ms || 60000), store: null, k: x => x, tradeGap: 1 });

test('trades: a list refused by the source is asked again until it comes', async () => {
  await withFetch(n => (n < 4 ? no429() : list()), async count => {
    const job = quietJob(true);
    assert.equal(await TOKEN.tradesAgain(job, ctx0(), true), undefined);
    assert.equal(count(), 4);
    assert.deepEqual(TOKEN.tradeReasons(job.s.trades, new Set()), []);
  });
});

test('trades: never loaded = could not check: does not pass, and is not shown as a fault', async () => {
  await withFetch(no429, async count => {
    const job = quietJob(true);
    const r = await TOKEN.step(job, ctx0());
    assert.equal(r.done, true);
    assert.equal(count(), 9);
    assert.deepEqual(r.result.reasons, ['TRADES_UNAVAILABLE']);
    assert.equal(r.result.passed, false);
    assert.equal(r.result.unchecked, true);
    assert.equal(r.result.checks.deepSkipped, 'earlier check unread');
    assert.equal(TOKEN.live(job).ph.find(p => p.k === 'trades').st, 'cut');
  });
});

test('trades: no waiting when something else is already against the token', async () => {
  await withFetch(no429, async count => {
    const job = quietJob(true);
    job.s.reasons.market = ['VOLUME_24H_LOW'];
    const r = await TOKEN.step(job, ctx0());
    assert.equal(count(), 1);
    assert.equal(r.result.unchecked, false);
  });
});

test('trades: the wait goes on in the next tick when this one is ending', async () => {
  await withFetch(no429, async () => {
    const job = quietJob(true);
    assert.deepEqual(await TOKEN.step(job, ctx0(10000)), { done: false });
  });
});

test('drawdown: a price history that did not load is asked again and never passes in silence', async () => {
  const real = globalThis.fetch;
  try {
    for (const loads of [true, false]) {
      let n = 0;
      const t0 = Math.floor(Date.now() / 1000), candles = Array.from({ length: 10 }, (_, i) => [t0 - (10 - i) * 3600, 1, i < 5 ? 10 : 1, 1, 1, 5]);
      globalThis.fetch = async url => (String(url).includes('/ohlcv/')
        ? (loads && ++n > 2 ? new Response(JSON.stringify({ data: { attributes: { ohlcv_list: candles } } }), { status: 200 }) : no429()) : list());
      const job = quietJob(true);
      Object.assign(job.s.market, { ddUnread: true, priceUsd: 1, fdv: 60000, liquidity: 9000, volume: { h24: 40000, h6: 9000 },
        txns: { h1: { buys: 3 }, h6: { buys: 40, sells: 30 }, h24: { buys: 90, sells: 60 } } });
      job.s.reasons.market = ['DRAWDOWN_UNREAD'];
      const r = await TOKEN.step(job, ctx0());
      assert.equal(r.result.passed, false);
      assert.equal(r.result.unchecked, !loads);
      assert.deepEqual(r.result.reasons, [loads ? 'DRAWDOWN_ABOVE_MAX' : 'DRAWDOWN_UNREAD']);
    }
  } finally { globalThis.fetch = real; }
});

test('auto: the 12-hour round puts the next five in as soon as the last five end, and only then', async () => { await withQueue(async (q, redis) => {
  const AUTO = require(path.join(API, '_scan_auto.cjs'));
  let n = 0;
  const pick = async () => ({ items: [0, 1, 2, 3, 4].map(i => ({ kind: i % 2 ? 'wallet' : 'token', address: '0x' + String(++n).padStart(40, '0') })), state: {} });
  assert.equal(await q.refill(pick), 5);                     // empty: the round starts by itself
  assert.equal(await q.refill(pick), 0);                     // five are waiting
  assert.ok(redis.data.get(q.k('auto:due')).exp - Date.now() <= AUTO.ROUND_GAP_S * 1000);
  await q.cmd('DEL', q.k('q')); await q.cmd('DEL', q.k('auto:due'));
  assert.equal(await q.refill(pick), 5);
  await q.cmd('DEL', q.k('q')); await q.cmd('DEL', q.k('auto:due'));
  await q.cmd('SET', q.k('auto:round:' + AUTO.ROUND), String(Date.now() - AUTO.ROUND_MS - 1));
  assert.equal(await q.refill(pick), 0);                     // twelve hours later the round is over...
  assert.equal(await q.auto(pick), 5);                       // ...and the TVs go back to one batch an hour
  assert.ok(redis.data.get(q.k('auto:due')).exp - Date.now() > 3000 * 1000);
}, {}); });

test('auto: the wallets of the batch are one from outside and one of the map, in turns', async () => {
  const AUTO = require(path.join(API, '_scan_auto.cjs'));
  const W = n => '0x' + String(n).padStart(40, '0'), src = { freshTokens: async () => [], tokenRows: async () => [] };
  const data = { auto: { tokens: [], wallets: [1, 2, 3, 4, 5].map(W), review: [91, 92, 93].map(W), skip: [] } };
  const a = await AUTO.pick({}, Date.now(), src, data);
  assert.deepEqual(a.items.map(x => x.address), [1, 91, 2, 92, 3].map(W));
  const b = await AUTO.pick(a.state, Date.now(), src, data);
  assert.deepEqual(b.items.map(x => x.address), [93, 4, 5].map(W));       // the ones read a moment ago rest
});

test('rotation: the readings of the map and the approved wallets are kept apart', async () => { await withQueue(async (q, redis) => {
  const now = Math.floor(Date.now() / 1000);
  const W = n => '0x' + String(n).padStart(40, '0');
  const put = (n, v) => q.cmd('HSET', q.k('wr'), W(n), JSON.stringify(v));
  await put(1, { map: 1, ok: 0, s: 40, at: now }); await put(2, { map: 0, ok: 1, s: 60, at: now, ps: [] });
  await put(3, { map: 0, ok: 1, s: 70, at: now }); await put(4, { map: 0, ok: 1, s: 90, at: now - 20 * 86400 });
  const d = await q.wallets();
  assert.deepEqual(d.cand.map(x => x.a), [W(3), W(2)]);
  assert.deepEqual(d.rev.map(x => x.a), [W(1)]);
  assert.equal(((await q.cmd('HGETALL', q.k('wr'))) || []).length, 6);          // the old reading is gone
}, {}); });
