'use strict';
// Biblioteca comum dos três filmes (vem do filme da Elysium): utilidades, texto, painéis, bolhas, Mandy, fundo, legendas e lockup.
const W = window.FW || 1920, H = window.FH || 1080;   // um filme vertical define FW/FH antes de carregar
const cv = document.getElementById('c'); const XMAIN = cv.getContext('2d'); let X = XMAIN;
const COL = {bg:'#030409', navy:'#0a1233', cob:'#2445ff', cob2:'#4f6dff', cob3:'#8fa3ff', ink:'#e6ebf7', silver:'#c8d0e0',
  dim:'#8d97ad', gold:'#ffc56e', warm:'#ffd8ac', amber:'#f0a83c', cool:'#9aa6bf'};
let TL, E, MM;

// ---------------------------------------------------------------- utilidades
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;      // cúbica entra/sai
const eout = k => 1 - Math.pow(1 - k, 3);
const eoutq = k => 1 - Math.pow(1 - k, 5);
const sine = k => .5 - .5 * Math.cos(Math.PI * k);
const fade = (t, a, b, c, d) => Math.min(seg(t, a, b), 1 - seg(t, c, d));       // entra a→b, sai c→d
const fmt = (v, d = 1) => v.toLocaleString('en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
function rnd(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function mk(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

// texto com espaçamento, máscara e opacidade
function txt(s, x, y, o = {}) {
  const a = o.a ?? 1; if (a <= 0.002) return 0;
  X.save();
  X.font = `${o.w || 400} ${o.size || 20}px ${o.f || 'PM'}`;
  X.letterSpacing = (o.ls || 0) + 'px';
  X.textAlign = o.align || 'left'; X.textBaseline = o.base || 'alphabetic';
  X.globalAlpha = a; X.fillStyle = o.c || COL.ink;
  const wd = X.measureText(s).width;
  if (o.mask !== undefined) {           // máscara curta: o texto sobe pronto dentro de uma janela
    const p = eoutq(clamp(o.mask)); const sz = o.size || 20;
    let x0 = x; if (X.textAlign === 'center') x0 = x - wd / 2; else if (X.textAlign === 'right') x0 = x - wd;
    X.beginPath(); X.rect(x0 - 12, y - sz * 1.05, wd + 30, sz * 1.42); X.clip();
    y += (1 - p) * sz * 1.1;
  }
  if (o.glow) { X.shadowColor = o.glow; X.shadowBlur = o.gb || 18; }
  X.fillText(s, x, y);
  X.restore();
  return wd;
}
function measure(s, o) { X.save(); X.font = `${o.w || 400} ${o.size || 20}px ${o.f || 'PM'}`; X.letterSpacing = (o.ls || 0) + 'px'; const w = X.measureText(s).width; X.restore(); return w; }
function rrect(x, y, w, h, r) { X.beginPath(); X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r); X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r); X.arcTo(x, y, x + w, y, r); X.closePath(); }
// painel de vidro escuro com filete de luz no topo (identidade do site)
function panel(x, y, w, h, a, o = {}) {
  if (a <= 0.002) return;
  X.save(); X.globalAlpha = a;
  X.shadowColor = 'rgba(0,0,0,.65)'; X.shadowBlur = 50; X.shadowOffsetY = 24;
  rrect(x, y, w, h, o.r ?? 10);
  const g = X.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, o.g0 || 'rgba(14,20,44,.86)'); g.addColorStop(1, o.g1 || 'rgba(6,9,22,.9)');
  X.fillStyle = g; X.fill();
  X.shadowColor = 'transparent';
  X.strokeStyle = o.border || 'rgba(160,180,255,.22)'; X.lineWidth = 1; X.stroke();
  const gl = X.createLinearGradient(x, 0, x + w, 0); gl.addColorStop(0, 'rgba(143,163,255,0)'); gl.addColorStop(.5, o.top || 'rgba(190,205,255,.55)'); gl.addColorStop(1, 'rgba(143,163,255,0)');
  X.fillStyle = gl; X.fillRect(x + 12, y, w - 24, 1);
  X.restore();
}

// ---------------------------------------------------------------- bolhas (sprites de vidro)
const SPR = {};
function sprite(core, hi, rim) {
  const S = 256, c = mk(S, S), g = c.getContext('2d'), r = S / 2 - 2;
  // volume translúcido
  let gr = g.createRadialGradient(S * .42, S * .36, r * .05, S / 2, S / 2, r);
  gr.addColorStop(0, hi); gr.addColorStop(.45, core); gr.addColorStop(.86, rim); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.beginPath(); g.arc(S / 2, S / 2, r, 0, 7); g.fill();
  // aro fino
  g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 3; g.beginPath(); g.arc(S / 2, S / 2, r * .93, 0, 7); g.stroke();
  // reflexo pequeno
  gr = g.createRadialGradient(S * .38, S * .3, 0, S * .38, S * .3, r * .32);
  gr.addColorStop(0, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.beginPath(); g.ellipse(S * .38, S * .3, r * .3, r * .2, -.5, 0, 7); g.fill();
  return c;
}
function glowSprite(rgb) {
  const S = 256, c = mk(S, S), g = c.getContext('2d');
  const gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
  gr.addColorStop(0, `rgba(${rgb},.55)`); gr.addColorStop(.35, `rgba(${rgb},.18)`); gr.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, S, S); return c;
}
function bubble(kind, x, y, r, a = 1, glow = .6) {
  if (a <= 0.003 || r <= 0.05) return;
  X.save(); X.globalAlpha = a * glow; X.globalCompositeOperation = 'lighter';
  const gs = SPR['g_' + kind]; X.drawImage(gs, x - r * 2.5, y - r * 2.5, r * 5, r * 5);
  X.globalCompositeOperation = 'source-over'; X.globalAlpha = a;
  X.drawImage(SPR[kind], x - r, y - r, r * 2, r * 2);
  X.restore();
}
function dot(x, y, r, color, a) { if (a <= 0.003) return; X.save(); X.globalAlpha = a; X.fillStyle = color; X.beginPath(); X.arc(x, y, r, 0, 7); X.fill(); X.restore(); }

// ---------------------------------------------------------------- Mandy (quadros do loop, recorte do site)
const IMG = new Map();
function framePath(pose, i) { return `../mandy/${pose}/${String(i).padStart(3, '0')}.png`; }
async function loadImg(p) {
  if (IMG.has(p)) return IMG.get(p);
  const b = await (await fetch(p)).blob(); const im = await createImageBitmap(b);
  IMG.set(p, im);
  if (IMG.size > 90) { const k = IMG.keys().next().value; IMG.get(k).close?.(); IMG.delete(k); }
  return im;
}
// os quadros 0–12 de cada loop têm a emenda (fim misturado ao começo, rosto duplicado): toca só 13…n−1, em vai e volta
const LOOP_LO = 13;
function shotFrame(sh, t) {
  const m = MM[sh.pose], span = m.n - 1 - LOOP_LO;
  let i = Math.max(0, sh.f0 - LOOP_LO) + Math.floor(Math.max(0, t - sh.t0) * m.fps);
  i %= 2 * span; if (i > span) i = 2 * span - i;
  return LOOP_LO + i;
}
async function prep(t) {
  for (const sh of SHOTS) if (t >= sh.t0 && t <= sh.t1) await loadImg(framePath(sh.pose, shotFrame(sh, t)));
}
const ML = mk(W, H), MLX = ML.getContext('2d');     // camada da Mandy com luz
const TMP = mk(W, H), TMX = TMP.getContext('2d');
// desenha a Mandy: âncora = ponto do recorte (ax, ay) colocado em (sx, sy) com escala s
function mandy(pose, t, sh, o) {
  const im = IMG.get(framePath(pose, shotFrame(sh, t))); if (!im) return;
  const m = MM[pose]; const s = o.s;
  const x = o.sx - o.ax * s, y = o.sy - o.ay * s, w = im.width * s, h = im.height * s;
  MLX.setTransform(1, 0, 0, 1, 0, 0); MLX.clearRect(0, 0, W, H);
  MLX.save();
  if (o.rot) { MLX.translate(o.sx, o.sy + 70 * s); MLX.rotate(o.rot); MLX.translate(-o.sx, -(o.sy + 70 * s)); }
  MLX.imageSmoothingQuality = 'high';
  MLX.drawImage(im, x, y, w, h);
  MLX.restore();
  // luz principal suave a 45° (esquerda da câmera) e queda para a direita/baixo
  MLX.save(); MLX.globalCompositeOperation = 'source-atop';
  let g = MLX.createLinearGradient(x, y, x + w, y + h * .8);
  g.addColorStop(0, 'rgba(255,248,240,.07)'); g.addColorStop(.45, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(2,4,18,.34)');
  MLX.fillStyle = g; MLX.fillRect(x, y, w, h);
  // revelação pela luz de recorte (cena 1)
  if (o.reveal !== undefined && o.reveal < 1) {
    const k = o.reveal;
    MLX.fillStyle = `rgba(1,2,8,${(1 - k) * .92})`; MLX.fillRect(x, y, w, h);
  }
  // luz pontual colorida sobre o corpo (ex.: nó cobalto refletido na faixa prateada)
  if (o.spot) { const sp = o.spot; const g2 = MLX.createRadialGradient(sp.x, sp.y, 0, sp.x, sp.y, sp.r);
    g2.addColorStop(0, `rgba(${sp.rgb},${sp.a})`); g2.addColorStop(1, `rgba(${sp.rgb},0)`);
    MLX.fillStyle = g2; MLX.fillRect(sp.x - sp.r, sp.y - sp.r, sp.r * 2, sp.r * 2); }
  MLX.restore();
  // recorte frio sobre o ombro (lado direito da tela): silhueta menos silhueta deslocada
  TMX.setTransform(1, 0, 0, 1, 0, 0); TMX.clearRect(0, 0, W, H);
  TMX.drawImage(ML, 0, 0);
  TMX.globalCompositeOperation = 'source-in'; TMX.fillStyle = o.rimc || '#a9bcff'; TMX.fillRect(0, 0, W, H);
  TMX.globalCompositeOperation = 'destination-out'; TMX.drawImage(ML, -5 * s, 2.5 * s);
  TMX.globalCompositeOperation = 'source-over';
  MLX.save(); MLX.globalCompositeOperation = 'source-atop'; MLX.globalAlpha = (o.rim ?? .55);
  MLX.filter = 'blur(2.4px)'; MLX.drawImage(TMP, 0, 0); MLX.restore();
  // composição na tela
  X.save(); X.globalAlpha = o.a ?? 1;
  if (o.blur > .2) X.filter = `blur(${o.blur}px)`;
  // sombra de contato/atmosfera para separar do fundo
  X.drawImage(ML, 0, 0);
  X.restore();
}

// ---------------------------------------------------------------- fundo
let STARS = [];
function background(t, k = 1, hx = 960, hy = 420, ha = .55, rgb = '16,28,84', bg = COL.bg) {
  X.fillStyle = bg; X.fillRect(0, 0, W, H);
  if (k <= 0) return;
  X.save(); X.globalAlpha = k;
  let g = X.createRadialGradient(hx, hy, 0, hx, hy, 1100);
  g.addColorStop(0, `rgba(${rgb},${ha})`); g.addColorStop(.42, `rgba(${rgb.split(',').map(v => Math.round(v / 2)).join(',')},.42)`); g.addColorStop(1, 'rgba(3,4,9,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  // poeira de estrelas muito discreta, com paralaxe lenta
  for (const s of STARS) { const x = (s.x + t * s.v) % W, y = s.y; X.globalAlpha = k * s.a * (.6 + .4 * Math.sin(t * s.f + s.p)); X.fillStyle = '#c8d4ff'; X.fillRect(x, y, s.r, s.r); }
  X.restore();
}
function vignette(a = .55) {
  const g = X.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * 1.02);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${a})`);
  X.fillStyle = g; X.fillRect(0, 0, W, H);
}


// ---------------------------------------------------------------- legendas
function captions(t) {
  const c = TL.cues.find(c => t >= c.s - .12 && t <= c.e + .12); if (!c) return;
  const a = Math.min(seg(t, c.s - .12, c.s + .06), 1 - seg(t, c.e - .02, c.e + .12));
  const lines = c.text.split('\n');
  const size = 38, lh = 50, yb = H - 72;
  X.save();
  const g = X.createLinearGradient(0, H - 230, 0, H); g.addColorStop(0, 'rgba(3,4,9,0)'); g.addColorStop(1, `rgba(3,4,9,${.55 * a})`);
  X.fillStyle = g; X.fillRect(0, H - 230, W, 230);
  X.restore();
  lines.forEach((ln, i) => txt(ln, W / 2, yb - (lines.length - 1 - i) * lh, {f: 'BC', w: 400, size, ls: .6, align: 'center', c: '#f4f6ff', a, glow: 'rgba(0,0,0,.85)', gb: 10}));
}

// ============================================================================================
// cenas
// ============================================================================================

// ---------------------------------------------------------------- lockup final (mesma identidade do site e do filme anterior)
function lockup(t, t0, t1, y = 548, o = {}) {
  const la = eout(seg(t, t0, t1)); if (la <= 0) return;
  X.save(); X.globalAlpha = la;
  txt('NEXORA', W / 2 + 22, y, {f: 'BC', w: 300, size: 128, ls: 44, c: '#f4f6ff', align: 'center', a: la, glow: o.glow || 'rgba(120,150,255,.45)', gb: 34, mask: seg(t, t0, t1 + .2)});
  txt(o.sub || 'AI WALLET INTELLIGENCE', W / 2 + 6, y + 58, {size: 18, ls: 9, c: 'rgba(220,228,250,.72)', align: 'center', a: seg(t, t0 + .35, t1 + .3)});
  if (o.sub2) txt(o.sub2, W / 2, y + 100, {size: 13, ls: 5, c: 'rgba(200,210,235,.55)', align: 'center', a: seg(t, t0 + .6, t1 + .5)});
  X.restore();
  const lw = 64 * eout(seg(t, t0 + .5, t1 + .6));
  const g = X.createLinearGradient(W / 2 - 32, 0, W / 2 + 32, 0); g.addColorStop(0, 'rgba(255,216,172,0)'); g.addColorStop(.5, o.line || COL.warm); g.addColorStop(1, 'rgba(255,216,172,0)');
  X.save(); X.globalAlpha = la; X.fillStyle = g; X.fillRect(W / 2 - lw / 2, y + (o.sub2 ? 128 : 92), lw, 1.5); X.restore();
}
// seta: linha de (x1,y1) a (x2,y2) desenhada até p (0–1), com ponta
function arrow(x1, y1, x2, y2, p, o = {}) {
  if (p <= 0) return;
  const xe = lerp(x1, x2, p), ye = lerp(y1, y2, p), ang = Math.atan2(y2 - y1, x2 - x1);
  X.save(); X.globalAlpha = o.a ?? 1; X.strokeStyle = o.c || '#fff'; X.lineWidth = o.w || 2; X.lineCap = 'round';
  if (o.dash) X.setLineDash(o.dash);
  if (o.glow) { X.shadowColor = o.glow; X.shadowBlur = o.gb || 14; }
  X.beginPath(); X.moveTo(x1, y1); X.lineTo(xe, ye); X.stroke();
  X.setLineDash([]);
  if (o.head !== false && p > .04) {
    const hs = o.hs || 13; X.fillStyle = o.c || '#fff';
    X.beginPath(); X.moveTo(xe + Math.cos(ang) * 2, ye + Math.sin(ang) * 2);
    X.lineTo(xe - Math.cos(ang - .42) * hs, ye - Math.sin(ang - .42) * hs);
    X.lineTo(xe - Math.cos(ang + .42) * hs, ye - Math.sin(ang + .42) * hs); X.closePath(); X.fill();
  }
  X.restore();
}
// anel de toque/clique (seleção visível)
function tap(x, y, t, t0, o = {}) {
  const k = seg(t, t0, t0 + .7); if (k <= 0 || k >= 1) return;
  X.save(); X.strokeStyle = o.c || 'rgba(200,214,255,1)';
  X.globalAlpha = (1 - k) * .9; X.lineWidth = 2; X.beginPath(); X.arc(x, y, 10 + 34 * eout(k), 0, 7); X.stroke();
  X.globalAlpha = Math.max(0, 1 - k * 2.5) * .5; X.fillStyle = o.c || 'rgba(200,214,255,1)'; X.beginPath(); X.arc(x, y, 9, 0, 7); X.fill();
  X.restore();
}
async function loadCommon() {
  TL = await (await fetch('tl.json')).json(); E = TL.E;
  MM = await (await fetch('../mandy/meta.json')).json();
  const fonts = [['BC', 300, 'bc300'], ['BC', 400, 'bc400'], ['BC', 500, 'bc500'], ['PM', 300, 'pm300'], ['PM', 400, 'pm400']];
  for (const [f, w, n] of fonts) { const ff = new FontFace(f, `url(../fonts/${n}.woff2)`, {weight: String(w)}); await ff.load(); document.fonts.add(ff); }
  const r = rnd(58);
  STARS = Array.from({length: 140}, () => ({x: r() * W, y: r() * H, r: r() < .15 ? 2 : 1, a: .08 + r() * .22, v: 1 + r() * 3, f: .5 + r() * 2, p: r() * 7}));
}
