// Grava o site de verdade quadro a quadro com relógio virtual (vclock.js), a Mandy em vídeo: busto falando no terminal (vbust.js)
// e corpo inteiro na página (vfull.js), as ações do tl.json e as falas no painel da Mandy (NXM = a função de fala da página).
// node rec.js preview 12.5,20,31     → prev/f_<t>.jpg (simula do início até o último tempo)
// node rec.js video saida.mp4 [f0 f1] → quadros f0..f1-1 em H.264 (simula sem capturar até f0)
// Precisa do servidor local na raiz do repositório: python3 -m http.server 8177 --bind 127.0.0.1
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs');
const TL = JSON.parse(fs.readFileSync(__dirname + '/tl.json')); const FPS = TL.fps, NF = TL.frames;
const [mode, arg, a0, a1] = process.argv.slice(2);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, eout = k => 1 - Math.pow(1 - k, 3);
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync']});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(() => { try { localStorage.setItem('nx_lang', 'en'); localStorage.setItem('nx_g', '[0,1,2,3,4,5,7,8,9,10,11]'); } catch (e) {} });  // saudação nº 6 do site = fala 1
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.addInitScript({path: __dirname + '/vbust.js'});
  await ctx.addInitScript({path: __dirname + '/vfull.js'});
  await ctx.route('**/assets/vo/**', () => {});            // voz do site: nunca responde (a voz do vídeo é a gravada)
  await ctx.route(/\/index\.html/, async r => {             // ganchos só da gravação: expõem o terminal (NXH) e a fala da página (NXM)
    const res = await r.fetch(); let s = await res.text(); const a = 'return E.rl=It,E.say=function(e,t){', b = 'function m(e,t=!0){var n;if(Oe.on&&(Me=e,';
    if (!s.includes(a) || !s.includes(b)) throw new Error('gancho NXH/NXM não encontrado');
    s = s.replace(a, 'return window.NXH=E,E.rl=It,E.say=function(e,t){').replace(b, 'function m(e,t=!0){window.NXM=m;var n;if(Oe.on&&(Me=e,');
    r.fulfill({response: res, body: s, headers: {...res.headers(), 'content-type': 'text/html'}});
  });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/404/.test(m.text()) && errs.push(m.text()));
  const inflight = new Set(); const skip = u => /\/assets\/vo\/|\/api\//.test(u);
  p.on('request', r => { if (!skip(r.url())) inflight.add(r); });
  for (const ev of ['requestfinished', 'requestfailed']) p.on(ev, r => inflight.delete(r));
  await p.goto('http://127.0.0.1:8177/index.html?fx=high', {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready); await p.evaluate(() => __vb.init()); await p.evaluate(() => __vf.init());
  await p.evaluate(() => {
    window.__tgt = n => {
      const c = e => { if (!e) return null; const r = e.getBoundingClientRect(); return r.width ? [r.left + r.width / 2, r.top + r.height / 2] : null; };
      if (n.startsWith('pt:')) return n.slice(3).split(',').map(Number);
      if (n.startsWith('sel:')) return c(document.querySelector(n.slice(4)));
      if (n.startsWith('text:')) { const e = [...document.querySelectorAll('li,button')].find(e => e.textContent.trim().startsWith(n.slice(5)) && e.getBoundingClientRect().width); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + 52, r.top + r.height / 2]; }
      if (n.startsWith('chip:')) return c([...document.querySelectorAll('#mtch button')].find(b => b.textContent.trim() === n.slice(5)));
      if (n === 'input') { const e = document.querySelector('#mtin'), r = e.getBoundingClientRect(); return [r.left + 170, r.top + r.height / 2]; }
      if (n.startsWith('st:') || n.startsWith('fav:')) {
        const nm = n.slice(n.indexOf(':') + 1), li = [...document.querySelectorAll('#nxrm li')].find(l => l.querySelector('.nxrm-n').textContent === nm);
        if (!li) return null;
        if (n.startsWith('fav:')) return c(li.querySelector('.nxrm-f'));
        const r = li.querySelector('.nxrm-n').getBoundingClientRect(); return r.width ? [r.left + Math.min(r.width * .55, 70), r.top + r.height / 2] : null;
      }
      if (n.startsWith('node:')) {
        const S = window.nxTMS; if (!S || !S.on) return null; const [, k, id0] = n.split(':'); let id = id0;
        if (k === 't') { const T = Object.values(nxTMdata().T).find(t => t.sym === id0); id = T && T.id; }
        const nd = S.nodes.get(k + ':' + id); return nd && !nd.dead ? [nd.x + S.x0, nd.y + S.y0] : null;
      }
      return null;
    };
    const fx = document.createElement('div'); fx.id = '__fx';
    fx.innerHTML = '<div class="card"><div class="lg">NEXORA</div><div class="tg">AI WALLET INTELLIGENCE</div><div class="ln"></div>'
      + '<div class="cta">NEXORA RADIO &nbsp;·&nbsp; 19 ORIGINAL STATIONS</div>'
      + '<div class="path">' + ['LO-FI', 'SYNTHWAVE', 'DEEP HOUSE', 'TECHNO', 'METAL', 'AKU AKU', 'ORCHESTRAL', 'NY', 'NEXORA FM'].map((s, i) => `<span style="--i:${i}">${s}</span>`).join('<i>·</i>') + '</div>'
      + '<div class="ft">MADE LIVE IN YOUR BROWSER · NO FILES · TALK TO MANDY</div></div><div class="k"></div>';
    const st = document.createElement('style');
    st.textContent = '#__fx{position:fixed;inset:0;z-index:2147483000;pointer-events:none}#__fx .k{position:absolute;inset:0;background:#000;opacity:0}'
      + '#__fx .card{position:absolute;inset:0;opacity:0;display:flex;flex-direction:column;align-items:center;justify-content:center;'
      + 'background:radial-gradient(60% 55% at 50% 46%,rgba(40,60,170,.30),rgba(3,5,14,0) 70%),radial-gradient(120% 90% at 50% 50%,#070b22 0%,#02030a 75%)}'
      + '#__fx .lg{font:300 132px/1 var(--f1,sans-serif);letter-spacing:.42em;margin-right:-.42em;color:#f4f6ff;text-shadow:0 0 34px rgba(120,150,255,.55),0 0 90px rgba(79,109,255,.35)}'
      + '#__fx .tg{margin-top:26px;font:400 17px/1 var(--f2,monospace);letter-spacing:.62em;margin-right:-.62em;color:rgba(201,212,255,.82)}'
      + '#__fx .ln{width:0;height:1.5px;margin:46px 0 34px;background:#ffd8ac;box-shadow:0 0 12px rgba(255,216,172,.6)}'
      + '#__fx .cta{font:500 30px/1 var(--f1,sans-serif);letter-spacing:.24em;color:#ffd8ac}'
      + '#__fx .path{margin-top:30px;font:400 15px/1 var(--f2,monospace);letter-spacing:.22em;color:rgba(220,228,250,.8);display:flex;gap:16px;align-items:center}'
      + '#__fx .path i{font-style:normal;color:rgba(160,175,215,.5)}#__fx .path span:last-child{color:#fff}'
      + '#__fx .ft{position:absolute;bottom:42px;font:400 13px/1 var(--f2,monospace);letter-spacing:.36em;color:rgba(160,175,215,.55)}';
    document.head.appendChild(st); document.body.appendChild(fx);
    window.__card = (k, kl, kt, kp, kf) => {
      const q = s => fx.querySelector(s); q('.card').style.opacity = k;
      q('.lg').style.opacity = kl; q('.lg').style.transform = `translateY(${(1 - kl) * 16}px)`; q('.lg').style.filter = `blur(${(1 - kl) * 10}px)`;
      q('.tg').style.opacity = kl * .9; q('.ln').style.width = (kt * 120) + 'px'; q('.cta').style.opacity = kt;
      fx.querySelectorAll('.path span,.path i').forEach((e, i) => { const x = clampK(kp * 9 - i * .5); e.style.opacity = x; });
      q('.ft').style.opacity = kf;
    };
    const clampK = x => Math.max(0, Math.min(1, x));
    window.__black = a => { fx.querySelector('.k').style.opacity = a; };
  });
  TL.A.forEach((a, i) => { const n = TL.A[i + 1]; a.hold = a.k === 'move' && n && n.k === 'click' ? n.t + .02 : a.t1; });
  const E = TL.E; let mouse = [1160, 760]; const mstate = {};
  const tgt = async n => p.evaluate(n => __tgt(n), n);
  async function frame(f) {
    const t = f / FPS;
    for (const [i, a] of TL.A.entries()) {
      if (a.k === 'move' && t >= a.t0 && t <= a.hold + 1e-6) {
        if (!mstate[i]) mstate[i] = {from: mouse.slice()};
        const to = (await tgt(a.tgt)) || mstate[i].last || mouse; mstate[i].last = to;
        const k0 = a.t1 > a.t0 ? clamp((t - a.t0) / (a.t1 - a.t0)) : 1, k = eio(k0), fr = mstate[i].from;
        const dx = to[0] - fr[0], dy = to[1] - fr[1], L = Math.hypot(dx, dy) || 1, bow = Math.sin(Math.PI * k) * a.arc * L;
        mouse = [fr[0] + dx * k - dy / L * bow, fr[1] + dy * k + dx / L * bow];
        await p.mouse.move(mouse[0], mouse[1]);
      }
      if (a.k === 'click') { const fd = Math.round(a.t * FPS); if (f === fd) await p.mouse.down(); if (f === fd + 2) await p.mouse.up(); }
      if (a.k === 'key' && f === Math.round(a.t * FPS)) await p.keyboard.press(a.key);
      if (a.k === 'type') for (let j = 0; j < a.text.length; j++) if (f === Math.round((a.t0 + j * a.dt) * FPS)) await p.keyboard.type(a.text[j]);
    }
    for (const [ms, txt] of TL.MS) if (f === Math.round(ms * FPS)) await p.evaluate(txt => window.NXM && NXM(txt), txt);
    const P = TL.pose[f], need = [P.A]; if (P.B) need.push(P.B);
    const Q = TL.fpose[f], needf = [Q.A]; if (Q.B) needf.push(Q.B);
    const termOpen = await p.evaluate(() => !!document.querySelector('#mt.on'));
    if (termOpen) await p.evaluate(need => __vb.need(need), need); else await p.evaluate(need => __vf.need(need), needf);
    await p.evaluate(s => { window.NXH && document.querySelector('#mt.on') && (NXH.spk = !!s); }, TL.spk[f]);
    await p.evaluate(ms => __vc.advance(ms), 1000 / FPS);
    const card = seg(t, ...E.card), kl = eout(seg(t, E.card[0] + .25, E.card[0] + 1.25)), kt = eout(seg(t, E.card[0] + .9, E.card[0] + 1.6)),
      kp = seg(t, E.card[0] + 1.3, E.card[0] + 2.6), kf = seg(t, E.card[0] + 1.8, E.card[0] + 2.4);
    const black = Math.max(1 - seg(t, ...E.fadein), seg(t, ...E.fadeout));
    await p.evaluate(([s, c, kl, kt, kp, kf, bk, q]) => {
      if (document.querySelector('#mt.on')) __vb.draw({...s, open: s.open, narrow: s.narrow}); else __vf.draw(q, 1000 / 30);
      __card(c, kl, kt, kp, kf); __black(bk);
    }, [{A: P.A, B: P.B, m: P.m, open: TL.mo[f], narrow: TL.nw[f]}, card, kl, kt, kp, kf, black, Q]);
    for (let w = 0; inflight.size && w < 80; w++) await new Promise(r => setTimeout(r, 50));
  }
  if (mode === 'trace') {
    const N = +arg; p.on('console', m => m.type() === 'log' && /^SEND/.test(m.text()) && console.log(m.text()));
    for (let f = 0; f <= N; f++) {
      await frame(f);
      await p.evaluate(f => { if (window.NXH && !NXH.__w) { const o = NXH.send; NXH.__w = 1; NXH.send = function (q) { console.log('SEND', f, q, new Error().stack.split('\n').slice(1, 6).join(' | ')); return o.apply(this, arguments); }; } }, f);
    }
  } else if (mode === 'probe') {
    const fs2 = arg.split(',').map(Number);
    for (let f = 0; f <= Math.max(...fs2); f++) {
      await frame(f);
      if (fs2.includes(f)) console.log(f, (f / FPS).toFixed(2), JSON.stringify(await p.evaluate(m => { const e = document.elementFromPoint(m[0], m[1]); const o = document.querySelector('#mtopen'); const r = o && o.getBoundingClientRect();
        return {m: m.map(Math.round), el: e && (e.tagName + '#' + e.id + '.' + e.className), mt: document.querySelector('#mt') && document.querySelector('#mt').className, open: r && [r.left, r.top, r.width, r.height].map(Math.round)}; }, mouse)));
    }
  } else if (mode === 'preview') {
    const ts = arg.split(',').map(Number), fs2 = ts.map(t => Math.round(t * FPS)); fs.mkdirSync(__dirname + '/prev', {recursive: true});
    const t0 = Date.now();
    for (let f = 0; f <= Math.max(...fs2); f++) {
      await frame(f);
      if (fs2.includes(f)) await p.screenshot({path: `${__dirname}/prev/f_${(f / FPS).toFixed(2).replace('.', '_')}.jpg`, type: 'jpeg', quality: 88});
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
      if (f % 60 === 0) console.log(arg, f, '/', f1, Math.round((Date.now() - t0) / 1000) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('erros', errs.slice(0, 8)); await b.close();
})();
