// Vídeo rápido "copie o CA": a Mandy cola um contrato que já está no site (abre na hora) e um que não está (entra na fila de
// verdade); depois a fila animada: tokens e carteiras reais passam pelo scanner e vão para TOP 10 / WATCHLIST ou REJECTED, com
// os motivos que o site mostra; no fim, sinais bons × sinais ruins. Só em inglês, SEM a voz da Mandy (pedido do dono em
// 21/12/2026: "faça sem a voz dela, somente com legendas"): as falas dela aparecem como legenda na tela.
// Grava o site de verdade quadro a quadro com relógio virtual (vclock.js), 1920×1080 a 60 qps, na grade de 120 BPM (batida = 0,5 s).
// Camadas por cima do site: fx.js (cursor, câmera, legendas, clarões, cartão final) + flow.js (abertura, a fila animada, os sinais).
// Dados reais: data/run.json = rodada de verdade da fila (out/scan-video/scan_run.cjs), data/activity.json = /api/activity de
// produção; os tokens e carteiras da fila animada vêm de data/examples.json (gerado por examples.py a partir dos arquivos do
// repositório e do estado do top 10 ao vivo).
// Uso (servidor local na raiz do repositório: python3 -m http.server 8765 --bind 127.0.0.1):
//   node rec.js tl en                → tl_en.json (roteiro; o mix.py lê daqui)
//   node rec.js preview en 9,17.2    → prev/en_<t>.jpg
//   node render.js en                → vídeo em pedaços (+ mix.py en antes, para o som entrar no mesmo passo)
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs'); const path = require('path');
const [mode, lang, arg] = process.argv.slice(2);
if (lang !== 'en') throw new Error('só a versão em inglês');
const FPS = 60, BEAT = .5, VBASE = 1765400000000;
const RUN = JSON.parse(fs.readFileSync(__dirname + '/data/run.json'));
const ACT0 = JSON.parse(fs.readFileSync(__dirname + '/data/activity.json'));
const EX = JSON.parse(fs.readFileSync(__dirname + '/data/examples.json'));
const JOBS = Object.values(RUN.jobs || {});
const HRGL = JOBS.find(j => j.symbol === 'HRGL');
if (!HRGL) throw new Error('data/run.json sem o $HRGL');
const ONSITE = EX.onSite;            // a token already on the site: its profile opens in the terminal
const TX = {
  introSm: '', introBig: [''], introSub: '', bug: 'SCAN QUEUE', tlClock: 'REAL TIME',
  finT1: 'COPY · PASTE · SCANNED', finT2: 'Paste any token CA or wallet address in the Mandy terminal.',
  finFt: 'REAL ON-CHAIN DATA · ROBINHOOD CHAIN · QUARANTINE, NOT A BUY SIGNAL',
};
// Mandy's lines (captions only, no voice)
const SAY = {
  paste: 'Copy a token CA or a wallet address. Paste it right here.',
  site: 'That one is already on the site. It opens right away.',
  queue: 'Not on the site yet? It joins the scan queue.',
  tok: 'One at a time. Clean tokens go up. Red flags go out.',
  wal: 'Wallets too: thirty days of trades, read on-chain.',
  sig: 'This is what I look for, every single time.',
};

function build() {
  const E = [], at = b => +(b * BEAT).toFixed(4);
  const say = (b, key, beats) => E.push({k: 'say', t: at(b), key, d: beats * BEAT, text: SAY[key]});
  const sfx = (b, n) => E.push({k: 'sfx', t: at(b), n});
  const flash = (b, a) => E.push({k: 'flash', t: at(b), a});
  const cam = (b, dur, tgt, s = 1, ease, el, hx) => E.push({k: 'cam', t: at(b), dur: dur * BEAT, tgt, s, ease, el, hx});
  const move = (b0, b1, tgt, o = {}) => E.push({k: 'move', t0: at(b0), t1: at(b1), tgt, ...o});
  const click = (b, tgt) => { E.push({k: 'click', t: at(b), tgt}); sfx(b, 'tick'); };
  const cap = (b0, b1, o) => E.push({k: 'cap', t0: at(b0), t1: at(b1), ...o});
  // ---- 0–8: kinetic intro (one word per beat), then the lockup
  E.push({k: 'kin', t0: 0, t1: at(8), words: [{t: at(0), text: 'COPY'}, {t: at(1), text: 'THE CA'}, {t: at(2), text: 'PASTE'}, {t: at(3), text: 'SCANNED', g: 1}],
    lk: {t: at(4), a: 'NEXORA · SCAN QUEUE', b: 'TOKEN <b>OR</b> WALLET', c: ['ON THE SITE → IT OPENS', 'NOT YET → THE QUEUE']}});
  sfx(0, 'swell'); for (let b = 0; b < 5; b++) flash(b, b === 4 ? .5 : .32);
  // ---- 8–32: the real site: Mandy opens the terminal and pastes two addresses
  E.push({k: 'cur', t: at(7), on: 1, from: [1500, 1240]});
  move(7.25, 9.25, 'sel:#mtopen', {arc: .14});
  click(9.5, 'sel:#mtopen'); flash(9.5, .25); sfx(9.5, 'swoosh');
  say(10, 'paste', 5);
  move(10.5, 11.75, 'sel:#mtin', {arc: .1, dx: -260});
  click(12, 'sel:#mtin');
  E.push({k: 'type', t0: at(12.25), t1: at(13.25), sel: '#mtin', text: ONSITE.address});
  move(13.25, 14, 'sel:#mtf button[type=submit]', {arc: .12});
  click(14.5, 'sel:#mtf button[type=submit]'); flash(14.5, .3);
  cam(15, 1.5, 'sel:#mtl', 1.3, 'back');
  cap(15.5, 19.75, {text: '✓ ON THE SITE', tone: 'ok', sub: `${ONSITE.sym} · IT OPENS RIGHT AWAY`}); sfx(15.5, 'blip');
  say(16, 'site', 4);
  cam(20, 1.2, 'whole', 1);
  move(19.75, 20.75, 'sel:#mtin', {arc: .1, dx: -260});
  click(21, 'sel:#mtin');
  E.push({k: 'type', t0: at(21.25), t1: at(22.25), sel: '#mtin', text: HRGL.address});
  move(22.25, 22.75, 'sel:#mtf button[type=submit]', {arc: .12});
  click(23, 'sel:#mtf button[type=submit]'); flash(23, .3);
  cam(23.5, 1.5, 'sel:#mtl', 1.3, 'back');
  cap(24, 28, {text: '⧗ NOT ON THE SITE', tone: 'warn', sub: 'IT JOINS THE SCAN QUEUE'}); sfx(24, 'blip');
  say(24.5, 'queue', 3.5);
  move(26, 27.5, 'sel:[data-scanq]', {arc: .12});
  click(28, 'sel:[data-scanq]'); flash(28, .3); sfx(28, 'swoosh');
  cam(28.25, 1.4, 'sel:#nxsc .nxsc-box', 1.55, 'back');
  // queue clock: real time from the moment $HRGL is sent (b23); the real run had it done ~3 s later
  E.push({k: 'tau', t0: at(23), t1: at(33), from: 0, to: 10 * BEAT * 1000});
  E.push({k: 'cur', t: at(31.5), on: 0});
  // ---- 32–54: the queue, tokens
  const sortItems = (list, b0, slow) => {
    let b = b0 + 1.5;
    return list.map((x, i) => {
      const s = i < slow ? 4 : 2;
      const o = {...x, tIn: at(b0 + .5 + i * .5), tGo: at(b), tV: at(b + (s === 4 ? 2 : 1)), tOut: at(b + (s === 4 ? 3 : 1.5))};
      b += s; return o;
    });
  };
  const T0 = 32, tokItems = sortItems(EX.tokens, T0, 2);
  const tokEnd = Math.ceil(tokItems[tokItems.length - 1].tOut / BEAT + 3);
  E.push({k: 'sort', t0: at(T0), t1: at(tokEnd), mode: 'token', tag: 'THE SCAN QUEUE', title: 'TOKENS', sub: 'ONE AT A TIME · IN ORDER OF ARRIVAL',
    wait: 'IN LINE', lbScan: 'SCANNING', lbDone: 'CHECKED', lbWait: 'NEXT UP', checks: EX.tokChecks,
    bins: {up: {t: 'TOP 10', s: 'QUARANTINE<br>NOT A BUY SIGNAL'}, dn: {t: 'REJECTED', s: 'OUT OF<br>THE LIST'}},
    foot: 'REAL TOKENS · REAL REASONS · ROBINHOOD CHAIN', items: tokItems});
  flash(T0, .5); sfx(T0, 'swoosh');
  say(T0 + 1, 'tok', 6);
  for (const x of tokItems) sfx(x.tV / BEAT, 'blip');
  // ---- wallets
  const W0 = tokEnd, walItems = sortItems(EX.wallets, W0, 2);
  const walEnd = Math.ceil(walItems[walItems.length - 1].tOut / BEAT + 3);
  E.push({k: 'sort', t0: at(W0), t1: at(walEnd), mode: 'wallet', tag: 'THE SCAN QUEUE', title: 'WALLETS', sub: '30 DAYS OF TRADES · READ ON-CHAIN',
    wait: 'IN LINE', lbScan: 'SCANNING', lbDone: 'CHECKED', lbWait: 'NEXT UP', checks: EX.walChecks,
    bins: {up: {t: 'WATCHLIST', s: 'WORTH WATCHING<br>NOT A COPY SIGNAL'}, dn: {t: 'REJECTED', s: 'OFF<br>THE MAP'}},
    foot: 'REAL WALLETS · REAL REASONS · ROBINHOOD CHAIN', items: walItems});
  flash(W0, .5); sfx(W0, 'swoosh');
  say(W0 + 1, 'wal', 5);
  for (const x of walItems) sfx(x.tV / BEAT, 'blip');
  // ---- good × bad signals: one chip per beat, alternating
  const S0 = walEnd, n = EX.good.length + EX.bad.length;
  const chipT = Array.from({length: n}, (_, i) => at(S0 + 1.5 + i));
  const F = Math.ceil((S0 + 1.5 + n + 2.5) / 4) * 4;
  E.push({k: 'sig', t0: at(S0), t1: at(F + .25), head: 'WHAT MANDY CHECKS', good: 'GOOD SIGNALS', bad: 'BAD SIGNALS', gl: EX.good, bl: EX.bad, chipT,
    foot: 'THE SAME CHECKS THE SITE SHOWS ON EVERY TOKEN AND WALLET'});
  flash(S0, .5); sfx(S0, 'swoosh'); chipT.forEach((c, i) => flash(c / BEAT, .16));
  say(S0 + .5, 'sig', 4);
  // ---- final card (on the bar after the last chip)
  E.push({k: 'final', t0: at(F), t1: at(F + 8)}); flash(F, .55); sfx(F, 'chime'); sfx(F + 7, 'rev');
  E.push({k: 'black', t0: at(F + 7), t1: at(F + 8), from: 0, to: 1});
  E.push({k: 'bug', t0: at(8), t1: at(F)});
  const dur = at(F + 8);
  return {fps: FPS, beat: BEAT, dur, frames: Math.round(dur * FPS), E};
}

(async () => {
  const TL = build();
  fs.writeFileSync(path.join(__dirname, `tl_${lang}.json`), JSON.stringify(TL, null, 1));
  if (mode === 'tl') { console.log('duração', TL.dur, 's', TL.frames, 'quadros'); return; }
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync', ...(process.env.CHR_ARGS ? process.env.CHR_ARGS.split(' ') : [])]});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(([l, run]) => { try { localStorage.setItem('nx_lang', l); localStorage.removeItem('nx_dvb'); localStorage.removeItem('nx_scan'); } catch (e) {} window.__REC = 1; window.__VDUR = {};
    window.__SCAN = {tau: 0, run};
    // sorteios da página fixos: os trechos gravados em paralelo chegam ao mesmo estado no mesmo quadro
    let seed = 20261221 >>> 0; Math.random = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }, [lang, RUN]);
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.addInitScript({path: __dirname + '/scanstub.js'});
  // production /api/activity (top 10 of the server), its unix-second times moved to the virtual clock
  const act = JSON.parse(JSON.stringify(ACT0)), dS = Math.round(VBASE / 1000) + 5 - act.top.at;
  const shiftS = o => { if (Array.isArray(o)) return o.forEach(shiftS); if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (typeof o[k] === 'number' && o[k] > 1.7e9 && o[k] < 1.9e9) o[k] += dS; else shiftS(o[k]); } };
  shiftS(act);
  await ctx.route('**/api/**', r => r.fulfill({status: 503, body: '{}'}));
  await ctx.route('**/api/activity**', r => r.request().url().includes('dv=') ? r.fulfill({status: 404, body: '{}'}) : r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify(act)}));
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
  await ctx.route('**/assets/vo/**', r => r.abort());          // no voice in this video
  await ctx.route(/\/index\.html/, async r => {
    const res = await r.fetch(); let s = await res.text();
    const rep = [['function nxDvMOn() {', 'window.__dv = {get v3() { return nxV3; }};\nfunction nxDvMOn() {'],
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
  await p.addScriptTag({path: __dirname + '/flow.js'});
  await p.addScriptTag({path: __dirname + '/fx.js'});
  const T = {...TX, dur: TL.dur};
  console.log(await p.evaluate(([E, T]) => __fx.init(E, T), [TL.E, T]));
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
  if (mode === 'dbg') {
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
