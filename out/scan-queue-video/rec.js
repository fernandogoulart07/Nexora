// Vídeo da FILA DO SCAN (Fase AG), em inglês: grava o site de verdade quadro a quadro com relógio virtual (vclock.js), 1920×1080 a
// 60 qps, com a camada de efeitos (fx.js): a Mandy cola um token no terminal, a fila anda, ela abre o painel MANDY AO VIVO no token
// que está sendo analisado e mostra os resultados. A fila é a de verdade (scan_queue.js + scan_live.js), com /api/scan trocado por
// mock.js: as análises e os números são os REAIS (data.js); a ordem da fila e o tempo acelerado são montados para o vídeo.
// Uso (servidor local na raiz do repositório: python3 -m http.server 8765 --bind 127.0.0.1):
//   node rec.js tl en                 → tl_en.json (roteiro: falas, cliques, efeitos; o mix.py lê daqui)
//   node rec.js events en             → lvs_en.json (falas do painel ao vivo, no instante em que o site as diria)
//   node rec.js preview en 9,17.2     → prev/en_<t>.jpg
//   node rec.js video en saida.mp4    → vídeo sem som (o mix.py faz o som; render.js grava em pedaços)
const {chromium} = require('playwright'); const {spawn, execFileSync} = require('child_process'); const fs = require('fs'); const path = require('path');
const [mode, lang, arg] = process.argv.slice(2);
const FPS = 60, BEAT = .5, ROOT = path.resolve(__dirname, '..', '..');
const LINES = JSON.parse(fs.readFileSync(__dirname + '/lines.json'));
const DATA = require('./data.js');
const TX = {
  introSm: 'NEW ON NEXORA', introBig: ['SCAN', 'QUEUE'], introSub: 'Paste a token or a wallet · Mandy checks it on-chain', bug: 'SCAN QUEUE',
  lapOn: 'ANALYSING', lapDone: 'DONE', lapIn: 'IN', lapTime: 'TIME',
  finT1: 'SCAN QUEUE', finT2: 'Paste any token or wallet. Mandy checks it on-chain.', finFt: 'REAL RESULTS · TIME-LAPSE · ROBINHOOD CHAIN · NOT FINANCIAL ADVICE',
};
const MY_CA = DATA.HRGL.address;   // the token Mandy pastes (not on the NEXORA map, so it goes to the queue)

// ------------------------------------------------------------------ the queue during the video (real results, staged order)
// $OVRD (someone else's) is running when the queue opens; $HRGL (yours) waits #1; a wallet joins #2; $OFFICENOUN comes later.
const T = {
  walIn: 23.0, ovDone: 26.0,
  hrMeta: 38.0, hrMarket: 39.0, hrContract: 40.4, hrTrades: 42.0, hrMint: 43.4, hrDevDone: 48.2, hrDeepEnd: 53.0, hrDone: 54.0,
  offnIn: 57.0, walDone: 68.0, offnDone: 80.0,
};
const QCFG = {
  post: 'hrgl',
  jobs: {hrgl: DATA.HRGL, ovrd: DATA.OVRD, w022c: DATA.WAL, offn: DATA.OFFN},
  runs: [
    // OVRD: blocks of the dev window by analysis time, from the real log of that run (60 s 50,933 … 240 s 126,933 of 140,003)
    {job: DATA.OVRD, t0: 0, t1: T.ovDone, lap1: T.ovDone, knots: [[0, 120], [14, 134], [T.ovDone, DATA.OVRD.realSec]], stages: [[0, 'deep'], [25.2, 'finish']],
      deepOf: 140003, deepByEl: [[60, 50933], [90, 68933], [150, 88933], [210, 108933], [240, 126933], [262, 140003]]},
    {job: DATA.HRGL, t0: T.ovDone, t1: T.hrDone, lap1: T.hrDone,
      knots: [[T.ovDone, 0], [38.4, 8], [T.hrMarket, 10], [T.hrTrades, 18], [T.hrMint, 25], [T.hrDevDone, 40], [T.hrDeepEnd, 548], [T.hrDone, DATA.HRGL.realSec]],
      stages: [[T.ovDone, 'meta'], [T.hrMeta, 'market'], [T.hrMarket, 'contract'], [T.hrContract, 'trades'], [T.hrTrades, 'dev'], [T.hrDevDone, 'deep'], [T.hrDeepEnd, 'finish']],
      deepFrom: 0, deepOf: 140003,
      live: {meta: T.hrMeta, market: T.hrMarket, contract: T.hrContract, trades: T.hrTrades, mint: T.hrMint, devDone: T.hrDevDone, deepEnd: T.hrDeepEnd}},
    {job: DATA.WAL, t0: T.hrDone, t1: T.walDone, lap1: T.walDone, knots: [[T.hrDone, 0], [62.5, 110], [T.walDone, DATA.WAL.realSec]],
      stages: [[T.hrDone, 'kind'], [54.4, 'window'], [61.5, 'discover'], [64.0, 'outgoing'], [64.8, 'receipts'], [65.6, 'pools'], [66.2, 'meta'], [66.8, 'prices'], [67.4, 'market'], [67.8, 'finish']]},
    {job: DATA.OFFN, t0: T.walDone, t1: T.offnDone, lap1: T.offnDone, knots: [[T.walDone, 0], [77.5, 1], [T.offnDone, DATA.OFFN.realSec]],
      stages: [[T.walDone, 'meta'], [77.8, 'market'], [78.4, 'contract'], [79.0, 'trades'], [79.5, 'dev']]},
  ],
  waits: [{id: 'hrgl', at: 'post'}, {id: 'w022c', at: T.walIn}, {id: 'offn', at: T.offnIn}],
  done: [{id: 'ovrd', at: T.ovDone}, {id: 'hrgl', at: T.hrDone}, {id: 'w022c', at: T.walDone}, {id: 'offn', at: T.offnDone}],
};

function build() {
  const E = [];
  const say = (t, key, o = {}) => { const it = LINES[key]; E.push({k: 'say', t, key, d: it.d, f: it.f, text: it.t, ...o}); return t + it.d; };
  const sfx = (t, n) => E.push({k: 'sfx', t, n});
  const flash = (t, a) => E.push({k: 'flash', t, a});
  const cam = (t, dur, tgt, s = 1, ease) => E.push({k: 'cam', t, dur, tgt, s, ease});
  const move = (t0, t1, tgt, o = {}) => E.push({k: 'move', t0, t1, tgt, ...o});
  const click = (t, tgt, n = 'tick') => { E.push({k: 'click', t, tgt}); n && sfx(t, n); };
  const call = (t, fn) => E.push({k: 'call', t, fn});
  const cap = (t0, t1, o) => E.push({k: 'cap', t0, t1, ...o});
  const lapse = (t0, t1, run, sym) => E.push({k: 'lapse', t0, t1, run, sym});
  const slide = (t, sel) => E.push({k: 'slide', t: t + .02, sel});
  // ---- intro card, then Mandy opens her terminal and pastes $HRGL
  E.push({k: 'card', t0: 0, t1: 4.0});
  sfx(0, 'swell'); flash(0, .55); flash(1.0, .3); flash(1.5, .3); flash(2.5, .4);
  say(1.0, 'intro');
  E.push({k: 'cur', t: 3.6, on: 1, from: [1560, 1240]});
  move(3.6, 4.7, '#mtopen', {arc: .14});
  click(5.0, '#mtopen', 'swoosh'); flash(5.0, .25);
  say(5.5, 'paste');
  move(6.2, 7.2, '#mtin', {arc: .12, dx: -120});
  click(7.3, '#mtin');
  E.push({k: 'paste', t: 7.5, sel: '#mtin', text: MY_CA});
  move(7.7, 8.3, '#mtf button[type=submit]', {arc: .1});
  click(8.5, '#mtf button[type=submit]');
  say(9.0, 'reply');
  sfx(9.6, 'blip');
  cam(9.4, .9, 'last:#mt [data-scanq]', 1.45);
  cam(13.3, .6, 'whole', 1);
  move(11.6, 13.4, 'last:#mt [data-scanq]', {arc: .14});
  // ---- the queue: $OVRD running (time-lapse), yours waiting #1, a wallet joins below
  click(14.0, 'last:#mt [data-scanq]', 'swoosh'); flash(14.0, .3);
  lapse(14.0, 26.8, 0, '$OVRD');
  cam(14.35, .9, '#nxsc .nxsc-box', 1.45);
  say(15.0, 'queue');
  move(15.4, 17.0, '#nxsc .nxsc-cur', {arc: .12, dx: 140});
  move(19.0, 20.6, '#nxsc .nxsc-wait [data-id="hrgl"]', {arc: .12, dx: 140});
  say(22.5, 'below');
  call(T.walIn, 'refresh'); slide(T.walIn, '#nxsc .nxsc-wait [data-id="w022c"]'); sfx(T.walIn, 'wallet');
  move(23.3, 24.6, '#nxsc .nxsc-wait [data-id="w022c"]', {arc: .12, dx: 140});
  // ---- $OVRD done: passed every check, best result quarantine
  call(T.ovDone, 'refresh'); sfx(T.ovDone, 'chime'); flash(T.ovDone, .3); slide(T.ovDone, '#nxsc .nxsc-done [data-id="ovrd"]');
  move(T.ovDone, 26.6, '#nxsc .nxsc-done [data-id="ovrd"]', {arc: .1, dx: 60});
  click(26.8, '#nxsc .nxsc-done [data-id="ovrd"]');
  cam(27.0, .9, '#nxsc .nxsc-ck', 1.4);
  say(27.0, 'ovrd');
  cap(27.1, 31.6, {text: 'PASSED EVERY CHECK', sub: 'THE DEV NEVER SOLD · NO LINKED WALLET SOLD', tone: 'ok'}); flash(27.1, .3);
  move(27.4, 28.6, '#nxsc .nxsc-ck', {arc: .12, dx: 220});
  say(32.0, 'quar');
  cap(32.1, 36.7, {text: 'QUARANTINE', sub: 'NOTHING IS EVER APPROVED AUTOMATICALLY', tone: 'warn'}); flash(32.1, .3);
  move(34.4, 35.6, '#nxsc .nxsc-f', {arc: .12});
  cam(33.6, 1.0, '#nxsc .nxsc-f', 1.4);
  // ---- your turn: Mandy opens the live panel on $HRGL and narrates it
  move(36.2, 36.9, '#nxsc [data-a="back"]', {arc: .12});
  click(37.2, '#nxsc [data-a="back"]'); call(37.25, 'refresh');
  cam(37.35, .8, '#nxsc .nxsc-box', 1.45);
  lapse(37.3, 58.6, 1, '$HRGL');
  say(37.5, 'turn');
  move(37.5, 38.2, '#nxsc .nxsc-cur .nxsc-live', {arc: .12});
  click(38.4, '#nxsc .nxsc-cur', 'swoosh'); flash(38.4, .3);
  cam(38.8, .9, '#nxlv', 1.5);
  move(38.8, 39.7, 'pt:1860,1060', {arc: .1});
  say(39.0, 'token', {side: 'l'});
  // the panel's own lines play when the site says them (lvs_<lang>.json, made by `node rec.js events`)
  call(T.hrDone, 'refresh');   // the queue behind the panel moves on
  move(57.0, 57.7, '#nxlv [data-l="res"]', {arc: .12});
  click(58.0, '#nxlv [data-l="res"]', 'swoosh');
  cam(58.1, .9, '#nxsc .nxsc-ck', 1.4);
  say(58.3, 'hrgl');
  cap(58.4, 62.0, {text: 'REJECTED', sub: 'A WALLET THE DEV FUNDED SOLD', tone: 'bad'});
  move(58.6, 59.8, '#nxsc .nxsc-ck li.no:last-child', {arc: .12, dx: 220});
  // ---- a wallet: 30 days of trades, NEXORA score
  move(61.6, 62.3, '#nxsc [data-a="back"]', {arc: .12});
  click(62.5, '#nxsc [data-a="back"]'); call(62.55, 'refresh');
  cam(62.65, .8, '#nxsc .nxsc-box', 1.45);
  lapse(62.6, 69.0, 2, 'WALLET 0x022c…e3ff');
  say(63.0, 'wallet');
  move(63.2, 64.4, '#nxsc .nxsc-cur', {arc: .12, dx: 160});
  call(T.walDone, 'refresh'); sfx(T.walDone, 'chime'); slide(T.walDone, '#nxsc .nxsc-done:last-child [data-id="w022c"]');
  move(T.walDone, 68.4, '#nxsc .nxsc-done:last-child [data-id="w022c"]', {arc: .1, dx: 60});
  click(68.6, '#nxsc .nxsc-done:last-child [data-id="w022c"]');
  cam(68.8, .9, '#nxsc .nxsc-grid', 1.4);
  say(69.0, 'wres');
  cap(69.2, 72.6, {text: 'SCORE 82.3', sub: '11 WINS IN 14 CLOSED TRADES · 30 DAYS READ', tone: 'ok'}); flash(69.2, .3);
  move(69.4, 70.6, '#nxsc .nxsc-grid', {arc: .12, dx: -120});
  cap(73.0, 76.4, {text: 'MAP CANDIDATE', sub: 'STILL NEEDS THE INDEPENDENCE CHECK', tone: 'info'});
  move(73.0, 74.2, '#nxsc .nxsc-note', {arc: .12});
  cam(72.8, 1.0, '#nxsc .nxsc-tb', 1.4);
  // ---- bad tokens fail fast
  move(75.8, 76.7, '#nxsc [data-a="back"]', {arc: .12});
  click(77.0, '#nxsc [data-a="back"]'); call(77.05, 'refresh');
  cam(77.15, .8, '#nxsc .nxsc-box', 1.45);
  lapse(77.2, 82.0, 3, '$OFFICENOUN');
  say(78.0, 'fast');
  move(77.4, 78.6, '#nxsc .nxsc-cur', {arc: .12, dx: 160});
  call(T.offnDone, 'refresh'); sfx(T.offnDone, 'err'); flash(T.offnDone, .3); slide(T.offnDone, '#nxsc .nxsc-done:last-child [data-id="offn"]');
  cap(80.2, 83.9, {text: 'REJECTED IN 19 s', sub: 'THE DEV CONTROLS THE LIQUIDITY', tone: 'bad'});
  move(80.2, 81.2, '#nxsc .nxsc-done:last-child [data-id="offn"]', {arc: .1, dx: 60});
  click(81.4, '#nxsc .nxsc-done:last-child [data-id="offn"]');
  cam(81.6, .9, '#nxsc .nxsc-ck', 1.4);
  cam(83.5, .8, 'whole', 1);
  // ---- outro: back to the terminal, final card
  move(83.6, 84.3, '#nxsc .nxsc-x', {arc: .12});
  click(84.5, '#nxsc .nxsc-x', 'rev');
  say(85.0, 'outro');
  move(85.0, 86.4, '#mtin', {arc: .12, dx: -160});
  const F = 88.0;
  E.push({k: 'cur', t: F, on: 0});
  E.push({k: 'final', t0: F, t1: F + 8}); flash(F, .55); sfx(F, 'chime'); sfx(F + 7, 'rev');
  E.push({k: 'black', t0: F + 7, t1: F + 8, from: 0, to: 1});
  E.push({k: 'bug', t0: 4.0, t1: F});
  const dur = F + 8;
  return {fps: FPS, beat: BEAT, dur, frames: Math.round(dur * FPS), E, qcfg: QCFG};
}

(async () => {
  const TL = build();
  fs.writeFileSync(path.join(__dirname, `tl_${lang}.json`), JSON.stringify(TL, null, 1));
  if (mode === 'tl') { console.log('duração', TL.dur, 's', TL.frames, 'quadros', TL.E.filter(e => e.k === 'say').map(e => `${e.t}:${e.key}`).join(' ')); return; }
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync', ...(process.env.CHR_ARGS ? process.env.CHR_ARGS.split(' ') : [])]});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(([l, q]) => {
    try { localStorage.setItem('nx_lang', l); localStorage.removeItem('nx_scan'); localStorage.removeItem('nx_scv'); } catch (e) {}
    window.__REC = 1; window.__VCBASE = Date.UTC(2026, 11, 21, 6, 49, 30); window.__QCFG = q;
    // sorteios da página fixos: os trechos gravados em paralelo (SEG) chegam ao mesmo estado no mesmo quadro
    let seed = 20261221 >>> 0; Math.random = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }, [lang, QCFG]);
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.addInitScript({path: __dirname + '/mock.js'});
  await ctx.route('**/api/activity', r => r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify({version: 1, events: [], convergence: [], market: {}, veto: []})}));
  await ctx.route('**/api/**', r => r.fulfill({status: 503, body: '{}'}));
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
  await ctx.route('**/assets/vo/**', r => r.abort());
  await ctx.route(/\/index\.html/, async r => {
    const res = await r.fetch(); let s = await res.text();
    const rep = [
      // /api/scan → mock (sem rede)
      ['function api(path, opt) {', 'function api(path, opt) {\n    if (window.__REC) return Promise.resolve(JSON.parse(JSON.stringify(__MOCK(path || "", opt || {}))));'],
      // a lista só muda quando o roteiro pede (fx: call refresh); sem vigiar as próprias análises (sem o aviso de pronto)
      ['NXSC.closeQ = closeQ;', 'NXSC.closeQ = closeQ;\n  NXSC.refresh = function () { refresh(); };'],
      ['function watch() {', 'function watch() {\n    if (window.__REC) return;'],
      ['NXSC.timer = setTimeout(refresh, document.hidden ? 15000 : 5000);', 'if (!window.__REC) NXSC.timer = setTimeout(refresh, document.hidden ? 15000 : 5000);'],
      // painel ao vivo: pergunta ao mock 4× por segundo (os fatos aparecem na etapa certa do vídeo acelerado)
      // a digitação do painel, mais rápida no vídeo acelerado (no site: 55 letras/s, 140 com fila)
      ['var cps = LV.todo.length > 4 ? 140 : 55, t0 = performance.now();', 'var cps = window.__REC ? (LV.todo.length > 4 ? 220 : 105) : LV.todo.length > 4 ? 140 : 55, t0 = performance.now();'],
      ['LV.timer = setTimeout(next, LV.todo.length > 4 ? 120 : 380);', 'LV.timer = setTimeout(next, window.__REC ? (LV.todo.length > 4 ? 80 : 200) : LV.todo.length > 4 ? 120 : 380);'],
      ['LV.poll = setTimeout(poll, document.hidden ? 15000 : 5000);', 'LV.poll = setTimeout(poll, window.__REC ? 250 : document.hidden ? 15000 : 5000);'],
      // voz do painel: o áudio do site está parado na gravação; a fala dura o tempo da gravação de verdade e fica registrada (__LVS)
      ['if (ctx.state !== "running") { try { ctx.resume(); } catch (e) {} setTimeout(function () { ctx.state === "running" ? get() : sp.end(); }, 250); }',
        'if (window.__REC) { var du = (window.__VDUR && __VDUR[ln[1]]) || 2; (window.__LVS = window.__LVS || []).push({ k: k, f: ln[1], d: du, at: performance.now() });\n' +
        '      a.duck(1); LV.el && LV.el.classList.add("talk"); var t0r = performance.now();\n' +
        '      var stp = function () { if (LV.sp !== sp) return; var f = (performance.now() - t0r) / 1000 / du; var p = P[0][1]; P.forEach(function (x) { if (f >= x[0]) p = x[1]; }); if (p !== LV.pose) pose(p); if (f < 1) requestAnimationFrame(stp); };\n' +
        '      requestAnimationFrame(stp); setTimeout(function () { sp.end(); }, du * 1000); return; }\n' +
        '    if (ctx.state !== "running") { try { ctx.resume(); } catch (e) {} setTimeout(function () { ctx.state === "running" ? get() : sp.end(); }, 250); }'],
    ];
    for (const [a, z] of rep) { if (s.split(a).length !== 2) throw new Error('gancho não encontrado: ' + a); s = s.replace(a, z); }
    r.fulfill({response: res, body: s, headers: {...res.headers(), 'content-type': 'text/html'}});
  });
  const p = await ctx.newPage(); const errs = [];
  const cdp = await ctx.newCDPSession(p);
  const shot = async () => Buffer.from((await cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: 95, optimizeForSpeed: !!process.env.FAST})).data, 'base64');
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/404|503|Failed to load|ERR_FAILED/.test(m.text()) && errs.push(m.text()));
  const inflight = new Set(), skip = u => /\/assets\/vo\/|\/api\/|_vercel/.test(u);
  p.on('request', r => { if (!skip(r.url())) inflight.add(r); });
  for (const ev of ['requestfinished', 'requestfailed']) p.on(ev, r => inflight.delete(r));
  await p.goto('http://127.0.0.1:8765/index.html?fx=high', {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  // duração real de cada fala gravada do painel (a voz em si entra no mix.py)
  const files = await p.evaluate(l => Object.values((window.NXSC_LV && NXSC_LV.L[l]) || {}).map(x => x[1]).filter(Boolean), lang);
  const vdur = {}; for (const f of files) vdur[f] = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path.join(ROOT, f.replace(/^\//, ''))]).toString().trim();
  await p.evaluate(v => { window.__VDUR = v; }, vdur);
  await p.addStyleTag({content: '#nxlv .lv-feed,#nxsc .nxsc-body{scroll-behavior:auto!important}'});
  const adv = async (ms, step = 50) => { for (let t = 0; t < ms; t += step) await p.evaluate(s => __vc.advance(s), step); };
  await adv(1000); await p.mouse.click(960, 540); await adv(9000);
  for (let k = 0; k < 4; k++) { const t = await p.evaluate(() => (document.getElementById('fxb') || {}).textContent || ''); if (/HIGH|ALTO/.test(t)) break; await p.evaluate(() => document.getElementById('fxb').click()); await adv(300); }
  await p.mouse.move(1919, 1079);
  await p.addScriptTag({path: __dirname + '/fx.js'});
  console.log(await p.evaluate(([E, T]) => __fx.init(E, {...T, pics: {cur: NXSC_LV.B[8], fin: NXSC_LV.B[17]}}), [TL.E, {...TX, dur: TL.dur}]), 'falas do painel', Object.keys(vdur).length);
  for (let w = 0; inflight.size && w < 100; w++) await new Promise(r => setTimeout(r, 50));
  const vt0 = await p.evaluate(() => __vc.now);
  const log = []; let nLvs = 0; const lvs = [];
  async function frame(f) {
    const t = f / FPS;
    if (f > 0) await p.evaluate(ms => __vc.advance(ms), 1000 / FPS);
    const a = await p.evaluate(t => __fx.act(t), t);
    const o = await p.evaluate(t => __fx.frame(t), t);
    if (a.click || a.call || a.paste != null) log.push({f, t: +t.toFixed(3), ...a});
    const nl = await p.evaluate(n => (window.__LVS || []).slice(n), nLvs);
    for (const x of nl) { lvs.push({k: x.k, f: x.f, d: x.d, t: +((x.at - vt0) / 1000).toFixed(3)}); nLvs++; }
    for (let w = 0; inflight.size && w < 100; w++) await new Promise(r => setTimeout(r, 40));
    if (a.click) for (let w = 0; w < 6; w++) { await new Promise(r => setTimeout(r, 40)); if (!inflight.size) break; }
  }
  const t0 = Date.now();
  if (mode === 'bench') {
    const n = +arg; let t1 = 0;
    for (let f = 0; f < n; f++) { await frame(f); if (f === 20) t1 = Date.now(); if (f >= 20) await shot(); }
    console.log('ms/quadro', Math.round((Date.now() - t1) / (n - 20)));
  } else if (mode === 'events') {
    for (let f = 0; f < TL.frames; f++) await frame(f);
    fs.writeFileSync(path.join(__dirname, `lvs_${lang}.json`), JSON.stringify(lvs, null, 1));
    console.log('falas do painel:', lvs.map(x => `${x.t}:${x.k}`).join(' '));
  } else if (mode === 'dbg') {
    const ts = arg.split(',').map(Number), fs2 = ts.map(t => Math.round(t * FPS));
    for (let f = 0; f <= Math.max(...fs2); f++) { await frame(f); if (fs2.includes(f)) console.log((f / FPS).toFixed(2), JSON.stringify(await p.evaluate(process.env.DBG))); }
  } else if (mode === 'preview') {
    const ts = arg.split(',').map(Number), fs2 = ts.map(t => Math.round(t * FPS)); fs.mkdirSync(__dirname + '/prev', {recursive: true});
    for (let f = 0; f <= Math.max(...fs2); f++) {
      await frame(f);
      if (fs2.includes(f)) await p.screenshot({path: `${__dirname}/prev/${lang}_${(f / FPS).toFixed(2).replace('.', '_')}.jpg`, type: 'jpeg', quality: 88});
    }
  } else {
    const out = arg, [s0, s1] = (process.env.SEG || `0-${TL.frames}`).split('-').map(Number), f1 = Math.min(s1, TL.frames);
    for (let f = 0; f < s0; f++) await frame(f);           // trecho do meio: repassa o começo sem gravar
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
      '-tune', 'film', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', out],
      {stdio: ['pipe', 'inherit', 'inherit']});
    for (let f = s0; f < f1; f++) {
      await frame(f);
      const buf = await shot();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 300 === 0) console.log(path.basename(out), f, '/', s0 + '-' + f1, Math.round((Date.now() - t0) / 1000) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  if (mode !== 'video') fs.writeFileSync(path.join(__dirname, `log_${lang}.json`), JSON.stringify(log, null, 1));
  console.log('tempo', Math.round((Date.now() - t0) / 1000) + 's', 'erros', errs.slice(0, 8));
  await b.close();
})();
