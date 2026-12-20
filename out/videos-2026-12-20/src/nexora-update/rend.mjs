// Render dos quadros: node rend.mjs PASTA "0-99" | "5,40,90"   (RESUME=1 pula os que já existem)
import fs from 'fs'; import path from 'path'; import http from 'http'; import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [,, OUT, SPEC] = process.argv; fs.mkdirSync(OUT, { recursive: true });
const ROOT = path.resolve('web'), MIME = { '.html': 'text/html', '.js': 'text/javascript', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p.endsWith('/') ? p + 'index.html' : p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const port = srv.address().port;
const frames = SPEC.includes('-') && !SPEC.includes(',') ? (([a, b]) => Array.from({ length: b - a + 1 }, (_, k) => a + k))(SPEC.split('-').map(Number)) : SPEC.split(',').map(Number);
const b = await chromium.launch({ args: ['--disable-web-security'] });
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on('pageerror', e => console.log('ERR', e.message)); pg.on('console', m => { if (m.type() === 'error') console.log('console', m.text()); });
await pg.goto(`http://localhost:${port}/index.html`); await pg.evaluate(() => window.ready);
const t0 = Date.now(); let n = 0;
for (const f of frames) {
  const fn = path.join(OUT, `f${String(f).padStart(4, '0')}.jpg`);
  if (process.env.RESUME && fs.existsSync(fn)) continue;
  const d = await pg.evaluate(async f => { await window.renderFrame(f); return document.getElementById('c').toDataURL('image/jpeg', .93); }, f);
  fs.writeFileSync(fn, Buffer.from(d.split(',')[1], 'base64')); n++;
}
console.log(`${n} quadros em ${((Date.now() - t0) / 1000).toFixed(1)} s`);
await b.close(); srv.close();
