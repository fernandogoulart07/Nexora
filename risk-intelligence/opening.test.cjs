// The opening of the site (scripts/intro_min.py: the small one; scripts/opening.py, 26/12/2026, off): the four films are whole, light enough, and the letters that fly to the name of the page start where the film left them.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const ON = /'abertura_site': True/.test(fs.readFileSync(path.join(__dirname, '../scripts/features.py'), 'utf8'));
const R = path.join(__dirname, '..'), D = JSON.parse(fs.readFileSync(path.join(R, 'data/site_open.json'), 'utf8')), H = fs.readFileSync(path.join(R, 'index.html'), 'utf8');

test('four films, each one lying down and standing up, in AV1 and H.264, with sound', () => {
  assert.deepStrictEqual(Object.keys(D.o).sort(), ['eyes', 'lamp', 'puddle', 'search']);
  for (const [n, o] of Object.entries(D.o)) for (const u of ['w', 't']) for (const c of ['av1', 'avc']) {
    const b = fs.readFileSync(path.join(R, o[u][c])); assert.ok(b.includes(c === 'av1' ? 'av01' : 'avc1'), `${n} ${u} ${c}: codec`); assert.ok(b.includes('mp4a'), `${n} ${u} ${c}: no sound`);
    assert.ok(b.indexOf('moov') < b.indexOf('mdat'), `${n} ${u} ${c}: it could not start before it is all here`); assert.ok(b.length < (c === 'av1' ? 2.2e6 : 4.5e6), `${n} ${u} ${c}: ${b.length} bytes`);
  }
});
test('the name of the last picture is whole and inside what is never cut', () => {
  for (const [n, o] of Object.entries(D.o)) for (const u of ['w', 't']) {
    const L = o.L[u], w = L.em * (u === 'w' ? 1080 / 1920 : 2), [x, y, a, b] = L.s; assert.strictEqual(L.x.length, 6);
    for (let i = 1; i < 6; i++) assert.ok(L.x[i] > L.x[i - 1], `${n} ${u}`);
    assert.ok(L.x[0] + .1 * w > x && L.x[5] + .391 * w < x + a + .001 && L.y - .7 * L.em > 0 && L.y < y + b, `${n} ${u}: name out of the picture`); assert.ok(L.dur > 5.5 && L.dur < 7);
  }
});
test('first screen: the name and START, nothing about beta', () => {
  const b = /<button id="cti"[^>]*>(.*?)<\/button>/.exec(H); assert.ok(b); assert.ok(!/beta/i.test(b[0])); assert.match(b[1].replace(/<[^>]+>/g, ''), /^START$/); assert.strictEqual(H.includes('nxOpH={d:{"o":{'), ON); assert.strictEqual(H.includes('assets/open/'), ON);          // the films are on the page only while the key abertura_site is on
});
test('the small entrance: a name, a line, no film, no picture', () => {
  const css = /<style id="nx-im">(.*?)<\/style>/s.exec(H); assert.strictEqual(!!css, !ON); if (ON) return;
  assert.ok(!/url\(/.test(css[1])); assert.strictEqual(H.split('function nxImGo(').length, 2); assert.ok(H.includes('if(nxImGo())return;')); assert.ok(fs.readFileSync(path.join(R, 'scripts/intro_min.js'), 'utf8').length < 9000);
});
