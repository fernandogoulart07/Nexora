// Renderiza os quadros do storyboard: node render.js [N] [--clean] → frames/NN.jpg (com anotações), frames/00_layout.jpg
// e, com --clean, frames/NN_clean.jpg (sem anotações)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  const out = path.join(__dirname, 'frames'); fs.mkdirSync(out, {recursive: true});
  const N = +(process.argv.find(a => /^\d+$/.test(a)) || 14), CL = process.argv.includes('--clean');
  const shot = async (qs, f) => {
    await p.goto('file://' + path.join(__dirname, 'sb.html') + '?' + qs);
    await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => 0))); });
    await p.screenshot({path: path.join(out, f), type: 'jpeg', quality: 90});
  };
  await shot('s=4&layout', '00_layout.jpg');
  for (let s = 1; s <= N; s++) { const n = String(s).padStart(2, '0'); await shot('s=' + s, n + '.jpg'); if (CL) await shot('s=' + s + '&clean', n + '_clean.jpg'); }
  console.log('erros', errs); await b.close();
})();
