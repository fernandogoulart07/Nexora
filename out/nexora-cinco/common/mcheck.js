// node common/mcheck.js FILME → confere se a boca da Mandy fica coberta em todos os quadros das falas em quadro
const {chromium} = require('playwright');
const film = process.argv[2];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1920, height: 1080}});
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(`http://localhost:8161/${film}/film.html`); await p.evaluate(() => init());
  const {checked, bad} = await p.evaluate(() => mouthCheck()); console.log('quadros conferidos:', checked);
  console.log('quadros com boca descoberta:', bad.length); for (const x of bad.slice(0, 30)) console.log(' ', JSON.stringify(x));
  console.log('errors', errs.slice(0, 5)); await b.close();
})();
