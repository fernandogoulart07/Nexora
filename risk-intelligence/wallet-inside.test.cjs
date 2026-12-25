// Style of each wallet and who is still in a token (25/12/2026): scripts/wallet_inside.js, /api/activity `holds`, the bar on the server
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..'), A = n => '0x' + String(n).padStart(40, '0');
const {clean} = require('../api/activity.js');

function page(lang = 'en') {
  const box = {document: {addEventListener() {}, documentElement: {lang}}, self: {}, console, Date, ut: {view: 'token', id: 't1'},
    nxV3: {styles: [5, 60], scoresAt: '2026-12-24T07:09:00Z'}, nxV3Act: {data: null}, ee: [], te: [], ne: [], ae: {}, se: {}, Xe: [], R() { box.drawn = (box.drawn || 0) + 1; }, X: () => ({}), q: () => '',
    nxV3Sections() {}, nxV3T: (en, pt) => lang === 'pt' ? pt : en, nxV3Num: String, nxV3Usd: x => '$' + x, nxV3WalletOf: a => box.ee.find(w => w.full === a), nxV3Link(t, rows) { box.links = (box.links || []).concat([[t.full, rows]]); }};
  vm.createContext(box);
  vm.runInContext(fs.readFileSync(path.join(root, 'scripts/wallet_inside.js'), 'utf8'), box);
  return box;
}

test('the API passes the live balances field by field', () => {
  const T = A(9), base = {version: 1, events: [], updatedAt: 5};
  const out = clean({...base, holds: {at: 7, evil: 1, t: {[T]: {i: [[A(1), 30.5, 'x'], ['<b>', 1]], o: [A(2), 'nope'], z: 1}, bad: {i: [], o: []}, [A(8)]: {i: 'x', o: []}}},
    convergence: [{token: T, symbol: 'T', buyers: 6, still: 1, who: [A(1)]}]});
  assert.deepEqual(out.holds, {at: 7, t: {[T]: {i: [[A(1).slice(0, 10), 30.5]], o: [A(2).slice(0, 10)]}}});
  assert.equal(out.convergence[0].still, 1);
  assert.equal('who' in out.convergence[0], false);
  assert.ok(!clean(base).holds);
});

test('style: how long a wallet usually stays, in both languages', () => {
  const p = page(), s = m => p.nxWiStyle({hd: m});
  assert.deepEqual([s(0.4), s(4.9), s(5), s(59), s(60), s(9000), s(null), s(undefined)], ['f', 'f', 'q', 'q', 'p', 'p', null, null]);
  assert.deepEqual([0.4, 14, 84, 300, 4320].map(p.nxWiTook), ['under 1 min', '~14 min', '~84 min', '~5 h', '~3 days']);
  assert.equal(page('pt').nxWiTook(0.4), 'menos de 1 min');
  assert.equal(p.nxWiTag({}), '—');
});

test('who is still in: live balances win, an old reading is ignored, a buy of the feed becomes a link', () => {
  const p = page(), now = Date.now() / 1000, T = A(9), U = A(8);
  const w = [1, 2, 3].map(n => ({id: 'w' + n, full: A(1e6 + n).replace('0x000', '0x' + n + n + n), s: 70, evidence: [{tokenId: 't1', open: 50}]}));
  const t = {id: 't1', full: T, e: w.map(x => ({w: x.id, t: 't1', rc: 1, al: 9}))}, u = {id: 't2', full: U, e: []};
  Object.assign(p, {ee: w, te: [t, u], ne: t.e, ae: Object.fromEntries(w.map(x => [x.id, x])), se: {t1: t, t2: u}});
  assert.equal(p.nxWiToken(t).live, false);
  const key = x => x.full.slice(0, 10), feed = {events: [{wallet: w[0].full, token: U, side: 'buy', usd: 40, at: now - 60}, {wallet: w[1].full, token: U, side: 'buy', usd: 4, at: now - 50}]};
  p.nxV3Act.data = {...feed, holds: {at: now - 3000, t: {[T]: {i: [], o: w.map(key)}}}};
  p.nxWiSync();
  assert.equal(p.nxWiToken(t).live, false);                              // 50 minutes old: the page says nothing about now
  p.nxV3Act.data = {...feed, holds: {at: now - 60, t: {[T]: {i: [[key(w[0]), 31]], o: [key(w[1])]}}}};
  p.nxWiSync();
  assert.deepEqual({...p.nxWiToken(t), at: 0}, {n: 3, i: 1, o: 1, u: 1, live: true, at: 0});
  assert.deepEqual(t.e.map(e => e.rc), [1, .15, 1]);                     // the gold line follows the balance
  assert.equal(w[0].evidence[0].open, 31);
  assert.equal('open' in w[1].evidence[0], false);
  assert.ok(p.drawn >= 1);
  assert.deepEqual(p.links.map(x => [x[0], x[1].length, x[1][0].a])[0], [U, 1, w[0].full]);   // US$ 4 is dust: no link
  assert.ok(p.links.every(x => x[1][0].a === w[0].full));
  assert.match(p.nxWiTokenSay(t), /3 wallets of the map bought .*1 still in, 1 already left/);
});

test('a buy of the feed says how long that round lasted', () => {
  const p = page(), ev = (side, at, token = A(9)) => ({wallet: A(1), token, side, at});
  const b = ev('buy', 1000), sell = ev('sell', 1180), again = ev('buy', 2000);
  assert.equal(p.nxWiBuy(b, [b, sell]), '');                             // no balance read: it may have sold only a part
  assert.match(p.nxWiBuy(b, [again, sell, b]), /LEFT AFTER 3 MIN/);
  p.NXWI.h = {at: 1, t: {[A(9)]: {i: [], o: [A(1).slice(0, 10)]}}};
  assert.match(p.nxWiBuy(b, [sell, b]), /LEFT AFTER 3 MIN/);
  p.NXWI.h.t[A(9)] = {i: [[A(1).slice(0, 10), 40]], o: []};
  assert.match(p.nxWiBuy(b, [b]), /STILL IN/);
  assert.equal(p.nxWiBuy(sell, [b, sell]), '');
});

test('the bar of the map is one for the site and the queue, and its numbers never go to the page', () => {
  const W = require('../api/_scan_data.json').wallet, py = require('child_process').execFileSync('python3', ['-c', 'import wallets_v3 as w; print(float(w.MIN_SCORE), w.MIN_CLOSED, int(w.STRICT))'], {cwd: path.join(root, 'scripts')});
  assert.deepEqual([W.MAP_MIN_SCORE, W.MAP_MIN_CLOSED, W.MAP_WITHOUT_BEST], String(py).trim().split(' ').map(Number));
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  for (const name of ['MIN_SCORE', 'MIN_CLOSED', 'WIDE_SCORE', 'WITHOUT_BEST', 'without_best']) assert.ok(!html.includes(name), name);
});
