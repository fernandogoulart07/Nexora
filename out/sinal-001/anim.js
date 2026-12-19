// NEXORA · Signal 001 · VELOUR. Motion piece drawn on one canvas with a virtual clock: window.render(t) draws the frame at t seconds.
// Inputs (inputs.js): DATA (verified numbers), TL (scene and word times from the voice), ENV (voice level per 1/60 s).
'use strict';
const W = 1920, H = 1080, cv = document.getElementById('c'), X = cv.getContext('2d');
const D = window.DATA, TL = window.TL, ENV = window.ENV || [];
const S = {}; TL.scenes.forEach(s => (S[s.id] = s));

// ---------- helpers ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const E = {
  out: t => 1 - Math.pow(1 - t, 3), in: t => t * t * t, inOut: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  expo: t => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)), back: t => { const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
  sine: t => .5 - .5 * Math.cos(Math.PI * t),
};
const P = (t, a, d) => clamp((t - a) / d);                       // progress of a d-second move starting at a
function kf(t, keys, e = E.inOut) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) {
    const [t0, v0] = keys[i - 1], [t1, v1] = keys[i], p = e((t - t0) / (t1 - t0));
    return Array.isArray(v0) ? v0.map((v, j) => lerp(v, v1[j], p)) : lerp(v0, v1, p);
  }
  return keys[keys.length - 1][1];
}
function rng(seed) { return () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const fmt = n => Math.round(n).toLocaleString('en-US');
// time of the n-th spoken word starting with q in scene id
function wt(id, q, n = 0) {
  q = q.toLowerCase(); let k = 0;
  for (const w of S[id].words) { const c = w.w.toLowerCase().replace(/[^a-z0-9$]/g, ''); if (c.startsWith(q)) { if (k === n) return w.a; k++; } }
  console.warn('word not found', id, q); return S[id].start;
}
const voice = t => ENV[clamp(Math.floor(t * 60), 0, ENV.length - 1)] || 0;

// palette (site: bg #030409, ink #e6ebf7, cobalt #2445ff/#4f6dff/#8fa3ff, warm #ffd8ac) + warm lights + Velour rose
const C = { ink: '#e6ebf7', dim: '#8d97ad', warm: '#ffd8ac', gold: '#f6c46f', amber: '#ffae57', ember: '#ff7a3d', red: '#ff5a4e', rose: '#ebc7c9',
  cob: '#2445ff', cob2: '#4f6dff', cob3: '#8fa3ff', silver: '#c8d0e0', line: 'rgba(210,222,255,.16)' };
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };

// ---------- images ----------
const IMG = {};
function loadImg(k, src) { return new Promise(r => { const i = new Image(); i.onload = () => { IMG[k] = i; r(); }; i.onerror = () => r(); i.src = src; }); }

// ---------- sprites ----------
function sprite(size, fn) { const c = document.createElement('canvas'); c.width = c.height = size; fn(c.getContext('2d'), size); return c; }
function glowSprite(hex) {
  return sprite(256, (g, s) => { const r = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    r.addColorStop(0, rgba(hex, 1)); r.addColorStop(.18, rgba(hex, .55)); r.addColorStop(.45, rgba(hex, .16)); r.addColorStop(1, rgba(hex, 0)); g.fillStyle = r; g.fillRect(0, 0, s, s); });
}
function sphereSprite(c1, c2, c3) {
  return sprite(160, (g, s) => { const m = s / 2, R = s * .46;
    let r = g.createRadialGradient(m - R * .35, m - R * .4, R * .05, m, m, R); r.addColorStop(0, c1); r.addColorStop(.45, c2); r.addColorStop(1, c3);
    g.fillStyle = r; g.beginPath(); g.arc(m, m, R, 0, 7); g.fill();
    r = g.createRadialGradient(m - R * .38, m - R * .45, 0, m - R * .38, m - R * .45, R * .5); r.addColorStop(0, 'rgba(255,255,255,.85)'); r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r; g.beginPath(); g.arc(m, m, R, 0, 7); g.fill();
    g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 2; g.beginPath(); g.arc(m, m, R - 1, 0, 7); g.stroke(); });
}
const SP = {};
let STARS = [], DUST = [], GRAIN = [], RADAR_DOTS = [], WAL = [], HOLD = [];

function init() {
  SP.gWarm = glowSprite('#ffb35c'); SP.gGold = glowSprite('#f6c46f'); SP.gRose = glowSprite('#ebc7c9'); SP.gCob = glowSprite('#4f6dff');
  SP.gEmber = glowSprite('#ff6a2a'); SP.gWhite = glowSprite('#fff4e6'); SP.gRed = glowSprite('#ff4a3d');
  SP.sCob = sphereSprite('#c7d2ff', '#3a5cff', '#0a1450'); SP.sElite = sphereSprite('#e8f0ff', '#4f8dff', '#0b2370');
  SP.sSilver = sphereSprite('#ffffff', '#b9c2d6', '#3b4458'); SP.sWarm = sphereSprite('#fff1dc', '#e9b277', '#5a3410');
  const r = rng(11);
  for (let i = 0; i < 520; i++) STARS.push({ x: r() * W, y: r() * H, z: .2 + r() * .8, s: .4 + r() * 1.5, ph: r() * 7, w: .5 + r() * 2 });
  for (let i = 0; i < 26; i++) DUST.push({ x: r() * W, y: r() * H, s: 30 + r() * 120, vx: (r() - .5) * 14, vy: -4 - r() * 10, a: .04 + r() * .08, warm: r() < .7 });
  for (let k = 0; k < 4; k++) GRAIN.push(sprite(256, (g, s) => { const d = g.createImageData(s, s); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255 | 0; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }));
  // radar: 482 checked tokens, 39 passed, 1 is the signal
  const rr = rng(482);
  for (let i = 0; i < D.radarChecked; i++) {
    const a = rr() * Math.PI * 2, d = Math.sqrt(rr()) * .94;
    RADAR_DOTS.push({ a, d, pass: i < D.radarPassed, sig: i === 0 });
  }
  RADAR_DOTS[0].a = -0.62; RADAR_DOTS[0].d = .52;
  // galaxy wallets (28 tracked buyers, in buy order), two rings
  const n = D.wallets.length;
  D.wallets.forEach((w, i) => {
    const ring = i % 2, a = -Math.PI / 2 + (i / n) * Math.PI * 2 + ring * .11;
    WAL.push(Object.assign({}, w, { a, rx: ring ? 455 : 300, ry: ring ? 255 : 168, rad: 9 + (w.s - 50) * .5 }));
  });
  const rh = rng(126);
  D.holders.forEach((b, i) => { const a = (i / D.holders.length) * Math.PI * 2 + rh() * .04; HOLD.push({ a, j: .92 + rh() * .16, s: 1.6 + Math.log10(Math.max(10, b)) * .62, ph: rh() * 7 }); });
}

// ---------- drawing primitives ----------
function glow(sp, x, y, size, a = 1) { if (a <= 0) return; X.globalAlpha = a; X.drawImage(sp, x - size / 2, y - size / 2, size, size); X.globalAlpha = 1; }
function font(size, w = 300, fam = 'BC') { return `${w} ${size}px ${fam === 'BC' ? 'BC' : 'PM'}`; }
function txt(s, x, y, o = {}) {
  X.save();
  X.font = font(o.size || 32, o.w || (o.mono ? 300 : 300), o.mono ? 'PM' : 'BC');
  X.letterSpacing = (o.ls || 0) + 'px'; X.textAlign = o.align || 'left'; X.textBaseline = o.base || 'alphabetic';
  X.globalAlpha = o.a == null ? 1 : clamp(o.a);
  if (o.glow) { X.shadowColor = o.glow; X.shadowBlur = o.blur || 24; }
  X.fillStyle = o.color || C.ink;
  if (o.grad) { const m = X.measureText(s).width, x0 = o.align === 'center' ? x - m / 2 : o.align === 'right' ? x - m : x; const g = X.createLinearGradient(x0, y - (o.size || 32), x0 + m, y); o.grad.forEach((c, i) => g.addColorStop(i / (o.grad.length - 1), c)); X.fillStyle = g; }
  X.fillText(s, x, y);
  if (o.glow && o.twice) { X.shadowBlur = 0; X.fillText(s, x, y); }
  X.restore();
}
function measure(s, size, w = 300, mono = false, ls = 0) { X.save(); X.font = font(size, w, mono ? 'PM' : 'BC'); X.letterSpacing = ls + 'px'; const m = X.measureText(s).width; X.restore(); return m; }
function rrect(x, y, w, h, r) { X.beginPath(); X.roundRect(x, y, w, h, r); }
function panel(x, y, w, h, a = 1, o = {}) {
  if (a <= 0) return;
  X.save(); X.globalAlpha = a;
  rrect(x, y, w, h, o.r == null ? 14 : o.r); X.fillStyle = o.fill || 'rgba(8,12,28,.62)'; X.fill();
  X.strokeStyle = o.stroke || 'rgba(210,222,255,.16)'; X.lineWidth = 1.2; X.stroke();
  const g = X.createLinearGradient(x, y, x + w, y); const hc = o.hl || C.warm;
  g.addColorStop(0, rgba(hc, 0)); g.addColorStop(.5, rgba(hc, .7)); g.addColorStop(1, rgba(hc, 0));
  X.fillStyle = g; X.fillRect(x + 18, y, w - 36, 1.4);
  X.restore();
}
// decoding text: unrevealed letters cycle through glyphs
const GLY = '0123456789ABCDEF#$%&*+<>/\\';
function decode(s, p, t, seed = 1) {
  const n = s.length, k = Math.floor(p * n * 1.0001); let o = '';
  for (let i = 0; i < n; i++) { if (i < k || s[i] === ' ') o += s[i]; else if (i < k + 6) o += GLY[(Math.floor(t * 24) * 7 + i * 13 + seed) % GLY.length]; else o += ' '; }
  return o;
}
function brackets(x, y, w, h, len, a, col = C.warm, lw = 2) {
  if (a <= 0) return; X.save(); X.globalAlpha = a; X.strokeStyle = col; X.lineWidth = lw; X.beginPath();
  [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([px, py, sx, sy]) => { X.moveTo(px, py + sy * len); X.lineTo(px, py); X.lineTo(px + sx * len, py); });
  X.stroke(); X.restore();
}
function line(x1, y1, x2, y2, col, lw = 1.5, a = 1, dash) { if (a <= 0) return; X.save(); X.globalAlpha = a; X.strokeStyle = col; X.lineWidth = lw; if (dash) X.setLineDash(dash); X.beginPath(); X.moveTo(x1, y1); X.lineTo(x2, y2); X.stroke(); X.restore(); }
function icon(img, x, y, s, a = 1, r = 10) { if (!img || a <= 0) return; X.save(); X.globalAlpha = a; rrect(x, y, s, s, r); X.clip(); X.drawImage(img, x, y, s, s); X.restore(); }
function chip(x, y, label, o = {}) {
  const s = o.size || 24, pad = 16, iw = o.img ? s + 10 : (o.dot ? 20 : 0), tw = measure(label, s, 400, !!o.mono, o.ls || 2), w = pad * 2 + iw + tw, h = s + 22;
  const a = o.a == null ? 1 : o.a; if (a <= 0) return w;
  panel(x, y, w, h, a, { r: h / 2, hl: o.hl || C.warm, fill: o.fill });
  if (o.img) icon(o.img, x + pad - 4, y + (h - s - 6) / 2, s + 6, a, 7);
  if (o.dot) { X.save(); X.globalAlpha = a; X.fillStyle = o.dot; X.beginPath(); X.arc(x + pad + 5, y + h / 2, 5, 0, 7); X.fill(); X.restore(); glow(SP.gWarm, x + pad + 5, y + h / 2, 40, a * .6); }
  txt(label, x + pad + iw, y + h / 2 + s * .36, { size: s, w: 400, color: o.color || C.ink, ls: o.ls || 2, a, mono: o.mono });
  return w;
}

// ---------- background ----------
function background(t) {
  X.fillStyle = '#030409'; X.fillRect(0, 0, W, H);
  let g = X.createRadialGradient(W * .5, H * .46, 40, W * .5, H * .5, W * .72);
  g.addColorStop(0, '#0d1430'); g.addColorStop(.45, '#070b1d'); g.addColorStop(1, '#020309'); X.fillStyle = g; X.fillRect(0, 0, W, H);
  // warm key light from above, drifting
  X.globalCompositeOperation = 'lighter';
  const kx = W * (.5 + .12 * Math.sin(t * .11)), ky = -120;
  g = X.createRadialGradient(kx, ky, 10, kx, ky, 900); g.addColorStop(0, 'rgba(255,170,90,.20)'); g.addColorStop(.5, 'rgba(255,140,70,.06)'); g.addColorStop(1, 'rgba(255,140,70,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  // cobalt floor bounce
  g = X.createRadialGradient(W * .5, H * 1.15, 10, W * .5, H * 1.15, 900); g.addColorStop(0, 'rgba(60,90,255,.16)'); g.addColorStop(1, 'rgba(60,90,255,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  // stars
  for (const s of STARS) {
    const x = ((s.x - t * 6 * s.z) % W + W) % W, y = s.y + Math.sin(t * .2 + s.ph) * 3 * s.z;
    const a = (.25 + .55 * (.5 + .5 * Math.sin(t * s.w + s.ph))) * s.z;
    X.fillStyle = `rgba(230,235,255,${a.toFixed(3)})`; X.fillRect(x, y, s.s, s.s);
  }
  // perspective grid floor (PALCO stage)
  X.globalCompositeOperation = 'source-over';
  X.save(); X.globalAlpha = .07; X.strokeStyle = '#8fa3ff'; X.lineWidth = 1;
  const vy = H * .64, vx = W / 2;
  X.beginPath();
  for (let i = -14; i <= 14; i++) { X.moveTo(vx + i * 22, vy); X.lineTo(vx + i * 260, H + 40); }
  for (let k = 0; k < 9; k++) { const z = ((k + (t * .35) % 1) / 9); const y = vy + (H + 40 - vy) * z * z; X.moveTo(0, y); X.lineTo(W, y); }
  X.stroke(); X.restore();
  // bokeh dust
  X.globalCompositeOperation = 'lighter';
  for (const d of DUST) {
    const x = ((d.x + d.vx * t) % (W + 200) + W + 200) % (W + 200) - 100, y = ((d.y + d.vy * t) % (H + 200) + H + 200) % (H + 200) - 100;
    glow(d.warm ? SP.gWarm : SP.gCob, x, y, d.s, d.a);
  }
  X.globalCompositeOperation = 'source-over';
}
function finish(t) {
  // vignette + grain + letterbox lines
  let g = X.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, W * .75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.72)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  X.save(); X.globalAlpha = .045; X.globalCompositeOperation = 'overlay';
  const gs = GRAIN[Math.floor(t * 24) % 4], ox = (Math.floor(t * 24) * 97) % 256, oy = (Math.floor(t * 24) * 53) % 256;
  X.translate(-ox, -oy); X.fillStyle = X.createPattern(gs, 'repeat'); X.fillRect(0, 0, W + 256, H + 256); X.restore();
}

// ---------- HUD + captions ----------
function hud(t) {
  const a = P(t, 2.2, 1) * (1 - P(t, TL.total - 2.2, 1.2));
  if (a <= 0) return;
  brackets(40, 36, W - 80, H - 72, 36, a * .55, C.warm, 1.6);
  txt('NEXORA  //  SIGNAL 001', 74, 82, { mono: true, size: 17, color: C.warm, ls: 3, a });
  txt('ROBINHOOD CHAIN  ·  19 DEC 2026', W - 74, 82, { mono: true, size: 17, color: C.dim, ls: 3, a, align: 'right' });
  txt('NOT FINANCIAL ADVICE  ·  NOT A BUY RECOMMENDATION  ·  DYOR', 74, H - 62, { mono: true, size: 15, color: C.dim, ls: 2, a: a * .9 });
  const blink = Math.floor(t * 2) % 2 ? 1 : .35, sec = Math.floor(t), fr = Math.floor((t % 1) * 60);
  X.save(); X.globalAlpha = a * blink; X.fillStyle = C.red; X.beginPath(); X.arc(W - 250, H - 68, 6, 0, 7); X.fill(); X.restore();
  txt(`LIVE  ${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}:${String(fr).padStart(2, '0')}`, W - 74, H - 62, { mono: true, size: 15, color: C.dim, ls: 2, a, align: 'right' });
}
const CAP = [];
function buildCaptions() {
  if (window.CAP_PT) { CAP.push(...window.CAP_PT); }  // versão com legenda em português (page_pt.html)
  else for (const s of TL.scenes) {
    let cur = [];
    s.words.forEach((w, i) => {
      cur.push(w);
      const end = /[.?!:;]$/.test(w.w) || (/,$/.test(w.w) && cur.length >= 4) || cur.length >= 9 || i === s.words.length - 1;
      if (end) { CAP.push({ words: cur, a: cur[0].a, b: cur[cur.length - 1].b }); cur = []; }
    });
  }
  CAP.forEach((c, i) => { const n = CAP[i + 1]; c.until = n && n.a - c.b < 1.2 ? n.a : c.b + .45; });
}
function captions(t) {
  const c = CAP.find(c => t >= c.a - .12 && t < c.until); if (!c) return;
  const a = P(t, c.a - .12, .15) * (1 - P(t, c.until - .12, .12)), y = H - 118, parts = c.words.map(w => w.w);
  let size = 40, widths = parts.map(p => measure(p, size, 400, false, 1)), sp = 12, total = widths.reduce((s, w) => s + w, 0) + sp * (parts.length - 1);
  if (total > 1560) { const k = 1560 / total; size *= k; sp *= k; widths = widths.map(w => w * k); total = 1560; }
  X.save(); X.globalAlpha = a * .7; X.translate(W / 2, y - 13); X.scale(total / 2 + 150, 54); const g = X.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, 'rgba(2,3,9,.85)'); g.addColorStop(.6, 'rgba(2,3,9,.55)'); g.addColorStop(1, 'rgba(2,3,9,0)');
  X.fillStyle = g; X.fillRect(-1, -1, 2, 2); X.restore();
  let x = W / 2 - total / 2;
  c.words.forEach((w, i) => {
    const said = t >= w.a, now = t >= w.a && t < w.b + .05;
    txt(w.w, x, y, { size, w: 400, ls: 1, a: a * (said ? 1 : .42), color: now ? C.gold : (said ? C.ink : C.dim), glow: now ? 'rgba(255,190,110,.7)' : null, blur: 14 });
    x += widths[i] + sp;
  });
}

// ---------- token orb (persists across scenes) ----------
function orb(x, y, r, a, t, o = {}) {
  if (a <= 0 || r <= 1) return;
  X.save(); X.globalCompositeOperation = 'lighter';
  glow(SP.gWarm, x, y, r * 7.5, a * .55); glow(SP.gRose, x, y, r * 4.2, a * .5);
  X.restore();
  // orbit rings
  X.save(); X.globalAlpha = a; X.translate(x, y);
  for (let k = 0; k < 3; k++) {
    X.save(); X.rotate(t * (k % 2 ? -.35 : .25) + k * 1.1); X.scale(1, .32 + k * .06);
    X.strokeStyle = k === 1 ? rgba(C.rose, .55) : rgba(C.gold, .45); X.lineWidth = 1.4;
    X.setLineDash(k === 2 ? [3, 10] : []); X.beginPath(); X.arc(0, 0, r * (1.45 + k * .28), 0, 7); X.stroke();
    X.fillStyle = C.warm; X.beginPath(); X.arc(r * (1.45 + k * .28), 0, 3.2, 0, 7); X.fill();
    X.restore();
  }
  // logo disc
  X.save(); X.beginPath(); X.arc(0, 0, r, 0, 7); X.clip();
  if (IMG.velour) X.drawImage(IMG.velour, -r * 1.12, -r * 1.12, r * 2.24, r * 2.24);
  let g = X.createRadialGradient(-r * .4, -r * .5, r * .05, 0, 0, r); g.addColorStop(0, 'rgba(255,235,220,.28)'); g.addColorStop(.5, 'rgba(255,200,170,0)'); g.addColorStop(1, 'rgba(0,0,0,.45)');
  X.fillStyle = g; X.fillRect(-r, -r, 2 * r, 2 * r);
  X.restore();
  X.strokeStyle = rgba(C.gold, .9); X.lineWidth = 2.4; X.beginPath(); X.arc(0, 0, r, 0, 7); X.stroke();
  X.strokeStyle = rgba(C.warm, .25); X.lineWidth = 1; X.beginPath(); X.arc(0, 0, r + 9, 0, 7); X.stroke();
  // rotating ticks
  X.rotate(t * .4); X.strokeStyle = rgba(C.warm, .6); X.lineWidth = 2;
  for (let i = 0; i < 4; i++) { X.rotate(Math.PI / 2); X.beginPath(); X.arc(0, 0, r + 20, -.25, .25); X.stroke(); }
  X.restore();
  if (o.pulse) { const p = (t * .8) % 1; X.save(); X.globalAlpha = a * (1 - p) * .6; X.strokeStyle = C.gold; X.lineWidth = 2; X.beginPath(); X.arc(x, y, r * (1 + p * 1.2), 0, 7); X.stroke(); X.restore(); }
}

// ---------- Mandy portrait ----------
function mandy(img, x, y, r, a, t, label, sub, crop = [600, 200, 240]) {
  if (a <= 0 || !img) return;
  const v = voice(t);
  X.save(); X.globalCompositeOperation = 'lighter'; glow(SP.gCob, x, y, r * 4, a * (.35 + v * .4)); X.restore();
  X.save(); X.globalAlpha = a; X.beginPath(); X.arc(x, y, r, 0, 7); X.clip();
  const g = X.createRadialGradient(x, y - r * .3, 0, x, y, r); g.addColorStop(0, '#1b2a6b'); g.addColorStop(1, '#070b1d'); X.fillStyle = g; X.fillRect(x - r, y - r, 2 * r, 2 * r);
  const [cx, cy, cr] = crop, s = r / cr; X.drawImage(img, x - cx * s, y - cy * s, img.width * s, img.height * s);
  X.restore();
  X.save(); X.globalAlpha = a; X.strokeStyle = C.cob3; X.lineWidth = 2.5; X.beginPath(); X.arc(x, y, r, 0, 7); X.stroke();
  X.strokeStyle = rgba(C.gold, .5 + v * .5); X.lineWidth = 2 + v * 5; X.beginPath(); X.arc(x, y, r + 8 + v * 10, 0, 7); X.stroke();
  X.translate(x, y); X.rotate(t * .7); X.strokeStyle = rgba(C.cob3, .7); X.lineWidth = 2;
  for (let i = 0; i < 3; i++) { X.rotate(Math.PI * 2 / 3); X.beginPath(); X.arc(0, 0, r + 22, 0, .5); X.stroke(); }
  X.restore();
  if (label) txt(label, x + r + 34, y - 6, { size: 30, w: 400, ls: 6, color: C.ink, a });
  if (sub) txt(sub, x + r + 34, y + 26, { mono: true, size: 16, ls: 2, color: C.gold, a });
  // voice bars
  if (!label) return;
  X.save(); X.globalAlpha = a; X.fillStyle = C.gold;
  for (let i = 0; i < 12; i++) { const h = 4 + 26 * voice(t - i * .03) * (.6 + .4 * Math.sin(i * 1.7 + t * 9)); X.fillRect(x + r + 34 + i * 9, y + 50 - h / 2, 5, h); }
  X.restore();
}

// ---------- scenes ----------
function sceneAlpha(t, a, b, fi = .6, fo = .6) { return P(t, a, fi) * (1 - P(t, b - fo, fo)); }
let T = {};
function triggers() {
  T = {
    firstSignal: wt('s1', 'first'), climbed: wt('s1', 'climbed'), numberOne: wt('s1', 'number'),
    velour: S.s2.start, pons: wt('s2', 'pons'), robinhood: wt('s2', 'robinhood'), topSpot: wt('s2', 'top'), interesting: wt('s2', 'interesting'),
    tracks: wt('s3', 'twenty'), first5: wt('s3', 'twentyone'), profit: wt('s3', 'most'), five6: wt('s3', 'five', 1), hold126: wt('s3', 'right'),
    burn: S.s4.start, fifty: wt('s4', 'fifty'), dead: wt('s4', 'dead'), zeroX: wt('s4', 'zero'), pct: wt('s4', 'five'), gone: wt('s4', 'gone'),
    devBought: wt('s4', 'developer'), burned: wt('s4', 'burned'), never: wt('s4', 'never'),
    how: S.s5.start, market: wt('s5', 'uncensored'), chat: wt('s5', 'browser'), api: wt('s5', 'api'), mcp: wt('s5', 'mcp'), mac: wt('s5', 'tool'),
    holders: wt('s5', 'holders'), staking: wt('s5', 'staking'), half: wt('s5', 'half'), ten: wt('s5', 'ten'),
    billion: S.s6.start, launched: wt('s6', 'launched'), presale: wt('s6', 'presale'), liq: wt('s6', 'eleven'), mcap: wt('s6', 'market'),
    thesis: S.s7.start, product: wt('s7', 'product'), utility: wt('s7', 'utility'), fair: wt('s7', 'fair'), bag: wt('s7', 'dev'),
    risks: wt('s7', 'risks'), tiny: wt('s7', 'tiny'), thin: wt('s7', 'liquidity'), early: wt('s7', 'early'), zero: wt('s7', 'zero'),
    clear: S.s8.start, notBuy: wt('s8', 'not'), nfa: wt('s8', 'not', 1), dyor: wt('s8', 'do'), goal: wt('s8', 'real'),
    own: wt('s8', 'own'), trade: wt('s8', 'trade'), fees: wt('s8', 'generated'), gain: wt('s8', 'gain'), loss: wt('s8', 'loss'), profits: wt('s8', 'profits'),
    buyback: wt('s8', 'buy', 1), locking: wt('s8', 'locking'), community: wt('s8', 'community'),
    outro: S.s9.start,
  };
}

// INTRO + S1: logo decode, then the radar finds the signal
const RC = { x: W * .64, y: H * .5, R: 330 };
function sigPos() { const d = RADAR_DOTS[0]; return [RC.x + Math.cos(d.a) * d.d * RC.R, RC.y + Math.sin(d.a) * d.d * RC.R]; }
function intro(t) {
  const end = S.s1.start + .3; if (t > end + .1) return;
  const a = 1 - P(t, end - .7, .7);
  // light streak
  const sp = E.expo(P(t, .1, 1.1));
  X.save(); X.globalCompositeOperation = 'lighter';
  const g = X.createLinearGradient(0, H / 2, W, H / 2); g.addColorStop(0, 'rgba(255,170,90,0)'); g.addColorStop(.5, `rgba(255,214,170,${.85 * a})`); g.addColorStop(1, 'rgba(255,170,90,0)');
  X.fillStyle = g; const hw = W * .5 * sp; X.fillRect(W / 2 - hw, H / 2 - 1.5, hw * 2, 3);
  glow(SP.gWarm, W / 2, H / 2, 900 * sp, .55 * a * (1 - P(t, .9, 1.4) * .6)); glow(SP.gWhite, W / 2, H / 2, 260 * sp, .7 * a * (1 - P(t, .5, 1)));
  X.restore();
  const p = P(t, .55, 1.1);
  if (p > 0) {
    const s = decode('NEXORA', E.out(p), t, 3);
    txt(s, W / 2, H / 2 - 18, { size: 150, w: 300, ls: 40, align: 'center', a: a * E.out(P(t, .45, .4)), grad: ['#ffffff', '#ffd8ac', '#c8d0e0'], glow: 'rgba(255,190,120,.55)', blur: 40, twice: true });
    txt(decode('AI WALLET INTELLIGENCE  ·  SIGNAL 001', E.out(P(t, 1.0, .9)), t, 9), W / 2, H / 2 + 52, { mono: true, size: 20, ls: 6, align: 'center', color: C.warm, a: a * P(t, 1, .3) });
  }
}
function scene1(t) {
  const a = sceneAlpha(t, S.s1.start - .5, S.s2.start + .1, .9, .5); if (a <= 0) return;
  const s0 = S.s1.start, u = t - s0;
  const reveal = E.out(P(t, s0 - .4, 1.4));
  // radar
  X.save(); X.globalAlpha = a * reveal; X.translate(RC.x, RC.y);
  X.strokeStyle = 'rgba(160,180,255,.18)'; X.lineWidth = 1;
  for (let k = 1; k <= 4; k++) { X.beginPath(); X.arc(0, 0, RC.R * k / 4 * reveal, 0, 7); X.stroke(); }
  X.beginPath(); X.moveTo(-RC.R, 0); X.lineTo(RC.R, 0); X.moveTo(0, -RC.R); X.lineTo(0, RC.R); X.stroke();
  for (let i = 0; i < 72; i++) { const an = i / 72 * Math.PI * 2, l = i % 6 ? 6 : 14; X.beginPath(); X.moveTo(Math.cos(an) * (RC.R + 6), Math.sin(an) * (RC.R + 6)); X.lineTo(Math.cos(an) * (RC.R + 6 + l), Math.sin(an) * (RC.R + 6 + l)); X.stroke(); }
  const sweep = (u * 1.15) % (Math.PI * 2) - Math.PI / 2;
  const cg = X.createConicGradient(sweep - 1.1, 0, 0); cg.addColorStop(0, 'rgba(255,174,87,0)'); cg.addColorStop(.17, 'rgba(255,174,87,.28)'); cg.addColorStop(.175, 'rgba(255,214,170,.8)'); cg.addColorStop(.18, 'rgba(255,174,87,0)');
  X.fillStyle = cg; X.beginPath(); X.arc(0, 0, RC.R, 0, 7); X.fill();
  X.restore();
  // dots
  const lockT = T.climbed - .2, passT = s0 + 4.4;
  for (const d of RADAR_DOTS) {
    const x = RC.x + Math.cos(d.a) * d.d * RC.R, y = RC.y + Math.sin(d.a) * d.d * RC.R;
    let da = ((sweep - d.a) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2); const hit = Math.max(0, 1 - da / 1.6);
    const on = P(t, s0 - .3 + d.d * 1.4, .4) * a;
    if (d.sig) continue;
    if (d.pass && t > passT) { glow(SP.gGold, x, y, 22 + hit * 20, on * (.55 + hit * .45) * (1 - P(t, lockT, 1) * .5)); X.fillStyle = rgba(C.gold, on); X.fillRect(x - 1.8, y - 1.8, 3.6, 3.6); }
    else { X.fillStyle = `rgba(143,163,255,${(on * (.22 + hit * .6) * (t > passT ? .6 : 1)).toFixed(3)})`; X.fillRect(x - 1.3, y - 1.3, 2.6, 2.6); }
  }
  // the signal
  const [sx, sy] = sigPos(), sl = P(t, lockT, .9);
  glow(SP.gWarm, sx, sy, 40 + 160 * E.out(sl) + Math.sin(t * 6) * 8 * sl, a * (.5 + sl * .5));
  X.save(); X.globalAlpha = a; X.fillStyle = C.warm; X.beginPath(); X.arc(sx, sy, 3 + sl * 3, 0, 7); X.fill(); X.restore();
  if (sl > 0) {
    const bs = lerp(260, 54, E.out(sl)); brackets(sx - bs / 2, sy - bs / 2, bs, bs, 14, a * sl, C.warm, 2.2);
    line(sx + bs / 2 + 10, sy - bs / 2, sx + 120, sy - 90, C.warm, 1.4, a * P(t, lockT + .5, .3));
    line(sx + 120, sy - 90, sx + 330, sy - 90, C.warm, 1.4, a * P(t, lockT + .6, .3));
    txt(decode('SIGNAL FOUND', P(t, lockT + .6, .6), t), sx + 128, sy - 102, { mono: true, size: 20, ls: 4, color: C.warm, a });
    txt('#1', sx + 128, sy - 30, { size: 64, w: 400, color: C.gold, a: a * E.back(P(t, T.numberOne, .5)), glow: 'rgba(255,190,110,.6)', blur: 22, twice: true });
  }
  // left column
  const lx = 150;
  txt('MANDY  //  SIGNAL SCANNER', lx, 300, { mono: true, size: 18, ls: 4, color: C.gold, a: a * P(t, s0 - .2, .5) });
  const c1 = Math.round(D.radarChecked * E.out(P(t, s0 + .4, 3.4)));
  txt(fmt(c1), lx, 410, { size: 120, w: 300, color: C.ink, a: a * P(t, s0, .4), ls: 2 });
  txt('TOKENS SCANNED', lx + 6, 452, { mono: true, size: 18, ls: 4, color: C.dim, a: a * P(t, s0, .4) });
  txt(String(D.radarPassed), lx, 580, { size: 96, w: 300, color: C.gold, a: a * P(t, passT, .5), glow: 'rgba(255,190,110,.4)', blur: 18 });
  txt('PASSED THE NEXORA FILTER', lx + 6, 618, { mono: true, size: 18, ls: 4, color: C.dim, a: a * P(t, passT, .5) });
  txt('1', lx, 740, { size: 96, w: 300, color: C.warm, a: a * P(t, T.climbed, .5), glow: 'rgba(255,214,170,.6)', blur: 24 });
  txt('REACHED #1 SINCE THE UPDATE', lx + 6, 778, { mono: true, size: 18, ls: 4, color: C.dim, a: a * P(t, T.climbed, .5) });
  // Mandy
  const ma = a * E.out(P(t, s0 + .1, .6)) * (1 - P(t, S.s2.start - .6, .5));
  mandy(IMG.b05, W - 270, H - 245, 82 * (.85 + .15 * E.back(P(t, s0 + .1, .6))), ma, t, null, null, [585, 178, 165]);
  txt('MANDY', W - 270, H - 130, { size: 24, w: 400, ls: 8, align: 'center', color: C.ink, a: ma });
  txt('FIRST SIGNAL', W - 270, H - 106, { mono: true, size: 14, ls: 3, align: 'center', color: C.gold, a: ma });
}

// S2: token reveal
function orbState(t) {
  const [sx, sy] = sigPos();
  return kf(t, [
    [S.s2.start - .55, [sx, sy, 0, 0]], [S.s2.start + .5, [W * .33, H * .47, 205, 1]],
    [S.s3.start - .6, [W * .33, H * .47, 205, 1]], [S.s3.start + .5, [W * .5, H * .47, 100, 1]],
    [S.s4.start - .6, [W * .5, H * .47, 100, 1]], [S.s4.start + .4, [W * .2, H * .3, 74, 1]],
    [S.s5.start - .6, [W * .2, H * .3, 74, 1]], [S.s5.start + .4, [W * .29, H * .54, 92, 1]],
    [S.s6.start - .6, [W * .29, H * .54, 92, 1]], [S.s6.start + .3, [W * .5, H * .5, 0, 0]],
    [S.s9.start - .8, [W * .5, H * .44, 0, 0]], [S.s9.start + .2, [W * .5, H * .36, 78, 1]],
    [TL.total, [W * .5, H * .36, 78, 1]],
  ]);
}
function scene2(t) {
  const a = sceneAlpha(t, S.s2.start - .3, S.s3.start + .1, .5, .6); if (a <= 0) return;
  const s0 = S.s2.start;
  // burst on arrival
  const b = P(t, s0 - .35, 1.1);
  if (b > 0 && b < 1) { X.save(); X.globalCompositeOperation = 'lighter'; glow(SP.gWhite, W * .33, H * .47, 300 + 1400 * E.out(b), (1 - b) * .9); X.restore(); }
  const x0 = W * .53;
  txt('TOKEN  //  RANK #1 ON THE NEXORA RADAR', x0, 300, { mono: true, size: 18, ls: 4, color: C.gold, a: a * P(t, s0 + .2, .4) });
  // big name, letter by letter
  const name = 'VELOUR', p = P(t, s0, 1.0);
  let xx = x0; const size = 190;
  for (let i = 0; i < name.length; i++) {
    const q = E.out(clamp(p * name.length - i)), w = measure(name[i], size, 300, false, 0);
    txt(name[i], xx, 480 + (1 - q) * 40, { size, w: 300, a: a * q, grad: ['#fff6ee', '#ebc7c9', '#ffd8ac'], glow: 'rgba(255,190,150,.45)', blur: 30, twice: true });
    xx += w + 22;
  }
  txt('$VELOUR', x0 + 4, 540, { mono: true, size: 28, ls: 6, color: C.rose, a: a * P(t, s0 + .7, .4) });
  txt('CA  0x6ec9…6f1a', x0 + 210, 540, { mono: true, size: 22, ls: 2, color: C.dim, a: a * P(t, s0 + .9, .4) });
  // chips
  let cx = x0;
  const pa = a * E.out(P(t, T.pons - .1, .45));
  if (pa > 0) {
    panel(cx, 584, 300, 92, pa, { r: 18, hl: C.warm });
    txt('LAUNCHED ON', cx + 22, 620, { mono: true, size: 15, ls: 3, color: C.dim, a: pa });
    if (IMG.pons_word) { X.save(); X.globalAlpha = pa; const h = 36, w = IMG.pons_word.width * h / IMG.pons_word.height; X.drawImage(IMG.pons_word, cx + 22, 630, w, h); X.restore(); }
    icon(IMG.pons, cx + 300 - 22 - 52, 584 + 20, 52, pa, 12);
    glow(SP.gWarm, cx + 150, 630, 260, pa * .25 * (1 + Math.sin(t * 3) * .2));
  }
  cx += 320;
  const ra = a * E.out(P(t, T.robinhood - .1, .45));
  if (ra > 0) {
    panel(cx, 584, 320, 92, ra, { r: 18, hl: C.cob3 });
    txt('NETWORK', cx + 22, 620, { mono: true, size: 15, ls: 3, color: C.dim, a: ra });
    txt('ROBINHOOD CHAIN', cx + 22, 660, { size: 34, w: 400, ls: 2, color: C.ink, a: ra });
  }
  const da = a * P(t, T.robinhood + .5, .5);
  if (da > 0) { chip(x0, 700, 'DEX SCREENER  ·  VELOUR / ETH  ·  UNISWAP V4', { img: IMG.dex, size: 18, a: da, mono: true, hl: C.cob3 }); }
  txt('BORN 17 DEC 2026 · 13:38 UTC', x0 + 4, 790, { mono: true, size: 17, ls: 3, color: C.dim, a: da });
  // #1 badge
  const ba = a * E.back(P(t, T.topSpot - .1, .55));
  if (ba > 0) {
    X.save(); X.globalAlpha = clamp(ba); const bx = x0, by = 818, bw = 760, bh = 74;
    const g = X.createLinearGradient(bx, by, bx + bw, by); g.addColorStop(0, 'rgba(246,196,111,.22)'); g.addColorStop(1, 'rgba(246,196,111,.04)');
    rrect(bx, by, bw, bh, 12); X.fillStyle = g; X.fill(); X.strokeStyle = rgba(C.gold, .8); X.lineWidth = 1.5; X.stroke(); X.restore();
    txt('#1', bx + 24, by + 54, { size: 50, w: 400, color: C.gold, a: clamp(ba), glow: 'rgba(255,190,110,.6)', blur: 16 });
    txt('FIRST TOKEN TO TOP THE RADAR SINCE THE UPDATE', bx + 96, by + 47, { size: 28, w: 400, ls: 2, color: C.warm, a: clamp(ba) });
  }
  // light sweep across the name
  const sw = P(t, s0 + 1.1, 1.2);
  if (sw > 0 && sw < 1) { X.save(); X.globalCompositeOperation = 'lighter'; const gx = lerp(x0 - 200, x0 + 1100, E.inOut(sw)); const g = X.createLinearGradient(gx - 120, 0, gx + 120, 0); g.addColorStop(0, 'rgba(255,220,180,0)'); g.addColorStop(.5, `rgba(255,220,180,${.35 * a})`); g.addColorStop(1, 'rgba(255,220,180,0)'); X.fillStyle = g; X.fillRect(x0 - 40, 300, 1100, 200); X.restore(); }
}

// S3: galaxy of the 28 wallets around the token
function walletPos(w, t, c) {
  const rot = t * .035, a = w.a + rot; return [c[0] + Math.cos(a) * w.rx, c[1] + Math.sin(a) * w.ry, Math.sin(a)];
}
function appearT(w) { const s0 = T.tracks; const lt = Math.log10(1 + Math.max(1, w.dt)); return s0 + (lt / Math.log10(1 + 72000)) * (T.profit - s0 - .2); }
function scene3(t) {
  const a = sceneAlpha(t, S.s3.start - .4, S.s4.start + .2, .6, .7); if (a <= 0) return;
  const os = orbState(t), c = [os[0], os[1]];
  // guide ellipses
  X.save(); X.globalAlpha = a * .5; X.strokeStyle = 'rgba(160,180,255,.18)'; X.setLineDash([2, 8]);
  [[300, 168], [455, 255], [610, 345]].forEach(([rx, ry]) => { X.beginPath(); X.ellipse(c[0], c[1], rx, ry, 0, 0, 7); X.stroke(); });
  X.restore();
  // holders ring (126)
  const hp = P(t, T.hold126 - .2, 1.6);
  if (hp > 0) for (let i = 0; i < HOLD.length; i++) {
    const h = HOLD[i], q = clamp(hp * 1.6 - i / HOLD.length * .6); if (q <= 0) continue;
    const an = h.a - t * .02, x = c[0] + Math.cos(an) * 610 * h.j, y = c[1] + Math.sin(an) * 345 * h.j;
    const tw = .6 + .4 * Math.sin(t * 2 + h.ph);
    glow(SP.gWarm, x, y, h.s * 7, a * q * .35 * tw); X.fillStyle = rgba(C.warm, a * q * .9); X.beginPath(); X.arc(x, y, h.s * E.back(q) * .8, 0, 7); X.fill();
  }
  // links + wallets, back to front
  const items = WAL.map(w => ({ w, p: walletPos(w, t, c) })).sort((m, n) => m.p[2] - n.p[2]);
  for (const { w, p } of items) {
    const at = appearT(w), q = P(t, at, .5); if (q <= 0) continue;
    const sold = P(t, T.profit + (w.dt % 13) * .12, .4), depth = .75 + .25 * (p[2] + 1) / 2;
    // link: solid gold while buying, dashed and dim after selling
    const lq = E.out(P(t, at, .35)), ex = lerp(p[0], c[0], lq), ey = lerp(p[1], c[1], lq);
    if (w.hold) line(p[0], p[1], ex, ey, C.gold, 2, a * .9 * depth);
    else { line(p[0], p[1], ex, ey, C.gold, 1.8, a * (1 - sold) * .9 * depth); line(p[0], p[1], ex, ey, C.cob3, 1.2, a * sold * .45 * depth, [5, 7]); }
    // spark travelling to the token
    const sp = P(t, at, .6); if (sp > 0 && sp < 1) glow(SP.gWarm, lerp(p[0], c[0], E.in(sp)), lerp(p[1], c[1], E.in(sp)), 36, a * (1 - sp));
    const r = w.rad * depth * E.back(q);
    glow(w.s >= 80 ? SP.gCob : SP.gCob, p[0], p[1], r * 5, a * .35 * q);
    X.globalAlpha = a * clamp(q); X.drawImage(w.s >= 80 ? SP.sElite : SP.sCob, p[0] - r * 1.09, p[1] - r * 1.09, r * 2.18, r * 2.18); X.globalAlpha = 1;
    if (w.m && w.m >= 3.5) { // profit tags
      const tq = E.back(P(t, T.profit + .3 + (5.7 - w.m) * .35, .4));
      if (tq > 0) { const tx = p[0] + r + 8, ty = p[1] - r - 4; panel(tx, ty - 26, 82, 32, a * clamp(tq) * .95, { r: 16, hl: C.gold }); txt(w.m.toFixed(1) + '×', tx + 41, ty - 3, { size: 24, w: 400, color: C.gold, align: 'center', a: a * clamp(tq) }); }
    }
  }
  txt('$VELOUR', c[0], c[1] + os[2] + 52, { mono: true, size: 20, ls: 5, align: 'center', color: C.rose, a: a * P(t, S.s3.start, .5) });
  // counters, left
  const lx = 120, n = WAL.filter(w => t >= appearT(w)).length, n5 = WAL.filter(w => t >= appearT(w) && w.dt <= 300).length;
  panel(lx - 30, 250, 380, 520, a * P(t, S.s3.start - .1, .5), { hl: C.gold, fill: 'rgba(6,9,22,.86)' });
  txt('NEXORA-TRACKED WALLETS', lx, 300, { mono: true, size: 16, ls: 3, color: C.gold, a });
  txt(String(n), lx, 400, { size: 110, w: 300, color: C.ink, a });
  txt('BOUGHT $VELOUR', lx + 4, 436, { mono: true, size: 16, ls: 3, color: C.dim, a });
  txt(String(n5), lx, 540, { size: 84, w: 300, color: C.warm, a: a * P(t, T.first5 - .2, .4) });
  txt('IN THE FIRST 5 MINUTES', lx + 4, 572, { mono: true, size: 16, ls: 3, color: C.dim, a: a * P(t, T.first5 - .2, .4) });
  txt('BEST EXIT  5.6×', lx, 650, { size: 40, w: 400, ls: 2, color: C.gold, a: a * P(t, T.five6 - .2, .4) });
  txt('26 OF 28 ALREADY SOLD', lx + 2, 690, { mono: true, size: 16, ls: 3, color: C.dim, a: a * P(t, T.profit + .2, .4) });
  txt('SNAPSHOT 18–19 DEC 2026', lx + 2, 740, { mono: true, size: 13, ls: 2, color: C.dim, a: a * .7 });
  // holders, right
  const ha = a * P(t, T.hold126 - .1, .5), hn = Math.round(126 * E.out(P(t, T.hold126 - .1, 1.4)));
  panel(W - 390, 210, 320, 300, ha, { hl: C.warm, fill: 'rgba(6,9,22,.86)' });
  txt('HOLDERS RIGHT NOW', W - 362, 260, { mono: true, size: 16, ls: 3, color: C.warm, a: ha });
  txt(String(hn), W - 362, 370, { size: 120, w: 300, color: C.ink, a: ha, glow: 'rgba(255,214,170,.35)', blur: 20 });
  txt('WALLETS HOLD VELOUR', W - 358, 408, { mono: true, size: 16, ls: 3, color: C.dim, a: ha });
  txt('TOP 10 HOLD ' + D.top10 + '%', W - 358, 460, { mono: true, size: 16, ls: 3, color: C.dim, a: ha });
  // timeline bar
  const ta = a * P(t, T.tracks - .3, .4) * (1 - P(t, T.hold126, .6));
  if (ta > 0) {
    const bx = 560, bw = 800, by = H - 205; line(bx, by, bx + bw, by, 'rgba(210,222,255,.3)', 1.2, ta);
    [['LAUNCH', 0], ['+1 MIN', 60], ['+5 MIN', 300], ['+1 H', 3600], ['+19 H', 68000]].forEach(([l, s]) => {
      const fx = bx + bw * Math.log10(1 + Math.max(1, s)) / Math.log10(1 + 72000); line(fx, by - 6, fx, by + 6, C.dim, 1, ta);
      txt(l, fx, by + 28, { mono: true, size: 13, ls: 2, color: C.dim, align: 'center', a: ta });
    });
    const ph = clamp((t - T.tracks) / (T.profit - T.tracks - .2)); glow(SP.gWarm, bx + bw * ph, by, 50, ta); X.fillStyle = rgba(C.warm, ta); X.beginPath(); X.arc(bx + bw * ph, by, 4, 0, 7); X.fill();
  }
}

// S4: the burn
function scene4(t) {
  const a = sceneAlpha(t, S.s4.start - .3, S.s5.start + .1, .6, .7); if (a <= 0) return;
  const s0 = S.s4.start, os = orbState(t);
  txt('$VELOUR', os[0], os[1] + os[2] + 46, { mono: true, size: 18, ls: 5, align: 'center', color: C.rose, a });
  // title
  txt(decode('THE BURN', P(t, s0, .8), t), W * .5 + 120, 176, { size: 92, w: 300, ls: 26, align: 'center', a, grad: ['#ffd8ac', '#ff9a4d', '#ff6a2a'], glow: 'rgba(255,120,50,.55)', blur: 30, twice: true });
  // supply bar
  const bx = 300, bw = 1320, by = 560, bh = 46, fp = E.inOut(P(t, s0 + .3, 1.6));
  const ba = a * P(t, s0 + .1, .5);
  txt('TOTAL SUPPLY  ·  1,000,000,000 VELOUR  ·  FIXED', bx, by - 24, { mono: true, size: 17, ls: 3, color: C.dim, a: ba });
  panel(bx - 6, by - 6, bw + 12, bh + 12, ba, { r: 10, hl: C.ember });
  const segs = [[D.poolPct, '#3f5cff', 'IN THE POOL ' + D.poolPct.toFixed(1) + '%'], [D.heldPct, '#c8d0e0', 'HOLDERS ' + D.heldPct.toFixed(1) + '%'], [D.burnedPct, '#ff6a2a', 'BURNED ' + D.burnedPct.toFixed(2) + '%']];
  let sx = bx; const ign = P(t, T.pct - .2, .6), fly = E.inOut(P(t, T.gone - .1, 1.1));
  segs.forEach(([pct, col, lab], i) => {
    const w = bw * pct / 100 * fp; if (w <= 0) return;
    let x = sx, y = by, ww = w;
    if (i === 2) { // the burned slice lights up and lifts off toward the dead address
      x = lerp(sx, 1160, fly); y = lerp(by, 310, fly); ww = lerp(w, 0, fly * .9);
      glow(SP.gEmber, x + ww / 2, y + bh / 2, 120 + 260 * ign, a * (.3 + .7 * ign) * (1 - fly * .6));
    }
    X.save(); X.globalAlpha = a; const g = X.createLinearGradient(x, y, x, y + bh); g.addColorStop(0, col); g.addColorStop(1, rgba(col, .55)); X.fillStyle = g; X.fillRect(x, y, ww, bh); X.restore();
    if (i < 2 || fly < .2) txt(lab, i === 2 ? x + ww : x + 14, by + bh + 34, { mono: true, size: 15, ls: 2, align: i === 2 ? 'right' : 'left', color: i === 2 ? C.amber : C.dim, a: a * P(t, s0 + 1.2 + i * .3, .4) * (i === 2 ? 1 - fly : 1) });
    sx += w;
  });
  // embers rising from the burned slice
  if (ign > 0) {
    const r = rng(7); X.save(); X.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 90; i++) {
      const life = 1.6 + r() * 1.4, ph = r() * life, age = ((t - T.pct + ph) % life + life) % life, k = age / life;
      const ex = lerp(bx + bw * (1 - D.burnedPct / 100), bx + bw, r()) + Math.sin(t * 2 + i) * 14 * k + (fly * (1160 - bx - bw * .95)) * (1 - k);
      const ey = by + bh / 2 - age * (70 + r() * 90) - fly * 250 * (1 - k);
      glow(SP.gEmber, ex, ey, 10 + r() * 16, a * ign * (1 - k) * .9);
    }
    X.restore();
  }
  // dead address card
  const ca = a * E.out(P(t, T.dead - .3, .6));
  if (ca > 0) {
    const cx = 760, cy = 220, cw = 1000, ch = 200;
    panel(cx, cy, cw, ch, ca, { hl: C.ember, stroke: 'rgba(255,140,80,.35)' });
    txt('DEAD ADDRESS  ·  TOKENS SENT HERE CAN NEVER MOVE', cx + 34, cy + 44, { mono: true, size: 15, ls: 3, color: C.amber, a: ca });
    const big = '0x000…dEaD';
    txt(decode(big, P(t, T.zeroX - .2, .9), t, 5), cx + 34, cy + 120, { mono: true, w: 400, size: 66, ls: 4, a: ca, grad: ['#fff0dc', '#ffae57', '#ff6a2a'], glow: 'rgba(255,120,50,.6)', blur: 26, twice: true });
    txt('0x000000000000000000000000000000000000dEaD', cx + 34, cy + 166, { mono: true, size: 17, ls: 1, color: C.dim, a: ca * .9 });
    const n = D.burned * E.out(P(t, T.fifty - .2, 1.6));
    txt(fmt(n), cx + cw - 34, cy + 112, { size: 62, w: 400, align: 'right', color: C.warm, a: ca * P(t, T.fifty - .2, .3) });
    txt('VELOUR BURNED  ·  ' + D.burnedPct.toFixed(2) + '% OF SUPPLY', cx + cw - 34, cy + 150, { mono: true, size: 15, ls: 2, align: 'right', color: C.amber, a: ca * P(t, T.pct - .2, .4) });
    if (fly > .8) glow(SP.gEmber, 1160, 310, 360, a * (1 - P(t, T.gone + 1, 1.2)) * .5);
  }
  // timeline: dev buy -> burn
  const ty = 740, t1 = a * P(t, T.devBought - .2, .5), t2 = a * P(t, T.burned - .2, .5);
  if (t1 > 0) {
    panel(300, ty - 58, 560, 118, t1, { hl: C.cob3 });
    txt(D.devBuy, 330, ty - 20, { mono: true, size: 18, ls: 2, color: C.cob3, a: t1 });
    txt('DEV BUYS 55.9M VELOUR IN THE LAUNCH TX', 330, ty + 22, { size: 30, w: 400, ls: 1, color: C.ink, a: t1 });
  }
  if (t2 > 0) {
    const ap = E.inOut(P(t, T.burned - .2, .7));
    line(880, ty, lerp(880, 1040, ap), ty, C.ember, 2, t2);
    txt('2 MIN 4 S', 960, ty - 16, { mono: true, size: 16, ls: 2, align: 'center', color: C.amber, a: t2 });
    panel(1060, ty - 58, 560, 118, t2, { hl: C.ember });
    txt(D.devBurn, 1090, ty - 20, { mono: true, size: 18, ls: 2, color: C.amber, a: t2 });
    txt('100% SENT TO 0x000…dEaD', 1090, ty + 22, { size: 30, w: 400, ls: 1, color: C.ink, a: t2 });
  }
  // stamp
  const sp = P(t, T.never - .15, .35);
  if (sp > 0) {
    const sc = lerp(1.8, 1, E.out(sp)), sh = (1 - P(t, T.never + .2, .3)) * Math.sin(t * 80) * 4;
    X.save(); X.translate(W * .5 + sh, 878); X.rotate(-.03); X.scale(sc, sc); X.globalAlpha = a * clamp(sp * 2);
    rrect(-250, -42, 500, 84, 8); X.strokeStyle = C.gold; X.lineWidth = 3; X.stroke(); X.fillStyle = 'rgba(246,196,111,.12)'; X.fill();
    X.restore();
    txt('DEV SOLD:  NEVER  ✓', W * .5 + sh, 893, { size: 44, w: 400, ls: 6, align: 'center', color: C.gold, a: a * clamp(sp * 2), glow: 'rgba(255,190,110,.6)', blur: 18 });
    if (sp < 1) { X.save(); X.globalCompositeOperation = 'lighter'; glow(SP.gGold, W * .5, 878, 700, (1 - sp) * .5 * a); X.restore(); }
  }
}

// S5: how it works
function node(x, y, label, sub, a, col = C.warm) {
  if (a <= 0) return; const w = Math.max(measure(label, 28, 400, false, 3), measure(sub, 14, 300, true, 2)) + 56;
  panel(x - w / 2, y - 44, w, 88, a, { hl: col, r: 16 });
  txt(label, x, y + 2, { size: 28, w: 400, ls: 3, align: 'center', color: C.ink, a });
  txt(sub, x, y + 28, { mono: true, size: 14, ls: 2, align: 'center', color: col, a });
}
function flow(x1, y1, x2, y2, a, t, col = C.gold) {
  if (a <= 0) return; line(x1, y1, x2, y2, col, 1.2, a * .5);
  for (let k = 0; k < 3; k++) { const q = ((t * .6 + k / 3) % 1); glow(SP.gWarm, lerp(x1, x2, q), lerp(y1, y2, q), 18, a * Math.sin(q * Math.PI)); }
}
function scene5(t) {
  const a = sceneAlpha(t, S.s5.start - .3, S.s6.start + .1, .6, .7); if (a <= 0) return;
  const s0 = S.s5.start, os = orbState(t), [ox, oy] = os;
  txt(decode('HOW IT WORKS', P(t, s0, .7), t), 150, 200, { size: 76, w: 300, ls: 18, a, grad: ['#ffffff', '#ffd8ac'] });
  txt('VELOUR  ·  UNCENSORED AI MARKETPLACE ON ROBINHOOD CHAIN', 154, 244, { mono: true, size: 17, ls: 3, color: C.gold, a: a * P(t, T.market - .2, .5) });
  const nodes = [[ox - 190, oy - 210, 'CHAT', 'IN THE BROWSER', T.chat], [ox + 210, oy - 190, 'API', 'FOR YOUR CODE', T.api], [ox - 200, oy + 220, 'MCP SERVER', 'FOR AI AGENTS', T.mcp], [ox + 220, oy + 200, 'CLI', 'MODELS ON YOUR MAC', T.mac]];
  nodes.forEach(([x, y, l, s, tt]) => { const q = E.out(P(t, tt - .15, .45)); flow(ox, oy, x, y, a * q, t); node(x, y + (1 - q) * 20, l, s, a * q); });
  // holder loop (right)
  const rx = 1080, steps = [['HOLD $VELOUR', 'IN YOUR OWN WALLET', T.holders - .3], ['DAILY SNAPSHOT', '00:00 UTC', T.holders + .5], ['CLAIM AI CREDIT', 'ONE CLICK · NO GAS', T.holders + 1.2]];
  steps.forEach(([l, s, tt], i) => {
    const q = E.out(P(t, tt, .45)), y = 380 + i * 130;
    if (q <= 0) return;
    panel(rx, y - 46, 520, 92, a * q, { hl: C.warm });
    txt(String(i + 1).padStart(2, '0'), rx + 28, y + 14, { size: 44, w: 300, color: C.gold, a: a * q });
    txt(l, rx + 100, y + 2, { size: 32, w: 400, ls: 2, color: C.ink, a: a * q });
    txt(s, rx + 100, y + 28, { mono: true, size: 14, ls: 2, color: C.warm, a: a * q });
    if (i) flow(rx + 260, y - 130 + 46, rx + 260, y - 46, a * q, t);
  });
  const ta = a * E.back(P(t, T.staking - .1, .4));
  chip(rx + 560, 360, 'NO STAKING', { size: 20, a: clamp(ta), hl: C.gold, color: C.gold });
  chip(rx + 560, 420, 'NO LOCKUP', { size: 20, a: clamp(a * E.back(P(t, T.staking + .3, .4))), hl: C.gold, color: C.gold });
  // pool composition
  const pa = a * E.out(P(t, T.half - .3, .5));
  if (pa > 0) {
    const py = 810; panel(rx, py - 54, 720, 150, pa, { hl: C.gold });
    txt('DAILY POOL', rx + 28, py - 18, { mono: true, size: 15, ls: 3, color: C.gold, a: pa });
    txt('50%', rx + 28, py + 52, { size: 64, w: 300, color: C.ink, a: pa });
    txt('OF PLATFORM REVENUE', rx + 132, py + 40, { size: 22, w: 400, ls: 1, color: C.ink, a: pa });
    const qa = a * E.out(P(t, T.ten - .2, .4));
    txt('+  10%', rx + 360, py + 52, { size: 64, w: 300, color: C.warm, a: qa });
    txt('OF CREATOR FEES', rx + 522, py + 40, { size: 22, w: 400, ls: 1, color: C.ink, a: qa });
  }
  txt('SOURCE: DOCS.VELOUR.SH', 154, H - 170, { mono: true, size: 13, ls: 2, color: C.dim, a: a * .8 });
}

// S6: numbers
function scene6(t) {
  const a = sceneAlpha(t, S.s6.start - .3, S.s7.start + .1, .5, .6); if (a <= 0) return;
  const s0 = S.s6.start;
  txt(decode('BY THE NUMBERS', P(t, s0 - .1, .7), t), 150, 200, { size: 76, w: 300, ls: 18, a, grad: ['#ffffff', '#ffd8ac'] });
  const cards = [
    ['TOTAL SUPPLY', v => fmt(1e9 * v), 'FIXED', s0 - .1, C.warm],
    ['LAUNCHED IN THE POOL', v => Math.round(100 * v) + '%', 'NO TOKENS HELD BACK', T.launched - .1, C.warm],
    ['PRESALE  ·  TEAM TOKENS', () => '0  ·  0', 'PER DOCS.VELOUR.SH', T.presale - .1, C.gold],
    ['LIQUIDITY', v => '$' + (D.liq / 1000 * v).toFixed(1) + 'K', 'LOCKED AT LAUNCH (PER DOCS)', T.liq - .2, C.cob3],
    ['MARKET CAP', v => '$' + (D.fdv / 1000 * v).toFixed(1) + 'K', 'FULLY DILUTED', T.mcap - .1, C.cob3],
    ['24H VOLUME', v => '$' + (D.vol24 / 1000 * v).toFixed(1) + 'K', D.buys24 + ' BUYS  ·  ' + D.sells24 + ' SELLS', T.mcap + .5, C.cob3],
  ];
  cards.forEach(([lab, val, sub, tt, col], i) => {
    const q = E.out(P(t, tt, .55)); if (q <= 0) return;
    const cw = 500, ch = 210, x = 150 + (i % 3) * (cw + 40), y = 300 + Math.floor(i / 3) * (ch + 40) + (1 - q) * 30;
    panel(x, y, cw, ch, a * q, { hl: col });
    txt(lab, x + 32, y + 50, { mono: true, size: 16, ls: 3, color: col, a: a * q });
    txt(val(E.out(P(t, tt, 1.2))), x + 30, y + 140, { size: i === 0 ? 74 : 92, w: 300, color: C.ink, a: a * q });
    txt(sub, x + 32, y + 182, { mono: true, size: 14, ls: 2, color: C.dim, a: a * q });
  });
  txt('MARKET DATA: DEX SCREENER  ·  ' + D.snap + '  ·  TRADING FEE 3%: 2% TO VELOUR, 1% PONS', 152, 840, { mono: true, size: 14, ls: 2, color: C.dim, a: a * P(t, T.mcap, .6) });
}

// S7: thesis
function scene7(t) {
  const a = sceneAlpha(t, S.s7.start - .3, S.s8.start + .1, .5, .6); if (a <= 0) return;
  const s0 = S.s7.start;
  txt(decode('THE SHORT THESIS', P(t, s0 - .1, .8), t), W / 2, 196, { size: 80, w: 300, ls: 20, align: 'center', a, grad: ['#ffffff', '#ffd8ac'] });
  const col = (x, title, color, items, ht) => {
    const q = E.out(P(t, ht, .5)); if (q <= 0) return;
    panel(x, 270, 760, 560, a * q, { hl: color });
    txt(title, x + 40, 330, { mono: true, size: 18, ls: 4, color, a: a * q });
    items.forEach(([mark, l, s, tt], i) => {
      const r = E.out(P(t, tt - .1, .45)); if (r <= 0) return; const y = 420 + i * 112;
      X.save(); X.globalAlpha = a * r; X.strokeStyle = color; X.lineWidth = 2; X.beginPath(); X.arc(x + 62, y - 12, 20, 0, 7); X.stroke(); X.restore();
      txt(mark, x + 62, y - 3, { size: 26, w: 400, align: 'center', color, a: a * r });
      txt(l, x + 104 + (1 - r) * 20, y - 4, { size: 34, w: 400, ls: 2, color: C.ink, a: a * r });
      txt(s, x + 106 + (1 - r) * 20, y + 26, { mono: true, size: 14, ls: 2, color: C.dim, a: a * r });
    });
  };
  col(150, "WHY IT'S INTERESTING", C.gold, [['✓', 'REAL PRODUCT', 'CHAT  ·  API  ·  MCP  ·  CLI', T.product], ['✓', 'UTILITY FOR HOLDERS', 'DAILY AI CREDIT FROM REVENUE', T.utility], ['✓', 'FAIR LAUNCH', 'NO PRESALE  ·  NO TEAM TOKENS', T.fair], ['✓', 'DEV BURNED THEIR OWN BAG', '5.59% OF SUPPLY  ·  NEVER SOLD', T.bag]], s0 + .2);
  col(1010, 'THE RISKS', C.ember, [['!', 'TINY', 'MARKET CAP ≈ $' + (D.fdv / 1000).toFixed(1) + 'K', T.tiny], ['!', 'THIN LIQUIDITY', '≈ $' + (D.liq / 1000).toFixed(1) + 'K IN THE POOL', T.thin], ['!', 'EARLY WALLETS ALREADY SOLD', '26 OF 28 TRACKED WALLETS', T.early], ['!', 'IT CAN GO TO ZERO', 'ONLY RISK WHAT YOU CAN LOSE', T.zero]], T.risks - .2);
}

// S8: not a recommendation + the real goal
function scene8(t) {
  const a = sceneAlpha(t, S.s8.start - .3, S.s9.start + .1, .5, .7); if (a <= 0) return;
  const s0 = S.s8.start, phB = P(t, T.goal - .4, .6);
  // phase A: the disclaimer, big
  const aa = a * (1 - phB);
  if (aa > 0) {
    [['NOT A BUY RECOMMENDATION', T.notBuy], ['NOT FINANCIAL ADVICE', T.nfa], ['DO YOUR OWN RESEARCH', T.dyor]].forEach(([l, tt], i) => {
      const q = P(t, tt - .12, .3), sc = lerp(1.25, 1, E.out(q)), y = 380 + i * 150;
      X.save(); X.translate(W / 2, y); X.scale(sc, sc);
      txt(l, 0, 0, { size: 104, w: 400, ls: 10, align: 'center', a: aa * q, grad: i === 2 ? ['#ffffff', '#ffd8ac'] : ['#fff0dc', '#ff9a4d'], glow: 'rgba(255,120,60,.35)', blur: 24 });
      X.restore();
      line(W / 2 - 500 * E.out(q), y + 30, W / 2 + 500 * E.out(q), y + 30, i === 2 ? C.warm : C.ember, 1.5, aa * q * .7);
    });
    txt('NFA  ·  DYOR', W / 2, 870, { mono: true, size: 20, ls: 8, align: 'center', color: C.dim, a: aa * P(t, T.dyor + .3, .4) });
  }
  // phase B: the plan
  const ba = a * phB;
  if (ba > 0) {
    txt('THE REAL GOAL', 150, 196, { mono: true, size: 18, ls: 5, color: C.gold, a: ba });
    txt(decode('TEST THE SYSTEM WITH REAL MONEY', P(t, T.goal, .9), t), 150, 270, { size: 72, w: 300, ls: 8, a: ba, grad: ['#ffffff', '#ffd8ac'] });
    const row1 = [['NEXORA FEES', 'GENERATED BY THE PROJECT', T.trade - .1], ['OUR OWN MONEY', 'NOT YOURS', T.trade + .35], ['TRADE THE SIGNALS', 'STARTING WITH VELOUR', T.trade + .8], ['REAL GAINS  ·  REAL LOSSES', 'WE FEEL EVERY ONE', T.gain - .2]];
    const row2 = [['PROFITS', 'IF THERE ARE ANY', T.profits - .1], ['BUY BACK $NEXORA', 'OUR OWN TOKEN', T.buyback - .1], ['FUTURE: LOCKING', 'COULD BE USED FOR', T.locking - .2], ['COMMUNITY REWARDS', 'PRIZES FOR THE COMMUNITY', T.community - .2]];
    const draw = (row, y) => row.forEach(([l, s, tt], i) => {
      const q = E.out(P(t, tt, .45)), x = 150 + i * 410; if (q <= 0) return;
      panel(x, y + (1 - q) * 24, 370, 120, ba * q, { hl: i === 3 && y > 500 ? C.gold : C.warm });
      txt(l, x + 26, y + 58 + (1 - q) * 24, { size: 30, w: 400, ls: 2, color: C.ink, a: ba * q });
      txt(s, x + 28, y + 90 + (1 - q) * 24, { mono: true, size: 13, ls: 2, color: C.gold, a: ba * q });
      if (i) { const pq = P(t, tt, .4); flow(x - 40, y + 60, x - 2, y + 60, ba * pq, t); }
    });
    draw(row1, 360); draw(row2, 600);
    const cq = P(t, T.profits - .3, .5); flow(150 + 3 * 410 + 185, 482, 150 + 185, 598, ba * cq * .7, t);
    chip(150, 790, 'VELOUR ON NEXORA: WATCHLIST SIGNAL  ·  NOT APPROVED  ·  NOT A BUY SIGNAL', { size: 16, mono: true, a: ba * P(t, T.goal + 1, .5), hl: C.ember, color: C.amber });
    mandy(IMG.b09, W - 290, 860, 72, ba * P(t, T.goal, .6), t, null, null, [668, 172, 160]);
  }
}

// S9 + outro
function scene9(t) {
  const a = P(t, S.s9.start - .6, .7) * (1 - P(t, TL.total - 1.2, 1.1)); if (a <= 0) return;
  const os = orbState(t);
  X.save(); X.globalCompositeOperation = 'lighter'; glow(SP.gWarm, W / 2, H * .5, 1500, a * .35); X.restore();
  txt('NEXORA', W / 2, H * .62, { size: 128, w: 300, ls: 36, align: 'center', a: a * P(t, S.s9.start - .3, .6), grad: ['#ffffff', '#ffd8ac', '#c8d0e0'], glow: 'rgba(255,190,120,.5)', blur: 36, twice: true });
  txt('SIGNAL 001  ·  $VELOUR  ·  LAUNCHED ON PONS', W / 2, H * .62 + 62, { mono: true, size: 22, ls: 6, align: 'center', color: C.warm, a: a * P(t, S.s9.start + .6, .5) });
  txt('X.COM/NEXORA_PONS', W / 2, H * .62 + 108, { mono: true, size: 18, ls: 5, align: 'center', color: C.dim, a: a * P(t, S.s9.start + 1.2, .5) });
  txt('NOT FINANCIAL ADVICE  ·  NOT A BUY RECOMMENDATION  ·  DYOR', W / 2, H * .62 + 150, { mono: true, size: 15, ls: 3, align: 'center', color: C.dim, a: a * P(t, S.s9.start + 1.4, .5) });
  const sw = P(t, S.s9.start + .2, 1.3);
  if (sw > 0 && sw < 1) { X.save(); X.globalCompositeOperation = 'lighter'; const gx = lerp(W * .2, W * .8, E.inOut(sw)); const g = X.createLinearGradient(gx - 140, 0, gx + 140, 0); g.addColorStop(0, 'rgba(255,220,180,0)'); g.addColorStop(.5, `rgba(255,220,180,${.4 * a})`); g.addColorStop(1, 'rgba(255,220,180,0)'); X.fillStyle = g; X.fillRect(0, H * .5, W, 200); X.restore(); }
}

// scene-change light sweeps
function sweeps(t) {
  for (const id of ['s2', 's3', 's4', 's5', 's6', 's7', 's8', 's9']) {
    const p = P(t, S[id].start - .55, .7); if (p <= 0 || p >= 1) continue;
    X.save(); X.globalCompositeOperation = 'lighter'; const gx = lerp(-300, W + 300, E.inOut(p));
    const g = X.createLinearGradient(gx - 260, 0, gx + 260, 0); g.addColorStop(0, 'rgba(255,180,110,0)'); g.addColorStop(.5, `rgba(255,190,120,${.16 * Math.sin(p * Math.PI)})`); g.addColorStop(1, 'rgba(255,180,110,0)');
    X.fillStyle = g; X.fillRect(0, 0, W, H); X.restore();
  }
}

window.render = function (t) {
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
  background(t);
  intro(t); scene1(t);
  scene2(t); scene3(t); scene4(t); scene5(t); scene6(t); scene7(t); scene8(t); scene9(t);
  { const os = orbState(t), f = 1 - P(t, TL.total - .9, .9); orb(os[0], os[1], os[2], os[3] * f, t, { pulse: true }); }
  sweeps(t); hud(t); captions(t);
  const fin = P(t, 0, .5) * (1 - P(t, TL.total - .9, .9)); // fade in/out from black
  if (fin < 1) { X.fillStyle = `rgba(0,0,0,${(1 - fin).toFixed(3)})`; X.fillRect(0, 0, W, H); }
  finish(t);
};
window.ready = (async () => {
  await Promise.all([loadImg('velour', 'img/velour.jpg'), loadImg('pons', 'img/pons.png'), loadImg('pons_word', 'img/pons_word.png'), loadImg('dex', 'img/dex.png'),
    loadImg('b05', 'img/b05.png'), loadImg('b09', 'img/b09.png'),
    document.fonts.load('300 40px BC'), document.fonts.load('400 40px BC'), document.fonts.load('300 20px PM'), document.fonts.load('400 20px PM')]);
  init(); buildCaptions(); triggers();
  return { total: TL.total, triggers: T };
})();
