const { chromium, devices } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], viewport: { width: 390, height: 797 } });
  await ctx.addInitScript(() => { try { localStorage.setItem('nx_lang', 'en'); } catch (e) {} });
  await ctx.addInitScript({ path: path.join(__dirname, 'vclock.js') });
  await ctx.route('**/assets/vo/**', r => r.abort()); await ctx.route('**/api/**', r => r.abort());
  const p = await ctx.newPage();
  await p.goto('http://127.0.0.1:8193/index.html?fx=high', { waitUntil: 'load' });
  const adv = async ms => { for (let k = 0; k < ms; k += 33.33) await p.evaluate(() => __vc.advance(33.33)); };
  await adv(1200);
  for (let i = 0; i < 6; i++) { if (await p.evaluate(() => { const e = document.querySelector('#skip') || document.querySelector('#cti'); e && e.click(); return !!e; })) break; await adv(500); }
  await adv(3500); await p.evaluate(() => { location.hash = 'fomo'; }); await adv(600);
  const o = await p.evaluate(() => [...document.querySelectorAll('#nxfo *')].filter(e => e.children.length === 0 && e.textContent.trim()).map(e => { const r = e.getBoundingClientRect(); return [e.textContent.trim().slice(0, 40), Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }));
  for (const r of o) console.log(JSON.stringify(r));
  const im = await p.evaluate(() => [...document.querySelectorAll('#nxfo img,#nxfo canvas')].map(e => { const r = e.getBoundingClientRect(); return [e.tagName, Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }));
  console.log(JSON.stringify(im));
  await b.close();
})();
