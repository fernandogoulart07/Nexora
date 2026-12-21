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

