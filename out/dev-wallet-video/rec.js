// Vídeo da CARTEIRA DO DEV (Fase AF): grava o site de verdade quadro a quadro com relógio virtual (vclock.js), 1920×1080 a 60 qps,
// com a camada de efeitos (fx.js): a Mandy clica, abre o mapa do dev e fala; cortes e câmera na grade de 120 BPM (batida = 0,5 s).
// Uso (servidor local na raiz do repositório: python3 -m http.server 8765 --bind 127.0.0.1):
//   node rec.js tl en                → tl_en.json (roteiro: falas, cliques, efeitos; o mix.py lê daqui)
//   node rec.js preview en 9,17.2    → prev/en_<t>.jpg
//   node rec.js video en saida.mp4   → vídeo sem som (o mix.py faz o som e o mux)
// Ganchos só desta gravação (index.html servido com troca de texto): a fala automática do mapa fica desligada e o roteiro chama
// as mesmas funções do site (nxDvCue, nxDvMSay, nxDvVerdict) no quadro certo; a fala usa a duração real da gravação.
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs'); const path = require('path');
const [mode, lang, arg] = process.argv.slice(2);
const FPS = 60, BEAT = .5;
const LINES = JSON.parse(fs.readFileSync(__dirname + '/lines.json'))[lang];
const TX = {
  en: {introSm: 'NEW ON NEXORA', introBig: ['DEV', 'WALLET', 'MAP'], introSub: 'Everything the wallet that launched the token did, read on-chain',
    bug: 'DEV WALLET MAP', ovrdSub: '$OVRD · #1 ON THE RADAR', secCases: 'REAL CASES', secCasesSub: 'OUT OF THE NEXORA RADAR', caseTag: n => `CASE 0${n} / 03`,
    why: {sold: 'THE DEV SOLD', side: 'A SIDE WALLET SOLD', serial: 'SUSPECT FUNDER'}, nyseSub: 'SOLD 15.1% OF THE SUPPLY IN 2 SALES',
    hrglSub: 'A WALLET HE FUNDED SOLD 1.19%', mikeSerialSub: '29.39 ETH · MINUTES BEFORE THE LAUNCH', mikeSpread: '29 SIDE WALLETS SOLD',
    secClean: 'CLEAN DEVS', secCleanSub: 'ON THE NEXORA RADAR', radarTag: n => `RADAR #${n}`, cleanWhy: 'THE DEV NEVER SOLD',
    wankSub: 'NOT ONE SALE SINCE THE LAUNCH', lockCap: 'LOCKED IN A CONTRACT · NOT A SALE', tevSub: '0 SALES · CHECKED ON-CHAIN', burnallCap: 'BURNED EVERYTHING HE KEPT',
    finT1: 'DEV WALLET MAP', finT2: 'Only clean devs make the NEXORA list.', finFt: 'ON-CHAIN DATA · ROBINHOOD CHAIN · NOT A RECOMMENDATION'},
  pt: {introSm: 'NOVIDADE NA NEXORA', introBig: ['CARTEIRA', 'DO', 'DEV'], introSub: 'Tudo o que a carteira que lançou o token fez, lido na blockchain',
    bug: 'CARTEIRA DO DEV', ovrdSub: '$OVRD · #1 NO RADAR', secCases: 'CASOS REAIS', secCasesSub: 'FORA DO RADAR DA NEXORA', caseTag: n => `CASO 0${n} / 03`,
    why: {sold: 'O DEV VENDEU', side: 'CARTEIRA LATERAL VENDEU', serial: 'FINANCIADOR SUSPEITO'}, nyseSub: 'VENDEU 15,1% DA OFERTA EM 2 VENDAS',
    hrglSub: 'UMA CARTEIRA QUE ELE ABASTECEU VENDEU 1,19%', mikeSerialSub: '29,39 ETH · MINUTOS ANTES DO LANÇAMENTO', mikeSpread: '29 CARTEIRAS LATERAIS VENDERAM',
    secClean: 'DEVS LIMPOS', secCleanSub: 'NO RADAR DA NEXORA', radarTag: n => `RADAR #${n}`, cleanWhy: 'O DEV NUNCA VENDEU',
    wankSub: 'NENHUMA VENDA DESDE O LANÇAMENTO', lockCap: 'TRAVADO EM CONTRATO · NÃO É VENDA', tevSub: 'ZERO VENDAS · CHECADO NA BLOCKCHAIN', burnallCap: 'QUEIMOU TUDO O QUE TINHA',
    finT1: 'CARTEIRA DO DEV', finT2: 'Só dev limpo entra na lista da NEXORA.', finFt: 'DADOS ON-CHAIN · ROBINHOOD CHAIN · NÃO É RECOMENDAÇÃO'},
}[lang];
const VERDICT = '#nxdv .nxdv-chip.v .b';

function build() {
  const E = [], at = b => +(b * BEAT).toFixed(4);
  const nb = (sec, gap = .1) => Math.ceil((sec + gap) / BEAT - 1e-6), nbar = (sec, gap = .1) => Math.ceil(nb(sec, gap) / 4) * 4;
  const say = (b, key, idx) => { const it = LINES[key][idx]; E.push({k: 'say', t: at(b), key, idx, d: it.d, f: it.f}); return at(b) + it.d; };
  const sfx = (b, n) => E.push({k: 'sfx', t: at(b), n});
  const flash = (b, a) => E.push({k: 'flash', t: at(b), a});
  const cam = (b, dur, tgt, s = 1, ease) => E.push({k: 'cam', t: at(b), dur: dur * BEAT, tgt, s, ease});
  const move = (b0, b1, tgt, o = {}) => E.push({k: 'move', t0: at(b0), t1: at(b1), tgt, ...o});
  const click = (b, tgt) => { E.push({k: 'click', t: at(b), tgt}); sfx(b, 'tick'); };
  const cap = (b0, b1, o) => E.push({k: 'cap', t0: at(b0), t1: at(b1), ...o});
  // lines of one token: [key, idx, camera target, scale, {cap, cam2:[target, scale, after beats]}]; the 1st one is the verdict
  const lines = (b, list, tone) => {
    let e = 0;
    list.forEach(([key, idx, tgt, s, o = {}], j) => {
      if (j === 0) { cam(b - 1.6, 1.6, tgt, s, 'back'); flash(b, .3); sfx(b, tone === 'ok' ? 'blip' : 'tick'); }
      else cam(b - 1.4, 1.4, tgt, s);
      e = say(b, key, idx);
      if (o.cap) cap(b, Math.min(nb(e) - .25, b + 7), o.cap);
      if (o.cam2) cam(b + o.cam2[2], 1.4, o.cam2[0], o.cam2[1]);
      b = nb(e);
    });
    return e;
  };
  // ---- intro: title card, scroll to the radar, Mandy clicks DEV WALLET on #1
  E.push({k: 'card', t0: 0, t1: at(8)});
  sfx(0, 'swell'); flash(0, .55); flash(2, .3); flash(3, .3); flash(4, .45);
  E.push({k: 'scroll', t0: at(5), t1: at(8.5), y: 360});
  E.push({k: 'cur', t: at(7), on: 1, from: [1560, 1240]});
  move(7, 9.6, 'radar:$OVRD', {arc: .16, dx: -18});
  click(10, 'radar:$OVRD'); flash(10, .25);
  move(10.6, 12.6, 'pt:1770,1005', {arc: .1});
  let e = say(11, 'open', 0);
  let b = nb(e);
  e = lines(b, [['clean', 0, 'lead', 1.75, {cap: {sel: VERDICT, tone: 'ok', sub: TX.ovrdSub}}], ['burn', 0, 'node:c-burn', 1.6], ['buy', 0, 'node:c-buy', 1.45]], 'ok');
  // ---- real cases (out of the radar)
  let s = nbar(e);
  cam(s - 1.6, 1.6, 'whole', 1);
  E.push({k: 'section', t0: at(s), t1: at(s + 4), big: TX.secCases, sub: TX.secCasesSub, tone: 'bad'}); flash(s, .4); sfx(s, 'swoosh');
  move(s + 1, s + 3.5, 'case:0', {arc: .12});
  const cases = [
    {i: 0, sym: '$NYSE', why: 'sold', lines: [['sold', 0, 'lead', 1.75, {cap: {sel: VERDICT, tone: 'bad', sub: TX.nyseSub}, cam2: ['node:c-sell', 1.6, 2.4]}]]},
    {i: 1, sym: '$HRGL', why: 'side', lines: [['side', 0, 'lead', 1.75, {cap: {sel: VERDICT, tone: 'bad', sub: TX.hrglSub}, cam2: ['node:c-sell', 1.55, 2.6]}], ['funded', 0, 'node:c-in', 1.5]]},
    {i: 2, sym: '$Mike', why: 'serial', lines: [['sold', 1, 'lead', 1.75, {cap: {sel: VERDICT, tone: 'bad'}}],
      ['serial', 0, 'node:c-serial', 1.6, {cap: {sel: '#nxdv .nxdv-chip[data-c="serial"]', tone: 'warn', sub: TX.mikeSerialSub}}],
      ['spread', 0, 'node:c-sell', 1.3, {cap: {text: TX.mikeSpread, tone: 'bad'}}]]},
  ];
  let C = s + 4;
  cases.forEach((c, j) => {
    click(C, 'case:' + c.i); flash(C, .3); sfx(C, 'swoosh');
    cam(C, .4, 'whole', 1);
    E.push({k: 'band', t0: at(C), t1: at(C + 3.6), tag: TX.caseTag(j + 1), sym: c.sym, sub: TX.why[c.why], tone: 'bad'});
    move(C + .5, C + 2, 'pt:1775,1005', {arc: .1});
    e = lines(C + 4, c.lines, 'bad');
    const n = nbar(e, .9);
    if (cases[j + 1]) { cam(n - 1.6, 1.2, 'whole', 1); move(n - 1.5, n - .25, 'case:' + cases[j + 1].i, {arc: .12}); }
    C = n;
  });
  // ---- clean devs on the radar: close, scroll, open from the radar
  s = C;
  cam(s - 1.6, 1.2, 'whole', 1); move(s - 1.5, s - .25, 'close', {arc: .1});
  click(s, 'close');
  E.push({k: 'section', t0: at(s), t1: at(s + 4), big: TX.secClean, sub: TX.secCleanSub, tone: 'ok'}); flash(s, .4); sfx(s, 'swoosh');
  E.push({k: 'scroll', t0: at(s + .5), t1: at(s + 3), y: 1060});
  move(s + 2, s + 3.75, 'radar:$WANK', {arc: .14, dx: -18});
  C = s + 4;
  const clean = [
    {sym: '$WANK', rank: 8, lines: [['clean', 2, 'lead', 1.75, {cap: {sel: VERDICT, tone: 'ok', sub: TX.wankSub}}],
      ['big', 0, 'node:n-dev', 1.55, {cap: {sel: '#nxdv .nxdv-chip[data-c="hold"]', tone: 'warn'}}],
      ['lock', 0, 'node:c-lock', 1.45, {cap: {text: TX.lockCap, tone: 'info'}}]]},
    {sym: '$TEVUKA', rank: 3, scroll: 520, lines: [['clean', 1, 'lead', 1.75, {cap: {sel: VERDICT, tone: 'ok', sub: TX.tevSub}}],
      ['burnall', 0, 'node:c-burn', 1.6, {cap: {text: TX.burnallCap, tone: 'warn'}}]]},
  ];
  clean.forEach((c, j) => {
    if (j > 0) {
      cam(C - 3.4, 1.2, 'whole', 1); move(C - 3.4, C - 2.2, 'close', {arc: .1}); click(C - 2, 'close');
      E.push({k: 'scroll', t0: at(C - 1.9), t1: at(C - .6), y: c.scroll}); move(C - 1.7, C - .25, 'radar:' + c.sym, {arc: .14, dx: -18});
    }
    click(C, 'radar:' + c.sym); flash(C, .3);
    cam(C, .4, 'whole', 1);
    E.push({k: 'band', t0: at(C), t1: at(C + 3.6), tag: TX.radarTag(c.rank), sym: c.sym, sub: TX.cleanWhy, tone: 'ok'});
    move(C + .5, C + 2, 'pt:1775,1005', {arc: .1});
    e = lines(C + 4, c.lines, 'ok');
    C = nbar(e, .9) + (j < clean.length - 1 ? 4 : 0);
  });
  // ---- outro: "only clean devs make the list", final card
  b = nb(e);
  cam(b - 1.4, 1.4, 'whole', 1);
  e = say(b, 'list', 0);
  const F = nbar(e);
  E.push({k: 'cur', t: at(F), on: 0});
  E.push({k: 'final', t0: at(F), t1: at(F + 8)}); flash(F, .55); sfx(F, 'chime'); sfx(F + 7, 'rev');
  E.push({k: 'black', t0: at(F + 7), t1: at(F + 8), from: 0, to: 1});
  E.push({k: 'bug', t0: at(8), t1: at(F)});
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
  await ctx.addInitScript(([l, vdur]) => { try { localStorage.setItem('nx_lang', l); localStorage.removeItem('nx_dvb'); } catch (e) {} window.__REC = 1; window.__VDUR = vdur;
    // sorteios da página fixos: os trechos gravados em paralelo (SEG) chegam ao mesmo estado no mesmo quadro
    let seed = 20261221 >>> 0; Math.random = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }, [lang, vdur]);
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.route('**/api/activity', r => r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify({version: 1, events: [], convergence: [], market: {}, veto: []})}));
  await ctx.route('**/api/**', r => r.fulfill({status: 503, body: '{}'}));
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
  await ctx.route('**/assets/vo/**', r => r.abort());
  await ctx.route(/\/index\.html/, async r => {
    const res = await r.fetch(); let s = await res.text();
    const rep = [['function nxDvMOn() {', 'window.__dv = {cue: k => nxDvCue(k), say: (it, d) => nxDvMSay(it, d), verdict: () => nxDvVerdict(), get v3() { return nxV3; }, get lang() { return nxV3T("en", "pt"); }};\nfunction nxDvMOn() {'],
      ['function nxDvMTalk(m, again) {', 'function nxDvMTalk(m, again) {\n  if (window.__REC) { nxDvMStop(); return; }'],
      ['const sp = NXDVM.sp = {dur: Math.max(1.6, text.length / 15)', 'const sp = NXDVM.sp = {dur: (window.__VDUR && window.__VDUR[url]) || Math.max(1.6, text.length / 15)'],
      ['const talk = url && nxDvMVoiceOn()', 'const talk = !window.__REC && url && nxDvMVoiceOn()']];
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
  const T = {...TX, caseTag: undefined, radarTag: undefined, dur: TL.dur};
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
