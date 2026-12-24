// The real case page, played and recorded frame by frame with a clock of its own (../scan-day-video/vclock.js), as somebody with 250,000 $NEXORA sees it.
//   node site.js OUT   (the site at http://127.0.0.1:8765)  → OUT/site/00000.jpg … (60 per second) and OUT/site.json (where the cursor is)
const {chromium} = require('playwright'), fs = require('fs'), path = require('path'), out = process.argv[2], FPS = 60, DUR = 5.2, V = [1440, 900];
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb']}), ctx = await b.newContext({viewport: {width: V[0], height: V[1]}, deviceScaleFactor: 1});
  await ctx.addInitScript(() => { window.__BASE = 1798144200000; localStorage.setItem('nx_lang', 'en'); localStorage.setItem('nx_fx2', 'high'); Object.defineProperty(self, 'nxPrOk', {get: () => () => true, set() {}}); });
  await ctx.addInitScript({path: path.join(__dirname, '../scan-day-video/vclock.js')});
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''})); await ctx.route('**/assets/vo/**', r => r.abort()); await ctx.route('**/api/**', r => r.fulfill({status: 404, body: ''})); await ctx.route(u => u.hostname !== '127.0.0.1', r => r.abort());
  const p = await ctx.newPage(), cdp = await ctx.newCDPSession(p), errs = [], cur = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/mandyfiles/012', {waitUntil: 'load'}); await p.evaluate(() => document.fonts.ready);
  const adv = async (ms, st = 50) => { for (let t = 0; t < ms; t += st) await p.evaluate(s => __vc.advance(s), st); };
  for (let i = 0; i < 80 && !(await p.$('.nxmf-brd')); i++) { await adv(200); await new Promise(r => setTimeout(r, 60)); }
  await adv(2600); await p.addStyleTag({content: '*{cursor:none!important}#cur{display:none!important}#nxmf *:focus{outline:none!important}'}); await p.evaluate(() => { for (const i of document.images) i.decoding = 'sync'; });
  fs.mkdirSync(out + '/site', {recursive: true}); const C = [.55, .75, .95, 1.15, 1.35, 1.55]; let k = 0, f = 0;
  const at = async i => p.evaluate(i => { const g = document.querySelector(`.nxmf-brd .sl[data-mfsl="${i}"] .tp`).getBoundingClientRect(); return [g.x + g.width / 2, g.y + g.height / 2]; }, i);
  const pos = []; for (let i = 0; i < 6; i++) pos.push(await at(i));
  const shot = async () => fs.writeFileSync(`${out}/site/${String(f++).padStart(5, '0')}.jpg`, Buffer.from((await cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: 93, optimizeForSpeed: true})).data, 'base64'));
  const run = async (sec, speed, each) => { const n = Math.round(sec * FPS); for (let i = 0; i < n; i++) { each && await each(i / n, i / FPS); await p.evaluate(ms => __vc.advance(ms), 1000 / FPS * speed); await shot(); } };
  await run(1.95, 1, async (_, t) => { if (k < 6 && t >= C[k] - 1e-6) { await p.evaluate(i => document.querySelector(`.nxmf-brd .sl[data-mfsl="${i}"]`).dispatchEvent(new MouseEvent('click', {bubbles: true})), k); cur.push({f, x: pos[k][0], y: pos[k][1]}); k++; } });
  for (let i = 0; i < 60 && !(await p.$('.nxmf-brd.sum')); i++) await adv(100); const m1 = f; await run(.85, 2.9);
  for (let i = 0; i < 90 && !(await p.$('.nxmf-case.open')); i++) await adv(100); const m2 = f; await run(1.05, 4.9);
  await adv(2600); const m3 = f, top = await p.evaluate(() => { const B = document.querySelector('.nxmf-body'), q = [...B.querySelectorAll('.nxmf-chp')]; return [B.scrollTop, B.scrollHeight - B.clientHeight, ...q.map(e => e.getBoundingClientRect().top - B.getBoundingClientRect().top)]; });
  await run(DUR - f / FPS, 1, async q => { const e = q < .5 ? 4 * q * q * q : 1 - Math.pow(-2 * q + 2, 3) / 2; await p.evaluate(y => { document.querySelector('.nxmf-body').scrollTo({top: y, behavior: 'instant'}); }, e * 3650); });
  fs.writeFileSync(out + '/site.json', JSON.stringify({n: f, cur, pos, m: [m1, m2, m3], top})); console.log('frames', f, 'errors', errs.slice(0, 3), m1, m2, m3, JSON.stringify(top.map(Math.round))); await b.close();
})();
