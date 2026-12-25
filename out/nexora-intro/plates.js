// The real site (nexorapons.app) at 1920×1080, taken apart: whole, without names, without bubbles, the empty stage, and where every bubble and panel is.   NXV_WORK=… node plates.js → $NXV_WORK/site/*
const {chromium} = require('playwright'), fs = require('fs'), O = process.env.NXV_WORK + '/site';
(async () => {
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const take = async (dsf, pre) => {
    const p = await (await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: dsf, locale: 'en-US'})).newPage();
    await p.addInitScript(() => { try { localStorage.setItem('nx_fx2', 'high'); } catch (e) {} });
    await p.goto('https://nexorapons.app/', {waitUntil: 'load'}); await p.waitForTimeout(1200);
    if (dsf === 1) await p.screenshot({path: `${O}/start.png`});
    await p.mouse.click(960, 540); await p.waitForTimeout(400); await p.evaluate(() => document.querySelector('#skip').click()); await p.waitForTimeout(6500);
    await p.evaluate(() => { const g = window.getSelection; document.querySelectorAll('.sel,.arcs').forEach(() => 0); });
    // the page stands still: no sway, no star, no TV clock between one picture and the next
    await p.evaluate(() => { window.requestAnimationFrame = () => 0; document.getAnimations().forEach(a => a.pause()); }); await p.waitForTimeout(500);
    const css = t => p.evaluate(t => { let s = document.getElementById('zz'); if (!s) { s = document.createElement('style'); s.id = 'zz'; document.head.append(s); } s.textContent = t; }, t), shot = async n => { await p.waitForTimeout(250); await p.screenshot({path: `${O}/${pre}${n}.png`}); };
    await shot('full'); if (dsf === 2) return;
    const info = await p.evaluate(() => {
      const R = e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map(v => +v.toFixed(2)); }, svg = [...document.querySelectorAll('svg')].find(s => s.querySelectorAll('.node').length > 100);
      const nodes = [...svg.querySelectorAll('.node')].map(n => { const c = [...n.querySelectorAll('circle')].sort((a, b) => b.getBoundingClientRect().width - a.getBoundingClientRect().width); return {cls: n.getAttribute('class'), t: n.textContent.slice(0, 40), cs: c.map(e => [...R(e), e.getAttribute('class'), e.getAttribute('fill'), getComputedStyle(e).fill, getComputedStyle(e).opacity])}; });
      return {nodes, svg: R(svg), html: svg.querySelector('.node').outerHTML, defs: [...svg.querySelectorAll('radialGradient')].map(g => g.outerHTML), rects: Object.fromEntries(['#hud', '#topr', '#console', '#secs', '#crt', '#plinth', '#mandy', '.ver', '#hud .logo', '#hud h1', '#hud nav', '.fig'].map(q => [q, document.querySelector(q) && R(document.querySelector(q))])), hud: [...document.querySelectorAll('#hud *')].slice(0, 60).map(e => e.tagName + '.' + e.className + ' ' + R(e) + ' ' + e.textContent.slice(0, 20)), top: [...document.querySelectorAll('#topr>*')].map(R), tv: [...document.querySelectorAll('#crt>*')].map(R), secs: [...document.querySelectorAll('#secs>*')].slice(0, 2).map(R)};
    });
    fs.writeFileSync(`${O}/info.json`, JSON.stringify(info));
    await css('svg .node text,svg .nxlb,svg g[class*=lb]{visibility:hidden!important}'); await shot('noname');
    await css('svg .node{visibility:hidden!important}svg .node *{visibility:hidden!important}'); await shot('nobub');
    await css('#app,#hud,#topr,#crt,#plinth,#mandy,.ver{visibility:hidden!important}#app *,#hud *,#topr *,#crt *,#plinth *,#mandy *,.ver *{visibility:hidden!important}'); await shot('stage');
    await css('#app,#hud,#topr,#crt,#plinth,.ver{visibility:hidden!important}#app *,#hud *,#topr *,#crt *,#plinth *,.ver *{visibility:hidden!important}'); await shot('lady');
    await p.close();
  };
  await Promise.all([take(1, ''), take(2, 'x2-')]); await b.close();
})();
