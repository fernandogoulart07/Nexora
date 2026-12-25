'use strict';
// Tests of NEXORA PREMIUM on the server (21/12/2026): the $NEXORA balance check (api/_premium.cjs) and the scan queue refusing a
// submission without it (api/scan.js). No network: the RPC call (L.batch) is replaced and the queue runs on an in-memory Redis.
//   node --test risk-intelligence/premium.test.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { createMockRedis } = require('./scan-mock-redis.cjs');

const API = path.join(__dirname, '..', 'api');
const L = require(path.join(API, '_scan_lib.cjs'));
const P = require(path.join(API, '_premium.cjs'));

const HOLDER = '0x5ffc2cb505ee26777ccd847b23a57b3361acd068';
const UNIT = 10n ** 18n;
const hex = n => '0x' + n.toString(16).padStart(64, '0');

async function withBalance(value, fn) {
  const saved = L.batch;
  const seen = [];
  L.batch = async calls => { seen.push(calls); return calls.map(() => (value == null ? null : hex(value))); };
  try { await fn(seen); } finally { L.batch = saved; }
}

test('config comes from the build: $NEXORA on Robinhood, 250,000 minimum', () => {
  assert.equal(P.CFG.on, true);
  assert.equal(P.CFG.token, '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6');
  assert.equal(P.CFG.min, 250000);
  assert.equal(P.CFG.dec, 18);
  assert.equal(P.CFG.chain, 4663);
});

test('no holder or a bad address = no_wallet, without calling the RPC', async () => {
  await withBalance(0n, async seen => {
    for (const h of [undefined, null, '', '0x123', 'abc', HOLDER + '00']) {
      assert.deepEqual(await P.check(h), { ok: false, reason: 'no_wallet' });
    }
    assert.equal(seen.length, 0);
  });
});

test('balanceOf of the holder on the $NEXORA contract', async () => {
  await withBalance(250000n * UNIT, async seen => {
    const r = await P.check(HOLDER.toUpperCase().replace('0X', '0x'));
    assert.equal(r.ok, true);
    const [[method, [call, tag]]] = seen[0];
    assert.equal(method, 'eth_call');
    assert.equal(call.to, P.CFG.token);
    assert.equal(call.data, '0x70a08231' + HOLDER.slice(2).padStart(64, '0'));
    assert.equal(tag, 'latest');
  });
});

test('exactly the minimum passes; one wei less does not', async () => {
  await withBalance(250000n * UNIT, async () => {
    assert.deepEqual(await P.check(HOLDER), { ok: true, reason: null, tokens: 250000 });
  });
  await withBalance(250000n * UNIT - 1n, async () => {
    const r = await P.check(HOLDER);
    assert.equal(r.ok, false);
    assert.equal(r.reason, 'low_balance');
    assert.ok(r.tokens > 249999.9 && r.tokens <= 250000);
  });
  await withBalance(1234n * UNIT + UNIT / 2n, async () => {
    assert.deepEqual(await P.check(HOLDER), { ok: false, reason: 'low_balance', tokens: 1234.5 });
  });
});

test('RPC without an answer = unavailable (never lets it through)', async () => {
  await withBalance(null, async () => {
    assert.deepEqual(await P.check(HOLDER), { ok: false, reason: 'unavailable' });
  });
});

test('turned off in the build = no check', async () => {
  const saved = P.CFG.on;
  P.CFG.on = false;
  try {
    await withBalance(0n, async seen => {
      assert.deepEqual(await P.check(null), { ok: true, off: true });
      assert.equal(seen.length, 0);
    });
  } finally { P.CFG.on = saved; }
});

// The free scans have a date: the tests set it themselves, so they mean the same before and after 3 January 2027.
async function withPromo(promo, fn) {
  const saved = P.CFG.promo;
  P.CFG.promo = promo;
  try { await fn(); } finally { P.CFG.promo = saved; }
}
const PROMO = { id: 't', max: 3, until: Date.now() + 3600e3, day: 300 };
const TOKEN = '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086', OTHER = i => '0x' + String(i).padStart(40, '1');

// The handler of /api/scan, with the queue on an in-memory Redis (its own one, or a shared one to send several times).
async function post(body, shared) {
  const redis = shared || createMockRedis();
  const url = shared ? shared.url : await redis.listen();
  const env = { ...process.env };
  process.env.KV_REST_API_URL = url;
  process.env.KV_REST_API_TOKEN = 'test-token';
  process.env.VERCEL_ENV = 'preview';
  const handler = require(path.join(API, 'scan.js'));
  const out = { code: 0, body: null, headers: {} };
  const res = {
    setHeader(k, v) { out.headers[k.toLowerCase()] = v; },
    status(c) { out.code = c; return this; },
    json(b) { out.body = b; return this; },
  };
  try {
    await handler(Object.assign({ method: 'POST', body, query: {}, headers: {}, socket: {} }, body && body.get ? { method: 'GET', query: body.get } : {}), res);
  } finally {
    for (const k of ['KV_REST_API_URL', 'KV_REST_API_TOKEN', 'VERCEL_ENV']) {
      if (env[k] == null) delete process.env[k]; else process.env[k] = env[k];
    }
    if (!shared) await redis.close();
  }
  return out;
}

test('/api/scan: no holder = 403 premium_required, nothing queued', async () => {
  await withBalance(0n, async seen => {
    const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086' });
    assert.equal(r.code, 403);
    assert.deepEqual(r.body, { error: 'premium_required', reason: 'no_wallet', min: 250000, have: null });
    assert.equal(seen.length, 0);
  });
});

test('/api/scan: holder below the minimum, no promotion = 403 with the balance', async () => {
  await withPromo(null, () => withBalance(1000n * UNIT, async () => {
    const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086', holder: HOLDER });
    assert.equal(r.code, 403);
    assert.deepEqual(r.body, { error: 'premium_required', reason: 'low_balance', min: 250000, have: 1000 });
  }));
});

test('/api/scan: balance cannot be read = 503, not queued', async () => {
  await withBalance(null, async () => {
    const r = await post({ address: '0x4e25ae79a1bba3a3aed68e9aa0ee2437ba70f086', holder: HOLDER });
    assert.equal(r.code, 503);
    assert.deepEqual(r.body, { error: 'unavailable' });
  });
});

test('/api/scan: a bad address is refused before the balance is read', async () => {
  await withBalance(0n, async seen => {
    const r = await post({ address: 'hello', holder: HOLDER });
    assert.equal(r.code, 400);
    assert.equal(seen.length, 0);
  });
});

// ---- free scans until 3 January 2027 (25/12/2026). The chain is replaced too: 'token' or 'wallet' is what classify() finds.
async function withChain(tokens, fn, kind = () => 'token') {
  const saved = L.batch;
  L.batch = async calls => calls.map(([m, [x]]) => m === 'eth_call' && x.data.startsWith('0x70a08231') ? hex(tokens)
    : m === 'eth_getCode' ? (kind(x) === 'token' ? '0x6080' : '0x') : m === 'eth_call' ? hex(10n ** 27n) : '0x5');
  const redis = createMockRedis();
  redis.url = await redis.listen();
  try { await withPromo(PROMO, () => fn(redis)); } finally { L.batch = saved; await redis.close(); }
}

test('free scans: the date in the build is the end of 3 January 2027 in Brasilia', () => {
  const c = require(path.join(API, '_premium.json')).promo;
  assert.equal(c.max, 3);
  assert.equal(new Date(c.until).toISOString(), '2027-01-04T03:00:00.000Z');
  assert.ok(P.promo(c.until - 1));
  assert.equal(P.promo(c.until), null);
});

test('free scans: a connected wallet with no $NEXORA sends 3 tokens, the 4th asks for premium', async () => {
  await withChain(0n, async redis => {
    for (const left of [2, 1, 0]) {
      const r = await post({ address: OTHER(left), holder: HOLDER }, redis);
      assert.equal(r.code, 200, JSON.stringify(r.body));
      assert.equal(r.body.ok, true);
      assert.deepEqual(r.body.free, { max: 3, left, until: PROMO.until });
    }
    const r = await post({ address: OTHER(9), holder: HOLDER }, redis);
    assert.equal(r.code, 403);
    assert.equal(r.body.reason, 'free_used');
    assert.equal(r.body.free.left, 0);
    assert.equal((await post({ get: { free: HOLDER } }, redis)).body.free.left, 0);
    assert.equal((await post({ get: { free: OTHER(5) } }, redis)).body.free.left, 3);
  });
});

test('free scans: a result that already existed is not charged', async () => {
  await withChain(0n, async redis => {
    assert.equal((await post({ address: TOKEN, holder: HOLDER }, redis)).body.free.left, 2);
    const r = await post({ address: TOKEN, holder: HOLDER }, redis);
    assert.equal(r.body.reused, true);
    assert.equal(r.body.free.left, 2);
  });
});

test('free scans: only tokens, and only with a wallet', async () => {
  await withChain(0n, async redis => {
    const r = await post({ address: OTHER(1), holder: HOLDER }, redis);
    assert.equal(r.code, 403);
    assert.equal(r.body.reason, 'free_token_only');
    assert.equal(r.body.free.left, 3);
    assert.equal((await post({ address: OTHER(1) }, redis)).body.reason, 'no_wallet');
  }, () => 'wallet');
});

test('free scans: a premium wallet is never counted', async () => {
  await withChain(250000n * UNIT, async redis => {
    const r = await post({ address: OTHER(1), holder: HOLDER }, redis);
    assert.equal(r.body.ok, true);
    assert.equal(r.body.free, undefined);
    assert.equal([...redis.data.keys()].some(k => k.includes('free:')), false);
  });
});

test('free scans: the ceiling of the day stops new ones and gives the scan back', async () => {
  await withChain(0n, async redis => {
    P.CFG.promo = { ...PROMO, day: 1 };
    assert.equal((await post({ address: OTHER(1), holder: HOLDER }, redis)).body.ok, true);
    const r = await post({ address: OTHER(2), holder: OTHER(7) }, redis);
    assert.equal(r.code, 403);
    assert.equal(r.body.reason, 'free_day');
    assert.equal(r.body.free.left, 3);
  });
});
