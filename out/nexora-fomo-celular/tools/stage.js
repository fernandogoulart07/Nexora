'use strict';
// Mandy shows the real FOMO page on a phone, then her NEXORA card. 19 s, 1920x1080, 30 fps.
const W = 1920, H = 1080, FPS = 30, NF = 570, DUR = NF / FPS;
const bg = document.getElementById('bg').getContext('2d');
const X = document.getElementById('fg').getContext('2d');
const $ = id => document.getElementById(id);
const phone = $('phone'), pa = $('pa'), pb = $('pb'), ia = $('ia'), ib = $('ib'), urlb = $('url'), hl = $('hl'), tap = $('tap');

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const E = {
  lin: u => u, o3: u => 1 - Math.pow(1 - u, 3), o5: u => 1 - Math.pow(1 - u, 5),
  io3: u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2,
  sm: u => u * u * u * (u * (u * 6 - 15) + 10),
  back: u => { const c = 1.25; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); },
};
const ramp = (t, a, b, e = E.o3) => e(clamp((t - a) / (b - a)));
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const cache = new Map();
function img(src) {
  let p = cache.get(src);
  if (p) return p;
  p = new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('img ' + src)); i.src = src; });
  cache.set(src, p);
  while (cache.size > 24) cache.delete(cache.keys().next().value);
  return p;
}
function setSrc(el, src) {
  if (el.dataset.s === src) return Promise.resolve();
  el.dataset.s = src; el.src = src; return el.decode();
}
function txt(c, s, x, y, font, color, o = {}) {
  c.save(); c.font = font; c.letterSpacing = (o.ls || 0) + 'px'; c.textAlign = o.align || 'left';
  c.textBaseline = o.base || 'alphabetic'; if (o.alpha != null) c.globalAlpha *= o.alpha;
  if (o.shadow) { c.shadowColor = o.shadow; c.shadowBlur = o.sb || 18; }
  c.fillStyle = color; c.fillText(s, x, y); c.restore();
}
function tw(c, s, font, ls = 0) { c.save(); c.font = font; c.letterSpacing = ls + 'px'; const w = c.measureText(s).width; c.restore(); return w; }
function glow(c, x, y, r, rgb, a, sy = 1) {
  if (a <= 0) return;
  c.save(); c.globalCompositeOperation = 'lighter'; c.translate(x, y); c.scale(1, sy);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.restore();
}
const C = { gold: '#f3c983', warm: '#ffc24a', ink: '#f2f4ff', mute: 'rgba(196,207,255,.66)', blue: '#5b7cff' };

// ---------- timeline (seconds)
const VO = [0.60, 3.35, 6.25, 9.35, 12.25];
const SW = 8.85, SW2 = 9.30;          // app switch FOMO -> NEXORA card
const PUSH = [9.62, 10.38], PULL = [12.20, 12.95], END = 16.05;

// ---------- background: navy stage, stars, floor grid, two spotlights
const stars = (() => { const r = rng(7); return Array.from({ length: 170 }, () => [r() * W, r() * 640, r() * 1.3 + .3, r() * .55 + .12, r() * 6.28]); })();
function drawBg(t) {
  const c = bg;
  const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#050817'); g.addColorStop(.62, '#0a1030'); g.addColorStop(1, '#03040c');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  glow(c, 1112, 470, 760, '46,72,220', .30, .9);
  glow(c, 1650, 420, 520, '58,84,230', .18);
  for (const [x, y, r, a, ph] of stars) {
    c.fillStyle = `rgba(210,222,255,${a * (.75 + .25 * Math.sin(t * 1.7 + ph))})`;
    c.beginPath(); c.arc((x + t * 4) % W, y, r, 0, 7); c.fill();
  }
  // horizon + floor grid in perspective
  const hy = 760;
  const hg = c.createLinearGradient(0, hy - 40, 0, hy + 30); hg.addColorStop(0, 'rgba(90,120,255,0)'); hg.addColorStop(.6, 'rgba(90,120,255,.22)'); hg.addColorStop(1, 'rgba(90,120,255,0)');
  c.fillStyle = hg; c.fillRect(0, hy - 40, W, 70);
  c.save(); c.beginPath(); c.rect(0, hy, W, H - hy); c.clip();
  c.strokeStyle = 'rgba(110,140,255,.16)'; c.lineWidth = 1;
  const vx = 1112;
  for (let i = -24; i <= 24; i++) { c.beginPath(); c.moveTo(vx + i * 26, hy); c.lineTo(vx + i * 210, H); c.stroke(); }
  const sc = (t * .35) % 1;
  for (let k = 0; k < 14; k++) { const z = (k + sc) / 14, y = hy + (H - hy) * Math.pow(z, 2.2); c.globalAlpha = .25 + .75 * z; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.restore();
  const fg2 = c.createLinearGradient(0, hy, 0, H); fg2.addColorStop(0, 'rgba(3,4,12,0)'); fg2.addColorStop(1, 'rgba(3,4,12,.6)');
  c.fillStyle = fg2; c.fillRect(0, hy, W, H - hy);
  // left column readability
  const lg = c.createLinearGradient(0, 0, 900, 0); lg.addColorStop(0, 'rgba(3,5,15,.55)'); lg.addColorStop(1, 'rgba(3,5,15,0)');
  c.fillStyle = lg; c.fillRect(0, 0, 900, H);
}

// ---------- phone pose
const BASE = { cx: 1112, cy: 548, s: 1, ry: -8, rx: 2, rz: -1.2 };
// css page coords -> phone-local offset from phone centre (phone 418x872, screen at 14,14, page at +47)
const pageY = y => 14 + 47 + y - 436;
function pose(t) {
  let { cx, cy, s, ry, rx, rz } = BASE;
  const u = ramp(t, 0.10, 1.25, E.o5);
  cy = lerp(1500, cy, u); rx = lerp(28, rx, u); ry = lerp(-26, ry, u); rz = lerp(6, rz, u); s = lerp(.86, s, u);
  // push to the signal rows (css y 545..740, centre 642)
  const p = ramp(t, PUSH[0], PUSH[1], E.io3), q = ramp(t, PULL[0], PULL[1], E.io3);
  const S1 = 1.22, Y1 = 540 - pageY(642) * S1;
  const S2 = 1.10, Y2 = 540 - pageY(420) * S2;
  s = lerp(s, S1, p); cy = lerp(cy, Y1, p); ry = lerp(ry, -4, p);
  s = lerp(s, S2, q); cy = lerp(cy, Y2, q);
  // end card: back to full phone, slightly smaller
  const e = ramp(t, END, END + .9, E.io3);
  s = lerp(s, .96, e); cy = lerp(cy, 548, e); ry = lerp(ry, -10, e); cx = lerp(cx, 1150, e);
  // hand-held float
  cy += Math.sin(t * 1.25) * 5 * u; rz += Math.sin(t * .8 + 1) * .35 * u; ry += Math.sin(t * .6) * .6 * u;
  return { cx, cy, s, ry, rx, rz };
}

// ---------- Mandy (original point loop, mirrored, full body)
const MS = .84, MFX = 1668, MX0 = MFX - 424 * MS, MY0 = 1068 - 1084 * MS;
async function mandy(t) {
  const i = Math.floor(t * 24) % 133;
  const im = await img(`/x/mandy/point/${String(i).padStart(3, '0')}.png`);
  glow(X, MFX - 40, 560, 460, '40,64,190', .14);
  X.save(); X.translate(MFX, 1067); X.scale(1, .12);
  const g = X.createRadialGradient(0, 0, 0, 0, 0, 240); g.addColorStop(0, 'rgba(0,0,0,.66)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  X.fillStyle = g; X.beginPath(); X.arc(0, 0, 240, 0, 7); X.fill(); X.restore();
  glow(X, MFX, 1062, 230, '70,100,255', .16, .14);
  const a = ramp(t, 0.0, 0.5, E.lin);
  X.save(); X.globalAlpha = a; X.drawImage(im, MX0, MY0, 732 * MS, 1100 * MS); X.restore();
}

// ---------- left column: brand, titles, end card, captions
function brand(t) {
  const a = ramp(t, .2, .8);
  txt(X, 'NEXORA', 96, 104, '400 34px BC', C.ink, { ls: 7, alpha: a });
  const w = tw(X, 'NEXORA', '400 34px BC', 7);
  txt(X, '×', 96 + w + 14, 103, '300 30px BC', C.gold, { alpha: a });
  txt(X, 'FOMO', 96 + w + 46, 104, '400 34px BC', C.ink, { ls: 7, alpha: a });
  txt(X, 'NOT FINANCIAL ADVICE', 96, 136, '400 19px PM', 'rgba(196,207,255,.45)', { ls: 2, alpha: a });
}
const TITLES = [
  { a: 0.60, b: 3.20, k: 'FOMO.FAMILY', l: ['Traders follow', 'traders.'] },
  { a: 3.35, b: 6.10, k: 'REAL-TIME ALERTS', l: ['See what the best', 'are buying.'] },
  { a: 6.25, b: 9.05, k: 'SOURCE: FOMO.FAMILY', big: '4,000,000+', l: ['people already', 'trade on FOMO.'] },
  { a: 9.35, b: 12.05, k: 'COMING SOON', l: ['NEXORA signals,', 'posted on FOMO.'], hot: 0 },
  { a: 12.25, b: 15.95, k: 'MANDY ON FOMO', l: ['Every trade.', 'Wins and losses.'], hot: 1 },
];
function titles(t) {
  for (const T of TITLES) {
    if (t < T.a - .05 || t > T.b + .3) continue;
    const ain = ramp(t, T.a, T.a + .45), aout = 1 - ramp(t, T.b, T.b + .3, E.lin), al = Math.min(ain, aout);
    const dy = (1 - ain) * 26;
    let y = T.big ? 330 : 390;
    txt(X, T.k, 96, y + dy, '400 26px BC', C.gold, { ls: 6, alpha: al });
    // gold rule grows
    X.save(); X.globalAlpha = al; X.fillStyle = C.warm; X.fillRect(96, y + 18 + dy, 56 * ramp(t, T.a + .1, T.a + .6), 3); X.restore();
    y += 34;
    if (T.big) {
      const n = Math.round(4000000 * ramp(t, T.a + .2, T.a + 1.2, E.o5));
      const s = n >= 4000000 ? '4,000,000+' : n.toLocaleString('en-US');
      y += 118; txt(X, s, 92, y + dy, '700 132px "Inter Display"', '#fff', { alpha: al, ls: -3, shadow: 'rgba(90,120,255,.55)', sb: 40 });
      y += 12;
    }
    T.l.forEach((s, i) => {
      const li = ramp(t, T.a + .08 + i * .12, T.a + .55 + i * .12);
      const hot = (T.hot === 0 && i === 0) || (T.hot === 1 && i === 1);
      txt(X, s, 94, y + 84 + i * 88 + (1 - li) * 22 + dy * .4, '700 78px "Inter Display"', hot ? C.gold : '#fff', { alpha: Math.min(li, aout), ls: -1.5 });
    });
  }
}
const CAPS = [];
function capsFrom(words, t0) {
  // split into one or two chunks at the comma/colon nearest the middle when long
  const s = words.map(w => w[0]).join(' ');
  CAPS.push([t0 + words[0][1] - .05, t0 + words[words.length - 1][2] + .1, s]);
}
function wrap(s, F, max) {
  const ws = s.split(' '), L = [];
  let cur = '';
  for (const w of ws) { const n = cur ? cur + ' ' + w : w; if (tw(X, n, F) > max && cur) { L.push(cur); cur = w; } else cur = n; }
  L.push(cur);
  if (L.length === 2) { // balance the two lines
    let best = null;
    for (let k = 1; k < ws.length; k++) { const a = ws.slice(0, k).join(' '), b = ws.slice(k).join(' '); const m = Math.max(tw(X, a, F), tw(X, b, F)); if (m <= max && (!best || m < best[0])) best = [m, [a, b]]; }
    if (best) return best[1];
  }
  return L;
}
function captions(t) {
  for (const [a, b, s] of CAPS) {
    if (t < a - .1 || t > b + .16) continue;
    const al = Math.min(ramp(t, a - .1, a + .08), 1 - ramp(t, b, b + .16, E.lin));
    const F = '600 38px Inter', L = wrap(s, F, 660), lh = 50;
    const w = Math.max(...L.map(l => tw(X, l, F))) + 52, h = L.length * lh + 22, x = 96, y = 1018 - h + (1 - al) * 8;
    X.save(); X.globalAlpha = al;
    X.fillStyle = 'rgba(4,7,20,.82)'; X.beginPath(); X.roundRect(x, y, w, h, 14); X.fill();
    X.strokeStyle = 'rgba(255,255,255,.08)'; X.lineWidth = 1; X.stroke(); X.restore();
    L.forEach((l, i) => txt(X, l, x + 26, y + 11 + lh / 2 + i * lh + 2, F, '#f5f7ff', { base: 'middle', alpha: al }));
  }
}
function endCard(t) {
  const a0 = END + .35;
  if (t < a0) return;
  const L = [['Signals from NEXORA.', '#fff'], ['Trades on @fomo.', C.gold]];
  txt(X, 'MANDY · AI WALLET INTELLIGENCE', 96, 352 + (1 - ramp(t, a0, a0 + .5)) * 20, '400 26px BC', C.gold, { ls: 6, alpha: ramp(t, a0, a0 + .5) });
  L.forEach(([s, col], i) => {
    const u = ramp(t, a0 + .1 + i * .22, a0 + .7 + i * .22);
    txt(X, s, 94, 466 + i * 90 + (1 - u) * 26, '700 74px "Inter Display"', col, { alpha: u, ls: -1.6 });
  });
  // pill
  const u = ramp(t, a0 + .7, a0 + 1.2, E.back), al = ramp(t, a0 + .7, a0 + 1.0);
  const s = 'MANDY ON FOMO · COMING SOON', F = '400 30px BC', w = tw(X, s, F, 5) + 56, h = 62, x = 96, y = 640;
  X.save(); X.globalAlpha = al; X.translate(x, y + h / 2); X.scale(lerp(.9, 1, u), lerp(.9, 1, u)); X.translate(-x, -(y + h / 2));
  X.strokeStyle = C.warm; X.lineWidth = 2; X.shadowColor = 'rgba(255,190,70,.5)'; X.shadowBlur = 18;
  X.beginPath(); X.roundRect(x, y, w, h, 31); X.stroke(); X.shadowBlur = 0;
  X.fillStyle = 'rgba(255,194,74,.08)'; X.fill(); X.restore();
  const pulse = .55 + .45 * Math.sin(t * 5);
  X.save(); X.globalAlpha = al; X.fillStyle = C.warm; X.beginPath(); X.arc(x + 30, y + h / 2, 6, 0, 7); X.fill(); X.restore();
  glow(X, x + 30, y + h / 2, 22, '255,194,74', .5 * al * pulse);
  txt(X, s, x + 48, y + h / 2 + 2, F, C.ink, { ls: 5, base: 'middle', alpha: al });
  txt(X, 'Not financial advice · FOMO is a third-party app (fomo.family)', 96, 770, '400 21px PM', 'rgba(196,207,255,.55)', { alpha: ramp(t, a0 + 1.0, a0 + 1.5) });
}

// ---------- highlights inside the phone screen (css page coords)
const HL = [
  { a: 10.30, b: 12.10, x: 10, y: 543, w: 370, h: 200, tag: 'SIGNALS FROM NEXORA' },
  { a: 13.05, b: 15.95, x: 10, y: 326, w: 370, h: 64, tag: '' },
  { a: 13.55, b: 15.95, x: 13, y: 479, w: 182, h: 39, tag: '' },
];
function highlights(t) {
  let html = '';
  for (const h of HL) {
    if (t < h.a || t > h.b + .3) continue;
    const u = ramp(t, h.a, h.a + .35, E.back), al = Math.min(ramp(t, h.a, h.a + .2), 1 - ramp(t, h.b, h.b + .3, E.lin));
    const k = lerp(1.08, 1, u);
    html += `<div style="left:${h.x}px;top:${h.y}px;width:${h.w}px;height:${h.h}px;opacity:${al};transform:scale(${k})"></div>`;
  }
  hl.innerHTML = html;
}

// ---------- callout outside the phone (left) pointing at the signal rows
function callout(t, P) {
  const h = HL[0];
  if (t < h.a + .15 || t > h.b + .3) return;
  const al = Math.min(ramp(t, h.a + .15, h.a + .5), 1 - ramp(t, h.b, h.b + .3, E.lin));
  // phone-space point (left edge of highlight, mid) -> screen (ignore 3D, close enough with small ry)
  const px = P.cx + (14 + h.x - 209) * P.s, py = P.cy + pageY(h.y + h.h / 2) * P.s;
  const x1 = px - 24, x0 = x1 - 90 * ramp(t, h.a + .15, h.a + .55);
  X.save(); X.globalAlpha = al; X.strokeStyle = C.warm; X.lineWidth = 2.5; X.beginPath(); X.moveTo(x0, py); X.lineTo(x1, py); X.stroke();
  X.fillStyle = C.warm; X.beginPath(); X.arc(x1, py, 5, 0, 7); X.fill(); X.restore();
  glow(X, x1, py, 20, '255,194,74', .6 * al);
}

// ---------- render
async function init() {
  for (const T of [[0.60, 'vo1_a'], [3.35, 'vo2_a'], [6.25, 'vo3_a'], [9.35, 'vo4_s23'], [12.25, 'vo5_a']]) {
    const d = await (await fetch(`/fomo/audio/vo/${T[1]}.json`)).json();
    capsFrom(d.words, T[0]);
  }
  await document.fonts.load('400 30px BC'); await document.fonts.load('400 20px PM'); await document.fonts.load('300 30px BC');
  await document.fonts.load('700 80px "Inter Display"'); await document.fonts.load('600 40px Inter');
  return { caps: CAPS.map(c => [+c[0].toFixed(2), +c[1].toFixed(2), c[2]]) };
}
async function render(f) {
  const t = f / FPS;
  drawBg(t);
  // screens
  const fa = Math.min(282, f), fb = clamp(Math.round((t - SW) * FPS), 0, 282);
  const jobs = [];
  const sw = ramp(t, SW, SW2, E.io3);
  if (sw < 1) jobs.push(setSrc(ia, `/fomo/screen_fomo/f_${String(fa).padStart(4, '0')}.jpg`));
  if (sw > 0) jobs.push(setSrc(ib, `/fomo/screen_nx/f_${String(fb).padStart(4, '0')}.jpg`));
  pa.style.display = sw < 1 ? 'block' : 'none'; pb.style.display = sw > 0 ? 'block' : 'none';
  pa.style.transform = `translateX(${-390 * sw}px)`; pa.style.filter = `brightness(${1 - .45 * sw})`;
  pb.style.transform = `translateX(${390 * (1 - sw)}px)`;
  urlb.style.opacity = 1 - ramp(t, SW, SW + .2, E.lin);
  urlb.style.transform = `translateY(${ramp(t, SW, SW + .3) * 80}px)`;
  // tap ring on the screen just before the switch (thumb flick)
  const tu = (t - (SW - .28)) / .5;
  tap.style.opacity = tu > 0 && tu < 1 ? (1 - tu) * .9 : 0;
  if (tu > 0 && tu < 1) { tap.style.left = (330 - 220 * E.o3(tu)) + 'px'; tap.style.top = '560px'; tap.style.transform = `scale(${.7 + .3 * tu})`; }
  highlights(t);
  const P = pose(t);
  phone.style.transform = `translate(${P.cx - 209}px,${P.cy - 436}px) perspective(1800px) rotateX(${P.rx}deg) rotateY(${P.ry}deg) rotateZ(${P.rz}deg) scale(${P.s})`;
  // foreground canvas
  X.clearRect(0, 0, W, H);
  // phone glow on the floor
  glow(X, P.cx, 1000, 300, '70,100,255', .12 * ramp(t, .4, 1.2), .12);
  await mandy(t);
  brand(t);
  const endA = 1 - ramp(t, END, END + .3, E.lin);
  X.save(); X.globalAlpha = endA; titles(t); X.restore();
  endCard(t);
  callout(t, P);
  captions(t);
  // fade from/to black
  const fin = 1 - ramp(t, 0, .35, E.lin), fout = ramp(t, DUR - .45, DUR, E.lin);
  if (fin > 0 || fout > 0) { X.fillStyle = `rgba(0,0,0,${Math.max(fin, fout)})`; X.fillRect(0, 0, W, H); }
  await Promise.all(jobs);
  return true;
}
window.init = init; window.render = render;
