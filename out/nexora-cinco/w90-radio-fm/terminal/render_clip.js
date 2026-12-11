// Teste de um clipe de verdade no terminal: node render_clip.js PASTA ml mt mh cena:quadro ... → PASTA/s<cena>_<quadro>.jpg
const {chromium} = require('playwright'); const path = require('path');
const [dir, ml, mt, mh, ...jobs] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  for (const j of jobs) {
    const [s, f] = j.split(':'); const src = path.relative(__dirname, path.resolve(dir, f + '.webp'));
    await p.goto('file://' + path.join(__dirname, 'radio.html') + `?s=${s}&src=${encodeURIComponent(src)}&ml=${ml}&mt=${mt}&mh=${mh}`);
    await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => 0))); });
    await p.screenshot({path: path.resolve(dir, `s${s}_${f}.jpg`), type: 'jpeg', quality: 90});
  }
  console.log('erros', errs); await b.close();
})();
