// Quadros de teste: node snap.js PASTA t1 t2 ...  (grava PASTA/t.jpg e mostra o tempo de desenho)
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const out = process.argv[2]; fs.mkdirSync(out, {recursive: true});
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() !== 'log') errs.push(m.text()); });
  const MIME = {html: 'text/html', js: 'text/javascript', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2'};
  await p.route('http://nexora.local/**', r => { const f = path.join(__dirname, new URL(r.request().url()).pathname); r.fulfill({body: fs.readFileSync(f), contentType: MIME[f.split('.').pop()] || 'application/octet-stream'}); });
  await p.goto('http://nexora.local/' + (process.env.PAGE || 'page.html'));
  const info = await p.evaluate(() => window.ready);
  console.log('total', info.total);
  for (const t of process.argv.slice(3).map(Number)) {
    const ms = await p.evaluate(t => { const a = performance.now(); render(t); return performance.now() - a; }, t);
    const data = await p.evaluate(() => document.getElementById('c').toDataURL('image/jpeg', .9));
    fs.writeFileSync(path.join(out, t.toFixed(2) + '.jpg'), Buffer.from(data.split(',')[1], 'base64'));
    console.log(t, ms.toFixed(1) + ' ms');
  }
  if (errs.length) console.log('ERRORS', errs.slice(0, 10));
  await b.close();
})();
