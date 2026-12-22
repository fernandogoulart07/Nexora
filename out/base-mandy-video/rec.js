// Grava a animação anim.html quadro a quadro (60 qps, 1920×1080). __frame(t) é função pura do tempo, então os pedaços podem ser
// gravados em paralelo e juntados sem recodificar.
// Uso: node rec.js preview en 2.1,4.9   → prev/en_<t>.png (quadros soltos para conferir)
//      node rec.js video en               → video_en.mp4 (sem som) e, com audio/mix_en.wav, NEXORA-Mandy-Base-<idioma>.mp4
//      JOBS=4 (pedaços ao mesmo tempo)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path'); const {spawn, execFileSync} = require('child_process');
const D = __dirname, [mode, lang, arg] = process.argv.slice(2), FPS = 60, DUR = 52, JOBS = +process.env.JOBS || 4;
const data = JSON.parse(fs.readFileSync(path.join(D, 'data.json'))), voice = JSON.parse(fs.readFileSync(path.join(D, `cues_${lang}.json`)));

async function open(b) {
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.join(D, 'anim.html'));
  await p.evaluate(([d, v, l]) => window.__init(d, v, l), [data, voice, lang]);
  return {p, errs};
}

async function chunk(a, z, out) {
  const b = await chromium.launch(); const {p, errs} = await open(b);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-g', '120', out], {stdio: ['pipe', 'inherit', 'inherit']});
  for (let i = a; i < z; i++) {
    await p.evaluate(t => window.__frame(t), i / FPS);
    const png = await p.screenshot({type: 'png'});
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  return errs;
}

(async () => {
  if (mode === 'preview') {
    fs.mkdirSync(path.join(D, 'prev'), {recursive: true});
    const b = await chromium.launch(); const {p, errs} = await open(b);
    for (const t of arg.split(',').map(Number)) {
      await p.evaluate(t => window.__frame(t), t);
      await p.screenshot({path: path.join(D, 'prev', `${lang}_${t.toFixed(2)}.png`)});
    }
    console.log('erros', JSON.stringify(errs)); await b.close(); return;
  }
  const N = Math.round(DUR * FPS), per = Math.ceil(N / JOBS), t0 = Date.now(), segs = [];
  for (let j = 0; j < JOBS; j++) segs.push([j * per, Math.min(N, (j + 1) * per), path.join(D, `seg_${lang}_${j}.mp4`)]);
  const errs = (await Promise.all(segs.map(([a, z, o]) => chunk(a, z, o)))).flat();
  fs.writeFileSync(path.join(D, `seg_${lang}.txt`), segs.map(s => `file '${s[2]}'`).join('\n') + '\n');
  const vid = path.join(D, `video_${lang}.mp4`);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(D, `seg_${lang}.txt`), '-c', 'copy', vid]);
  console.log('vídeo', vid, N, 'quadros', Math.round((Date.now() - t0) / 1000) + 's', 'erros', JSON.stringify(errs));
  const wav = path.join(D, 'audio', `mix_${lang}.wav`);
  if (fs.existsSync(wav)) {
    const out = path.join(D, `NEXORA-Mandy-Base-${lang}.mp4`);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out]);
    console.log('pronto', out);
  }
})().catch(e => { console.error(e); process.exit(1); });
