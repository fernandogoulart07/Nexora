'use strict';
// ============================================================================================
// Peças comuns dos curtas de 14–15 s (Find · Check · Buy e os seguintes): ritmo de 120 BPM, cortes e pós "After Effects".
// Carregar depois do lib.js. Cada filme define FX (clarões, zooms, chicotes, glitches, vazamentos) e chama shortR(cena).
// ============================================================================================
const ALTG = '#38ff93', GOLD = '#ffc56e', VIO = '#a77bff', RED = '#ff5470', CYAN = '#5ad8ff',
  DIM = 'rgba(160,175,215,.66)', HAIR = 'rgba(210,222,255,.10)';
const SC = mk(W, H), SCX = SC.getContext('2d');
const P1 = mk(W, H), P1X = P1.getContext('2d');
const P2 = mk(W, H), P2X = P2.getContext('2d');
let BOK = [], GRAIN = [];
function on(g, fn) { const keep = X; X = g; try { fn(); } finally { X = keep; } }
const k$ = v => v >= 1e6 ? '$' + (v / 1e6).toFixed(1) + 'M' : v >= 1e4 ? '$' + (v / 1e3).toFixed(1).replace(/\.0$/, '') + 'K' : v >= 1e3 ? '$' + (v / 1e3).toFixed(1) + 'K' : '$' + Math.round(v);
const ein = k => k * k * k;
const eback = k => 1 + 2.4 * Math.pow(k - 1, 3) + 1.4 * Math.pow(k - 1, 2);
const pop = (t, t0, d = .35) => eback(clamp((t - t0) / d));
const FR = t => Math.round(t * 30);
const impulse = (t, t0, tau) => t < t0 ? 0 : Math.exp(-(t - t0) / tau);
const bump = (t, a, b, p = .5) => { const k = seg(t, a, b); if (k <= 0 || k >= 1) return 0; return k < p ? k / p : (1 - k) / (1 - p); };
const hexA = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };

// ---------------------------------------------------------------- peças
function cursorArrow(x, y, a, press = 0) {
  if (a <= 0) return; const s = 1.15 * (1 - .12 * press);
  X.save(); X.globalAlpha = a; X.translate(x, y); X.scale(s, s);
  X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = 12; X.shadowOffsetY = 4;
  X.beginPath(); X.moveTo(0, 0); X.lineTo(0, 30); X.lineTo(8, 23); X.lineTo(13.5, 35); X.lineTo(18.5, 32.5); X.lineTo(13, 21); X.lineTo(23, 21); X.closePath();
  X.fillStyle = '#fff'; X.fill(); X.shadowColor = 'transparent'; X.strokeStyle = '#0a0f24'; X.lineWidth = 1.6; X.stroke();
  X.restore();
}
// cursor que vai de (x0,y0) até (x1,y1) entre ta e tb e clica em tc
function cursorTo(t, x0, y0, x1, y1, ta, tb, tc, tOut, col = GOLD) {
  const k = eio(seg(t, ta, tb)), a = seg(t, ta - .06, ta + .04) * (1 - seg(t, tOut, tOut + .1));
  cursorArrow(lerp(x0, x1, k), lerp(y0, y1, k), a, fade(t, tc - .04, tc, tc + .06, tc + .18));
  tap(x1, y1, t, tc, {c: col});
}
// título de etapa: número vazado grande + nome com máscara + traço
function stepHead(t, t0, t1, num, title, sub, accent = GOLD, x = 110, y = 236) {
  if (t < t0 - .01 || t > t1 + .35) return;
  const kin = seg(t, t0, t0 + .45), kout = eio(seg(t, t1, t1 + .3)), a = 1 - kout; y -= 40 * kout;
  X.save(); X.globalAlpha = a;
  X.font = '300 168px BC'; X.letterSpacing = '6px'; X.textBaseline = 'alphabetic';
  X.save(); X.beginPath(); X.rect(x - 10, y - 160, 330, 176); X.clip();
  X.strokeStyle = 'rgba(190,205,255,.55)'; X.lineWidth = 1.6; X.strokeText(num, x, y + (1 - eoutq(kin)) * 170);
  X.restore(); X.restore();
  txt(title, x + 4, y + 66, {f: 'BC', w: 500, size: 50, ls: 7, c: '#f4f6ff', a, mask: seg(t, t0 + .12, t0 + .5), glow: 'rgba(120,150,255,.35)', gb: 18});
  const lw = 220 * eoutq(seg(t, t0 + .25, t0 + .7));
  X.save(); X.globalAlpha = a; X.fillStyle = accent; X.fillRect(x + 4, y + 92, lw, 2); X.restore();
  txt(sub, x + 4, y + 128, {size: 15, ls: 5, c: 'rgba(205,215,240,.7)', a: a * seg(t, t0 + .35, t0 + .7)});
}
function chip(x, y, label, val, a, o = {}) {
  if (a <= 0) return 0;
  const lo = {size: 12, ls: 3.5}, vo = {f: 'BC', w: 500, size: o.vs || 26, ls: 1};
  const w = o.w || Math.max(measure(label, lo), measure(val, vo)) + 36, h = o.h || 66;
  X.save(); X.globalAlpha = a; rrect(x, y, w, h, 10);
  X.fillStyle = o.fill || 'rgba(8,12,30,.82)'; X.fill(); X.strokeStyle = o.border || 'rgba(160,180,255,.3)'; X.lineWidth = 1; X.stroke(); X.restore();
  txt(label, x + 18, y + 24, {...lo, c: DIM, a});
  txt(val, x + 18, y + h - 12, {...vo, c: o.c || '#f4f6ff', a});
  return w;
}
function ringArc(cx, cy, r, p, a, c = GOLD, w = 6) {
  X.save(); X.globalAlpha = a; X.lineCap = 'round';
  X.strokeStyle = 'rgba(160,180,255,.14)'; X.lineWidth = w; X.beginPath(); X.arc(cx, cy, r, 0, 7); X.stroke();
  X.strokeStyle = c; X.shadowColor = c; X.shadowBlur = 16; X.beginPath(); X.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p); X.stroke();
  X.restore();
}
function pill(cx, cy, label, a, col, o = {}) {
  if (a <= 0) return 0;
  const so = {size: o.size || 12, ls: o.ls ?? 3, w: o.w || 400};
  const w = measure(label, so) + (o.pad || 30), h = o.h || 30;
  X.save(); X.globalAlpha = a; rrect(cx - w / 2, cy - h / 2, w, h, h / 2); X.fillStyle = hexA(col, o.fa ?? .16); X.fill();
  X.strokeStyle = hexA(col, o.sa ?? .55); X.lineWidth = 1; X.stroke(); X.restore();
  txt(label, cx, cy + so.size * .36, {...so, c: o.c || col, align: 'center', a});
  return w;
}
function checkMark(x, y, k, col = ALTG, r = 13) {
  X.save(); X.strokeStyle = k > 0 ? col : 'rgba(160,180,255,.3)'; X.lineWidth = 2; X.beginPath(); X.arc(x, y, r, 0, 7); X.stroke();
  if (k > 0) { const p = eoutq(k); X.strokeStyle = col; X.lineWidth = 3; X.lineCap = 'round'; X.shadowColor = col; X.shadowBlur = 10; X.beginPath();
    X.moveTo(x - 7, y); X.lineTo(x - 7 + 5 * Math.min(1, p * 2), y + 5 * Math.min(1, p * 2)); if (p > .5) X.lineTo(x - 2 + 9 * (p - .5) * 2, y + 5 - 13 * (p - .5) * 2); X.stroke(); }
  X.restore();
}
// carimbo: entra grande e bate (ks 0→1)
function stamp(cx, cy, text, col, ks, a = 1, o = {}) {
  if (ks <= 0) return;
  const sc = lerp(o.from || 1.9, 1, eoutq(ks)), size = o.size || 40, so = {f: 'BC', w: 500, size, ls: o.ls ?? 6};
  const w = measure(text, so) + (o.pad || 70), h = size * 2.3;
  X.save(); X.translate(cx, cy); X.rotate(o.rot ?? -.09); X.scale(sc, sc); X.globalAlpha = a * ks;
  rrect(-w / 2, -h / 2, w, h, 12); X.fillStyle = o.bg || 'rgba(20,10,14,.62)'; X.fill();
  X.shadowColor = col; X.shadowBlur = 26; X.strokeStyle = col; X.lineWidth = 3.5; X.stroke(); X.shadowColor = 'transparent';
  if (o.double) { rrect(-w / 2 + 8, -h / 2 + 8, w - 16, h - 16, 8); X.lineWidth = 1.2; X.stroke(); }
  X.restore();
  X.save(); X.translate(cx, cy); X.rotate(o.rot ?? -.09); X.scale(sc, sc);
  txt(text, 0, size * .36, {...so, c: col, align: 'center', a: a * ks, glow: hexA(col, .6), gb: 16});
  X.restore();
}
// aviso flutuante (CA copiado etc.)
function toast(t, t0, t1, x, y, label, val, col = ALTG, w = 470) {
  const kt = seg(t, t0, t0 + .18), ta = kt * (1 - seg(t, t1, t1 + .1)); if (ta <= 0) return;
  const ty = y + (1 - eoutq(kt)) * 26, th = 66;
  X.save(); X.globalAlpha = ta; X.shadowColor = hexA(col, .6); X.shadowBlur = 34; rrect(x, ty, w, th, 33); X.fillStyle = 'rgba(10,16,34,.94)'; X.fill(); X.shadowColor = 'transparent';
  X.strokeStyle = hexA(col, .95); X.lineWidth = 2; X.stroke(); X.restore();
  txt('✓', x + 30, ty + 44, {size: 26, w: 700, c: col, a: ta});
  txt(label, x + 66, ty + 42, {f: 'BC', w: 600, size: 26, ls: 3, c: '#f4f6ff', a: ta});
  if (val) txt(val, x + w - 28, ty + 41, {f: 'Inter', size: 17, ls: 1, c: hexA(col, .85), a: ta, align: 'right'});
}
// partículas + onda de choque
function burst(t, t0, cx, cy, cols, seed = 777, o = {}) {
  const kp = seg(t, t0, t0 + (o.d || 1.1)); if (kp <= 0 || kp >= 1) return;
  X.save(); X.globalCompositeOperation = 'lighter';
  const r = rnd(seed);
  for (let i = 0; i < (o.n || 70); i++) { const q = r() * Math.PI * 2, v = (o.v0 || 260) + r() * (o.v1 || 520), d = v * eout(kp);
    dot(cx + Math.cos(q) * d, cy + Math.sin(q) * d * .8, 1.5 + r() * 3.5, cols[Math.floor(r() * cols.length)], (1 - kp) * (.5 + .5 * r())); }
  X.strokeStyle = hexA(o.ring || cols[0], .6 * (1 - kp)); X.lineWidth = 3; X.beginPath(); X.ellipse(cx, cy, (o.rx || 700) * eout(kp), (o.ry || 520) * eout(kp), 0, 0, 7); X.stroke();
  X.restore();
}
function simTag(t, a0, a1, label = 'ILLUSTRATIVE SIMULATION  ·  SIMULATED DATA') {
  const a = fade(t, a0, a0 + .5, a1 - .3, a1) * .9; if (a <= 0) return;
  txt(label, W - 56, H - 44, {size: 12, ls: 4, c: 'rgba(255,216,172,.62)', align: 'right', a});
}
// fundo: base + brilho da cena + bokeh com paralaxe (cols: cor de cada disco por tipo)
function shortBg(t, rgb, hx, hy, k = 1, cols = ['110,140,255', '255,197,110', '110,140,255']) {
  background(t, k, hx, hy, .55, rgb);
  X.save(); X.globalCompositeOperation = 'lighter';
  for (const b of BOK) {
    const x = ((b.x + t * b.v * 40) % (W + 200)) - 100, y = b.y + Math.sin(t * b.f + b.p) * 12;
    const col = b.w ? cols[1] : b.g ? cols[2] : cols[0];
    const g = X.createRadialGradient(x, y, 0, x, y, b.r); g.addColorStop(0, `rgba(${col},${b.a * k})`); g.addColorStop(1, `rgba(${col},0)`);
    X.fillStyle = g; X.fillRect(x - b.r, y - b.r, b.r * 2, b.r * 2);
  }
  X.restore();
}
// abertura: risco anamórfico, NEXORA com glitch letra a letra, linha de baixo e atravessa (zoom) em zoom1
function logoIntro(t, sub, o = {}) {
  if (t > 1.05) return;
  const ks = seg(t, 0, .28), sa = (1 - seg(t, .2, .7)) * .9, rgb = o.rgb || '120,150,255';
  if (sa > 0) {
    const w = 2400 * eoutq(ks);
    X.save(); X.globalCompositeOperation = 'lighter';
    let g = X.createLinearGradient(960 - w / 2, 0, 960 + w / 2, 0); g.addColorStop(0, `rgba(${rgb},0)`); g.addColorStop(.5, `rgba(225,230,255,${sa})`); g.addColorStop(1, `rgba(${rgb},0)`);
    X.fillStyle = g; X.fillRect(960 - w / 2, 578, w, 3);
    g = X.createLinearGradient(0, 520, 0, 640); g.addColorStop(0, `rgba(${rgb},0)`); g.addColorStop(.5, `rgba(${rgb},${sa * .3})`); g.addColorStop(1, `rgba(${rgb},0)`);
    X.fillStyle = g; X.fillRect(960 - w / 2, 520, w, 120);
    X.restore();
  }
  const kz = seg(t, ...E.zoom1), s = 1 + 9 * ein(kz), la = 1 - seg(t, .86, 1.0);
  if (la <= 0) return;
  X.save(); X.translate(960, 560); X.scale(s, s); X.translate(-960, -560);
  const word = 'NEXORA', fo = {f: 'BC', w: 300, size: 156, ls: 46};
  X.font = `${fo.w} ${fo.size}px ${fo.f}`; X.letterSpacing = fo.ls + 'px';
  const tot = X.measureText(word).width; let x = 960 + 23 - tot / 2;
  const r = rnd(FR(t) * 7 + 3), k = seg(t, .04, .42);
  for (let i = 0; i < word.length; i++) {
    const ch = word[i], wch = X.measureText(ch).width;
    const jit = Math.pow(1 - k, 2), dx = (r() - .5) * 160 * jit, dy = (r() - .5) * 26 * jit;
    if (r() > jit * .7 && t > .03 + i * .025) txt(ch, x + dx, 615 + dy, {...fo, ls: 0, c: '#f4f6ff', a: la, glow: `rgba(${rgb},.55)`, gb: 34});
    x += wch;
  }
  if (o.tag) txt(o.tag, 966 + (o.tagls ?? 16) / 2, o.tagY || 470, {f: 'BC', w: 500, size: o.tags || 30, ls: o.tagls ?? 16, c: o.tagc || GOLD, align: 'center', a: la * seg(t, .2, .4), mask: seg(t, .2, .45), glow: hexA(o.tagc || GOLD, .5), gb: 20});
  txt(sub, 966, o.subY || 678, {size: 19, ls: 12, c: 'rgba(220,228,250,.75)', align: 'center', a: la * seg(t, .36, .6), mask: seg(t, .36, .62)});
  X.restore();
}
// palavras do fim, uma por batida (escala e brilho)
function endWords(t, words, times, cols, y = 666, o = {}) {
  const fo = {f: 'BC', w: 500, size: o.size || 78, ls: 10}, gap = o.gap || 46;
  const ws = words.map(w => measure(w, fo)), tot = ws.reduce((a, b) => a + b, 0) + gap * (words.length - 1); let x = 960 - tot / 2;
  words.forEach((w, i) => {
    const t0 = times[i], k = seg(t, t0, t0 + .12), sc = lerp(1.45, 1, eoutq(seg(t, t0, t0 + .22)));
    X.save(); X.translate(x + ws[i] / 2, y - 26); X.scale(sc, sc); X.translate(-(x + ws[i] / 2), -(y - 26));
    txt(w, x, y, {...fo, c: cols[i], a: k, glow: cols[i] === '#f4f6ff' ? 'rgba(120,150,255,.4)' : hexA(cols[i], .6), gb: 22});
    X.restore(); x += ws[i] + gap;
  });
}
function lightSweep(t, t0, t1, y, h = 140) {
  const kw = seg(t, t0, t1); if (kw <= 0 || kw >= 1) return;
  X.save(); X.globalCompositeOperation = 'lighter'; const x = lerp(420, 1600, eio(kw));
  const g = X.createLinearGradient(x - 140, 0, x + 140, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(200,215,255,.22)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  X.fillStyle = g; X.fillRect(x - 140, y - h * .8, 280, h); X.restore();
}

// ---------------------------------------------------------------- celular (maquete estilizada)
const PH = {w: 440, h: 880};
function msgBubble(x, y, w, h, a, fill = '#1a2338') { X.save(); X.globalAlpha = a; rrect(x, y, w, h, 18); X.fillStyle = fill; X.fill(); X.restore(); }
// desenha o aparelho centrado na origem; o.head(sx, sy, sw) desenha o cabeçalho; screen(sx, sy, sw, sh) o conteúdo (já recortado)
function phoneShell(t, o, screen) {
  const x0 = -PH.w / 2, y0 = -PH.h / 2;
  X.shadowColor = o.glow || 'rgba(120,150,255,.28)'; X.shadowBlur = 90; rrect(x0, y0, PH.w, PH.h, 60); X.fillStyle = '#05070d'; X.fill(); X.shadowColor = 'transparent';
  const rim = X.createLinearGradient(x0, y0, x0 + PH.w, y0 + PH.h); rim.addColorStop(0, 'rgba(220,230,255,.55)'); rim.addColorStop(.5, 'rgba(120,140,190,.2)'); rim.addColorStop(1, 'rgba(220,230,255,.4)');
  X.strokeStyle = rim; X.lineWidth = 2.2; X.stroke();
  const sx = x0 + 12, sy = y0 + 12, sw = PH.w - 24, sh = PH.h - 24;
  X.save(); rrect(sx, sy, sw, sh, 50); X.clip();
  let g = X.createLinearGradient(0, sy, 0, sy + sh); g.addColorStop(0, o.bg0 || '#0e1528'); g.addColorStop(1, o.bg1 || '#0a0f1e'); X.fillStyle = g; X.fillRect(sx, sy, sw, sh);
  const top = o.top ?? 118, bot = o.bot ?? 0;
  X.save(); X.beginPath(); X.rect(sx, sy + top, sw, sh - top - bot); X.clip();
  screen(sx, sy + top, sw, sh - top - bot);
  X.restore();
  if (o.foot) o.foot(sx, sy + sh - bot, sw, bot);
  X.fillStyle = o.headBg || 'rgba(14,21,40,.97)'; X.fillRect(sx, sy, sw, top);
  txt('9:41', sx + 44, sy + 34, {f: 'Inter', w: 600, size: 16, c: '#fff'});
  X.fillStyle = '#fff'; for (let i = 0; i < 4; i++) X.fillRect(sx + sw - 92 + i * 7, sy + 30 - i * 3, 4.5, 6 + i * 3); rrect(sx + sw - 56, sy + 20, 30, 15, 4); X.strokeStyle = '#fff'; X.lineWidth = 1.3; X.stroke(); X.fillRect(sx + sw - 53, sy + 23, 20, 9);
  rrect(-60, sy + 12, 120, 30, 15); X.fillStyle = '#000'; X.fill();
  if (o.head) o.head(sx, sy, sw);
  if (top > 60) { X.fillStyle = 'rgba(255,255,255,.07)'; X.fillRect(sx, sy + top - 1, sw, 1); }
  if (o.over) o.over(sx, sy, sw, sh);
  g = X.createLinearGradient(sx, sy, sx + sw, sy + sh); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.42, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.05)'); g.addColorStop(.58, 'rgba(255,255,255,0)');
  X.fillStyle = g; X.fillRect(sx, sy, sw, sh);
  X.restore();
}
// entrada em "3D" (rotação + inclinação + mola) e soco de escala
function phonePlace(t, cx, cy, t0, t1, punch, fn) {
  const ke = clamp((t - t0) / (t1 - t0)), kb = eback(ke), kf = eoutq(ke), rot = (1 - kf) * .55;
  X.save(); X.translate(cx, cy + (1 - kb) * 720); X.rotate(-rot * .35); X.transform(Math.cos(rot), Math.sin(rot) * .18, 0, 1, 0, 0); X.scale(punch * 1.02, punch * 1.02);
  X.globalAlpha = seg(t, t0, t0 + .12);
  fn();
  X.restore();
}
function finger(t, x, y, ta, tb, tTap, tOut, col = ALTG) {
  if (t < ta || t > tOut) return;
  const kf = eoutq(seg(t, ta, tb));
  X.save(); X.globalAlpha = .55 * kf * (1 - seg(t, tOut - .3, tOut)); X.fillStyle = 'rgba(255,255,255,.9)'; X.beginPath(); X.arc(x, y + (1 - kf) * 50, 22 - 4 * seg(t, tTap - .05, tTap), 0, 7); X.fill(); X.restore();
  tap(x, y, t, tTap, {c: col});
}
function avatar(img, x, y, r, ring) {
  X.save(); X.beginPath(); X.arc(x, y, r, 0, 7); X.fillStyle = '#0b0d14'; X.fill(); X.clip();
  if (img) { const s = Math.max(2 * r / img.width, 2 * r / img.height); X.drawImage(img, x - img.width * s / 2, y - img.height * s / 2, img.width * s, img.height * s); }
  X.restore();
  if (ring) { X.save(); X.strokeStyle = ring; X.lineWidth = 2; X.beginPath(); X.arc(x, y, r + 2, 0, 7); X.stroke(); X.restore(); }
}
// rosto da Mandy (quadro parado do loop "present", recortado no rosto)
let MFACE = null;
async function loadFace() {
  const im = await createImageBitmap(await (await fetch('../mandy/present/090.png')).blob());
  const c = mk(300, 300), g = c.getContext('2d');   // quadro do busto 689×804: rosto em x≈150–340, y≈10–180
  g.drawImage(im, 140, 0, 210, 210, 0, 0, 300, 300); MFACE = c;
}

// ---------------------------------------------------------------- pós (FX = {flash:[[t,st]], zoom:[[a,b,amt]], whip:[[a,b]], glitch:[[t,st]], leak:[[t,rgb,dir,am]]})
function fxAt(t) {
  let sx = 0, sy = 0, ca = 0, fl = 0;
  for (const [t0, st] of TL.hits) { const i = impulse(t, t0, .11); sx += 16 * st * i * Math.sin((t - t0) * 2 * Math.PI * 21); sy += 12 * st * i * Math.cos((t - t0) * 2 * Math.PI * 17); ca += 9 * st * impulse(t, t0, .09); }
  for (const [t0, st] of FX.flash) fl += st * (t < t0 ? bump(t, t0 - .06, t0 + .001, 1) * .5 : impulse(t, t0, .09));
  let zb = 0; for (const [a, b, am] of FX.zoom) zb = Math.max(zb, bump(t, a, b, .8) * am);
  let db = 0; for (const [a, b] of FX.whip) db = Math.max(db, bump(t, a, b) * 150);
  ca += 10 * zb + db / 14;
  let gl = t < .38 ? 1 - t / .38 : 0; for (const [t0, st] of FX.glitch) gl = Math.max(gl, bump(t, t0, t0 + .1, .2) * st);
  return {sx, sy, ca, fl: Math.min(1, fl), zb, db, gl};
}
function radialBlur(src, amt) {
  const n = 9; X.drawImage(src, 0, 0);
  for (let i = 1; i < n; i++) { const s = 1 + amt * .32 * i / n; X.globalAlpha = 1 / (i + 1); X.drawImage(src, 960 - 960 * s, 540 - 540 * s, W * s, H * s); }
  X.globalAlpha = 1;
}
function dirBlur(src, px) { const n = 10; for (let i = 0; i < n; i++) { X.globalAlpha = 1 / (i + 1); X.drawImage(src, (i / (n - 1) - .5) * px, 0); } X.globalAlpha = 1; }
function chroma(amt) {
  P1X.globalCompositeOperation = 'copy'; P1X.drawImage(XMAIN.canvas, 0, 0); P1X.globalCompositeOperation = 'source-over';
  X.fillStyle = '#000'; X.fillRect(0, 0, W, H); X.globalCompositeOperation = 'lighter';
  for (const [c, dx] of [['#ff0000', -amt], ['#00ff00', 0], ['#0000ff', amt]]) {
    P2X.globalCompositeOperation = 'copy'; P2X.drawImage(P1, 0, 0);
    P2X.globalCompositeOperation = 'multiply'; P2X.fillStyle = c; P2X.fillRect(0, 0, W, H);
    X.drawImage(P2, dx, dx * .25);
  }
  X.globalCompositeOperation = 'source-over'; P2X.globalCompositeOperation = 'source-over';
}
function glitch(t, k, cols = ['#2445ff', '#38ff93']) {
  P1X.globalCompositeOperation = 'copy'; P1X.drawImage(XMAIN.canvas, 0, 0); P1X.globalCompositeOperation = 'source-over';
  const r = rnd(FR(t) * 13 + 5), n = 4 + Math.floor(10 * k);
  for (let i = 0; i < n; i++) {
    const y = r() * H, h = 6 + r() * 60 * k, dx = (r() - .5) * 220 * k;
    X.drawImage(P1, 0, y, W, h, dx, y, W, h);
    if (r() < .35) { X.save(); X.globalCompositeOperation = 'lighter'; X.globalAlpha = .18 * k; X.fillStyle = r() < .5 ? cols[0] : cols[1]; X.fillRect(0, y, W, h * .4); X.restore(); }
  }
}
function leak(t) {
  X.save(); X.globalCompositeOperation = 'lighter';
  for (const [t0, rgb, dir, am] of FX.leak) {
    const k = seg(t, t0 - .15, t0 + .55); if (k <= 0 || k >= 1) continue;
    const a = Math.sin(Math.PI * k) * am, x = dir > 0 ? lerp(-300, 2200, k) : lerp(2200, -300, k), y = 300 + 200 * Math.sin(k * 3);
    const g = X.createRadialGradient(x, y, 0, x, y, 900); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
    X.fillStyle = g; X.fillRect(0, 0, W, H);
  }
  X.restore();
}
// quadro completo: cena em SC → tremida/blur → glitch → cromática → vazamentos → clarão → vinheta → grão → fades
function shortR(t, scene, post) {
  X = XMAIN; X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.filter = 'none'; X.globalCompositeOperation = 'source-over';
  on(SCX, () => { X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; scene(t); });
  const f = fxAt(t);
  X.fillStyle = '#000'; X.fillRect(0, 0, W, H);
  X.save(); X.translate(f.sx, f.sy);
  if (f.zb > .01) radialBlur(SC, f.zb); else if (f.db > 1) dirBlur(SC, f.db); else X.drawImage(SC, 0, 0);
  X.restore();
  if (f.gl > .02) glitch(t, f.gl, FX.gcols);
  if (f.ca > .6) chroma(Math.min(22, f.ca));
  leak(t);
  if (f.fl > .01) { X.save(); X.globalCompositeOperation = 'lighter'; X.fillStyle = `rgba(235,240,255,${f.fl})`; X.fillRect(0, 0, W, H); X.restore(); }
  vignette(.5);
  if (post) post(t);       // por cima da pós (legendas)
  X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = .07; X.drawImage(GRAIN[FR(t) % GRAIN.length], 0, 0, W, H); X.restore();
  const dark = Math.max(1 - seg(t, 0, .06), seg(t, TL.duration - .35, TL.duration)); if (dark > 0) { X.fillStyle = `rgba(0,0,0,${dark})`; X.fillRect(0, 0, W, H); }
}
async function initShort() {
  await loadCommon();
  for (const f of ['600 22px Inter', '700 22px Inter', '400 22px Inter', '500 22px Inter']) await document.fonts.load(f);
  const rb = rnd(99); BOK = Array.from({length: 26}, () => ({x: rb() * W, y: rb() * H, r: 30 + rb() * 110, a: .025 + rb() * .05, v: .2 + rb() * .8, f: .3 + rb(), p: rb() * 7, w: rb() < .25, g: rb() < .6}));
  const rg = rnd(5); GRAIN = Array.from({length: 6}, () => { const c = mk(480, 270), g = c.getContext('2d'), im = g.createImageData(480, 270);
    for (let i = 0; i < im.data.length; i += 4) { const n = 128 + (rg() - .5) * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = n; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); return c; });
}
async function loadBitmap(p) { return createImageBitmap(await (await fetch(p)).blob()); }
