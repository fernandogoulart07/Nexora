'use strict';
// The launch window read by old state (api/_scan_sends.cjs) gives the same wallets as reading every block (22/12/2026).
const test = require('node:test');
const assert = require('node:assert');
const L = require('../api/_scan_lib.cjs');
const S = require('../api/_scan_sends.cjs');
const T = require('../api/_scan_token.cjs');

const A = n => '0x' + n.toString(16).padStart(40, 'a');
const DEV = A(1), FUND = A(2), SIB = A(3), SIDE = A(4), SIDE2 = A(5), SHOP = A(6), BUSY = A(7), POOL = A(8), LO = 10000, HI = 14000, E15 = 10n ** 15n;
// [block, from, to, value in 0.001 ETH]
const TXS = [[10000, FUND, DEV, 900], [10050, FUND, SIB, 40], [10400, DEV, SIDE, 100], [10401, DEV, SIDE, 7], [10402, DEV, POOL, 0], [11111, DEV, BUSY, 3], [11500, SIDE, SIDE2, 50],
  [12000, SIDE2, DEV, 10], [13999, DEV, SHOP, 5], [14000, DEV, SIDE2, 1], [14001, DEV, A(9), 1], ...Array.from({ length: 14 }, (_, i) => [11200 + i, BUSY, A(100 + i), 1])];

function chain(o = {}) {
  const txs = o.txs || TXS, keep = { batch: L.batch, codeKinds: L.codeKinds }, seen = { blocks: 0 };
  const at = (a, b) => txs.reduce((s, [n, f, t, v]) => (n > b ? s : [s[0] + (f === a), s[1] + (t === a ? BigInt(v) * E15 : 0n) - (f === a ? BigInt(v) * E15 + 1n : 0n)]), [0, 10n ** 21n]);
  L.batch = async (calls, opt = {}) => calls.map(([m, p]) => {
    if (m === 'eth_getBlockByNumber') {
      seen.blocks++;
      const n = Number(p[0]);
      return { transactions: txs.filter(x => x[0] === n && !(o.hide && x[2] === o.hide)).map(([, f, t, v]) => ({ from: f, to: t, value: '0x' + (BigInt(v) * E15).toString(16), type: '0x2' })) };
    }
    const b = p[1] === 'latest' ? 1e9 : Number(p[1]), s = at(p[0], b);
    if (o.lie && opt.urls && opt.urls[0] === S.URLS[1]) return '0x1';
    if (o.down && opt.urls) return null;
    return '0x' + (m === 'eth_getBalance' ? s[1] : s[0]).toString(16);
  });
  L.codeKinds = async list => Object.fromEntries(list.map(a => [a, a === POOL ? 'contract' : 'eoa']));
  return { seen, back: () => Object.assign(L, keep) };
}
async function scan(full, o) {
  process.env.SCAN_FULL_WINDOW = full ? '1' : '';
  const c = chain(o), job = { address: A(50), s: { head: 20000, dev: { mint: { block: 12000, signer: DEV, tx: '0x1' }, cluster: { [DEV]: 0 } }, deep: { status: null } } };
  const dp = job.s.deep;
  Object.assign(dp, { phase: full ? 'scan' : 'fast', lo: LO, hi: HI, cursor: LO, dev: DEV, infra: [A(50)], tracked: { [DEV]: [0, 0, 'seed'] }, rows: [], fan: {}, back: [], pass: null });
  try {
    assert.equal(await T.deepScan(job, { deadline: new L.Deadline(60000) }), true);
    const g = await T.ethCluster([DEV], DEV, dp.rows, new Set(dp.infra));
    return { g, dp, blocks: c.seen.blocks };
  } finally { c.back(); delete process.env.SCAN_FULL_WINDOW; }
}

test('same wallets, same services and same dev rows as the full read, with a few blocks', async () => {
  const fast = await scan(false), full = await scan(true);
  assert.equal(fast.dp.method, 'state');
  assert.deepEqual(fast.g, full.g);
  // The full read can repeat a row in its second pass (a wallet paid again later by a closer one): compared once each.
  const mine = r => [...new Set(r.dp.rows.filter(x => x[1] === DEV || x[2] === DEV).map(String))].sort();
  assert.deepEqual(mine(fast), mine(full));
  assert.deepEqual(Object.keys(fast.g.members).sort(), [DEV, FUND, SIB, SIDE, SIDE2, SHOP].sort());       // BUSY paid 14 wallets: a service
  assert.ok(fast.blocks < 60 && full.blocks > 3900, fast.blocks + ' / ' + full.blocks);
});

test('the two nodes disagree, or a transaction the nonce counts is missing: every block is read instead', async () => {
  for (const o of [{ lie: true }, { down: true }]) {
    const r = await scan(false, o);
    assert.ok(r.dp.slow && !r.dp.method);
    assert.ok(r.g.members[SIDE] && r.g.members[SIB]);
  }
  assert.match((await scan(false, { hide: SHOP })).dp.slow, /transactions missing/);
});

test('a wallet found only in the second pass of the full read keeps the fan-out of its later sends (the $Mike case)', async () => {
  // MID paid HUB before the dev paid MID, and HUB then paid 14 wallets: HUB is a service, not a wallet of the dev.
  const MID = A(20), HUB = A(21);
  const txs = [[10500, MID, HUB, 30], ...Array.from({ length: 14 }, (_, i) => [10600 + i, HUB, A(200 + i), 1]), [13000, DEV, MID, 30]];
  for (const full of [false, true]) {
    const r = await scan(full, { txs });
    assert.deepEqual(Object.keys(r.g.members).sort(), [DEV, MID].sort(), full ? 'full' : 'fast');
  }
});
