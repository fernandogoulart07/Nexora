// 1 · GM. WHILE YOU SLEPT: o que o TOP 10 AO VIVO fez na madrugada (radar/top10.json do branch de estado, 21/12 22:00 → 22/12 09:27 UTC):
// 219 scans, 29 entradas, 32 saídas, 1 token barrado porque o dev vendeu (00:30 UTC), 7 limpos na lista às 09:27 UTC.
const RGB = a => `rgb(${a.map(Math.round).join(',')})`, L3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
const dawn = b => b < 2 ? .8 : b < 24 ? .03 + .3 * io(sg(b, 6, 24)) * (b < 19 ? 1 : .3) : mix(.12, 1, io(sg(b, 23.8, 27.5)));
BG = (c, t, b) => { const k = dawn(b), g = c.createLinearGradient(0, 0, 0, 780);
  g.addColorStop(0, RGB(L3([2, 3, 14], [20, 30, 92], k))); g.addColorStop(.5, RGB(L3([5, 9, 38], [104, 50, 128], k))); g.addColorStop(.82, RGB(L3([10, 20, 72], [240, 104, 84], k))); g.addColorStop(1, RGB(L3([18, 34, 108], [255, 196, 104], k)));
  c.fillStyle = g; c.fillRect(0, 0, W, 782);
  for (let i = 0; i < 230; i++) { const a = (1 - k) * (.25 + .75 * hash(i + 7)) * (.65 + .35 * Math.sin(t * 3 + i)); c.fillStyle = `rgba(214,226,255,${a.toFixed(3)})`; const r = .8 + 1.9 * hash(i + 3) ** 3; c.beginPath(); c.arc((hash(i) * 1990 + t * 5) % 1960 - 20, hash(i + 100) * 700, r, 0, T2); c.fill(); }
  const sy = mix(1010, 575, k), sun = c.createRadialGradient(960, sy, 60, 960, sy, 900); sun.addColorStop(0, `rgba(255,226,160,${(.95 * k).toFixed(3)})`); sun.addColorStop(.25, `rgba(255,150,90,${(.42 * k).toFixed(3)})`); sun.addColorStop(1, 'rgba(255,90,90,0)'); c.fillStyle = sun; c.fillRect(0, 0, W, 782);
  if (sy < 990) { c.save(); c.beginPath(); c.rect(0, 0, W, 780); c.clip(); const d = c.createLinearGradient(0, sy - 210, 0, sy + 210); d.addColorStop(0, '#fff6d8'); d.addColorStop(1, '#ff9a5c'); c.fillStyle = d; c.beginPath(); c.arc(960, sy, 210, 0, T2); c.fill(); c.restore(); }
  for (let q = 0; q < 3; q++) { c.fillStyle = RGB(L3([[7, 12, 44], [5, 9, 32], [3, 5, 20]][q], [[112, 48, 98], [66, 28, 80], [30, 14, 52]][q], k)); c.beginPath(); c.moveTo(0, 790); for (let x = 0; x <= W; x += 12) c.lineTo(x, 782 - (3 - q) * 26 - (60 - 12 * q) * (Math.sin(x * .0042 * (q + 1) + q * 2 + t * .02 * (q + 1)) * .5 + .5) * (.6 + .4 * Math.sin(x * .013 + q))); c.lineTo(W, 790); c.fill(); }
  const w = c.createLinearGradient(0, 780, 0, H); w.addColorStop(0, RGB(L3([8, 16, 56], [196, 88, 92], k))); w.addColorStop(1, RGB(L3([2, 3, 12], [28, 16, 62], k))); c.fillStyle = w; c.fillRect(0, 780, W, 300);
  for (let i = 0; i < 46; i++) { const z = i / 46, y = 784 + 296 * z * z, ww = (70 + 300 * z) * (.5 + .5 * Math.sin(i * 2.3 + t * 2.4)); c.fillStyle = `rgba(${k > .3 ? '255,214,140' : '150,180,255'},${(.55 * Math.max(k, .12) * (1 - z * .6)).toFixed(3)})`; c.fillRect(960 - ww + 24 * Math.sin(t * 1.7 + i), y, ww * 2, 1.5 + 4 * z); }
  if (b >= 28) { c.fillStyle = `rgba(16,6,40,${(.5 * sg(b, 28, 29)).toFixed(3)})`; c.fillRect(0, 0, W, H); }
  dust(c, t, b, k > .5 ? '255,226,180' : '150,180,255', 90, .5); };
hit(0, .8, 18, '255,208,122'); hit(2, .3, 12); hit(3, .2, 8); hit(4, .3, 12); hit(6, .45, 12);
scene(0, 2, s => { const g = E('kw', 'GM.', s.d); s.f = l => kin(g, l, 0, 2, 960, 500, 2.3, {glow: 'rgba(255,170,80,.9)'}); });
scene(2, 6, s => { const w = [E('kw', 'WHILE', s.d), E('kw', 'YOU', s.d), E('kw blue', 'SLEPT', s.d)], z = [0, 1, 2].map(() => E('kw blue', 'Z', s.d));
  s.f = l => { kin(w[0], l, 0, 1, 960, 500, 1.6); kin(w[1], l, 1, 2, 960, 500, 2); kin(w[2], l, 2, 4, 960, 500, 1.9); z.forEach((e, i) => { const a = sg(l, 2.4 + i * .3, 4.4 + i * .3); P(e, 1450 + i * 90 + 30 * Math.sin(a * 5), 330 - 210 * a - i * 40, {s: .22 + .1 * i, o: a > 0 ? .8 * (1 - a) * (l < 3.8 ? 1 : 0) : 0, r: 12}); }); }; });
// relógio da noite: 219 riscos em volta, um por scan
scene(6, 14, s => { const n = E('kw tab', '0', s.d), sc = E('ttl', 'SCANS', s.d), ck = E('mono tab', '22:00 UTC', s.d), a = E('ttl', 'NEXORA', s.d), a2 = E('ttl blue', "DIDN'T.", s.d), q = E('sub', 'The live Top 10,', s.d), q2 = E('sub', 're-scanned all night.', s.d); ck.style.fontSize = '40px';
  const K = l => mix(sg(l, .3, 6), io(sg(l, .3, 6)), .7), X = 1300, Y = 500;
  s.f = l => { const V = 1 - ein(sg(l, 7.7, 8)), k = K(l); txt(n, '' + Math.round(219 * k)); const m = Math.round(22 * 60 + (11 * 60 + 27) * k) % 1440; txt(ck, String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0') + ' UTC');
    const pp = l > 6 ? 1 + .12 * Math.pow(1 - sg(l, 6, 7), 3) : 1; P(n, X, Y - 40, {s: .92 * pp, o: V * sg(l, 0, .2)}); P(sc, X, Y + 118, {s: .8, o: V * sg(l, .2, .5)}); P(ck, X, Y + 205, {o: V * sg(l, .2, .5)});
    pop(a, l, .5, 170, 330, {ax: 0, s: 1.5, o: V}); pop(a2, l, 1.5, 170, 480, {ax: 0, s: 1.9, o: V}); P(q, 176, 630, {ax: 0, o: V * sg(l, 3, 3.5)}); P(q2, 176, 696, {ax: 0, o: V * sg(l, 3.5, 4)}); };
  s.g = (c, l) => { const k = K(l), V = 1 - ein(sg(l, 7.7, 8)), R = 370 * mix(.8, 1, expo(sg(l, 0, 1.4))); c.save(); c.translate(X, Y); c.fillStyle = `rgba(3,6,26,${(.72 * V).toFixed(3)})`; c.beginPath(); c.arc(0, 0, R + 60, 0, T2); c.fill();
    for (let i = 0; i < 219; i++) { const th = -Math.PI / 2 + i / 219 * T2, on = i < 219 * k, fr = on ? Math.max(0, 1 - (219 * k - i) / 9) : 0; c.strokeStyle = on ? `rgba(${fr > .2 ? '255,255,255' : '111,155,255'},${(V * (.75 + .25 * fr)).toFixed(3)})` : `rgba(130,155,240,${(.17 * V).toFixed(3)})`; c.lineWidth = 5; const r1 = R - 4, r2 = R + 34 + 46 * fr; c.beginPath(); c.moveTo(Math.cos(th) * r1, Math.sin(th) * r1); c.lineTo(Math.cos(th) * r2, Math.sin(th) * r2); c.stroke(); }
    const th = -Math.PI / 2 + k * T2; ball(c, Math.cos(th) * (R + 18), Math.sin(th) * (R + 18), 22, 'gold', V); c.restore(); }; });
hit(12, .45, 13); hit(14, .5, 15); hit(16.5, .35, 11, '255,150,90');
// entradas e saídas do top 10
scene(14, 19, s => { const a = E('kw green', '0', s.d), al = E('ttl', 'MADE THE LIST', s.d), b = E('kw', '0', s.d), bl = E('ttl', 'DROPPED OUT', s.d), t10 = E('mono', 'LIVE TOP 10', s.d); b.style.color = '#ff9a62';
  s.f = l => { const V = 1 - ein(sg(l, 4.7, 5)); txt(a, '' + Math.round(29 * expo(sg(l, .1, 1.8)))); txt(b, '' + Math.round(32 * expo(sg(l, 2.5, 4.1)))); pop(a, l, 0, 480, 400, {s: 1.35, o: V}); P(al, 480, 610, {s: .86, o: V * sg(l, .3, .7)}); pop(b, l, 2.5, 1440, 400, {s: 1.35, o: V}); P(bl, 1440, 610, {s: .86, o: V * sg(l, 2.8, 3.2)}); P(t10, 960, 200, {o: V * sg(l, .1, .5)}); };
  s.g = (c, l) => { const V = 1 - ein(sg(l, 4.7, 5)), q = (i, a, z) => a + (z - a) * hash(i); c.fillStyle = `rgba(3,5,22,${(.5 * V).toFixed(3)})`; c.fillRect(0, 0, W, H); c.fillStyle = `rgba(190,208,255,${(.9 * V).toFixed(3)})`; c.fillRect(958, 240, 4, 640 * expo(sg(l, 0, 1)));
    for (let i = 0; i < 29; i++) { const p = sg(l, .05 + i * .06, 1.5 + i * .06), x = 100 + (i % 10) * 85 , y = mix(1150, 730 + Math.floor(i / 10) * 74, back(p)); if (p > 0) ball(c, x, y, 25, 'green', V); }
    for (let i = 0; i < 32; i++) { const p = l - 2.5 - i * .055; if (l < 2.5) continue; const y0 = 730 + Math.floor(i / 11) * 74, x = 1010 + (i % 11) * 80, y = p > 0 ? y0 + 330 * p * p : y0; if (y < 1120) ball(c, x + (p > 0 ? 24 * p * (hash(i) - .5) : 0), y, 25, p > .1 ? 'red' : 'gold', V * sg(l, 2.45, 2.55)); } }; });
hit(19, .3, 10, '255,84,104'); hit(21, .7, 26, '255,84,104');
// o dev que tinha vendido
scene(19, 24, s => { const tm = E('kw tab red', '00:30', s.d), u = E('mono', 'UTC', s.d), p = E('sub', 'One token knocked on the door.', s.d), d = E('kw', 'THE DEV HAD SOLD.', s.d), st = E('stamp', 'REJECTED', s.d);
  s.f = l => { const V = 1 - ein(sg(l, 4.75, 5)); kin(tm, l, 0, 5.1, 960, 270, .95, {keep: 1, o: V, glow: 'rgba(255,60,90,.6)'}); P(u, 1385, 335, {o: V * sg(l, .3, .5)}); P(p, 960, 460, {o: V * sg(l, .4, .9)}); kin(d, l, 1, 5.1, 960, 610, .62, {keep: 1, o: V, glow: 'rgba(255,60,90,.4)'}); slam(st, l, 1.75, 960, 840, {r: -5, o: V}); };
  s.g = (c, l) => { const V = 1 - ein(sg(l, 4.75, 5)), g = c.createRadialGradient(960, 560, 80, 960, 560, 1150); g.addColorStop(0, `rgba(96,6,24,${(.78 * V).toFixed(3)})`); g.addColorStop(1, `rgba(12,2,10,${(.9 * V).toFixed(3)})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }; });
// amanhecer
hit(24, .6, 14, '255,208,122'); hit(25.5, .3, 9, '255,208,122');
scene(24, 28, s => { const n = E('kw', '7', s.d), c = E('kw', 'STILL CLEAN', s.d), m = E('mono', 'ON THE LIST AT 09:27 UTC · DEC 22', s.d);
  s.f = l => { kin(n, l, 0, 4, 960, 350, 1.4, {glow: 'rgba(90,20,40,.95)'}); kin(c, l, 1.5, 4, 960, 655, .8, {glow: 'rgba(60,10,60,.95)'}); P(m, 960, 900, {o: sg(l, 1.8, 2.2) * (1 - sg(l, 3.75, 4))}); };
  s.g = (c, l) => { for (let i = 0; i < 7; i++) { const p = expo(sg(l, .2 + i * .14, 1.6 + i * .14)), th = Math.PI * (1 + (i + .5) / 7); ball(c, 960 + Math.cos(th) * 690 * p, 610 + Math.sin(th) * 500 * p, 40 * p, 'gold', 1 - sg(l, 3.75, 4)); } }; });
endCard("WE DON'T SLEEP.", '', 'LIVE TOP 10 LOG · DEC 21 22:00 → DEC 22 09:27 UTC<br>NOT FINANCIAL ADVICE', '255,208,122', 'rgba(40,8,50,.9)');
