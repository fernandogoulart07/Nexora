// 2 · 40 SECONDS: caso real $NYSE (0x2e3a…4a52, Robinhood Chain), lido na blockchain (data/nexora_dev_cases.json): o dev lançou e ficou com
// 15,08% da oferta; vendeu 7,54% 14 s depois e os outros 7,54% aos 40 s.
BG = (c, t, b) => { const calm = Math.max(sg(b, 21, 22.5) , 0), p = Math.pow(1 - b % 1, 3), R = (a, z) => Math.round(mix(a, z, calm)); c.fillStyle = '#04020a'; c.fillRect(0, 0, W, H);
  const g = c.createRadialGradient(960, 520, 40, 960, 540, 1150); g.addColorStop(0, `rgba(${R(150, 36)},${R(14, 60)},${R(44, 190)},${(.42 + .22 * p).toFixed(3)})`); g.addColorStop(.6, `rgba(${R(48, 12)},${R(4, 20)},${R(22, 80)},.4)`); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  floor(c, b, calm > .5 ? '91,140,255' : '255,84,104'); dust(c, t, b, calm > .5 ? '160,190,255' : '255,150,165'); };
const RD = '255,84,104';
hit(0, .7, 16, RD); hit(1, .3, 10, RD); hit(2, .5, 18, RD);
scene(0, 4, s => { const w = [E('kw', 'HOW FAST', s.d), E('kw', 'CAN A DEV', s.d), E('kw red', 'DUMP?', s.d)]; s.f = l => { kin(w[0], l, 0, 1, 960, 540, 1.4, {glow: 'rgba(255,60,90,.45)'}); kin(w[1], l, 1, 2, 960, 540, 1.3, {glow: 'rgba(255,60,90,.45)'}); kin(w[2], l, 2, 4, 960, 540, 2.1, {glow: 'rgba(255,60,90,.7)'}); }; });
hit(4, .4, 12, '255,208,122'); hit(10, .65, 24, RD); hit(16, .95, 34, RD);
// cronômetro: batidas 6→10 = 0→14 s, 11→16 = 14→40 s
const SEC = l => l < 2 ? 0 : l < 6 ? 14 * sg(l, 2, 6) : l < 7 ? 14 : 14 + 26 * io(sg(l, 7, 12)) * .35 + 26 * .65 * sg(l, 7, 12);
scene(4, 18, s => { const cs = E('mono', 'REAL CASE · $NYSE · ROBINHOOD CHAIN', s.d), ck = E('kw tab', '', s.d), lb = E('mono', 'SECONDS AFTER LAUNCH', s.d), pc = E('kw tab', '', s.d), pl = E('mono', 'OF THE SUPPLY · DEV WALLET', s.d), a = E('stamp', 'SELL −7.54%', s.d), z = E('stamp', 'SELL −7.54%', s.d), h = E('sub', 'Dev launches. Keeps 15.08%.', s.d), h2 = E('sub', 'Half is gone.', s.d), h3 = E('sub', 'All of it.', s.d);
  [a, z].forEach(e => e.style.cssText += 'font-size:96px;border-width:8px;padding:12px 32px 16px');
  const X = 560, D = 1390;
  s.f = l => { const V = 1 - ein(sg(l, 13.7, 14)), k = SEC(l), held = l < 6 ? 15.08 : l < 12 ? 7.54 : 0; P(cs, 960, 58, {o: V * sg(l, .1, .5)});
    const beat = l >= 2 && l < 12 ? .02 * Math.pow(1 - l % 1, 3) : 0; txt(ck, k.toFixed(k >= 40 ? 0 : 1)); ck.style.color = l >= 12 ? '#ff5468' : '#fff'; P(ck, X, 505, {s: (.9 + beat) * mix(1.4, 1, expo(sg(l, 0, .9))) * (l >= 12 ? 1 + .2 * Math.pow(1 - sg(l, 12, 13), 3) : 1), o: V * sg(l, 0, .2)}); P(lb, X, 672, {o: V * sg(l, .3, .7)});
    txt(pc, held ? held.toFixed(2) + '%' : '0%'); pc.style.color = held ? '#3b1f02' : '#ff5468'; pc.style.textShadow = 'none'; P(pc, D, 470, {s: held > 8 ? .43 : held ? .33 : .9 * mix(1.8, 1, expo(sg(l, 12, 12.8))), o: V * sg(l, .5, .8)}); P(pl, D, 760, {o: V * sg(l, .6, 1), s: .9});
    slam(a, l, 5.75, D, 250, {r: 4, o: V * (1 - sg(l, 9, 9.6))}); slam(z, l, 11.75, D, 250, {r: -4, o: V});
    P(h, 960, 975, {o: sg(l, .8, 1.3) * (1 - sg(l, 5.6, 5.9))}); P(h2, 960, 975, {o: sg(l, 6.3, 6.7) * (1 - sg(l, 11.5, 11.8))}); P(h3, 960, 975, {s: 1.4, o: V * sg(l, 12.4, 12.8)}); };
  s.g = (c, l) => { const V = 1 - ein(sg(l, 13.7, 14)), k = SEC(l), R = 330; c.lineCap = 'round';
    for (let i = 0; i < 60; i++) { const th = -Math.PI / 2 + i / 60 * T2, on = i <= k && l >= 2; c.strokeStyle = on ? `rgba(255,84,104,${V})` : `rgba(255,170,180,${.2 * V})`; c.lineWidth = i % 5 ? 5 : 9; const p = expo(sg(l, i * .012, .8 + i * .012)), r1 = R * p, r2 = (R + (i % 5 ? 26 : 40)) * p; c.beginPath(); c.moveTo(X + Math.cos(th) * r1, 525 + Math.sin(th) * r1); c.lineTo(X + Math.cos(th) * r2, 525 + Math.sin(th) * r2); c.stroke(); }
    const th = -Math.PI / 2 + k / 60 * T2; if (l >= 2) ball(c, X + Math.cos(th) * (R + 62), 525 + Math.sin(th) * (R + 62), 17, 'red', V);
    const r = l < 6 ? 215 * back(sg(l, .4, 1.4)) * (1 + .02 * Math.sin(l * 12) * sg(l, 4, 6)) : l < 12 ? mix(215, 152, expo(sg(l, 6, 6.6))) * (1 + .03 * Math.sin(l * 14) * sg(l, 10, 12)) : 0; ball(c, D, 480, r, 'gold', V);
    for (const [b0, n] of [[6, 90], [12, 150]]) if (l > b0 && l < b0 + 3) for (let i = 0; i < n; i++) { const a = l - b0, th = hash(i + b0) * T2, v = 260 + 900 * hash(i + 31), d = v * (1 - Math.exp(-1.5 * a)), y = 480 + Math.sin(th) * d + 130 * a * a; ball(c, D + Math.cos(th) * d, y, (4 + 15 * hash(i + 77)) * (1 - a / 3), i % 3 ? 'gold' : 'red', V * (1 - a / 3)); } }; });
hit(18, .35, 11); hit(19, .4, 13); hit(21, .5, 15);
scene(18, 23, s => { const w = [E('kw', 'THE CHAIN', s.d), E('kw', 'REMEMBERS.', s.d), E('kw blue', 'WE READ IT.', s.d)]; s.f = l => { kin(w[0], l, 0, 1, 960, 540, 1.3, {glow: 'rgba(255,60,90,.45)'}); kin(w[1], l, 1, 3, 960, 540, 1.14, {glow: 'rgba(255,60,90,.45)'}); kin(w[2], l, 3, 5, 960, 540, 1.16); }; });
hit(23, .3, 9); hit(26, .6, 20, RD);
scene(23, 28, s => { const t = E('ttl', 'DEV WALLET MAP · $NYSE', s.d), rw = [['0s', 'LAUNCH', '0x4624…83c5', '+15.08%'], ['14s', 'SELL', '0xb8e5…9e32', '−7.54%'], ['40s', 'SELL', '0x2d56…da1e', '−7.54%']].map((r, i) => { const e = E('row', `<u>${r[0]}</u><span>${r[1]}</span><em>tx ${r[2]}</em><b>${r[3]}</b>`, s.d); if (!i) { e.lastChild.style.color = '#ffd07a'; e.style.borderColor = 'rgba(255,208,122,.55)'; } return e; }), st = E('stamp', '✕ DEV SOLD', s.d);
  s.f = l => { const V = 1 - ein(sg(l, 4.75, 5)); P(t, 960, 170, {o: V * sg(l, 0, .3)}); rw.forEach((e, i) => { const k = expo(sg(l, .3 + i * .6, 1.6 + i * .6)); P(e, 960 + (i % 2 ? -1 : 1) * 900 * (1 - k), 330 + i * 142, {o: V * k, ry: (i % 2 ? 34 : -34) * (1 - k), bl: 10 * (1 - k)}); }); slam(st, l, 2.75, 960, 840, {r: -4, o: V}); }; });
endCard('CHECK THE DEV FIRST.', 'gold', 'ON-CHAIN DATA · 0x2e3a…4a52 · ROBINHOOD CHAIN<br>NOT FINANCIAL ADVICE', '255,208,122');
