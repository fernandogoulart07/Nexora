// NEXORA LIVE · grava o show.html quadro a quadro (1920×1080, 30 qps).
// O show.html usa módulos (three.js), então a página é servida por um servidor local deste script (arquivos do disco por caminho absoluto).
// Uso: node rec.js preview 7.5,16.4,30.0           → prev/f_<tempo>.jpg
//      node rec.js video parte.mp4 [de] [até]       → H.264 sem som (o mux.sh junta o audio/mix.wav)
// Variáveis: TV_THREE (three.module.js do three@0.170.0), TV_MANDY (pasta com meta.json e <pose>/NNN.png),
//            TV_LIPS (lips.json com as 4 poses), TV_SHOTS (capturas do site: home, cabals, fm, terminal, home_mandy .png)
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs'); const path = require('path'); const http = require('http');
const TL = JSON.parse(fs.readFileSync(__dirname + '/tl.json')), VIZ = JSON.parse(fs.readFileSync(__dirname + '/viz.json'));
const [mode, arg, a0, a1] = process.argv.slice(2), FPS = TL.fps, NF = TL.frames;
const need = k => { if (!process.env[k]) { console.error('falta a variável', k); process.exit(1); } return path.resolve(process.env[k]); };
const BASE = {three: need('TV_THREE'), mandy: need('TV_MANDY'), lips: need('TV_LIPS'), shots: need('TV_SHOTS'),
  alt: path.resolve(__dirname, '../../../assets/bots/alt.8afce66f.webp')};
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png',
  '.webp': 'image/webp', '.woff2': 'font/woff2', '.jpg': 'image/jpeg'};
const srv = http.createServer((q, r) => {
  const p = decodeURIComponent(new URL(q.url, 'http://x').pathname);
  fs.readFile(p, (e, b) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, {'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream'}); r.end(b); });
});
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const port = srv.address().port, U = p => `http://127.0.0.1:${port}${p}`;
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.goto(U(path.join(__dirname, 'show.html')));
  const base = Object.fromEntries(Object.entries(BASE).map(([k, v]) => [k, U(v)]));
  console.log(await p.evaluate(([tl, viz, bb]) => setup(tl, viz, bb), [TL, VIZ, base]));
  const frame = async f => { await p.evaluate(async f => { await prep(f); return R(f); }, f); };
  const shot = () => p.locator('#out').screenshot({type: 'png'});
  if (mode === 'preview') {
    fs.mkdirSync(__dirname + '/prev', {recursive: true});
    for (const s of arg.split(',').map(Number)) {
      const f = Math.round(s * FPS), t0 = Date.now(); await frame(f);
      await p.locator('#out').screenshot({path: `${__dirname}/prev/f_${s.toFixed(2).replace('.', '_')}.jpg`, type: 'jpeg', quality: 88});
      console.log(s, (Date.now() - t0) + ' ms');
    }
  } else {
    const f0 = Math.round((+a0 || 0) * FPS), f1 = a1 ? Math.min(NF, Math.round(+a1 * FPS)) : NF;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
      '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
      '-tune', 'film', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
      '-color_range', 'tv', arg], {stdio: ['pipe', 'inherit', 'inherit']});
    const t0 = Date.now();
    for (let f = f0; f < f1; f++) {
      await frame(f); const buf = await shot();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 60 === 0) console.log(path.basename(arg), f, '/', f1, Math.round((Date.now() - t0) / 1000) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('erros', errs.slice(0, 8)); await b.close(); srv.close();
})();
