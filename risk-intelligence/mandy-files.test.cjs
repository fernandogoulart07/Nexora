'use strict';
// MANDY FILES: the written case of every file, in both languages (scripts/mandy_files_book.js), built from the real data.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const ROOT = path.join(__dirname, '..');
const { load } = require(path.join(ROOT, 'scripts/mandy_case_text.cjs'));
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/nexora_mandy_files.json'), 'utf8'));
const { OUT } = load(DATA, `self.OUT = {}; for (const g of ["en", "pt"]) { LG = g; for (const c of IN.cases) { nxMf.id = c.id; OUT[c.id + g] = [nxMfBookPlain(c), nxMfDossier(c)]; } }`);
const TX = /0x[0-9a-f]{64}/g;

test('every case has its whole file, in both languages, with no hole in the text', () => {
  for (const c of DATA.cases) for (const g of ['en', 'pt']) {
    const [text, html] = OUT[c.id + g];
    assert.ok(text.length > 3000, `${c.id} ${g}: the text is too short (${text.length})`);
    for (const s of [text, html]) assert.doesNotMatch(s, /undefined|NaN|\[object|\bnull\b/, `${c.id} ${g}`);
    for (const s of [text, html]) assert.doesNotMatch(s, /&lt;\/?[a-z]|&amp;[a-z#]+;/, `${c.id} ${g}: code on the page`);      // 24/12/2026: a chart of case 012 came out as its own code
    assert.doesNotMatch(text, /<\/?[a-z]/, `${c.id} ${g}: code in the text`);
  }
});

test('every case shows pictures, links and hashes, and every hash of the text is in the data', () => {
  const raw = JSON.stringify(DATA);
  for (const c of DATA.cases) for (const g of ['en', 'pt']) {
    const [text, html] = OUT[c.id + g], tx = new Set((text + html).match(TX) || []);
    assert.ok(tx.size >= 5, `${c.id} ${g}: ${tx.size} hashes`);
    assert.ok((html.match(/<svg/g) || []).length >= 3, `${c.id} ${g}: pictures`);
    assert.ok((html.match(/href="https:\/\//g) || []).length >= 5, `${c.id} ${g}: links`);
    for (const h of tx) assert.ok(raw.includes(h), `${c.id} ${g}: hash that is not in the data: ${h}`);
  }
});

test('the references of a text are numbered in reading order', () => {
  for (const [k, [text]] of Object.entries(OUT)) {
    const seen = [];
    for (const m of text.matchAll(/\[(\d+)\]/g)) if (!seen.includes(+m[1])) seen.push(+m[1]);
    assert.deepEqual(seen, seen.map((_, i) => i + 1), k);
  }
});

test('a new case stays 12 hours in the strip, then goes to the folders; a closed one goes to the archive after 3 days', () => {
  const cases = [{ id: 'a', day: '2026-12-24', up: '2026-12-24T13:07Z', next: 1 }, { id: 'b', day: '2026-12-24', up: '2026-12-24T13:07Z' }, { id: 'c', day: '2026-12-22', filed: 1 },
    { id: 'd', day: '2026-12-22', next: 1 }, { id: 'e', day: '2026-12-20', up: '2026-12-20T10:00Z', shut: '2026-12-26T20:00Z' }];
  const see = t => load(DATA, `Date.now = () => ${Date.parse(t)}; self.OUT = ${JSON.stringify(cases)}.map(c => [c.id, nxMfFresh(c) ? 'new' : nxMfOpenC(c) ? 'open' : nxMfFiled(c) ? 'archive' : 'closed'].join(':')).join(' ');`).OUT;
  assert.equal(see('2026-12-25T01:06Z'), 'a:new b:new c:archive d:open e:closed');
  assert.equal(see('2026-12-25T01:07Z'), 'a:open b:closed c:archive d:open e:closed');
  assert.equal(see('2026-12-27T13:06Z'), 'a:open b:closed c:archive d:open e:closed');
  assert.equal(see('2026-12-27T13:07Z'), 'a:open b:archive c:archive d:open e:closed');       // came out closed: 3 days from the hour it went live
  assert.equal(see('2026-12-29T20:00Z'), 'a:open b:archive c:archive d:open e:archive');      // came out open and closed later: 3 days from then
});

test('no function of the files hides another one with the same name', () => {        // 24/12/2026: the second nxMfBar moved the address of the home page
  const dir = path.join(ROOT, 'scripts'), seen = {};
  for (const f of fs.readdirSync(dir).filter(f => /^mandy_files.*\.js$/.test(f)))
    for (const m of fs.readFileSync(path.join(dir, f), 'utf8').matchAll(/^(?:async )?(?:function ([\w$]+)\(|(?:const|let) ([\w$]+) =)/gm)) { const n = m[1] || m[2]; assert.ok(!seen[n], `${n}: ${seen[n]} and ${f}`); seen[n] = f; }
});

test('every case has a link of its own, with a picture that exists', () => {        // wallet-rainbow/deploy.mjs makes /mandyfiles/<id> from this list
  const list = JSON.parse(fs.readFileSync(path.join(ROOT, 'wallet-rainbow/files.json'), 'utf8')), ids = list.map(x => x.id);
  for (const id of ['008', ...DATA.cases.map(c => c.id)]) assert.ok(ids.includes(id), id);
  for (const x of list) { assert.ok(x.title.length <= 70 && x.text.length <= 200, x.id); assert.ok(fs.existsSync(path.join(ROOT, new URL(x.image).pathname)), x.image); }
});

test('Mandy at her desk: every gesture, clip and recording she is asked for exists', () => {        // 24/12/2026: data/mandy_noir.json (scripts/mandy_noir.py), played by scripts/mandy_files_act.js
  const V = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_noir.json'), 'utf8')), src = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_act.js'), 'utf8'), size = {av1: 0, avc: 0, webm: 0};
  const cut = (a, b) => src.slice(src.indexOf(a), src.indexOf(b)), {nxMnKey: keys, nxMnAfter, nxMnFx} = new Function(cut('const nxMnNo =', 'const nxMnSide =') + ';return {nxMnKey, nxMnAfter, nxMnFx}')(), lines = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_lines.py'), 'utf8') + fs.readFileSync(path.join(ROOT, 'scripts/dev_lines.py'), 'utf8');
  for (const [k, l] of Object.entries({...keys, ...nxMnAfter})) { assert.ok(lines.includes(`'${k}': [`), `no line '${k}'`); for (const c of l.split(' ')) assert.ok(V.c[c] || c === 'point' && V.c.point_l && V.c.point_r, `${k}: no clip '${c}'`); }
  const snd = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_sound.js'), 'utf8');
  for (const [c, l] of Object.entries(nxMnFx)) for (const [at, n] of l) { assert.ok(V.c[c].d > at, c); assert.ok(snd.includes(`  ${n}(t`), `no noise '${n}'`); }
  for (const c of ['idle1', 'idle2', 'idle3', 'look_l', 'look_r', 'think', 'loupe', 'coin', 'coffee', 'watch', 'tie', 'chin', 'photo', 'read', 'hat', 'groove', 'doze', 'sigh', 'laugh']) assert.ok(V.c[c], c);
  // no clip has a mouth that talks (25/12/2026, the owner: "ela so deve mecher a boca quando tiver linhas de dialogo"): its shapes are laid on it when there is a line (next test)
  for (const n of Object.keys(V.c)) assert.ok(!n.endsWith('_v'), n);
  for (const l of Object.values({...keys, ...nxMnAfter})) for (const c of l.split(' ')) assert.ok(!V.t.includes(c), `${c} is a way of talking, not a gesture`);
  for (const [n, c] of Object.entries(V.c)) { assert.ok(c.d > 1.5 && c.d < 7.5, n); assert.ok(fs.statSync(path.join(ROOT, c.av1)).size < 2.6e5, `${n}: too heavy for one clip`); for (const q of Object.keys(size)) size[q] += fs.statSync(path.join(ROOT, c[q])).size; }
  assert.ok(V.t.length > 4 && V.t.every(c => V.c[c]), 'the clips in which she talks');
  for (const p of [0, 2, 3, 4, 5, 7, 8, 10, 16]) assert.ok(fs.existsSync(path.join(ROOT, V.m[p] || '-')), `no still picture ${p}`);
  assert.ok(size.av1 < 6e6 && size.avc < 9.5e6, `too heavy: ${JSON.stringify(size)}`);
});

test('her mouth: a shape for every instant of every recording of the page, in both languages, and its place in every clip', () => {        // 25/12/2026: data/mandy_lips.json (out/mandy-site/lips.py), scripts/mandy_files_lips.js
  const L = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_lips.json'), 'utf8')), V = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_noir.json'), 'utf8')), src = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_lips.js'), 'utf8');
  const shape = new Function(src.match(/const nxMlShape = .*/)[0] + ';return nxMlShape')(), pack = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets', fs.readdirSync(path.join(ROOT, 'assets')).find(f => /^mf\.\w+\.json$/.test(f))), 'utf8'));
  assert.ok(fs.statSync(path.join(ROOT, L.u)).size < 3e5 && L.q.length === 11);
  for (const [h, w] of Object.entries({...L.s, any: L.any})) for (const c of w) assert.ok(shape(c) >= 0 && shape(c) < L.n, h);
  for (const [n, c] of Object.entries(V.c)) { const T = L.t[n]; assert.ok(T, `${n}: the mouth was not followed (lips.py track, write)`); assert.ok(Math.abs(T.m.length / 11 * L.k - c.d * 30) <= 2 * L.k + 1, n); for (const [a, b] of T.b || []) assert.ok(a < b && b <= c.d + .1, n); }
  for (const n of V.t) assert.ok(!(L.t[n].b || []).length, `${n}: nothing may pass before her mouth when she talks`);
  const said = Object.values(pack.L).flatMap(g => Object.values(g).flat()).filter(x => x[1]);
  assert.ok(said.length > 50);
  for (const [t, u] of said) assert.ok(L.s[u.split('/').pop().split('.')[0]], `no mouth for "${t}" (lips.py words)`);
});

// 25/12/2026: some graphics cards drop what is wholly transparent, light and all: the picture round her never has more colour than alpha
test('the light round Mandy has a body of its own', () => {
  const s = fs.readFileSync(path.join(__dirname, '../scripts/mandy_files_act.js'), 'utf8');
  assert.match(s, /al=clamp\(max\(al,max\(c\.r,max\(c\.g,c\.b\)\)\),0\.,1\.\);gl_FragColor=vec4\(c,al\);\}`/);
});

test('the band: every piece is there, in both formats, light, and every one is played in a round', () => {        // 25/12/2026: data/band.json (out/mandy-files-music), played by scripts/band.js
  const D = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/band.json'), 'utf8')), src = fs.readFileSync(path.join(ROOT, 'scripts/band.js'), 'utf8'), names = Object.keys(D.f);
  for (const f of Object.values(D.f)) for (const e of ['webm', 'mp3']) assert.ok(fs.statSync(path.join(ROOT, f[e])).size < 4e5, f[e]);
  assert.equal(fs.readdirSync(path.join(ROOT, 'assets/band')).length, names.length * 2);
  const round = new Function('const nxBd = {n: 0};' + src.slice(src.indexOf('function nxBdRound'), src.indexOf('const nxBdNext')) + ';return nxBdRound')();
  for (let i = 0; i < 20; i++) assert.deepEqual(round().sort(), names.slice().sort());
  assert.ok(names.length * D.steps * D.e > 420, 'seven minutes before a piece comes back');
});

test('Mandy says the lines of the open case once they are recorded, and none twice before the others', () => {        // scripts/mandy_files_lines.py (LINES, CASES), nxMfItem
  const see = load(DATA, `self.OUT = []; LG = "en"; nxDvMVoiceOn = () => 1; nxMf.id = "001"; nxMf.peek = false;
    const g = (n, u) => [n, u, [[0, 4]]]; nxMf.d = {L: {en: {closed: [g("a", ""), g("b", "/b.mp3"), g("c", "/c.mp3")], c001_end: [g("mine", "")], c002_end: [g("other", "/o.mp3")]}}};
    for (let i = 0; i < 3; i++) OUT.push(nxMfItem("closed")[0]);
    nxMf.d.L.en.c001_end = [g("mine", "/m.mp3")]; OUT.push(nxMfItem("closed")[0]); nxMf.peek = true; OUT.push(nxMfItem("closed")[0]);`).OUT;
  assert.deepEqual([...see].slice(0, 2).sort(), ['b', 'c'], 'with the voice on, first what can be heard');
  assert.equal(see[2], 'a');
  assert.equal(see[3], 'mine');
  assert.notEqual(see[4], 'mine', 'a preview says nothing of the rest of the case');
});
test('no "good evening" in the middle of the day', () => {
  const at = h => load(DATA, `self.OUT = []; LG = "en"; nxDvMVoiceOn = () => 0; const D0 = Date; Date = class extends D0 { getHours() { return ${h}; } }; nxMf.d = {L: {en: {hello: [["Good evening, and welcome.", ""], ["These are the case files.", ""]]}}};
    for (let i = 0; i < 6; i++) OUT.push(nxMfItem("hello")[0]);`).OUT;
  assert.ok([...at(13)].every(x => !/evening/.test(x)));
  assert.ok([...at(21)].some(x => /evening/.test(x)));
});
test('the first page of MANDY FILES: what she says goes with the hour, the visit and what the visitor did', () => {        // scripts/mandy_files_hi.js
  const box = load(DATA, `self.HAS = nxMfHas; self.PICK = o => nxMfHiPick({now: new Date(2026, 5, 10, 15), last: 0, from: "", fresh: 0, key: 0, met: 0, ...o}).map(x => x[0]);`), P = o => [...box.PICK(o)], at = (m, d, h) => new Date(2026, m, d, h), ago = (n, h) => +n - h * 36e5;
  assert.deepEqual(P({}), ['hello'], 'the first time: the welcome');
  assert.deepEqual(P({from: 'from_won'}), ['from_won']);
  assert.deepEqual(P({met: 1, last: 5}), ['again']);
  for (const [h, k] of [[3, 'hi_dawn'], [9, 'hi_morn'], [14, 'hi_noon'], [21, 'hi_eve']]) { const now = at(5, 10, h), x = P({now, last: ago(now, 20)}); assert.ok(x.includes(k) && x.includes('again') && !x.includes('hi_long'), h + ' h'); }
  let now = at(5, 10, 9);
  assert.ok(P({now, last: ago(now, 100)}).includes('hi_long') && P({now, last: ago(now, 5), fresh: 1}).includes('hi_fresh') && !P({now, last: 1}).includes('hi_long'), 'days away, a new case, and a visit of before the hour was kept');
  assert.equal(P({now: now = at(11, 25, 9), last: ago(now, 20)})[0], 'hi_xmas');
  assert.ok(!P({now, last: ago(now, 2)}).includes('hi_xmas'), 'once in a while, not on every page of the same day');
  assert.equal(P({now: now = at(0, 1, 9), last: ago(now, 20)})[0], 'hi_year');
  assert.ok(P({now: now = at(5, 13, 9), last: ago(now, 20)}).includes('hi_week'), 'a saturday');
  // every group exists in both languages, and every one is asked for by the page
  const src = ['', '_hi', '_book', '_more', '_win', '_new', '_film', '_act'].map(p => fs.readFileSync(path.join(ROOT, `scripts/mandy_files${p}.js`), 'utf8')).join('\n'), py = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_lines.py'), 'utf8');
  const G = [...py.matchAll(/^    '((?:hi|from|see)_\w+|wait|nofind|unlock)': \[/gm)].map(m => m[1]);
  assert.ok(G.length > 18);
  for (const k of G) assert.ok(src.includes(`"${k}"`) || k.startsWith('see_') && src.includes('"see_" + '), 'nobody asks for ' + k);
});

test('her catchphrases are sacred: same words, same recordings, still among the lines of the page', () => {        // scripts/mandy_bordoes.py; the owner, 25/12/2026
  const B = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_bordoes.json'), 'utf8')).b, sha = p => require('node:crypto').createHash('sha256').update(fs.readFileSync(path.join(ROOT, p))).digest('hex');
  assert.ok(B.length >= 14, 'one is gone');
  const K = B.map(b => b.k);
  for (const k of 'names flag found sold check side burned low hunt again open money back find'.split(' ')) assert.ok(K.includes(k), k);
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'), L = JSON.parse(fs.readFileSync(path.join(ROOT, html.match(/assets\/mf\.[0-9a-f]+\.json/)[0]), 'utf8')).L;
  for (const b of B) for (const g of ['en', 'pt']) {
    assert.equal(sha(b.som[g][0]), b.som[g][1], `${b.k} ${g}: the recording changed`);
    for (const o of b.onde.filter(x => x !== 'mapa')) assert.ok(L[g][o].some(x => x[0] === (b.grava || b)[g] && x[1].replace(/^\//, '') === b.som[g][0]), `${b.k} ${g}: not in ${o}`);
  }
});

test('the opening: its films are there, light, in both shapes, and the three take turns by chance, never the same twice in a row', () => {        // 25/12/2026: data/mandy_open.json (out/mandy-intro/site_pack.py)
  const D = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_open.json'), 'utf8')), size = u => fs.statSync(path.join(ROOT, u)).size, names = Object.keys(D.o);
  assert.deepEqual(names, ['one', 'two', 'four']);                      // the third trial (the door) was turned down
  for (const n of names) {
    assert.ok(D.o[n].s > 5 && D.o[n].s < 9, `${n}: ${D.o[n].s} s`);
    for (const t of ['w', 't']) { assert.ok(size(D.o[n][t].av1) < 1.3e6 && size(D.o[n][t].avc) < 2.6e6, `${n} ${t}: too heavy`); assert.ok(size(D.o[n][t].room) + size(D.o[n].her) < 9e4, `${n} ${t}: pictures`); }
  }
  for (const k of ['go', 'land', ...names]) assert.ok(size(D.s[k].u) < 2e5, k);
  for (const t of ['w', 't']) assert.equal(D.l[t].let.map(x => x[0]).join(''), 'MandyFiles');
  // the script in the head of the page, with a browser made of nothing
  const js = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files.py'), 'utf8').match(/OPEN = r"""<script>([\s\S]*?)<\/script>"""/)[1].replace('/*OPEN*/', JSON.stringify(D)), mem = {};
  const visit = (at = '/', search = '') => {
    const self = {}, video = () => ({ canPlayType: () => 'probably', setAttribute() {}, style: {}, classList: { toggle() {} }, appendChild() {} });
    new Function('self', 'localStorage', 'location', 'navigator', 'matchMedia', 'document', 'innerWidth', 'innerHeight', 'Image', js)(self, { getItem: k => mem[k] ?? null, setItem: (k, v) => { mem[k] = v; } }, { pathname: at, search, hash: '' }, {}, () => ({ matches: false }), { createElement: video, querySelector: () => null, documentElement: { appendChild() { self.early = 1; }, animate() {} } }, 1440, 900, class {});
    return self.nxMiH;
  };
  const seen = [];
  for (let i = 0; i < 300; i++) { const H = visit(), n = H.pick(); assert.equal(H.pick(), n, 'asking twice gives the same one'); H.took(n); seen.push(n); }
  for (let i = 1; i < seen.length; i++) assert.notEqual(seen[i], seen[i - 1], 'the same twice in a row');
  for (let i = 0; i < seen.length; i += 3) assert.equal(new Set(seen.slice(i, i + 3)).size, 3, 'the three before one comes back');
  assert.ok(new Set(seen.map((x, i) => i % 3 ? '' : seen.slice(i, i + 3).join())).size > 3, 'the order changes');
  assert.ok(visit('/mandyfiles').v && !visit('/mandyfiles/002').v && !visit('/').v, 'the film is asked for in the head only by who comes straight to the office');
  assert.equal(visit('/mandyfiles', '?intro=four').n, 'four');
  assert.ok(visit('/mandyfiles').z && !visit('/mandyfiles/002').z && !visit('/').z, 'the picture of the door is on the screen before the script of the page');
});

test('the letters of the opening only look for their places in a title that says Mandy Files', () => {        // 25/12/2026: /mandyfiles/archive stopped at the big name, and LEAVE there did nothing
  assert.match(fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_open.js'), 'utf8'), /tx = h2 && \/\^Mandy Files\/\.test\(h2\.textContent\) && h2\.firstChild/);
});

test('before the opening, only PRESS START, small: no word about "sound", no line while it loads', () => {        // 25/12/2026, the owner: "volte com o botão, mas nele tem que ter o press start, bem discreto"; "sem essa de tocar para ter som"; "nas outras tem só um risco feio"
  const js = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_open.js'), 'utf8').replace(/^\/\/.*$/gm, ''), css = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files.css'), 'utf8');
  assert.doesNotMatch(js, /FOR SOUND|LIGAR O SOM|OPEN THE FILES/i);
  assert.deepEqual([...js.matchAll(/<button[^>]*>[^<]*/g)].map(x => x[0])
    .map(x => x.replace(/\$\{T\("(\w+)".*/, '$1')), ['<button class="nxmi-en" type="button">PRESS START', '<button class="nxmi-sk" type="button">SKIP'], 'PRESS START and SKIP, nothing else');
  assert.match(js, /ask = we\.on && !nxMiCtx\(\);[\s\S]*if \(!ask\) return start\(\);/, 'who already has the sound (from the menu, or with the sound of the site off) never sees it');
  const en = css.match(/#nxmf \.nxmi-en \{[^}]*\}/)[0];
  assert.match(en, /border: 0; background: none;/);
  assert.match(en, /min-height: 44px/);
  for (const t of ['w', 't']) assert.ok(fs.statSync(path.join(ROOT, JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_open.json'), 'utf8')).wait[t])).size < 40e3, 'the picture of the wait is light');
  assert.doesNotMatch(css, /nxmf-intro/);
  assert.ok(![...css.matchAll(/([^{}]*)\{[^{}]*display: none[^{}]*\}/g)].some(x => /\.door[^{]*video/.test(x[1])), 'the film stays in the page behind the picture of the door: shown and played in the same instant, it stays black in Safari');
  assert.doesNotMatch(css.match(/\.nxmi \.ld \{[^}]*\}/)[0], /height: ?[1-4]px/);
});

test('the way out: the cover shuts, the site is made ready behind it, and only then it falls; quick and light', () => {        // 25/12/2026, the owner: "fixa, única e rápida. Coisa de 1 segundo ou meio segundo"; of the three in out/mandy-exit: "Use o 3"
  const D = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/mandy_open.json'), 'utf8')), size = u => fs.statSync(path.join(ROOT, u)).size;
  assert.ok(size(D.x.paper) + size(D.x.ink) + size(D.s.shut.u) < 1.5e5, 'too heavy for something seen for half a second');
  assert.ok(D.s.shut.fall > .5 && D.s.shut.fall < D.s.shut.s, 'its two noises');
  const js = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_open.js'), 'utf8'), f = js.slice(js.indexOf('function nxMiBye('), js.indexOf('function nxMiKey('));
  assert.equal(f.match(/shut\(\);/g).length, 1);
  assert.ok(f.indexOf('const flat') < f.indexOf('shut();') && f.indexOf('shut();') < f.indexOf('nxMiSeen(fall)'), 'the office is closed when the cover is flat, and the file falls after it');
  const ms = [...f.matchAll(/\), (\d+)\)/g)].map(x => +x[1]);
  assert.ok(ms.includes(240) && ms.includes(400) && Math.max(...ms.filter(x => x < 900)) === 400, 'it lasts .64 s');
  // 25/12/2026, the owner, on an iPhone: "aperto o x e não aparece o arquivo sendo fechado"
  assert.ok(f.indexOf('appendChild(w)') < f.indexOf('nxMiSeen(() => {'), 'it moves only once the browser has put it on the screen');
  const mf = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files.js'), 'utf8');
  assert.match(mf, /nxMi\.H && !nxMfStill\(\) \? nxMiBye\(shut\) : shut\(\);/, 'LEAVE always has its way out, also while the opening is still landing');
  assert.match(js.slice(js.indexOf('function nxMiPaint('), js.indexOf('function nxMiBye(')), /T\("CLOSED", "FECHADO"\)/);
  for (const g of [f, js.slice(js.indexOf('function nxMiLand('), js.indexOf('// ---- the way out'))]) assert.doesNotMatch(g, /(backgroundColor|color|filter|width|height|left|top): [^}]*\}, ?\{/, 'only places and transparencies move: the graphics card does it alone');
});

test('the way in has its noises, in hand before the touch and loud enough for a telephone', () => {        // 25/12/2026, the owner: "quando entro na aba Mandy files através da página inicial não tem efeito sonoro"
  const js = fs.readFileSync(path.join(ROOT, 'scripts/mandy_files_open.js'), 'utf8'), part = (a, b) => js.slice(js.indexOf(a), js.indexOf(b, js.indexOf(a)));
  assert.match(part('const nxMiEars', '\n};'), /\["go", "land", "shut"\]/);
  assert.match(js, /addEventListener\("load", \(\) => setTimeout\(nxMiEars/, 'they are asked for when the site has loaded, not in the touch');
  assert.match(part('function nxMiDim(', '\n}'), /nxMiHit\("go"/, 'the lights of the site go out');
  assert.match(part('function nxMiLit(', '\n}'), /nxMiHit\("go"/, 'the quick one: the switch of the lamp');
  assert.match(part('function nxMiLamp(', '\n}'), /nxMiVoice\(\); nxMiHush\(\);/, 'the music makes room for it');
  assert.match(part('function nxMiLand(', '\n}'), /nxMiHit\("land"/);
  const L = JSON.parse(js.match(/nxMiLoud = (\{[^}]*\})/)[1].replace(/(\w+):/g, '"$1":'));
  assert.ok(L.go > 3 && L.land > 3);
});
