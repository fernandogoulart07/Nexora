// 1 · THE SIEVE.  The name breaks into 1,873 wallets; the radar passes three times; 164 stay, write the name and go to their places on the map.
const P1 = [2.05, 2.72, 3.32], CONV = 4.62, HOLD = 5.86, GO = 6.50, LAND = 7.80, SPEED = 6400, CE = [0, 0, 900], ALL = 1873;
let Q = [], LOGO, HITS = [];
const FILM = {len: 9.8, load() {
  const r = rnd(41), F = place(380, 960, 590); LOGO = F;
  // where the ink of the start screen is
  const c = document.createElement('canvas'); c.width = W; c.height = H; const k = c.getContext('2d', {willReadFrequently: true}); k.fillStyle = '#fff'; k.font = '300 170px BCL'; HOME.forEach(p => k.fillText(p.c, p.x, p.y)); k.font = '400 64px BCR'; k.letterSpacing = 64 * .42 + 'px'; k.fillText('BETA 1.1', 960 - (k.measureText('BETA 1.1').width - 64 * .42) / 2, 739); const im = k.getImageData(0, 0, W, H).data, ink = []; for (let y = 400; y < 760; y++) for (let x = 560; x < 1360; x++) if (im[(y * W + x) * 4 + 3] > 120) ink.push([x, y]);
  // the 164 of the map, each with a bead of the name: from left to right, so that they leave without crossing
  const B = beads(164, F).sort((a, b) => a.x - b.x), M = MAP.map(m => ({m, k: m.x + (r() - .5) * 340})).sort((a, b) => a.k - b.k).map(q => q.m);
  for (let i = 0; i < ALL; i++) { const s = ink[Math.floor(r() * ink.length)], keep = i < 164, d = keep ? 1050 + 2300 * r() ** .8 : 720 + 3700 * r() ** .7, sx = mix(keep ? 90 : -160, keep ? 1830 : 2080, r()), sy = mix(keep ? 70 : -120, keep ? 1010 : 1200, r()), C = [(sx - 960) * d / D0, (sy - 540) * d / D0, d - D0], q = {i, keep, s: [s[0] - 960, s[1] - 540, 0], C, R: (keep ? 15 : 9 + 8 * r()) * (.55 + d / 3600), dl: .22 * r(), ph: [r() * 7, r() * 7, r() * 7], w: r(), gray: [.27 + .10 * r(), .33 + .10 * r(), .56 + .14 * r()]};
    if (keep) { q.m = M[i]; q.b = B[i]; q.col = q.m.base ? BLUE : GREEN; q.cd = .34 * r() + .12 * q.b.k / 5; q.gd = .30 * Math.hypot(q.b.x - 960, (q.b.y - 480) * 1.6) / 900 + .10 * r(); q.tw = (r() - .5) * 2; } else { const u = r(); q.out = u < .5 ? 0 : u < .82 ? 1 : 2; q.vx = (r() - .5) * 420; q.vz = (r() - .5) * 300; }
    q.h = P1.map(p => p + Math.hypot(C[0] - CE[0], C[1] - CE[1], C[2] - CE[2]) / SPEED); if (!keep) HITS.push(q.h[q.out]); Q.push(q); }
  HITS.sort((a, b) => a - b); },
  left(t) { let a = 0, b = HITS.length; while (a < b) { const m = a + b >> 1; HITS[m] <= t ? a = m + 1 : b = m; } return ALL - a; },
  post(t) { this.T = t; const site = ss(GO + .1, LAND, t), p = P1.reduce((a, x) => a + hump(x - .02, x + .03, x + .34, t), 0), fast = t > CLICK && t < 2.1 || t > CONV && t < LAND; return {n: t < CLICK ? 1 : t > LAND + .3 ? 1 : t > GO + .35 && t < LAND ? 14 : fast ? 8 : 5, sh: .62, bl: mix(.62, .0, site) + .16 * p, ca: mix(.0016, 0, site) + .004 * p, vg: mix(.55, 0, site), gr: mix(.045, 0, site), th: .62, tk: 1 - site}; },
  draw(t) {
    const dolly = mix(0, 330, ss(CLICK, CONV + .4, t)) * (1 - io(CONV - .1, CONV + 1.15, t)), push = 26 * ss(HOLD - .5, GO, t) * (1 - io(GO, LAND - .2, t)), kick = P1.reduce((a, p) => a + (t > p ? Math.exp(-(t - p) * 7) * Math.sin((t - p) * 34) : 0), 0);
    const home = io(CONV - .1, CONV + 1.15, t); setCam({p: [46 * Math.sin(t * .5) * ss(CLICK, 2, t) * (1 - home), 20 * Math.sin(t * .37 + 1) * ss(CLICK, 2, t) * (1 - home) + 7 * kick, -D0 + dolly + push + 16 * kick], foc: mix(mix(D0, 2500, ss(CLICK, 1.9, t)), D0 + 0, home), ap: 26 * ss(CLICK + .1, 1.7, t) * (1 - ss(CONV + .5, HOLD - .1, t))});
    glow(960, 505, 1150, 640, [.16, .23, .85], mix(.15, .26, ss(CLICK, 2, t)) * (1 - ss(GO, GO + .7, t)), 1.7);
    P1.forEach((p, i) => { const e = t - p; if (e > 0 && e < 1.1) { shell(CE, e * SPEED, [.40, .55, 1], [.55, .6, .8][i] * (1 - ss(.35, 1.05, e))); glow(960, 540, 520, 520, [.35, .5, 1], .5 * Math.exp(-e * 9), 2.4); } });
    // the start screen
    const br = lin(CLICK + .02, CLICK + .30, t); if (t < CLICK + .3) { name(i => ({...HOME[i], a: (1 - br) ** 1.5, b: 5 * br, g: 1 + 1.6 * hump(CLICK - .02, CLICK + .06, CLICK + .3, t)}), {refl: 1 - br}); startText((.72 + .28 * Math.cos(t * 2.4)) * (1 - br) ** 2, 5 * br); }
    const far = [], near = [], zc = 700;
    if (t > CLICK) for (const q of Q) { const e = oe(CLICK + q.dl * .5, CLICK + .5 + 1.5 + q.dl, t), dr = ss(CLICK, 2.4, t), sw = (1 - e) * 1.5 * (q.w - .5), wob = 26 * dr; let x = mix(q.s[0], q.C[0], e), y = mix(q.s[1], q.C[1], e), z = mix(q.s[2], q.C[2], e); const cs = Math.cos(sw * .6 * e * 4), sn = Math.sin(sw * .6 * e * 4), ox = x; x = x * cs - y * sn; y = ox * sn + y * cs; x += wob * Math.sin(t * .7 + q.ph[0]); y += wob * Math.sin(t * .6 + q.ph[1]) * .8; z += wob * Math.sin(t * .5 + q.ph[2]);
      let R = mix(1.5, q.R, ss(0, .75, e)), a = ss(CLICK, CLICK + .06, t), lit = .55 * (1 - ss(0, .8, e)) + .10, c = q.gray, fl = 0, fc = [1, 1, 1], halo = 0, site = 0, rf = 0;
      if (!q.keep) { const h = q.h[q.out], f = t - h; for (let j = 0; j < q.out; j++) fl += .75 * Math.exp(-Math.max(0, t - q.h[j]) * 11) * (t > q.h[j]); if (f > 0) { if (f > 1.15) continue; fc = [1, .20, .29]; fl = 1.55 * Math.exp(-f * 4.2); c = [.42, .10, .15]; y += .5 * 2500 * f * f - 90 * f; x += q.vx * f; z += q.vz * f; a *= 1 - ss(.35, 1.1, f); halo = 1.4 * (1 - ss(0, .5, f)); } else fc = [.62, .74, 1]; }
      else { let g = 0; q.h.forEach((h, j) => { const f = t - h; if (f > 0) { g += [.22, .33, .45][j] * ss(0, .18, f); fl += [.5, .7, 1.1][j] * Math.exp(-f * 8); R *= 1 + .5 * Math.exp(-f * 7) * (1 - Math.exp(-f * 40)); } }); c = q.gray.map((v, j) => mix(v, q.col[j], g)); lit = mix(lit, .42, g); fc = mix3([.8, .9, 1], q.col, .35).map(v => v * 1.15); halo = 1.7 * g;
        const k = io(CONV + q.cd, CONV + q.cd + .95, t); if (k > 0) { const bx = q.b.x - 960, by = q.b.y - 540, an = (1 - k) * k * 3.4 * (q.tw > 0 ? 1 : 1) , X = mix(x, bx, k), Y = mix(y, by, k); x = X * Math.cos(an) - Y * Math.sin(an) * .55; y = Y * Math.cos(an) + X * Math.sin(an) * .55; z = mix(z, 0, k) - 260 * Math.sin(PI * k); R = mix(R, 11.7, k); rf = ss(.8, 1, k); }
        const wv = t - (HOLD - .12 + (q.b.x - 160) / 1600 * .52); lit = mix(lit, .13, rf); lit += .55 * Math.exp(-((wv * 9) ** 2)); if (t > HOLD - .3) R *= 1 + .16 * Math.exp(-((wv * 9) ** 2));
        const f = io(GO + q.gd, GO + q.gd + .88, t); if (f > 0) { const mx = q.m.x - 960, my = q.m.y - 540, dx = mx - x, dy = my - y, bow = Math.sin(PI * f) * .16 * q.tw; x += dx * f - dy * bow; y += dy * f + dx * bow; z -= 330 * Math.sin(PI * f) * (.5 + .5 * Math.abs(q.tw)); R = mix(R, q.m.r, f); site = ss(.62, 1, f); lit *= 1 - .7 * f; halo *= 1 - f; rf *= 1 - ss(0, .25, f); if (!q.m.in) a *= 1 - ss(.72, .98, f); } if (t > LAND + .32) a *= 1 - ss(LAND + .34, LAND + .5, t); }
      if (rf > .01) far.push({x, y: 2 * 68 - y, z: z + 1, r: R, c, lit: lit * .6, a: a * rf * .16 * (1 - ss(66, 150, 136 - y)), base: q.m.base});
      (z < zc && t > 1.8 && t < CONV + .9 ? near : far).push({x, y, z, r: R, c, lit, a, fl, fc, halo, site, base: q.m ? q.m.base : 0}); }
    spheres(far);
    // the count: how many are left at this moment
    const ka = ss(1.72, 2.12, t) * (1 - ss(CONV + .16, CONV + .52, t)); if (ka > 0) { const n = this.left(this.T).toLocaleString('en-US'), pop = P1.reduce((a, p) => a + (t > p ? Math.exp(-(t - p) * 6) : 0), 0), end = ss(P1[2] + .52, P1[2] + .72, t), z = 330 * (1 + .035 * pop) * mix(.94, 1, o3(1.72, 2.6, t)) * mix(1, 1.05, ss(CONV + .1, CONV + .5, t)); text('bl', n, 960, 580 + (z - 330) * .3, z, {mono: .40, a: ka * .96, c: INK, glow: .8, gr: 34, add: .15, b: 14 * (1 - ss(1.72, 2.05, t)) + 12 * ss(CONV + .16, CONV + .5, t)});
      text('pm', 'WALLETS READ', 960, 668, 28, {ls: .52, a: ka * (1 - ss(P1[2] + .34, P1[2] + .52, t)), c: [.74, .80, 1]}); text('pm', 'STAYED ON THE MAP', 960, 668, 28, {ls: .52, a: ka * end, c: [.45, .95, .68]}); }
    if (near.length) spheres(near);
    // the name in light: it is under the beads, and it stays when they leave
    const na = t > HOLD - .3 ? 1 : 0; if (na > 0 && t < LAND + .7) { name(i => { const k = io5(GO + .10 + i * .035, GO + 1.12 + i * .035, t), a = LOGO[i], b = HUD[i]; return {x: mix(a.x, b.x, k), y: mix(a.y, b.y, k), s: mix(a.s, b.s, k), a: mix(.0, 1, ss(GO + .02 + i * .03, GO + .36 + i * .03, t)) * (1 - ss(LAND + .42, LAND + .66, t)), g: mix(.8, .5, k)}; }); }
    if (t < CLICK + .8) hand(t); },
  under(t) { if (t > GO) siteUnder(t, GO + .34); },
  over(t) { if (t > LAND) siteOver(t, LAND + .30, LAND + .62); }};
function mix3(a, b, k) { return a.map((v, i) => mix(v, b[i], k)); }
