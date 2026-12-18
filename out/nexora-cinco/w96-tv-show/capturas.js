const {chromium} = require('playwright');
// Capturas reais do site para as telas do estúdio (1600×900, sem o cursor do site).
// Uso: (na raiz do repositório) python3 -m http.server 8177 --bind 127.0.0.1  e depois  node capturas.js PASTA_SAIDA
const OUT = require('path').resolve(process.argv[2]) + '/';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1600, height: 900}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  const go = async () => { await p.goto('http://127.0.0.1:8177/index.html'); await p.waitForTimeout(1200); await p.mouse.click(800, 450); await p.waitForTimeout(7500); };
  await go(); await p.addStyleTag({content: '#cur,#curR,.cur{display:none!important}'});
  await p.click('#fxb').catch(() => 0);
  await p.click('#mwake'); await p.waitForTimeout(4000); await p.screenshot({path: OUT + 'home_mandy.png'});
  await p.click('#mtopen'); await p.waitForTimeout(3500); await p.screenshot({path: OUT + 'terminal.png'});
  const chips = await p.evaluate(() => [...document.querySelectorAll('#mt button, #mt .chip, [class*=chip]')].map(e => e.textContent.trim()).filter(Boolean).slice(0, 20));
  console.log('chips', chips);
  try { await p.getByText(/Bubble map/i).first().click(); await p.waitForTimeout(4500); await p.screenshot({path: OUT + 'terminal_map.png'}); } catch (e) { console.log('map', e.message.slice(0, 80)); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(600); await p.keyboard.press('Escape'); await p.waitForTimeout(1200);
  await p.click('#nxfob'); await p.waitForTimeout(5000); await p.screenshot({path: OUT + 'fomo.png'});
  await p.keyboard.press('Escape'); await p.waitForTimeout(1200);
  await p.click('#nxcabb'); await p.waitForTimeout(3500); await p.keyboard.press('Escape'); await p.waitForTimeout(2500); await p.screenshot({path: OUT + 'cabals.png'});
  await p.keyboard.press('Escape'); await p.waitForTimeout(1500);
  await p.evaluate(() => { location.hash = '#fm'; }); await p.waitForTimeout(6000); await p.screenshot({path: OUT + 'fm.png'});
  console.log('erros', errs.slice(0, 5)); await b.close();
})();
