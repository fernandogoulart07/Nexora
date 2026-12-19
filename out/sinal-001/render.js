// Renderiza um pedaço do vídeo: node render.js K N saida.mp4  (pedaço K de N, 60 qps, quadros JPEG → ffmpeg x264)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path'); const {spawn} = require('child_process');
const K = +process.argv[2], N = +process.argv[3], OUT = process.argv[4], FPS = 60;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const MIME = {html: 'text/html', js: 'text/javascript', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2'};
  await p.route('http://nexora.local/**', r => { const f = path.join(__dirname, new URL(r.request().url()).pathname); r.fulfill({body: fs.readFileSync(f), contentType: MIME[f.split('.').pop()]}); });
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('http://nexora.local/' + (process.env.PAGE || 'page.html')); const info = await p.evaluate(() => window.ready);
  const total = Math.round(info.total * FPS), per = Math.ceil(total / N), a = K * per, z = Math.min(total, a + per);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(FPS), OUT], {stdio: ['pipe', 'inherit', 'inherit']});
  const t0 = Date.now();
  for (let i = a; i < z; i++) {
    const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, i / FPS);
    if (!ff.stdin.write(Buffer.from(d.slice(d.indexOf(',') + 1), 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if ((i - a) % 300 === 0) console.log(`chunk ${K}: ${i - a}/${z - a} frames, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  if (errs.length) console.log('ERRORS', errs.slice(0, 5));
  console.log(`chunk ${K} done: ${z - a} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  await b.close();
})();
