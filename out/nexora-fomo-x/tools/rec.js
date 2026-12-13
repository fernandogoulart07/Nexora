// Grava a cópia local do site (dados fictícios DEMO-01) quadro a quadro com relógio virtual, já com o enquadramento da câmera:
// cada quadro é capturado só na região da câmera e re-rasterizado em 1920×1080 (texto nítido em qualquer zoom).
// Uso: node rec.js A|B|C [preview t1,t2,...]   → takes/<T>/f_0000.jpg + takes/<T>/meta.json
// Servidor: python3 -m http.server 8191 na pasta da cópia (scratchpad/x/site).
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const TAKE = process.argv[2], MODE = process.argv[3] || 'render', PTS = (process.argv[4] || '').split(',').filter(Boolean).map(Number);
const FPS = 30, N = {A: 90, B: 120, C: 150}[TAKE], VH = TAKE === 'B' ? 1250 : 1080;
const OUT = path.join(__dirname, '..', 'takes', TAKE); fs.mkdirSync(OUT, {recursive: true});
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = k => k * k * k * (k * (k * 6 - 15) + 10), eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const lerp = (a, b, k) => a + (b - a) * k;
// câmera por quadros-chave [t, fx, fy, z] (fx/fy = ponto da página que fica em (690,540) do quadro; z = zoom)
function cam(K, t) {
  if (t <= K[0][0]) return K[0].slice(1);
  for (let i = 0; i < K.length - 1; i++) {
    const a = K[i], b = K[i + 1];
    if (t <= b[0]) { const k = (b[4] === 'lin' ? x => x : sm)(seg(t, a[0], b[0])); return [lerp(a[1], b[1], k), lerp(a[2], b[2], k), Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), k))]; }
  }
  return K[K.length - 1].slice(1, 4);
}
function rect(fx, fy, z) {
  const w = 1920 / z, h = 1080 / z;
  return {x: clamp(fx - 690 / z, 0, 1920 - w), y: clamp(fy - 540 / z, 0, VH - h), width: w, height: h, scale: z};
}
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync']});
  const ctx = await b.newContext({viewport: {width: 1920, height: VH}, deviceScaleFactor: 2});
  await ctx.addInitScript(() => { try { localStorage.setItem('nx_lang', 'en'); localStorage.setItem('nx_g', '[0,1,2,4,5,6,7,8,9,10,11]'); } catch (e) {} });
  await ctx.addInitScript({path: path.join(__dirname, 'vclock.js')});
  await ctx.route('**/assets/vo/**', r => r.abort());
  await ctx.route('**/api/**', r => r.abort());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/404|Failed to load|ERR_/.test(m.text()) && errs.push(m.text()));
  const cdp = await ctx.newCDPSession(p);
  await p.goto('http://127.0.0.1:8191/index.html?fx=high', {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  const adv = async ms => { for (let k = 0; k < ms; k += 1000 / FPS) await p.evaluate(d => __vc.advance(d), 1000 / FPS); };
  const until = async (fn, max = 8000) => { for (let k = 0; k < max; k += 1000 / FPS) { if (await p.evaluate(fn)) return k; await p.evaluate(d => __vc.advance(d), 1000 / FPS); } throw new Error('timeout ' + fn); };
  const dom = s => p.evaluate(s => { const e = document.querySelector(s); e && e.click(); return !!e; }, s);
  let mouse = [1500, 300];
  const mv = async (x, y) => { mouse = [x, y]; await p.mouse.move(x, y); };
  // ---- entrada no site: pula a intro
  await adv(1200);
  for (let i = 0; i < 6; i++) { if (await dom('#skip') || await dom('#cti')) break; await adv(500); }
  await adv(2400);
  await mv(1500, 300);
  const DEMO = await p.evaluate(() => Object.values(nxTMdata().T).find(t => t.sym === '$DEMO-01').id);
  const chip = name => p.evaluate(n => { const b = [...document.querySelectorAll('#mtch button')].find(b => b.textContent.trim() === n); if (!b) return null; const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, name);
  const ctr = s => p.evaluate(s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width / 2]; }, s);
  let plan;   // {camK, act(f,t), meta()}
  if (TAKE === 'A') {
    // terminal → "Bubble map" (pré-rolagem) → no quadro 0 o mapa está abrindo; "Top token?" → as 3 carteiras ligam no DEMO-01; clique no centro
    await dom('#mtopen'); await adv(2600);
    const bm = await chip('Bubble map'); await mv(bm[0], bm[1]); await adv(120); await p.mouse.down(); await adv(70); await p.mouse.up();
    await until(() => window.nxTMS && nxTMS.on);
    await adv(330);
    const S0 = await p.evaluate(() => ({x0: nxTMS.x0, y0: nxTMS.y0, cx: nxTMS.g.cx, cy: nxTMS.g.cy}));
    const HX = S0.x0 + S0.cx, HY = S0.y0 + S0.cy;
    const tt = await chip('Top token?'); let hub = null, from = null;
    plan = {
      camK: [[0, HX, HY + 30, 1.3], [0.55, HX, HY + 22, 1.32], [1.7, HX, HY, 1.78], [3.0, HX, HY - 4, 1.98]],
      async act(f, t) {
        if (t <= .37) { const k = eio(seg(t, .04, .36)); await mv(lerp(bm[0], tt[0], k), lerp(bm[1], tt[1], k) - Math.sin(Math.PI * k) * 10); }
        if (f === Math.round(.42 * FPS)) { await p.mouse.down(); await p.evaluate(id => nxTMopen('t', id), DEMO); }
        if (f === Math.round(.47 * FPS)) await p.mouse.up();
        if (t >= 1.95 && t <= 2.72) {
          if (!from) from = mouse.slice();
          hub = await p.evaluate(id => { const S = nxTMS, n = S.nodes.get('t:' + id); return [n.x + S.x0, n.y + S.y0]; }, DEMO);
          const k = eio(seg(t, 1.95, 2.72)), dx = hub[0] - from[0], dy = hub[1] - from[1], L = Math.hypot(dx, dy) || 1, bow = Math.sin(Math.PI * k) * .12 * L;
          await mv(from[0] + dx * k - dy / L * bow, from[1] + dy * k + dx / L * bow);
        }
        if (f === Math.round(2.8 * FPS)) { await p.mouse.down(); }
        if (f === Math.round(2.85 * FPS)) await p.mouse.up();
      },
      meta: () => p.evaluate(id => {
        const S = nxTMS, o = {};
        for (const k of ['w:w1', 'w:w2', 'w:w4', 't:' + id]) { const n = S.nodes.get(k); if (n) o[k] = [n.x + S.x0, n.y + S.y0, n.r, n.a || 0]; }
        return o;
      }, DEMO)
    };
  } else if (TAKE === 'B') {
    // página do token: clique no DEMO-01 da lista (fora do quadro) → close na tabela de entradas → sobe pela linha dourada até o token
    await dom('[data-menu="tokens"]'); await adv(1500);
    await mv(1580, 260);
    const sel = (await p.evaluate(() => [...document.querySelectorAll('tr[data-open^="t:"]')].find(r => /DEMO-01/.test(r.textContent)).dataset.open));
    await p.evaluate(s => document.querySelector(`tr[data-open="${s}"]`).click(), sel);
    for (let k = 0; k < 40; k++) { await p.evaluate(d => __vc.advance(d), 1000 / FPS); await cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: 30, clip: {x: 0, y: 700, width: 1920, height: 550, scale: .25}}); }
    plan = {
      camK: [[0, 640, 930, 3.0], [0.5, 668, 930, 3.05], [1.55, 1012, 928, 4.1], [2.05, 1022, 926, 4.15],
        [2.95, 906, 296, 2.7], [3.45, 907, 402, 3.0, 'lin'], [3.72, 907, 430, 4.2], [4.0, 907, 434, 8.5]],
      async act() {},
      meta: () => p.evaluate(() => {
        const o = {}, c = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width / 2]; };
        for (const id of ['w1', 'w2', 'w4', 't1']) o[id] = c(`#nxgal g[data-id="${id}"] circle`);
        o.rows = [...document.querySelectorAll('tr')].filter(r => /0x5276|0xEF8C|0x5A31/.test(r.textContent)).map(r => { const q = r.getBoundingClientRect(); return [q.left, q.top, q.width, q.height]; });
        return o;
      })
    };
  } else {
    // página do token (fundo) → clique em "04 MANDY FOMO" no menu → o cartão abre
    await dom('[data-menu="tokens"]'); await adv(1500);
    await p.evaluate(() => [...document.querySelectorAll('tr[data-open^="t:"]')].find(r => /DEMO-01/.test(r.textContent)).click());
    await adv(3200);
    const fo = await ctr('#nxfob'); const st = [fo[0] + 150, fo[1] + 70]; await mv(st[0], st[1]); await adv(400);
    const tgt = [fo[0] - 30, fo[1] + 2];
    plan = {
      camK: [[0, 190, 392, 2.5], [0.3, 190, 392, 2.55], [1.05, 958, 468, 1.62], [2.3, 955, 462, 1.7], [5.0, 952, 458, 1.76]],
      async act(f, t) {
        if (t <= .2) { const k = eio(seg(t, 0, .18)); await mv(lerp(st[0], tgt[0], k), lerp(st[1], tgt[1], k)); }
        if (f === Math.round(.24 * FPS)) await p.mouse.down();
        if (f === Math.round(.29 * FPS)) await p.mouse.up();
        if (f === Math.round(.9 * FPS)) await mv(1560, 980);
      },
      meta: () => p.evaluate(() => {
        const t = [...document.querySelectorAll('#nxfo *')].filter(e => /MANDY ON FOMO/.test(e.textContent)).map(e => e.getBoundingClientRect()).filter(r => r.width > 600 && r.width < 1000).sort((a, b) => a.width * a.height - b.width * b.height)[0];
        const row = [...document.querySelectorAll('#nxfo *')].filter(e => /\$DEMO-01/.test(e.textContent)).map(e => e.getBoundingClientRect()).filter(r => r.width > 500 && r.height < 60).sort((a, b) => a.width - b.width)[0];
        return {card: t ? [t.left, t.top, t.width, t.height] : null, row: row ? [row.left, row.top, row.width, row.height] : null};
      })
    };
  }
  const meta = []; const t0 = Date.now();
  const last = MODE === 'preview' ? Math.max(...PTS.map(t => Math.round(t * FPS))) : N - 1;
  for (let f = 0; f <= last; f++) {
    const t = f / FPS;
    await plan.act(f, t);
    await p.evaluate(d => __vc.advance(d), 1000 / FPS);
    const [fx, fy, z] = cam(plan.camK, t), R = rect(fx, fy, z);
    const m = await plan.meta(); m.cam = [R.x, R.y, R.width, R.height]; m.mouse = mouse.slice(); meta.push(m);
    if (MODE === 'preview' && !PTS.some(x => Math.round(x * FPS) === f)) continue;
    const r = await cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: 94, clip: R, fromSurface: true, captureBeyondViewport: false});
    fs.writeFileSync(path.join(OUT, MODE === 'preview' ? `p_${t.toFixed(2)}.jpg` : `f_${String(f).padStart(4, '0')}.jpg`), Buffer.from(r.data, 'base64'));
    if (MODE === 'preview') { await p.screenshot({path: path.join(OUT, `full_${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 70, scale: 'css'}); }
    if (f % 30 === 0) console.log(TAKE, f, Math.round((Date.now() - t0) / 1000) + 's');
  }
  if (MODE !== 'preview') fs.writeFileSync(path.join(OUT, 'meta.json'), JSON.stringify(meta));
  else fs.writeFileSync(path.join(OUT, 'meta_preview.json'), JSON.stringify(meta));
  console.log('erros', errs.slice(0, 8)); await b.close();
})();
