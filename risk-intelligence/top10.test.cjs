// TOP 10 AO VIVO (Fase AH): what /api/activity passes on from radar/top10.json, the state reader and the quote fields
// the page uses to check the market part of the gate live.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {cleanTop} = require('../api/activity.js');
const {createStateReader} = require('../api/_state.cjs');
const {selectQuote} = require('../api/_market_data.cjs');
const A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40), P = '0x' + 'c'.repeat(64);
const now = Math.floor(Date.now() / 1000);
const doc = extra => ({version: 1, at: now - 60, top: 10, refreshS: 480, list: [
  {token: A, sym: '$OMEGA', o: 3, pool: P, fdv: 41000, liq: 9000, vol24: 22000, mk: 1, sc: now - 3000, rf: now - 200, in: now - 2000,
   g: {dev: 'CLEAN', sl: 14, tr: 60, dl: 3, dh: 1.2, bad: 'x'}, dv: B, dvAt: now - 200, web: 'https://omega.xyz', xu: 'https://x.com/omega_hood',
   cats: ['NEW', 'HACK'], band: 'LOW', lp: 'pons'},
  {token: 'nope', sym: 'X'}], events: [{at: now - 100, k: 'in', token: A, sym: '$OMEGA', sc: now - 3000},
  {at: now - 90, k: 'out', token: B, sym: '<b>', why: ['NO_BUYS_LAST_60_MIN', 'bad code!']}, {at: now, k: 'boom', token: A}],
  scanning: {token: B, sym: '$NEXT', k: 'scan', at: now}, queue: [{token: B, sym: '$NEXT', k: 'scan'}], stats: {candidates: 361, live: 12}, ...extra});

test('cleanTop keeps only well-formed fields', () => {
  const t = cleanTop(doc());
  assert.equal(t.list.length, 1);
  const x = t.list[0];
  assert.equal(x.token, A); assert.equal(x.pool, P); assert.equal(x.mk, 1); assert.equal(x.dv, B); assert.equal(x.lp, 'pons');
  assert.deepEqual(x.cats, ['NEW']); assert.equal(x.g.dev, 'CLEAN'); assert.equal(x.g.bad, undefined);
  assert.equal(x.web, 'https://omega.xyz'); assert.equal(x.xu, 'https://x.com/omega_hood');
  assert.equal(t.events.length, 2); assert.deepEqual(t.events[1].why, ['NO_BUYS_LAST_60_MIN']); assert.equal(t.events[1].sym, 'b');
  assert.equal(t.scanning.token, B); assert.equal(t.stale, false);
});
test('cleanTop passes the RED FLAG tokens (X or website gone) and the daily reading of the project', () => {
  const d = doc({gone: [{token: B, why: ['X_GONE', 'bad code!'], at: now}, {token: 'nope', why: [], at: now}, {token: A, why: ['SITE_GONE']}]});
  d.list[0].pj = {at: now - 50, x: 1, w: 0, secret: 1};
  const t = cleanTop(d);
  assert.deepEqual(t.gone, [{token: B, why: ['X_GONE'], at: now}]);
  assert.deepEqual(t.list[0].pj, {at: now - 50, x: 1, w: 0});
  assert.deepEqual(cleanTop(doc()).gone, []); assert.equal(cleanTop(doc()).list[0].pj, undefined);
});
test('cleanTop refuses a bad document and marks an old one stale', () => {
  assert.equal(cleanTop(null), null); assert.equal(cleanTop({version: 2, list: [], at: now}), null); assert.equal(cleanTop({version: 1, at: now}), null);
  assert.equal(cleanTop(doc({at: now - 3600})).stale, true);
});
test('cleanTop drops links that are not the project site or its X', () => {
  const d = doc(); d.list[0].web = 'https://t.me/omega'; d.list[0].xu = 'https://x.com/a/status/1"onload';
  const x = cleanTop(d).list[0];
  assert.equal(x.web, undefined); assert.equal(x.xu, undefined);
  const d2 = doc(); d2.list[0].web = 'javascript:alert(1)'; assert.equal(cleanTop(d2).list[0].web, undefined);
});
test('state reader: names, 404 = null, cache, stale value on failure', async () => {
  let t = 0, calls = 0, fail = false;
  const fetcher = async url => { calls++; if (fail) throw Error('down'); if (url.includes('missing')) return {status: 404, ok: false};
    return {status: 200, ok: true, json: async () => ({n: calls})}; };
  const read = createStateReader(1000, fetcher, () => t);
  await assert.rejects(read('../secret.json')); await assert.rejects(read('dv/0x12.json'));
  assert.equal(await read('missing.json'), null);
  assert.deepEqual(await read('top10.json'), {n: 2});
  assert.deepEqual(await read('top10.json'), {n: 2});
  t = 2000; fail = true;
  assert.deepEqual(await read('top10.json'), {n: 2});
  assert.deepEqual(await read('dv/' + A + '.json').catch(e => e.message), 'down');
});
test('quote carries the 6h and 5m fields of the market gate', () => {
  const q = selectQuote([{chainId: 'robinhood', baseToken: {address: A}, pairAddress: P, liquidity: {usd: 9000}, priceUsd: '0.001',
    volume: {h6: 1500, h24: 9000}, txns: {h6: {buys: 9, sells: 4}}, priceChange: {m5: -12}}], 'robinhood', A, 1);
  assert.equal(q.volume6h, 1500); assert.equal(q.buys6h, 9); assert.equal(q.sells6h, 4); assert.equal(q.change5m, -12);
});
test('cleanTop passes TOKENS REJEITADOS: kind, reason codes and the dev map', () => {
  const t = cleanTop(doc({rejected: [
    {token: B, sym: '$HRGL', rk: 'perm', why: ['DEV_SIDE_WALLET_SOLD', '<script>'], rj: now - 50, dv: A, fdv: 30000, g: {dev: 'SOLD'}},
    {token: A, sym: '$OMEGA', rk: 'weird', why: ['NO_BUYS_LAST_60_MIN'], rj: now - 10},
    {token: A, sym: '$BAD'}, {token: 'nope', rj: now}]}));
  assert.equal(t.rejected.length, 2);
  assert.equal(t.rejected[0].rk, 'perm'); assert.deepEqual(t.rejected[0].why, ['DEV_SIDE_WALLET_SOLD']);
  assert.equal(t.rejected[0].dv, A); assert.equal(t.rejected[0].g.dev, null); assert.equal(t.rejected[0].rj, now - 50);
  assert.equal(t.rejected[1].rk, 'mkt');
  assert.deepEqual(cleanTop(doc()).rejected, []);
});

test('case files: only well-formed fields go to the page', () => {
  const T = '0x' + '1'.repeat(40), D = '0x' + '2'.repeat(40);
  const c = {token: T, sym: '$X<b>', dev: D, k: 'boom', why: ['DEV_SOLD', 'bad!'], at: 5, fn: 2, mapAt: 9,
    links: [{a: D, r: 'dev', with: [{token: T, sym: '$Y', r: 'side'}, {token: 'x', r: 'dev'}]}, {a: 'no', r: 'dev'}, {a: D, r: 'owner'}]};
  const out = require('../api/activity.js').cleanTop({version: 1, at: 10, list: [], cases: [c, {token: T}, null]});
  assert.equal(out.cases.length, 1);
  assert.deepEqual(out.cases[0], {token: T, sym: '$Xb', dev: D, k: 'contract', why: ['DEV_SOLD'], at: 5, fn: 2, mapAt: 9,
    links: [{a: D, r: 'dev', with: [{token: T, sym: '$Y', r: 'side'}]}]});
});
test('cleanTop passes the observation of a token nobody bought in a day', () => {
  const r = cleanTop(doc({rejected: [{token: A, rk: 'obs', why: ['NO_BUYS_LAST_60_MIN'], rj: now - 9, ob: now - 9, fn: 2, nx: now + 99},
    {token: B, rk: 'mkt', why: [], rj: now, ob: 5}]})).rejected;
  assert.equal(r[0].rk, 'obs'); assert.equal(r[0].ob, now - 9); assert.equal(r[0].fn, 2); assert.equal(r[0].nx, now + 99);
  assert.equal(r[1].ob, undefined);
});

test('Base live list: the same cleaning, with the last look at the dev', () => {
  const x = cleanTop(doc({chain: 'base', list: [{token: A, sym: '$MNX', o: 2.4, mk: 1, rf: now, mc: now - 30, dv: B, dvAt: now, g: {dev: 'CLEAN'}}]})).list[0];
  assert.equal(x.mc, now - 30); assert.equal(x.dv, B); assert.equal(x.o, 2.4);
});
test('state reader opens the Base dev maps and nothing outside', async () => {
  const read = createStateReader(1000, async () => ({ok: true, status: 200, json: async () => ({v: 1})}));
  assert.deepEqual(await read('dvb/' + A + '.json'), {v: 1});
  await assert.rejects(read('dvc/' + A + '.json'));
});

test('the volume level reaches the page, the standard of the market does not', () => {
  const r = cleanTop(doc({std: {low: 2500, high: 28600}, list: [{token: A, sym: '$A', vl: 2}, {token: '0x' + 'b'.repeat(40), sym: '$B', vl: 7}]}));
  assert.deepEqual(r.list.map(x => x.vl), [2, null]);
  assert.ok(!JSON.stringify(r).includes('28600'));
});

test('phase 2: only well-formed lines and links go to the page', () => {
  const l = {a: B, u: 120, s: 3, h: 0, n: 1, at: now - 99, tx: '0x' + 'c'.repeat(64)};
  const t = cleanTop(doc({phase2: [{token: A, sym: '$NEW', at: now - 9, st: 'below', why: [], p: 12, n: 14, id: 'abc1', dv: B, lk: [l, {a: 'x', u: 1, at: 1}, {...l, tx: '"><'}]},
    {token: A, st: 'hacked', at: now}, {token: 'nope', st: 'in', at: now}, {token: B, sym: '<b>', at: now, st: 'out', why: ['DEV_SOLD', '<i>'], id: '<x>'}],
    events: [{k: 'acc', token: A, at: now, sym: '$NEW'}, {k: 'below', token: A, at: now, sym: '$NEW', p: 12}, {k: 'zzz', token: A, at: now}]}));
  assert.equal(t.phase2.length, 2);
  assert.deepEqual(t.phase2[0].lk, [l, {a: B, u: 120, s: 3, h: 0, n: 1, at: now - 99}]);
  assert.equal(t.phase2[0].p, 12);
  assert.equal(t.phase2[1].sym, 'b');
  assert.deepEqual(t.phase2[1].why, ['DEV_SOLD']);
  assert.equal(t.phase2[1].id, undefined);
  assert.deepEqual(t.events.map(e => e.k), ['acc', 'below']);
  assert.deepEqual(cleanTop(doc()).phase2, []);
});

test('rotation of the wallets: only well-formed changes go to the page', () => {
  const {cleanWallets} = require('../api/activity.js');
  const A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40);
  const d = cleanWallets({version: 1, at: 1, scoresAt: '2026-12-24', swaps: [
    {at: 5, in: {a: A, s: 60, ps: [[B, '<b>X', 1, 1, 50, 60, 1.2, 0, null, 9, 1], ['bad']]}, out: {a: B, s: 50, why: 'IDLE'}}, {at: 5, in: {a: 'x', s: 1}, out: {a: B}}],
    now: [{a: A, s: 60.5, at: 9, n: 4, evil: 1}, {a: B, s: 'x', at: 9}],
    line: [{a: A, s: 61, st: 'ready', live: 1, ps: ['never']}], weak: [{a: B, s: 1, why: '<script>'}], refused: [], funders: {x: 1}});
  assert.equal(d.swaps.length, 1);
  assert.deepEqual(d.swaps[0].in.ps, [[B, 'bX', 1, 1, 50, 60, 1.2, 0, null, 9, 1]]);
  assert.deepEqual([d.now.length, d.now[0].s, d.now[0].evil], [1, 60.5, undefined]);
  assert.equal(d.line[0].ps, undefined);
  assert.equal(d.weak[0].why, null);
  assert.equal(d.funders, undefined);
  assert.equal(cleanWallets(null), null);
});

test('a preview reads the live lists of the site and falls back to its own branch', () => {
  const {branches} = require('../api/_state.cjs');
  assert.deepEqual(branches('top10.json', 'production'), ['nexora-radar-state']);
  assert.deepEqual(branches('top10.json', 'preview'), ['nexora-radar-state', 'nexora-radar-state-preview']);
  assert.equal(branches('wallets.json', 'preview')[0], 'nexora-radar-state-preview');
});
