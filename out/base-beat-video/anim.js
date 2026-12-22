// Vídeo "Base na batida" (out/base-beat-video): só tipografia e formas, tudo em canvas, função pura do tempo. 120 BPM: tempo = 0,5 s = 30
// quadros; o bumbo da estação TECHNO cai em 0,5·k. Desfoque de movimento de verdade: cada quadro é a média de K instantes (obturador 180°).
// 0–4 pergunta · 4–10 volume · 10–16 filtro · 16–22 um cartaz por token · 22–24 queima · 24–30 carteiras · 30–36 fim
(() => {
  const W = 1920, H = 1080, B = .5, K = 6, BL = '#0052ff', DK = '#03040b', WH = '#ffffff', GR = '#21e08a', OR = '#ff7a1f';
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a));
  const eo = k => 1 - Math.pow(1 - k, 4), ei = k => k * k * k, io = k => k < .5 ? 8 * k ** 4 : 1 - Math.pow(-2 * k + 2, 4) / 2;
  const bk = k => k <= 0 ? 0 : 1 + 2.9 * Math.pow(k - 1, 3) + 1.9 * Math.pow(k - 1, 2);
  const hs = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const kick = t => Math.exp(-(((t % B) + B) % B) / .11);
  const usd = v => '$' + (v >= 1e5 ? Math.round(v / 1e3) : (v / 1e3).toFixed(1)) + 'K';
  let D, c, out, off, NET;

  // X que cada projeto pôs no perfil da DEX Screener (lido em 22/12/2026); o link do $BASEMONKE é um post do launchpad Basemint
  const XH = {$RATTLE: '@openrattlebase', $YB: '@yungbrianCB', $BASEMONKE: 'via @basemintlaunch', $BLACKROCK: '@blackrockbase_'};
  const font = (sz, w = 800, f = 'BC') => { c.font = `${w} ${sz}px ${f}`; };
  // texto centrado; mw = largura máxima
  function T(s, x, y, sz, col, o = {}) {
    font(sz, o.w, o.f); c.letterSpacing = (o.ls || 0) * sz + 'px'; let w = c.measureText(s).width; if (o.mw && w > o.mw) { sz *= o.mw / w; font(sz, o.w, o.f); c.letterSpacing = (o.ls || 0) * sz + 'px'; w = c.measureText(s).width; }
    c.save(); c.translate(x, y); if (o.r) c.rotate(o.r); c.scale((o.s || 1) * (o.sx || 1), o.s || 1); if (o.sk) c.transform(1, 0, o.sk, 1, 0, 0); c.globalAlpha *= o.a === undefined ? 1 : o.a;
    c.textAlign = o.al || 'center'; c.textBaseline = 'alphabetic'; const dy = sz * .35; if (o.st) { c.lineWidth = o.st; c.strokeStyle = col; c.strokeText(s, 0, dy); } else { c.fillStyle = col; c.fillText(s, 0, dy); } c.restore(); c.letterSpacing = '0px'; return w;
  }
  // letra por letra, subindo de trás de uma linha de corte (entra em t0, sai em t1)
  function L(s, x, y, sz, col, t, t0, t1 = 99, o = {}) {
    if (t < t0 || t > t1 + .4) return; font(sz); let w = c.measureText(s).width; if (o.mw && w > o.mw) { sz *= o.mw / w; font(sz); w = c.measureText(s).width; }
    c.save(); c.beginPath(); c.rect(x - w / 2 - 40, y - sz * .46, w + 80, sz * (o.lo || .92)); c.clip(); c.textAlign = 'left'; c.fillStyle = col;
    for (let i = 0; i < s.length; i++) { const px = x - w / 2 + c.measureText(s.slice(0, i)).width, d = i * (o.g || .018), k = eo(sg(t, t0 + d, t0 + d + .26)), q = ei(sg(t, t1 + d * .5, t1 + d * .5 + .18)); c.fillText(s[i], px, y + sz * .35 + sz * 1.05 * ((1 - k) * (o.dn ? -1 : 1) - q)); }
    c.restore();
  }
  // palavra que bate no tempo: chega grande, assenta, e sai no próximo corte
  function HIT(s, t, t0, t1, col, o = {}) {
    if (t < t0 || t >= t1) return; const a = t - t0, k = eo(sg(a, 0, .22)), n = o.n || 0, dir = [[0, 0], [-900, 0], [900, 0], [0, -700], [0, 700]][n % 5];
    T(s, (o.x || 960) + dir[0] * (1 - k), (o.y || 540) + dir[1] * (1 - k), o.sz || 420, col, {mw: o.mw || 1700, s: (dir[0] || dir[1] ? 1 : 2.4 - 1.4 * k) * (1 + .05 * a), sk: dir[0] ? (1 - k) * -.5 * Math.sign(dir[0]) : 0, r: n % 5 ? 0 : (1 - k) * .12});
  }
  const bg = col => { c.fillStyle = col; c.fillRect(-60, -60, W + 120, H + 120); };
  const ring = (x, y, r, w, col) => { if (r > 0 && w > .2) { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); } };
  const disc = (x, y, r, col) => { if (r > 0) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } };
  const pill = (x, y, w, h, col, st) => { c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, h / 2); if (st) { c.lineWidth = st; c.strokeStyle = col; c.stroke(); } else { c.fillStyle = col; c.fill(); } };
  // malha de pontos que respira no bumbo
  function dots(t, col, a) { const k = kick(t); c.save(); c.globalAlpha *= a; c.fillStyle = col; for (let i = 0; i < 25; i++) for (let j = 0; j < 14; j++) { const x = i * 80, y = j * 80 + 20, d = Math.hypot(x - 960, y - 540), r = 2 + 3.4 * Math.max(0, Math.sin(d * .012 - t * 2 * Math.PI)) * (.5 + k); c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } c.restore(); }
  function burst(t, t0, x, y, col, n = 22, R = 900) { const p = sg(t, t0, t0 + .5); if (p <= 0 || p >= 1) return; for (let i = 0; i < n; i++) { const a = i / n * 6.283 + hs(i) * .2, r0 = R * eo(p) * (.55 + hs(i + 9) * .45), l = 150 * (1 - p); c.strokeStyle = col; c.lineWidth = 7 * (1 - p) + 1; c.beginPath(); c.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); c.lineTo(x + Math.cos(a) * (r0 + l), y + Math.sin(a) * (r0 + l)); c.stroke(); } }
  // faixas de texto em contorno correndo no fundo
  function bands(s, t, col, a, ang = -.12) { c.save(); c.globalAlpha *= a; c.translate(960, 540); c.rotate(ang); font(230); c.lineWidth = 2.5; c.strokeStyle = col; c.textAlign = 'left'; const w = c.measureText(s + '  ').width; for (let r = -3; r <= 3; r++) { const o = (((r % 2 ? -1 : 1) * t * 260) % w + w) % w; for (let x = -1500 - w + o; x < 1500; x += w) c.strokeText(s, x, r * 235 + 80); } c.restore(); }

  const SC = [
    [0, 4, t => { // pergunta
      bg(t % 1 >= .5 && t < 2 ? '#081238' : DK); const n = Math.floor(t / B); dots(t, '#3d7bff', .5 * sg(t, 0, 1));
      const w = [['7 DAYS', 0, 1, 0], ['ONE CHAIN', 1, 2, 1], ['HOW', 2, 2.5, 2], ['MUCH', 2.5, 3, 3]]; w.forEach(([s, a, b, k]) => HIT(s, t, a, b, WH, {n: k}));
      if (t >= 3) { const k = Math.floor((t - 3) / .125), v = 'VOLUME?'; T(v.slice(0, Math.min(7, k + 1)), 960, 540, 430, k % 2 ? '#5b8dff' : WH, {mw: 1700, s: 1 + .2 * ei(sg(t, 3, 4))}); }
      for (let i = 0; i < 4; i++) { const on = n % 4 === i; pill(960 + (i - 1.5) * 90, 940, on ? 70 : 34, 12, on ? '#5b8dff' : 'rgba(255,255,255,.25)'); }
    }],
    [4, 10, t => { // volume
      bg(BL); const u = t - 4; if (t < 5) bands('BASE', t, 'rgba(255,255,255,1)', .22 * sg(t, 4.1, 4.4));
      dots(t, '#fff', .16 * sg(t, 5, 5.5)); burst(t, 4, 960, 540, WH, 30, 1100); ring(960, 540, 1200 * eo(sg(t, 4, 4.8)), 90 * (1 - sg(t, 4, 4.7)), WH);
      const m = io(sg(t, 4.85, 5.15)); T('BASE', 960 - 700 * m, 540 - 425 * m, 760, WH, {s: (2.6 - 1.6 * eo(sg(u, 0, .25))) * (1 - .82 * m) * (1 + .03 * kick(t) * (1 - m))});
      if (t >= 5) { const k = eo(sg(t, 5, 6)); T('$' + (D.vol.d7 / 1e9 * k).toFixed(2) + 'B', 900, 340, 400, WH, {s: (1.5 - .5 * eo(sg(t, 5, 5.25))) * (1 + .025 * kick(t))}); L('TRADED ON BASE DEXs IN 7 DAYS', 960, 555, 66, WH, t, 5.5); }
      const v = D.vol.bars, mx = Math.max(...v); v.forEach((q, i) => { const t0 = 6 + i * .125, k = bk(sg(t, t0, t0 + .22)), x = 960 + (i - 6.5) * 112, h = 330 * q / mx * k * (1 + .05 * kick(t)), cur = i > 6; if (k <= 0) return; c.fillStyle = cur ? WH : 'rgba(255,255,255,.32)'; c.fillRect(x - 42, 1000 - h, 84, h); });
      if (t >= 8) { L('+' + Math.round(D.vol.wow) + '%', 1690, 300, 170, '#c8ffe4', t, 8); L('VS THE WEEK BEFORE', 1690, 405, 42, WH, t, 8.25); const k = eo(sg(t, 8, 8.4)); c.save(); c.globalAlpha = .9; c.lineWidth = 5; c.strokeStyle = WH; const xa = 960 + .5 * 112 - 50, xb = 960 + 6.5 * 112 + 50; c.beginPath(); c.moveTo(xa, 1022); c.lineTo(xa + (xb - xa) * k, 1022); c.stroke(); c.restore(); }
      T('SOURCE: DEFILLAMA · DAILY DEX VOLUME, DEC 8–21, 2026', 960, 1053, 20, 'rgba(255,255,255,.85)', {w: 400, f: 'PM', a: sg(t, 7, 7.3)});
    }],
    [10, 16, t => { // filtro: 260 pontos, quatro checagens, sobram 4
      bg(WH); HIT(String(D.scanned), t, 10, 10.5, BL, {sz: 760}); HIT('BASE TOKENS', t, 10.5, 11, DK, {n: 1}); HIT('SCANNED', t, 11, 11.5, BL, {n: 2});
      const pick = [47, 108, 171, 214], CK = ['LIQUIDITY', 'CONTRACT', 'REAL SELLERS', 'DEV NEVER SOLD'];
      if (t >= 11.5) { const go = io(sg(t, 14, 14.45));
        for (let i = 0; i < D.scanned; i++) { const cx = 290 + (i % 26) * 53.6, cy = 250 + Math.floor(i / 26) * 58, ok = pick.indexOf(i), t0 = 11.5 + (i % 26) * .008 + Math.floor(i / 26) * .01, k = bk(sg(t, t0, t0 + .2)); if (k <= 0) continue;
          if (ok >= 0) { const tx = 960 + (ok - 1.5) * 420, r = 15 + (145 + 10 * kick(t) - 15) * bk(go); disc(cx + (tx - cx) * go, cy + (500 - cy) * go, r * k, t > 13.5 ? BL : DK); if (go > .9) T(D.tokens[ok].sym, tx, 500, 74, WH, {mw: 250, s: eo(sg(t, 14.35, 14.6))}); continue; }
          const wv = Math.floor(hs(i * 3.7) * 4), d = t - (12 + wv * .5) - hs(i) * .08; if (d <= 0) disc(cx, cy, 15 * k * (1 + .12 * kick(t)), DK); else if (d < .75) { c.globalAlpha = 1 - d / .75; disc(cx + (hs(i + 5) - .5) * 260 * d, cy - 160 * d + 1700 * d * d, 15, '#ff3b4e'); c.globalAlpha = 1; } }
        CK.forEach((s, i) => { const t0 = 12 + i * .5; if (t >= t0 && t < t0 + .5) { const k = eo(sg(t, t0, t0 + .2)); c.fillStyle = BL; c.fillRect(-60, 870, (W + 120) * k, 130); L(s, 960, 935, 110, WH, t, t0, 99, {g: .006}); } });
        if (t >= 14) { L('4 ON THE LIST RIGHT NOW', 960, 820, 150, DK, t, 14.5, 99, {mw: 1600}); T('NEXORA TOP TOKENS · DEC 22, 2026', 960, 960, 26, 'rgba(3,4,11,.7)', {w: 400, f: 'PM', ls: .08, a: sg(t, 15, 15.2)}); } }
    }],
    ...D0(),
    [22, 24, t => { // queima
      bg('#140500'); for (let i = 0; i < 150; i++) { const sp = 500 + hs(i) * 900, x = hs(i + 50) * W + Math.sin(t * 5 + i) * 40, y = H + 80 - ((t - 22) * sp + hs(i + 99) * 1300) % (H + 200), r = (4 + hs(i + 7) * 20) * (.7 + .5 * kick(t)); c.globalAlpha = .75 * cl(y / H + .2); disc(x, y, r, ['#ff3d1f', OR, '#ffc24a'][i % 3]); } c.globalAlpha = 1;
      HIT('$YB DEV', t, 22, 22.5, WH); HIT('BURNED', t, 22.5, 23, '#ffc24a', {n: 4, sz: 520}); if (t >= 23) { T((D.burn.amount / 1e6).toFixed(1) + 'M TOKENS', 960, 470, 380, WH, {mw: 1640, s: (1.8 - .8 * eo(sg(t, 23, 23.22))) * (1 + .02 * kick(t))}); L('EVERYTHING RECEIVED AT LAUNCH', 960, 740, 92, '#ffc24a', t, 23.2, 99, {g: .008}); }
    }],
    [24, 30, t => { // carteiras
      bg('#eaf0ff'); HIT(String(D.wallets.length), t, 24, 24.5, BL, {sz: 860}); HIT('BASE WALLETS', t, 24.5, 25, DK, {n: 1});
      if (t >= 25 && t < 28.3) { const z = 1 + .05 * sg(t, 25, 28) + 1.2 * ei(sg(t, 27.8, 28)); c.save(); c.translate(960, 540); c.scale(z, z); c.rotate((t - 26.5) * .012); c.translate(-960, -540);
        NET.li.forEach(([w, k]) => { const p = eo(sg(t, w.t0 + .12, w.t0 + .45)); if (p > 0) { c.strokeStyle = BL; c.lineWidth = 5; c.beginPath(); c.moveTo(w.x, w.y); c.lineTo(w.x + (k.x - w.x) * p, w.y + (k.y - w.y) * p); c.stroke(); } });
        NET.tk.forEach((k, i) => { const q = bk(sg(t, 25 + i * .06, 25.3 + i * .06)); disc(k.x, k.y, 78 * q * (1 + .06 * kick(t)), DK); T(k.sym, k.x, k.y, 42, WH, {mw: 132, s: q}); });
        NET.ws.forEach(w => { const q = bk(sg(t, w.t0, w.t0 + .25)); if (q <= 0) return; disc(w.x, w.y, w.r * q * (1 + .1 * kick(t)), BL); T(String(Math.round(w.score)), w.x, w.y, w.r * .95, WH, {s: q}); ring(w.x, w.y, w.r + 70 * sg(t, w.t0, w.t0 + .4), 6 * (1 - sg(t, w.t0, w.t0 + .4)), BL); }); c.restore();
        L('SIZE = NEXORA SCORE', 960, 1010, 64, DK, t, 25.5, 27.7); }
      if (t >= 28) { bg(DK); D.top.forEach((w, i) => { const t0 = 28 + i * .5, k = eo(sg(t, t0, t0 + .25)), x = 320 + i * 640; if (t < t0) return; c.fillStyle = [BL, WH, '#0a1c66'][i]; const dn = i % 2 ? -1 : 1; c.fillRect(x - 320, dn * (1 - k) * H - (0), 641, H); const y = dn * (1 - k) * H, fg = i === 1 ? DK : WH; T(w.s.toFixed(1), x, y + 380, 330, fg, {s: 1 + .025 * kick(t)}); T('NEXORA SCORE', x, y + 555, 44, fg, {w: 700, ls: .06}); T(`${w.wins} OF ${w.closed}`, x, y + 720, 130, fg); T('CLOSED TRADES IN PROFIT', x, y + 810, 38, fg, {w: 700, ls: .04}); T(w.a, x, y + 160, 30, fg, {w: 400, f: 'PM'}); });
        c.fillStyle = DK; c.fillRect(-60, 1000, 2040, 140); T('PAST RESULTS, LAST 28 DAYS · NOT A SIGNAL TO COPY', 960, 1040, 24, '#c5d0f5', {w: 400, f: 'PM'}); }
    }],
    [30, 36, t => { // fim
      if (t < 32) { bg(t < 31 ? DK : BL); dots(t, '#fff', .2); HIT('REAL', t, 30, 30.5, WH, {n: 1}); HIT('DATA', t, 30.5, 31, '#5b8dff', {n: 2, sz: 560}); HIT('NO', t, 31, 31.5, WH, {sz: 760}); HIT('PROMISES', t, 31.5, 32, WH, {n: 3}); return; }
      bg(DK); dots(t, '#3d7bff', .45); burst(t, 32, 960, 400, '#5b8dff', 34, 1100); for (let i = 0; i < 3; i++) ring(960, 400, 1300 * eo(sg(t, 32 + i * .08, 33 + i * .08)), 40 * (1 - sg(t, 32 + i * .08, 32.9 + i * .08)), i % 2 ? WH : BL);
      const s = 'NEXORA', k = eo(sg(t, 32, 32.7)); font(300, 300); for (let i = 0; i < 6; i++) { const q = eo(sg(t, 32 + Math.abs(i - 2.5) * .03, 32.45 + Math.abs(i - 2.5) * .03)); T(s[i], 960 + (i - 2.5) * (330 - 90 * k), 370, 300, WH, {w: 300, a: q, s: (2 - q) * (1 + .012 * kick(t))}); }
      L(`${D.tokens.length} TOKENS · ${D.wallets.length} WALLETS`, 960, 620, 150, WH, t, 33); if (t >= 33.5) { const q = bk(sg(t, 33.5, 33.8)); pill(960, 775, 860 * q, 122, BL); T('ON THE BASE MAP NOW', 960, 775, 84, WH, {s: q, a: cl(q)}); } L('@nexora_Pons', 960, 905, 66, '#a9c2ff', t, 34);
      T('PAST RESULTS ARE NOT A PROMISE · NOT FINANCIAL ADVICE', 960, 1010, 24, '#a7b3dd', {w: 400, f: 'PM', ls: .04, a: sg(t, 34.2, 34.5)}); c.globalAlpha = ei(sg(t, 35.4, 35.95)); bg('#000'); c.globalAlpha = 1;
    }],
  ];
  // um cartaz de 1,5 s por token: nome no 1º tempo, números no 2º, selo no 3º
  function D0() {
    const ST = [[BL, WH, '#bcd0ff'], [WH, DK, BL], [DK, WH, '#5b8dff'], ['#0a1c66', WH, '#9dbbff']];
    return ST.map(([b, f, a], i) => [16 + i * 1.5, 17.5 + i * 1.5, t => { const t0 = 16 + i * 1.5, k = D.tokens[i], u = t - t0; bg(b); bands(k.sym, t + i * 3, f, .13, i % 2 ? .1 : -.1);
      const m = io(sg(u, .38, .55)), e = eo(sg(u, 0, .22)), d = [[-1, 0], [0, -1], [1, 0], [0, 1]][i]; T(k.sym, 960 + d[0] * 1500 * (1 - e), 540 + d[1] * 900 * (1 - e) - 250 * m, 520, f, {mw: 1660, s: (1 - .14 * m) * (1 + .03 * kick(t)), sk: d[0] * -.4 * (1 - e)});
      [['VALUE (FDV)', k.fdv], ['LIQUIDITY', k.liq], ['24H VOLUME', k.vol]].forEach(([n, v], j) => { const q = .5 + j * .083; if (u < q) return; const x = 960 + (j - 1) * 560; L(usd(v), x, 650, 176, f, t, t0 + q); L(n, x, 785, 50, a, t, t0 + q + .04, 99, {g: .008}); });
      L(XH[k.sym], 960, 530, 80, a, t, t0 + .5, 99, {g: .008, lo: 1.1});
      if (u >= 1) { const q = bk(sg(u, 1, 1.22)); pill(960, 935, 900 * q, 124, GR); T('✓ DEV NEVER SOLD', 960, 935, 88, DK, {s: q, a: cl(q), r: (1 - q) * .1}); [1, 1.08].forEach(z => { const p = sg(u, z, z + .4); if (p > 0 && p < 1) pill(960, 935, 900 + 220 * eo(p), 124 + 60 * eo(p), GR, 10 * (1 - p)); }); }
      if (!i) T('DEX SCREENER · DEC 22, 2026, 18:25 UTC', 960, 1042, 20, f, {w: 400, f: 'PM', a: .85 * sg(u, .6, .8)}); }]);
  }
  // cortes: a cena nova entra por cima com uma forma que abre exatamente no tempo (começa 0,12 s antes)
  const WIPE = {4: 'c', 10: 'd', 16: 'x', 17.5: 'y', 19: 'x', 20.5: 'y', 22: 'c', 24: 'c', 30: 's', 32: 0};
  function clip(kind, k) {
    c.beginPath(); if (kind === 'c') c.arc(960, 540, 1120 * k, 0, 7); else if (kind === 'x') c.rect(-60, -60, 2040 * k, 1200); else if (kind === 'y') c.rect(-60, 1140 - 1200 * k, 2040, 1200);
    else if (kind === 'd') { const w = 3200 * k; c.moveTo(-700, 1200); c.lineTo(-700 + w, 1200); c.lineTo(-100 + w, -100); c.lineTo(-100, -100); } else for (let i = 0; i < 12; i++) c.rect(i * 164 - 24, i % 2 ? 1140 - 1200 * k : -60, 165, 1200 * k);
    c.clip();
  }
  function scene(t) {
    t = cl(t, 0, 35.999); let i = SC.findIndex(s => t >= s[0] && t < s[1]); const kk = kick(t), z = 1 + .012 * kk; let sx = 0, sy = 0;
    for (const h of [4, 10, 16, 22, 24, 28, 28.5, 29, 32]) if (t >= h && t < h + .4) { const a = t - h, q = 20 * Math.exp(-a / .08); sx += q * Math.sin(a * 90); sy += q * Math.cos(a * 77); }
    c.setTransform(z, 0, 0, z, 960 * (1 - z) + sx, 540 * (1 - z) + sy); SC[i][2](t);
    const n = SC[i + 1]; if (n && WIPE[n[0]] && t > n[0] - .12) { c.save(); clip(WIPE[n[0]], io(sg(t, n[0] - .12, n[0]))); SC[i + 1][2](n[0]); c.restore(); }
    c.setTransform(1, 0, 0, 1, 0, 0);
  }
  function net() {
    const TP = [[560, 330], [1370, 300], [1400, 740], [640, 720]], tk = D.tokens.map((k, i) => ({...k, x: TP[i][0], y: TP[i][1], r: 78})), by = Object.fromEntries(tk.map(k => [k.id, k]));
    const ws = [...D.wallets].sort((a, b) => b.score - a.score).map((w, i) => ({...w, i, r: 32 + (w.score - 55) * 1.9})), un = ws.filter(w => !D.links.some(l => l[0] === w.id)); let u = 0;
    for (const w of ws) { const my = D.links.filter(l => l[0] === w.id).map(l => by[l[1]]); if (my.length) { w.tx = my.reduce((s, k) => s + k.x, 0) / my.length + Math.cos(w.i * 2.4) * 210; w.ty = my.reduce((s, k) => s + k.y, 0) / my.length + Math.sin(w.i * 2.4) * 170; } else { const a = -1 + (u++ + .5) / un.length * 6.283; w.tx = 1060 + Math.cos(a) * 720; w.ty = 520 + Math.sin(a) * 380; } w.x = w.tx; w.y = w.ty; }
    const al = [...ws, ...tk.map(k => Object.assign(k, {fx: 1}))]; for (let n = 0; n < 600; n++) { for (const w of ws) { w.x += (w.tx - w.x) * .02; w.y += (w.ty - w.y) * .02; } for (let i = 0; i < al.length; i++) for (let j = i + 1; j < al.length; j++) { const a = al[i], b = al[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, m = a.r + b.r + 34; if (d < m) { const p = (m - d) / d * .5; if (!a.fx) { a.x -= dx * p; a.y -= dy * p; } if (!b.fx) { b.x += dx * p; b.y += dy * p; } } } for (const w of ws) { w.x = cl(w.x, 130, 1790); w.y = cl(w.y, 120, 900); } }
    ws.forEach((w, k) => { w.t0 = 25.25 + k * .125; }); return {tk, ws, li: D.links.map(l => [ws.find(w => w.id === l[0]), by[l[1]]])};
  }
  window.__init = async data => { D = data; out = document.getElementById('c').getContext('2d'); off = document.createElement('canvas'); off.width = W; off.height = H; c = off.getContext('2d'); NET = net(); await Promise.all([300, 600, 700, 800].map(w => document.fonts.load(`${w} 40px BC`)).concat(document.fonts.load('400 20px PM'))); };
  // média de K instantes; o obturador nunca atravessa um corte para trás (o corte fica no quadro exato do bumbo)
  window.__frame = t => { for (let k = 0; k < K; k++) { c.globalAlpha = 1; scene(t + k / K * .5 / 60); out.globalAlpha = 1 / (k + 1); out.drawImage(off, 0, 0); } };
})();
