'use strict';
// The real money of a pool and the liquidity taken out of it (api/_scan_pool.cjs, scripts/radar/pool_lp.py), 22/12/2026.
const test = require('node:test');
const assert = require('node:assert');
const L = require('../api/_scan_lib.cjs');
const P = require('../api/_scan_pool.cjs');
const T = require('../api/_scan_token.cjs');
const { createMarketFeed } = require('../api/_market_data.cjs');

const TOK = '0x' + '7c'.repeat(20), DEV = '0x' + 'aa'.repeat(20), OTHER = '0x' + 'bb'.repeat(20), PM = L.A.POOL_MANAGER, POOL = '0x' + '11'.repeat(32), POSM = '0x' + 'cc'.repeat(20);
const w = v => BigInt.asUintN(256, BigInt(v)).toString(16).padStart(64, '0');
const mod = (tx, delta, block = 5000, pool = POOL, salt = 1) => ({ address: PM, topics: [P.MODIFY, pool, L.pad(POSM)], data: '0x' + w(-887200) + w(887200) + w(delta) + w(salt), transactionHash: tx, blockNumber: L.hex(block), logIndex: '0x1' });
const moved = (a, b, v) => ({ address: TOK, topics: [L.T.TRANSFER, L.pad(a), L.pad(b)], data: '0x' + w(v), logIndex: '0x2' });
const E18 = 10n ** 18n;

// One V4 pool ETH / TOK at 1 ETH = 1 000 000 TOK, liquidity 1 000 * 1e18: 1 ETH on the other side.
function chain({ events, from, receipts = {}, owner = OTHER, inits = [] }) {
  const init = { topics: [L.T.INIT_V4, POOL, L.pad(L.A.NATIVE), L.pad(TOK)], data: '0x', transactionHash: '0xi', blockNumber: '0x1388' };
  const keep = { call: L.call, batch: L.batch, logs: L.logs };
  const answer = (m, p) => {
    if (m === 'eth_getTransactionByHash') return { from: from[p[0]] };
    if (m === 'eth_getTransactionReceipt') return receipts[p[0]] || { logs: [] };
    const d = p[0].data;
    if (d.startsWith('0x1e2eaeaf')) return '0x' + w(BigInt(1000) << 96n);
    if (d.startsWith('0x313ce567')) return '0x' + w(18);
    if (d.startsWith('0x6352211e')) return '0x' + w(owner);
    throw new Error('call ' + d);
  };
  L.call = async (m, p) => answer(m, p);
  L.batch = async cs => cs.map(([m, p]) => answer(m, p));
  L.logs = async (a, b, topics) => (topics[0] === P.MODIFY ? events.filter(e => e.topics[1] === topics[1]) : topics[0] === L.T.INIT_V4 ? [init] : inits.filter(i => topics[2] === i.topics[2]));
  return () => Object.assign(L, keep);
}
const run = (o, group = [DEV]) => { const back = chain(o); return P.check(TOK, POOL, 0.003, 5000, 9000, new Set(group)).finally(back); };

test('keccak and the pool math', () => {
  assert.equal(P.keccak(Buffer.from('ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)')), P.MODIFY.slice(2));
  const [a, b] = P.amounts(1000, [{ lo: -887200, hi: 887200, liq: 1000n * E18 }]);
  assert.ok(Math.abs(a / 1e18 - 1) < 1e-6 && Math.abs(b / 1e18 - 1e6) < 1);
});

test('real money: only the other side of the pool counts', async () => {
  const r = await run({ events: [mod('0x1', 1000n * E18)], from: { '0x1': DEV } });
  assert.ok(Math.abs(r.usd - 3000) < 1, String(r.usd));                 // 1 ETH at US$ 3 000
  assert.deepEqual([r.out, r.holds], [[], 0]);
});

test('liquidity taken out by the dev empties the pool and is named; the same by a stranger is not the dev', async () => {
  const ev = [mod('0x1', 1000n * E18), mod('0x2', -1000n * E18, 6000)];
  const r = await run({ events: ev, from: { '0x1': DEV, '0x2': DEV }, receipts: { '0x2': { logs: [ev[1], moved(PM, DEV, 5)] } } });
  assert.equal(r.usd, 0);
  assert.deepEqual(r.out, [{ tx: '0x2', wallet: DEV, block: 6000 }]);
  assert.deepEqual((await run({ events: ev, from: { '0x1': DEV, '0x2': OTHER } })).out, []);
});

test('a migration to another pool in the same transaction is not a removal', async () => {
  const other = '0x' + '22'.repeat(32), ev = [mod('0x1', 1000n * E18), mod('0x2', -1000n * E18, 6000)];
  const logs = [ev[1], moved(PM, OTHER, 100), mod('0x2', 900n * E18, 6000, other), moved(OTHER, PM, 95)];
  assert.deepEqual((await run({ events: ev, from: { '0x1': DEV, '0x2': DEV }, receipts: { '0x2': { logs } } })).out, []);
});

test('a position the dev still owns = the dev controls the liquidity', async () => {
  assert.equal((await run({ events: [mod('0x1', 1000n * E18)], from: { '0x1': DEV }, owner: DEV })).holds, 1);
});

test('a linked wallet that opened and emptied another pool', async () => {
  const rug = '0x' + '33'.repeat(32), ev = [mod('0x1', 1000n * E18), mod('0x8', 500n * E18, 4000, rug), mod('0x9', -500n * E18, 4100, rug)];
  const nft = { topics: [L.T.TRANSFER, L.pad(L.A.NATIVE), L.pad(OTHER), '0x1'], transactionHash: '0x8' };
  const receipts = { '0x8': { logs: [{ topics: [L.T.INIT_V4, rug], data: '0x' }, ev[1]] } };
  const back = chain({ events: ev, from: { '0x1': DEV, '0x8': OTHER, '0x9': OTHER }, receipts, inits: [nft] });
  const r = await P.linked(TOK, POOL, { [DEV]: { via: 'seed' }, [OTHER]: { via: 'funder' } }, 5000, 9000).finally(back);
  assert.deepEqual(r.map(x => [x.wallet, x.via, x.pool]), [[OTHER, 'rug', rug]]);
});

test('the market rule and the live quote', async () => {
  const pair = (quote, price = '0.00002', native = '0.00001') => ({ chainId: 'robinhood', baseToken: { address: TOK }, pairAddress: POOL, priceUsd: price, priceNative: native, liquidity: { usd: 20000, quote } });
  assert.ok(T.marketReasons(T.pairRow(pair(200), null)).includes('POOL_MONEY_LOW'));
  assert.ok(!T.marketReasons(T.pairRow(pair(2000), null)).includes('POOL_MONEY_LOW'));
  assert.ok(T.VETO.has('DEV_REMOVED_LIQUIDITY') && T.UNREAD.has('POOL_UNREAD'));
  const feed = createMarketFeed([{ chain: 'robinhood', address: TOK, pool: POOL }], async () => ({ ok: true, json: async () => [pair(200)] }));
  assert.equal(Object.values((await feed()).quotes)[0].poolMoneyUsd, 400);
});
