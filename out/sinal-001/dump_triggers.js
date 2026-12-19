const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const MIME = {html: 'text/html', js: 'text/javascript', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2'};
  await p.route('http://nexora.local/**', r => { const f = path.join(__dirname, new URL(r.request().url()).pathname); r.fulfill({body: fs.readFileSync(f), contentType: MIME[f.split('.').pop()]}); });
  await p.goto('http://nexora.local/page.html'); const info = await p.evaluate(() => window.ready);
  fs.writeFileSync(path.join(__dirname, 'triggers.json'), JSON.stringify(info)); console.log(Object.keys(info.triggers).length, 'triggers'); await b.close();
})();
