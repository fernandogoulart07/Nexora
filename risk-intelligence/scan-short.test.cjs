'use strict';
// The short way of a visitor's token (23/12/2026): the answer as soon as one check fails, fewer log reads, same result.
const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs');
const S = require('../api/_scan_sends.cjs');
const T = require('../api/_scan_token.cjs');
const Q = require('../api/_scan_queue.cjs');
const { createMockRedis } = require('./scan-mock-redis.cjs');

const A = n => '0x' + n.toString(16).padStart(40, '0');
const TOKEN = A(50), DEV = A(1), SIDE = A(2), BUYER = A(3), M = 1e6;
async function swap(obj, fn) {
  const keep = Object.fromEntries(Object.keys(obj).map(k => [k, L[k]]));
  Object.assign(L, obj);
  try { return await fn(); } finally { Object.assign(L, keep); }
}
const codes = f => async (calls, o) => calls.map(([, p]) => f(Number(p[1]), S.URLS.indexOf(o.urls[0])));

test('first mint: only the window where the code appeared is read; nodes that disagree = everything is read', async () => {
  const mint = { topics: [L.T.TRANSFER, L.pad(L.A.NATIVE), L.pad(DEV)], data: '0x1', blockNumber: L.hex(134.5 * M), logIndex: '0x0', transactionHash: '0xab' };
  const run = async f => {
    const seen = [];
    await swap({
      batch: async (calls, o) => (calls[0][0] === 'eth_getCode' ? codes(f)(calls, o) : calls.map(() => ({ from: DEV, blockNumber: L.hex(134.5 * M), timestamp: '0x1' }))),
      call: async () => ({ from: DEV, timestamp: '0x1' }),
      logs: async (lo, hi) => { seen.push([lo, hi]); return lo <= 134.5 * M && hi >= 134.5 * M ? [mint] : []; },
    }, () => T.firstMint(TOKEN, 147 * M, new L.Deadline(5000), {}).catch(e => { if (!seen.length) throw e; }));
    return seen;
  };
  assert.deepEqual(await run(b => (b > 134 * M ? '0x60' : '0x')), [[130 * M, 140 * M - 1]]);
  assert.deepEqual((await run((b, u) => (u ? '0x' : b > 134 * M ? '0x60' : '0x')))[0], [0, 147 * M]);
  assert.deepEqual((await run(() => null))[0], [0, 147 * M]);
});

test('group transfers: a small group reads only what each wallet sent, the dev list is not read twice', async () => {
  const row = (from, to) => ({ topics: [L.T.TRANSFER, L.pad(from), L.pad(to)], data: '0x1', blockNumber: '0x1', logIndex: '0x0', transactionHash: '0x1' });
  const outs = [row(DEV, BUYER)], seen = [];
  const job = n => ({ address: TOKEN, s: { head: 147 * M, dev: { mint: { block: n * M }, outs: { [DEV]: outs } } } });
  await swap({ logs: async (lo, hi, topics) => { seen.push(topics.length > 1 ? L.unpad(topics[1]) : 'all'); return topics.length > 1 ? [row(SIDE, BUYER)] : []; } }, async () => {
    const r = await T.groupTransfers(job(130), { members: { [DEV]: {}, [SIDE]: {} } }, null);
    assert.deepEqual(seen, [SIDE]);
    assert.equal(r.all.length, 2);
    assert.equal((await r.sent(DEV))[0], outs[0]);
    const many = Object.fromEntries(Array.from({ length: 20 }, (_, i) => [A(100 + i), {}]));
    assert.equal((await T.groupTransfers(job(130), { members: many }, null)).sent, undefined);
    assert.equal(seen.at(-1), 'all');
  });
});

test('queue: the early answer is public while the rest runs, and leaves when the result comes', async () => {
  const redis = createMockRedis(), url = await redis.listen(), keep = Q.MOD.token;
  let n = 0;
  Q.MOD.token = { progress: () => 0.4, step: async (job, ctx) => {
    if (++n === 1) {
      job.s = {}; job.earlyAt = Date.now(); job.early = { at: job.earlyAt, verdict: 'QUARANTINE', passed: false, reasons: ['VOLUME_24H_LOW'] };
      ctx.show();
      return { done: false };
    }
    return { done: true, result: { kind: 'token', address: job.address, verdict: 'REJECTED', passed: false, reasons: ['DEV_SOLD', 'VOLUME_24H_LOW'] } };
  } };
  try {
    const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' });
    const { job } = await q.submit({ address: A(9), kind: 'token', ip: '1.1.1.1' });
    await q.tick(new L.Deadline(9000));
    const run = (await q.snapshot()).runs[0];
    assert.deepEqual(run.early.reasons, ['VOLUME_24H_LOW']);
    assert.equal((await q.tv()).tv.runs[0].early.verdict, 'QUARANTINE');
    await q.tick(new L.Deadline(9000));
    const done = await q.peek(job.id);
    assert.equal(done.status, 'done');
    assert.equal(done.early, undefined);
    assert.ok(done.earlyAt);
    assert.equal(done.result.verdict, 'REJECTED');
  } finally { Q.MOD.token = keep; await redis.close(); }
});
