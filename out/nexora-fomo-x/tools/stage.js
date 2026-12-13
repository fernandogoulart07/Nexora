'use strict';
// NEXORA x FOMO, 16 s compositor. Frame f (30 fps) -> canvas 1920x1080.
const W = 1920, H = 1080, FPS = 30, NF = 480;
const cv = document.getElementById('c'); const X = cv.getContext('2d');
const off = document.createElement('canvas'); off.width = W; off.height = H; const O = off.getContext('2d');
const F_B = 90, F_CH = 210, F_C = 326, TC = F_C / FPS;
const M = {};

// ---------- utils
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const E = {
  lin: u => u,
  o3: u => 1 - Math.pow(1 - u, 3),
  o5: u => 1 - Math.pow(1 - u, 5),
  i2: u => u * u,
  io3: u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2,
  sm: u => u * u * u * (u * (u * 6 - 15) + 10),
};
const ramp = (t, a, b, e = E.o3) => e(clamp((t - a) / (b - a)));
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const cache = new Map();
function img(src) {
  let p = cache.get(src);
  if (p) { cache.delete(src); cache.set(src, p); return p; }
  p = new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('img ' + src)); i.src = src; });
  cache.set(src, p);
  while (cache.size > 14) cache.delete(cache.keys().next().value);
  return p;
}
function txt(s, x, y, font, color, o = {}) {
  X.save(); X.font = font; X.letterSpacing = (o.ls || 0) + 'px'; X.textAlign = o.align || 'left';
  X.textBaseline = o.base || 'alphabetic'; if (o.alpha != null) X.globalAlpha *= o.alpha;
  if (o.shadow) { X.shadowColor = o.shadow; X.shadowBlur = o.sb || 18; }
  X.fillStyle = color; X.fillText(s, x, y); X.restore();
}
function tw(s, font, ls = 0) { X.save(); X.font = font; X.letterSpacing = ls + 'px'; const w = X.measureText(s).width; X.restore(); return w; }
function rr(x, y, w, h, r) { X.beginPath(); X.roundRect(x, y, w, h, r); }
function ring(x, y, r, col, lw) { X.save(); X.strokeStyle = col; X.lineWidth = lw; X.beginPath(); X.arc(x, y, Math.max(0, r), 0, 7); X.stroke(); X.restore(); }
function glow(x, y, r, rgb, a) {
  if (a <= 0) return;
  X.save(); X.globalCompositeOperation = 'lighter';
  const g = X.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
  X.fillStyle = g; X.beginPath(); X.arc(x, y, r, 0, 7); X.fill(); X.restore();
}
function goldDot(x, y, R, a = 1) {
  if (R <= 0.2) return;
  glow(x, y, R * 4.2, '255,196,84', 0.5 * a);
  X.save(); X.globalAlpha *= a;
  const g = X.createRadialGradient(x - R * .3, y - R * .3, 0, x, y, R);
  g.addColorStop(0, '#fff7e0'); g.addColorStop(.5, '#ffd37c'); g.addColorStop(1, '#eea838');
  X.fillStyle = g; X.beginPath(); X.arc(x, y, R, 0, 7); X.fill(); X.restore();
}
function ripple(x, y, t, t0) {
  const u = (t - t0) / .5; if (u < 0 || u > 1) return;
  ring(x, y, 9 + 46 * E.o3(u), `rgba(255,255,255,${.85 * (1 - u)})`, 3 * (1 - u) + 1);
  if (u < .25) glow(x, y, 34, '255,255,255', .35 * (1 - u / .25));
}
const mp = cam => { const k = W / cam[2]; return [x => (x - cam[0]) * k, y => (y - cam[1]) * k, k]; };
const fmtInt = n => Math.round(n).toLocaleString('en-US');
const C = { gold: '#f3c983', warm: '#ffc24a', amber: '#ffb83a', ink: '#eef1ff', mute: 'rgba(196,207,255,.62)', green: '#8de6a9', red: '#ff8f9c' };

// ---------- base layers
async function base(T, i) { const im = await img(`/takes/${T}/f_${String(i).padStart(4, '0')}.jpg`); X.drawImage(im, 0, 0, W, H); }
function sideShade(x0 = 1250) {
  const g = X.createLinearGradient(x0, 0, W, 0);
  g.addColorStop(0, 'rgba(3,5,15,0)'); g.addColorStop(.38, 'rgba(3,5,15,.52)'); g.addColorStop(1, 'rgba(3,5,15,.8)');
  X.fillStyle = g; X.fillRect(x0, 0, W - x0, H);
}

// ---------- Mandy (original loops, full body, right side, in the background)
async function mandy(t) {
  const pose = t < TC ? 'point' : 'idle';
  const i = Math.floor(t * 24) % 133;
  const im = await img(`/mandy/${pose}/${String(i).padStart(3, '0')}.png`);
  const s = .80, w = 732 * s, h = 1100 * s;
  const x0 = 1712 - (pose === 'point' ? 424 : 330) * s, y0 = 1068 - 1084 * s;
  // floor shadow + soft blue backlight so she reads against the UI
  glow(1712, 560, 520, '40,64,190', .16);
  X.save(); X.translate(1712, 1067); X.scale(1, .12);
  const g = X.createRadialGradient(0, 0, 0, 0, 0, 230); g.addColorStop(0, 'rgba(0,0,0,.62)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  X.fillStyle = g; X.beginPath(); X.arc(0, 0, 230, 0, 7); X.fill(); X.restore();
  X.drawImage(im, x0, y0, w, h);
}

// ---------- badge + captions
function badge() {
  const s = 'SIMULATED SCENARIO', F = '700 40px Inter', ls = 3;
  const w = tw(s, F, ls) - ls + 52, h = 66, x = 44, y = 36;
  X.save(); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 20; X.shadowOffsetY = 4;
  X.fillStyle = C.amber; rr(x, y, w, h, 12); X.fill(); X.restore();
  txt(s, x + 26, y + h / 2 + 2, F, '#170f02', { ls, base: 'middle' });
}
const CAPS = [
  [0.48, 2.84, 'Three top-ranked wallets found the same token.'],
  [3.30, 6.02, 'Nexora showed me who got in, and when.'],
  [7.40, 9.14, 'Then the market woke up.'],
  [10.88, 12.40, "I'll use Nexora to find the trades."],
  [12.66, 14.80, 'On FOMO, you can see how they turn out.'],
];
function captions(t) {
  for (const [a, b, s] of CAPS) {
    if (t < a - .1 || t > b + .16) continue;
    const al = Math.min(ramp(t, a - .1, a + .08), 1 - ramp(t, b, b + .16, E.lin));
    const F = '600 48px Inter', w = tw(s, F) + 60, h = 78, cx = 690, y = 956 + (1 - al) * 8;
    X.save(); X.globalAlpha = al;
    X.fillStyle = 'rgba(4,7,20,.80)'; rr(cx - w / 2, y, w, h, 16); X.fill();
    X.strokeStyle = 'rgba(255,255,255,.08)'; X.lineWidth = 1; X.stroke();
    X.restore();
    txt(s, cx, y + h / 2 + 2, F, '#f5f7ff', { align: 'center', base: 'middle', alpha: al });
  }
}

// ---------- ACT 1: terminal map, 3 wallets light up, linked to one token
const PUL = [1.40, 1.58, 1.76], WK = ['w:w1', 'w:w2', 'w:w4'];
function act1(t, f) {
  const m = M.A[f]; const [mx, my, k] = mp(m.cam);
  const ms = M.A[13].mouse; ripple(mx(ms[0]), my(ms[1]), t, 0.42);
  const hub = m['t:t1'];
  if (hub) {
    const hx = mx(hub[0]), hy = my(hub[1]), hr = hub[2] * k;
    WK.forEach((key, i) => {
      const w = m[key]; if (!w) return;
      const x = mx(w[0]), y = my(w[1]), r = w[2] * k, p = PUL[i];
      const a = ramp(t, p - .03, p + .16) * lerp(1, .86, ramp(t, p + .4, p + 1.0)) * w[3];
      if (a <= 0) return;
      const u = clamp((t - p - .04) / .36);
      if (u > 0) {
        const e = E.io3(u), sx = lerp(x, hx, e), sy = lerp(y, hy, e);
        X.save(); X.globalCompositeOperation = 'lighter'; X.lineCap = 'round';
        X.beginPath(); X.moveTo(x, y); X.lineTo(sx, sy);
        X.strokeStyle = `rgba(255,214,140,${.22 * a})`; X.lineWidth = Math.max(7, r * .42); X.stroke();
        X.strokeStyle = `rgba(255,198,96,${.75 * a})`; X.lineWidth = Math.max(2.5, r * .12); X.stroke();
        X.restore();
        if (u < 1) { glow(sx, sy, 26, '255,226,160', .9); goldDot(sx, sy, 4.5); }
      }
      glow(x, y, r * 3.6, '255,176,58', .45 * a);
      X.save(); X.beginPath(); X.arc(x, y, r * 1.07, 0, 7);
      X.globalCompositeOperation = 'color'; X.fillStyle = `rgba(255,180,56,${.95 * a})`; X.fill();
      X.globalCompositeOperation = 'screen'; X.fillStyle = `rgba(255,168,58,${.24 * a})`; X.fill();
      X.restore();
      ring(x, y, r * 1.4, `rgba(255,214,120,${.85 * a})`, 2);
      const v = (t - p) / .6;
      if (v >= 0 && v <= 1) ring(x, y, r * 1.4 + 92 * E.o3(v), `rgba(255,206,110,${.9 * Math.pow(1 - v, 1.6)})`, 3 * (1 - v) + 1);
    });
    PUL.forEach(p => { const v = (t - p - .40) / .55; if (v >= 0 && v <= 1) ring(hx, hy, hr * 1.25 + 64 * E.o3(v), `rgba(255,210,120,${.75 * (1 - v)})`, 2); });
    const ha = ramp(t, PUL[2] + .38, PUL[2] + .62);
    if (ha > 0) { glow(hx, hy, hr * 3.2, '255,188,70', .38 * ha); ring(hx, hy, hr * 1.34, `rgba(255,214,120,${.9 * ha})`, 2.5); }
  }
  const mh = M.A[84].mouse; ripple(mx(mh[0]), my(mh[1]), t, 2.80);
}
function title1(t) {
  const a1 = ramp(t, 1.30, 1.62), a2 = ramp(t, 2.10, 2.42), out = 1 - ramp(t, 2.86, 3.0, E.lin);
  if (a1 <= 0) return;
  const F = '700 88px "Inter Display"', x = 66, y = 214;
  X.save(); X.globalAlpha = out;
  const sh = 'rgba(0,0,10,.75)';
  txt('3 wallets.', x, y + (1 - a1) * 26, F, '#ffffff', { ls: -1, alpha: a1, shadow: sh, sb: 28 });
  const w1 = tw('3 wallets. ', F, -1);
  txt('1 token.', x + w1, y + (1 - a2) * 26, F, '#ffc95e', { ls: -1, alpha: a2, shadow: sh, sb: 28 });
  X.restore();
}

// ---------- ACT 2: token page, the 3 entries, push along the wallet line into the token
const T1 = [909, 437];
let DOT0 = [700, 560];
function act2(t, f) {
  const m = M.B[f - F_B]; const [mx, my, k] = mp(m.cam);
  const va = 1 - ramp(t, 5.0, 5.5, E.lin);
  if (va > 0) { const g = X.createLinearGradient(0, 0, 230, 0); g.addColorStop(0, `rgba(4,7,22,${.92 * va})`); g.addColorStop(1, 'rgba(4,7,22,0)'); X.fillStyle = g; X.fillRect(0, 0, 230, H); }
  m.rows.forEach((r, j) => {
    const a = ramp(t, 3.12 + j * .1, 3.44 + j * .1); if (a <= 0) return;
    const x = mx(r[0]), y = my(r[1]), w = r[2] * k, h = r[3] * k;
    X.save(); X.fillStyle = `rgba(255,190,70,${.075 * a})`; X.fillRect(x, y, w, h);
    const bh = h * .64 * E.o3(a); X.fillStyle = `rgba(255,198,82,${.95 * a})`;
    X.fillRect(x, y + h / 2 - bh / 2, Math.max(4, 1.7 * k), bh); X.restore();
  });
  const u = clamp((t - 6.55) / .45);
  if (u > 0) { const R = 38 * Math.pow(u, 1.6); goldDot(mx(T1[0]), my(T1[1]), R); glow(mx(T1[0]), my(T1[1]), 260 * u, '255,200,110', .25 * u * u); }
}

// ---------- ACT 3: illustrative chart (stage only)
const CH = { x0: 130, xs: 700, x1: 1268, yb: 632, yt: 286, pmin: -8, pmax: 44 };
const cx = u => u <= 0 ? CH.x0 + (u + 3) / 3 * (CH.xs - CH.x0) : CH.xs + u * (CH.x1 - CH.xs);
const cy = p => CH.yb - (p - CH.pmin) / (CH.pmax - CH.pmin) * (CH.yb - CH.yt);
let PTS = [], ENT = [], STARS = [], ORD = [], COM = [];
const pAt = u => {
  if (u <= PTS[0][0]) return PTS[0][1];
  const L = PTS.length; const i = clamp(Math.floor((u + 3) / 0.004), 0, L - 2);
  const a = PTS[i], b = PTS[i + 1]; return lerp(a[1], b[1], clamp((u - a[0]) / (b[0] - a[0])));
};
function buildChart() {
  const R = rng(7);
  const left = u => .55 * Math.sin(3.1 * u + .4) + .38 * Math.sin(7.3 * u + 1.2) + .22 * Math.sin(17.1 * u + .3) + .12 * Math.sin(41 * u);
  const eu = [-2.8, -2.5, -2.3];
  const avg = eu.reduce((s, u) => s + left(u), 0) / 3;
  const K = [[0.04, .3], [0.09, 3.5], [0.15, 9.5], [0.20, 7.8], [0.27, 16.5], [0.33, 25], [0.37, 21.5], [0.43, 33.5], [0.48, 38], [0.53, 30.5],
    [0.59, 23.5], [0.64, 16.5], [0.68, 14], [0.72, 17.2], [0.78, 15.4], [0.85, 20.5], [0.91, 23.8], [0.96, 21.6], [1.0, 22.5]];
  const p0 = left(0) - avg; K.unshift([0, p0]); K[1][1] += p0;
  const cr = (p0_, p1, p2, p3, u) => .5 * ((2 * p1) + (-p0_ + p2) * u + (2 * p0_ - 5 * p1 + 4 * p2 - p3) * u * u + (-p0_ + 3 * p1 - 3 * p2 + p3) * u * u * u);
  let n = 0;
  for (let i = 0; i <= 1000; i++) {
    const u = -3 + i * .004;
    let p;
    if (u <= 0) p = left(u) - avg;
    else {
      let j = 0; while (j < K.length - 2 && K[j + 1][0] < u) j++;
      const a = K[Math.max(0, j - 1)], b = K[j], c = K[j + 1], d = K[Math.min(K.length - 1, j + 2)];
      const v = (u - b[0]) / (c[0] - b[0]);
      p = cr(a[1], b[1], c[1], d[1], v);
      n = n * .55 + (R() - .5) * .9;
      p += n * Math.min(1, u / .05) * (u > .985 ? (1 - u) / .015 : 1);
    }
    PTS.push([u, p]);
  }
  PTS[PTS.length - 1][1] = 22.5;
  ENT = [{ u: -2.8, a: '0x5276', d: '−2.8D' }, { u: -2.5, a: '0xEF8C', d: '−2.5D' }, { u: -2.3, a: '0x5A31', d: '−2.3D' }].map(e => ({ ...e, p: left(e.u) - avg }));
  for (let i = 0; i < 150; i++) STARS.push([R() * W, R() * H, .5 + R() * 1.3, .12 + R() * .4]);
  // simulated independent orders (random addresses), denser during the rise, sells on the pullback
  const tt = [7.95, 8.17, 8.35, 8.49, 8.61, 8.72, 8.82, 8.91, 9.00, 9.12, 9.26, 9.40, 9.53, 9.68, 9.84, 9.99, 10.14, 10.29, 10.43];
  const sells = new Set([8.72, 9.12, 9.26, 9.40, 9.68, 10.29]);
  const hex = () => '0123456789abcdef'[Math.floor(R() * 16)];
  let clk = 9 * 3600 + 41 * 60 + 7;
  ORD = tt.map(t => {
    clk += 9 + Math.floor(R() * 70);
    const hh = String(Math.floor(clk / 3600)).padStart(2, '0'), mm = String(Math.floor(clk / 60) % 60).padStart(2, '0'), ss = String(clk % 60).padStart(2, '0');
    const amt = Math.round((90 + Math.pow(R(), 1.7) * 4200) / 10) * 10;
    return { t, side: sells.has(t) ? 'SELL' : 'BUY', addr: '0x' + hex() + hex() + hex() + hex() + '…' + hex() + hex() + hex() + hex(), size: '$' + fmtInt(amt), clock: `${hh}:${mm}:${ss}` };
  });
  COM = [
    [8.25, 'anon·4821', 'who was early on DEMO-01? checking Nexora'],
    [8.80, 'anon·0193', '3 top wallets got in before the move. noted.'],
    [9.50, 'anon·7730', 'pulled back, still above their entry'],
    [9.95, 'anon·2468', 'following to see how this one closes'],
    [10.35, 'anon·5512', 'comparing it with my own signals'],
  ];
}
const headU = t => { if (t < 7.75) return 0; const x = clamp((t - 7.75) / 2.75); return .72 * x + .28 * (x * x * (3 - 2 * x)); };

function chartScene(t) {
  // background
  X.fillStyle = '#040615'; X.fillRect(0, 0, W, H);
  glow(700, 430, 1000, '30,46,135', .40);
  glow(1680, 640, 700, '34,52,160', .22);
  for (const s of STARS) { X.fillStyle = `rgba(210,220,255,${s[3]})`; X.fillRect(s[0], s[1], s[2], s[2]); }

  // plot camera: pull back from the golden dot (match cut)
  const sc = lerp(3.2, 1, E.o3(clamp((t - 7.0) / .8)));
  const N = [cx(0), cy(pAt(0))], v = (sc - 1) / 2.2;
  const A = [lerp(N[0], DOT0[0], v), lerp(N[1], DOT0[1], v)];
  X.save(); X.setTransform(sc, 0, 0, sc, A[0] - sc * N[0], A[1] - sc * N[1]);
  const uh = headU(t);

  // zone: seen on Nexora (before the move)
  X.fillStyle = 'rgba(255,194,71,.04)'; X.fillRect(CH.x0, CH.yt - 8, CH.xs - CH.x0, CH.yb - CH.yt + 8);
  txt('SEEN ON NEXORA · 3 ENTRIES', CH.x0 + 14, CH.yt + 30, '400 26px BC', 'rgba(255,205,120,.85)', { ls: 4 });
  // grid
  for (const p of [10, 20, 30]) {
    X.fillStyle = 'rgba(150,170,255,.09)'; X.fillRect(CH.x0, cy(p), CH.x1 - CH.x0, 1);
    txt('+' + p + '%', CH.x0 - 14, cy(p) + 7, '400 21px PM', 'rgba(196,207,255,.5)', { align: 'right' });
  }
  X.fillStyle = 'rgba(150,170,255,.14)'; X.fillRect(CH.x0, CH.yb, CH.x1 - CH.x0, 1);
  for (const [u, s] of [[-3, '−3D'], [-2, '−2D'], [-1, '−1D']]) txt(s, cx(u), CH.yb + 30, '400 24px BC', 'rgba(196,207,255,.6)', { align: 'center', ls: 2 });
  txt('TIME →', CH.x1, CH.yb + 30, '400 24px BC', 'rgba(196,207,255,.6)', { align: 'right', ls: 2 });
  // avg entry
  X.save(); X.setLineDash([8, 8]); X.strokeStyle = 'rgba(255,214,140,.55)'; X.lineWidth = 1.5;
  X.beginPath(); X.moveTo(CH.x0, cy(0)); X.lineTo(CH.x1, cy(0)); X.stroke(); X.restore();
  txt('AVG ENTRY · 3 WALLETS', CH.x1, cy(0) + 30, '400 24px BC', 'rgba(255,214,140,.85)', { align: 'right', ls: 3 });
  // signal line + tag
  X.save(); X.setLineDash([4, 6]); X.strokeStyle = 'rgba(255,200,100,.65)'; X.lineWidth = 1.5;
  X.beginPath(); X.moveTo(CH.xs, CH.yt - 4); X.lineTo(CH.xs, CH.yb); X.stroke(); X.restore();
  {
    const s = 'SIGNAL ON NEXORA', F = '400 26px BC', w = tw(s, F, 3) + 26;
    X.fillStyle = 'rgba(255,194,71,.16)'; rr(CH.xs - w / 2, CH.yt - 48, w, 38, 8); X.fill();
    X.strokeStyle = 'rgba(255,200,100,.7)'; X.lineWidth = 1.2; X.stroke();
    txt(s, CH.xs + 1.5, CH.yt - 29, F, '#ffd27a', { align: 'center', base: 'middle', ls: 3 });
  }
  // path before signal
  X.save(); X.lineJoin = 'round'; X.lineCap = 'round';
  X.beginPath(); let first = true;
  for (const [u, p] of PTS) { if (u > 0) break; const x = cx(u), y = cy(p); first ? X.moveTo(x, y) : X.lineTo(x, y); first = false; }
  X.strokeStyle = 'rgba(208,216,255,.78)'; X.lineWidth = 2.6; X.stroke(); X.restore();
  // entries (staircase labels)
  ENT.forEach((e, i) => {
    const x = cx(e.u), y = cy(e.p), ly = 436 + i * 46;
    X.fillStyle = 'rgba(255,205,120,.5)'; X.fillRect(x - .75, ly + 8, 1.5, y - ly - 16);
    goldDot(x, y, 7);
    txt(e.a, x + 8, ly, '400 34px BC', '#ffd27a', { ls: 1 });
    txt('  ' + e.d, x + 8 + tw(e.a, '400 34px BC', 1), ly, '400 34px BC', '#f1f3ff', { ls: 1 });
  });
  // path after signal
  if (uh > 0) {
    const pts = PTS.filter(q => q[0] >= 0 && q[0] <= uh); pts.push([uh, pAt(uh)]);
    X.save(); X.lineJoin = 'round'; X.lineCap = 'round';
    X.beginPath(); X.moveTo(cx(0), CH.yb); pts.forEach(([u, p]) => X.lineTo(cx(u), cy(p))); X.lineTo(cx(uh), CH.yb); X.closePath();
    const g = X.createLinearGradient(0, CH.yt, 0, CH.yb); g.addColorStop(0, 'rgba(255,194,71,.20)'); g.addColorStop(1, 'rgba(255,194,71,0)');
    X.fillStyle = g; X.fill();
    X.beginPath(); pts.forEach(([u, p], i) => i ? X.lineTo(cx(u), cy(p)) : X.moveTo(cx(u), cy(p)));
    X.globalCompositeOperation = 'lighter'; X.strokeStyle = 'rgba(255,200,90,.18)'; X.lineWidth = 11; X.stroke();
    X.globalCompositeOperation = 'source-over'; X.strokeStyle = '#ffc85a'; X.lineWidth = 3.6; X.stroke();
    X.restore();
  }
  const hx = cx(uh), hy = cy(pAt(uh));
  goldDot(hx, hy, 11);
  const pv = (t - 7.0) / .6; if (pv >= 0 && pv <= 1) ring(hx, hy, 14 + 70 * E.o3(pv), `rgba(255,210,120,${.9 * (1 - pv)})`, 2.5 * (1 - pv) + .8);
  // illustrative exit
  const xa = ramp(t, 10.45, 10.7);
  if (xa > 0) {
    const ex = cx(1), ey = cy(22.5);
    ring(ex, ey, 15, `rgba(255,255,255,${.9 * xa})`, 2);
    txt('ILLUSTRATIVE', ex - 4, ey - 72 - (1 - xa) * 10, '400 22px BC', 'rgba(196,207,255,.75)', { align: 'right', ls: 3, alpha: xa });
    txt('EXIT · +22.5%', ex - 4, ey - 36 - (1 - xa) * 10, '400 34px BC', '#ffffff', { align: 'right', ls: 2, alpha: xa });
  }
  X.restore();

  // chrome
  const ca = ramp(t, 7.55, 7.95);
  if (ca > 0) {
    X.save(); X.globalAlpha = ca;
    txt('$DEMO-01', 96, 182, '400 50px BC', '#ffffff', { ls: 1 });
    txt('ILLUSTRATIVE PRICE', 96 + tw('$DEMO-01', '400 50px BC', 1) + 18, 182, '300 34px BC', 'rgba(214,222,255,.8)', { ls: 4 });
    txt('SIMULATED MARKET · NOT REAL DATA', 96, 220, '400 26px BC', C.amber, { ls: 4 });
    const pv2 = pAt(uh), s = (pv2 >= 0 ? '+' : '−') + Math.abs(pv2).toFixed(1) + '%';
    txt(s, CH.x1, 186, '400 58px PM', pv2 > .3 ? C.green : '#f1f3ff', { align: 'right' });
    txt('VS AVG ENTRY · 3 WALLETS', CH.x1, 220, '400 24px BC', C.mute, { align: 'right', ls: 3 });
    X.restore();
  }
  feeds(t, ramp(t, 7.7, 8.05));
}
function panel(x, y, w, h, title, a) {
  X.save(); X.globalAlpha = a;
  X.fillStyle = 'rgba(10,16,46,.62)'; rr(x, y, w, h, 12); X.fill();
  X.strokeStyle = 'rgba(140,160,255,.18)'; X.lineWidth = 1; X.stroke();
  X.fillStyle = 'rgba(190,205,255,.22)'; X.fillRect(x + 14, y, w - 28, 1);
  txt(title, x + 18, y + 34, '400 26px BC', '#d7defe', { ls: 4 });
  txt('SIMULATED', x + 18 + tw(title, '400 26px BC', 4) + 10, y + 34, '400 22px BC', C.amber, { ls: 3 });
  X.fillStyle = 'rgba(140,160,255,.14)'; X.fillRect(x + 14, y + 48, w - 28, 1);
  X.restore();
}
function feeds(t, a) {
  if (a <= 0) return;
  // orders
  const px = 96, py = 684, pw = 532, ph = 246;
  panel(px, py, pw, ph, 'ORDER FEED', a);
  const vis = ORD.filter(o => o.t <= t).slice(-7).reverse(), rh = 32.5, top = py + 54;
  X.save(); X.globalAlpha = a; X.beginPath(); X.rect(px, top, pw, ph - 58); X.clip();
  const off0 = vis.length ? (1 - E.o3(clamp((t - vis[0].t) / .2))) * rh : 0;
  vis.forEach((o, j) => {
    const y = top + j * rh - off0 + (j === 0 ? 0 : 0), age = t - o.t, col = o.side === 'BUY' ? C.green : C.red;
    if (j === 0) { X.fillStyle = (o.side === 'BUY' ? 'rgba(141,230,169,' : 'rgba(255,143,156,') + (.16 * (1 - clamp(age / .7))) + ')'; X.fillRect(px + 8, y + 2, pw - 16, rh - 4); }
    const by = y + rh / 2 + 1;
    txt(o.clock, px + 18, by, '400 21px PM', 'rgba(196,207,255,.55)', { base: 'middle' });
    txt(o.side, px + 146, by, '400 21px PM', col, { base: 'middle' });
    txt(o.addr, px + 214, by, '400 21px PM', '#dfe5ff', { base: 'middle' });
    txt(o.size, px + pw - 18, by, '400 21px PM', '#ffffff', { base: 'middle', align: 'right' });
  });
  X.restore();
  // community
  const qx = 654, qw = 614;
  panel(qx, py, qw, ph, 'COMMUNITY', a);
  const g = E.io3(clamp((t - 7.9) / 2.6));
  txt(fmtInt(lerp(214, 1284, g)) + ' WATCHING · ' + fmtInt(lerp(38, 312, g)) + ' FOLLOWS', qx + qw - 18, py + 34, '400 21px BC', '#cfd8ff', { align: 'right', ls: 1.5, alpha: a });
  const cv2 = COM.filter(c => c[0] <= t).slice(-4), sh = 62, ctop = py + 56;
  X.save(); X.globalAlpha = a; X.beginPath(); X.rect(qx, ctop, qw, ph - 60); X.clip();
  const last = cv2[cv2.length - 1]; const off1 = last ? (1 - E.o3(clamp((t - last[0]) / .28))) * sh : 0;
  cv2.forEach((c, j) => {
    const slot = 2 - (cv2.length - 1 - j), y = ctop + slot * sh + off1, age = t - c[0];
    const al = j === cv2.length - 1 ? clamp(age / .2) : 1;
    txt(c[1], qx + 18, y + 22, '400 19px PM', 'rgba(196,207,255,.6)', { alpha: al });
    txt(c[2], qx + 18, y + 50, '500 23px Inter', '#e9eeff', { alpha: al });
  });
  X.restore();
}

// ---------- ACT 4: Mandy on FOMO card + illustrative trade sheet + end card
const SH = { x: 599.7, y: 484.1, k0: 1.76, w: 1270, h: 470 };
function act4(t, f) {
  const m = M.C[Math.min(f - F_C, 149)]; const [mx, my, k] = mp(m.cam);
  ripple(mx(110.27), my(390), t, TC + .24);
  const a = ramp(t, 12.50, 12.95);
  if (a <= 0) return;
  const s = k / SH.k0;
  X.save(); X.setTransform(s, 0, 0, s, mx(SH.x), my(SH.y) + (1 - a) * 60 * s);
  X.save(); X.globalAlpha = clamp(a * 2.2); X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = 40; X.shadowOffsetY = 10;
  X.fillStyle = 'rgba(7,11,32,.98)'; rr(0, 0, SH.w, SH.h, 16); X.fill(); X.restore();
  X.globalAlpha = a;
  X.strokeStyle = 'rgba(255,194,71,.42)'; X.lineWidth = 1.5; rr(0, 0, SH.w, SH.h, 16); X.stroke();
  txt('TRADE LOG', 30, 40, '400 30px BC', '#ffd27a', { ls: 5 });
  txt('ILLUSTRATIVE', 30 + tw('TRADE LOG', '400 30px BC', 5) + 14, 40, '300 30px BC', 'rgba(214,222,255,.75)', { ls: 5 });
  txt('SIMULATED · NOT A REAL TRADE', SH.w - 30, 40, '400 26px BC', C.amber, { align: 'right', ls: 4 });
  X.fillStyle = 'rgba(255,194,71,.22)'; X.fillRect(20, 60, SH.w - 40, 1);
  txt('$DEMO-01', 30, 122, '400 54px BC', '#ffffff', { ls: 1 });
  txt('SIGNAL · 3 TOP WALLETS ON NEXORA', 30 + tw('$DEMO-01', '400 54px BC', 1) + 26, 120, '400 26px BC', C.mute, { ls: 3 });
  const cols = [[214, 'ENTRY', '$0.0142', '#ffffff', 12.72], [635, 'EXIT', '$0.0174', '#ffffff', 13.12], [1056, 'RESULT', '+22.5%', C.green, 13.62]];
  cols.forEach(([x, l, v, col, t0]) => {
    const b = ramp(t, t0, t0 + .32); if (b <= 0) return;
    txt(l, x, 186, '400 28px BC', C.mute, { align: 'center', ls: 4, alpha: b });
    txt(v, x, 262 + (1 - b) * 12, '400 64px PM', col, { align: 'center', alpha: b });
  });
  [[370, 478, 12.92], [791, 899, 13.40]].forEach(([x1, x2, t0]) => {
    const b = ramp(t, t0, t0 + .3); if (b <= 0) return;
    const xe = lerp(x1, x2, b), y = 240;
    X.save(); X.strokeStyle = '#ffc85a'; X.lineWidth = 3; X.lineCap = 'round';
    X.beginPath(); X.moveTo(x1, y); X.lineTo(xe, y); X.stroke();
    if (b > .6) { X.beginPath(); X.moveTo(xe - 12, y - 10); X.lineTo(xe, y); X.lineTo(xe - 12, y + 10); X.stroke(); }
    X.restore();
  });
  X.fillStyle = 'rgba(140,160,255,.14)'; X.fillRect(20, 300, SH.w - 40, 1);
  txt('Every call logged · wins and losses', 30, 340, '500 27px Inter', '#d5dcfa');
  txt('ILLUSTRATIVE · NOT FINANCIAL ADVICE', SH.w - 30, 340, '400 22px BC', C.mute, { align: 'right', ls: 3 });
  X.restore();
}
const TE = 14.50;
function endBg(t) {
  const a = ramp(t, TE, TE + .4, E.io3); if (a <= 0) return;
  O.clearRect(0, 0, W, H); O.drawImage(cv, 0, 0);
  X.save(); X.filter = `blur(${16 * a}px)`; X.drawImage(off, 0, 0); X.restore();
  X.fillStyle = `rgba(3,5,16,${.8 * a})`; X.fillRect(0, 0, W, H);
  glow(690, 520, 700, '40,60,170', .22 * a);
}
function endText(t) {
  const cx0 = 690;
  const a0 = ramp(t, TE + .05, TE + .45), a1 = ramp(t, TE + .25, TE + .65), a2 = ramp(t, TE + .5, TE + .9), a3 = ramp(t, TE + .7, TE + 1.1);
  if (a0 <= 0) return;
  txt('NEXORA', cx0 + 7, 346 + (1 - a0) * 14, '300 36px BC', '#cfd8ff', { align: 'center', ls: 14, alpha: a0 });
  txt('Research on Nexora.', cx0, 470 + (1 - a0) * 20, '600 96px "Inter Display"', '#ffffff', { align: 'center', ls: -1.5, alpha: a0 });
  txt('Results on FOMO.', cx0, 584 + (1 - a1) * 20, '600 96px "Inter Display"', '#ffc95e', { align: 'center', ls: -1.5, alpha: a1 });
  txt('Compare signals. Discuss the data. Follow the wins and the losses.', cx0, 664 + (1 - a2) * 12, '500 31px Inter', '#bcc6ee', { align: 'center', alpha: a2 });
  if (a3 > 0) {
    const s = 'MANDY ON FOMO · COMING SOON', F = '400 30px BC', w = tw(s, F, 4) + 44, y = 718 + (1 - a3) * 10;
    X.save(); X.globalAlpha = a3; X.strokeStyle = 'rgba(255,201,94,.8)'; X.lineWidth = 1.6; rr(cx0 - w / 2, y, w, 52, 26); X.stroke();
    X.fillStyle = 'rgba(255,201,94,.08)'; X.fill(); X.restore();
    txt(s, cx0 + 2, y + 27, F, '#ffd27a', { align: 'center', base: 'middle', ls: 4, alpha: a3 });
  }
}

// ---------- frame
window.init = async () => {
  for (const T of ['A', 'B', 'C']) M[T] = await (await fetch(`/takes/${T}/meta.json`)).json();
  for (const f of ['400 40px BC', '300 40px BC', '400 40px PM', '300 40px PM', '700 40px Inter', '600 40px Inter', '500 40px Inter', '600 40px "Inter Display"', '700 40px "Inter Display"']) await document.fonts.load(f);
  buildChart();
  const cam = M.B[119].cam, k = W / cam[2]; DOT0 = [(T1[0] - cam[0]) * k, (T1[1] - cam[1]) * k];
  return { DOT0, ok: document.fonts.check('400 40px BC') && document.fonts.check('400 40px PM') };
};
window.render = async f => {
  const t = f / FPS;
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.filter = 'none';
  if (f < F_B) { await base('A', f); act1(t, f); }
  else if (f < F_CH) { await base('B', f - F_B); act2(t, f); }
  else if (f < F_C) { chartScene(t); }
  else { await base('C', Math.min(f - F_C, 149)); act4(t, f); }
  sideShade(f >= F_C ? 1300 : 1250);
  endBg(t);
  await mandy(t);
  if (f < F_B) title1(t);
  endText(t);
  captions(t);
  badge();
  return true;
};
