// Sondagem: abre o site com o relógio virtual, passa pela intro e mostra onde ficam o radar e os botões CARTEIRA DO DEV.
// node probe.js en  (servidor local na raiz: python3 -m http.server 8765 --bind 127.0.0.1)
const {chromium} = require('playwright'); const fs = require('fs');
const lang = process.argv[2] || 'en';
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb']});
  const ctx = await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1});
  await ctx.addInitScript(l => { try { localStorage.setItem('nx_lang', l); } catch (e) {} }, lang);
  await ctx.addInitScript({path: __dirname + '/vclock.js'});
  await ctx.route('**/api/activity', r => r.fulfill({status: 200, contentType: 'application/json', body: JSON.stringify({version: 1, events: [], convergence: [], market: {}, veto: []})}));
  await ctx.route('**/api/market**', r => r.fulfill({status: 503, body: '{}'}));
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8765/index.html?fx=high', {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  const adv = async (ms, step = 50) => { for (let t = 0; t < ms; t += step) { await p.evaluate(s => __vc.advance(s), step); } };
  await adv(1000);
  await p.mouse.click(960, 540);
  await adv(9000);
  await p.screenshot({path: __dirname + '/prev/p0.jpg', type: 'jpeg', quality: 85});
  const info = await p.evaluate(() => {
    const r = e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
    const radar = document.querySelector('[data-nx-v3-radar]');
    return {scroll: [scrollX, scrollY, document.documentElement.scrollHeight], radar: radar && r(radar),
      dv: [...document.querySelectorAll('[data-nx-v3-radar] [data-dv]')].map(e => [e.dataset.dv, e.closest('[data-open],li,article,div') && e.closest('li,article,.nx-v3-rc,div').textContent.slice(0, 30), r(e)]).slice(0, 10),
      fx: document.getElementById('fxb') && document.getElementById('fxb').textContent, cur: !!document.getElementById('cur')};
  });
  console.log(JSON.stringify(info, null, 1));
  console.log('erros', errs);
  await b.close();
})();
