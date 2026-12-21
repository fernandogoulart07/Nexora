// Vídeo "copie o CA" (cópia do out/scan-video/render.js). Grava o vídeo em pedaços (cada pedaço abre um navegador novo, repassa o começo sem gravar e grava a sua parte) e junta tudo
// sem recodificar. Pedaços curtos porque o navegador acumula ~3 MB por quadro gravado (só repassar não acumula).
// O site gravado é determinístico (relógio virtual + Math.random fixo): dois pedaços chegam ao mesmo estado no mesmo quadro.
// Uso: node render.js en|pt   (CH=300 quadros por pedaço, JOBS=3 ao mesmo tempo, NXV_WORK=pasta dos pedaços)
//   → video_<idioma>.mp4 (sem som) e, se audio/mix_<idioma>.wav existir, NEXORA-Copy-The-CA-<idioma>.mp4
//   Pedaço pronto (seg_<idioma>_<de>-<até>.mp4 + .ok) não é gravado de novo; apagar o .ok para regravar.
const {spawn, execFileSync} = require('child_process'); const fs = require('fs');
const lang = process.argv[2], D = __dirname, W = process.env.NXV_WORK || D, CH = +process.env.CH || 300, JOBS = +process.env.JOBS || 3;
execFileSync('node', [D + '/rec.js', 'tl', lang], {stdio: 'inherit'});
const TL = JSON.parse(fs.readFileSync(`${D}/tl_${lang}.json`));
const have = fs.readdirSync(W).map(f => f.match(new RegExp(`^seg_${lang}_(\\d+)-(\\d+)\\.mp4\\.ok$`))).filter(Boolean).map(m => [+m[1], +m[2]]);
const segs = []; let s = 0;
while (s < TL.frames) {
  const h = have.find(([a]) => a === s);
  const e = h ? h[1] : Math.min(TL.frames, (Math.floor(s / CH) + 1) * CH, ...have.filter(([a]) => a > s).map(([a]) => a));
  segs.push({s, e, out: `${W}/seg_${lang}_${s}-${e}.mp4`, done: !!h}); s = e;
}
const run = g => new Promise((res, rej) => {
  const log = fs.openSync(`${g.out}.log`, 'w');
  const c = spawn('node', [D + '/rec.js', 'video', lang, g.out], {env: {...process.env, SEG: `${g.s}-${g.e}`}, stdio: ['ignore', log, log]});
  c.on('close', code => { if (code) return rej(new Error(`pedaço ${g.s}-${g.e}: saída ${code}`)); fs.writeFileSync(`${g.out}.ok`, ''); res(); });
});
(async () => {
  const t0 = Date.now(), todo = segs.filter(g => !g.done);
  console.log(segs.length, 'pedaços,', todo.length, 'para gravar');
  let k = 0, fail = null;
  await Promise.all(Array.from({length: JOBS}, async () => {
    while (k < todo.length && !fail) { const g = todo[k++]; try { await run(g); console.log('ok', g.s, g.e, Math.round((Date.now() - t0) / 1000) + 's'); } catch (e) { fail = e; } }
  }));
  if (fail) throw fail;
  fs.writeFileSync(`${W}/segs_${lang}.txt`, segs.map(g => `file '${g.out}'`).join('\n') + '\n');
  const vid = `${W}/video_${lang}.mp4`;
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${W}/segs_${lang}.txt`, '-c', 'copy', vid]);
  const n = +execFileSync('ffprobe', ['-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', vid]).toString().trim();
  console.log('vídeo', vid, n, 'quadros de', TL.frames, Math.round((Date.now() - t0) / 1000) + 's');
  const errs = segs.map(g => (fs.readFileSync(`${g.out}.log`, 'utf8').match(/erros (.*)/) || [])[1]).filter(x => x && x !== '[]');
  if (errs.length) console.log('erros na página:', errs);
  const wav = `${D}/audio/mix_${lang}.wav`;
  if (fs.existsSync(wav)) {
    const out = `${D}/NEXORA-Copy-The-CA-${lang}.mp4`;
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
      '-ar', '48000', '-movflags', '+faststart', '-shortest', out]);
    console.log('pronto', out);
  }
})().catch(e => { console.error(e); process.exit(1); });
