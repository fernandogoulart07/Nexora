// The ten tokens exactly as the site shows them now → data/top.json.   node data.js
// Serves this repository's site with the live answers of nexorapons.app (GET only), opens TOP TOKENS and reads the numbered rows; the 24-hour change comes from the same live list.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path'), http = require('http'), ROOT = path.join(__dirname, '../..'), LIVE = 'https://nexorapons.app';
const T = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2', '.css': 'text/css', '.jpg': 'image/jpeg'};
const srv = http.createServer(async (q, r) => { const u = new URL(q.url, 'http://x');
  if (u.pathname.startsWith('/api/')) { try { const a = await fetch(LIVE + q.url); r.statusCode = a.status; r.setHeader('content-type', 'application/json'); return r.end(Buffer.from(await a.arrayBuffer())); } catch { r.statusCode = 503; return r.end('{}'); } }
  fs.readFile(path.join(ROOT, u.pathname === '/' ? 'index.html' : decodeURIComponent(u.pathname)), (e, b) => { if (e) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', T[path.extname(u.pathname)] || (u.pathname === '/' ? 'text/html' : 'application/octet-stream')); r.end(b); }); });
(async () => { await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch(), g = await b.newPage({viewport: {width: 1440, height: 900}}), errs = []; g.on('pageerror', e => errs.push(e.message));
  await g.addInitScript(() => localStorage.setItem('nx_lang', 'en')); await g.goto(`http://127.0.0.1:${srv.address().port}/#rejected-tokens`); await g.waitForTimeout(2500); await g.mouse.click(300, 300); await g.waitForTimeout(9000);
  await g.evaluate(() => { const x = [...document.querySelectorAll('button')].find(e => /^\W*(0?2)?\W*TOP TOKENS/i.test(e.textContent.trim()) && e.offsetParent); x && x.click(); }); await g.waitForTimeout(14000);
  const rows = await g.evaluate(() => [...document.querySelectorAll('[data-nx-v3-top] tr')].map(x => [...x.children].map(c => c.textContent.trim().replace(/\s+/g, ' '))).filter(x => /^#\d/.test(x[0])).slice(0, 10));
  const live = await g.evaluate(() => !!document.querySelector('[data-nx-live]'));
  const a = await (await fetch(LIVE + '/api/activity')).json(), by = Object.fromEntries([...a.top.list, ...a.base.list].map(x => [x.sym, x])), num = s => +s.replace(/[^0-9.]/g, '');
  const top = rows.map(r => { const s = r[0].split(' ')[1], x = by[s] || {}; return {n: +r[0].slice(1).split(' ')[0], s, net: r[1], wallets: +r[3] || 0, fdv: num(r[4]), liq: num(r[5]), vol: num(r[6]), age: r[7], chg: x.chg24 ?? null}; });
  const now = new Date(), fmt = (o) => new Intl.DateTimeFormat('en-US', {timeZone: 'America/New_York', ...o}).format(now);
  fs.writeFileSync(__dirname + '/data/top.json', JSON.stringify({iso: now.toISOString(), at: fmt({hour: 'numeric', minute: '2-digit'}) + ' ET', day: fmt({month: 'long', day: 'numeric', year: 'numeric'}), live, top}, null, 1));
  console.log(rows.map(r => r.join(' | ')).join('\n')); console.log(top, 'live', live, 'errors', errs); await b.close(); srv.close(); })();
