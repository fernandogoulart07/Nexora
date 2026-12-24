// VÍDEO 1 · Mandy no Altcoinist, na estética do Altcoinist: preto, verde e branco, fonte Kanit
async function setup() {
  K = '#050706'; WH = '#ffffff'; G = '#38ff93'; B = '#0f7a48'; D = '#08301e'; DROPS = [20, 38]; TR = .006; FX.tr0 = 2082;
  const ds = async f => [...(await (await fetch(f)).text()).matchAll(/\sd="([^"]+)"/g)].map(m => m[1]); IC = new Path2D((await ds('assets/alt_icon.svg')).at(-1)); WM = (await ds('assets/alt_wordmark.svg')).map(d => new Path2D(d));
}
// névoa verde do site deles, respirando com o bumbo
const mist = (t, a = 1) => { for (const [x, y, z, p] of [[330, 300, 620, 0], [1620, 820, 720, 2], [1000, 1180, 560, 4]]) { const X = x + Math.sin(t * .7 + p) * 70, r = z * (1 + .08 * env('kick', t, .2)), g = c.createRadialGradient(X, y, 0, X, y, r); g.addColorStop(0, `rgba(56,255,147,${.17 * a})`); g.addColorStop(1, 'rgba(56,255,147,0)'); c.fillStyle = g; c.fillRect(-60, -60, W + 120, H + 120); } };
// 0–2 · a bola quica nas palavras: SOMEONE / FOUND THIS / AT $54K
scene(0, 2, 'cut', 0, t => {
  bg(K); mist(t); const i = Math.min(2, Math.floor(t / .5)), t0 = i * .5, h = TX.h, z = fit(h[i], 1640, 100, 430), y = 540 + z * CAP / 2 + 60, k = P(t, t0, .5), hit = Math.exp(-(t - t0) / .07) * Math.cos((t - t0) * 26);
  for (let q = 0; q < 4; q++) { const g = (t + q * .5) % 2 / 2; ring(960, 540, 200 + g * 1100, 3 * (1 - g), 'rgba(56,255,147,' + .3 * (1 - g) + ')'); }
  const wd = cl(100 + 25 * hit, 62, 125), zz = fit(h[i], 1640, wd, z); T(h[i], { y, s: zz, w: wd, sy: 1 - .22 * hit, sx: 1, c: i === 2 ? G : WH, f: (n, N) => { const e = i ? bk(P(t, t0 + Math.abs(n - (N - 1) / 2) * .012 - .02, .16)) : 1; return { sy: e, a: e > .02 ? 1 : 0 }; } });
  const top = y - z * CAP - 46, ju = t < 1.5 ? 4 * k * (1 - k) * 250 : ei(P(t, 1.5, .5)) * 900, sq = Math.exp(-(t - t0) / .05), by = top - ju + sq * 16; dot(960 + Math.sin(t * TAU) * 30, by, 46, t < 1 ? G : WH, 1 + .5 * sq, 1 - .4 * sq);
  if (t > 1.5) { const g = P(t, 1.5, .5); rr(960 - 3, by + 60, 6, 240 * g, 3, WH); }
});
// 2–4 · $54K → $663M: o verde enche a tela
scene(2, 4, 'cut', 0, t => {
  bg(K); mist(t); const u = t - 2, uq = TQ - 2, pf = x => { const st = Math.floor(x / .125) * .125; return cl(st + .125 * eo(P(x, st, .1))); }, pr = pf(u), lv = Math.exp(mix(Math.log(54), Math.log(663000), pf(uq))), done = u >= 1, v = done ? TX.peak : lv < 1000 ? '$' + Math.round(lv) + 'K' : '$' + (lv < 10000 ? (lv / 1000).toFixed(1).replace('.', TX.sep === ',' ? '.' : ',') : Math.round(lv / 1000)) + 'M';
  const yy = mix(H + 20, -80, Math.pow(pr, 1.25)), wave = x => yy + Math.sin(x * .006 + t * 9) * 26 * (1 - pr) - env('lead', t, .1) * 14 * (1 - pr);
  const fillG = () => { c.beginPath(); c.moveTo(-60, H + 60); for (let x = -60; x <= W + 60; x += 40) c.lineTo(x, done ? -60 : wave(x)); c.lineTo(W + 60, H + 60); c.closePath(); };
  const s2 = u >= 1.5 ? TX.x : v, h = done ? Math.exp(-((u - 1) % .5) / .09) : env('hat', t, .05) * .3, wd = done ? cl(125 - 40 * h, 62, 125) : mix(70, 112, pr), z = Math.min(fit(s2, 1700, wd), done ? 560 : 430), y = 540 + z * CAP / 2;
  const tx = q => T(s2, { y, s: z, w: wd, c: q, sy: 1 + .22 * h * (done ? 1 : .3) });
  tx(WH); c.fillStyle = G; fillG(); c.fill(); c.save(); fillG(); c.clip(); tx(K);
  if (done) for (const b of [1, 1.5]) for (let i = 0; i < 36; i++) { const a = i / 36 * TAU, q = P(u, b, .5); if (u < b || q >= 1 || Math.abs(Math.sin(a)) < .42 || (Math.sin(a) > 0 && Math.abs(Math.cos(a)) < .93 && 540 + Math.sin(a) * (380 + eo(q) * 330) * .92 > 900)) continue; const r0 = 380 + eo(q) * 330; at(960 + Math.cos(a) * r0 * 1.7, 540 + Math.sin(a) * r0 * .92, 1, Math.atan2(Math.sin(a) * .92, Math.cos(a) * 1.7), () => rr(-60, -9, 130 * (1 - q), 18, 9, i % 3 ? K : WH)); }
  c.restore(); note(TX.cap, 1006, yy < 970 ? K : WH, P(u, .05, .2), W / 2, .5, 52);
});
// 4–6 · a comunidade: a bola vira muitas
scene(4, 6, 'circ', .42, t => {
  bg(K); const u = t - 4, Q = [G, B, WH, G, D]; let n = 0;
  for (let j = 0; j < 9; j++) for (let i = 0; i < 16; i++) { n++; const x = 60 + i * 120, y = 60 + j * 120, inT = Math.abs(y - 540) < 290 && x > 100 && x < 1820; if (inT) continue; const d = Math.hypot(x - 960, (y - 540) * 1.2), a = d / 2600, k = bk(P(u, a, .28)), hx = env('hat', t - rnd(n) * .1, .07), kk = env('kick', t - d / 6000, .12); const r = k * (20 + 15 * rnd(n) + 13 * (n % 2 ? kk : hx)); n % 7 === 3 ? at(x, y, k, Math.floor(u * 2 + rnd(n)) * Math.PI / 2 + eo(P(u % .5, 0, .3)) * Math.PI / 2, () => rr(-28, -28, 56, 56, 6, Q[n % 5])) : dot(x, y, r, Q[n % 5]); }
  TX.com.forEach((s, i) => { const wd = cl(98 + 16 * env(i ? 'clap' : 'kick', t, .13), 62, 125), z = Math.min(fit(s, 1600, 100), 268), zz = Math.min(z, fit(s, 1700, wd)); line(s, { y: 505 + i * 262, s: zz, w: wd, c: i ? G : WH }, t, 4.02 + i * .5 - (i ? .04 : 0)); });
});
// 6–10 · quatro achados, um por segundo
const SH = [
  (t, u) => { const a = Math.sin(u * TAU) * .34 * Math.exp(-u * .6), k = eo(P(u, 0, .35)); at(0, -720 + 180 * k, 1, a, () => { c.strokeStyle = WH; c.lineWidth = 74; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, -300); c.lineTo(0, 700); c.arc(-170, 700, 170, 0, Math.PI * .98); c.stroke(); dot(-340, 640 - 0, 74 + 20 * env('kick', t, .12), G); ring(0, 160, 74, 40, G); }); },
  (t, u) => { const k = eo(P(u, 0, .3)), s = eo(P(u, .5, .3)); c.lineCap = 'round'; c.strokeStyle = WH; c.lineWidth = 26; for (const q of [-1, 1]) { c.beginPath(); c.moveTo(-60, 0); c.lineTo(-60 + 330 * s, q * 230 * s); c.stroke(); q > 0 ? at(-60 + 330 * s, 230 * s, s, 0, () => rr(-88, -88, 176, 176, 22, '#0f7a48')) : dot(-60 + 330 * s, -230 * s, s * (92 + 26 * env('hat', t, .08)), G); } at(-60, 0, k * (1 + .12 * env('kick', t, .12)), Math.PI / 4 + (1 - k) * 3 + s * Math.PI / 2, () => rr(-150, -150, 300, 300, 26, WH)); },
  (t, u) => { const k = bk(P(u, 0, .34)), Q = [WH, B, K, WH, B, K]; c.lineCap = 'butt'; c.strokeStyle = WH; c.lineWidth = 26; const e = eo(P(u, 0, .25)); c.beginPath(); c.moveTo(-560, 420); c.lineTo(-560 + 480 * e, 420 - 380 * e); c.stroke(); for (let i = 0; i < 6; i++) { const l = eo(P(u, .18 + i * .03, .4)) * (620 + 130 * env(i % 2 ? 'hat' : 'stab', t, .1)); at(80, 30, 1, -.22 + i * .13, () => { c.fillStyle = Q[i]; c.beginPath(); c.moveTo(0, -4); c.lineTo(l, -34); c.lineTo(l, 34); c.lineTo(0, 4); c.fill(); }); } at(0, 40, k * (1 + .06 * env('kick', t, .12)), (1 - k) * -1.4, () => { c.fillStyle = K; c.lineJoin = 'round'; c.strokeStyle = K; c.lineWidth = 50; c.beginPath(); c.moveTo(0, -270); c.lineTo(290, 220); c.lineTo(-290, 220); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = G; c.lineWidth = 18; c.beginPath(); c.moveTo(0, -180); c.lineTo(212, 176); c.lineTo(-212, 176); c.closePath(); c.stroke(); }); },
  (t, u) => { const k = bk(P(u, 0, .36)), kk = env('kick', t, .13); at(0, 20, [k * (1 + .14 * kk), k * (1 - .12 * kk)], Math.sin(u * TAU) * .1, () => { c.fillStyle = G; c.beginPath(); for (let i = 0; i <= 72; i++) { const a = i / 72 * TAU, r = 270 + 26 * Math.sin(a * 3 + 1) + 16 * Math.sin(a * 5 + t * 5); c.lineTo(Math.cos(a) * r * .88, Math.sin(a) * r * 1.16); } c.fill(); for (let i = 0; i < 11; i++) { const a = i * 2.4, r = 58 * Math.sqrt(i + .4); at(Math.cos(a) * r * .8, Math.sin(a) * r * 1.05, 1, a * 1.7, () => rr(-24, -9, 48, 18, 9, K)); } }); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + .2, q = P((u % .5), 0, .5), r = 340 + 90 * eo(q); dot(Math.cos(a) * r * .95, 20 + Math.sin(a) * r, 19 * (1 - q) * k, i % 2 ? B : WH); } }];
const SK = [['#08301e', '#ffffff', '#38ff93', 'circ'], ['#050706', '#ffffff', '#38ff93', 'left'], ['#38ff93', '#050706', '#ffffff', 'cols'], ['#050706', '#ffffff', '#38ff93', 'down']];
for (let i = 0; i < 4; i++) scene(6 + i, 7 + i, SK[i][3], .3, t => {
  const u = t - 6 - i, f = FX.finds[i], [q, tq, aq] = SK[i], L = i % 2 === 0, x0 = L ? 110 : 800; bg(q); at([1640, 390, 1540, 375][i], 540, [.86, 1, .94, .92][i], 0, () => SH[i](t, u));
  const wd = cl(104 + 21 * env('clap', t, .14) - 20 * (1 - eo(P(u, 0, .3))), 62, 125), m = num(FX.finds[i].x * eo(P(TQ - 6 - i, .02, .42))) + '×', full = num(f.x) + '×', z = Math.min(fit(full, 980, wd), 400);
  line(f.s, { x: x0, y: 330, s: fit(f.s, 900, 100, 190), w: 100, al: 0, c: tq }, t, 6 + i, .015); T(m, { x: x0 - 8, y: 690, s: z, w: wd, al: 0, c: aq });
  const k = eo(P(u, .12, .4)), a0 = T(f.a, { x: x0, y: 850, s: 104, w: 100, al: 0, c: tq }), x1 = x0 + a0 + 26, x2 = x1 + 150 * k; c.strokeStyle = tq; c.lineWidth = 13; c.lineCap = 'butt'; c.lineJoin = 'miter'; if (k > .05) { c.beginPath(); c.moveTo(x1, 813); c.lineTo(x2 - 8, 813); c.stroke(); c.beginPath(); c.moveTo(x2 - 34, 781); c.lineTo(x2, 813); c.lineTo(x2 - 34, 845); c.stroke(); } T(f.b, { x: x1 + 176, y: 850, s: 104, w: 100, al: 0, c: tq, f: pop(t, 6 + i + .2, .26, .03) }); note(TX.mc, 916, tq, .9, x0 + 3, 0, 42);
});
// 10–12 · o equalizador dos achados
scene(10, 12, 'up', .3, t => {
  bg(K); mist(t, .7); const u = t - 10, A = [{ s: '$PONS', x: 12214 }, ...FX.finds.slice().sort((a, b) => b.x - a.x)], cw = 300, gp = 36, x0 = (W - (cw * 5 + gp * 4)) / 2;
  line(TX.wall, { y: 178, s: fit(TX.wall, 1640, 110, 128), w: 110, c: WH }, t, 10.02, .012);
  A.forEach((f, i) => { const src = ['kick', 'clap', 'bass', 'stab', 'hat'][i], hh = cl((Math.log10(f.x) - 2.35) / 1.75), e = env(src, t, .16), n = 15, on = n * (hh * .72 + .17 * e) * eo(P(u, .06 + i * .06, .5)), x = x0 + i * (cw + gp); for (let j = 0; j < n; j++) { const y = 846 - j * 37; rr(x, y - 28, cw, 28, 6, j < on ? (j > on - 1.6 ? WH : G) : '#10201a'); } const ty = 846 - Math.ceil(Math.max(on, 1)) * 37 - 16; T(num(f.x) + '×', { x: x + cw / 2, y: ty, s: fit('12,214×', cw, 92), w: 92, c: WH }); T(f.s, { x: x + cw / 2, y: 918, s: fit(f.s, cw - 10, 92, 62), w: 92, c: WH }); });
  TX.fine.forEach((s, i) => note(s, 978 + i * 42, i ? '#9db3a8' : WH, P(u, .1, .2)));
});
// 12–14 · usuários: o crescimento mês a mês (dados públicos)
scene(12, 14, 'cols', .4, t => {
  bg(G); const u = t - 12, U = FX.users, n = U.length, w = W / n; let v = 0; U.forEach((q, i) => { const k = bk(P(u, i * .0625, .26), 1.4), h = q / 24729 * 640 * k + 26 * env(i % 2 ? 'kick' : 'hat', t - i * .004, .1) * k; rr(i * w + 7, H - h, w - 14, h + 40, 14, i === n - 1 ? WH : K); if (k > .4) v = q; });
  const s = num(U[0] + (24729 - U[0]) * io(P(TQ - 12, .05, 1.2))), wd = cl(100 + 25 * env('kick', t, .13), 62, 125); T(s, { x: 90, y: 330, s: Math.min(fit('24,729', 1060, wd), 330), w: wd, al: 0, c: K }); line(TX.users, { x: 98, y: 462, s: fit(TX.users, 900, 100, 108), w: 100, al: 0, c: K }, t, 12.12); note(TX.met, 72, K, .9, 98, 0, 36);
});
// 14–16 · trades: fita de ordens
scene(14, 16, 'left', .3, t => {
  bg(K); const u = t - 14; for (let r = 0; r < 9; r++) { const d = r % 2 ? 1 : -1, beat = Math.floor(u / .25), mv = (beat + eo(P(u % .25, 0, .22))) * 150 * d + r * 90; for (let i = -3; i < 14; i++) { const w = 90 + rnd(r * 31 + i) * 130, x = ((i * 200 + mv) % 3400 + 3400) % 3400 - 700, e = env('hat', t - rnd(i + r) * .1, .08); rr(x, 34 + r * 116, w + 24 * e, 72, 36, (i + r) % 3 === 0 ? G : (i + r) % 3 === 1 ? '#08301e' : '#0f7a48'); } }
  const s = num(FX.tr0 + (TX.tr - FX.tr0) * eo(P(TQ - 14, 0, .9))), wd = cl(108 + 17 * env('clap', t, .14), 62, 125), k = bk(P(u, .02, .3)); at(960, 540, [k, k], 0, () => { rr(-870, -285, 1740, 570, 60, WH); T(s, { x: 0, y: 60, s: Math.min(fit('215,467', 1560, wd), 400), w: wd, c: K }); T(TX.trades, { x: 0, y: 224, s: 92, w: 118, c: B }); });
});
// 16–18 · volume
scene(16, 18, 'circ', .34, t => {
  bg(K); const u = t - 16, kk = env('kick', t, .16); for (let i = 7; i >= 0; i--) { const r = (300 + i * 135) * eo(P(u, i * .03, .5)) + 26 * env('kick', t - i * .035, .13); dot(960, 520, r, i % 2 ? K : i % 4 === 0 ? G : B); } ring(960, 520, 405 * bk(P(u, 0, .34)) + 28 * kk, 16, WH); dot(960, 520, 400 * bk(P(u, 0, .34)) + 28 * kk, K);
  const wd = cl(92 + 20 * kk, 62, 125); T(TX.vol, { y: 572, s: Math.min(fit(TX.vol, 760, wd), 260), w: wd, c: G, f: pop(t, 16.03, .3, .025) }); line(TX.volL, { y: 690, s: fit(TX.volL, 460, 110, 96), w: 110, c: WH }, t, 16.3); at(960, 1024, 1, 0, () => { rr(-390, -40, 780, 62, 31, WH); note(TX.met, 3, K, 1, 0, .5, 36); });
});
// 18–20 · quebra: só a bola
scene(18, 20, 'cut', 0, t => {
  bg(K); const u = t - 18, s = u < 1 ? TX.now : TX.in, a = u < 1 ? 18 : 19, q = P(t, a, 1), sh = env('clap', t, .05), wd = mix(62, 125, io(q)), z = fit(TX.in.length > TX.now.length ? TX.in : TX.now, 1500, 125), out = u > 1.8 ? 1 - ei(P(u, 1.8, .18)) : 1; if (u < 1.98) T(s, { y: 540 + z * CAP / 2, s: z * out, w: wd, c: u < 1 ? WH : G, sy: 1 + .16 * sh, f: i => ({ y: (rnd(i + Math.floor(t * 30)) - .5) * .07 * q * sh }) });
  dot(960, 860, (16 + 26 * u / 2 + 24 * sh) * (u > 1.8 ? 1 + 0 : 1), u < 1 ? G : WH); ring(960, 860, 60 + (u % .5) * 900, 4 * (1 - (u % .5) * 2), 'rgba(246,247,242,.5)'); ring(960, 860, 60 + ((u + .25) % .5) * 900, 4 * (1 - ((u + .25) % .5) * 2), 'rgba(56,255,147,.5)');
});
// 20–22 · MANDY
const rays = (x, y, n, q, r0) => { c.fillStyle = q; for (let i = 0; i < n; i++) { const a = i / n * TAU + r0; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * 1900, y + Math.sin(a) * 1900); c.lineTo(x + Math.cos(a + Math.PI / n) * 1900, y + Math.sin(a + Math.PI / n) * 1900); c.fill(); } };
const stepRot = t => (Math.floor(t / .5) + eo(P(t % .5, 0, .3))) * .13;
scene(20, 22, 'circ', .4, t => {
  bg(G); const u = t - 20; rays(960, 640, 12, '#62ffab', stepRot(t)); for (let i = 0; i < 4; i++) { const q = (u + i * .5) % 2 / 2; ring(960, 640, 260 + q * 1000, 34 * (1 - q), WH); }
  const N = 'MANDY', kk = env('kick', t, .13), wd = cl(100 + 18 * kk, 62, 125), z = fit(N, 1840, 118); T(N, { y: 700, s: Math.min(z, 640), w: wd, c: K, sy: 1.52, f: i => { const e = bk(P(u, i * .06, .34)), b = env(['kick', 'stab', 'clap', 'bass', 'lead'][i], t, .13); return { sy: e * (1 + .14 * b), y: 0, a: e > .02 ? 1 : 0 }; } });
  const e = bk(P(u, .04, .36), 1.3); dance('party', u, 960, 1080 + 150 + (1 - e) * 900, 900 * (1 + .02 * kk));
});
// 22–24 · SENDS SIGNALS
scene(22, 24, 'right', .3, t => {
  bg(K); mist(t); const u = t - 22, x = 520, y = 470, kk = env('kick', t, .13); for (let i = 0; i < 8; i++) { const q = ((u * 1.0 + i * .25) % 2) / 2, r = 330 + q * 1500; c.strokeStyle = i % 2 ? G : B; c.lineWidth = 46 * (1 - q) + 4; c.lineCap = 'round'; c.beginPath(); c.arc(x, y, r, -.62, .62); c.stroke(); } dot(x, y + 60, 400 + 26 * kk, G);
  dance('claps', u, x, 1080 + 196, 1210 * (1 + .02 * kk)); TX.sends.forEach((s, i) => { const wd = cl(100 + 18 * env(i ? 'clap' : 'kick', t, .13), 62, 125), z = Math.min(fit(s, 830, 118), 300), a = 22 + i * .5; if (t < a - .02) return; const k = bk(P(t, a - .02, .24), 1.5); at(1010, 520 + i * 270, 1, 0, () => { c.save(); rr(-40, -z * CAP - 44, (adv(s, wd, 900, TR) * z + 84) * eo(P(t, a - .02, .22)), z * CAP + 88, 26, i ? WH : G); T(s, { x: 0, y: 0, s: z, w: wd, al: 0, c: K, f: pop(t, a, .22, .018) }); c.restore(); }); });
});
// 24–28 · os cartões no Altcoinist
const card = (t, i, y, a) => { const th = i % 2, x = 130, w = 880, h = 190, k = bk(P(t, a, .3), 1.4); at(x + w / 2, y + h / 2, [k, k], (1 - k) * -.12, () => { c.translate(-w / 2, -h / 2); rr(-3, -3, w + 6, h + 6, 37, '#1f5a3e'); rr(0, 0, w, h, 34, '#0c1410'); c.save(); c.beginPath(); c.arc(98, h / 2, 64, 0, TAU); c.closePath(); c.fillStyle = th ? WH : G; c.fill(); c.clip(); mandy('wave', 20, 104, h / 2 + 545, 640); c.restore();
  T('MANDY', { x: 190, y: 62, s: 40, w: 108, al: 0, c: WH }); const l = th ? TX.thesis : TX.scan, lw = adv(l, 100, 900, 0) * 28 + 40; rr(w - lw - 34, 30, lw, 44, 22, th ? WH : G); T(l, { x: w - 34 - lw / 2, y: 62, s: 28, w: 100, tr: 0, c: K });
  T('$', { x: 190, y: 124, s: 62, w: 100, al: 0, c: G }); for (let j = 0; j < 6; j++) { const g = .82 + .18 * env('hat', t - j * .02, .08); rr(236 + j * 52, 124 - 44 * g, 44, 44 * g, 8, G); } note(th ? TX.thesisL : TX.scanL, 166, '#a9bdb3', 1, 190, 0, 32);
  const sx = 672; c.strokeStyle = th ? WH : G; c.lineWidth = 9; c.lineJoin = 'round'; c.lineCap = 'round'; if (!th) { const e = eo(P(t, a + .1, .5)); ring(sx + 100, 118, 34, 9, G); c.beginPath(); c.moveTo(sx + 84, 119); c.lineTo(sx + 84 + 12 * cl(e * 2), 119 + 12 * cl(e * 2)); if (e > .5) c.lineTo(sx + 96 + 22 * (e * 2 - 1), 131 - 26 * (e * 2 - 1)); c.stroke(); } else for (let j = 0; j < 3; j++) rr(sx + 20, 90 + j * 22, (150 - j * 34) * eo(P(t, a + .1 + j * .06, .3)), 10, 5, WH); }); };
scene(24, 28, 'cols', .4, t => {
  bg(K); const u = t - 24, kk = env('kick', t, .13); rays(1450, 640, 12, '#08180f', -stepRot(t)); dot(1450, 620, 430 + 30 * kk, G); ring(1450, 620, 500 + 20 * env('clap', t, .14), 16, WH);
  c.save(); c.beginPath(); c.rect(60, 236, 1040, 850); c.clip(); const n = 7; for (let i = 0; i < n; i++) { const a = 24.25 + i * .5; if (t < a) continue; let off = 0; for (let j = i + 1; j < n; j++) off += eo(P(t, 24.25 + j * .5 - .05, .3)); const y = 810 - Math.min(i, 0) - off * 214; if (y > -200) card(t, i, y, a); } c.restore();
  const ow = T(TX.on, { x: 130, y: 178, s: 150, w: 100, al: 0, c: WH, f: pop(t, 24.02, .24) }); const k = eo(P(u, .06, .36)); c.save(); c.beginPath(); c.rect(130 + ow, 0, 900 * k, 230); c.clip(); const iz = 122 * (1 + .1 * kk); icon(130 + ow + 108, 126, iz, G); mark(130 + ow + 190, 126, Math.min(86, (1090 - 190 - 130 - ow) / 680 * 86), WH); c.restore();
  dance(u < 2 ? 'pump' : 'party', u, 1450, 1080 + 196, 1230 * (1 + .02 * kk)); note(TX.ill, 1056, WH, .9, 132, 0, 30);
});
// 28–30 · 757 lidos, 21 passaram
const keep = new Set(); (() => { let i = 1; while (keep.size < 21) { keep.add(Math.floor(rnd(i * 3.7) * 757)); i++; } })();
scene(28, 30, 'left', .3, t => {
  bg(K); const u = t - 28, C = 33, sz = 33, x0 = 800, y0 = 110, sw = io(P(u, .4, 1.0)) * (C + 2), pn = u >= 1.4; let seen = 0; for (let i = 0; i < 757; i++) { const X = i % C, Y = Math.floor(i / C), k = bk(P(u, X * .006 + Y * .008, .2)), done = X < sw, kp = keep.has(i); if (done) seen++; const px = x0 + X * sz, py = y0 + Y * 37.5, e = done && kp ? 1 + .9 * bk(P(u, 1.4 + rnd(i) * .1, .25)) + .4 * env('kick', t, .12) : 1; if (done && !kp) rr(px - 4, py - 4, 8, 8, 2, '#234435'); else if (!kp || !done) rr(px - 10 * k, py - 10 * k, 20 * k, 20 * k, 5, WH); }
  for (const i of keep) { const X = i % C, Y = Math.floor(i / C); if (X < sw) dot(x0 + X * sz, y0 + Y * 37.5, 11 + 13 * bk(P(u, 1.4 + rnd(i) * .1, .25)) + 6 * env('kick', t, .12), G); } if (u > .4 && u < 1.42) rr(x0 + sw * sz - 26, 60, 10, 960, 5, G);
  TX.first.forEach((s, i) => line(s, { x: 90, y: 230 + i * 128, s: Math.min(fit(TX.first[0], 620, 92), 150), w: 92, al: 0, c: WH }, t, 28.02 + i * .1)); const wd = cl(100 + 20 * env('clap', t, .14), 62, 125), v = pn ? num(FX.pass) : num(757 * eo(P(TQ - 28, .1, .5))); T(v, { x: 84, y: 760, s: pn ? 440 : Math.min(fit('757', 600, wd), 320), w: pn ? Math.min(wd, 112) : wd, al: 0, c: pn ? G : WH }); T(pn ? TX.pass : TX.read, { x: 92, y: 880, s: fit(pn ? TX.pass : TX.read, 600, 100, 92), w: 100, al: 0, c: pn ? G : WH }); note(TX.rad, 985, '#9db3a8', 1, 94, 0, 36);
});
// 30–34 · as quatro checagens
const CK = [['#38ff93', '#050706', '#ffffff', 'up'], ['#050706', '#ffffff', '#38ff93', 'right'], ['#08301e', '#ffffff', '#38ff93', 'down'], ['#050706', '#ffffff', '#38ff93', 'circ']];
for (let i = 0; i < 4; i++) scene(30 + i, 31 + i, CK[i][3], .28, t => {
  const u = t - 30 - i, [q, tq, aq, _] = CK[i], L = i % 2 === 0, cx = L ? 1520 : 400, kk = env('kick', t, .12), ch = P(u, .46, .2), k = bk(P(u, 0, .3)); bg(q); for (let j = 0; j < 3; j++) ring(cx, 540, 330 + j * 34 + 26 * eo(P(u, .5, .4)), 14 * (1 - P(u, .5, .4)) * (u > .5), tq);
  at(cx, 540, k * (1 + .06 * kk) * (1 + .12 * Math.exp(-Math.max(0, u - .5) / .08) * (u > .5)), 0, () => { dot(0, 0, 300, aq === q ? WH : aq); c.strokeStyle = K; c.lineWidth = 78; c.lineCap = 'round'; c.lineJoin = 'round'; if (ch > 0) { c.beginPath(); c.moveTo(-130, 10); const a = cl(ch * 2.6), b = cl((ch - .38) * 1.62); c.lineTo(-130 + 90 * a, 10 + 95 * a); if (b > 0) c.lineTo(-40 + 180 * b, 105 - 205 * b); c.stroke(); } else for (let j = 0; j < 3; j++) dot((j - 1) * 92, -26 * Math.max(0, Math.sin((u * 5 - j * .3) * TAU / 2)), 28, K); });
  const x0 = L ? 110 : 860, w2 = TX.checks[i], z = Math.min(...w2.map(s => fit(s, 950, 108)), 250); w2.forEach((s, j) => { const wd = cl(100 + 8 * env(j ? 'clap' : 'kick', t, .14), 62, 125); line(s, { x: x0, y: 540 + (j ? z * CAP + 26 : -26), s: z, w: wd, al: 0, c: tq }, t, 30 + i + j * .1, .014); });
});
// 34–38 · subida: palavras do tamanho da tela
const fill = (s, t, a, q, tq, d = .3) => { bg(q); const k = eo(P(t, a, d)), wd = mix(62, 118, k), z = 1 / adv(s, wd, 900, TR) * 1800, ac = /[ÁÂÃÀÉÊÍÓÔÕÚ]/.test(s), hh = ac ? 725 : 930; T(s, { y: 540 + 465, s: z, w: wd, sy: hh / (z * CAP) * (.2 + .8 * bk(P(t, a, .22), 1.2)) * (1 - .0), c: tq, r: 0 }); };
[[34, 34.5, '#38ff93', '#050706'], [34.5, 35.5, '#050706', '#38ff93'], [35.5, 36, '#ffffff', '#050706']].forEach(([a, b, q, tq], i) => scene(a, b, 'cut', 0, t => { fill(TX.build[i], t, a, q, tq, .34); }));
scene(36, 37, 'cut', 0, t => { fill(TX.be[0], t, 36, D, WH, .5); const e = env('clap', t, .05); for (let i = 0; i < 4; i++) dot([70, 1850, 70, 1850][i], [40, 40, 1040, 1040][i], 22 + 22 * e, G); });
scene(37, 37.5, 'cut', 0, t => { bg(G); TX.be.slice(1).forEach((s, i) => { const a = 37 + i * .25; if (t < a) return; const k = eo(P(t, a, .2)), wd = mix(70, 112, k), z = fit(s, 1760, wd), hh = 440; T(s, { y: 500 + i * 510, s: z, w: wd, sy: hh / (z * CAP) * k, c: i ? WH : K }); }); });
scene(37.5, 38, 'cut', 0, t => { bg(K); const u = P(t, 37.5, .5); dot(960, 540, 90 * (1 - eo(u * .8)) + 18 + 10 * Math.sin(t * 90) * u, G); for (let i = 0; i < 20; i++) { const a = i / 20 * TAU, r = mix(1100, 60, ei(u) * .6 + u * .4); at(960 + Math.cos(a) * r, 540 + Math.sin(a) * r, 1, a, () => rr(-40, -4, 80, 8, 4, i % 2 ? WH : G)); } });
// 38–fim · convite
scene(38, 99, 'circ', .42, t => {
  bg(G); const u = t - 38, kk = env('kick', t, .13), cp = env('clap', t, .14); rays(430, 700, 12, '#62ffab', stepRot(Math.min(t, 44.4))); for (let i = 0; i < 3; i++) { const q = (u + i * .5) % 1.5 / 1.5; if (t < 44.6) ring(430, 640, 300 + q * 900, 26 * (1 - q), WH); }
  // confete geométrico a cada compasso
  for (const b of [38, 40, 42, 44]) { const q = t - b; if (q < 0 || q > 1.5) continue; for (let i = 0; i < 34; i++) { const a = -Math.PI * (.08 + .84 * rnd(i + b)), v = 900 + 900 * rnd(i * 3 + b), x = 1330 + Math.cos(a) * v * q * .75, y = 860 + Math.sin(a) * v * q + 1250 * q * q; at(x, y, 1 - P(q, 1.1, .4), q * 6 * (rnd(i) - .5) * 3, () => { const C = [WH, K][i % 3 ? 0 : 1]; i % 2 ? rr(-15, -15, 30, 30, 4, C) : dot(0, 0, 16, C); }); } }
  const e = bk(P(u, .02, .4), 1.2), pose = u < 2 ? 'wave' : 'point', pu = u < 2 ? u : u - 2, z = u >= 2 ? 1 + .06 * Math.exp(-(u - 2) / .08) : 1; dot(430, 640, 390 * e + 24 * kk, K); mandy(pose, pu * 24 + 6, pose === 'point' ? 480 : 470, 1080 + 560 + (1 - e) * 1000, 1640 * z * (1 + .008 * kk));
  const x0 = 850, mw = 960; TX.cta.forEach((s, i) => { const wd = cl(102 + 16 * (i ? cp : kk), 62, 125), zz = Math.min(fit(s, mw, 118), 290); line(s, { x: x0, y: 300 + i * 232, s: zz, w: wd, al: 0, c: K }, t, 38.04 + i * .12); });
  const k = eo(P(u, .5, .4)); c.save(); c.beginPath(); c.rect(x0 - 20, 560, 1100 * k, 180); c.clip(); const ow = T(TX.on, { x: x0, y: 700, s: 120, w: 100, al: 0, c: K }); icon(x0 + ow + 82, 659, 108 * (1 + .1 * kk), K); mark(x0 + ow + 156, 659, Math.min(86, (mw - ow - 156) / 680 * 86), K); c.restore();
  const bb = bk(P(u, 1, .34)), pr = Math.exp(-Math.max(0, t - 40) / .1) * (t >= 40), bw = adv(TX.btn, 108, 900, 0) * 84 + 190; at(x0 + bw / 2, 858, bb * (1 + .045 * kk) * (1 - .1 * pr), 0, () => { rr(-bw / 2, -74, bw, 148, 74, K); T(TX.btn, { x: -30, y: 29, s: 84, w: 108, tr: 0, c: G }); c.strokeStyle = G; c.lineWidth = 13; c.lineCap = 'round'; c.lineJoin = 'round'; const ax = bw / 2 - 74 + 9 * kk; c.beginPath(); c.moveTo(ax - 20, -22); c.lineTo(ax + 4, 0); c.lineTo(ax - 20, 22); c.stroke(); });
  if (t > 40) { const q = P(t, 40, .5); if (q < 1) ring(x0 + bw / 2 + 60, 868, 60 + 330 * eo(q), 16 * (1 - q), WH); }
  if (t > 39.2) { const m = io(P(t, 39.2, .7)), out = ei(P(t, 40.5, .5)), cx = mix(2000, x0 + bw / 2 + 60, m) + out * 900, cy = mix(1150, 868, m) + out * 400; at(cx, cy, 1.7 * (1 - .2 * pr), -.12, () => { c.fillStyle = WH; c.strokeStyle = K; c.lineWidth = 5; c.lineJoin = 'round'; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 46); c.lineTo(11, 36); c.lineTo(19, 54); c.lineTo(28, 50); c.lineTo(20, 33); c.lineTo(34, 32); c.closePath(); c.fill(); c.stroke(); }); }
  note(TX.risk, 1018, K, P(u, 2, .3), x0, 0, Math.min(36, fit(TX.risk, 1010, 100, 99, 600, .004))); 
});
