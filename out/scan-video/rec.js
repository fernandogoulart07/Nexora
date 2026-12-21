// Vídeo da FILA DO SCAN (Fase AG) e do TOP 10 AO VIVO (Fase AH): grava o site de verdade quadro a quadro com relógio virtual
// (vclock.js), 1920×1080 a 60 qps, com a camada de efeitos (fx.js) na grade de 120 BPM (batida = 0,5 s): a Mandy abre o terminal,
// cola o contrato do $HRGL, abre a fila e mostra os resultados; depois a barra TOP 10 AO VIVO do radar.
// Dados reais: data/run.json = rodada de verdade da fila (scan_run.cjs: o mesmo código do /api/scan, com 3 endereços: $HRGL,
// $GRNT e uma carteira), servida dentro da página por scanstub.js; data/activity.json = o /api/activity de produção (top 10
// do servidor), com as horas trazidas para o relógio virtual. Os trechos longos da fila passam em TIME-LAPSE (selo na tela com a
// velocidade e o tempo real).
// Uso (servidor local na raiz do repositório: python3 -m http.server 8765 --bind 127.0.0.1):
//   node rec.js tl en                → tl_en.json (roteiro: falas, cliques, efeitos; o mix.py lê daqui)
//   node rec.js preview en 9,17.2    → prev/en_<t>.jpg
//   node rec.js video en saida.mp4   → vídeo sem som (o mix.py faz o som e o mux; render.js grava em pedaços)
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs'); const path = require('path');
const [mode, lang, arg] = process.argv.slice(2);
const FPS = 60, BEAT = .5, VBASE = 1765400000000;
const LINES = JSON.parse(fs.readFileSync(__dirname + '/lines.json'))[lang];
const RUN = JSON.parse(fs.readFileSync(__dirname + '/data/run.json'));
const ACT0 = JSON.parse(fs.readFileSync(__dirname + '/data/activity.json'));
const JOBS = Object.values(RUN.jobs || {});
if (JOBS.length !== 3 || JOBS.some(j => j.status !== 'done')) throw new Error('data/run.json sem as 3 análises prontas (rode scan_run.cjs)');
const J = {hrgl: JOBS.find(j => j.symbol === 'HRGL'), grnt: JOBS.find(j => j.symbol === 'GRNT'), wal: JOBS.find(j => j.kind === 'wallet')};
const rel = j => j.doneAt - RUN.startedAt;          // real ms from the start of the queue to the result
const pt = lang === 'pt';
const nf = (v, d = 1) => new Intl.NumberFormat(pt ? 'pt-BR' : 'en-US', {minimumFractionDigits: d, maximumFractionDigits: d}).format(v);
const W = J.wal.result, G = J.grnt.result;
const wVerdict = W.verdict === 'REJECTED' ? (pt ? 'REPROVADA' : 'REJECTED') : W.status === 'WATCHLIST' ? (pt ? 'EM OBSERVAÇÃO' : 'WATCHLIST') : (pt ? 'SEM DADOS SUFICIENTES' : 'NOT ENOUGH DATA');
const linked = G.deep ? G.deep.linked || 0 : 0;
const TOP = ACT0.top, ENT = (TOP.events || []).find(e => e.k === 'in');
const TX = {
  en: {introSm: 'NEW ON NEXORA', introBig: ['SCAN', 'QUEUE'], introSub: 'Paste any token or wallet. Mandy checks it on-chain, one at a time.',
    bug: 'SCAN QUEUE', tlClock: 'REAL TIME', step: n => `STEP 0${n}`, s1: ['PASTE', 'A TOKEN OR A WALLET, IN THE TERMINAL'], s2: ['THE QUEUE', 'ONE AT A TIME, IN ORDER OF ARRIVAL'],
    rej: 'REJECTED', rejSub: 'A WALLET FUNDED BY THE DEV SOLD', ok: 'PASSED THE FILTER', okSub: linked ? `${linked} WALLETS LINKED TO THE DEV · NONE SOLD · QUARANTINE` : 'NO WALLET FUNDED BY THE DEV AROUND THE LAUNCH · QUARANTINE',
    score: `NEXORA SCORE ${nf(W.score)}`, scoreSub: `${wVerdict} · ${W.stats.closed} CLOSED POSITIONS · 30 DAYS ON-CHAIN`,
    secTop: 'TOP 10 LIVE', secTopSub: 'THE TOKEN THAT ENTERS GETS THE FULL SCAN', scan: `SCANNING ${TOP.scanning ? TOP.scanning.sym : ''}`, scanSub: 'FILTER · DEV · SIDE WALLETS',
    ent: ENT ? `↑ ${ENT.sym} ENTERED` : '', entSub: 'ONLY AFTER A CLEAN SCAN',
    finT1: 'SCAN QUEUE', finT2: 'Paste a token or a wallet in the Mandy terminal.', finFt: 'ON-CHAIN DATA · ROBINHOOD CHAIN · NOT A RECOMMENDATION'},
  pt: {introSm: 'NOVIDADE NA NEXORA', introBig: ['FILA', 'DO', 'SCAN'], introSub: 'Cole qualquer token ou carteira. A Mandy confere na blockchain, um por vez.',
    bug: 'FILA DO SCAN', tlClock: 'TEMPO REAL', step: n => `PASSO 0${n}`, s1: ['COLE', 'UM TOKEN OU UMA CARTEIRA, NO TERMINAL'], s2: ['A FILA', 'UM POR VEZ, POR ORDEM DE CHEGADA'],
    rej: 'REPROVADO', rejSub: 'UMA CARTEIRA ABASTECIDA PELO DEV VENDEU', ok: 'PASSOU NO FILTRO', okSub: linked ? `${linked} CARTEIRAS LIGADAS AO DEV · NENHUMA VENDEU · QUARENTENA` : 'NENHUMA CARTEIRA ABASTECIDA PELO DEV NO LANÇAMENTO · QUARENTENA',
    score: `NEXORA SCORE ${nf(W.score)}`, scoreSub: `${wVerdict} · ${W.stats.closed} POSIÇÕES FECHADAS · 30 DIAS NA BLOCKCHAIN`,
    secTop: 'TOP 10 AO VIVO', secTopSub: 'O TOKEN QUE ENTRA PASSA PELO SCAN COMPLETO', scan: `ANALISANDO ${TOP.scanning ? TOP.scanning.sym : ''}`, scanSub: 'FILTRO · DEV · CARTEIRAS LATERAIS',
    ent: ENT ? `↑ ${ENT.sym} ENTROU` : '', entSub: 'SÓ DEPOIS DE UM SCAN LIMPO',
    finT1: 'FILA DO SCAN', finT2: 'Cole um token ou uma carteira no terminal da Mandy.', finFt: 'DADOS ON-CHAIN · ROBINHOOD CHAIN · NÃO É RECOMENDAÇÃO'},
}[lang];
const CA = J.hrgl.address;

function build() {
  const E = [], at = b => +(b * BEAT).toFixed(4);
  const nb = (sec, gap = .1) => Math.ceil((sec + gap) / BEAT - 1e-6), nbar = (sec, gap = .1) => Math.ceil(nb(sec, gap) / 4) * 4;
  const say = (b, key) => { const it = LINES[key][0]; E.push({k: 'say', t: at(b), key, idx: 0, d: it.d, f: it.f, text: it.t}); return at(b) + it.d; };
  const sfx = (b, n) => E.push({k: 'sfx', t: at(b), n});
  const flash = (b, a) => E.push({k: 'flash', t: at(b), a});
  const cam = (b, dur, tgt, s = 1, ease, el, hx) => E.push({k: 'cam', t: at(b), dur: dur * BEAT, tgt, s, ease, el, hx});
  const move = (b0, b1, tgt, o = {}) => E.push({k: 'move', t0: at(b0), t1: at(b1), tgt, ...o});
  const click = (b, tgt) => { E.push({k: 'click', t: at(b), tgt}); sfx(b, 'tick'); };
  const cap = (b0, b1, o) => E.push({k: 'cap', t0: at(b0), t1: at(b1), ...o});
  const band = (b0, b1, tag, sym, sub, tone, pos) => E.push({k: 'band', t0: at(b0), t1: at(b1), tag, sym, sub, tone, pos});
  // queue clock: real time 1:1 unless a time-lapse says otherwise
  const T = [];
  const tau = (b0, b1, from, to) => { T.push({k: 'tau', t0: at(b0), t1: at(b1), from, to}); return to; };
  // ---- intro card, Mandy opens the terminal
  E.push({k: 'card', t0: 0, t1: at(8)});
  sfx(0, 'swell'); flash(0, .55); flash(2, .3); flash(3, .3); if (TX.introBig.length > 2) flash(4, .3); flash(TX.introBig.length + 2, .45);
  E.push({k: 'cur', t: at(6), on: 1, from: [1560, 1240]});
  move(6.5, 9.5, 'sel:#mtopen', {arc: .14});
  click(10, 'sel:#mtopen'); flash(10, .25); sfx(10, 'swoosh');
  band(11, 16.5, TX.step(1), TX.s1[0], TX.s1[1], 'ok', 'r');
  move(12, 14, 'sel:#mtin', {arc: .1, dx: -260});
  click(14.5, 'sel:#mtin');
  E.push({k: 'type', t0: at(15), t1: at(16.5), sel: '#mtin', text: CA});
  move(16.25, 17.5, 'sel:#mtf button[type=submit]', {arc: .12});
  click(18, 'sel:#mtf button[type=submit]'); flash(18, .3);
  // ---- the answer in the terminal, then the queue (real time)
  let b = 18;
  cam(18.5, 1.6, 'sel:#mtl', 1.32, 'back');
  let e = say(19, 'scan');
  move(20, 21.75, 'sel:[data-scanq]', {arc: .12});
  click(22, 'sel:[data-scanq]'); flash(22, .3); sfx(22, 'swoosh');
  cam(22.25, 1.6, 'sel:#nxsc .nxsc-box', 1.32, 'back');
  band(22.5, 27.5, TX.step(2), TX.s2[0], TX.s2[1], 'ok', 'r');
  // $HRGL: done after ~3 s (real); open its result
  const hb = 18 + Math.ceil(rel(J.hrgl) / 1000 / BEAT) + 1;
  flash(hb, .3); sfx(hb, 'blip');
  move(hb + .5, hb + 2.25, 'item:' + J.hrgl.id, {arc: .12, dx: -120});
  b = hb + 2.5; click(b, 'item:' + J.hrgl.id);
  cam(b + .25, 1.4, 'sel:#nxsc .nxsc-big', 1.62, 'back');
  e = say(b + 1, 'side'); flash(b + 1, .35);
  cap(b + 1, b + 7, {text: TX.rej, tone: 'bad', sub: TX.rejSub});
  cam(b + 3.5, 1.4, 'sel:#nxsc .nxsc-ck li.no', 1.75);
  b = nb(e) + 3;
  cam(b - 1.25, 1.2, 'whole', 1);
  move(b - 1.25, b - .25, 'sel:#nxsc [data-a=back]', {arc: .1});
  click(b, 'sel:#nxsc [data-a=back]');
  // ---- time-lapse 1: $GRNT
  let tv = tau(18, b + 1, 0, (b + 1 - 18) * BEAT * 1000);
  const L1 = 12, g1 = rel(J.grnt) + 1200;
  tau(b + 1, b + 1 + L1, tv, g1); E.push({k: 'lapse', t0: at(b + 1), t1: at(b + 1 + L1), x: Math.round((g1 - tv) / (L1 * BEAT * 1000)), zero: 0});
  sfx(b + 1, 'swoosh'); flash(b + 1, .35);
  cam(b + 1, 1.4, 'sel:#nxsc .nxsc-now', 1.55, 'back');
  for (let k = 4; k < L1; k += 4) flash(b + 1 + k, .18);
  b = b + 1 + L1; tv = g1;
  sfx(b, 'chime'); flash(b, .45);
  cam(b, 1, 'sel:#nxsc .nxsc-box', 1.32);
  move(b + .25, b + 1.75, 'item:' + J.grnt.id, {arc: .12, dx: -120});
  click(b + 2, 'item:' + J.grnt.id);
  cam(b + 2.25, 1.4, 'sel:#nxsc .nxsc-big', 1.62, 'back');
  e = say(b + 3, 'clean'); cap(b + 3, b + 9.75, {text: TX.ok, tone: 'ok', sub: TX.okSub});
  let b2 = nb(e);
  cam(b2, 1.4, 'sel:#nxsc .nxsc-ck', 1.5);
  const b3 = b + 12;
  tv = tau(b, b3 + 1, tv, tv + (b3 + 1 - b) * BEAT * 1000);
  cam(b3 - 1.25, 1.2, 'whole', 1);
  move(b3 - 1.25, b3 - .25, 'sel:#nxsc [data-a=back]', {arc: .1});
  click(b3, 'sel:#nxsc [data-a=back]');
  // ---- time-lapse 2: the wallet
  b = b3 + 1;
  const L2 = 12, w1 = rel(J.wal) + 1200;
  tau(b, b + L2, tv, w1); E.push({k: 'lapse', t0: at(b), t1: at(b + L2), x: Math.round((w1 - tv) / (L2 * BEAT * 1000)), zero: 0});
  sfx(b, 'swoosh'); flash(b, .35);
  cam(b, 1.4, 'sel:#nxsc .nxsc-now', 1.55, 'back');
  for (let k = 4; k < L2; k += 4) flash(b + k, .18);
  b = b + L2; tv = w1;
  sfx(b, 'chime'); flash(b, .45);
  cam(b, 1, 'sel:#nxsc .nxsc-box', 1.32);
  move(b + .25, b + 1.75, 'item:' + J.wal.id, {arc: .12, dx: -120});
  click(b + 2, 'item:' + J.wal.id);
  cam(b + 2.25, 1.4, 'sel:#nxsc .nxsc-grid', 1.6, 'back');
  e = say(b + 3, 'wallet'); flash(b + 3, .3);
  cap(b + 3, b + 9, {text: TX.score, tone: 'info', sub: TX.scoreSub});
  b2 = Math.max(nb(e), b + 9) + 1;
  tau(b, b2 + 4, tv, tv + (b2 + 4 - b) * BEAT * 1000);
  // ---- TOP 10 LIVE: close the queue and the terminal, scroll to the radar
  cam(b2 - 1.25, 1.2, 'whole', 1);
  move(b2 - 1.25, b2 - .25, 'sel:#nxsc .nxsc-x', {arc: .1});
  click(b2, 'sel:#nxsc .nxsc-x');
  move(b2 + .25, b2 + 1.25, 'sel:#mtx', {arc: .1});
  click(b2 + 1.5, 'sel:#mtx');
  let s = b2 + 2;
  E.push({k: 'section', t0: at(s), t1: at(s + 4), big: TX.secTop, sub: TX.secTopSub, tone: 'ok'}); flash(s, .4); sfx(s, 'swoosh');
  E.push({k: 'scroll', t0: at(s + .5), t1: at(s + 3), y: 560});
  const RD = '[data-nx-v3-radar]';
  cam(s + 3, 1.6, 'sel:[data-nx-v3-radar] .nx-v3-live', 1.5, 'back', RD, 1);
  move(s + 2.5, s + 4, 'sel:[data-nx-v3-radar] .nx-v3-scan', {arc: .14, dx: 60});
  cap(s + 4, s + 8, {text: TX.scan, tone: 'info', sub: TX.scanSub});
  flash(s + 4, .3); sfx(s + 4, 'blip');
  if (TX.ent) { cap(s + 8, s + 12, {text: TX.ent, tone: 'ok', sub: TX.entSub}); flash(s + 8, .3); move(s + 7, s + 7.9, 'sel:[data-nx-v3-radar] .nx-v3-ev.in', {arc: .1, dx: 20}); }
  cam(s + 11, 1.6, 'sel:[data-nx-v3-radar] .nx-v3-sc', 1.5, null, RD, 1);
  e = say(s + 12.5, 'list');
  move(s + 11.5, s + 12.75, 'sel:[data-nx-v3-radar] .nx-v3-sc', {arc: .12, dx: 30});
  const F = nbar(e, .4);
  cam(F - 1.5, 1.4, 'whole', 1);
  E.push({k: 'cur', t: at(F), on: 0});
  E.push({k: 'final', t0: at(F), t1: at(F + 8)}); flash(F, .55); sfx(F, 'chime'); sfx(F + 7, 'rev');
  E.push({k: 'black', t0: at(F + 7), t1: at(F + 8), from: 0, to: 1});
  E.push({k: 'bug', t0: at(8), t1: at(F)});
  E.push(...T);
  const dur = at(F + 8);
  return {fps: FPS, beat: BEAT, dur, frames: Math.round(dur * FPS), E};
}

(async () => {
  const TL = build();
  fs.writeFileSync(path.join(__dirname, `tl_${lang}.json`), JSON.stringify(TL, null, 1));
  if (mode === 'tl') { console.log('duração', TL.dur, 's', TL.frames, 'quadros', TL.E.filter(e => e.k === 'say').map(e => `${e.t}:${e.key}`).join(' ')); return; }
  const vdur = {}; for (const k in LINES) for (const it of LINES[k]) if (it.f) vdur[it.f] = it.d;
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync', ...(process.env.CHR_ARGS ? process.env.CHR_ARGS.split(' ') : [])]});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(([l, vdur, run]) => { try { localStorage.setItem('nx_lang', l); localStorage.removeItem('nx_dvb'); localStorage.removeItem('nx_scan'); } catch (e) {} window.__REC = 1; window.__VDUR = vdur;
    window.__SCAN = {tau: 0, run};
    // sorteios da página fixos: os trechos gravados em paralelo (SEG) chegam ao mesmo estado no mesmo quadro
    let seed = 20261221 >>> 0; Math.random = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }, [lang, vdur, RUN]);
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.addInitScript({path: __dirname + '/scanstub.js'});
  // production /api/activity (top 10 of the server), its unix-second times moved to the virtual clock (base 1765400000000):
  // the list is 5 s old when the page reads it at the start of the recording
  const act = JSON.parse(JSON.stringify(ACT0)), dS = Math.round(VBASE / 1000) + 5 - act.top.at;
  const shiftS = o => { if (Array.isArray(o)) return o.forEach(shiftS); if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (typeof o[k] === 'number' && o[k] > 1.7e9 && o[k] < 1.9e9) o[k] += dS; else shiftS(o[k]); } };
  shiftS(act);
  // Playwright runs the last registered route first: the catch-all goes first
  await ctx.route('**/api/**', r => r.fulfill({status: 503, body: '{}'}));
  await ctx.route('**/api/activity**', r => r.request().url().includes('dv=') ? r.fulfill({status: 404, body: '{}'}) : r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify(act)}));
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
  await ctx.route('**/assets/vo/**', r => r.abort());
  await ctx.route(/\/index\.html/, async r => {
    const res = await r.fetch(); let s = await res.text();
    const rep = [['function nxDvMOn() {', 'window.__dv = {get v3() { return nxV3; }};\nfunction nxDvMOn() {'],
      // the queue drawn on demand by the recording (time-lapse) and its "x min ago" read on the queue's real clock
      ['NXSC.openQ = openQ;', 'NXSC.openQ = openQ; NXSC.render = render;'],
      ['var s = Math.max(0, (Date.now() - ms) / 1000);', 'var s = Math.max(0, ((window.__SCAN && __SCAN.run ? __SCAN.nowReal() : Date.now()) - ms) / 1000);']];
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
  const adv = async (ms, step = 50) => { for (let t = 0; t < ms; t += step) await p.evaluate(s => __vc.advance(s), step); };
  await adv(1000); await p.mouse.click(960, 540); await adv(9000);
  for (let k = 0; k < 4; k++) { const t = await p.evaluate(() => (document.getElementById('fxb') || {}).textContent || ''); if (/HIGH|ALTO/.test(t)) break; await p.evaluate(() => document.getElementById('fxb').click()); await adv(300); }
  await p.mouse.move(1919, 1079);
  await p.addScriptTag({path: __dirname + '/fx.js'});
  const T = {...TX, step: undefined, dur: TL.dur};
  console.log(await p.evaluate(([E, T]) => __fx.init(E, T), [TL.E, T]), await p.evaluate(() => nxV3RadarList(10).map((t, i) => `${i + 1}:${t.sym}`).join(' ')));
  for (let w = 0; inflight.size && w < 100; w++) await new Promise(r => setTimeout(r, 50));
  const log = [];
  async function frame(f) {
    if (f > 0) await p.evaluate(ms => __vc.advance(ms), 1000 / FPS);
    const o = await p.evaluate(t => __fx.frame(t), f / FPS);
    if (o.click || o.say) log.push({f, t: +(f / FPS).toFixed(3), ...o});
    for (let w = 0; inflight.size && w < 100; w++) await new Promise(r => setTimeout(r, 40));
    if (o.click) for (let w = 0; w < 6; w++) { await new Promise(r => setTimeout(r, 40)); if (!inflight.size) break; }
  }
  const t0 = Date.now();
  if (mode === 'bench') {
    const n = +arg; let t1 = 0;
    for (let f = 0; f < n; f++) { await frame(f); if (f === 20) t1 = Date.now(); if (f >= 20) await shot(); }
    console.log('ms/quadro', Math.round((Date.now() - t1) / (n - 20)));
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
  fs.writeFileSync(path.join(__dirname, `log_${lang}.json`), JSON.stringify(log, null, 1));
  console.log('tempo', Math.round((Date.now() - t0) / 1000) + 's', 'erros', errs.slice(0, 8));
  await b.close();
})();
