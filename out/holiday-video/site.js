// The real site, recorded frame by frame with a clock of its own (vclock.js) and real answers (stub.js).
//   node site.js look CLIP 0,1.5,3      → prev/CLIP_<t>.jpg        node site.js rec CLIP PASTA [SEG a-b]  → PASTA/CLIP/00000.jpg … (60 per second, only the parts in regs.json, at 1× or 2×)
// A clip is a list of steps {t, f} on its own seconds (clips.js); the video (anim.js) shows them inside its windows.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [mode, name, arg] = process.argv.slice(2), FPS = 60, C = require('./clips.js')[name];
if (!C) throw new Error('clip?');
const rd = f => { try { return JSON.parse(f === 'run.json' && fs.existsSync(__dirname + '/data/run.json.gz') ? require('zlib').gunzipSync(fs.readFileSync(__dirname + '/data/run.json.gz')) : fs.readFileSync(__dirname + '/data/' + f)); } catch (e) { return null; } };
(async () => {
  const b = await chromium.launch({args: ['--force-color-profile=srgb', '--disable-gpu-vsync']}), V = C.view || [1440, 900];
  const ctx = await b.newContext({viewport: {width: V[0], height: V[1]}, deviceScaleFactor: 1});
  const BASE = 1798128000000;
  await ctx.addInitScript(([B, C]) => { window.__BASE = B; try { localStorage.setItem('nx_lang', 'en'); localStorage.removeItem('nx_scan'); localStorage.setItem('nx_fx2', 'high'); if (C.prem) localStorage.setItem('nx_prem', '1'); localStorage.removeItem('nx_prem'); } catch (e) {} }, [BASE, {prem: C.prem}]);
  await ctx.addInitScript({path: __dirname + '/vclock.js'}); await ctx.addInitScript({path: __dirname + '/stub.js'});
  await ctx.addInitScript(o => Object.assign(window.__ST, o), {act: rd(C.act || 'activity.json'), market: rd('market.json'), run: C.run ? rd('run.json') : null, wal: rd('scan_wallets.json'), acc: rd('scan_passed.json'), card: rd('walv.json'), t0: BASE + 9e6, hold: C.hold || 0});
  await ctx.route('**/index.html', async r => { let h = fs.readFileSync(path.join(__dirname, '../../index.html'), 'utf8'); const k = 'self.nxDvOpenScan = nxDvOpenScan;'; if (h.split(k).length !== 2) throw new Error('hook'); r.fulfill({contentType: 'text/html', body: h.replace(k, k + 'self.__case = nxDvOpenCase;')}); });          // recording only: a way to open a case
  await ctx.route('**/_vercel/**', r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''})); await ctx.route('**/assets/vo/**', r => r.abort());
  const p = await ctx.newPage(), errs = [], cdp = await ctx.newCDPSession(p); p.on('pageerror', e => errs.push(e.message));
  const inflight = new Set(), skip = u => /\/assets\/vo\/|_vercel/.test(u); p.on('request', r => { if (!skip(r.url())) inflight.add(r); }); for (const ev of ['requestfinished', 'requestfailed']) p.on(ev, r => inflight.delete(r));
  const idle = async (n = 60) => { for (let w = 0; inflight.size && w < n; w++) await new Promise(r => setTimeout(r, 30)); };
  await p.goto('http://127.0.0.1:8765/index.html', {waitUntil: 'load'}); await p.evaluate(() => document.fonts.ready);
  const adv = async (ms, st = 50) => { for (let t = 0; t < ms; t += st) await p.evaluate(s => __vc.advance(s), st); };
  await adv(1000); await p.mouse.click(V[0] / 2, V[1] / 2); await adv(8000);
  await p.mouse.move(V[0] - 1, V[1] - 1); await p.addStyleTag({content: '*{cursor:none!important}#cur{display:none!important}' + (C.css || '')});
  const X = {p, adv, idle, ST: o => p.evaluate(o => Object.assign(window.__ST, o), o), rd, warp: ms => p.evaluate(m => __vc.warp(m), ms)};
  if (C.setup) await C.setup(X); await idle();
  await p.evaluate(o => { window.__ST.t0 = Date.now() + o; }, (C.runAt || 0) * 1000);
  await p.evaluate(() => { for (const i of document.images) i.decoding = 'sync'; });
  const steps = [...(C.steps || [])].sort((a, b) => a.t - b.t); let si = 0;
  const frame = async f => { const t = f / FPS; while (si < steps.length && steps[si].t <= t + 1e-6) { const s = steps[si++]; await s.f(X); await idle(); if (s.w) await new Promise(r => setTimeout(r, s.w)); } if (C.each) await C.each(X, t); await p.evaluate(ms => __vc.advance(ms), 1000 / FPS); if (inflight.size) await idle(); };
  const REG = require('./regs.json')[name], shot = async (q, r = [0, 0, ...V], D = 1) => Buffer.from((await cdp.send('Page.captureScreenshot', {format: 'jpeg', quality: q, optimizeForSpeed: true, clip: {x: r[0], y: r[1] + await p.evaluate(() => scrollY), width: r[2], height: r[3], scale: D}})).data, 'base64'), t0 = Date.now();
  if (mode === 'look') { const fs2 = arg.split(',').map(t => Math.round(t * FPS)); fs.mkdirSync(__dirname + '/prev', {recursive: true}); for (let f = 0; f <= Math.max(...fs2); f++) { await frame(f); if (fs2.includes(f)) fs.writeFileSync(`${__dirname}/prev/${name}_${(f / FPS).toFixed(1).replace('.', '_')}.jpg`, await shot(85)); } }
  else { const n = Math.round(C.dur * FPS), [a, z] = (process.env.SEG || `0-${n}`).split('-').map(Number); for (const r of REG) fs.mkdirSync(path.join(arg, r.n || name), {recursive: true});
    for (let f = 0; f < Math.min(z, n); f++) { await frame(f); if (f >= a) for (const r of REG) if (f >= r.a && f < r.z) fs.writeFileSync(`${arg}/${r.n || name}/${String(f).padStart(5, '0')}.jpg`, await shot(94, r.r, r.s)); if (f % 60 === 0) console.log(name, f, '/', n, Math.round((Date.now() - t0) / 1000) + 's'); } }
  if (C.info) console.log(JSON.stringify(await C.info(X)));
  console.log(name, 'tempo', Math.round((Date.now() - t0) / 1000) + 's', 'erros', errs.slice(0, 5)); await b.close();
})();
