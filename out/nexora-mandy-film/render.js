// node render.js preview t1,t2,...            → prev/f_<t>.jpg
// node render.js video out.mp4 [f0] [f1]       → quadros f0..f1-1 (padrão: todos) em H.264 sem áudio
const {chromium} = require('playwright'); const {spawn} = require('child_process');
const [mode, arg, a0, a1] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({args: ['--disable-gpu-vsync', '--force-color-profile=srgb']});
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.goto('http://localhost:8150/film.html');
  const dur = await p.evaluate(() => init());
  const shot = async t => { await p.evaluate(t => prep(t).then(() => R(t)), t); };
  if (mode === 'preview') {
    for (const t of arg.split(',').map(Number)) { await shot(t); await p.screenshot({path: `prev/f_${t.toFixed(2).replace('.', '_')}.jpg`, type: 'jpeg', quality: 88}); }
  } else {
    const N = Math.round(dur * 30), f0 = +(a0 || 0), f1 = +(a1 || N);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
      '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-tune', 'film', '-pix_fmt', 'yuv420p',
      '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', arg], {stdio: ['pipe', 'inherit', 'inherit']});
    const t0 = Date.now();
    for (let f = f0; f < f1; f++) {
      await shot(f / 30);
      const buf = await p.screenshot({type: 'png'});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 90 === 0) console.log(arg, f, '/', f1, Math.round((Date.now() - t0) / 1000) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('errors', errs.slice(0, 8)); await b.close();
})();
