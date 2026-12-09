// Grava a demonstração da NEXORA CABALS (português, computador) e registra o instante de cada ação,
// para a trilha (música + efeitos) ser montada depois em sincronia. Saída: OUT/page@*.webm e OUT/events.json
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2] || '/tmp/claude-0/s/105477091837/scratchpad/demo_ev';
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, locale: 'pt-BR', recordVideo: { dir: OUT, size: { width: 1440, height: 900 } } });
  const p = await ctx.newPage(); const T0 = Date.now(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  const EV = []; const ev = (k, x = {}) => EV.push(Object.assign({ t: (Date.now() - T0) / 1000, k }, x));
  let mx = 720, my = 450;
  const W = ms => p.waitForTimeout(ms);
  async function go(x, y, steps = 22) { await p.mouse.move(x, y, { steps }); mx = x; my = y; }
  async function at(sel, i = 0) { const els = await p.$$(sel); const e = els[i]; if (!e) throw new Error('sem ' + sel); await e.scrollIntoViewIfNeeded(); const bb = await e.boundingBox(); return [bb.x + bb.width / 2, bb.y + bb.height / 2]; }
  async function click(sel, i = 0, pause = 250, k = 'click', x = {}) { const [cx, cy] = await at(sel, i); await go(cx, cy); await W(pause); ev(k, Object.assign({ x: cx / 1440 }, x)); await p.mouse.click(cx, cy); }
  const cabOn = () => p.evaluate(() => document.documentElement.classList.contains('cab-on'));
  await p.goto('http://localhost:8152/index.html', { waitUntil: 'load' });
  await W(700); await p.mouse.click(1300, 860); ev('intro'); await W(1200);
  const sk = await p.$('#skip'); if (sk && await sk.isVisible()) { await sk.click(); }
  ev('site');
  await W(2200);
  if (await p.evaluate(() => document.documentElement.classList.contains('lite'))) { await p.click('#fxb').catch(() => { }); await W(600); }
  await go(700, 420, 10); await W(1200);
  // 1. menu → 03 CABALAS (HUD de carregamento, depois o módulo entra)
  await click('#nxcabb', 0, 700, 'open');
  await p.waitForFunction(() => document.documentElement.classList.contains('cab-on'), null, { timeout: 15000 }); ev('enter');
  await W(1800);
  // 2. guia
  const g = await p.$('#nxcab .cb-guide .go');
  if (g && await g.isVisible()) { ev('guide'); await W(2600); await click('#nxcab .cb-guide .go', 0, 400, 'start'); await W(900); }
  // 3. Robinhood
  await click('#nxcab .cb-chn [data-ch="hood"]', 0, 250, 'chain', { ch: 'hood' }); ev('case'); await W(2800);
  // 4. pista
  await click('#nxcab .cb-cl button', 0, 250, 'clue'); await W(2600);
  await click('#nxcab .cb-cl button', 0, 250, 'clueoff'); await W(500);
  // 5. carteira + dica
  await click('#nxcab .cb-tl .lb .row', 1, 250, 'row'); await W(2400);
  const d = await at('#nxcab .cb-tl .bd .row .d', 3).catch(() => null); if (d) { await go(d[0], d[1], 18); ev('hover'); await W(1800); }
  // 6. Base
  await click('#nxcab .cb-chn [data-ch="base"]', 0, 250, 'chain', { ch: 'base' }); ev('case'); await W(2800);
  await click('#nxcab .cb-cl button', 0, 250, 'clue'); await W(2200); await click('#nxcab .cb-cl button', 0, 250, 'clueoff'); await W(400);
  // 7. Elysium, caso com 6 tokens, setas
  await click('#nxcab .cb-chn [data-ch="ely"]', 0, 250, 'chain', { ch: 'ely' }); ev('case'); await W(1500);
  await click('#nxcab .cb-case', 2, 250, 'card'); ev('case'); await W(2600);
  const r = await p.$('#nxcab .cb-sx.r'); if (r && await r.isVisible()) { await click('#nxcab .cb-sx.r', 0, 250, 'arrow'); await W(1800); }
  // 8. veredito + nota
  await click('#nxcab .cb-tabs button', 2, 250, 'tab'); await W(900);
  await click('#nxcab .cb-vd .suspect', 0, 250, 'stamp'); await W(900);
  await click('#nxcab .cb-ta', 0, 250, 'field');
  for (const ch of 'Mesmo bloco em 6 tokens. Vigiar.') { ev('key', { c: ch }); await p.keyboard.type(ch); await W(45); }
  await W(1400);
  // 9. volta ao site
  await click('#nxcab .cb-back', 0, 500, 'back');
  await p.waitForFunction(() => !document.documentElement.classList.contains('cab-on'), null, { timeout: 15000 }); ev('exit');
  await W(2600); ev('end');
  await ctx.close(); await b.close();
  fs.writeFileSync(OUT + '/events.json', JSON.stringify(EV, null, 1));
  console.log('eventos', EV.length, 'fim', EV[EV.length - 1].t, 'errors', errs);
})();
