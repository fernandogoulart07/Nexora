// node tools/compose.js stills 0,45,...   |   node tools/compose.js video [out.mp4]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path');
const OUT = path.join(__dirname, '..', 'out'), NF = 570;
(async () => {
  const mode = process.argv[2] || 'stills';
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 })).newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('http://127.0.0.1:8194/fomo/stage.html');
  console.log('init', JSON.stringify(await p.evaluate(() => init())));
  const shot = async f => { await p.evaluate(f => render(f), f); return p.screenshot({ type: mode === 'video' ? 'png' : 'jpeg', quality: mode === 'video' ? undefined : 90 }); };
  if (mode === 'stills') {
    for (const f of process.argv[3].split(',').map(Number)) fs.writeFileSync(path.join(OUT, `still_${String(f).padStart(3, '0')}.jpg`), await shot(f));
  } else {
    const dst = process.argv[3] || path.join(OUT, 'video_noaudio.mp4');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-g', '30', dst], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let f = 0; f < NF; f++) {
      const buf = await shot(f);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 60 === 0) console.log('frame', f, ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
