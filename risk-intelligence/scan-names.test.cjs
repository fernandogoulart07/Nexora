'use strict';
// The addresses of the scanned tokens, nexorapons.app/$name (api/_scan_names.cjs).   node --test risk-intelligence/scan-names.test.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const L = require('../api/_scan_lib.cjs');
const Q = require('../api/_scan_queue.cjs');
const N = require('../api/_scan_names.cjs');
const SITE = require('../data/nexora_names.json').names;
const { createMockRedis } = require('./scan-mock-redis.cjs');

const A = (n, end = '') => ('0x' + String(n).repeat(40)).slice(0, 42 - end.length) + end;
const [siteName, siteToken] = Object.entries(SITE)[0];

async function withQueue(fn, env = { VERCEL_ENV: 'preview' }) {
  const redis = createMockRedis(), url = await redis.listen(), saved = { ...Q.MOD };
  try { await fn(new Q.Queue(new L.RestStore(url, 'test-token'), env), redis); } finally { Object.assign(Q.MOD, saved); await redis.close(); }
}
const mod = (result, symbol) => ({
  step: async job => { job.s = { meta: { symbol: symbol || null } }; return { done: true, result: { kind: job.kind, address: job.address, ...result } }; },
  progress: () => 1,
});

test('names: the first contract keeps the name, another one gets the end of its contract, for good', async () => {
  await withQueue(async q => {
    const claim = (a, s) => N.claim(q.store, q.k('names'), a, s);
    assert.equal(await claim(A(1), 'FOO'), 'foo');
    assert.equal(await claim(A(2, 'beef'), 'Foo'), 'foo-beef');
    assert.equal(await claim(A(1), '$foo'), 'foo');                       // sent again: the same address
    assert.equal(await claim(A(2, 'beef'), 'FOO'), 'foo-beef');
    assert.equal(await claim(A(3, 'beef'), 'FOO'), 'foo-3333');           // even the end of the contract was taken
    assert.equal(await claim(A(4), '!!!'), 'token');
  });
});

test('names: a token of the site always keeps its own, and nobody else gets it', async () => {
  await withQueue(async q => {
    const claim = (a, s) => N.claim(q.store, q.k('names'), a, s);
    assert.equal(await claim(A(5, 'cafe'), siteName), siteName + '-cafe');
    assert.equal(await claim(siteToken, 'whatever'), siteName);
    assert.equal((await N.find(q.store, q.k('names'), '$' + siteName.toUpperCase())).address, siteToken);
    assert.equal((await N.find(q.store, q.k('names'), siteName + '-' + siteToken.slice(-4))).address, siteToken);
  });
});

test('queue: a token sent with its symbol has its address at once, and the lists carry it', async () => {
  await withQueue(async q => {
    const { job } = await q.submit({ address: A(6), kind: 'token', symbol: 'New One', ip: '1.1.1.1' });
    assert.equal(job.sl, 'new-one');
    assert.equal((await q.snapshot()).waiting[0].sl, 'new-one');
    assert.equal((await q.status(job.id)).sl, 'new-one');
    assert.equal((await q.tv()).tv.next[0].sl, 'new-one');
    const w = await q.submit({ address: A(7), kind: 'wallet', ip: '1.1.1.1' });
    assert.equal(w.job.sl, undefined);
  });
});

test('queue: the address opens the analysis by name, by name + contract and by contract', async () => {
  await withQueue(async q => {
    Q.MOD.token = mod({ verdict: 'REJECTED', passed: false, reasons: ['DEV_SOLD'] }, 'LATE');
    const { job } = await q.submit({ address: A(8, 'f00d'), kind: 'token', symbol: null, ip: '1.1.1.1' });
    assert.equal(await q.byName('late'), null);                            // nobody knows the symbol yet
    assert.equal((await q.byName(A(8, 'f00d').toUpperCase().replace('0X', '0x'))).job.id, job.id);
    await q.tick(new L.Deadline(20000));                                   // the symbol comes with the analysis
    for (const n of ['late', '$LATE', 'late-f00d', 'late-8888', A(8, 'f00d')]) assert.equal((await q.byName(n)).job.id, job.id, n);
    assert.equal((await q.byName('late')).job.status, 'done');
    assert.equal(await q.byName('late-beef'), null);
    assert.equal(await q.byName('nothing'), null);
    assert.equal(await q.byName(A(9)), null);
  });
});

test('queue: after the 3 days the address still knows the contract, when it was analysed and how it ended', async () => {
  await withQueue(async q => {
    Q.MOD.token = mod({ verdict: 'REJECTED', passed: false, reasons: ['DEV_SOLD'] });
    const { job } = await q.submit({ address: A(1), kind: 'token', symbol: 'OLD', ip: '1.1.1.1' });
    await q.tick(new L.Deadline(20000));
    await q.cmd('DEL', q.k('job:' + job.id), q.k('addr:token:' + A(1)));
    const { gone } = await q.byName('/$old'.slice(1));
    assert.equal(gone.address, A(1));
    assert.equal(gone.symbol, 'OLD');
    assert.equal(gone.v, 'no');
    assert.ok(Date.now() / 1000 - gone.at < 60);
  });
});

test('test site: a name is looked up in the queue of the site, the newest one first', () => {
  const jobs = [{ id: 'a', kind: 'token', address: A(1), symbol: 'FOO', createdAt: 1 }, { id: 'b', kind: 'token', address: A(2, 'beef'), symbol: 'foo', createdAt: 2 },
    { id: 'c', kind: 'wallet', address: A(3), symbol: null, createdAt: 3 }];
  assert.equal(N.among(jobs, 'foo').id, 'b');
  assert.equal(N.among(jobs, 'foo-1111').id, 'a');
  assert.equal(N.among(jobs, A(3)).id, 'c');
  assert.equal(N.among(jobs, 'bar'), null);
});
