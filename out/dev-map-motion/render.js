// Renderiza o vídeo MAPA DO DEV quadro a quadro (anim.html num Chromium sem janela; o canvas vira JPEG e vai para o ffmpeg).
// Uso: node render.js tl pt|en                → tl_<idioma>.json (instantes para o mix.py)
//      node render.js preview pt 1.2,5.6,...  → prev/<idioma>_<t>.jpg
//      node render.js bench pt                → tempo por quadro
//      node render.js video pt [processos]    → NEXORA-Dev-Map-Motion-<idioma>.mp4 (com audio/mix_<idioma>.wav se existir)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path'); const {spawn, execFileSync} = require('child_process');
const D = __dirname, ROOT = path.resolve(D, '..', '..');
const MODE = process.argv[2], LANG = process.argv[3] || 'pt';
const CT = {'.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json'};
async function openPage(browser) {
  const ctx = await browser.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.route('http://nx.local/**', route => {
    const p = decodeURIComponent(new URL(route.request().url()).pathname);
    const f = p.startsWith('/assets/') ? path.join(ROOT, p) : path.join(D, p);
    if (!fs.existsSync(f)) return route.fulfill({status: 404, body: ''});
    route.fulfill({status: 200, contentType: CT[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f)});
  });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.error('PAGEERR', e.message));
  p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.error('CONSOLE', m.text()); });
  const MT = {}; fs.readdirSync(path.join(ROOT, 'assets/mt')).filter(f => /^b\d\d\..*\.webp$/.test(f)).forEach(f => MT[f.slice(0, 3)] = f);
  await p.addInitScript(mt => { window.MT = mt; }, MT);
  await p.goto('http://nx.local/anim.html');
  const info = await p.evaluate(l => NXA.init(l), LANG);
  return {p, info};
}
const grab = async (p, t, q = .95) => Buffer.from(await p.evaluate(([t, q]) => { NXA.frame(t); return document.getElementById('c').toDataURL('image/jpeg', q).slice(23); }, [t, q]), 'base64');

(async () => {
  if (MODE === 'tl') {
    const tl = require('./timeline.js').build(LANG); delete tl.T; delete tl.TOK;
    fs.writeFileSync(path.join(D, `tl_${LANG}.json`), JSON.stringify(tl, null, 1)); console.log('tl', LANG, tl.dur, 's', tl.nFrames, 'quadros', tl.E.length, 'eventos'); return;
  }
  const browser = await chromium.launch({args: ['--disable-gpu-vsync']});
  if (MODE === 'preview') {
    const {p, info} = await openPage(browser); console.log(JSON.stringify(info).slice(0, 400));
    fs.mkdirSync(path.join(D, 'prev'), {recursive: true});
    for (const s of process.argv[4].split(',')) { const t = +s; fs.writeFileSync(path.join(D, 'prev', `${LANG}_${t.toFixed(2)}.jpg`), await grab(p, t, .9)); }
    await browser.close(); return;
  }
  if (MODE === 'check') {
    const tl = require('./timeline.js').build(LANG), N = tl.nFrames, K = 4, per = Math.ceil(N / K); let bad = 0;
    await Promise.all([...Array(K).keys()].map(async w => {
      const {p} = await openPage(browser);
      for (let i = w * per; i < Math.min(N, (w + 1) * per); i++) {
        try { await p.evaluate(t => { NXA.frame(t); }, i / tl.fps); } catch (e) { bad++; console.log('quadro', i, (i / tl.fps).toFixed(3), String(e.message).split('\n')[0]); }
      }
    }));
    console.log('check', LANG, N, 'quadros,', bad, 'com erro'); await browser.close(); return;
  }
  if (MODE === 'bench') {
    const {p} = await openPage(browser); const t0 = Date.now(); let n = 0;
    for (let t = 0; t < 38; t += 1.7) { await grab(p, t); n++; }
    console.log('ms/quadro', ((Date.now() - t0) / n).toFixed(0)); await browser.close(); return;
  }
  if (MODE === 'video') {
    const tl = require('./timeline.js').build(LANG), N = tl.nFrames, fps = tl.fps, K = +process.argv[4] || 4;
    const per = Math.ceil(N / K), segs = [];
    const t0 = Date.now();
    await Promise.all([...Array(K).keys()].map(async w => {
      const a = w * per, b = Math.min(N, a + per); if (a >= b) return;
      const out = path.join(D, `seg_${LANG}_${w}.mp4`); segs[w] = out;
      const {p} = await openPage(browser);
      const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-',
        '-vf', 'noise=c0s=5:c0f=t+u,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-tune', 'film', '-g', '120', out], {stdio: ['pipe', 'inherit', 'inherit']});
      for (let i = a; i < b; i++) {
        const buf = await grab(p, i / fps);
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
        if ((i - a) % 120 === 0) console.log(`[${w}] ${i - a}/${b - a}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
      }
      ff.stdin.end(); await new Promise(r => ff.on('close', r));
    }));
    await browser.close();
    const list = path.join(D, `segs_${LANG}.txt`); fs.writeFileSync(list, segs.filter(Boolean).map(s => `file '${s}'`).join('\n'));
    const wav = path.join(D, 'audio', `mix_${LANG}.wav`), final = path.join(D, `NEXORA-Dev-Map-Motion-${LANG}.mp4`), vid = path.join(D, `video_${LANG}.mp4`);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', vid]);
    if (fs.existsSync(wav)) execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', final]);
    else fs.copyFileSync(vid, final);
    console.log('pronto', final, ((Date.now() - t0) / 1000).toFixed(0), 's');
  }
})();
