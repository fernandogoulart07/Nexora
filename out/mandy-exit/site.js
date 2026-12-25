// The paper of the folder and the ink of its stamp for the page. NXV_WORK=… node site.js → $NXV_WORK/exit/paper.png, ink.png (then python3 site.py)
const {chromium} = require('playwright'), path = require('path'), O = process.env.NXV_WORK + '/exit';
(async () => { const b = await chromium.launch(), one = async (part, w, h) => { const p = await b.newPage({viewport: {width: w, height: h}}); await p.goto('file://' + path.join(__dirname, 'cover.html') + '?' + part); await p.waitForTimeout(400); await p.screenshot({path: `${O}/${part}.png`, omitBackground: true}); };
  await Promise.all([one('paper', 1440, 900), one('ink', 720, 200)]); await b.close(); })();
