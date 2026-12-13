// grava fomo.family (página real) num iPhone 13, quadro a quadro, com relógio virtual. node rec_fomo.js [preview]
const { chromium, devices } = require('playwright'); const fs = require('fs'); const path = require('path');
const FPS = 30, OUT = path.join(__dirname, 'screen_fomo'); fs.mkdirSync(OUT, { recursive: true });
const PREV = process.argv[2] === 'preview';
// [t, y] keyframes (seconds of this clip, css px)
const K = [[0, 0], [1.7, 0], [2.5, 1469], [3.3, 1469], [3.9, 1847], [4.9, 1847], [5.7, 3301], [9.4, 3301]];
const ease = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
function yAt(t) { for (let i = 0; i < K.length - 1; i++) { const [a, ya] = K[i], [b, yb] = K[i + 1]; if (t <= b) return ya + (yb - ya) * ease(Math.max(0, (t - a) / (b - a))); } return K[K.length - 1][1]; }
(async () => {
  const b = await chromium.launch({ proxy: { server: process.env.HTTPS_PROXY } });
  const ctx = await b.newContext({ ...devices['iPhone 13'], viewport: { width: 390, height: 797 } });
  await ctx.addInitScript({ path: path.join(__dirname, 'vclock.js') });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('https://fomo.family/', { waitUntil: 'networkidle', timeout: 60000 });
  for (let k = 0; k < 120; k++) await p.evaluate(() => __vc.advance(33.33));
  await p.waitForTimeout(800);
  const cdp = await ctx.newCDPSession(p);
  const N = Math.round(9.4 * FPS);
  for (let f = 0; f <= N; f++) {
    const t = f / FPS;
    await p.evaluate(y => window.scrollTo(0, y), Math.round(yAt(t)));
    await p.evaluate(() => __vc.advance(33.33));
    if (PREV && f % 30) continue;
    await p.screenshot({ path: path.join(OUT, `f_${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 92 });
  }
  console.log('frames', N + 1, 'errors', JSON.stringify(errs.slice(0, 5)));
  await b.close();
})();
