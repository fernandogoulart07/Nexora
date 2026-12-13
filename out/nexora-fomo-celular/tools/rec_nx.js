// grava o cartão "Mandy on FOMO" do site real (cópia local sem TRADE) num iPhone 13. node rec_nx.js [preview]
const { chromium, devices } = require('playwright'); const fs = require('fs'); const path = require('path');
const FPS = 30, OUT = path.join(__dirname, 'screen_nx'); fs.mkdirSync(OUT, { recursive: true });
const PREV = process.argv[2] === 'preview', SECS = +(process.argv[3] || 5.2);
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], viewport: { width: 390, height: 797 } });
  await ctx.addInitScript(() => { try { localStorage.setItem('nx_lang', 'en'); } catch (e) {} });
  await ctx.addInitScript({ path: path.join(__dirname, 'vclock.js') });
  await ctx.route('**/assets/vo/**', r => r.abort()); await ctx.route('**/api/**', r => r.abort());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8193/index.html?fx=high', { waitUntil: 'load' });
  const adv = async ms => { for (let k = 0; k < ms; k += 33.33) await p.evaluate(() => __vc.advance(33.33)); };
  await adv(1200);
  for (let i = 0; i < 6; i++) { if (await p.evaluate(() => { const e = document.querySelector('#skip') || document.querySelector('#cti'); e && e.click(); return !!e; })) break; await adv(500); }
  await adv(3500);
  await p.evaluate(() => { location.hash = 'fomo'; });
  await adv(100);
  const N = Math.round(SECS * FPS);
  for (let f = 0; f <= N; f++) {
    await p.evaluate(() => __vc.advance(33.33));
    if (PREV && f % 20) continue;
    await p.screenshot({ path: path.join(OUT, `f_${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 92 });
  }
  const box = await p.evaluate(() => { const o = {}; const c = document.querySelector('#nxfo'); if (c) { const r = c.getBoundingClientRect(); o.card = [r.left, r.top, r.width, r.height]; }
    const rows = [...document.querySelectorAll('#nxfo *')].filter(e => /\$AGARTHA|\$GM|\$EINU/.test(e.textContent) && e.children.length > 2).map(e => e.getBoundingClientRect()).filter(r => r.height < 80).map(r => [r.left, r.top, r.width, r.height]);
    o.rows = rows.slice(0, 6); return o; });
  console.log(JSON.stringify(box), 'errors', JSON.stringify(errs.slice(0, 5)));
  await b.close();
})();
