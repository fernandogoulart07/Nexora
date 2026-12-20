// Lê do compositor a lista de efeitos (EVENTS) e as deixas da trilha (CUES): node events.mjs work/events.json work/cues.json
import fs from 'fs'; import path from 'path'; import http from 'http'; import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve('web'), MIME = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, q.url.split('?')[0]); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const b = await chromium.launch(); const pg = await b.newPage();
await pg.goto(`http://localhost:${srv.address().port}/index.html`); await pg.evaluate(() => window.ready);
const [ev, cu] = await pg.evaluate(() => [window.EVENTS(), window.CUES ? window.CUES() : {}]);
fs.writeFileSync(process.argv[2], JSON.stringify(ev)); if (process.argv[3]) fs.writeFileSync(process.argv[3], JSON.stringify(cu));
console.log(ev.length, 'efeitos', JSON.stringify(cu)); await b.close(); srv.close();
