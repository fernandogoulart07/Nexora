// node render_sheet.js → NEXORA-Radio-FM-storyboard.jpg (folha com todos os quadros)
const {chromium} = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 2560, height: 1200}});
  await p.goto('file://' + path.join(__dirname, 'sheet.html'));
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode().catch(() => 0))); });
  await p.screenshot({path: path.join(__dirname, 'NEXORA-Radio-FM-storyboard.jpg'), fullPage: true, type: 'jpeg', quality: 86});
  await b.close();
})();
