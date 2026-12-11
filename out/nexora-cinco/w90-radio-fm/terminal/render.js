// Quadros de demonstração do terminal NEXORA FM: node render.js [cena] → frames/NN.jpg (1920×1080)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const out = path.join(__dirname, 'frames'); fs.mkdirSync(out, {recursive: true});
  const only = +process.argv[2] || 0;
  for (let s = 1; s <= 9; s++) {
    if (only && s !== only) continue;
    await p.goto('file://' + path.join(__dirname, 'radio.html') + '?s=' + s);
    await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => 0))); });
    await p.screenshot({path: path.join(out, String(s).padStart(2, '0') + '.jpg'), type: 'jpeg', quality: 90});
  }
  console.log('erros', errs); await b.close();
})();
