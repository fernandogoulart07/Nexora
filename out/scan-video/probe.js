// Sondagem: site com relógio virtual + /api/scan da rodada real (scanstub.js) + /api/activity real; mostra a caixinha da Mandy,
// manda o contrato do HRGL e abre a fila. node probe.js en  (servidor local na raiz: python3 -m http.server 8765 --bind 127.0.0.1)
const {chromium} = require('playwright'); const fs = require('fs');
const lang = process.argv[2] || 'en', D = __dirname;
const RUN = JSON.parse(fs.readFileSync(D + '/data/run.json'));
const ACT = JSON.parse(fs.readFileSync(D + '/data/activity.json'));
const VBASE = 1765400000000;
function shiftS(o, d) { if (Array.isArray(o)) return o.forEach(x => shiftS(x, d)); if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (typeof o[k] === 'number' && o[k] > 1.7e9 && o[k] < 1.9e9) o[k] += d; else shiftS(o[k], d); } }
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb']});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(([l, run]) => { try { localStorage.setItem('nx_lang', l); localStorage.removeItem('nx_scan'); } catch (e) {} window.__SCAN = {tau: 0, run}; }, [lang, RUN]);
  await ctx.addInitScript({path: D + '/vclock.js'});
  await ctx.addInitScript({path: D + '/scanstub.js'});
  const act = JSON.parse(JSON.stringify(ACT)); shiftS(act, Math.round(VBASE / 1000) + 5 - act.top.at);
  await ctx.route('**/api/**', r => r.fulfill({status: 503, body: '{}'}));
  await ctx.route('**/api/activity**', r => r.request().url().includes('dv=') ? r.fulfill({status: 404, body: '{}'}) : r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify(act)}));
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
  await ctx.route('**/assets/vo/**', r => r.abort());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/index.html?fx=high', {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  const adv = async (ms, step = 50) => { for (let t = 0; t < ms; t += step) await p.evaluate(s => __vc.advance(s), step); };
  await adv(1000); await p.mouse.click(960, 540); await adv(9000);
  const R = s => p.evaluate(s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height), getComputedStyle(e).visibility, e.offsetParent !== null]; }, s);
  console.log('min', await R('#min'), 'mform', await R('#mform'), 'mtopen', await R('#mtopen'), 'radar', await R('[data-nx-v3-radar]'), 'live', await R('.nx-v3-live'));
  await p.screenshot({path: D + '/prev/p0.jpg', type: 'jpeg', quality: 80});
  const step = process.argv[3] || 'min';
  if (step !== 'min') { await p.evaluate(() => document.querySelector('#mtopen').click()); await adv(1500); await p.screenshot({path: D + '/prev/p0b.jpg', type: 'jpeg', quality: 80}); }
  await p.evaluate(sel => { const i = document.querySelector(sel); i.focus(); i.value = '0x4e25fc4ca42f79d59c5076d5c944ef69a111f086'; i.dispatchEvent(new Event('input', {bubbles: true})); i.form.requestSubmit(); }, step === 'min' ? '#min' : '#mtin');
  await adv(2500);
  await p.screenshot({path: D + '/prev/p1.jpg', type: 'jpeg', quality: 80});
  console.log('mt-on', await p.evaluate(() => document.body.className), 'scanq', await R('[data-scanq]'), await p.evaluate(() => { const e = document.querySelector('#mtl'); return e ? e.innerText.slice(-400) : ''; }));
  await p.evaluate(() => { __SCAN.tau = 1500; document.querySelector('[data-scanq]').click(); });
  await adv(1200);
  await p.screenshot({path: D + '/prev/p2.jpg', type: 'jpeg', quality: 80});
  for (const tau of [3200, 9000, 120000, 300000]) { await p.evaluate(t => { __SCAN.tau = t; }, tau); await adv(5200); await p.screenshot({path: D + `/prev/p_tau${tau}.jpg`, type: 'jpeg', quality: 80}); console.log(tau, await p.evaluate(() => document.querySelector('#nxsc').innerText.replace(/\s+/g, ' ').slice(0, 300))); }
  console.log('erros', errs);
  await b.close();
})();
