// Motor da animação do vídeo TOP 5 DO RADAR (o mesmo motor do vídeo do MAPA DO DEV): tudo desenhado num canvas 1920×1080, como função pura do tempo (qualquer quadro
// sai igual em qualquer ordem, então o render.js divide o vídeo entre vários navegadores).
// NXA.init(lang) carrega fontes e imagens; NXA.frame(t) desenha o quadro do instante t (s).
(function () {
  'use strict';
  // raio negativo (bolha nascendo com Ez.back, contorno mais grosso que a bolha) vira 0 em vez de erro
  const P2 = CanvasRenderingContext2D.prototype, _arc = P2.arc, _ell = P2.ellipse;
  P2.arc = function (x, y, r, a0, a1, cc) { return _arc.call(this, x, y, r > 0 ? r : 0, a0, a1, cc); };
  const _rg = P2.createRadialGradient, _at = P2.arcTo;
  P2.createRadialGradient = function (x0, y0, r0, x1, y1, r1) { return _rg.call(this, x0, y0, r0 > 0 ? r0 : 0, x1, y1, r1 > 0 ? r1 : 0); };
  P2.arcTo = function (x1, y1, x2, y2, r) { return _at.call(this, x1, y1, x2, y2, r > 0 ? r : 0); };
  P2.ellipse = function (x, y, rx, ry, ro, a0, a1, cc) { return _ell.call(this, x, y, rx > 0 ? rx : 0, ry > 0 ? ry : 0, ro, a0, a1, cc); };
  const W = 1920, H = 1080, TAU = Math.PI * 2, CX = 960, CY = 500, CAPX = 1090;
  const cv = document.getElementById('c'), X = cv.getContext('2d');
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const acc = mk(W, H), tmp = mk(W, H), rC = mk(W, H), cC = mk(W, H), sm = mk(480, 270), sm2 = mk(240, 135), vig = mk(W, H);
  const aX = acc.getContext('2d'), tX = tmp.getContext('2d'), rX = rC.getContext('2d'), cX = cC.getContext('2d'), sX = sm.getContext('2d'), s2X = sm2.getContext('2d');
  let TL, T, B, SC, EV = {}, IMG = {}, FACE = {}, LANG;

  // ------------------------------------------------------------------ utilidades
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, p) => a + (b - a) * p;
  const pr = (t, a, b) => cl((t - a) / (b - a));
  const Ez = {
    o2: p => 1 - (1 - p) ** 2, o3: p => 1 - (1 - p) ** 3, o5: p => 1 - (1 - p) ** 5, i2: p => p * p, i3: p => p * p * p,
    io3: p => p < .5 ? 4 * p * p * p : 1 - (-2 * p + 2) ** 3 / 2,
    ox: p => p >= 1 ? 1 : 1 - 2 ** (-10 * p), ix: p => p <= 0 ? 0 : 2 ** (10 * p - 10),
    back: (p, s = 1.70158) => 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2,
    el: p => p <= 0 ? 0 : p >= 1 ? 1 : 2 ** (-10 * p) * Math.sin((p * 10 - .75) * TAU / 3) + 1
  };
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const noise = (t, s) => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return lerp(hash(i + s * 91.7), hash(i + 1 + s * 91.7), u) * 2 - 1; };
  const RGB = {};
  function rgba(hex, a) {
    let c = RGB[hex];
    if (!c) { const h = hex.replace('#', ''); c = RGB[hex] = [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
    return `rgba(${c[0]},${c[1]},${c[2]},${cl(a)})`;
  }
  function mixHex(a, b, p) {
    rgba(a, 1); rgba(b, 1); const A = RGB[a], Bc = RGB[b];
    return '#' + [0, 1, 2].map(i => Math.round(lerp(A[i], Bc[i], p)).toString(16).padStart(2, '0')).join('');
  }
  const short = a => a.slice(0, 6) + '…' + a.slice(-4);
  const F = (w, s, f = 'BC') => `${w} ${s}px ${f}`;

  const COL = {gold: '#f3c86b', buy: '#4fdc9b', ok: '#4fdc9b', burn: '#ff9a4a', sell: '#ff4d5e', eth: '#8fb0ff', side: '#5fd4d0',
    serial: '#ff9a4a', contract: '#a78bff', grey: '#9fb0dd', white: '#f2f5ff', blue: '#6f8dff'};
  const PAL = {
    gold: {l: '#fff3cc', b: '#d9a640', d: '#2e1d03', g: '#f3c86b'},
    buy: {l: '#dcfff0', b: '#25b375', d: '#032417', g: '#4fdc9b'},
    ok: {l: '#dcfff0', b: '#25b375', d: '#032417', g: '#4fdc9b'},
    burn: {l: '#ffe4cc', b: '#e3762a', d: '#2e1002', g: '#ff9a4a'},
    sell: {l: '#ffd6da', b: '#dc2a3a', d: '#2e0207', g: '#ff4d5e'},
    eth: {l: '#e6edff', b: '#4a6de0', d: '#070f33', g: '#8fb0ff'},
    side: {l: '#dbfffd', b: '#26a9a4', d: '#032624', g: '#5fd4d0'},
    serial: {l: '#ffe4cc', b: '#e3762a', d: '#2e1002', g: '#ff9a4a'},
    grey: {l: '#e2e8f8', b: '#56638c', d: '#0a0f22', g: '#9fb0dd'},
    blue: {l: '#dfe7ff', b: '#3653d6', d: '#060b2c', g: '#6f8dff'},
    contract: {l: '#ece4ff', b: '#6a4fd6', d: '#120833', g: '#a78bff'}
  };

  // ------------------------------------------------------------------ eventos da linha do tempo
  function prepEvents() {
    EV = {flash: [], shake: [], glitch: [], mb: [], say: [], gap: []};
    for (const e of TL.E) {
      if (e.k === 'flash') EV.flash.push(e); else if (e.k === 'shake') EV.shake.push(e); else if (e.k === 'glitch') EV.glitch.push(e);
      else if (e.k === 'mb') EV.mb.push(e); else if (e.k === 'say') EV.say.push(e); else if (e.k === 'mus' && e.type === 'gap') EV.gap.push(e);
    }
  }
  // pulso da batida (só onde a música toca)
  function kick(t) {
    const n = Math.floor(t / B + 1e-6), tb = n * B;
    if (EV.gap.some(g => tb >= g.t0 - 1e-3 && tb < g.t1 - 1e-3)) return 0;
    if (t > TL.dur - 1.6) return 0;
    return Math.exp(-(t - tb) * 9);
  }
  function shakeAt(t) {
    let x = 0, y = 0, r = 0;
    for (const e of EV.shake) {
      const d = t - e.t; if (d < 0 || d > .6) continue;
      const a = e.a * Math.exp(-d * 11);
      x += a * noise(t * 38, e.t * 3 + 1); y += a * noise(t * 38, e.t * 3 + 2); r += a * .0007 * noise(t * 30, e.t * 3 + 3);
    }
    return {x, y, r};
  }
  function flashAt(t) {
    const out = [];
    for (const e of EV.flash) { const d = t - e.t; if (d >= 0 && d < .5) out.push([e.c, e.a * Math.exp(-d / .085)]); }
    return out;
  }
  function chromaAt(t) { let c = 0; for (const e of EV.shake) { const d = t - e.t; if (d >= 0 && d < .4) c += e.a * .28 * Math.exp(-d * 13); } return c; }
  function glitchAt(t) { for (const e of EV.glitch) { const d = t - e.t; if (d >= 0 && d < e.d) return 1 - d / e.d; } return 0; }
  function mbAt(t) { for (const e of EV.mb) if (t >= e.t0 && t < e.t1) return e.n; return 1; }

  // ------------------------------------------------------------------ desenho básico
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
  function txt(c, s, x, y, o = {}) {
    c.save();
    c.font = F(o.w || 700, o.s || 40, o.f || 'BC'); c.letterSpacing = (o.ls || 0) + 'px';
    c.textAlign = o.a || 'center'; c.textBaseline = o.bl || 'middle';
    c.globalAlpha *= (o.al ?? 1);
    if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = o.gb || 18; }
    c.fillStyle = o.c || '#fff';
    c.fillText(s, x, y);
    c.restore();
  }
  // texto em partes com cores diferentes, centrado em x
  function rich(c, parts, x, y, o = {}) {
    c.save();
    c.font = F(o.w || 800, o.s || 100, o.f || 'BC'); c.letterSpacing = (o.ls ?? 4) + 'px'; c.textBaseline = 'middle'; c.textAlign = 'left';
    const ws = parts.map(p => c.measureText(p.t).width), tw = ws.reduce((a, b) => a + b, 0);
    let px = x - tw * (o.a === 'left' ? 0 : .5);
    parts.forEach((p, i) => {
      c.save(); if (p.glow || o.glow) { c.shadowColor = p.glow || o.glow; c.shadowBlur = o.gb || 30; }
      c.fillStyle = p.c || o.c || '#fff'; c.fillText(p.t, px, y); c.restore(); px += ws[i];
    });
    c.restore();
    return tw;
  }
  const GL = 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#$%&*+=<>';
  // texto que "decodifica" letra a letra, com as letras no lugar final (sem tremer)
  function decode(c, s, x, y, p, o = {}) {
    c.save();
    c.font = F(o.w || 700, o.s || 40, o.f || 'BC'); c.letterSpacing = (o.ls || 0) + 'px'; c.textBaseline = 'middle'; c.textAlign = 'left';
    const tw = c.measureText(s).width; let x0 = o.a === 'left' ? x : x - tw / 2;
    if (o.glow) { c.shadowColor = o.glow; c.shadowBlur = o.gb || 18; }
    c.globalAlpha *= (o.al ?? 1);
    const n = s.length, seed = o.seed || 1, fr = Math.floor((o.t || 0) * 30);
    for (let i = 0; i < n; i++) {
      const ch = s[i]; if (ch === ' ') continue;
      const th = (o.ord ? hash(i * 3.1 + seed) : i / n) * .65, xi = x0 + c.measureText(s.slice(0, i)).width;
      if (p >= th + .35) { c.fillStyle = o.c || '#fff'; c.fillText(ch, xi, y); }
      else if (p > th) { c.fillStyle = o.cg || rgba(o.c2 || '#8fb0ff', .9); c.fillText(GL[Math.floor(hash(seed + i * 7.3 + fr) * GL.length)], xi, y); }
    }
    c.restore();
    return tw;
  }
  // "batida": texto que entra grande e assenta, com o espaçamento fechando
  function slam(c, parts, x, y, lt, o = {}) {
    if (lt < 0) return;
    const p = Ez.ox(cl(lt / (o.dur || .3)));
    c.save(); c.translate(x, y);
    const sc = lerp(o.from || 1.55, 1, p) * (o.sc || 1); c.scale(sc, sc);
    if (o.rot) c.rotate(o.rot * (1 - p));
    c.globalAlpha *= cl(lt / .05) * (o.al ?? 1);
    rich(c, parts, 0, 0, {s: o.s, w: o.w || 800, ls: lerp(o.ls0 ?? 36, o.ls ?? 4, p), glow: o.glow, gb: o.gb});
    c.restore();
  }
  // legenda cinética: palavras entram uma a uma
  function kcap(c, words, keys, x, y, lt, o = {}) {
    if (lt < 0) return;
    const s = o.s || 60, st = o.st || .065;
    c.save(); c.font = F(800, s); c.letterSpacing = '2px'; c.textBaseline = 'middle'; c.textAlign = 'left';
    const sp = s * .3, ws = words.map(w => c.measureText(w).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
    let px = x - tw / 2;
    const out = o.out != null ? cl((lt - o.out) / .18) : 0;
    words.forEach((w, i) => {
      const lw = lt - i * st;
      if (lw > 0) {
        const p = Ez.ox(cl(lw / .28)), key = keys && keys.includes(i);
        c.save(); c.translate(px + ws[i] / 2, y + (1 - p) * s * .55 - out * s * .5);
        const scl = lerp(1.35, 1, p) * (key ? 1 + .06 * kick(o.T || 0) : 1); c.scale(scl, scl);
        c.globalAlpha *= cl(lw / .07) * (1 - out);
        if (key) { c.shadowColor = o.kc || COL.gold; c.shadowBlur = 22; }
        c.fillStyle = key ? (o.kc || COL.gold) : '#ffffff'; c.textAlign = 'center'; c.fillText(w, 0, 0);
        c.restore();
      }
      px += ws[i] + sp;
    });
    c.restore();
  }
  function icon(c, kind, x, y, s, col, p = 1) {
    c.save(); c.translate(x, y); c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = col; c.lineWidth = s * .2;
    c.beginPath();
    if (kind === 'ok') {
      const a = [-.5, .02], b = [-.14, .38], d = [.52, -.36], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(d[0] - b[0], d[1] - b[1]), L = (l1 + l2) * p;
      c.moveTo(a[0] * s, a[1] * s);
      if (L <= l1) c.lineTo(lerp(a[0], b[0], L / l1) * s, lerp(a[1], b[1], L / l1) * s);
      else { c.lineTo(b[0] * s, b[1] * s); const q = (L - l1) / l2; c.lineTo(lerp(b[0], d[0], q) * s, lerp(b[1], d[1], q) * s); }
    } else {
      const q1 = cl(p * 2), q2 = cl(p * 2 - 1);
      c.moveTo(-.42 * s, -.42 * s); c.lineTo(lerp(-.42, .42, q1) * s, lerp(-.42, .42, q1) * s);
      if (q2 > 0) { c.moveTo(.42 * s, -.42 * s); c.lineTo(lerp(.42, -.42, q2) * s, lerp(-.42, .42, q2) * s); }
    }
    c.stroke(); c.restore();
  }
  function flame(c, x, y, s, col, t = 0) {
    c.save(); c.translate(x, y + s * .06); c.scale(s / 44, s / 44);
    const w = Math.sin(t * 13) * 1.6, w2 = Math.sin(t * 17 + 1) * 1.2;
    const g = c.createLinearGradient(0, -24, 0, 22); g.addColorStop(0, '#fff6d8'); g.addColorStop(.45, '#ffb347'); g.addColorStop(1, '#a3260a');
    c.fillStyle = g;
    c.beginPath(); c.moveTo(2 + w, -26);
    c.bezierCurveTo(10, -14, 19, -6, 17, 7); c.bezierCurveTo(15, 18, 7, 22, 0, 22); c.bezierCurveTo(-8, 22, -16, 17, -17, 6);
    c.bezierCurveTo(-18, -3, -12, -8, -11 + w2, -17); c.bezierCurveTo(-8, -10, -6, -8, -4, -7); c.bezierCurveTo(-5, -14, -2, -20, 2 + w, -26); c.fill();
    const g2 = c.createLinearGradient(0, -6, 0, 20); g2.addColorStop(0, '#fffbe8'); g2.addColorStop(1, '#ffd27a');
    c.fillStyle = g2; c.beginPath(); c.moveTo(1 + w2 * .5, -6); c.bezierCurveTo(7, 2, 9, 8, 8, 12); c.bezierCurveTo(7, 18, -7, 18, -8, 12); c.bezierCurveTo(-9, 6, -4, 2, 1 + w2 * .5, -6); c.fill();
    c.restore();
  }
  // esfera de vidro
  function sphere(c, x, y, r, P, o = {}) {
    const a = o.al ?? 1; if (a <= 0.003 || r <= .5) return;
    c.save(); c.globalAlpha *= a;
    const gs = o.gs || 2.4, gi = o.gi ?? 1;
    if (gi > 0) {
      const gl = c.createRadialGradient(x, y, r * .55, x, y, r * gs);
      gl.addColorStop(0, rgba(P.g, .42 * gi)); gl.addColorStop(.45, rgba(P.g, .12 * gi)); gl.addColorStop(1, rgba(P.g, 0));
      c.globalCompositeOperation = 'lighter'; c.fillStyle = gl; c.beginPath(); c.arc(x, y, r * gs, 0, TAU); c.fill(); c.globalCompositeOperation = 'source-over';
    }
    const g = c.createRadialGradient(x - r * .34, y - r * .42, r * .04, x + r * .1, y + r * .12, r * 1.08);
    g.addColorStop(0, P.l); g.addColorStop(.42, P.b); g.addColorStop(1, P.d);
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    // luz de recorte embaixo à direita
    const rg = c.createLinearGradient(x - r, y - r, x + r, y + r);
    rg.addColorStop(0, rgba('#ffffff', .05)); rg.addColorStop(.6, rgba(P.g, 0)); rg.addColorStop(1, rgba(P.g, .95));
    c.strokeStyle = rg; c.lineWidth = Math.max(1.5, r * .07); c.beginPath(); c.arc(x, y, r - c.lineWidth / 2, 0, TAU); c.stroke();
    c.strokeStyle = rgba('#ffffff', .22); c.lineWidth = 1.2; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke();
    // reflexo
    const s = c.createRadialGradient(x - r * .36, y - r * .5, 0, x - r * .36, y - r * .5, r * .62);
    s.addColorStop(0, 'rgba(255,255,255,.9)'); s.addColorStop(.3, 'rgba(255,255,255,.28)'); s.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = s; c.beginPath(); c.ellipse(x - r * .3, y - r * .47, r * .52, r * .3, -.55, 0, TAU); c.fill();
    c.fillStyle = 'rgba(255,255,255,.5)'; c.beginPath(); c.ellipse(x + r * .42, y + r * .5, r * .16, r * .07, -.7, 0, TAU); c.fill();
    if (o.ring) {
      c.lineWidth = o.rw || 2.2; c.strokeStyle = rgba(o.rc || P.g, .9);
      if (o.dash) { c.setLineDash([r * .2, r * .13]); c.lineDashOffset = -(o.dashOff || 0); }
      c.beginPath(); c.arc(x, y, r * (o.rr || 1.2), 0, TAU); c.stroke(); c.setLineDash([]);
    }
    c.restore();
  }
  function shock(c, x, y, p, R, col, w = 10) {
    if (p <= 0 || p >= 1) return;
    c.save(); c.globalCompositeOperation = 'lighter';
    c.strokeStyle = rgba(col, (1 - p) ** 1.4 * .9); c.lineWidth = w * (1 - p) + 1;
    c.beginPath(); c.arc(x, y, R * Ez.o3(p), 0, TAU); c.stroke(); c.restore();
  }
  function burst(c, x, y, dt, n, col, o = {}) {
    if (dt < 0 || dt > (o.life || .9)) return;
    const life = o.life || .9, V = o.v || 900, seed = o.seed || 1;
    c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const a = hash(i * 1.37 + seed) * TAU, v = V * (.25 + hash(i * 2.11 + seed) * .75), k = 5;
      const d = v * (1 - Math.exp(-k * dt)) / k, px = x + Math.cos(a) * d, py = y + Math.sin(a) * d;
      const al = (1 - dt / life) ** 1.3, sz = (o.sz || 2.6) * (.5 + hash(i * 3.7 + seed));
      const vx = Math.cos(a) * v * Math.exp(-k * dt) * .018, vy = Math.sin(a) * v * Math.exp(-k * dt) * .018;
      c.strokeStyle = rgba(col, al); c.lineWidth = sz; c.lineCap = 'round';
      c.beginPath(); c.moveTo(px - vx, py - vy); c.lineTo(px, py); c.stroke();
    }
    c.restore();
  }
  // curva com fluxo de partículas e seta
  function curve(c, x0, y0, x1, y1, o) {
    const p = o.p ?? 1; if (p <= 0) return;
    const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, bend = o.bend ?? .18;
    const qx = (x0 + x1) / 2 - dy / L * bend * L, qy = (y0 + y1) / 2 + dx / L * bend * L;
    const pt = u => [(1 - u) ** 2 * x0 + 2 * (1 - u) * u * qx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * qy + u * u * y1];
    const u0 = (o.r0 || 0) / L * 1.04, u1e = 1 - (o.r1 || 0) / L * 1.04, u1 = lerp(u0, u1e, p);
    const col = o.c, w = o.w || 2.6, al = o.al ?? 1;
    const path = (a, b) => { c.beginPath(); const N = 36; for (let i = 0; i <= N; i++) { const [x, y] = pt(lerp(a, b, i / N)); i ? c.lineTo(x, y) : c.moveTo(x, y); } };
    c.save(); c.lineCap = 'round'; c.globalAlpha *= al;
    if (o.dash) c.setLineDash([10, 9]);
    c.strokeStyle = rgba(col, .16); c.lineWidth = w * 5; path(u0, u1); c.stroke();
    c.strokeStyle = rgba(col, .85); c.lineWidth = w; path(u0, u1); c.stroke();
    c.setLineDash([]);
    // seta no fim
    if (p > .96 && o.arrow !== false) {
      const [ax, ay] = pt(u1e), [bx, by] = pt(u1e - .02), an = Math.atan2(ay - by, ax - bx), s = 9 + w * 2;
      c.fillStyle = rgba(col, .95); c.beginPath(); c.moveTo(ax, ay); c.lineTo(ax - Math.cos(an - .45) * s, ay - Math.sin(an - .45) * s);
      c.lineTo(ax - Math.cos(an + .45) * s, ay - Math.sin(an + .45) * s); c.closePath(); c.fill();
    }
    // fluxo
    if (o.flow != null && p > .5) {
      const n = o.np || 4; c.globalCompositeOperation = 'lighter';
      for (let j = 0; j < n; j++) {
        const f = ((o.flow * (o.fs || .9) + j / n) % 1), u = lerp(u0, u1, f), [fx, fy] = pt(u);
        const g = c.createRadialGradient(fx, fy, 0, fx, fy, 10 + w * 2); g.addColorStop(0, rgba('#ffffff', .95)); g.addColorStop(.25, rgba(col, .8)); g.addColorStop(1, rgba(col, 0));
        c.fillStyle = g; c.beginPath(); c.arc(fx, fy, 10 + w * 2, 0, TAU); c.fill();
      }
    }
    c.restore();
    return pt;
  }
  function chip(c, s, x, y, col, lt, o = {}) {
    if (lt < 0) return;
    const p = Ez.back(cl(lt / .32), 2.4), sz = o.s || 34;
    c.save(); c.translate(x, y); c.scale(p, p); c.globalAlpha *= cl(lt / .06);
    c.font = F(700, sz); c.letterSpacing = '2px';
    const w = c.measureText(s).width + sz * 1.3, h = sz * 1.55;
    c.fillStyle = rgba('#070a16', .82); rr(c, -w / 2, -h / 2, w, h, h / 2); c.fill();
    c.shadowColor = col; c.shadowBlur = 18; c.strokeStyle = rgba(col, .95); c.lineWidth = 2.5; rr(c, -w / 2, -h / 2, w, h, h / 2); c.stroke(); c.shadowBlur = 0;
    c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 0, 2);
    c.restore();
  }
  // carimbo do veredito
  function stamp(c, s, kind, x, y, lt, col, o = {}) {
    if (lt < 0) return;
    const p = Ez.ox(cl(lt / .26)), sz = o.s || 92;
    c.save(); c.translate(x, y); c.rotate(lerp(-.16, -.045, p)); const sc = lerp(2.3, 1, p) * (1 + .025 * kick(o.T || 0)); c.scale(sc, sc);
    c.globalAlpha *= cl(lt / .05);
    c.font = F(800, sz); c.letterSpacing = '3px';
    const tw = c.measureText(s).width, isz = sz * .78, pad = sz * .5, w = tw + isz + pad * 2.6, h = sz * 1.42;
    c.fillStyle = rgba('#05070e', .8); rr(c, -w / 2, -h / 2, w, h, 16); c.fill();
    c.shadowColor = col; c.shadowBlur = 40; c.strokeStyle = col; c.lineWidth = 6; rr(c, -w / 2, -h / 2, w, h, 16); c.stroke();
    c.shadowBlur = 0; c.lineWidth = 1.6; c.strokeStyle = rgba(col, .55); rr(c, -w / 2 + 11, -h / 2 + 11, w - 22, h - 22, 9); c.stroke();
    icon(c, kind, -w / 2 + pad + isz / 2, 0, isz, col, Ez.o3(cl((lt - .06) / .25)));
    c.shadowColor = col; c.shadowBlur = 24; c.fillStyle = col; c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText(s, -w / 2 + pad + isz + pad * .6, sz * .04);
    c.restore();
  }
  function spinner(c, x, y, r, t, col) {
    c.save(); c.lineCap = 'round'; c.strokeStyle = rgba(col, .25); c.lineWidth = 3; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke();
    c.strokeStyle = col; c.shadowColor = col; c.shadowBlur = 10; c.beginPath(); c.arc(x, y, r, t * 9, t * 9 + 1.9); c.stroke(); c.restore();
  }
  function xLogo(c, x, y, s, col) {
    c.save(); c.translate(x - s / 2, y - s / 2); c.scale(s / 24, s / 24); c.fillStyle = col;
    c.fill(new Path2D('M18.9 2H22l-7.6 8.7L23 22h-6.6l-5.2-6.8L5.2 22H2l8.1-9.3L1.5 2h6.8l4.7 6.2zm-1.2 18h1.8L7.4 3.9H5.5z')); c.restore();
  }

  // ------------------------------------------------------------------ fundo
  function bg(c, t, tint, amt = 1) {
    c.fillStyle = '#02040a'; c.fillRect(0, 0, W, H);
    const k = kick(t);
    const tc = tint || '#2a4bd8';
    let g = c.createRadialGradient(CX, CY, 40, CX, CY, 980);
    g.addColorStop(0, rgba(tc, (.30 + k * .07) * amt)); g.addColorStop(.45, rgba(tc, .09 * amt)); g.addColorStop(1, rgba(tc, 0));
    c.fillStyle = g; c.fillRect(0, 0, W, H);
    // nebulosas
    const n1x = 420 + Math.sin(t * .21) * 80, n2x = 1500 + Math.cos(t * .17) * 90;
    g = c.createRadialGradient(n1x, 260, 0, n1x, 260, 620); g.addColorStop(0, rgba('#3b2a8f', .16)); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    g = c.createRadialGradient(n2x, 820, 0, n2x, 820, 680); g.addColorStop(0, rgba('#123c7a', .2)); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    // chão quadriculado em perspectiva
    const y0 = 690, sp = .55 + k * .9;
    c.save(); c.globalCompositeOperation = 'lighter';
    const vg = c.createLinearGradient(0, y0, 0, H); vg.addColorStop(0, rgba(tc, 0)); vg.addColorStop(1, rgba(tc, .34 * amt));
    c.strokeStyle = vg; c.lineWidth = 1.2; c.beginPath();
    for (let j = -16; j <= 16; j++) { c.moveTo(CX + j * 12, y0); c.lineTo(CX + j * 330, H + 40); }
    c.stroke();
    const sc = (t * sp) % 1;
    for (let i = 1; i < 22; i++) {
      const d = i - sc; if (d < .35) continue;
      const y = y0 + 300 / d; if (y > H + 5) continue;
      c.strokeStyle = rgba(tc, cl(.55 / d) * .55 * amt); c.lineWidth = 1.2; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke();
    }
    c.restore();
    // horizonte
    g = c.createLinearGradient(0, y0 - 60, 0, y0 + 40); g.addColorStop(0, rgba(tc, 0)); g.addColorStop(.6, rgba(tc, .16 * amt)); g.addColorStop(1, rgba(tc, 0));
    c.fillStyle = g; c.fillRect(0, y0 - 60, W, 100);
    // poeira
    c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 110; i++) {
      const sp2 = 8 + hash(i * 1.9) * 26, x = ((hash(i * 3.3) * W + t * sp2) % (W + 40)) - 20, y = hash(i * 5.1) * H + Math.sin(t * .6 + i) * 8;
      const a = (.12 + hash(i * 7.7) * .4) * (.6 + .4 * Math.sin(t * 2 + i * 1.3)), s = .6 + hash(i * 2.9) * 1.8;
      c.fillStyle = rgba(i % 7 === 0 ? '#f3c86b' : '#9fb8ff', a); c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill();
    }
    c.restore();
  }
  // moldura de HUD fixa
  function hud(c, t, al = 1) {
    if (al <= 0) return;
    c.save(); c.globalAlpha *= al;
    c.strokeStyle = rgba('#9fb8ff', .45); c.lineWidth = 2;
    const m = 34, L = 46;
    [[m, m, 1, 1], [W - m, m, -1, 1], [m, H - m, 1, -1], [W - m, H - m, -1, -1]].forEach(([x, y, sx, sy]) => {
      c.beginPath(); c.moveTo(x, y + sy * L); c.lineTo(x, y); c.lineTo(x + sx * L, y); c.stroke();
    });
    txt(c, T.hudL, 96, 56, {f: 'PM', w: 400, s: 17, ls: 4, a: 'left', c: rgba('#c9d4ff', .75)});
    txt(c, T.hudR, W - 96, 56, {f: 'PM', w: 400, s: 17, ls: 4, a: 'right', c: rgba('#c9d4ff', .75)});
    const fr = Math.floor(t * 60), tc = `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(Math.floor(t) % 60).padStart(2, '0')}:${String(fr % 60).padStart(2, '0')}`;
    c.font = F(400, 17, 'PM'); c.letterSpacing = '3px'; const hw = c.measureText('ON-CHAIN ' + tc).width;
    c.fillStyle = rgba('#ff4d5e', .55 + .45 * (Math.floor(t * 2) % 2)); c.beginPath(); c.arc(W - 96 - hw - 18, H - 57, 6, 0, TAU); c.fill();
    txt(c, 'ON-CHAIN ' + tc, W - 96, H - 56, {f: 'PM', w: 400, s: 17, ls: 3, a: 'right', c: rgba('#c9d4ff', .7)});
    c.restore();
  }

  // ------------------------------------------------------------------ a Mandy (retrato redondo + legenda da fala)
  function faceOf(img) {
    const w = 160, h = Math.round(160 * img.height / img.width), cc = mk(w, h), x = cc.getContext('2d');
    x.drawImage(img, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data;
    let top = -1; for (let y = 0; y < h && top < 0; y++) for (let i = Math.floor(w * .3); i < w * .7; i++) if (d[(y * w + i) * 4 + 3] > 128) { top = y; break; }
    const xs = [];
    for (let y = top; y < Math.min(h, top + Math.round(h * .12)); y++) {
      let best = null; let i = 0;
      while (i < w) {
        if (d[(y * w + i) * 4 + 3] > 128) { let j = i; while (j < w && d[(y * w + j) * 4 + 3] > 128) j++; const mid = (i + j) / 2; if (!best || Math.abs(mid - w / 2) < Math.abs(best - w / 2)) best = mid; i = j; } else i++;
      }
      if (best != null) xs.push(best);
    }
    xs.sort((a, b) => a - b);
    const cxp = xs.length ? xs[Math.floor(xs.length / 2)] : w / 2;
    return {x: cxp / w * img.width, y: top / h * img.height};
  }
  function portrait(c, pose, x, y, r, talk, al) {
    const img = IMG['b' + String(pose).padStart(2, '0')] || IMG.b00; if (!img || al <= 0) return;
    const f = FACE[pose] || FACE[0], side = img.height * .31, sx = f.x - side / 2, sy = Math.max(0, f.y - side * .06);
    c.save(); c.globalAlpha *= al;
    // anel
    const pul = .5 + .5 * talk;
    c.save(); c.globalCompositeOperation = 'lighter';
    const g = c.createRadialGradient(x, y, r * .9, x, y, r * (1.6 + .3 * pul)); g.addColorStop(0, rgba(COL.gold, .35 * pul)); g.addColorStop(1, rgba(COL.gold, 0));
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r * 1.9, 0, TAU); c.fill(); c.restore();
    c.fillStyle = '#0b1440'; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill();
    const bgG = c.createRadialGradient(x, y - r * .3, 0, x, y, r); bgG.addColorStop(0, '#2a46c8'); bgG.addColorStop(1, '#081030'); c.fillStyle = bgG; c.fill();
    c.save(); c.beginPath(); c.arc(x, y, r - 1, 0, TAU); c.clip();
    c.drawImage(img, sx, sy, side, side, x - r, y - r, r * 2, r * 2); c.restore();
    c.strokeStyle = COL.gold; c.lineWidth = 3 + 2 * pul; c.shadowColor = COL.gold; c.shadowBlur = 12 + 14 * pul; c.beginPath(); c.arc(x, y, r + 3, 0, TAU); c.stroke();
    c.restore();
  }
  function sayLayer(c, t) {
    for (const e of EV.say) {
      const a0 = e.t - .25, a1 = e.t + e.d + .3; if (t < a0 || t > a1) continue;
      const lt = t - e.t, al = cl((t - a0) / .2) * cl((a1 - t) / .25), ent = Ez.ox(cl((t - a0) / .35));
      const talking = lt > e.on && lt < e.off, talk = talking ? .5 + .5 * Math.abs(Math.sin(lt * 19)) * (.6 + .4 * Math.sin(lt * 7.3)) : 0;
      const px = 118 - (1 - ent) * 220, py = 952, r = 58;
      c.save(); c.globalAlpha *= al;
      // painel da legenda
      const bx = px + r + 20, bw = 400;
      c.font = F(600, 29); c.letterSpacing = '1px';
      const words = e.text.split(' '), lines = []; let cur = '';
      for (const w of words) { const n = cur ? cur + ' ' + w : w; if (c.measureText(n).width > bw - 40 && cur) { lines.push(cur); cur = w; } else cur = n; }
      if (cur) lines.push(cur);
      const bh = 50 + lines.length * 34, by = 1004 - bh;
      c.fillStyle = rgba('#060a1a', .78); rr(c, bx, by, bw, bh, 14); c.fill();
      c.strokeStyle = rgba(COL.gold, .5); c.lineWidth = 1.5; rr(c, bx, by, bw, bh, 14); c.stroke();
      txt(c, 'MANDY', bx + 20, by + 24, {f: 'PM', w: 400, s: 15, ls: 5, a: 'left', c: COL.gold});
      // palavras acendem no tempo da voz
      const total = e.text.length, prog = cl((lt - e.on) / (e.off - e.on)) * total;
      let ci = 0;
      lines.forEach((ln, li) => {
        let xx = bx + 20; const yy = by + 58 + li * 34;
        ln.split(' ').forEach(w => {
          const lit = cl((prog - ci) / Math.max(2, w.length));
          c.font = F(600, 29); c.letterSpacing = '1px'; c.textAlign = 'left'; c.textBaseline = 'middle';
          c.fillStyle = lit > 0 ? mixHex('#4d5a85', '#ffffff', lit) : '#4d5a85'; c.fillText(w, xx, yy);
          xx += c.measureText(w + ' ').width; ci += w.length + 1;
        });
      });
      c.restore();
      portrait(c, e.pose || 0, px, py, r, talk, al);
    }
  }

  // ------------------------------------------------------------------ mapa: nós, ligações e rótulos
  function labH(lines) { const L = lines.filter(Boolean); let h = 0; L.forEach((l, i) => { h += i ? (L[i - 1].s || 18) / 2 + (l.s || 18) / 2 + 6 : 0; }); return {h, first: (L[0] && L[0].s) || 18, last: (L[L.length - 1] && L[L.length - 1].s) || 18}; }
  function nodeLabel(c, x, y, lines, al, side) {
    if (al <= 0) return;
    c.save(); c.globalAlpha *= al;
    const L = lines.filter(Boolean), a = side === 'r' ? 'left' : side === 'l' ? 'right' : 'center';
    let yy = y;
    L.forEach((l, i) => {
      if (i) yy += (L[i - 1].s || 18) / 2 + (l.s || 18) / 2 + 6;
      txt(c, l.t, x, yy, {f: l.f || 'PM', w: l.w || 400, s: l.s || 18, ls: l.ls ?? 3, a, c: l.c || '#c9d4ff', glow: l.glow, gb: 14});
    });
    c.restore();
  }
  // um nó do mapa: aparece com elástico saindo do dev
  function node(c, n, t) {
    const pt = t - n.t; if (pt < 0) return null;
    const fly = n.fly === false ? 1 : Ez.ox(cl(pt / .42));
    const x = lerp(n.fx ?? CX, n.x, fly), y = lerp(n.fy ?? CY, n.y, fly);
    const sc = Ez.back(cl(pt / .38), 2.1) * (1 + .035 * kick(t) * (n.beat ?? 1));
    const r = n.r * sc;
    sphere(c, x, y, r, n.P, {al: cl(pt / .06), ring: n.ring, dash: n.dash, dashOff: t * 30, rc: n.rc, gi: n.gi ?? 1});
    if (n.inner) n.inner(c, x, y, r, pt);
    shock(c, x, y, pt / .5, n.r * 2.6, n.P.g, 8);
    if (n.lab) {
      const la = cl((pt - .1) / .25), off = (1 - Ez.o3(la)) * 14;
      const side = n.ls || 'b', m = labH(n.lab);
      if (side === 'b') nodeLabel(c, x, y + n.r + 16 + m.first / 2 + off, n.lab, la, 'c');
      else if (side === 't') nodeLabel(c, x, y - n.r - 16 - m.h - m.last / 2 - off, n.lab, la, 'c');
      else if (side === 'r') nodeLabel(c, x + n.r + 24 + off, y - m.h / 2, n.lab, la, 'r');
      else nodeLabel(c, x - n.r - 24 - off, y - m.h / 2, n.lab, la, 'l');
    }
    return {x, y, r};
  }
  function lab3(role, val, sub, col) {
    return [{t: role, f: 'PM', s: 17, ls: 4, c: col}, {t: val, f: 'BC', w: 800, s: 40, ls: 1, c: '#ffffff', lh: 1.0}, sub ? {t: sub, f: 'PM', s: 16, ls: 2, c: rgba('#c9d4ff', .7)} : null];
  }
  function devNode(c, t, t0, sym, dev, o = {}) {
    const P = o.P || PAL.gold;
    const n = {t: t0, x: CX, y: CY, r: o.r || 92, P, fly: false, beat: 1.4, gi: 1.3,
      inner: (c, x, y, r) => {
        txt(c, T.dev, x, y - r * .12, {w: 800, s: r * .5, ls: 3, c: o.ink || '#2a1a00'});
        txt(c, short(dev).toUpperCase().replace('0X', '0x'), x, y + r * .3, {f: 'PM', w: 400, s: r * .15, ls: 1, c: rgba(o.ink || '#2a1a00', .8)});
      }};
    const p = node(c, n, t);
    if (p && o.hold != null) {
      // anel do saldo do dev
      const a = o.hold;
      c.save(); c.lineCap = 'round';
      c.strokeStyle = rgba('#ffffff', .1); c.lineWidth = 8; c.beginPath(); c.arc(p.x, p.y, p.r + 22, 0, TAU); c.stroke();
      if (a > .002) { c.strokeStyle = o.hc || COL.gold; c.shadowColor = o.hc || COL.gold; c.shadowBlur = 16; c.beginPath(); c.arc(p.x, p.y, p.r + 22, -Math.PI / 2, -Math.PI / 2 + TAU * a); c.stroke(); }
      c.restore();
    }
    if (p && sym) txt(c, '$' + sym, p.x, p.y + p.r + (o.hold != null ? 58 : 36), {w: 800, s: 34, ls: 3, c: '#ffffff', glow: P.g, gb: 16, al: cl((t - t0) / .2)});
    return p;
  }
  function pons(c, x, y, r) {
    const im = IMG.pons; if (!im) return;
    c.save(); c.beginPath(); c.arc(x, y, r * .62, 0, TAU); c.clip(); c.globalAlpha *= .95; c.drawImage(im, x - r * .62, y - r * .62, r * 1.24, r * 1.24); c.restore();
  }
  // painel da linha do tempo (embaixo à direita)
  function tlPanel(c, rows, t, t0s, o = {}) {
    const x = 1466, y = o.y || 640, w = 400;
    const vis = rows.filter((r, i) => t >= t0s[i]);
    if (!vis.length) return;
    const pa = cl((t - t0s[0]) / .25);
    c.save(); c.globalAlpha *= pa * (o.al ?? 1);
    const h = 58 + rows.length * 44;
    c.fillStyle = rgba('#060a1a', .74); rr(c, x, y, w, h, 14); c.fill();
    c.strokeStyle = rgba('#9fb8ff', .28); c.lineWidth = 1.5; rr(c, x, y, w, h, 14); c.stroke();
    txt(c, T.tlTitle, x + 20, y + 26, {f: 'PM', s: 15, ls: 5, a: 'left', c: rgba('#c9d4ff', .8)});
    rows.forEach((r, i) => {
      const lt = t - t0s[i]; if (lt < 0) return;
      const p = Ez.ox(cl(lt / .3)), yy = y + 66 + i * 44, col = COL[r[2]] || '#fff';
      c.save(); c.globalAlpha *= cl(lt / .08); c.translate((1 - p) * 30, 0);
      if (lt < .35) { c.fillStyle = rgba(col, .25 * (1 - lt / .35)); c.fillRect(x + 8, yy - 18, w - 16, 36); }
      c.fillStyle = col; c.beginPath(); c.arc(x + 24, yy, 5, 0, TAU); c.fill();
      txt(c, r[0], x + 40, yy, {f: 'PM', s: 16, ls: 1, a: 'left', c: rgba('#c9d4ff', .75)});
      c.font = F(400, 16, 'PM'); c.letterSpacing = '1px'; const tw0 = c.measureText(r[0]).width; c.font = F(700, 25); const avail = w - 58 - tw0 - 18, tw1 = c.measureText(r[1]).width;
      txt(c, r[1], x + w - 18, yy, {w: 700, s: tw1 > avail ? 25 * avail / tw1 : 25, ls: 1, a: 'right', c: col});
      c.restore();
    });
    c.restore();
  }
  function header(c, t, t0, caseN, sym, addr, o = {}) {
    const lt = t - t0; if (lt < 0) return;
    const p = Ez.ox(cl(lt / .35));
    c.save(); c.translate((1 - p) * -60, 0); c.globalAlpha *= cl(lt / .1);
    if (caseN) txt(c, `${T.caseL} ${String(caseN).padStart(2, '0')}`, 96, 128, {f: 'PM', s: 20, ls: 8, a: 'left', c: o.cc || COL.sell});
    else txt(c, o.kicker || 'RADAR', 96, 128, {f: 'PM', s: 20, ls: 8, a: 'left', c: o.cc || COL.gold});
    decode(c, '$' + sym, 92, 190, cl(lt / .5), {w: 800, s: 92, ls: 2, a: 'left', t: lt, seed: caseN || 9});
    txt(c, 'TOKEN ' + short(addr), 98, 250, {f: 'PM', s: 17, ls: 3, a: 'left', c: rgba('#c9d4ff', .65)});
    if (o.tag != null && t >= o.tag) {
      const tl = t - o.tag, q = Ez.back(cl(tl / .3), 2.5);
      c.font = F(800, 92); c.letterSpacing = '2px'; const sw = c.measureText('$' + sym).width;
      c.save(); c.translate(92 + sw + 28, 192); c.scale(q, q); c.rotate(-.06);
      c.font = F(800, 26); c.letterSpacing = '3px'; const tw = c.measureText(o.tagT).width + 28;
      c.fillStyle = o.tagC; c.shadowColor = o.tagC; c.shadowBlur = 20; rr(c, 0, -20, tw, 40, 6); c.fill(); c.shadowBlur = 0;
      txt(c, o.tagT, tw / 2, 1, {w: 800, s: 26, ls: 3, c: '#14040a'});
      c.restore();
    }
    c.restore();
  }
  // relógio grande (T+0:14…)
  function clock(c, s, t, t0, col) {
    const lt = t - t0; if (lt < 0) return;
    const p = Ez.ox(cl(lt / .25));
    c.save(); c.globalAlpha *= cl(lt / .05);
    c.translate(W - 110, 168); c.scale(lerp(1.3, 1, p), lerp(1.3, 1, p));
    txt(c, s, 0, 0, {f: 'BC', w: 800, s: 74, ls: 3, a: 'right', c: col, glow: col, gb: 24});
    c.restore();
  }
  function dimOverlay(c, a) { if (a <= 0) return; c.fillStyle = rgba('#02040a', a); c.fillRect(0, 0, W, H); }

  // ------------------------------------------------------------------ cenas do TOP 5
  SC = {};
  const lb = (s, t) => (t - s.t0) / B;   // batida local
  const bt = (s, b) => s.t0 + b * B;     // instante de uma batida local
  const AMB = '#ffb84d';
  const palOf = tk => PAL[tk.pal] || PAL.gold;
  // texto que cabe numa largura (diminui a fonte)
  function fitTxt(c, s, x, y, maxW, o) {
    c.save(); c.font = F(o.w || 700, o.s || 40, o.f || 'BC'); c.letterSpacing = (o.ls || 0) + 'px';
    const w = c.measureText(s).width; c.restore();
    txt(c, s, x, y, Object.assign({}, o, {s: w > maxW ? (o.s || 40) * maxW / w : (o.s || 40)}));
  }
  // número que sobe até o valor (formato do idioma)
  const roll = (v, p, f) => f(v * Ez.o3(cl(p)));
  // riscos de velocidade durante a passagem lateral
  function streaks(c, t, v, col) {
    const a = cl(Math.abs(v) / 4000); if (a <= .02) return;
    c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 26; i++) {
      const y = 120 + hash(i * 3.7) * 840, L = 200 + hash(i * 1.3) * 700, x = (hash(i * 5.9 + Math.floor(t * 20)) * (W + L)) - L;
      const g = c.createLinearGradient(x, 0, x + L, 0); g.addColorStop(0, rgba(col, 0)); g.addColorStop(.5, rgba(col, .35 * a)); g.addColorStop(1, rgba(col, 0));
      c.fillStyle = g; c.fillRect(x, y, L, 2 + hash(i * 2.2) * 3);
    }
    c.restore();
  }
  // fila dos 5 no topo (qual token está na tela)
  function strip(c, t, cur, al = 1) {
    if (al <= 0) return;
    const TK = TL.TOKS; c.save(); c.globalAlpha *= al;
    c.font = F(700, 20); c.letterSpacing = '2px';
    const ws = TK.map(k => c.measureText('$' + k.sym).width + 46), gap = 12, tw = ws.reduce((a, b) => a + b, 0) + gap * (TK.length - 1);
    let x = CX - tw / 2;
    TK.forEach((k, i) => {
      const w = ws[i], on = i === cur, done = i < cur, col = on ? palOf(k).g : done ? COL.ok : '#5a6a99';
      c.fillStyle = on ? rgba(col, .22) : rgba('#070a16', .7); rr(c, x, 40, w, 34, 17); c.fill();
      c.strokeStyle = rgba(col, on ? 1 : .7); c.lineWidth = on ? 2.4 : 1.4; if (on) { c.shadowColor = col; c.shadowBlur = 14; } rr(c, x, 40, w, 34, 17); c.stroke(); c.shadowBlur = 0;
      if (done) icon(c, 'ok', x + 17, 57, 12, COL.ok, 1); else { c.fillStyle = col; c.beginPath(); c.arc(x + 17, 57, 4, 0, TAU); c.fill(); }
      txt(c, '$' + k.sym, x + 30, 58, {w: 700, s: 20, ls: 2, a: 'left', c: on ? '#ffffff' : done ? '#cdeedd' : '#8d9bc6'});
      x += w + gap;
    });
    c.restore();
  }
  function tokSphere(c, x, y, r, tk, t, o = {}) {
    const P = palOf(tk);
    sphere(c, x, y, r, P, {gi: o.gi ?? 1.2, gs: o.gs || 2.4, al: o.al ?? 1, ring: o.ring, rc: o.rc, dash: o.dash, dashOff: t * 30, rr: o.rr});
    c.save(); c.font = F(800, 100); c.letterSpacing = '1px'; const w = c.measureText('$' + tk.sym).width; c.restore();
    const fs = Math.min(r * .62, 100 * r * 1.56 / w);
    txt(c, '$' + tk.sym, x, y + fs * .04, {w: 800, s: fs, ls: 1, c: '#ffffff', glow: rgba(P.d, .9), gb: 10, al: o.al ?? 1});
  }

  // 1 · GANCHO
  const DOTS = (() => {
    const a = [];
    for (let i = 0; i < 398; i++) a.push({x: 170 + hash(i * 1.71) * 1580, y: 450 + hash(i * 2.93) * 380, d: hash(i * 4.1), s: 2 + hash(i * 6.3) * 2.6});
    // os 5 que passam: espalhados no campo
    [37, 121, 208, 266, 341].forEach((j, k) => { a[j].keep = k + 1; a[j].x = 330 + k * 315 + (hash(k * 9.1) - .5) * 120; });
    return a;
  })();
  SC.hook = (c, t, s) => {
    const b = lb(s, t);
    bg(c, t, '#203c9e', .55 + .45 * pr(b, 0, 7));
    const zoom = Ez.ix(pr(b, 6.6, 8));
    c.save(); c.translate(CX, 640); c.scale(1 + zoom * 5, 1 + zoom * 5); c.translate(-CX, -640);
    // varredura do filtro (b3 → b4.2)
    const sx = lerp(100, 1820, Ez.io3(pr(b, 3, 4.2))), sweeping = b >= 3 && b < 4.3;
    let alive = 0;
    for (let i = 0; i < DOTS.length; i++) {
      const d = DOTS[i], appear = pr(b, d.d * .9, d.d * .9 + .15);
      if (appear <= 0) continue;
      const hit = b >= 3 && d.x < sx, ht = hit ? (t - bt(s, 3)) - (d.x - 100) / 1720 * (1.2 * B) : -1;
      if (d.keep) {
        // sobrevivente: dourado e depois vai para a fila do centro
        const fly = Ez.io3(pr(b, 5, 5.7)), tx = CX + (d.keep - 3) * 150, ty = 640;
        const x = lerp(d.x, tx, fly), y = lerp(d.y, ty, fly), r = lerp(d.s * 1.6, 22, fly) * (1 + .15 * kick(t));
        const gold = hit ? 1 : 0;
        c.save(); c.globalCompositeOperation = 'lighter';
        const g = c.createRadialGradient(x, y, 0, x, y, r * 5); g.addColorStop(0, rgba(gold ? COL.gold : '#9fb8ff', .9)); g.addColorStop(1, rgba(gold ? COL.gold : '#9fb8ff', 0));
        c.fillStyle = g; c.beginPath(); c.arc(x, y, r * 5, 0, TAU); c.fill(); c.restore();
        sphere(c, x, y, r, gold ? PAL.gold : PAL.eth, {gi: .6});
        if (hit && ht < .5) shock(c, x, y, ht / .5, 90, COL.gold, 4);
        if (b >= 5.6) txt(c, '$' + TL.TOKS[d.keep - 1].sym, x, y + 46, {w: 800, s: 26, ls: 2, c: '#fff3cc', glow: COL.gold, gb: 14, al: pr(b, 5.6, 5.9) * (1 - zoom)});
        alive++;
        continue;
      }
      if (hit) {
        const q = cl(ht / .55); if (q >= 1) continue;
        c.fillStyle = rgba(COL.sell, (1 - q) * .9); c.beginPath(); c.arc(d.x, d.y + q * q * 90, d.s * (1 - q * .5), 0, TAU); c.fill();
        alive += q < .2 ? 1 : 0;
      } else {
        c.fillStyle = rgba('#a9bcff', .55 * appear + .2 * kick(t)); c.beginPath(); c.arc(d.x, d.y, d.s * appear, 0, TAU); c.fill(); alive++;
      }
    }
    if (sweeping) {
      c.save(); c.globalCompositeOperation = 'lighter';
      const g = c.createLinearGradient(sx - 160, 0, sx + 8, 0); g.addColorStop(0, rgba(COL.gold, 0)); g.addColorStop(1, rgba(COL.gold, .28));
      c.fillStyle = g; c.fillRect(sx - 160, 420, 168, 440);
      c.strokeStyle = rgba('#fff3cc', .9); c.lineWidth = 3; c.shadowColor = COL.gold; c.shadowBlur = 20; c.beginPath(); c.moveTo(sx, 410); c.lineTo(sx, 870); c.stroke();
      c.restore();
    }
    c.restore();
    // contador e frases
    const out = Ez.ix(pr(b, 4.6, 5)), dy = -out * 120;
    if (b >= 1 && b < 5) {
      const lt = t - bt(s, 1), n = b < 3 ? Math.round(398 * Ez.o3(pr(b, 1, 2.2))) : Math.max(5, alive);
      c.save(); c.globalAlpha *= 1 - out;
      slam(c, [{t: T.int(n), c: b >= 3 ? mixHex('#ffffff', COL.gold, pr(b, 3, 4.2)) : '#ffffff'}], CX, 250 + dy, lt, {s: 210, ls: 6, from: 1.7, glow: b >= 3 ? COL.gold : null, gb: 24});
      if (b < 3) txt(c, T.h398, CX, 372 + dy, {f: 'PM', s: 26, ls: 12, c: rgba('#c9d4ff', .9), al: cl(lt / .3)});
      else {
        const q = t - bt(s, 3);
        c.save(); c.translate(CX, 372 + dy); const p = Ez.ox(cl(q / .3)); c.scale(lerp(1.3, 1, p), lerp(1.3, 1, p));
        c.font = F(800, 34); c.letterSpacing = '8px'; const w = c.measureText(T.hFilter).width + 96;
        c.fillStyle = rgba('#060a1a', .8); rr(c, -w / 2, -30, w, 60, 30); c.fill(); c.strokeStyle = rgba(COL.gold, .9); c.lineWidth = 2.4; rr(c, -w / 2, -30, w, 60, 30); c.stroke();
        spinner(c, -w / 2 + 36, 0, 12, t, COL.gold); txt(c, T.hFilter, 18, 2, {w: 800, s: 34, ls: 8, c: '#fff6dd'});
        c.restore();
      }
      c.restore();
    }
    if (b >= 5) {
      c.save(); c.translate(CX, 300); c.scale(1 - zoom * .9, 1 - zoom * .9); c.globalAlpha *= 1 - zoom; c.translate(-CX, -300);
      slam(c, [{t: T.hLeft1 + ' '}, {t: T.hLeft2, c: COL.gold, glow: COL.gold}], CX, 300, t - bt(s, 5), {s: 200, ls: 6, from: 2, rot: .05, gb: 30});
      c.restore();
    }
    const ty = T.scan, nn = Math.floor(cl((t - .1) / 1.6) * ty.length);
    txt(c, ty.slice(0, nn) + (Math.floor(t * 4) % 2 ? '▌' : ''), 96, 1010, {f: 'PM', s: 20, ls: 2, a: 'left', c: rgba('#9fb8ff', .8 * (1 - zoom))});
    hud(c, t, pr(b, 0, 1) * (1 - zoom));
  };

  // 2 · TÍTULO
  SC.title = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, '#7a5a14', 1);
    c.save(); c.globalCompositeOperation = 'lighter'; c.translate(CX, 420); c.rotate(t * .15);
    for (let i = 0; i < 14; i++) {
      c.rotate(TAU / 14); const a = (.05 + .04 * Math.sin(i * 2.1 + t * 2)) * cl(lt / .2);
      const g = c.createLinearGradient(0, 0, 1000, 0); g.addColorStop(0, rgba(COL.gold, a)); g.addColorStop(1, rgba(COL.gold, 0));
      c.fillStyle = g; c.beginPath(); c.moveTo(0, 0); c.lineTo(1000, -50); c.lineTo(1000, 50); c.closePath(); c.fill();
    }
    c.restore();
    shock(c, CX, 420, lt / .7, 900, '#fff3cc', 18);
    burst(c, CX, 420, lt, 90, COL.gold, {v: 1300, life: 1.1, sz: 3});
    const ox = Ez.i3(pr(b, 3.5, 4)) * 1700;
    c.save(); c.translate(ox, 0);
    TL.TOKS.forEach((tk, i) => {
      const t0 = bt(s, .5 + i * .5), q = t - t0; if (q < 0) return;
      const x = CX + (i - 2) * 250, r = 70 * Ez.back(cl(q / .38), 2.2) * (1 + .04 * kick(t));
      tokSphere(c, x, 420, r, tk, t, {al: cl(q / .06)});
      shock(c, x, 420, q / .5, 180, palOf(tk).g, 6);
      txt(c, '#' + (i + 1), x, 420 - 108, {w: 800, s: 34, ls: 2, c: palOf(tk).g, glow: palOf(tk).g, gb: 14, al: cl((q - .08) / .2)});
    });
    decode(c, T.titleA, CX, 640, cl(lt / .55), {w: 800, s: 140, ls: 8, c: '#fff6dd', glow: COL.gold, gb: 30, t: lt, seed: 3, ord: 1, c2: COL.gold});
    decode(c, T.titleB, CX, 742, cl((lt - .25) / .6), {f: 'PM', w: 400, s: 26, ls: 8, c: rgba('#c9d4ff', .95), t: lt, seed: 5});
    const tc = T.titleC, n = Math.floor(cl((lt - .7) / .6) * tc.length);
    txt(c, tc.slice(0, n), CX, 792, {f: 'PM', s: 18, ls: 6, c: rgba(COL.gold, .85)});
    c.restore();
    hud(c, t, 1);
  };

  // 3 · AS CARTEIRAS
  const WPOS = (() => {
    const out = [], rows = [352, 462, 572];
    rows.forEach((y, r) => {
      const slots = [...Array(10).keys()].map(j => CX + (j - 4.5) * 160 + (r === 1 ? 80 : 0) - (r === 1 ? 40 : 0));
      slots.sort((a, b) => Math.abs(a - CX) - Math.abs(b - CX));
      slots.forEach(x => out.push({x, y: y + (hash(x * .37 + r) - .5) * 26}));
    });
    return out;
  })();
  const TROW = i => ({x: CX + (i - 2) * 300, y: 742});
  SC.wallets = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, '#2a4bd8', 1);
    const inX = -1400 * (1 - Ez.o5(cl(lt / .34))), outX = Ez.i3(pr(b, 15.45, 16)) * 1700, ox = inX + outX;
    streaks(c, t, (pr(b, 15.45, 16) > 0 ? 6000 : lt < .34 ? 5000 * (1 - lt / .34) : 0), '#9fb8ff');
    c.save(); c.translate(ox, 0);
    slam(c, [{t: T.wTitle}], CX, 118, lt, {s: 80, ls: 5, from: 1.5});
    // funil 1.122 › 135 › 30
    c.font = F(800, 46); c.letterSpacing = '2px';
    const items = T.wFunnel.map(([n, l]) => { c.font = F(800, 46); const nw = c.measureText(n).width; c.font = F(400, 17, 'PM'); c.letterSpacing = '3px'; const lw = c.measureText(l).width; c.letterSpacing = '2px'; return {n, l, nw, lw, w: nw + 14 + lw}; });
    const gapF = 70, twF = items.reduce((a, it) => a + it.w, 0) + gapF * 2; let fx = CX - twF / 2;
    items.forEach((it, i) => {
      const q = t - bt(s, 1 + i); if (q >= 0) {
        const p = Ez.ox(cl(q / .3));
        c.save(); c.globalAlpha *= cl(q / .08); c.translate(0, (1 - p) * 18);
        txt(c, it.n, fx, 196, {w: 800, s: 46, ls: 2, a: 'left', c: i === 2 ? COL.gold : '#ffffff', glow: i === 2 ? COL.gold : null, gb: 18});
        txt(c, it.l, fx + it.nw + 14, 199, {f: 'PM', s: 17, ls: 3, a: 'left', c: rgba('#c9d4ff', .85)});
        if (i < 2) txt(c, '›', fx + it.w + gapF / 2, 194, {w: 700, s: 44, c: rgba(COL.gold, .8)});
        c.restore();
      }
      fx += it.w + gapF;
    });
    txt(c, T.wSub, CX, 250, {f: 'PM', s: 15, ls: 4, c: rgba('#c9d4ff', .6), al: pr(b, 3, 3.5)});
    const hi = b >= 10 ? Ez.o3(pr(b, 10, 10.4)) : 0;
    // tokens embaixo
    TL.TOKS.forEach((tk, i) => {
      const q = t - bt(s, 3 + i * .3); if (q < 0) return;
      const p = TROW(i), r = 54 * Ez.back(cl(q / .38), 2.2) * (1 + .04 * kick(t));
      tokSphere(c, p.x, p.y, r, tk, t, {al: cl(q / .06) * (1 - hi * (i === 4 ? 0 : .55))});
      txt(c, T.walL(tk.w.length), p.x, p.y + 82, {f: 'PM', s: 15, ls: 3, c: rgba(palOf(tk).g, .95), al: cl((q - .1) / .2) * (1 - hi * (i === 4 ? 0 : .55))});
    });
    // ligações carteira → token
    const WL = TL.WAL, fl = t * .9;
    WL.forEach((w, j) => {
      const P0 = WPOS[j], tw0 = bt(s, 3.5 + j * .1);
      w[2].forEach((ti, m) => {
        const tp = TROW(ti), q = pr(t, Math.max(tw0, bt(s, 6.2)) + m * .05, Math.max(tw0, bt(s, 6.2)) + .45 + m * .05);
        const isTop = j === 0, al = (.55 - hi * (isTop ? -.45 : .42));
        curve(c, P0.x, P0.y, tp.x, tp.y, {p: q, c: palOf(TL.TOKS[ti]).g, r0: 0, r1: 58, bend: (P0.x < tp.x ? .1 : -.1), flow: q > .9 ? fl + j * .13 : null, np: 2, w: isTop && hi > 0 ? 3 : 1.6, al, arrow: false});
      });
    });
    // carteiras (tamanho e número = NEXORA Score)
    WL.forEach((w, j) => {
      const P0 = WPOS[j], q = t - bt(s, 3.5 + j * .1); if (q < 0) return;
      const isTop = j === 0, rr0 = 13 + (w[1] - 55) * 1.38, r = rr0 * Ez.back(cl(q / .34), 2.4) * (1 + .04 * kick(t)) * (isTop ? 1 + .38 * hi : 1);
      const y = P0.y + Math.sin(t * 1.6 + j) * 4, dimA = isTop ? 1 : 1 - hi * .7;
      const P = w[1] >= 70 ? PAL.gold : w[1] >= 65 ? PAL.blue : PAL.eth;
      sphere(c, P0.x, y, r, P, {al: cl(q / .06) * dimA, gi: isTop ? 1.4 : .8, ring: isTop && hi > 0, rc: COL.gold, rr: 1.25});
      if (q > .12) txt(c, T.sc(w[1]), P0.x, y + 1, {w: 800, s: Math.max(13, r * .6), ls: 0, c: '#ffffff', glow: rgba('#000000', .8), gb: 6, al: cl((q - .12) / .15) * dimA});
      if (isTop && hi > 0) shock(c, P0.x, y, (t - bt(s, 10)) / .6, 260, COL.gold, 8);
    });
    // destaque: a carteira #11
    if (b >= 10) {
      const P0 = WPOS[0], cx0 = 1130, cy0 = 322, q = t - bt(s, 10), p = Ez.ox(cl(q / .35));
      c.save(); c.globalAlpha *= cl(q / .1);
      c.strokeStyle = rgba(COL.gold, .8); c.lineWidth = 2; c.beginPath(); c.moveTo(P0.x + 60, P0.y); c.lineTo(cx0 - 10, cy0 + 30); c.stroke();
      c.translate(cx0, cy0); c.translate((1 - p) * 60, 0);
      const w = 600, h = 290;
      c.fillStyle = rgba('#060a1a', .9); rr(c, 0, -40, w, h, 18); c.fill();
      c.shadowColor = COL.gold; c.shadowBlur = 22; c.strokeStyle = rgba(COL.gold, .9); c.lineWidth = 2.5; rr(c, 0, -40, w, h, 18); c.stroke(); c.shadowBlur = 0;
      const tw = T.topW;
      txt(c, tw[0], 28, -8, {f: 'PM', s: 18, ls: 5, a: 'left', c: COL.gold});
      txt(c, tw[1], 28, 34, {f: 'PM', s: 16, ls: 4, a: 'left', c: rgba('#c9d4ff', .8)});
      txt(c, T.sc(77.7 * Ez.o3(cl(q / .5))), 28, 96, {w: 800, s: 96, ls: 2, a: 'left', c: '#fff6dd', glow: COL.gold, gb: 26});
      [[tw[3], '#ffffff', 11], [tw[4], COL.ok, 12]].forEach(([s2, col, bb], k) => {
        const qq = t - bt(s, bb); if (qq < 0) return;
        const pp = Ez.ox(cl(qq / .3));
        c.save(); c.globalAlpha *= cl(qq / .08); c.translate((1 - pp) * 30, 0);
        icon(c, 'ok', 44, 168 + k * 48, 22, COL.ok, Ez.o3(cl(qq / .25)));
        fitTxt(c, s2, 70, 170 + k * 48, w - 96, {w: 700, s: 34, ls: 1, a: 'left', c: col});
        c.restore();
      });
      c.restore();
    }
    c.restore();
    hud(c, t, 1);
  };

  // 4 a 8 · UM TOKEN
  SC.tok = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0, i = s.m.i, tk = TL.TOKS[i], P = palOf(tk), ch = T.checks[i];
    bg(c, t, mixHex('#2a4bd8', P.b, .45), 1);
    const enter = Ez.o5(cl(lt / .34)), exitP = pr(b, 11.45, 12), ox = -1400 * (1 - enter) + Ez.i3(exitP) * 1800;
    const vel = lt < .34 ? 5200 * (1 - lt / .34) : exitP > 0 ? 7000 * exitP : 0;
    streaks(c, t, vel, P.g);
    strip(c, t, i, 1);
    c.save(); c.translate(ox, 0);
    const S = {x: 560, y: 500}, okP = b >= 9 ? Ez.o3(pr(b, 9, 9.3)) : 0;
    // número gigante atrás
    c.save(); c.globalAlpha *= .16 + .06 * kick(t); c.font = F(800, 760); c.textAlign = 'center'; c.textBaseline = 'middle'; c.strokeStyle = P.g; c.lineWidth = 3; c.strokeText(String(i + 1), S.x + 40, S.y + 30); c.restore();
    // órbita das carteiras
    c.save(); c.strokeStyle = rgba(P.g, .3); c.lineWidth = 1.6; c.setLineDash([8, 10]); c.lineDashOffset = -t * 40;
    c.beginPath(); c.ellipse(S.x, S.y, 300, 238, 0, 0, TAU); c.stroke(); c.setLineDash([]); c.restore();
    const nW = Math.min(8, tk.w.length), more = tk.w.length - nW, rot = t * .07;
    const wp = [];
    for (let j = 0; j < nW + (more > 0 ? 1 : 0); j++) {
      const a = -Math.PI / 2 - .35 + j / (nW + (more > 0 ? 1 : 0)) * TAU + rot;
      wp.push({x: S.x + Math.cos(a) * 300, y: S.y + Math.sin(a) * 238});
    }
    for (let j = 0; j < nW; j++) {
      const q = t - bt(s, 1 + j * .2); if (q < 0) continue;
      curve(c, wp[j].x, wp[j].y, S.x, S.y, {p: cl(q / .35), c: P.g, r0: 30, r1: 156, bend: .12, flow: t * .8 + j * .21, np: 2, w: 2, al: .7, arrow: false});
    }
    // a esfera do token
    const r = 150 * Ez.back(cl(lt / .4), 1.8) * (1 + .03 * kick(t));
    shock(c, S.x, S.y, lt / .6, 520, P.g, 12);
    tokSphere(c, S.x, S.y, r, tk, t, {gi: 1.4, gs: 2.2, ring: okP > 0, rc: COL.ok, rr: 1.13});
    if (tk.lp && IMG.pons) {
      const q = Ez.back(cl((lt - .25) / .3), 2.4), bx = S.x + 112, by = S.y - 112, br = 32 * q;
      c.save(); c.fillStyle = '#05070e'; c.beginPath(); c.arc(bx, by, br + 4, 0, TAU); c.fill(); c.strokeStyle = rgba('#ffffff', .6); c.lineWidth = 2; c.stroke(); c.restore();
      if (br > 1) pons(c, bx, by, br / .62 * .98);
    }
    for (let j = 0; j < nW; j++) {
      const q = t - bt(s, 1 + j * .2); if (q < 0) continue;
      const w = tk.w[j], rw = (12 + (w[1] - 55) * 1.25) * Ez.back(cl(q / .34), 2.4) * (1 + .05 * kick(t));
      const WP = w[1] >= 70 ? PAL.gold : w[1] >= 65 ? PAL.blue : PAL.eth;
      sphere(c, wp[j].x, wp[j].y, rw, WP, {al: cl(q / .06), gi: .9});
      txt(c, T.sc(w[1]), wp[j].x, wp[j].y + 1, {w: 800, s: Math.max(13, rw * .62), c: '#fff', glow: rgba('#000', .8), gb: 6, al: cl((q - .1) / .15)});
      txt(c, '#' + w[0], wp[j].x, wp[j].y + rw + 16, {f: 'PM', s: 14, ls: 1, c: rgba('#c9d4ff', .75), al: cl((q - .15) / .2)});
    }
    if (more > 0) chip(c, T.more(more), wp[nW].x, wp[nW].y, P.g, t - bt(s, 1 + nW * .2), {s: 22});
    // legenda embaixo da órbita
    const la = cl((t - bt(s, 2.6)) / .25);
    txt(c, T.walL(tk.w.length) + '  ·  ' + T.best + ' ' + T.sc(tk.w[0][1]), S.x, 800, {f: 'PM', s: 19, ls: 3, c: rgba(P.l, .95), al: la});
    // carimbo
    if (b >= 9) {
      const dq = Ez.o3(pr(b, 9, 9.3));
      c.save(); const dg = c.createRadialGradient(S.x, S.y, 60, S.x, S.y, 420); dg.addColorStop(0, rgba('#02040a', .62 * dq)); dg.addColorStop(1, rgba('#02040a', 0));
      c.fillStyle = dg; c.fillRect(S.x - 440, S.y - 440, 880, 880); c.restore();
      stamp(c, T.stamp, 'ok', S.x, S.y - 10, t - bt(s, 9), COL.ok, {s: 78, T: t});
      const sa = cl((t - bt(s, 9.3)) / .25);
      if (sa > 0) {
        c.save(); c.globalAlpha *= sa; c.font = F(400, 17, 'PM'); c.letterSpacing = '3px'; const sw = c.measureText(T.stampSub).width + 40;
        c.fillStyle = rgba('#03140c', .88); rr(c, S.x - sw / 2, S.y + 64, sw, 38, 19); c.fill(); c.strokeStyle = rgba(COL.ok, .6); c.lineWidth = 1.5; rr(c, S.x - sw / 2, S.y + 64, sw, 38, 19); c.stroke(); c.restore();
        txt(c, T.stampSub, S.x, S.y + 84, {f: 'PM', s: 17, ls: 3, c: '#dcfff0', glow: COL.ok, gb: 10, al: sa});
      }
      burst(c, S.x, S.y, t - bt(s, 9), 60, COL.ok, {v: 900, life: .9});
    }
    // lado direito
    const X0 = 1010;
    header0(c, t, s.t0 + .05, i, tk, X0);
    // valor de mercado
    const mq = t - bt(s, .5);
    if (mq >= 0) {
      txt(c, T.mcL, X0, 352, {f: 'PM', s: 18, ls: 5, a: 'left', c: rgba('#c9d4ff', .8), al: cl(mq / .2)});
      const p = Ez.ox(cl(mq / .3));
      c.save(); c.translate(X0, 424); c.scale(lerp(1.25, 1, p), lerp(1.25, 1, p));
      txt(c, roll(tk.mc, mq / (1.3 * B), T.usd), 0, 0, {w: 800, s: 104, ls: 2, a: 'left', c: '#fff6dd', glow: COL.gold, gb: 26, al: cl(mq / .06)});
      c.restore();
    }
    // três números
    [[T.liqL, T.usd(tk.liq)], [T.volL, T.usd(tk.vol)], [T.holdL, T.int(tk.hold)]].forEach(([l, v], k) => {
      const q = t - bt(s, 1 + k * .5); if (q < 0) return;
      const p = Ez.back(cl(q / .3), 2), x = X0 + k * 273, y = 530, w = 255, h = 104;
      c.save(); c.translate(x + w / 2, y); c.scale(p, p); c.globalAlpha *= cl(q / .06);
      c.fillStyle = rgba('#070a16', .78); rr(c, -w / 2, -h / 2, w, h, 14); c.fill();
      c.strokeStyle = rgba(P.g, .55); c.lineWidth = 1.6; rr(c, -w / 2, -h / 2, w, h, 14); c.stroke();
      if (q < .35) { c.fillStyle = rgba(P.g, .25 * (1 - q / .35)); rr(c, -w / 2, -h / 2, w, h, 14); c.fill(); }
      txt(c, l, -w / 2 + 18, -24, {f: 'PM', s: 15, ls: 3, a: 'left', c: rgba('#c9d4ff', .8)});
      txt(c, v, -w / 2 + 18, 18, {w: 700, s: 44, ls: 1, a: 'left', c: '#ffffff'});
      c.restore();
    });
    // o que ele tem de positivo
    ch.forEach(([kind, label], k) => {
      const q = t - bt(s, 4 + k); if (q < 0) return;
      const p = Ez.ox(cl(q / .3)), y = 640 + k * 64, col = kind === 'i' ? AMB : COL.ok;
      c.save(); c.globalAlpha *= cl(q / .08); c.translate((1 - p) * -40, 0);
      if (q < .4) { c.fillStyle = rgba(col, .2 * (1 - q / .4)); rr(c, X0 - 12, y - 28, 830, 56, 12); c.fill(); }
      c.fillStyle = rgba(col, .16); c.beginPath(); c.arc(X0 + 22, y, 22, 0, TAU); c.fill();
      c.strokeStyle = col; c.lineWidth = 2.4; c.shadowColor = col; c.shadowBlur = 12; c.beginPath(); c.arc(X0 + 22, y, 22, 0, TAU); c.stroke(); c.shadowBlur = 0;
      if (kind === 'i') txt(c, 'i', X0 + 22, y + 1, {w: 800, s: 30, c: col});
      else icon(c, 'ok', X0 + 22, y, 22, col, Ez.o3(cl((q - .04) / .25)));
      if (kind !== 'i') shock(c, X0 + 22, y, q / .45, 70, col, 4);
      fitTxt(c, label, X0 + 60, y + 2, 770, {w: 700, s: 38, ls: 1, a: 'left', c: kind === 'i' ? '#ffe3b8' : '#ffffff'});
      c.restore();
    });
    // destaque do token
    const tq = t - bt(s, 8);
    if (tq >= 0) {
      c.save(); c.font = F(700, 26); c.letterSpacing = '2px'; const cw = c.measureText(T.tags[i]).width + 26 * 1.3; c.restore();
      chip(c, T.tags[i], X0 + cw / 2, 916, P.g, tq, {s: 26});
    }
    c.restore();
    hud(c, t, 1);
  };
  function header0(c, t, t0, i, tk, X0) {
    const lt = t - t0; if (lt < 0) return;
    const P = palOf(tk), p = Ez.ox(cl(lt / .35));
    c.save(); c.globalAlpha *= cl(lt / .1); c.translate((1 - p) * -50, 0);
    txt(c, `${T.radar} #${i + 1} ${T.of5}  ·  ROBINHOOD CHAIN`, X0, 142, {f: 'PM', s: 20, ls: 6, a: 'left', c: P.g});
    decode(c, '$' + tk.sym, X0 - 4, 220, cl(lt / .5), {w: 800, s: 120, ls: 2, a: 'left', t: lt, seed: 7 + i, c2: P.g});
    txt(c, 'TOKEN ' + short(tk.ca) + '  ·  ' + T.born(tk.born) + (tk.lp ? '  ·  PONS' : ''), X0, 290, {f: 'PM', s: 17, ls: 3, a: 'left', c: rgba('#c9d4ff', .7)});
    c.restore();
  }

  // 9 · OS 5 JUNTOS
  SC.recap = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, mixHex('#2a4bd8', '#18a86a', .35 * pr(b, 1, 3)), 1);
    const sl = b >= 6 ? Ez.o3(pr(b, 6, 6.4)) : 0, out = Ez.ix(pr(b, 11.6, 12));
    c.save(); c.globalAlpha *= 1 - sl * .75;
    slam(c, [{t: T.recapT}], CX, 140, lt, {s: 84, ls: 5, from: 1.5});
    txt(c, T.recapS, CX, 208, {f: 'PM', s: 19, ls: 4, c: rgba('#dcfff0', .9), al: pr(b, .5, 1)});
    TL.TOKS.forEach((tk, i) => {
      const q = t - bt(s, i * .25); if (q < 0) return;
      const P = palOf(tk), cx = CX + (i - 2) * 352, top = 280, w = 322, h = 480;
      const p = Ez.o5(cl(q / .4)), x = cx - (1 - p) * 500;
      c.save(); c.globalAlpha *= cl(q / .1); c.translate(x, 0);
      const okq = t - bt(s, 1 + i * .5), ok = okq >= 0;
      c.fillStyle = rgba('#060a1a', .82); rr(c, -w / 2, top, w, h, 20); c.fill();
      c.strokeStyle = ok ? rgba(COL.ok, .9) : rgba(P.g, .6); c.lineWidth = ok ? 2.6 : 1.6; if (ok) { c.shadowColor = COL.ok; c.shadowBlur = 18; }
      rr(c, -w / 2, top, w, h, 20); c.stroke(); c.shadowBlur = 0;
      txt(c, '#' + (i + 1), -w / 2 + 22, top + 34, {w: 800, s: 34, ls: 2, a: 'left', c: P.g});
      tokSphere(c, 0, top + 120, 62 * (1 + .04 * kick(t)), tk, t, {gi: .9});
      txt(c, '$' + tk.sym, 0, top + 222, {w: 800, s: 50, ls: 2, c: '#ffffff'});
      txt(c, T.mcL, 0, top + 266, {f: 'PM', s: 14, ls: 3, c: rgba('#c9d4ff', .75)});
      txt(c, T.usd(tk.mc), 0, top + 306, {w: 800, s: 46, ls: 1, c: '#fff6dd', glow: COL.gold, gb: 16});
      T.rc.forEach((r2, k) => {
        const qq = okq - k * .07; if (qq < 0) return;
        const yy = top + 362 + k * 38;
        c.save(); c.globalAlpha *= cl(qq / .08);
        icon(c, 'ok', -w / 2 + 34, yy, 18, COL.ok, Ez.o3(cl(qq / .22)));
        fitTxt(c, r2, -w / 2 + 56, yy + 1, w - 76, {w: 700, s: 25, ls: 1, a: 'left', c: '#dcfff0'});
        c.restore();
      });
      if (ok) { shock(c, 0, top + 120, okq / .5, 170, COL.ok, 6); }
      c.restore();
    });
    c.restore();
    // só dev limpo entra
    if (b >= 6) {
      const q = t - bt(s, 6);
      dimOverlay(c, .6 * sl);
      slam(c, [{t: T.listTitle1}, {t: T.listTitle2, c: COL.ok, glow: COL.ok}], CX, 520, q, {s: LANG === 'en' ? 100 : 120, ls: 5, from: 1.9, gb: 26});
      const ul = Ez.ox(cl((q - .2) / .4));
      c.save(); c.strokeStyle = COL.ok; c.shadowColor = COL.ok; c.shadowBlur = 18; c.lineWidth = 6; c.beginPath(); c.moveTo(CX - 480 * ul, 610); c.lineTo(CX + 480 * ul, 610); c.stroke(); c.restore();
    }
    dimOverlay(c, out * .7);
    hud(c, t, 1);
  };

  // 10 · CARTÃO FINAL
  SC.end = (c, t, s) => {
    const lt = t - s.t0, fade = cl((t - (TL.dur - 1.6)) / 1.5);
    bg(c, t, '#2a4bd8', 1.15);
    burst(c, 700, 470, lt, 70, COL.gold, {v: 1200, life: 1.1, sz: 3});
    shock(c, 700, 470, lt / .8, 1000, '#fff3cc', 14);
    const im = IMG.b00;
    if (im) {
      const q = Ez.ox(cl((lt - .1) / .6)), h = 860, w = h * im.width / im.height, x = lerp(W + 80, W - w + 160, q), y = H - h + 40;
      c.save(); c.globalAlpha *= cl((lt - .1) / .2);
      const g = c.createRadialGradient(x + w * .5, y + h * .45, 50, x + w * .5, y + h * .45, 560); g.addColorStop(0, rgba('#3653d6', .45)); g.addColorStop(1, rgba('#3653d6', 0));
      c.fillStyle = g; c.fillRect(x - 200, y - 200, w + 400, h + 400);
      c.shadowColor = rgba('#6f8dff', .7); c.shadowBlur = 50; c.drawImage(im, x, y, w, h); c.restore();
    }
    const X0 = 700;
    decode(c, 'NEXORA', X0, 300, cl(lt / .7), {w: 300, s: 150, ls: 44, c: '#f2f5ff', glow: '#9fb8ff', gb: 26, t: lt, seed: 11, ord: 1});
    txt(c, 'AI WALLET INTELLIGENCE', X0, 395, {f: 'PM', s: 22, ls: 10, c: rgba('#c9d4ff', .8), al: cl((lt - .4) / .4)});
    slam(c, [{t: T.end1, c: COL.gold, glow: COL.gold}], X0, 510, lt - .25, {s: 100, ls: 6, from: 1.6, gb: 26});
    txt(c, T.end2, X0, 600, {w: 500, s: 44, ls: 1, c: '#ffffff', al: cl((lt - .6) / .4)});
    const xa = cl((lt - .9) / .4);
    c.save(); c.globalAlpha *= xa;
    c.font = F(700, 40); c.letterSpacing = '2px';
    const uw = c.measureText(T.endUrl).width + 40, xw = c.measureText('@nexora_Pons').width + 76, gap = 24, tot = uw + xw + gap;
    let x0 = X0 - tot / 2;
    c.fillStyle = rgba('#070a16', .8); rr(c, x0, 660, uw, 72, 36); c.fill(); c.strokeStyle = rgba(COL.gold, .7); c.lineWidth = 2; rr(c, x0, 660, uw, 72, 36); c.stroke();
    txt(c, T.endUrl, x0 + uw / 2, 698, {w: 700, s: 40, ls: 2, c: '#fff6dd'});
    x0 += uw + gap;
    c.fillStyle = rgba('#070a16', .8); rr(c, x0, 660, xw, 72, 36); c.fill(); c.strokeStyle = rgba('#9fb8ff', .6); rr(c, x0, 660, xw, 72, 36); c.stroke();
    xLogo(c, x0 + 36, 696, 28, '#ffffff'); txt(c, '@nexora_Pons', x0 + 58, 698, {w: 700, s: 40, ls: 2, a: 'left', c: '#fff'});
    c.restore();
    txt(c, T.endFt[0], X0, 800, {f: 'PM', s: 18, ls: 4, c: rgba('#c9d4ff', .8), al: cl((lt - 1.1) / .5)});
    txt(c, T.endFt[1], X0, 840, {f: 'PM', s: 18, ls: 4, c: rgba(AMB, .9), al: cl((lt - 1.3) / .5)});
    hud(c, t, 1);
    if (fade > 0) { c.fillStyle = rgba('#000000', Ez.io3(fade)); c.fillRect(0, 0, W, H); }
  };


  // ------------------------------------------------------------------ quadro
  function sceneAt(t) { const S = TL.scenes; for (let i = S.length - 1; i >= 0; i--) if (t >= S[i].t0) return S[i]; return S[0]; }
  function draw(t) {
    X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.filter = 'none';
    X.fillStyle = '#000'; X.fillRect(0, 0, W, H);
    const sh = shakeAt(t);
    X.save(); X.translate(CX + sh.x, CY + sh.y); X.rotate(sh.r); X.scale(1 + Math.abs(sh.x) * .0012, 1 + Math.abs(sh.x) * .0012); X.translate(-CX, -CY);
    const s = sceneAt(t); SC[s.id](X, t, s);
    sayLayer(X, t);
    X.restore();
  }
  function rgbSplit(d) {
    rX.globalCompositeOperation = 'copy'; rX.drawImage(cv, 0, 0); rX.globalCompositeOperation = 'multiply'; rX.fillStyle = '#ff0000'; rX.fillRect(0, 0, W, H);
    cX.globalCompositeOperation = 'copy'; cX.drawImage(cv, 0, 0); cX.globalCompositeOperation = 'multiply'; cX.fillStyle = '#00ffff'; cX.fillRect(0, 0, W, H);
    X.save(); X.globalCompositeOperation = 'copy'; X.drawImage(cC, -d, 0); X.globalCompositeOperation = 'lighter'; X.drawImage(rC, d, 0); X.restore();
  }
  function glitchFx(a, t) {
    tX.globalCompositeOperation = 'copy'; tX.drawImage(cv, 0, 0);
    const fr = Math.floor(t * 30);
    X.save();
    for (let i = 0; i < 14; i++) {
      const y = hash(fr * 13.1 + i) * H, h = 6 + hash(fr * 7.7 + i * 3) * 70, dx = (hash(fr * 3.3 + i * 5) - .5) * 220 * a;
      X.drawImage(tmp, 0, y, W, h, dx, y, W, h);
    }
    X.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 4; i++) { X.fillStyle = rgba(i % 2 ? '#ff2d48' : '#3ad6ff', .12 * a); X.fillRect(0, hash(fr * 9.1 + i) * H, W, 3 + hash(i + fr) * 8); }
    X.restore();
    rgbSplit(10 * a);
  }
  function post(t) {
    X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
    const g = glitchAt(t); if (g > 0) glitchFx(g, t);
    const ch = chromaAt(t); if (ch > .8 && g <= 0) rgbSplit(Math.min(ch, 9));
    // brilho (bloom em duas escalas)
    sX.filter = 'blur(3px) contrast(1.7) brightness(.85)'; sX.globalCompositeOperation = 'copy'; sX.drawImage(cv, 0, 0, 480, 270); sX.filter = 'none';
    s2X.filter = 'blur(5px)'; s2X.globalCompositeOperation = 'copy'; s2X.drawImage(sm, 0, 0, 240, 135); s2X.filter = 'none';
    X.save(); X.globalCompositeOperation = 'lighter'; X.globalAlpha = .34; X.drawImage(sm, 0, 0, W, H); X.globalAlpha = .3; X.drawImage(sm2, 0, 0, W, H); X.restore();
    for (const [c, a] of flashAt(t)) { X.fillStyle = rgba(c, a); X.fillRect(0, 0, W, H); }
    X.drawImage(vig, 0, 0);
  }
  function frame(t) {
    const n = mbAt(t);
    if (n > 1) {
      const sh = 1 / TL.fps * .85;
      for (let i = 0; i < n; i++) {
        draw(t + (i / (n - 1) - .5) * sh);
        aX.globalCompositeOperation = 'source-over'; aX.globalAlpha = 1 / (i + 1); aX.drawImage(cv, 0, 0);
      }
      X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'copy'; X.drawImage(acc, 0, 0); X.globalCompositeOperation = 'source-over';
    } else draw(t);
    post(t);
  }

  async function init(lang) {
    LANG = lang; TL = NXTL.build(lang); T = TL.T; B = TL.beat; prepEvents();
    const fonts = ['300 20px BC', '500 20px BC', '600 20px BC', '700 20px BC', '800 20px BC', '300 20px PM', '400 20px PM'];
    await Promise.all(fonts.map(f => document.fonts.load(f, 'ÁÇÃõ$0x…·−×›')));
    const load = (k, src) => new Promise(res => { const im = new Image(); im.onload = () => { IMG[k] = im; res(); }; im.onerror = () => res(); im.src = src; });
    const MT = window.MT || {};
    await Promise.all([load('pons', window.PONS || '/assets/lp/pons.09565ffc.webp')].concat(Object.keys(MT).map(k => load(k, '/assets/mt/' + MT[k]))));
    for (const k of Object.keys(IMG)) if (/^b\d\d$/.test(k)) await IMG[k].decode().catch(() => {});
    for (const k of Object.keys(IMG)) if (/^b\d\d$/.test(k)) FACE[+k.slice(1)] = faceOf(IMG[k]);
    // vinheta fixa
    const vx = vig.getContext('2d'), g = vx.createRadialGradient(CX, H / 2, H * .35, CX, H / 2, H * 1.05);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.72)'); vx.fillStyle = g; vx.fillRect(0, 0, W, H);
    const bt2 = vx.createLinearGradient(0, H - 260, 0, H); bt2.addColorStop(0, 'rgba(0,0,0,0)'); bt2.addColorStop(1, 'rgba(0,0,0,.45)'); vx.fillStyle = bt2; vx.fillRect(0, H - 260, W, 260);
    return {dur: TL.dur, n: TL.nFrames, fps: TL.fps, faces: FACE, imgs: Object.keys(IMG)};
  }
  window.NXA = {init, frame, get TL() { return TL; }};
})();
