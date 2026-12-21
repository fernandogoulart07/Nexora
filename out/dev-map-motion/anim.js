// Motor da animação do vídeo MAPA DO DEV: tudo desenhado num canvas 1920×1080, como função pura do tempo (qualquer quadro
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
    blue: {l: '#dfe7ff', b: '#3653d6', d: '#060b2c', g: '#6f8dff'}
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

  // ------------------------------------------------------------------ cenas
  SC = {};
  const lb = (s, t) => (t - s.t0) / B;   // batida local
  const bt = (s, b) => s.t0 + b * B;     // instante de uma batida local

  SC.hook = (c, t, s) => {
    const b = lb(s, t);
    bg(c, t, '#203c9e', .55 + .45 * pr(b, 0, 7));
    // ponto dourado
    const zoomIn = Ez.ix(pr(b, 6.6, 8));
    const dr = 7 + kick(t) * 5 + zoomIn * 60, dotA = b < 1 ? 1 : lerp(.18, 1, Ez.i2(pr(b, 6, 7)));
    c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha *= dotA;
    const g = c.createRadialGradient(CX, CY, 0, CX, CY, dr * 8); g.addColorStop(0, rgba('#fff3cc', 1)); g.addColorStop(.12, rgba(COL.gold, .8)); g.addColorStop(1, rgba(COL.gold, 0));
    c.fillStyle = g; c.beginPath(); c.arc(CX, CY, dr * 8, 0, TAU); c.fill(); c.restore();
    c.save(); c.globalAlpha *= dotA; for (let i = 0; i < 8; i++) shock(c, CX, CY, (t - bt(s, i)) / .7, 120, COL.gold, 3); c.restore();
    // frases
    const sc = 1 - zoomIn;
    c.save(); c.translate(CX, CY); c.scale(lerp(1, .02, Ez.ix(pr(b, 6.6, 7.9))), lerp(1, .02, Ez.ix(pr(b, 6.6, 7.9)))); c.translate(-CX, -CY);
    const out1 = Ez.ix(pr(b, 5, 5.25));
    if (b < 5.3) {
      const up = Ez.ox(pr(b, 3, 3.3));
      c.save(); c.globalAlpha *= 1 - out1;
      slam(c, [{t: T.hook1}], CX, lerp(CY, CY - 120, up), t - bt(s, 1), {s: lerp(124, 84, up), ls: 8, from: 1.7});
      if (b >= 3) slam(c, [{t: T.hook2, c: COL.gold, glow: COL.gold}], CX, CY + 40, t - bt(s, 3), {s: 150, ls: 6, from: 1.8, gb: 26});
      c.restore();
    }
    if (b >= 5) {
      const q = T.hook3, body = q.slice(0, -1);
      slam(c, [{t: body}, {t: '?', c: COL.sell, glow: COL.sell}], CX, CY + 10, t - bt(s, 5), {s: T.hook3.length > 12 ? 170 : 210, ls: 6, from: 2.1, rot: .06});
      // sublinhado vermelho
      const ul = Ez.ox(pr(b, 5.3, 5.8));
      c.save(); c.strokeStyle = COL.sell; c.shadowColor = COL.sell; c.shadowBlur = 18; c.lineWidth = 6; c.beginPath(); c.moveTo(CX - 420 * ul, CY + 130); c.lineTo(CX + 420 * ul, CY + 130); c.stroke(); c.restore();
    }
    c.restore();
    // texto de HUD que digita
    const ty = 'SCAN://dev-wallet  ·  ' + (LANG === 'pt' ? 'quem lançou o token?' : 'who launched this token?');
    const n = Math.floor(cl((t - .1) / 1.6) * ty.length);
    txt(c, ty.slice(0, n) + (Math.floor(t * 4) % 2 ? '▌' : ''), 96, 1010, {f: 'PM', s: 20, ls: 2, a: 'left', c: rgba('#9fb8ff', .8 * (1 - zoomIn))});
    hud(c, t, pr(b, 0, 1) * (1 - zoomIn));
  };

  SC.title = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, '#7a5a14', 1);
    // raios de luz
    c.save(); c.globalCompositeOperation = 'lighter'; c.translate(CX, CY); c.rotate(t * .15);
    for (let i = 0; i < 14; i++) {
      c.rotate(TAU / 14); const a = (.05 + .04 * Math.sin(i * 2.1 + t * 2)) * cl(lt / .2);
      const g = c.createLinearGradient(0, 0, 900, 0); g.addColorStop(0, rgba(COL.gold, a)); g.addColorStop(1, rgba(COL.gold, 0));
      c.fillStyle = g; c.beginPath(); c.moveTo(0, 0); c.lineTo(900, -50); c.lineTo(900, 50); c.closePath(); c.fill();
    }
    c.restore();
    const out = Ez.i3(pr(b, 3.45, 4));
    const r = lerp(lerp(30, 128, Ez.el(cl(lt / .7))), 92, Ez.io3(pr(b, 3.2, 4)));
    shock(c, CX, CY, lt / .7, 900, '#fff3cc', 18); shock(c, CX, CY, (lt - .08) / .9, 650, COL.gold, 10);
    burst(c, CX, CY, lt, 90, COL.gold, {v: 1300, life: 1.1, sz: 3});
    sphere(c, CX, CY, r, PAL.gold, {gi: 1.6, gs: 2.8});
    txt(c, T.dev, CX, CY - r * .1, {w: 800, s: r * .48, ls: 3, c: '#2a1a00', al: cl(lt / .3)});
    // título
    const ty = CY + 250 + out * 260;
    c.save(); c.globalAlpha *= 1 - out;
    decode(c, T.titleA, CX, ty, cl(lt / .55), {w: 800, s: 132, ls: 8, c: '#fff6dd', glow: COL.gold, gb: 30, t: lt, seed: 3, ord: 1, c2: COL.gold});
    decode(c, T.titleB, CX, ty + 96, cl((lt - .25) / .6), {f: 'PM', w: 400, s: 28, ls: 12, c: rgba('#c9d4ff', .95), t: lt, seed: 5});
    const tc = T.titleC, n = Math.floor(cl((lt - .7) / .6) * tc.length);
    txt(c, tc.slice(0, n), CX, ty + 146, {f: 'PM', s: 18, ls: 6, c: rgba(COL.gold, .85)});
    c.restore();
    hud(c, t, 1);
  };

  // estado do mapa do $OVRD (usado também no veredito)
  function ovrdMap(c, t, s, o = {}) {
    const t0 = s.t0, P = T.pct, ent = Ez.ox(cl((t - t0) / .5));
    const cam = o.cam || {z: lerp(.9, 1, ent), x: 0, y: 0};
    c.save(); c.translate(CX, CY); c.scale(cam.z, cam.z); c.translate(-CX + cam.x, -CY + cam.y);
    const L = {x: CX, y: CY - 300}, Bq = {x: CX + 350, y: CY - 120}, Bn = {x: CX + 300, y: CY + 230}, Sv = {x: CX - 360, y: CY + 130};
    const tL = bt(s, 0), tB = bt(s, 1), tBn = bt(s, 2), tS = bt(s, 3);
    const fl = t * .8, cpL = pr(t, tL + .08, tL + .45), cpB = pr(t, tB + .08, tB + .45), cpN = pr(t, tBn + .08, tBn + .45), cpS = pr(t, tS + .08, tS + .45);
    curve(c, L.x, L.y, CX, CY, {p: cpL, c: COL.gold, r0: 54, r1: 100, bend: .12, flow: fl, w: 3});
    curve(c, Bq.x, Bq.y, CX, CY, {p: cpB, c: COL.buy, r0: 48, r1: 100, bend: -.15, flow: fl * 1.2, w: 2.6});
    curve(c, CX, CY, Bn.x, Bn.y, {p: cpN, c: COL.burn, r0: 100, r1: 50, bend: -.14, flow: fl, w: 2.6});
    const okP = o.ok != null ? cl((t - o.ok) / .25) : 0;
    curve(c, CX, CY, Sv.x, Sv.y, {p: cpS, c: okP > 0 ? COL.ok : COL.grey, r0: 100, r1: 50, bend: .14, dash: okP <= 0, arrow: false, al: .7 + .3 * okP});
    devNode(c, t, t0 - .01, 'OVRD', TL.TOK.OVRD.dev, {});
    node(c, {t: tL, x: L.x, y: L.y, r: 50, P: PAL.gold, ls: 'r', lab: lab3(T.launch + ' · PONS', P.ovrdL, T.launchSub[0], COL.gold), inner: (c, x, y, r) => pons(c, x, y, r)}, t);
    node(c, {t: tB, x: Bq.x, y: Bq.y, r: 46, P: PAL.buy, ls: 'b', lab: lab3(T.buys, P.buys, LANG === 'pt' ? '0,01 ETH CADA' : '0.01 ETH EACH', COL.buy),
      inner: (c, x, y, r) => txt(c, '+', x, y - 2, {w: 800, s: r * 1.1, c: '#03261a'})}, t);
    node(c, {t: tBn, x: Bn.x, y: Bn.y, r: 46, P: PAL.burn, ls: 'b', lab: lab3(T.burn, P.burn, '0x…dEaD', COL.burn), inner: (c, x, y, r) => flame(c, x, y, r * 1.1, COL.burn, t)}, t);
    // vendas: cinza com "?" até o veredito, verde com "0" depois
    const sp = node(c, {t: tS, x: Sv.x, y: Sv.y, r: 46, P: okP > .5 ? PAL.ok : PAL.grey, ring: true, dash: okP <= .5, rc: okP > .5 ? COL.ok : COL.grey, ls: 'b',
      lab: lab3(T.sells, okP > .5 ? '0' : '?', okP > .5 ? (LANG === 'pt' ? 'NENHUMA' : 'NONE') : '…', okP > .5 ? COL.ok : COL.grey),
      inner: (c, x, y, r) => okP > .5 ? icon(c, 'ok', x, y, r * .9, '#03261a', 1) : txt(c, '?', x, y, {w: 800, s: r * 1.1, c: '#dfe5f7', al: .6 + .4 * Math.sin(t * 9)})}, t);
    if (o.ok != null && sp) { shock(c, sp.x, sp.y, (t - o.ok) / .6, 220, COL.ok, 10); burst(c, sp.x, sp.y, t - o.ok, 40, COL.ok, {v: 700, life: .8}); }
    // varredura da checagem
    if (o.scan) {
      const [a0, a1] = o.scan, q = pr(t, a0, a1);
      if (q > 0 && q < 1) {
        const ang = -Math.PI / 2 + q * TAU * 2;
        c.save(); c.globalCompositeOperation = 'lighter';
        const g = c.createConicGradient(ang - .9, CX, CY); g.addColorStop(0, rgba(COL.buy, 0)); g.addColorStop(.14, rgba(COL.buy, .28)); g.addColorStop(.145, rgba(COL.buy, 0)); g.addColorStop(1, rgba(COL.buy, 0));
        c.fillStyle = g; c.beginPath(); c.arc(CX, CY, 470, 0, TAU); c.fill();
        c.strokeStyle = rgba(COL.buy, .5); c.lineWidth = 2; c.beginPath(); c.moveTo(CX, CY); c.lineTo(CX + Math.cos(ang) * 470, CY + Math.sin(ang) * 470); c.stroke();
        for (const r of [160, 300, 440]) { c.strokeStyle = rgba(COL.buy, .1); c.lineWidth = 1; c.beginPath(); c.arc(CX, CY, r, 0, TAU); c.stroke(); }
        c.restore();
      }
    }
    c.restore();
  }
  SC.ovrd = (c, t, s) => {
    const b = lb(s, t);
    bg(c, t, '#2a4bd8', 1);
    const pre = Ez.ix(pr(b, 7.55, 8));
    ovrdMap(c, t, s, {scan: [bt(s, 4), bt(s, 8)], cam: {z: lerp(.9, 1, Ez.ox(pr(b, 0, 1))) * (1 + pre * .5), x: 0, y: 0}});
    header(c, t, s.t0 + .05, 0, 'OVRD', TL.TOK.OVRD.t, {kicker: 'RADAR · ' + (LANG === 'pt' ? 'EXEMPLO' : 'EXAMPLE')});
    tlPanel(c, T.ovrdTL, t, [bt(s, 0), bt(s, .5), bt(s, 1), bt(s, 1.5)]);
    kcap(c, T.ovrdCap, T.ovrdKey, CAPX, 1000, t - bt(s, .25), {s: 54, out: (bt(s, 4) - bt(s, .25)), T: t});
    // checando vendas
    if (b >= 4) {
      const q = t - bt(s, 4), p = Ez.ox(cl(q / .3));
      c.save(); c.globalAlpha *= cl(q / .1); c.translate(CAPX, 1000); c.scale(lerp(1.4, 1, p), lerp(1.4, 1, p));
      c.font = F(800, 46); c.letterSpacing = '6px'; const w = c.measureText(T.checking).width + 110;
      c.fillStyle = rgba('#060a1a', .8); rr(c, -w / 2, -38, w, 76, 38); c.fill(); c.strokeStyle = rgba(COL.buy, .8); c.lineWidth = 2.5; rr(c, -w / 2, -38, w, 76, 38); c.stroke();
      spinner(c, -w / 2 + 44, 0, 15, t, COL.buy);
      txt(c, T.checking, 22, 2, {w: 800, s: 46, ls: 6, c: '#eafff5'});
      // brilho que passa
      const sx = ((t * 1.4) % 1.4 - .2) * w - w / 2;
      c.save(); rr(c, -w / 2, -38, w, 76, 38); c.clip(); const g = c.createLinearGradient(sx - 60, 0, sx + 60, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(-w / 2, -38, w, 76); c.restore();
      c.restore();
      // blocos lidos
      const blk = 141226069 + Math.floor(cl(q / (4 * B)) * 140000), fmt = blk.toLocaleString(LANG === 'pt' ? 'pt-BR' : 'en-US');
      txt(c, (LANG === 'pt' ? 'BLOCO ' : 'BLOCK ') + fmt, W - 110, 168, {f: 'PM', s: 30, ls: 3, a: 'right', c: COL.buy, glow: COL.buy, gb: 12, al: cl(q / .2)});
    }
    dimOverlay(c, pre * .5);
    hud(c, t, 1);
  };

  SC.clean = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, mixHex('#2a4bd8', '#18a86a', cl(lt / .3)), 1.1);
    const out = Ez.ix(pr(b, 7.5, 8));
    const prev = TL.scenes.find(x => x.id === 'ovrd');
    ovrdMap(c, t, prev, {ok: s.t0, cam: {z: 1 + Ez.ox(cl(lt / 1.2)) * .06 + out * .35, x: 0, y: 0}});
    dimOverlay(c, .38 * Ez.ox(cl(lt / .3)));
    // flash verde em volta
    stamp(c, T.cleanStamp, 'ok', CX, CY - 30, lt, COL.ok, {s: 100, T: t});
    const chips = T.chips, cols = [COL.gold, COL.buy, COL.burn];
    c.font = F(700, 34); c.letterSpacing = '2px';
    const ws = chips.map(x => c.measureText(x).width + 34 * 1.3), gap = 26, tw = ws.reduce((a, b2) => a + b2, 0) + gap * 2;
    let px = CX - tw / 2;
    chips.forEach((ch, i) => { chip(c, ch, px + ws[i] / 2, CY + 120, cols[i], t - bt(s, 2 + i)); px += ws[i] + gap; });
    header(c, t, prev.t0 + .05, 0, 'OVRD', TL.TOK.OVRD.t, {kicker: 'RADAR · ' + (LANG === 'pt' ? 'EXEMPLO' : 'EXAMPLE'), tag: s.t0 + .1, tagT: LANG === 'pt' ? 'LIMPO' : 'CLEAN', tagC: COL.ok});
    tlPanel(c, T.ovrdTL.concat([[T.now, T.ovrdTL2[0] + ' · ' + T.ovrdTL2[1], 'ok']]), t, [prev.t0, prev.t0, prev.t0, prev.t0, s.t0]);
    // tremor vermelho no fim (entrada da virada)
    if (out > 0) { c.fillStyle = rgba('#ff1e33', out * .25); c.fillRect(0, 0, W, H); }
    hud(c, t, 1);
  };

  SC.turn = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, '#b3182a', .9);
    // faixas de alerta
    for (const [yy, rot, dir] of [[CY - 330, -.12, 1], [CY + 330, -.12, -1]]) {
      c.save(); c.translate(CX, yy); c.rotate(rot); c.globalAlpha *= .16 + .08 * kick(t);
      c.beginPath(); c.rect(-1200, -34, 2400, 68); c.clip();
      c.fillStyle = rgba('#ff4d5e', .35); c.fillRect(-1200, -34, 2400, 68);
      c.fillStyle = '#05060c'; const off = (t * 180 * dir) % 90;
      for (let i = -30; i < 30; i++) { c.beginPath(); const x0 = i * 90 + off; c.moveTo(x0, -34); c.lineTo(x0 + 45, -34); c.lineTo(x0 + 45 - 68, 34); c.lineTo(x0 - 68, 34); c.closePath(); c.fill(); }
      c.restore();
    }
    // varredura vermelha
    const sy = ((lt * 1.6) % 1) * H;
    const g = c.createLinearGradient(0, sy - 120, 0, sy + 10); g.addColorStop(0, 'rgba(255,40,60,0)'); g.addColorStop(1, 'rgba(255,40,60,.18)');
    c.fillStyle = g; c.fillRect(0, sy - 120, W, 130);
    const up = Ez.ox(pr(b, 2, 2.3));
    slam(c, [{t: T.turn1}], CX, lerp(CY - 10, CY - 110, up), t - s.t0, {s: lerp(140, 104, up), ls: 6, from: 1.9});
    if (b >= 2) slam(c, [{t: T.turn2, c: COL.sell, glow: COL.sell}], CX, CY + 70, t - bt(s, 2), {s: 190, ls: 8, from: 2.2, gb: 34});
    if (b >= 3) {
      const q = t - bt(s, 3), n = Math.floor(cl(q / .35) * T.turn3.length);
      txt(c, T.turn3.slice(0, n), CX, CY + 230, {f: 'PM', s: 26, ls: 8, c: rgba('#ffd6da', .95)});
    }
    hud(c, t, 1);
  };

  SC.nyse = (c, t, s) => {
    const b = lb(s, t), m = s.m, P = T.pct, st = bt(s, m.stamp), sold = t >= st;
    bg(c, t, sold ? mixHex('#2a4bd8', '#b3182a', cl((t - st) / .25)) : '#2a4bd8', 1);
    const out = Ez.ix(pr(b, 7.5, 8)), ent = Ez.ox(pr(b, 0, .8));
    c.save(); const z = lerp(1.15, 1, ent) * (1 + .03 * Ez.ox(cl((t - st) / 1.5))); c.translate(CX, CY); c.scale(z, z); c.translate(-CX - out * 900, -CY);
    const L = {x: CX, y: CY - 300}, S1 = {x: CX + 360, y: CY - 70}, S2 = {x: CX + 260, y: CY + 250};
    const t1 = bt(s, m.sell1), t2 = bt(s, m.sell2), fl = t * .9;
    curve(c, L.x, L.y, CX, CY, {p: pr(t, s.t0 + .1, s.t0 + .45), c: COL.gold, r0: 54, r1: 100, bend: .12, flow: fl, w: 3});
    curve(c, CX, CY, S1.x, S1.y, {p: pr(t, t1, t1 + .3), c: COL.sell, r0: 100, r1: 52, bend: -.16, flow: fl * 1.3, w: 3.4});
    curve(c, CX, CY, S2.x, S2.y, {p: pr(t, t2, t2 + .3), c: COL.sell, r0: 100, r1: 52, bend: -.12, flow: fl * 1.3, w: 3.4});
    const hold = t < t1 ? 1 : t < t2 ? lerp(1, .5, Ez.ox(cl((t - t1) / .3))) : lerp(.5, 0, Ez.ox(cl((t - t2) / .3)));
    const dP = sold ? PAL.sell : PAL.gold;
    devNode(c, t, s.t0 - .01, 'NYSE', TL.TOK.NYSE.dev, {hold, hc: t >= t1 ? COL.sell : COL.gold, P: dP, ink: sold ? '#2a0207' : '#2a1a00'});
    // texto do saldo
    const pc = t < t1 ? P.nyseL.replace('+', '') : t < t2 ? P.s1.replace('−', '') : '0%';
    txt(c, (LANG === 'pt' ? 'DEV SEGURA ' : 'DEV HOLDS ') + pc, CX, CY + 196, {f: 'PM', s: 20, ls: 4, c: t >= t1 ? COL.sell : COL.gold, al: cl((t - s.t0 - .3) / .3)});
    node(c, {t: s.t0 + .05, x: L.x, y: L.y, r: 50, P: PAL.gold, ls: 'r', lab: lab3(T.launch + ' · PONS', P.nyseL, T.launchSub[1], COL.gold), inner: (c, x, y, r) => pons(c, x, y, r)}, t);
    node(c, {t: t1, x: S1.x, y: S1.y, r: 50, P: PAL.sell, ls: 'r', lab: lab3(LANG === 'pt' ? 'VENDA 1' : 'SALE 1', P.s1, T.t1, COL.sell), inner: (c, x, y, r) => icon(c, 'x', x, y, r * .7, '#2a0207', 1)}, t);
    node(c, {t: t2, x: S2.x, y: S2.y, r: 50, P: PAL.sell, ls: 'r', lab: lab3(LANG === 'pt' ? 'VENDA 2' : 'SALE 2', P.s1, T.t2, COL.sell), inner: (c, x, y, r) => icon(c, 'x', x, y, r * .7, '#2a0207', 1)}, t);
    c.restore();
    // relógio
    const clk = t < t1 ? T.t0 : t < t2 ? T.t1 : T.t2;
    clock(c, clk, t, t < t1 ? s.t0 + .1 : t < t2 ? t1 : t2, t < t1 ? COL.gold : COL.sell);
    header(c, t, s.t0 + .02, 1, 'NYSE', TL.TOK.NYSE.t, {tag: st + .15, tagT: T.rejStamp, tagC: COL.sell});
    tlPanel(c, T.nyseTL, t, [s.t0 + .05, t1, t2]);
    if (sold) {
      dimOverlay(c, .3 * Ez.ox(cl((t - st) / .3)) * (1 - out));
      stamp(c, T.soldStamp, 'x', CX, CY - 20, t - st, COL.sell, {s: 104, T: t});
      kcap(c, T.nyseCap, T.nyseKey, CAPX, 1000, t - bt(s, m.stamp + .5), {s: 58, kc: COL.sell, T: t});
    }
    hud(c, t, 1);
  };

  SC.hrgl = (c, t, s) => {
    const b = lb(s, t), m = s.m, P = T.pct, st = bt(s, m.stamp), tS = bt(s, m.sell), tLa = bt(s, m.launch);
    bg(c, t, t >= st ? mixHex('#2a4bd8', '#b3182a', cl((t - st) / .25)) : '#2a4bd8', 1);
    const ent = Ez.ox(pr(b, 0, .8)), out = Ez.ix(pr(b, 11.5, 12));
    c.save(); const z = lerp(1.15, 1, ent) * (1 + out * .6); c.translate(CX, CY); c.scale(z, z); c.translate(-CX, -CY);
    const SW = [{x: CX - 330, y: CY - 175}, {x: CX - 440, y: CY + 20}, {x: CX - 380, y: CY + 250}], L = {x: CX, y: CY - 300}, D = {x: CX - 760, y: CY - 40};
    const fl = t * .9, tw = m.w.map(x => bt(s, x));
    SW.forEach((w, i) => curve(c, CX, CY, w.x, w.y, {p: pr(t, tw[i], tw[i] + .3), c: COL.eth, r0: 100, r1: 46, bend: i === 1 ? .0 : (i ? -.12 : .12), flow: fl, w: 2.6}));
    curve(c, L.x, L.y, CX, CY, {p: pr(t, tLa, tLa + .35), c: COL.gold, r0: 54, r1: 100, bend: .12, flow: fl, w: 3});
    curve(c, SW[0].x, SW[0].y, D.x, D.y, {p: pr(t, tS, tS + .3), c: COL.sell, r0: 46, r1: 44, bend: .2, flow: fl * 1.4, w: 3.4});
    devNode(c, t, s.t0 - .01, 'HRGL', TL.TOK.HRGL.dev, {});
    node(c, {t: tLa, x: L.x, y: L.y, r: 50, P: PAL.gold, ls: 'r', lab: lab3(T.launch + ' · PONS', P.hrglL, T.launchSub[2], COL.gold), inner: (c, x, y, r) => pons(c, x, y, r)}, t);
    const eths = [P.e1, P.e2, P.e3];
    SW.forEach((w, i) => {
      const red = i === 0 && t >= tS, rp = red ? cl((t - tS) / .2) : 0;
      const p = node(c, {t: tw[i], x: w.x, y: w.y, r: 44, P: rp > .5 ? PAL.sell : PAL.side, ring: true, dash: true, rc: rp > .5 ? COL.sell : COL.side, ls: i === 1 ? 'b' : (i === 0 ? 't' : 'b'),
        lab: [{t: T.newW, f: 'PM', s: 16, ls: 3, c: rp > .5 ? COL.sell : COL.side}, {t: rp > .5 ? P.side : eths[i], f: 'BC', w: 800, s: 34, ls: 1, c: '#fff', lh: 1.0}, {t: short(TL.TOK.HRGL.side[i]), f: 'PM', s: 15, ls: 1, c: rgba('#c9d4ff', .65)}],
        inner: (c, x, y, r) => rp > .5 ? icon(c, 'x', x, y, r * .7, '#2a0207', 1) : txt(c, 'ETH', x, y + 1, {w: 800, s: r * .5, ls: 1, c: '#04201f'})}, t);
      if (red && p) { shock(c, p.x, p.y, (t - tS) / .55, 200, COL.sell, 10); burst(c, p.x, p.y, t - tS, 36, COL.sell, {v: 600, life: .7, seed: 4}); }
    });
    node(c, {t: tS + .2, x: D.x, y: D.y, r: 42, P: PAL.sell, ls: 'b', lab: [{t: T.dex, f: 'PM', s: 16, ls: 3, c: COL.sell}, {t: T.t19, f: 'PM', s: 16, ls: 2, c: rgba('#c9d4ff', .7)}],
      inner: (c, x, y, r) => txt(c, '$', x, y + 2, {w: 800, s: r * 1.05, c: '#2a0207'})}, t);
    c.restore();
    const clk = t < tLa ? T.tm76 : t < tS ? T.t0 : T.t19;
    clock(c, clk, t, t < tLa ? s.t0 + .1 : t < tS ? tLa : tS, t < tLa ? COL.eth : t < tS ? COL.gold : COL.sell);
    header(c, t, s.t0 + .02, 2, 'HRGL', TL.TOK.HRGL.t, {tag: st + .15, tagT: T.rejStamp, tagC: COL.sell});
    tlPanel(c, T.hrglTL, t, [tw[0], tLa, tS, st + .4]);
    if (b >= m.launch + .5 && t < st) kcap(c, [T.hrglCap1], [], CAPX, 1000, t - bt(s, m.launch + .5), {s: 58, out: st - bt(s, m.launch + .5) - .2, T: t});
    if (t >= st) {
      dimOverlay(c, .3 * Ez.ox(cl((t - st) / .3)) * (1 - out));
      stamp(c, T.sideStamp, 'x', CX, CY - 20, t - st, COL.sell, {s: 92, T: t});
      kcap(c, T.hrglCap2, T.hrglKey, CAPX, 1000, t - (st + .3 * B), {s: 54, kc: COL.sell, T: t});
    }
    hud(c, t, 1);
  };

  SC.mike = (c, t, s) => {
    const b = lb(s, t), m = s.m, P = T.pct, tE = bt(s, m.eth), tLa = bt(s, m.launch), tB = bt(s, m.burst), tR = bt(s, m.red), st = bt(s, m.stamp);
    const red = t >= tR;
    bg(c, t, red ? mixHex('#2a4bd8', '#b3182a', cl((t - tR) / .25)) : '#2a4bd8', 1);
    const ent = Ez.ox(pr(b, 0, .8)), out = Ez.ix(pr(b, 11.5, 12));
    const DX = CX - 40;
    c.save(); const z = lerp(1.15, 1, ent) * (1 + out * .6) * (1 + .04 * Ez.ox(cl((t - tR) / 1.2))); c.translate(CX, CY); c.scale(z, z); c.translate(-CX, -CY);
    const Fd = {x: DX - 430, y: CY - 60}, L = {x: DX, y: CY - 300};
    const fl = t * .9;
    curve(c, Fd.x, Fd.y, DX, CY, {p: pr(t, tE, tE + .35), c: COL.serial, r0: 70, r1: 100, bend: -.12, flow: fl, w: 4.5, np: 5});
    curve(c, L.x, L.y, DX, CY, {p: pr(t, tLa, tLa + .35), c: COL.gold, r0: 54, r1: 100, bend: .12, flow: fl, w: 3});
    // 29 carteiras em leque à direita
    const N = 29, pos = [];
    for (let i = 0; i < N; i++) {
      const row = i % 2, k = Math.floor(i / 2), nk = Math.ceil(N / 2), a = lerp(-.78, 1.2, (row ? k + .5 : k) / (nk - .5)), R = row ? 415 : 330;
      pos.push({x: DX + Math.cos(a) * R * 1.05, y: CY + Math.sin(a) * R * .95});
    }
    if (t >= tB) {
      pos.forEach((p, i) => {
        const ti = tB + i * .012, q = Ez.ox(cl((t - ti) / .45));
        if (q <= 0) return;
        const x = lerp(DX, p.x, q), y = lerp(CY, p.y, q), rr2 = red ? cl((t - tR - (hash(i) * .05)) / .12) : 0;
        const col = rr2 > .5 ? COL.sell : COL.side;
        c.save(); c.globalAlpha *= .55 * q; c.strokeStyle = rgba(col, .55); c.lineWidth = 1.2; c.beginPath(); c.moveTo(DX, CY); c.lineTo(x, y); c.stroke(); c.restore();
        sphere(c, x, y, 14 * Ez.back(cl((t - ti) / .35), 2) * (1 + .1 * kick(t)), rr2 > .5 ? PAL.sell : PAL.side, {gi: .8, gs: 2.2});
        if (red) burst(c, x, y, t - tR - .02, 6, COL.sell, {v: 260, life: .5, seed: i + 9, sz: 2});
      });
      // rótulo do leque
      const la = cl((t - tB - .4) / .3);
      nodeLabel(c, DX + 482, CY - 20, [{t: T.w29, f: 'PM', s: 18, ls: 4, c: red ? COL.sell : COL.side}, {t: (red ? '' : '') + P.w + (LANG === 'pt' ? ' CADA' : ' EACH'), f: 'BC', w: 800, s: 40, ls: 1, c: '#fff'}], la, 'r');
    }
    devNode(c, t, s.t0 - .01, 'MIKE', TL.TOK.MIKE.dev, {P: red ? PAL.sell : PAL.gold, ink: red ? '#2a0207' : '#2a1a00'});
    // valor no meio da curva do financiador
    if (t >= tE + .2) txt(c, P.eth, (Fd.x + DX) / 2 + 10, CY + 46, {w: 800, s: 46, ls: 1, c: COL.serial, glow: COL.serial, gb: 18, al: cl((t - tE - .2) / .2)});
    node(c, {t: tLa, x: L.x, y: L.y, r: 50, P: PAL.gold, ls: 'l', lab: lab3(T.launch + ' · PONS', P.mikeL, T.launchSub[3], COL.gold), inner: (c, x, y, r) => pons(c, x, y, r)}, t);
    const fp = node(c, {t: s.t0 + .05, x: Fd.x, y: Fd.y, r: 70, P: PAL.serial, ring: true, dash: true, rc: COL.serial, ls: 'b', fly: false,
      lab: [{t: T.funder, f: 'PM', s: 17, ls: 3, c: COL.serial}, {t: short(TL.TOK.MIKE.funder), f: 'PM', s: 16, ls: 1, c: rgba('#c9d4ff', .7)}],
      inner: (c, x, y, r) => { txt(c, '5', x, y - 6, {w: 800, s: r * .9, c: '#2e1002'}); txt(c, 'TOKENS', x, y + r * .42, {f: 'PM', s: 13, ls: 2, c: '#2e1002'}); }}, t);
    // os 5 tokens lançados pelo financiador, em órbita
    if (fp) TL.TOK.MIKE.lt.forEach((sym, i) => {
      const a = [-2.55, -1.95, -1.2, -.6][i] + Math.sin(t * 1.3 + i) * .05, lt0 = t - s.t0 - .2 - i * .08;
      chip(c, '$' + sym, fp.x + Math.cos(a) * 138, fp.y + Math.sin(a) * 118 + Math.sin(t * 2.1 + i * 1.7) * 4, COL.serial, lt0, {s: 19});
    });
    c.restore();
    const clk = t < tLa ? T.tm3 : t < tB ? T.t0 : t < tR ? 'T+4:33' : T.t2013;
    clock(c, clk, t, t < tLa ? tE : t < tB ? tLa : t < tR ? tB : tR, t < tLa ? COL.serial : t < tB ? COL.gold : t < tR ? COL.side : COL.sell);
    header(c, t, s.t0 + .02, 3, 'MIKE', TL.TOK.MIKE.t, {tag: st + .1, tagT: T.rejStamp, tagC: COL.sell});
    tlPanel(c, T.mikeTL, t, [tE, tLa, tLa + .35, tB, tR], {y: 610});
    if (t >= tB && t < tR) kcap(c, T.mikeCap1, T.mikeKey1, CAPX, 1000, t - (tB + .15), {s: 54, kc: COL.side, out: tR - tB - .35, T: t});
    if (red) {
      kcap(c, T.mikeCap2, T.mikeKey2, CAPX, 1000, t - (tR + .05), {s: 56, kc: COL.sell, T: t});
      if (t >= st) { dimOverlay(c, .25 * Ez.ox(cl((t - st) / .3)) * (1 - out)); stamp(c, T.rejStamp, 'x', CX, CY - 20, t - st, COL.sell, {s: 110, T: t}); }
    }
    hud(c, t, 1);
  };

  SC.list = (c, t, s) => {
    const b = lb(s, t), lt = t - s.t0;
    bg(c, t, '#2a4bd8', 1);
    const out = Ez.ix(pr(b, 7.55, 8));
    slam(c, [{t: T.listTitle}], CX, 150, lt, {s: 92, ls: 5, from: 1.6});
    // portão do filtro
    const G = {x: CX, y: 560};
    c.save(); c.globalCompositeOperation = 'lighter';
    const gate = c.createRadialGradient(G.x, G.y, 40, G.x, G.y, 170); gate.addColorStop(0, rgba('#6f8dff', .25 + .2 * kick(t))); gate.addColorStop(1, rgba('#6f8dff', 0));
    c.fillStyle = gate; c.beginPath(); c.arc(G.x, G.y, 170, 0, TAU); c.fill(); c.restore();
    c.save(); c.strokeStyle = rgba('#9fb8ff', .8); c.lineWidth = 3; c.setLineDash([16, 10]); c.lineDashOffset = -t * 60; c.beginPath(); c.arc(G.x, G.y, 92, 0, TAU); c.stroke(); c.setLineDash([]);
    c.lineCap = 'round'; c.lineWidth = 5; c.shadowBlur = 16;
    for (let i = 0; i < 3; i++) { const a = t * (1.6 + i * .5) * (i % 2 ? -1 : 1) + i * 2; c.strokeStyle = c.shadowColor = [COL.ok, '#9fb8ff', COL.sell][i]; c.beginPath(); c.arc(G.x, G.y, 112 + i * 10, a, a + 1.1); c.stroke(); }
    c.restore();
    txt(c, 'NEXORA', G.x, G.y, {w: 300, s: 30, ls: 9, c: rgba('#dfe7ff', .9)});
    txt(c, T.gate, G.x, G.y + 132, {f: 'PM', s: 18, ls: 4, c: rgba('#c9d4ff', .85), al: cl(lt / .3)});
    // colunas
    const colL = 470, colR = 1450;
    txt(c, T.listL, colL, 270, {w: 800, s: 40, ls: 6, c: COL.sell, glow: COL.sell, gb: 16, al: cl((lt - .2) / .3)});
    txt(c, T.listR, colR, 270, {w: 800, s: 40, ls: 6, c: COL.ok, glow: COL.ok, gb: 16, al: cl((lt - .2) / .3)});
    let nl = 0, nr = 0;
    for (const ch of s.m.chips) {
      const t0 = bt(s, ch.b), tj = t0 + .5 * B; if (t < t0) continue;
      const slot = ch.ok ? nr++ : nl++;
      const tx = ch.ok ? colR : colL, ty = 345 + slot * 66;
      let x, y, sc = 1;
      if (t < tj) { const q = Ez.ox(cl((t - t0) / (.5 * B))); x = G.x; y = lerp(250, G.y, q); }
      else { const q = Ez.back(cl((t - tj) / .4), 1.4); x = lerp(G.x, tx, q); y = lerp(G.y, ty, Ez.o3(cl((t - tj) / .4))) - Math.sin(cl((t - tj) / .4) * Math.PI) * 36; sc = 1; }
      const judged = t >= tj, col = judged ? (ch.ok ? COL.ok : COL.sell) : '#c9d4ff';
      if (judged) { shock(c, G.x, G.y, (t - tj) / .45, 210, ch.ok ? COL.ok : COL.sell, 8); }
      c.save(); c.translate(x, y); c.scale(sc, sc); c.globalAlpha *= cl((t - t0) / .08) * (judged && !ch.ok ? lerp(1, .78, cl((t - tj) / .4)) : 1);
      c.font = F(800, 36); c.letterSpacing = '2px'; const w = c.measureText('$' + ch.sym).width + 96, h = 54;
      c.fillStyle = rgba('#070a16', .88); rr(c, -w / 2, -h / 2, w, h, 27); c.fill();
      c.shadowColor = col; c.shadowBlur = judged ? 18 : 6; c.strokeStyle = col; c.lineWidth = 2.5; rr(c, -w / 2, -h / 2, w, h, 27); c.stroke(); c.shadowBlur = 0;
      if (judged) icon(c, ch.ok ? 'ok' : 'x', -w / 2 + 30, 0, 22, col, Ez.o3(cl((t - tj) / .2)));
      else { c.fillStyle = rgba('#c9d4ff', .6); c.beginPath(); c.arc(-w / 2 + 30, 0, 6, 0, TAU); c.fill(); }
      txt(c, '$' + ch.sym, 14, 2, {w: 800, s: 36, ls: 2, c: judged ? (ch.ok ? '#eafff5' : '#ffd6da') : '#fff'});
      if (judged && !ch.ok) { const q = cl((t - tj - .1) / .2); c.strokeStyle = COL.sell; c.lineWidth = 3; c.beginPath(); c.moveTo(-w / 2 + 52, 2); c.lineTo(-w / 2 + 52 + (w - 70) * q, 2); c.stroke(); }
      c.restore();
    }
    dimOverlay(c, out * .7);
    hud(c, t, 1);
  };

  SC.end = (c, t, s) => {
    const lt = t - s.t0, fade = cl((t - (TL.dur - 1.6)) / 1.5);
    bg(c, t, '#2a4bd8', 1.15);
    burst(c, 700, 470, lt, 70, COL.gold, {v: 1200, life: 1.1, sz: 3});
    shock(c, 700, 470, lt / .8, 1000, '#fff3cc', 14);
    // a Mandy (busto grande) entra pela direita
    const im = IMG.b00;
    if (im) {
      const q = Ez.ox(cl((lt - .1) / .6)), h = 860, w = h * im.width / im.height, x = lerp(W + 80, W - w + 160, q), y = H - h + 40;
      c.save(); c.globalAlpha *= cl((lt - .1) / .2);
      const g = c.createRadialGradient(x + w * .5, y + h * .45, 50, x + w * .5, y + h * .45, 560); g.addColorStop(0, rgba('#3653d6', .45)); g.addColorStop(1, rgba('#3653d6', 0));
      c.fillStyle = g; c.fillRect(x - 200, y - 200, w + 400, h + 400);
      c.shadowColor = rgba('#6f8dff', .7); c.shadowBlur = 50; c.drawImage(im, x, y, w, h); c.restore();
    }
    const X0 = 700;
    decode(c, 'NEXORA', X0, 330, cl(lt / .7), {w: 300, s: 150, ls: 44, c: '#f2f5ff', glow: '#9fb8ff', gb: 26, t: lt, seed: 11, ord: 1});
    txt(c, 'AI WALLET INTELLIGENCE', X0, 425, {f: 'PM', s: 22, ls: 10, c: rgba('#c9d4ff', .8), al: cl((lt - .4) / .4)});
    slam(c, [{t: T.end1, c: COL.gold, glow: COL.gold}], X0, 545, lt - .25, {s: 96, ls: 6, from: 1.6, gb: 26});
    txt(c, T.end2, X0, 640, {w: 500, s: 44, ls: 1, c: '#ffffff', al: cl((lt - .6) / .4)});
    const xa = cl((lt - .9) / .4);
    c.save(); c.globalAlpha *= xa; c.font = F(700, 44); c.letterSpacing = '2px'; const xw = c.measureText('@nexora_Pons').width + 56;
    c.fillStyle = rgba('#070a16', .8); rr(c, X0 - xw / 2 - 20, 700, xw + 40, 76, 38); c.fill(); c.strokeStyle = rgba('#9fb8ff', .6); c.lineWidth = 2; rr(c, X0 - xw / 2 - 20, 700, xw + 40, 76, 38); c.stroke();
    xLogo(c, X0 - xw / 2 + 22, 738, 32, '#ffffff'); txt(c, '@nexora_Pons', X0 + 28, 740, {w: 700, s: 44, ls: 2, c: '#fff'}); c.restore();
    txt(c, T.endFt, CX, 1010, {f: 'PM', s: 18, ls: 5, c: rgba('#c9d4ff', .7), al: cl((lt - 1.1) / .5)});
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
