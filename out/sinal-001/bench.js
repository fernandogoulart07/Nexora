const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const MIME = {html: 'text/html', js: 'text/javascript', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2'};
  await p.route('http://nexora.local/**', r => { const f = path.join(__dirname, new URL(r.request().url()).pathname); r.fulfill({body: fs.readFileSync(f), contentType: MIME[f.split('.').pop()]}); });
  await p.goto('http://nexora.local/page.html'); await p.evaluate(() => window.ready);
  for (const t0 of [10, 33, 45, 118]) {
    const a = Date.now(); let bytes = 0;
    for (let i = 0; i < 20; i++) { const d = await p.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, t0 + i / 60); bytes += d.length; }
    console.log(t0, ((Date.now() - a) / 20).toFixed(0) + ' ms/frame', (bytes / 20 / 1024).toFixed(0) + ' KB');
  }
  await b.close();
})();
