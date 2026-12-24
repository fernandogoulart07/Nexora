// The address of a token (scripts/addresses.py, scripts/addresses.js): the build and the page give the same name, and a name never moves.
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const { execFileSync } = require('node:child_process');
const root = path.join(__dirname, '..'), read = f => fs.readFileSync(path.join(root, f), 'utf8');
const py = (code, arg) => JSON.parse(execFileSync('python3', ['-c', `import sys,json;sys.path.insert(0,${JSON.stringify(path.join(root, 'scripts'))});import addresses as a;x=json.loads(sys.argv[1]);${code}`, JSON.stringify(arg)], { encoding: 'utf8' }));
const src = read('scripts/addresses.js');
const page = (te, ad) => new Function('te', 'nxV3', 'nxAd', src.slice(src.indexOf('const nxAdClean'), src.indexOf('const nxAdKey')) + ';return {base:nxAdBase,map:nxAdMap};')(te, { ad }, { of: null, n: 0 });

test('the same name in the build and on the page', () => {
  const syms = ['$OVRD', '$HRGL·F086', '$THÖNK', '$Ξ', '$基地牛', '$e/opt', '$HI-001', '$A.I', '$$$', '$C++', '$<b>x</b>', '$' + 'LONG'.repeat(12), '$a_b_'];
  assert.deepEqual(syms.map(page([], {}).base), py('print(json.dumps([a.base(s) for s in x]))', syms));
  assert.deepEqual(syms.map(require('../api/_scan_names.cjs').base), syms.map(page([], {}).base));      // and on the server, for the scanned ones
  for (const s of syms) assert.match(page([], {}).base(s), /^[\p{L}\p{N}_-]{1,24}$/u);
});
test('a clone never takes the name, and a name stays with the token that left the site', () => {
  const A = '0x' + '1'.repeat(36) + 'aaaa', B = '0x' + '2'.repeat(36) + 'bbbb', C = '0x' + '3'.repeat(36) + 'bbbb';
  const run = (names, ...ts) => py('names=a.assign(x[1],x[0]);print(json.dumps([names,[t["sl"] for t in x[1]]]))', [names, ts.map(([sym, full]) => ({ sym, full }))]);
  let [names, sl] = run({}, ['$FOO', A]);
  assert.deepEqual(sl, ['foo']);
  [names, sl] = run(names, ['$FOO', B]);                       // A left, another FOO came in
  assert.deepEqual(sl, ['foo-bbbb']);
  [names, sl] = run(names, ['$FOO', C], ['$FOO·AAAA', A]);     // A is back, with a third one that ends like B
  assert.deepEqual(sl, ['foo-3333', 'foo']);
  const te = [{ sym: '$FOO', full: B }, { sym: '$BAR', full: C }, { sym: '$BAR', full: A.replace('1', '4') }];   // live, after the build
  assert.deepEqual([...page(te, { foo: A }).map().keys()], ['foo-bbbb', 'bar', 'bar-aaaa']);
});
test('every token of the site has its address, and the names file agrees', () => {
  const names = JSON.parse(read('data/nexora_names.json')).names;
  const te = [...read('index.html').matchAll(/\{id:"t\d+",sym:"[^"]*",full:"(0x[0-9a-f]{40})".*?sl:"([^"]+)"/g)];
  assert.ok(te.length > 10);
  for (const [, full, sl] of te) assert.equal(names[sl], full);
  assert.equal(new Set(Object.values(names)).size, Object.keys(names).length);
});
test('the server opens the site at an address of one word, after everything else', () => {
  const r = JSON.parse(read('vercel.json')).rewrites;
  assert.equal(r.at(-1).source, '/:name([^/.]+){/}?');
  assert.equal(r.at(-1).destination, '/index.html');
  // part 3: the wallets and the map of the dev
  for (const x of ['/:w(wallet|Wallet|WALLET)/:a([^/.]+){/}?', '/:name([^/.]+)/:d(dev|Dev|DEV){/}?']) assert.equal(r.find(o => o.source === x).destination, '/index.html');
  assert.ok(r.findIndex(o => o.source === '/mandyfiles/:id') < r.findIndex(o => /:d\(dev/.test(o.source)));
});
test('a screen, a page, a token or a wallet: each address opens one thing', () => {
  const A = '0x' + 'a1'.repeat(20), W = '0x' + 'b2'.repeat(20), te = [{ id: 't1', sym: '$SCAN', full: A }], ee = [{ id: 'w1', net: 'robinhood', full: W }, { id: 'w2', net: 'base', full: W }];
  const cut = src.slice(src.indexOf('const nxAdClean'), src.indexOf('const nxAdShort'));
  const { at, key } = new Function('te', 'ee', 'ae', 'se', 'nxV3', 'nxAd', 'ut', 'location', cut + ';return {at:nxAdHref,key:nxAdKey};')(te, ee, { w1: ee[0], w2: ee[1] }, { t1: te[0] }, { ad: {} }, { of: null, n: 0 }, {}, {});
  for (const k of ['scan', 'radio', 'roadmap', 'fomo', 'terminal']) assert.deepEqual([at('/' + k), at('/' + k.toUpperCase() + '/')], [{ win: k }, { win: k }]);
  for (const [k, v] of [['#fila', 'scan'], ['#queue', 'scan'], ['#fm', 'radio'], ['#roadmap', 'roadmap'], ['#fomo', 'fomo']]) assert.deepEqual(at('/' + k), { win: v });      // the old links
  assert.deepEqual([at('/tokens'), at('/#top-tokens'), at('/#token-t1'), at('/'), at('/wallets')].map(x => x.view), ['tokens', 'tokens', 'tokens', 'wallets', 'wallets']);
  assert.deepEqual([at('/$scan'), at('/%24SCAN'), at('/$scan/dev')], [{ view: 'token', id: 't1' }, { view: 'token', id: 't1' }, { view: 'token', id: 't1', dev: 1 }]);      // a token called like a screen: the $ tells
  assert.deepEqual([at('/radio-1'), at('/constructor')], [{ want: 'radio-1' }, { want: 'constructor' }]);
  for (const [v, id] of [['token', 't1'], ['wallet', 'w1'], ['wallet', 'w2'], ['tokens', null], ['wallets', null]]) assert.deepEqual(at(key(v, id)), { view: v, id });      // there and back
});
