// NEXORA CABALS · "Um novo arquivo foi aberto": compositor 2D (1080×1920, 30 qps).
// Tudo é função do tempo: renderFrame(f) desenha o quadro f. Os tempos vêm da narração (plan.js → PLAN.phrases).
'use strict';
const C = document.getElementById('c'), X = C.getContext('2d');
const W = 1080, H = 1920, FPS = 30;
const PL = window.PLAN, D = PL.data;
const PH = {}; PL.phrases.forEach(p => { PH[p.id] = p; });
const VIOLET = '#8f6bff', LAV = '#e6defc', GOLD = '#f0c870', RED = '#ff7a68', MINT = '#9fe0b8', INK = '#07051a';

// ---------- tempo ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => (k = clamp(k), k * k * (3 - 2 * k));
const eOut = k => (k = clamp(k), 1 - Math.pow(1 - k, 3));
const eIn = k => (k = clamp(k), k * k * k);
const back = k => { k = clamp(k); const c = 1.6; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const ramp = (t, a, d) => clamp((t - a) / d);
const T0 = id => PH[id].t0, T1 = id => PH[id].t1;
function wt(id, re, end) {           // início (ou fim) da 1ª palavra da frase que casa com re
  const p = PH[id]; const w = p.words.find(w => re.test(w.w.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')));
  return w ? (end ? w.t1 : w.t0) : p.t0;
}
const ORDER = PL.phrases.map(p => p.id);
const SC = ORDER.map((id, k) => ({ id, a: k ? T0(id) - 0.10 : 0 }));
SC.forEach((s, k) => { s.b = k < SC.length - 1 ? SC[k + 1].a : PL.dur; });
const scene = t => SC.find(s => t >= s.a && t < s.b) || SC[SC.length - 1];
const env = t => { const e = PL.env || []; const k = Math.floor(t * FPS); return e[clamp(k, 0, e.length - 1)] || 0; };
let hsh = n => { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); };

// ---------- imagens (2 passadas: desenha, espera o que faltou, desenha de novo) ----------
const IM = new Map(); let pending = [], tick = 0;
function img(src) {
  let e = IM.get(src);
  if (!e) { const i = new Image(); i.src = src; e = { i, ok: false }; e.p = i.decode().then(() => { e.ok = true; }, () => { e.bad = true; }); IM.set(src, e); }
  e.u = ++tick;
  if (!e.ok) { if (!e.bad) pending.push(e.p); return null; }
  return e.i;
}
function evict() {
  if (IM.size < 260) return;
  [...IM.entries()].sort((a, b) => a[1].u - b[1].u).slice(0, IM.size - 200).forEach(([k, e]) => { if (!/shots\//.test(k)) { e.i.src = ''; IM.delete(k); } });
}

// ---------- texto ----------
function T(s, x, y, o = {}) {
  X.save();
  X.font = `${o.w || 400} ${o.s || 40}px ${o.f || 'BC'}`;
  X.letterSpacing = (o.ls || 0) + 'px';
  X.textAlign = o.al || 'center'; X.textBaseline = o.bl || 'alphabetic';
  X.globalAlpha *= o.a ?? 1;
  if (o.glow) { X.shadowColor = o.glow; X.shadowBlur = o.gb || 24; }
  X.fillStyle = o.c || LAV;
  let xx = x; if ((o.al || 'center') === 'center' && o.ls) xx += o.ls / 2;   // o espaçamento soma um espaço no fim
  X.fillText(s, xx, y);
  X.restore();
}
const typed = (s, t, a, cps = 22) => s.slice(0, Math.max(0, Math.floor((t - a) * cps)));
const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
function rrect(x, y, w, h, r) { X.beginPath(); X.roundRect(x, y, w, h, r); }

// ---------- fundo e acabamento ----------
const NZ = [0, 1, 2, 3].map(s => { const c = document.createElement('canvas'); c.width = 360; c.height = 640; const g = c.getContext('2d'), d = g.createImageData(360, 640); let r = 9 + s * 77; for (let k = 0; k < d.data.length; k += 4) { r = (r * 16807) % 2147483647; const v = r % 255; d.data[k] = d.data[k + 1] = d.data[k + 2] = v; d.data[k + 3] = 255; } g.putImageData(d, 0, 0); return c; });
const SL = (() => { const c = document.createElement('canvas'); c.width = 4; c.height = 6; const g = c.getContext('2d'); g.fillStyle = 'rgba(0,0,0,.22)'; g.fillRect(0, 0, 4, 2); return X.createPattern(c, 'repeat'); })();
function bg(t, o = {}) {
  X.fillStyle = INK; X.fillRect(0, 0, W, H);
  const gy = o.gy ?? 520, gl = o.glow ?? 1;
  let g = X.createRadialGradient(540, gy, 0, 540, gy, 1250);
  g.addColorStop(0, `rgba(96,62,210,${.42 * gl})`); g.addColorStop(.45, `rgba(40,22,110,${.32 * gl})`); g.addColorStop(1, 'rgba(7,5,26,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  for (let k = 0; k < 4; k++) {                       // névoa lenta
    const x = 540 + Math.sin(t * .11 + k * 1.7) * 420, y = 900 + Math.cos(t * .08 + k * 2.3) * 700, r = 520 + 120 * k;
    g = X.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${k % 2 ? 150 : 110},${k % 2 ? 100 : 80},255,${.07 * gl})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    X.fillStyle = g; X.fillRect(0, 0, W, H);
  }
  g = X.createLinearGradient(0, H - 520, 0, H); g.addColorStop(0, 'rgba(240,200,120,0)'); g.addColorStop(1, `rgba(240,200,120,${.06 * gl})`);
  X.fillStyle = g; X.fillRect(0, H - 520, W, 520);
}
function dust(t, a = 1) {
  X.save();
  for (let k = 0; k < 70; k++) {
    const sp = 14 + hsh(k) * 30, x = (hsh(k + 9) * W + Math.sin(t * .3 + k) * 30) % W, y = ((hsh(k + 3) * H - t * sp) % H + H) % H;
    const tw = .35 + .65 * Math.abs(Math.sin(t * (.6 + hsh(k + 5)) + k)), r = .8 + hsh(k + 7) * 2.2;
    X.globalAlpha = a * tw * (.25 + .45 * hsh(k + 1)); X.fillStyle = k % 3 ? LAV : GOLD;
    X.beginPath(); X.arc(x, y, r, 0, 7); X.fill();
  }
  X.restore();
}
function post(t, o = {}) {
  X.save();
  X.globalCompositeOperation = 'overlay'; X.globalAlpha = .085;
  X.drawImage(NZ[Math.floor(t * FPS) % 4], 0, 0, W, H);
  X.globalCompositeOperation = 'source-over'; X.globalAlpha = .55;
  X.fillStyle = SL; X.fillRect(0, 0, W, H);
  X.globalAlpha = 1;
  const g = X.createRadialGradient(540, 960, 380, 540, 960, 1250); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${o.vig ?? .62})`);
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  if (o.flash) { X.globalAlpha = o.flash; X.fillStyle = '#d9ccff'; X.fillRect(0, 0, W, H); }
  if (o.fade) { X.globalAlpha = o.fade; X.fillStyle = '#000'; X.fillRect(0, 0, W, H); }
  X.restore();
}

function rain(t, a = 1) {                       // chuva fina de filme noir
  X.save(); X.strokeStyle = 'rgba(190,175,255,1)'; X.lineWidth = 1.2;
  for (let k = 0; k < 140; k++) {
    const sp = 1400 + hsh(k) * 900, len = 40 + hsh(k + 2) * 70, x0 = hsh(k + 11) * (W + 300) - 150;
    const y = ((hsh(k + 5) * (H + 400) + t * sp) % (H + 400)) - 200, x = x0 - (y + 200) * .12;
    X.globalAlpha = a * (.05 + .12 * hsh(k + 8));
    X.beginPath(); X.moveTo(x, y); X.lineTo(x - len * .12, y + len); X.stroke();
  }
  X.restore();
}
function lamp(cx, a = 1) {                       // cone de luz do abajur da mesa (bordas suaves: camadas)
  X.save(); X.globalCompositeOperation = 'lighter';
  for (let L = 0; L < 6; L++) {
    const w0 = 60 + L * 22, w1 = 380 + L * 120;
    const g = X.createLinearGradient(0, -40, 0, H); g.addColorStop(0, `rgba(255,225,170,${.06 * a})`); g.addColorStop(.55, `rgba(170,130,255,${.025 * a})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    X.fillStyle = g; X.beginPath(); X.moveTo(cx - w0, -40); X.lineTo(cx + w0, -40); X.lineTo(cx + w1, H); X.lineTo(cx - w1, H); X.closePath(); X.fill();
  }
  X.restore();
}
// ---------- Mandy (loops do busto do site, 864×604, alfa) ----------
const MC = document.createElement('canvas'); MC.width = 864; MC.height = 604; const MX = MC.getContext('2d');
const RC = document.createElement('canvas'); RC.width = 864; RC.height = 604; const RX = RC.getContext('2d');
function mframe(pose, t, t0) {
  const m = PL.mandy[pose]; const k = 1 + Math.floor(Math.max(0, t - t0) * FPS) % m.n;
  return img(`mandy/${pose}/${String(k).padStart(3, '0')}.webp`);
}
function graded(i, fadeBottom = .22) {
  MX.globalCompositeOperation = 'source-over'; MX.clearRect(0, 0, 864, 604); MX.drawImage(i, 0, 0);
  MX.globalCompositeOperation = 'source-atop';
  let g = MX.createLinearGradient(0, 0, 864, 0); g.addColorStop(0, 'rgba(120,80,255,.20)'); g.addColorStop(.5, 'rgba(60,30,140,.06)'); g.addColorStop(1, 'rgba(240,190,110,.12)');
  MX.fillStyle = g; MX.fillRect(0, 0, 864, 604);
  if (fadeBottom) { MX.globalCompositeOperation = 'destination-out'; g = MX.createLinearGradient(0, 604 * (1 - fadeBottom), 0, 604); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,1)'); MX.fillStyle = g; MX.fillRect(0, 0, 864, 604); }
  // luz de recorte: silhueta violeta desfocada, desenhada atrás e um pouco à esquerda
  RX.globalCompositeOperation = 'source-over'; RX.clearRect(0, 0, 864, 604); RX.filter = 'blur(5px)'; RX.drawImage(MC, 0, 0); RX.filter = 'none';
  RX.globalCompositeOperation = 'source-in'; RX.fillStyle = '#9d7bff'; RX.fillRect(0, 0, 864, 604);
}
function mandy(pose, t, t0, cx, bottom, sc, o = {}) {
  const i = mframe(pose, t, t0); if (!i) return;
  graded(i, o.fade ?? .22);
  const w = 864 * sc, h = 604 * sc, x = cx - w / 2, y = bottom - h;
  X.save(); X.globalAlpha = o.a ?? 1;
  const g = X.createRadialGradient(cx, y + h * .35, 0, cx, y + h * .35, w * .55); g.addColorStop(0, 'rgba(120,80,255,.30)'); g.addColorStop(1, 'rgba(120,80,255,0)');
  X.fillStyle = g; X.fillRect(x - w * .2, y - h * .2, w * 1.4, h * 1.4);
  X.globalCompositeOperation = 'lighter'; X.globalAlpha = (o.a ?? 1) * .55;
  X.drawImage(RC, x - 7 * sc, y - 3 * sc, w, h);
  X.globalCompositeOperation = 'source-over'; X.globalAlpha = o.a ?? 1;
  X.drawImage(MC, x, y, w, h);
  X.restore();
}
function portrait(pose, t, t0, cx, cy, r, o = {}) {
  const i = mframe(pose, t, t0); if (!i) return;
  graded(i, 0);
  const m = PL.mandy[pose], s = (r * 2) / (m.hw * 2.25);
  X.save(); X.globalAlpha = o.a ?? 1;
  const e = env(t), k = 1 + e * .08;
  X.beginPath(); X.arc(cx, cy, r, 0, 7); X.fillStyle = '#120b30'; X.fill();
  let g = X.createRadialGradient(cx, cy - r * .3, 0, cx, cy, r); g.addColorStop(0, 'rgba(130,90,255,.55)'); g.addColorStop(1, 'rgba(20,10,60,.9)'); X.fillStyle = g; X.fill();
  X.save(); X.clip(); X.drawImage(MC, cx - m.hx * s, cy - (m.hy + m.hw * .2) * s, 864 * s, 604 * s); X.restore();
  X.lineWidth = 3; X.strokeStyle = GOLD; X.shadowColor = GOLD; X.shadowBlur = 10 + 30 * e;
  X.beginPath(); X.arc(cx, cy, r * k, 0, 7); X.stroke();
  X.shadowBlur = 0; X.globalAlpha = (o.a ?? 1) * (.25 + .6 * e); X.lineWidth = 1.5;
  X.beginPath(); X.arc(cx, cy, r * k + 9 + 10 * e, 0, 7); X.stroke();
  X.restore();
  if (o.tag !== false) T('MANDY', cx, cy + r + 34, { s: 22, f: 'PM', ls: 7, c: GOLD, a: o.a ?? 1 });
}

// ---------- peças ----------
function goldCorners(x, y, w, h, a = 1, L = 42) {
  X.save(); X.globalAlpha = a; X.strokeStyle = GOLD; X.lineWidth = 3; X.shadowColor = GOLD; X.shadowBlur = 12;
  [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([px, py, sx, sy]) => { X.beginPath(); X.moveTo(px + sx * L, py); X.lineTo(px, py); X.lineTo(px, py + sy * L); X.stroke(); });
  X.restore();
}
function panel(x, y, w, h, o = {}) {
  X.save(); X.globalAlpha = o.a ?? 1;
  X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = 40; X.shadowOffsetY = 18;
  rrect(x, y, w, h, o.r ?? 14); X.fillStyle = o.fill || 'rgba(22,14,52,.92)'; X.fill();
  X.shadowColor = 'transparent';
  X.lineWidth = 2; X.strokeStyle = o.stroke || 'rgba(180,160,255,.35)'; X.stroke();
  const g = X.createLinearGradient(0, y, 0, y + 3); g.addColorStop(0, 'rgba(230,222,252,.35)'); g.addColorStop(1, 'rgba(230,222,252,0)');
  X.fillStyle = g; X.fillRect(x + 12, y + 1, w - 24, 3);
  X.restore();
}
function stamp(s, cx, cy, k, o = {}) {           // carimbo: entra grande e assenta
  if (k <= 0) return;
  const sc = lerp(o.from ?? 2.4, 1, eOut(k / .35)), a = clamp(k / .12);
  X.save(); X.translate(cx, cy); X.rotate((o.rot ?? -10) * Math.PI / 180); X.scale(sc, sc); X.globalAlpha = a * (o.a ?? 1);
  X.font = `400 ${o.s || 92}px BC`; X.letterSpacing = (o.ls ?? 10) + 'px';
  const tw = X.measureText(s).width + 70, th = (o.s || 92) * 1.25, col = o.c || RED;
  X.strokeStyle = col; X.lineWidth = 7; X.shadowColor = col; X.shadowBlur = 16;
  rrect(-tw / 2, -th / 2, tw, th, 10); X.stroke();
  X.lineWidth = 2; rrect(-tw / 2 + 10, -th / 2 + 10, tw - 20, th - 20, 6); X.stroke();
  X.fillStyle = col; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(s, (o.ls ?? 10) / 2, 4);
  X.restore();
}
function sphere(x, y, r, kind, a = 1) {        // bolha de vidro no estilo do mapa do site
  X.save(); X.globalAlpha = a;
  const col = kind === 'c' ? ['#ffd8d0', '#ff7a68', '#5a1420'] : kind === 'e' ? ['#e8f0ff', '#5b8cff', '#162a6e'] : ['#f4f2ff', '#a9a4c8', '#2c2948'];
  const g = X.createRadialGradient(x - r * .35, y - r * .4, r * .05, x, y, r);
  g.addColorStop(0, col[0]); g.addColorStop(.55, col[1]); g.addColorStop(1, col[2]);
  X.fillStyle = g; X.beginPath(); X.arc(x, y, r, 0, 7); X.fill();
  X.globalAlpha = a * .5; X.strokeStyle = 'rgba(255,255,255,.5)'; X.lineWidth = 1.5; X.stroke();
  X.globalAlpha = a * .55; X.fillStyle = '#fff'; X.beginPath(); X.ellipse(x - r * .32, y - r * .42, r * .32, r * .17, -.5, 0, 7); X.fill();
  X.restore();
}
function shot(name, dx, dy, dw, dh, crop, o = {}) {   // print real do site dentro de uma moldura
  const s = PL.shots[name]; const i = img('shots/' + s.src); if (!i) return;
  const [cx, cy, cw, ch] = crop || [0, 0, s.w, s.h];
  X.save(); X.globalAlpha = o.a ?? 1;
  X.shadowColor = 'rgba(0,0,0,.7)'; X.shadowBlur = 50; X.shadowOffsetY = 24;
  rrect(dx, dy, dw, dh, 16); X.fillStyle = '#0d0822'; X.fill(); X.shadowColor = 'transparent';
  X.save(); rrect(dx, dy, dw, dh, 16); X.clip(); X.drawImage(i, cx, cy, cw, ch, dx, dy, dw, dh); X.restore();
  X.lineWidth = 2; X.strokeStyle = 'rgba(200,180,255,.45)'; rrect(dx, dy, dw, dh, 16); X.stroke();
  X.restore();
  return (bx, by) => [dx + (bx - cx) * dw / cw, dy + (by - cy) * dh / ch];     // ponto do print → tela
}
function hl(x, y, w, h, a, col = GOLD) {             // destaque pulsando
  if (a <= 0) return;
  X.save(); X.globalAlpha = a; X.strokeStyle = col; X.lineWidth = 4; X.shadowColor = col; X.shadowBlur = 22;
  rrect(x, y, w, h, 8); X.stroke(); X.globalAlpha = a * .14; X.fillStyle = col; X.fill(); X.restore();
}
function label(s, x, y, a, o = {}) {
  if (a <= 0) return;
  X.save(); X.globalAlpha = a; X.font = `400 ${o.s || 30}px PM`; X.letterSpacing = (o.ls ?? 6) + 'px';
  const w = X.measureText(s).width + 44, h = (o.s || 30) + 30, x0 = o.al === 'left' ? x : o.al === 'right' ? x - w : x - w / 2;
  rrect(x0, y - h / 2, w, h, h / 2); X.fillStyle = o.bg || 'rgba(14,9,36,.92)'; X.fill();
  X.lineWidth = 2; X.strokeStyle = o.c || GOLD; X.stroke();
  X.fillStyle = o.c || GOLD; X.textBaseline = 'middle'; X.textAlign = 'left'; X.fillText(s, x0 + 22 + (o.ls ?? 6) / 2, y + 2);
  X.restore();
}

// ---------- cenas ----------
const S = {};
S.hook = (t, sc) => {               // a pasta do caso abre
  const p = PH.hook, tOpen = wt('hook', /aberto/), tCab = wt('hook', /cabals/, 1);
  bg(t, { gy: 760 }); rain(t, .9); lamp(540, .9 + .1 * Math.sin(t * 9) * (hsh(Math.floor(t * 6)) > .85 ? 1 : 0)); dust(t, .8);
  const z = lerp(1.12, 1, eOut(t / (sc.b - .2)));
  X.save(); X.translate(540, 1000); X.scale(z, z); X.rotate(lerp(-.035, 0, eOut(t / 2)));
  const fw = 820, fh = 1100, x = -fw / 2, y = -fh / 2;
  // aba e fundo da pasta
  X.save(); X.shadowColor = 'rgba(0,0,0,.7)'; X.shadowBlur = 60; X.shadowOffsetY = 30;
  rrect(x, y + 40, fw, fh - 40, 18); X.fillStyle = '#1d1342'; X.fill(); X.restore();
  rrect(x + 40, y, 330, 70, 14); X.fillStyle = '#251852'; X.fill();
  T('NEXORA CABALS', x + 205, y + 48, { s: 30, ls: 8, c: GOLD });
  // folha de dentro
  const pk = ease(ramp(t, tOpen - .05, .5));
  X.save(); rrect(x + 34, y + 84, fw - 68, fh - 120, 10); X.fillStyle = '#efe8ff'; X.globalAlpha = .96; X.fill(); X.clip();
  X.globalAlpha = 1;
  for (let k = 0; k < 26; k++) { X.fillStyle = 'rgba(80,60,150,.07)'; X.fillRect(x + 34, y + 150 + k * 40, fw - 68, 2); }
  const ink = '#2a1d5c';
  T('ARQUIVO DE CASO · CONFIDENCIAL', 0, y + 150, { s: 26, f: 'PM', ls: 6, c: '#6a58a8', a: pk });
  T(typed(D.caseId, t, tOpen + .05, 26), 0, y + 270, { s: 104, ls: 4, c: ink, a: pk });
  const rows = [['REDE', 'ROBINHOOD'], ['CARTEIRAS', String(D.caseWallets)], ['TOKENS', String(D.caseTokens)], ['STATUS', 'EM ANÁLISE']];
  rows.forEach(([a, b], k) => {
    const tk = tOpen + .35 + k * .22, al = ease(ramp(t, tk, .2));
    T(a, x + 90, y + 400 + k * 86, { s: 34, f: 'PM', al: 'left', c: '#6a58a8', a: al, ls: 4 });
    T(b, -x - 90, y + 400 + k * 86, { s: 40, al: 'right', c: ink, a: al, ls: 3 });
    X.globalAlpha = al * .25; X.fillStyle = ink; X.fillRect(x + 90, y + 418 + k * 86, fw - 180, 2); X.globalAlpha = 1;
  });
  // carteira suspeita (foto do arquivo): pontinhos ligados
  const ph = ease(ramp(t, tOpen + .9, .4));
  X.globalAlpha = ph; X.strokeStyle = 'rgba(160,60,70,.75)'; X.lineWidth = 2;
  const pts = [...Array(9)].map((_, k) => [x + 140 + (k % 3) * 120 + hsh(k) * 50, y + 800 + Math.floor(k / 3) * 70 + hsh(k + 4) * 30]);
  X.beginPath(); pts.forEach((q, k) => k ? X.lineTo(...q) : X.moveTo(...q)); X.stroke();
  pts.forEach(q => { X.fillStyle = '#b8404c'; X.beginPath(); X.arc(q[0], q[1], 9, 0, 7); X.fill(); });
  T('ENTRADAS SINCRONIZADAS', x + 560, y + 870, { s: 26, f: 'PM', c: '#8a3040', a: ph, ls: 2 });
  T('MESMO BLOCO', x + 560, y + 910, { s: 26, f: 'PM', c: '#8a3040', a: ph, ls: 2 });
  X.globalAlpha = 1;
  X.restore();
  // capa: gira como a capa de um livro, presa na esquerda
  const ang = ease(ramp(t, tOpen - .15, .55)) * Math.PI * .5;
  if (ang < Math.PI * .5 - .01) {
    X.save(); X.translate(x, 0); X.scale(Math.cos(ang), 1); X.translate(-x, 0);
    X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = 40;
    rrect(x, y + 70, fw, fh - 70, 18); const g = X.createLinearGradient(x, 0, x + fw, 0); g.addColorStop(0, '#2b1c60'); g.addColorStop(1, '#1a1140'); X.fillStyle = g; X.fill();
    X.shadowColor = 'transparent'; X.lineWidth = 3; X.strokeStyle = 'rgba(240,200,112,.6)'; X.stroke();
    T('NEXORA', 0, -90, { s: 120, ls: 18, c: LAV });
    T('C A B A L S', 0, -10, { s: 52, ls: 14, c: GOLD });
    T('ARQUIVO Nº ' + D.caseId.replace('CABALA-', ''), 0, 120, { s: 30, f: 'PM', ls: 6, c: 'rgba(230,222,252,.7)' });
    stamp('CONFIDENCIAL', 0, 330, 1, { s: 64, rot: -8, a: .85 });
    X.restore();
  }
  X.restore();
  stamp('ARQUIVO ABERTO', 540, 1640, t - tCab + .15, { s: 80, c: GOLD, rot: -7 });
  T('NOVO CASO', 540, 250, { s: 40, f: 'PM', ls: 16, c: GOLD, a: ease(ramp(t, .1, .5)), glow: GOLD });
};
S.mandy = (t, sc) => {              // a Mandy se apresenta e o scan corre
  bg(t, { gy: 560 }); const k = t - sc.a;
  const N = 900, cols = 30, tScan = wt('mandy', /escaneei/), tEnd = T1('mandy');
  const sweep = clamp((t - tScan + .3) / (tEnd - tScan));
  for (let n = 0; n < N; n++) {               // campo de carteiras
    const cx = 60 + (n % cols) * 33 + (Math.floor(n / cols) % 2) * 16, cy = 170 + Math.floor(n / cols) * 33;
    if (cy > 1180) break;
    const lit = cy < 170 + sweep * 1010, flick = hsh(n + Math.floor(t * 8)) > .93;
    X.globalAlpha = (lit ? (.35 + .5 * hsh(n)) : .1) * ease(ramp(k, 0, .6));
    X.fillStyle = lit && hsh(n * 3) > .965 ? GOLD : flick && lit ? '#fff' : VIOLET;
    X.fillRect(cx, cy, 4, 4);
  }
  X.globalAlpha = 1;
  if (sweep > 0 && sweep < 1) { const y = 170 + sweep * 1010; const g = X.createLinearGradient(0, y - 60, 0, y); g.addColorStop(0, 'rgba(240,200,112,0)'); g.addColorStop(1, 'rgba(240,200,112,.5)'); X.fillStyle = g; X.fillRect(0, y - 60, W, 60); X.fillStyle = GOLD; X.fillRect(0, y, W, 2); }
  dust(t, .6);
  const rise = eOut(ramp(k, 0, .7));
  mandy('wave', t, sc.a, 540, H + lerp(500, 0, rise), 1.9);
  // contador
  const cnt = D.scanned * eOut(ramp(t, tScan, tEnd - tScan + .2));
  panel(170, 330, 740, 250, { a: ease(ramp(t, tScan - .2, .4)), fill: 'rgba(12,8,32,.86)' });
  T(fmt(cnt), 540, 490, { s: 150, c: LAV, a: ease(ramp(t, tScan - .2, .4)), glow: 'rgba(143,107,255,.7)', gb: 30 });
  T('CARTEIRAS ESCANEADAS', 540, 545, { s: 30, f: 'PM', ls: 7, c: GOLD, a: ease(ramp(t, tScan, .4)) });
  T('ROBINHOOD CHAIN · ÚLTIMOS 30 DIAS', 540, 280, { s: 26, f: 'PM', ls: 5, c: 'rgba(230,222,252,.75)', a: ease(ramp(t, tScan + .3, .4)) });
};
function card(w, x, y, rot, a, chk, blk = 0) {      // ficha de uma carteira "perfeita"
  X.save(); X.translate(x, y); X.rotate(rot); X.globalAlpha = a;
  panel(-430, -130, 860, 260, { fill: 'rgba(24,16,58,.95)', stroke: blk > .5 ? 'rgba(255,122,104,.7)' : 'rgba(240,200,112,.45)' });
  T(w.addr, -390, -62, { s: 34, f: 'PM', al: 'left', c: LAV, ls: 2 });
  T('NEXORA SCORE', 390, -72, { s: 22, f: 'PM', al: 'right', c: 'rgba(230,222,252,.6)', ls: 4 });
  T(w.score, 390, -14, { s: 74, al: 'right', c: GOLD, glow: 'rgba(240,200,112,.5)' });
  const items = [['LUCRO', w.pnl], ['ACERTO', w.win], ['1ª COMPRA', w.early]];
  items.forEach(([l, v], k) => {
    const xx = -390 + k * 270;
    T(l, xx, 44, { s: 22, f: 'PM', al: 'left', c: 'rgba(230,222,252,.55)', ls: 4, a: 1 - blk });
    T(v, xx, 96, { s: 46, al: 'left', c: chk && chk[k] > 0 ? MINT : LAV, a: 1 - blk });
  });
  if (blk > 0) {
    X.globalAlpha = a * blk; rrect(-400, 22, 800, 92, 10); X.fillStyle = 'rgba(255,122,104,.12)'; X.fill(); X.strokeStyle = RED; X.lineWidth = 2; X.stroke(); X.globalAlpha = a;
    T('1ª COMPRA · BLOCO ' + fmt(D.block), -380, 66, { s: 30, f: 'PM', al: 'left', c: RED, a: blk, ls: 2 });
    T(w.tok, 380, 66, { s: 30, f: 'PM', al: 'right', c: RED, a: blk, ls: 2 });
    T('MESMA HORA · MESMO BLOCO', -380, 102, { s: 20, f: 'PM', al: 'left', c: 'rgba(255,170,160,.75)', a: blk, ls: 4 });
  }
  X.restore();
}
S.perfect = (t, sc) => {            // pareciam perfeitas
  bg(t, { gy: 700 }); dust(t, .6); const k = t - sc.a;
  const marks = [wt('perfect', /nota/), wt('perfect', /lucro/), wt('perfect', /entradas/)];
  const ws = D.suspects.slice(0, 3);
  ws.forEach((w, n) => {
    const a = eOut(ramp(k, .05 + n * .16, .45));
    card(w, 540 + lerp(700, 0, a) * (n % 2 ? -1 : 1), 300 + n * 285, (n - 1) * .025, a, marks.map(m => t - m));
  });
  ['NOTA ALTA', 'LUCRO', 'ENTRADA CEDO'].forEach((s, n) => {
    const a = back(ramp(t, marks[n] - .05, .35));
    X.save(); X.globalAlpha = clamp(a); X.translate(200 + n * 340, 1110); X.scale(a, a);
    label('✓ ' + s, 0, 0, 1, { c: MINT, s: 26, ls: 3 }); X.restore();
  });
  mandy('present', t, sc.a, 330, H + 20, 1.32, { fade: .25 });
};
S.cross = (t, sc) => {              // até eu cruzar as datas
  bg(t, { gy: 700, glow: .8 }); dust(t, .5); const k = t - sc.a;
  const ws = D.suspects.slice(0, 3), al = ease(ramp(k, 0, .5));
  const fl = ease(ramp(k, .3, .35));
  ws.forEach((w, n) => card(w, 540 + 20, 300 + n * 285, lerp((n - 1) * .025, 0, al), 1, [1, 1, 1], fl));
  // o fio vermelho que liga as três
  const ln = ease(ramp(k, .65, .45));
  if (ln > 0) { X.save(); X.strokeStyle = RED; X.lineWidth = 4; X.shadowColor = RED; X.shadowBlur = 14; X.beginPath(); X.moveTo(92, 366); X.lineTo(92, 366 + 570 * ln); X.stroke(); [0, 1, 2].forEach(n => { if (ln * 570 >= n * 285) { X.fillStyle = RED; X.beginPath(); X.arc(92, 366 + n * 285, 12, 0, 7); X.fill(); } }); X.restore(); }
  mandy('thinking', t, sc.a, 700, H + 30, 1.3, { fade: .3 });
  label('DATAS CRUZADAS', 300, 1160, ease(ramp(k, .75, .3)), { c: RED });
};
S.block = (t, sc) => {              // a linha do tempo: mesmo bloco
  bg(t, { gy: 900, glow: .7 }); const k = t - sc.a;
  const L = D.lanes.slice(0, 3), n = Math.min(D.rows, 26), top = 330, rh = 40, lw = 300, x0 = 100;
  T(`${D.caseWallets} CARTEIRAS · ${D.caseTokens} TOKENS`, 540, 200, { s: 30, f: 'PM', ls: 6, c: GOLD, a: ease(ramp(k, 0, .4)) });
  L.forEach((ln, li) => {
    const lx = x0 + li * (lw + 20), a = ease(ramp(k, .1 + li * .12, .4));
    X.globalAlpha = a; rrect(lx, top - 80, lw, 50, 25); X.fillStyle = 'rgba(30,20,70,.9)'; X.fill(); X.strokeStyle = 'rgba(180,160,255,.5)'; X.lineWidth = 2; X.stroke(); X.globalAlpha = 1;
    T('$' + ln.sym, lx + lw / 2, top - 44, { s: 30, c: LAV, a, ls: 3 });
    X.globalAlpha = a * .5; X.fillStyle = 'rgba(180,160,255,.25)'; X.fillRect(lx, top - 10, lw, 2); X.globalAlpha = 1;
    // a faixa da janela sincronizada
    const bx = lx + lw * ln.band[0], bw = Math.max(10, lw * (ln.band[1] - ln.band[0])), ba = ease(ramp(t, wt('block', /bloco/) - .1, .4));
    X.save(); X.globalAlpha = ba * (.75 + .25 * Math.sin(t * 6)); X.fillStyle = 'rgba(240,200,112,.18)'; X.fillRect(bx, top, bw, n * rh); X.strokeStyle = GOLD; X.setLineDash([6, 6]); X.lineWidth = 2; X.strokeRect(bx, top, bw, n * rh); X.restore();
    ln.pts.slice(0, n).forEach(([r, fx], j) => {
      if (r >= n) return;
      const d = .25 + li * .15 + hsh(r * 7 + li) * .5, f = eOut(ramp(k, d, .55));
      const y = top + r * rh + rh / 2, sx = lx + lw * hsh(r + li * 31), x = lerp(sx, lx + lw * fx, f);
      X.save(); X.globalAlpha = clamp(f * 3);
      const g = X.createRadialGradient(x - 3, y - 3, 1, x, y, 10); g.addColorStop(0, '#fff6de'); g.addColorStop(.55, '#e8be6e'); g.addColorStop(1, '#78561e');
      X.fillStyle = g; X.beginPath(); X.arc(x, y, 9, 0, 7); X.fill();
      const rr = ease(ramp(t, wt('block', /bloco/) + j * .01, .3));
      if (rr > 0 && ln.same.includes(r)) { X.strokeStyle = RED; X.lineWidth = 3; X.globalAlpha = rr; X.beginPath(); X.arc(x, y, 15, 0, 7); X.stroke(); }
      X.restore();
    });
  });
  for (let r = 0; r < n; r++) T('W-' + String(r + 1).padStart(2, '0'), 60, top + r * rh + rh / 2 + 8, { s: 20, f: 'PM', c: 'rgba(230,222,252,.5)', a: ease(ramp(k, .1, .4)) });
  const tm = wt('block', /menos/), ma = back(ramp(t, tm - .05, .4));
  if (ma > 0) { X.save(); X.translate(540, 1500); X.scale(ma, ma); panel(-400, -110, 800, 220, { fill: 'rgba(12,8,32,.92)', stroke: 'rgba(255,122,104,.6)' }); T(D.gapText, 0, 30, { s: 120, c: RED, glow: 'rgba(255,122,104,.6)' }); T('DE DIFERENÇA', 0, 90, { s: 28, f: 'PM', ls: 8, c: LAV }); X.restore(); }
  label('MESMO BLOCO', 540, 1330, ease(ramp(t, wt('block', /bloco/), .3)), { c: RED });
  portrait('point', t, sc.a, 900, 1740, 105);
};
S.sting = (t, sc) => {              // uma vez é sorte, três vezes é padrão
  X.fillStyle = '#030208'; X.fillRect(0, 0, W, H); const k = t - sc.a;
  const g = X.createRadialGradient(540, 700, 0, 540, 900, 900); g.addColorStop(0, 'rgba(110,70,230,.22)'); g.addColorStop(1, 'rgba(0,0,0,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H);
  const a1 = ease(ramp(k, .05, .4)), t3 = wt('sting', /tres/), tp = wt('sting', /padrao/);
  T('UMA VEZ', 540, 640, { s: 90, ls: 16, c: LAV, a: a1 * (1 - .55 * ease(ramp(t, t3, .3))) });
  T('É SORTE.', 540, 760, { s: 90, ls: 16, c: 'rgba(230,222,252,.6)', a: ease(ramp(t, wt('sting', /sorte/), .3)) * (1 - .55 * ease(ramp(t, t3, .3))) });
  [0, 1, 2].forEach(n => { const b = back(ramp(t, t3 + n * .16, .3)); if (b <= 0) return; X.save(); X.translate(330 + n * 210, 1000); X.scale(b, b); X.fillStyle = GOLD; X.shadowColor = GOLD; X.shadowBlur = 30; X.beginPath(); X.arc(0, 0, 34, 0, 7); X.fill(); X.restore(); });
  const pa = ramp(t, tp - .05, .35);
  if (pa > 0) { const z = lerp(1.6, 1, eOut(pa)); X.save(); X.translate(540, 1240); X.scale(z, z); T('TRÊS VEZES', 0, -70, { s: 70, ls: 14, c: GOLD, a: clamp(pa * 4) }); T('É PADRÃO.', 0, 70, { s: 150, ls: 12, c: GOLD, a: clamp(pa * 4), glow: GOLD, gb: 40 }); X.restore(); }
};
S.offmap = (t, sc) => {             // tirei do mapa e abri um caso
  bg(t, { gy: 600 }); dust(t, .5); const k = t - sc.a;
  const B = D.map, tOut = wt('offmap', /deixei/), tCase = wt('offmap', /caso/);
  T('MAPA DA NEXORA', 540, 210, { s: 30, f: 'PM', ls: 10, c: 'rgba(230,222,252,.7)', a: ease(ramp(k, 0, .4)) });
  const fx = 540, fy = 1560;
  B.forEach((b, n) => {
    const base = ease(ramp(k, n * .006, .35));
    let x = b.x, y = b.y, r = b.r, a = base;
    if (b.c) {
      const go = eIn(ramp(t, tOut + .15 + b.d * .7, .7));
      x = lerp(b.x, fx + (hsh(n) - .5) * 120, go); y = lerp(b.y, fy - 40, go); r = lerp(b.r, b.r * .35, go); a = base * (1 - ramp(go, .85, .15));
    }
    sphere(x, y, r, b.c && t > tOut - .1 ? 'c' : b.e ? 'e' : 'w', a);
  });
  // a pasta do caso, embaixo
  const fa = eOut(ramp(t, tOut, .5));
  X.save(); X.globalAlpha = fa; X.translate(fx, fy + lerp(200, 0, fa));
  rrect(-300, -150, 600, 300, 16); X.fillStyle = '#251852'; X.fill(); X.strokeStyle = 'rgba(240,200,112,.6)'; X.lineWidth = 3; X.stroke();
  rrect(-280, -190, 220, 56, 12); X.fillStyle = '#2c1d60'; X.fill();
  T(D.caseId, 0, 10, { s: 64, c: LAV, ls: 3 }); T('FORA DO MAPA · ' + D.offMap + ' CARTEIRAS', 0, 80, { s: 26, f: 'PM', c: GOLD, ls: 4 });
  X.restore();
  stamp('CASO ABERTO', 540, 1290, t - tCase + .1, { s: 70, c: GOLD, rot: -6 });
  portrait('present', t, sc.a, 150, 1760, 90, { tag: false });
};
S.board = (t, sc) => {              // o quadro real do caso: linhas = carteiras, trilhas = tokens
  bg(t, { gy: 800, glow: .8 }); const k = t - sc.a, s = PL.shots.tl;
  const z = lerp(1, 1.05, ease(k / (sc.b - sc.a))), cw = Math.min(s.w, 820), ch = s.h;
  const dw = 1000 * z, dh = dw * ch / cw, dx = 540 - dw / 2, dy = 330;
  T(D.caseId, 540, 220, { s: 64, ls: 4, c: LAV, a: ease(ramp(k, 0, .3)) });
  const map = shot('tl', dx, dy, dw, dh, [0, 0, cw, ch], { a: ease(ramp(k, 0, .3)) });
  if (map) {
    const tl = wt('board', /linha/), tt = wt('board', /trilha/);
    const r = s.rows[Math.min(5, s.rows.length - 1)], [ax, ay] = map(r[0], r[1]), [bx, by] = map(Math.min(cw, r[0] + r[2]) - 6, r[1] + r[3]);
    hl(ax, ay, bx - ax, by - ay, ease(ramp(t, tl, .3)) * (1 - .6 * ease(ramp(t, tt, .3))));
    label('CADA LINHA = UMA CARTEIRA', 540, dy + dh + 90, ease(ramp(t, tl, .3)));
    const l = s.lanes[0], [cx, cy] = map(l[0], l[1]), [ex, ey] = map(l[0] + l[2], s.h);
    hl(cx, cy, ex - cx, ey - cy, ease(ramp(t, tt, .3)), VIOLET);
    label('CADA TRILHA = UM TOKEN', 540, dy + dh + 180, ease(ramp(t, tt, .3)), { c: '#b9a6ff' });
  }
  goldCorners(dx - 16, dy - 16, dw + 32, dh + 32, ease(ramp(k, .1, .4)));
  portrait('point', t, sc.a, 900, 1740, 105);
};
S.band = (t, sc) => {               // a faixa dourada
  bg(t, { gy: 800, glow: .8 }); const k = t - sc.a, s = PL.shots.tl, b = s.band[0];
  const zz = ease(ramp(k, 0, 1.2)), cw = lerp(s.w, Math.min(s.w, b[2] * 3.2), zz), ch = cw * 1.05 > s.h ? s.h : cw * 1.05;
  const cx = clamp(lerp(0, b[0] + b[2] / 2 - cw / 2, zz), 0, s.w - cw), cy = clamp(lerp(0, b[1], zz) - 0, 0, s.h - ch);
  const dw = 1000, dh = dw * ch / cw, dx = 40, dy = 960 - dh / 2;
  const map = shot('tl', dx, dy, dw, dh, [cx, cy, cw, ch]);
  if (map) {
    const [ax, ay] = map(b[0], Math.max(cy, b[1])), [bx, by] = map(b[0] + b[2], Math.min(cy + ch, b[1] + b[3]));
    const p = .6 + .4 * Math.sin(t * 5);
    hl(ax - 6, ay, bx - ax + 12, by - ay, ease(ramp(t, wt('band', /dourada/), .3)) * p);
    label('JANELA SINCRONIZADA', 540, dy - 70, ease(ramp(t, wt('band', /janela/), .3)));
    label('TODAS ENTRARAM JUNTAS', 540, dy + dh + 70, ease(ramp(t, wt('band', /juntas/), .3)), { c: LAV });
  }
  goldCorners(dx - 16, dy - 16, dw + 32, dh + 32, 1);
  portrait('point', t, sc.a, 900, 1740, 105);
};
S.clues = (t, sc) => {              // as pistas
  bg(t, { gy: 700, glow: .8 }); const k = t - sc.a, s = PL.shots.clues;
  const ck = .56, dw = 640, dh = dw * s.h / s.w * ck, dy = 150, dx = 540 - dw / 2;
  const sy = lerp(0, s.h * .12, ease(k / (sc.b - sc.a)));
  const map = shot('clues', dx, dy, dw, dh, [0, sy, s.w, s.h * ck], { a: ease(ramp(k, 0, .3)) });
  goldCorners(dx - 14, dy - 14, dw + 28, dh + 28, ease(ramp(k, .1, .4)));
  const chips = [['MESMO BLOCO', /bloco/], ['MESMO TAMANHO', /tamanho/], ['SAÍDA JUNTA', /saida/]];
  chips.forEach(([c, re], n) => {
    const a = back(ramp(t, wt('clues', re) - .05, .35)); if (a <= 0) return;
    X.save(); X.globalAlpha = clamp(a); X.translate(540, dy + dh + 80 + n * 92); X.scale(a, a); label('✓ ' + c, 0, 0, 1, { s: 34, c: GOLD }); X.restore();
  });
  mandy('count', t, sc.a, 540, H + 40, 1.0, { fade: .3 });
};
S.caution = (t, sc) => {            // coordenação não é prova
  bg(t, { gy: 600 }); rain(t, .4); dust(t, .7); const k = t - sc.a;
  mandy('finger_up', t, sc.a, 540, H + 10, 1.85);
  const a = ease(ramp(t, wt('caution', /coordenacao/) - .1, .35));
  panel(110, 260, 860, 380, { a, fill: 'rgba(12,8,32,.88)', stroke: 'rgba(240,200,112,.5)' });
  T('ATENÇÃO', 540, 340, { s: 30, f: 'PM', ls: 12, c: GOLD, a: ease(ramp(k, 0, .3)) });
  T('COORDENAÇÃO', 540, 450, { s: 96, ls: 8, c: LAV, a });
  const b = ease(ramp(t, wt('caution', /prova/) - .1, .3));
  T('≠ PROVA DE GOLPE', 540, 570, { s: 64, ls: 6, c: RED, a: b, glow: 'rgba(255,122,104,.5)' });
};
S.verdict = (t, sc) => {            // o veredito é seu
  bg(t, { gy: 700 }); dust(t, .5); const k = t - sc.a;
  T('QUEM DÁ O VEREDITO', 540, 250, { s: 64, ls: 8, c: LAV, a: ease(ramp(k, 0, .4)) });
  T('É VOCÊ', 540, 350, { s: 92, ls: 10, c: GOLD, a: ease(ramp(t, wt('verdict', /voce/), .3)), glow: GOLD });
  const V = [['SUSPEITO', /suspeito/, ['#ff9d8a', '#ffd0c6', 'rgba(255,120,100,.16)']], ['INCONCLUSIVO', /inconclusivo/, ['#f2cf86', '#fff0cf', 'rgba(240,200,120,.14)']], ['LIBERADO', /liberado/, ['#9fe0b8', '#d6ffe6', 'rgba(120,220,160,.12)']]];
  V.forEach(([s, re, c], n) => {
    const tw = wt('verdict', re), on = ease(ramp(t, tw - .05, .2)), nxt = n < 2 ? wt('verdict', V[n + 1][1]) : 1e9, cur = on * (1 - .65 * ease(ramp(t, nxt - .05, .2)));
    const a = ease(ramp(k, .15 + n * .1, .4)), y = 520 + n * 170, z = 1 + .06 * cur;
    X.save(); X.translate(540, y); X.scale(z, z); X.globalAlpha = a;
    rrect(-380, -62, 760, 124, 10); X.fillStyle = cur > .05 ? c[2] : 'rgba(20,14,44,.8)'; X.fill();
    X.lineWidth = 3; X.strokeStyle = cur > .05 ? c[0] : 'rgba(180,160,255,.3)'; if (cur > .05) { X.shadowColor = c[0]; X.shadowBlur = 24 * cur; } X.stroke();
    X.restore();
    T(s, 540, y + 18, { s: 52, f: 'PM', ls: 10, c: cur > .05 ? c[1] : '#e6defc', a });
  });
  mandy('present', t, sc.a, 540, H + 10, 1.4, { fade: .25 });
};
S.more = (t, sc) => {               // e esse é só um: a parede de casos novos
  bg(t, { gy: 700 }); dust(t, .6); const k = t - sc.a, N = D.newCases, tn = wt('more', /casos/);
  const cols = 6, cw = 150, chh = 118, x0 = 540 - cols * cw / 2 + cw / 2, y0 = 470;
  for (let n = 0; n < Math.min(N, 54); n++) {
    const a = back(ramp(t, sc.a + .25 + n * .035, .3)); if (a <= 0) continue;
    const x = x0 + (n % cols) * cw, y = y0 + Math.floor(n / cols) * chh, hot = D.firstCase + n === +D.caseId.split('-').pop();
    X.save(); X.translate(x, y); X.scale(a, a); X.globalAlpha = clamp(a);
    rrect(-60, -38, 120, 82, 8); X.fillStyle = hot ? '#3a2a78' : '#1f1548'; X.fill(); X.lineWidth = 2; X.strokeStyle = hot ? GOLD : 'rgba(180,160,255,.4)'; X.stroke();
    rrect(-60, -50, 50, 16, 5); X.fillStyle = hot ? '#3a2a78' : '#1f1548'; X.fill();
    T(String(D.firstCase + n), 0, 14, { s: 30, c: hot ? GOLD : LAV, ls: 1 });
    X.restore();
  }
  const c = eOut(ramp(t, tn - .4, 1));
  T(fmt(N * c), 540, 300, { s: 150, c: GOLD, glow: GOLD, gb: 30, a: clamp(c * 3) });
  T('CASOS NOVOS ESTA NOITE', 540, 370, { s: 30, f: 'PM', ls: 8, c: LAV, a: clamp(c * 3) });
  portrait('present', t, sc.a, 900, 1740, 105);
};
S.outro = (t, sc) => {              // o arquivo está aberto: entra lá
  bg(t, { gy: 520 }); rain(t, .7); dust(t, .9); const k = t - sc.a;
  mandy('invite', t, sc.a, 560, H + 10, 1.75);
  const a = ease(ramp(k, 0, .5));
  T('NEXORA', 540, 300, { s: 170, ls: 26, c: LAV, a, glow: 'rgba(143,107,255,.6)', gb: 40 });
  T('C A B A L S', 540, 390, { s: 64, ls: 20, c: GOLD, a });
  const m = back(ramp(t, wt('outro', /menu/) - .05, .35));
  if (m > 0) { X.save(); X.translate(540, 540); X.scale(m, m); label('MENU 03 · CABALS', 0, 0, 1, { s: 40, c: GOLD }); X.restore(); }
  T('NOVO ARQUIVO · ' + D.caseId, 540, 660, { s: 30, f: 'PM', ls: 5, c: 'rgba(230,222,252,.8)', a: ease(ramp(t, wt('outro', /arquivo/), .4)) });
};

// faixa de arquivo no topo (estilo fita de investigação)
function hud(t) {
  X.save(); X.globalAlpha = .9;
  T('NEXORA CABALS', 60, 96, { s: 24, f: 'PM', ls: 6, al: 'left', c: GOLD });
  T('ARQUIVO ' + D.caseId.replace('CABALA-', ''), W - 60, 96, { s: 24, f: 'PM', ls: 4, al: 'right', c: 'rgba(230,222,252,.75)' });
  X.fillStyle = 'rgba(240,200,112,.35)'; X.fillRect(60, 116, W - 120, 1.5);
  if (Math.floor(t * 1.5) % 2 === 0) { X.fillStyle = RED; X.beginPath(); X.arc(W - 60 - 6, 140, 6, 0, 7); X.fill(); }
  T('EM ANÁLISE', W - 80, 148, { s: 18, f: 'PM', ls: 4, al: 'right', c: 'rgba(255,170,160,.8)' });
  X.restore();
}

// ---------- transições e quadro ----------
function draw(t) {
  const s = scene(t), lt = t;
  const into = t - s.a, idx = SC.indexOf(s);
  const punch = idx > 0 ? 1 + .06 * Math.exp(-into * 9) : 1;
  X.save();
  X.translate(540, 960); X.scale(punch, punch); X.translate(-540, -960);
  S[s.id](lt, s);
  X.restore();
  if (!['hook', 'sting', 'outro'].includes(s.id)) hud(t);
  const flash = idx > 0 && s.id !== 'sting' ? .22 * Math.exp(-into * 14) : 0;
  const fade = clamp((t - (PL.dur - .6)) / .6) + (t < .12 ? 1 - t / .12 : 0) * 0;
  post(t, { flash, fade, vig: s.id === 'sting' ? .8 : .62 });
}
window.renderFrame = async f => {
  const t = f / FPS;
  for (let k = 0; k < 6; k++) { pending = []; draw(t); if (!pending.length) break; await Promise.all(pending); }
  evict();
  return true;
};
// efeitos sonoros do site (nome, segundo, ganho), na mesma ordem dos acontecimentos da imagem
window.EVENTS = () => {
  const E = [], e = (n, t, g = 1) => E.push({ n, t: Math.max(0, t), g });
  e('swell', 0, .9);
  e('swoosh', wt('hook', /aberto/) - .15, .8);
  e('pulse', wt('hook', /cabals/, 1) - .12, .55);
  e('rise', T0('mandy') - .3, .35);
  e('wallet', wt('perfect', /nota/) - .05, .5); e('wallet', wt('perfect', /lucro/) - .05, .45); e('wallet', wt('perfect', /entradas/) - .05, .45);
  e('err', T0('cross') + .35, .7);
  e('tick', wt('block', /bloco/) - .1, 1); e('token', wt('block', /menos/) - .05, .45);
  e('pulse', wt('sting', /padrao/) - .06, .8);
  e('swoosh', wt('offmap', /deixei/) + .1, .7); e('chime', wt('offmap', /caso/) - .05, .45);
  e('tick', wt('board', /linha/) - .05, 1); e('tick', wt('board', /trilha/) - .05, 1);
  e('blip', wt('band', /dourada/) - .05, 1);
  e('tick', wt('clues', /bloco/) - .05, 1); e('tick', wt('clues', /tamanho/) - .05, 1); e('tick', wt('clues', /saida/) - .05, 1);
  e('tick', wt('verdict', /suspeito/) - .05, 1); e('tick', wt('verdict', /inconclusivo/) - .05, 1); e('tick', wt('verdict', /liberado/) - .05, 1);
  if (PH.more) e('token', wt('more', /casos/) - .1, .4);
  e('chime', wt('outro', /menu/) - .05, .4);
  e('rev', PL.dur - 1.1, .6);
  return E;
};
window.CUES = () => ({ groove: 0.0, sting: T0('sting') - .05, resume: T0('offmap') - .1 });
window.ready = document.fonts.ready.then(() => Promise.all(['BC', 'PM'].map(f => document.fonts.load(`400 40px ${f}`)))).then(() => true);
