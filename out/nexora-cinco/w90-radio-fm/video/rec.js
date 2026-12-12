// NEXORA RADIO FM · grava o terminal animado (fm.html) quadro a quadro, 1920×1080 a 60 qps.
// A Mandy vem da camada RGBA do montar.py --rgba-seq (PASTA_MANDY/NNNNN.webp).
// Uso: node rec.js preview PASTA_MANDY 0.5,3.2,9.4      → prev/f_<tempo>.jpg
//      node rec.js video PASTA_MANDY saida.mp4 [de] [até] → H.264 sem som (o mux.sh junta o audio/mix.wav)
const {chromium} = require('playwright'); const {spawn} = require('child_process'); const fs = require('fs'); const path = require('path');
const TL = JSON.parse(fs.readFileSync(__dirname + '/tl.json')), VIZ = JSON.parse(fs.readFileSync(__dirname + '/viz.json'));
const [mode, dir, arg, a0, a1] = process.argv.slice(2), FPS = TL.fps, NF = TL.frames;
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--allow-file-access-from-files']});
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.goto('file://' + path.join(__dirname, 'fm.html'));
  await p.evaluate(() => document.fonts.ready);
  console.log(await p.evaluate(([tl, viz, d]) => setup(tl, viz, d), [TL, VIZ, 'file://' + path.resolve(dir)]));
  await p.evaluate(() => document.fonts.ready);
  if (mode === 'preview') {
    fs.mkdirSync(__dirname + '/prev', {recursive: true});
    for (const s of arg.split(',').map(Number)) {
      const f = Math.round(s * FPS), r = await p.evaluate(f => R(f), f);
      await p.screenshot({path: `${__dirname}/prev/f_${s.toFixed(2).replace('.', '_')}.jpg`, type: 'jpeg', quality: 88});
      console.log(s, JSON.stringify(r));
    }
  } else {
    const f0 = Math.round((+a0 || 0) * FPS), f1 = a1 ? Math.round(+a1 * FPS) : NF;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
      '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15',
      '-tune', 'film', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
      '-color_range', 'tv', arg], {stdio: ['pipe', 'inherit', 'inherit']});
    const t0 = Date.now();
    for (let f = f0; f < f1; f++) {
      await p.evaluate(f => R(f), f);
      const buf = await p.screenshot({type: 'png'});
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 120 === 0) console.log(path.basename(arg), f, '/', f1, Math.round((Date.now() - t0) / 1000) + 's');
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  console.log('erros', errs.slice(0, 8)); await b.close();
})();
