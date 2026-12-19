// Grava o site de verdade quadro a quadro com relógio virtual (vclock.js), a Mandy falando (vbust.js), a camada do filtro
// (filtro.js) e as ações do tl_<idioma>.json. Baseado no gravador do vídeo do mapa de bolhas (w70-map/rec.js).
// NXLANG=pt node rec.js preview 12.5,20,31      → prev/<idioma>_<t>.jpg
// NXLANG=pt node rec.js video saida.mp4 [f0 f1] → quadros f0..f1-1 em H.264
// Precisa do servidor local na raiz do repositório: python3 -m http.server 8177 --bind 127.0.0.1
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs');
const LANG = process.env.NXLANG || 'pt';
const TL = JSON.parse(fs.readFileSync(`${__dirname}/tl_${LANG}.json`)); const FPS = TL.fps, NF = TL.frames;
const DATA = JSON.parse(fs.readFileSync(__dirname + '/filtro_data.json'));
const [mode, arg, a0, a1] = process.argv.slice(2);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync']});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(l => { try { localStorage.setItem('nx_lang', l); localStorage.setItem('nx_radio', '8'); } catch (e) {} }, LANG);   // 8 = TECHNO, a estação da trilha
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.addInitScript({path: __dirname + '/vbust.js'});
  await ctx.addInitScript({path: __dirname + '/filtro.js'});
  await ctx.route('**/assets/vo/**', () => {});            // voz do site: nunca responde (a voz do vídeo é a gravada)
  await ctx.route('**/api/**', r => r.fulfill({status: 404, body: ''}));   // sem servidor: o site usa os dados fixos da rodada
  await ctx.route(/\/index\.html/, async r => {             // gancho só da gravação: expõe o terminal da Mandy
    const res = await r.fetch(); let s = await res.text(); const a = 'return E.rl=It,E.say=function(e,t){';
    const g0 = 'm(nxGreet(0))';
    if (!s.includes(a) || !s.includes(g0)) throw new Error('gancho NXH/saudação não encontrado');
    s = s.replace(g0, 'm(window.__greet||nxGreet(0))');
    r.fulfill({response: res, body: s.replace(a, 'return window.NXH=E,E.rl=It,E.say=function(e,t){'), headers: {...res.headers(), 'content-type': 'text/html'}});
  });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/404|Failed to load resource/.test(m.text()) && errs.push(m.text()));
  const inflight = new Set(); const skip = u => /\/assets\/vo\/|\/api\//.test(u);
  p.on('request', r => { if (!skip(r.url())) inflight.add(r); });
  for (const ev of ['requestfinished', 'requestfailed']) p.on(ev, r => inflight.delete(r));
  await p.goto('http://127.0.0.1:8177/index.html?fx=high', {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready); await p.evaluate(() => __vb.init());
  const wait = async () => { for (let w = 0; inflight.size && w < 80; w++) await new Promise(r => setTimeout(r, 50)); };
  const adv = async s => { for (let k = 0; k < s * FPS; k++) { await p.evaluate(ms => __vc.advance(ms), 1000 / FPS); if (k % 10 === 0) await wait(); } };
  // antes do 1º quadro: passa a tela BETA 1.0 e a intro, como uma visita normal
  await adv(1.0); await p.mouse.click(960, 556); await adv(1.6);
  await p.evaluate(() => { const s = document.querySelector('#skip'); s && s.click(); });
  await adv(3.5); await wait();
  const info = await p.evaluate(([d, l, g]) => {
    // sem perguntas automáticas ao trocar de aba ou passar o mouse: o texto do terminal é o da narração (NXH.say)
    window.nxTMask = () => {};
    window.__tgt = n => {
      const c = e => { if (!e) return null; const r = e.getBoundingClientRect(); return r.width ? [r.left + r.width / 2, r.top + r.height / 2] : null; };
      if (n.startsWith('pt:')) return n.slice(3).split(',').map(Number);
      if (n.startsWith('sel:')) return c(document.querySelector(n.slice(4)));
      if (n.startsWith('tab:')) return c(document.querySelectorAll('#nxtm .tm-tab')[+n.slice(4)]);
      const S = window.nxTMS; if (!S || !S.on) return null;
      if (n.startsWith('wnode:')) { const nd = S.nodes.get('w:' + n.slice(6)); return nd && !nd.dead ? [nd.x + S.x0, nd.y + S.y0] : null; }
      if (n.startsWith('tnode:')) {
        const T = Object.values(nxTMdata().T || {}).find(t => (t.sym || '').replace(/^\$/, '').replace(/·.*/, '') === n.slice(6));
        const nd = T && S.nodes.get('t:' + T.id); return nd && !nd.dead ? [nd.x + S.x0, nd.y + S.y0] : null;
      }
      return null;
    };
    // a saudação automática do terminal vira a 1ª fala da narração (senão ela entra por cima da fala)
    window.__greet = g;
    const f = __flt.init(d, l);
    return {radio: window.NXR && NXR.st[NXR.i] && NXR.st[NXR.i].n, lang: document.documentElement.lang, f};
  }, [DATA, LANG, TL.says[0][1]]);
  console.log('estado', JSON.stringify(info));
  TL.A.forEach((a, i) => { const n = TL.A[i + 1]; a.hold = a.k === 'move' && n && n.k === 'click' ? n.t + .02 : a.t1; });
  let mouse = [1300, 720]; const mstate = {}; const said = new Set([0]);   // fala 1 = saudação do terminal
  await p.mouse.move(...mouse);
  const tgt = async n => p.evaluate(n => __tgt(n), n);
  async function frame(f) {
    const t = f / FPS;
    for (const [i, a] of TL.A.entries()) {
      if (a.k === 'move' && t >= a.t0 && t <= a.hold + 1e-6) {
        if (!mstate[i]) mstate[i] = {from: mouse.slice()};
        const to = (await tgt(a.tgt)) || mstate[i].last || mouse; mstate[i].last = to;
        const k = eio(a.t1 > a.t0 ? clamp((t - a.t0) / (a.t1 - a.t0)) : 1), fr = mstate[i].from;
        const dx = to[0] - fr[0], dy = to[1] - fr[1], L = Math.hypot(dx, dy) || 1, bow = Math.sin(Math.PI * k) * a.arc * L;
        mouse = [fr[0] + dx * k - dy / L * bow, fr[1] + dy * k + dx / L * bow];
        await p.mouse.move(mouse[0], mouse[1]);
      }
      if (a.k === 'click') { const fd = Math.round(a.t * FPS); if (f === fd) await p.mouse.down(); if (f === fd + 2) await p.mouse.up(); }
    }
    for (const [i, [ts, txt]] of TL.says.entries()) if (!said.has(i) && t >= ts) { said.add(i); await p.evaluate(x => window.NXH && NXH.say(x), txt); }
    const P = TL.pose[f], need = [P.A]; if (P.B) need.push(P.B);
    await p.evaluate(need => __vb.need(need), need);
    await p.evaluate(s => { window.NXH && document.querySelector('#mt.on') && (NXH.spk = !!s); }, TL.spk[f]);
    await p.evaluate(ms => __vc.advance(ms), 1000 / FPS);
    await p.evaluate(([s, t, E]) => {
      if (document.querySelector('#mt.on')) __vb.draw(s);
      __flt.draw(t, E);
    }, [{A: P.A, B: P.B, m: P.m, open: TL.mo[f], narrow: TL.nw[f]}, t, TL.E]);
    await wait();
  }
  if (mode === 'probe') {                                   // quando cada texto aparece no terminal
    let last = '';
    for (let f = 0; f <= +arg * FPS; f++) {
      await frame(f);
      const s = await p.evaluate(() => { const m = [...document.querySelectorAll('#mt .mt-turn')].pop(); return m ? m.innerText.replace(/\s+/g, ' ').slice(0, 220) : ''; });
      if (s !== last) { console.log((f / FPS).toFixed(2), s); last = s; }
    }
  } else if (mode === 'preview') {
    const ts = arg.split(',').map(Number), fs2 = ts.map(t => Math.round(t * FPS)); fs.mkdirSync(__dirname + '/prev', {recursive: true});
    const t0 = Date.now();
    for (let f = 0; f <= Math.max(...fs2); f++) {
      await frame(f);
      if (fs2.includes(f)) await p.screenshot({path: `${__dirname}/prev/${LANG}_${(f / FPS).toFixed(2).replace('.', '_')}.jpg`, type: 'jpeg', quality: 85});
    }
    console.log('prévia', Math.round((Date.now() - t0) / 1000) + 's');
  } else {
    const f0 = +(a0 || 0), f1 = +(a1 || NF);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
      '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
      '-tune', 'film', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', arg],
      {stdio: ['pipe', 'inherit', 'inherit']});
    const t0 = Date.now();
    for (let f = 0; f < f1; f++) {
      await frame(f); if (f < f0) continue;
      const buf = await p.screenshot({type: 'png'});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 90 === 0) console.log(arg, f, '/', f1, Math.round((Date.now() - t0) / 1000) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('erros', errs.slice(0, 8)); await b.close();
})();
