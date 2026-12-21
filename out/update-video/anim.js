// Vídeo "LAST 24 HOURS" (21/12/2026): só legendas e letras grandes, telas de verdade do site e cenas desenhadas; sem a Mandy e
// sem voz. Função pura do tempo: __frame(t). Grade: 128 BPM, batida k em k·0,46875 s (a mesma do mix.py).
(() => {
const B = 60 / 128, DUR = 138 * B, W = 1920, H = 1080, T2 = Math.PI * 2;
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k), ein = k => k * k * k, io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const back = k => 1 + 2.4 * Math.pow(k - 1, 3) + 1.4 * Math.pow(k - 1, 2), hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const dom = document.getElementById('dom'), cb = document.getElementById('bg').getContext('2d'), cf = document.getElementById('fg').getContext('2d');
const el = (c, h, p) => { const d = document.createElement('div'); d.className = c; d.innerHTML = h || ''; (p || dom).appendChild(d); return d; };
const E = (c, h, p) => el('e ' + c, h, p);
const scenes = []; // {a,b (batidas), d, f(beat local, beat, tempo)}
const scene = (a, b, f) => { const d = el('sc'); const s = {a, b, d}; f(s); scenes.push(s); return s; };
function P(e, x, y, o = {}) {
  const op = o.o === undefined ? 1 : o.o; if (op <= .003) { if (e._v !== 0) { e.style.opacity = 0; e._v = 0; } return; } e._v = 1;
  e.style.opacity = op.toFixed(3);
  e.style.transform = `translate3d(${x.toFixed(2)}px,${y.toFixed(2)}px,${(o.z || 0).toFixed(1)}px) translate(${o.ax === undefined ? -50 : o.ax}%,-50%) rotateX(${(o.rx || 0).toFixed(3)}deg) rotateY(${(o.ry || 0).toFixed(3)}deg) rotate(${(o.r || 0).toFixed(3)}deg) scale(${(o.s === undefined ? 1 : o.s).toFixed(4)})`;
  e.style.filter = (o.bl > .15 ? `blur(${o.bl.toFixed(1)}px) ` : '') + (o.br > 1.01 ? `brightness(${o.br.toFixed(2)})` : '') || 'none';
}
// palavra que bate na batida b0 e corta em b1
function kin(e, b, b0, b1, x, y, s = 1, o = {}) {
  if (b < b0 || b >= b1) return P(e, 0, 0, {o: 0});
  const a = (b - b0) * B, k = expo(cl(a / .34)), f = Math.max(0, 1 - a / .15), ex = o.keep ? 0 : ein(sg(b, b1 - .22, b1)), c = (22 * f).toFixed(1);
  e.style.textShadow = f > .01 ? `-${c}px 0 rgba(255,40,100,.8),${c}px 0 rgba(40,210,255,.8)` : '0 0 70px rgba(80,120,255,.45)';
  P(e, x + ex * (o.dx || 0), y, {s: s * mix(1.75, 1, k) * (1 + .03 * a) * (1 + .5 * ex), o: 1 - ex, bl: (1 - k) * 16 + ex * 18, br: 1 + 1.6 * f});
}
const pop = (e, b, b0, x, y, o = {}) => { if (b < b0) return P(e, 0, 0, {o: 0}); const a = (b - b0) * B, k = back(cl(a / .42)); P(e, x, y + (o.dy || 50) * (1 - cl(k)), {...o, s: (o.s || 1) * mix(.6, 1, k), o: cl(a / .09) * (o.o === undefined ? 1 : o.o), br: 1 + 1.4 * Math.max(0, 1 - a / .18)}); };
// legenda: as palavras acendem uma a uma; *palavra* = dourada
function cap(s, text) { const w = text.split(' '); s.cap = E('cap', w.map(x => /^\*/.test(x) ? `<b class="k">${x.replace(/\*/g, '')}</b>` : `<b>${x}</b>`).join(' '), s.d); s.cw = [...s.cap.children]; }
function capF(s, l, a, z, y = 978) { if (l < a) return P(s.cap, 0, 0, {o: 0}); const k = expo(sg(l, a, a + .9)), n = sg(l, a + .2, z) * s.cw.length; s.cw.forEach((x, i) => { const on = i < n; if (x._on !== on) { x.classList.toggle('on', on); x._on = on; } }); P(s.cap, 960, y + 60 * (1 - k), {o: k}); }
const FL = [], SH = [], RG = [];  // clarões, tremidas, ondas: [batida, força]
const hit = (b, f = .4, s = 9, c = '91,140,255') => { FL.push([b, f]); SH.push([b, s]); RG.push([b, c]); };

// ---------- abertura
scene(0, 8, s => {
  const clock = E('kw', '00:00', s.d), c = [E('kw', 'LAST', s.d), E('kw gold', '24', s.d), E('kw', 'HOURS', s.d)], q = [E('kw', 'WHAT', s.d), E('kw', 'DID WE', s.d), E('kw gold', 'SHIP?', s.d)];
  clock.style.cssText += 'font:800 560px/1 BC;color:rgba(91,140,255,.16)';
  hit(0, .7, 14); hit(1, .25, 8); hit(2, .25, 8); hit(4, .35, 10); hit(5, .15, 6); hit(6, .3, 12, '255,208,122');
  s.f = (l) => { const m = Math.floor(io(sg(l, 0, 7.4)) * 1440), tx = String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); if (clock._t !== tx) clock.textContent = clock._t = tx;
    P(clock, 960, 540, {s: 1 + .05 * l, o: .3 + .7 * sg(l, 0, .5)});
    kin(c[0], l, 0, 1, 960, 540, 1.5); kin(c[1], l, 1, 2, 960, 540, 2.5); kin(c[2], l, 2, 4, 960, 540, 1.5); kin(q[0], l, 4, 5, 960, 540, 1.4); kin(q[1], l, 5, 6, 960, 540, 1.4); kin(q[2], l, 6, 8, 960, 540, 2); };
});
// ---------- parede de telas em 3D
const IM = {home: [2028, 1244], devmap: [2200, 1539], queue: [1520, 760], result: [1520, 1200], tokens: [2028, 1244], premium: [1120, 960], intro: [2200, 1375], full: [2200, 1375], radar: [2020, 1376], rejected: [2020, 974]};
const shot = (n, w, p) => { const e = E('shot', `<img src="img/${n}.jpg"><div class="hl"></div><div class="gl"></div>`, p), h = w * IM[n][1] / IM[n][0]; e.style.width = w + 'px'; e.style.height = h + 'px'; e._w = w; e._h = h; return e; };
scene(8, 16, s => {
  const N = ['devmap', 'home', 'result', 'radar', 'rejected', 'tokens', 'premium', 'intro', 'full'], g = N.map(n => shot(n, 760, s.d));
  const a = E('kw gold', '8', s.d), b = E('kw', 'UPDATES', s.d), c = E('kw', 'ONE DAY', s.d); hit(8, .8, 20); hit(12, .45, 14); hit(14, .3, 10, '255,208,122');
  s.f = l => { const z = mix(-2400, 260, io(sg(l, 0, 8))), rot = mix(-24, 16, sg(l, 0, 8));
    g.forEach((e, i) => { const cx = (i % 3 - 1) * 860, cy = (Math.floor(i / 3) - 1) * 590, r = rot * Math.PI / 180, x = cx * Math.cos(r), zz = z + cx * Math.sin(r) - 260; P(e, 960 + x, 540 + cy + 20 * Math.sin(l + i), {z: zz, ry: -rot, o: .62 * sg(l, i * .12, i * .12 + .4), bl: 3 + 3 * sg(l, 5, 8)}); });
    kin(a, l, 0, 2, 960, 540, 3); kin(b, l, 2, 4, 960, 540, 1.6); kin(c, l, 4, 8, 960, 540, 1.7); };
});
// ---------- 8 atualizações, 8 batidas cada
const U0 = 16, UP = 8;
function update(i, words, title, text, build) {
  const a = U0 + i * UP;
  hit(a, .55, 15); hit(a + 1, .16, 6); hit(a + 2, .38, 10, '255,208,122');
  scene(a, a + UP, s => {
    const num = E('num', '0' + (i + 1), s.d), ws = words.map(([w, c]) => E('kw ' + (c || ''), w, s.d));
    const body = build(s), scr = el('scrim', '', s.d); const no = E('no', '0' + (i + 1), s.d), tt = E('ttl', title, s.d); cap(s, text); const dir = i % 2 ? -1 : 1, st = 2 / words.length;
    s.f = (l, b, t) => {
      const out = ein(sg(l, 7.62, 8));
      P(num, 960 - dir * 120 + dir * 60 * l, 540, {o: l < 2.3 ? .9 * sg(l, 0, .2) * (1 - sg(l, 1.9, 2.3)) : 0, s: 1.1 + .06 * l});
      scr.style.opacity = sg(l, 2, 2.6).toFixed(2); ws.forEach((w, k) => kin(w, l, k * st, (k + 1) * st, 960, 540, words[k][2] || 1.25, {dx: -dir * 500}));
      const k = back(sg(l, 2, 2.8)); P(no, 122, 128, {o: sg(l, 2, 2.2) * (1 - out), s: k}); P(tt, 192, 128, {ax: 0, o: sg(l, 2.1, 2.5) * (1 - out)});
      body(l, dir, out, t); capF(s, l, 2.5, 6.3); if (out) s.cap.style.opacity = 1 - out;
    };
  });
}
// tela em 3D: entra girando, a câmera empurra até o foco, o destaque acende. hl = [x,y,w,h] em fração da tela
const screen = (n, w, hl, o = {}) => s => { const e = shot(n, w, s.d), im = e.firstChild, h = e.children[1], gl = e.children[2];
  if (hl) Object.assign(h.style, {left: hl[0] * 100 + '%', top: hl[1] * 100 + '%', width: hl[2] * 100 + '%', height: hl[3] * 100 + '%'});
  
  return (l, dir, out, t) => { if (l < 1.85) return P(e, 0, 0, {o: 0});
    const k = expo(sg(l, 1.85, 3.6)), z = io(sg(l, 2.6, 5)) , f = hl ? [hl[0] + hl[2] / 2 - .5, hl[1] + hl[3] / 2 - .5] : [0, 0], zm = mix(1, o.zoom || 1.28, z) + .012 * (l - 2), sw = Math.sin(l * .55) * 2.4;
    P(e, 960 + dir * 1300 * (1 - k) - f[0] * e._w * zm * z * .8 - dir * 1700 * out, (o.y || 556) - f[1] * e._h * zm * z * .72, {s: zm, ry: dir * (-46 * (1 - k)) + dir * (7 - 5 * z) + sw, rx: 5 * (1 - z) + sw * .4, r: dir * -3 * (1 - k), bl: 14 * (1 - k) + 16 * out, o: sg(l, 1.85, 2.1)});
    h.style.opacity = hl ? (sg(l, 4, 4.35) * (l < 4.35 && Math.floor(l * 22) % 2 ? .3 : 1)).toFixed(2) : 0; gl.style.backgroundPosition = `${mix(130, -30, sg(l, 2.2, 4.4))}% 0`; }; };
update(0, [['DEV'], ['WALLET', '', 1.3], ['MAP', 'gold', 1.7]], 'DEV WALLET MAP', 'See *every *move the dev made, before and after launch.', screen('devmap', 1330, [.2, .22, .47, .7], {zoom: 1.2}));
// 2: o dev abastece 3 carteiras, elas compram, uma vende (caso real $HRGL)
update(1, [['THE DEV', '', 1.2], ['LOOKS', '', 1.3], ['CLEAN?', 'red', 1.5]], 'SIDE WALLET CHECK', 'We also check the wallets *the *dev *funded before launch.', s => {
  const lab = E('mono', 'REAL CASE · $HRGL', s.d), dev = E('ttl', 'DEV', s.d), w = [0, 1, 2].map(i => E('mono', 'SIDE WALLET ' + (i + 1), s.d)), sold = E('kw red', 'SOLD', s.d), rej = E('chip', '✕ REJECTED', s.d); rej.style.borderColor = '#ff5468'; rej.style.color = '#ff8a96';
  const eth = [0, 1, 2].map(i => E('mono', 'ETH', s.d)); eth.forEach(e => e.style.color = '#ffd07a');
  return (l, dir, out) => { const V = 1 - out, y = [330, 560, 790]; s.g = c => { if (l < 1.9) return; const cam = expo(sg(l, 1.9, 3));
      const X0 = 480, X1 = 1130; y.forEach((yy, i) => { const k = io(sg(l, 2.4 + i * .3, 3.4 + i * .3)), hot = i === 1 && l > 5; c.globalAlpha = V * cam; c.strokeStyle = hot ? '#ff5468' : 'rgba(255,208,122,.75)'; c.lineWidth = 5; c.setLineDash([22, 16]); c.lineDashOffset = -l * 60; c.beginPath(); c.moveTo(X0, 560); const N = 40; for (let q = 1; q <= N * k; q++) { const u = q / N; c.lineTo(mix(X0, X1, u), mix(560, yy, io(u))); } c.stroke(); c.setLineDash([]); if (k > .95) { ball(c, X1, yy, 64 * back(sg(l, 3.3 + i * .3, 3.9 + i * .3)), hot ? 'red' : 'blue'); } });
      ball(c, X0, 560, 132 * (1 + .03 * Math.sin(l * 6.28)), 'gold'); if (l > 5) { c.strokeStyle = '#ff5468'; c.globalAlpha = V * (1 - sg(l, 5, 6.4)); c.lineWidth = 8; c.beginPath(); c.arc(X1, 560, 64 + 260 * expo(sg(l, 5, 6.6)), 0, T2); c.stroke(); } c.globalAlpha = 1; };
    P(lab, 480, 330, {o: sg(l, 2.2, 2.6) * V}); P(dev, 480, 560, {o: sg(l, 2, 2.3) * V, s: .82}); w.forEach((e, i) => P(e, 1220, y[i], {ax: 0, o: sg(l, 3.6 + i * .3, 4 + i * .3) * V * (i === 1 && l > 5 ? 0 : 1)})); eth.forEach((e, i) => { const k = io(sg(l, 2.4 + i * .3, 3.4 + i * .3)); P(e, mix(480, 1130, k), mix(560, y[i], io(k)) - 36, {o: V * Math.sin(Math.PI * k)}); });
    kin(sold, l, 5, 8.1, 1440, 560, .8, {keep: 1}); if (out) sold.style.opacity = V; pop(rej, l, 6, 1440, 425, {o: V}); }; });
hit(U0 + 13, .4, 16, '255,84,104');
// 3: cola o endereço e sai o veredito
update(2, [['PASTE', '', 1.5], ['A TOKEN', 'gold', 1.3], ['A WALLET', 'blue', 1.2]], 'SCAN QUEUE', 'Paste an address. Get a *real *on-chain *verdict, in line, one by one.', screen('result', 1060, [.02, .26, .96, .4], {zoom: 1.3}));
update(3, [['LIVE', 'green', 1.9], ['TOP 10', '', 1.6]], 'LIVE TOP 10', 'The server *re-scans the list. Fail the scan and *you *are *out.', screen('radar', 1330, [.012, .0, .976, .15], {zoom: 1.22, y: 600}));
update(4, [['REJECTED', 'red', 1.35], ['TOKENS', '', 1.4]], 'REJECTED TOKENS', 'Red flag? It drops from the top, *with *the *reason in public.', screen('rejected', 1500, [.26, .29, .48, .335], {zoom: 1.2}));
// 6: Base: bolhas azuis entram no mapa verde
update(5, [['BASE', 'blue', 2.3], ['IS IN', '', 1.7]], 'BASE JOINED THE MAP', 'New wallets and tokens from *Base, next to Robinhood Chain.', s => {
  const a = E('kw blue', '0', s.d), al = E('mono', 'NEW BASE WALLETS', s.d), b = E('kw', '0', s.d), bl = E('mono', 'WALLETS ON THE MAP', s.d), c5 = E('kw gold', '5', s.d), cl5 = E('mono', 'CLEAN BASE TOKENS', s.d);
  return (l, dir, out) => { const V = 1 - out; s.g = c => { if (l < 1.8) return; for (let i = 0; i < 150; i++) { const base = i % 10 === 3, r0 = Math.sqrt((i + .5) / 150), th = i * 2.39996 + l * .05, x = 1260 + r0 * 610 * Math.cos(th), y = 540 + r0 * 375 * Math.sin(th), t0 = base ? 3 + (i / 150) * 2 : 1.8 + r0 * .8, k = back(sg(l, t0, t0 + .7)); if (l < t0) continue; c.globalAlpha = V * (base ? 1 : .75);
      const fall = base ? (1 - expo(sg(l, t0, t0 + .8))) * -500 : 0; ball(c, x, y + fall + 5 * Math.sin(l * 1.4 + i), (base ? 27 : 12 + 9 * hash(i)) * k, base ? 'blue' : 'green'); } c.globalAlpha = 1; };
    const n = Math.round(15 * sg(l, 3, 5)); if (a._t !== n) a.textContent = a._t = n; const m = 135 + n; if (b._t !== m) b.textContent = b._t = m;
    pop(a, l, 2.6, 330, 330, {s: .78, o: V}); P(al, 330, 452, {o: V * sg(l, 2.8, 3.2)}); pop(c5, l, 4, 330, 590, {s: .62, o: V}); P(cl5, 330, 690, {o: V * sg(l, 4.2, 4.6)}); pop(b, l, 5, 330, 800, {s: .42, o: V}); P(bl, 330, 872, {o: V * sg(l, 5.2, 5.6)}); }; });
update(6, [['NEXORA', '', 1.35], ['PREMIUM', 'gold', 1.4]], 'NEXORA PREMIUM', 'Hold *250,000 *$NEXORA and the tools unlock.', screen('premium', 1010, [.03, .085, .94, .2], {zoom: 1.25}));
// 8: BETA 1.1
update(7, [['BETA', '', 1.9], ['1.1', 'gold', 2.6]], 'BETA 1.1 · A LIGHTER SITE', 'We rebuilt the engine. *66% less CPU while idle.', s => {
  const o1 = E('mono', 'BEFORE', s.d), o2 = E('mono', 'BETA 1.1', s.d), v1 = E('ttl', '1,194', s.d), v2 = E('ttl gold', '402', s.d), p = E('kw gold', '−66%', s.d), n = E('mono', 'CPU MS PER SECOND · DESKTOP · IDLE · LITE MODE', s.d); n.style.fontSize = '20px';
  return (l, dir, out) => { const V = 1 - out, k1 = expo(sg(l, 2, 3)), k2 = expo(sg(l, 3.6, 4.8)); s.g = c => { if (l < 2) return; const bar = (y, w, col) => { c.fillStyle = col; c.shadowColor = col; c.shadowBlur = 40; rr(c, 420, y, Math.max(20, w), 96, 20); c.fill(); c.shadowBlur = 0; }; c.globalAlpha = V; bar(300, 1194 * .92 * k1, '#ff5468'); if (l > 3.3) bar(450, mix(1194, 402, k2) * .92, '#4fe0a0'); c.globalAlpha = 1; };
    P(o1, 390, 348, {ax: -100, o: V * k1}); P(o2, 390, 498, {ax: -100, o: V * sg(l, 3.3, 3.6)}); P(v1, 1550, 348, {ax: 0, s: .9, o: V * k1}); const q = Math.round(mix(1194, 402, k2)).toLocaleString('en-US'); if (v2._t !== q) v2.textContent = v2._t = q; P(v2, 450 + mix(1194, 402, k2) * .92, 498, {ax: 0, s: .9, o: V * sg(l, 3.3, 3.6)});
    kin(p, l, 5, 8.1, 960, 720, 1.1, {keep: 1}); if (out) p.style.opacity = V; P(n, 960, 890, {o: V * sg(l, 5.2, 5.6)}); }; });
hit(U0 + 61, .4, 14, '255,208,122');
// ---------- utilidade
scene(80, 88, s => { const w = [E('kw', 'SO WHY', s.d), E('kw', 'HOLD', s.d), E('kw gold', '$NEXORA?', s.d), E('kw', 'NOT HYPE.', s.d), E('kw gold', 'UTILITY.', s.d)], ln = el('', '', s.d); ln.style.cssText = 'position:absolute;height:22px;background:#ff5468;left:905px;top:545px;width:0;box-shadow:0 0 40px #ff5468';
  hit(80, .3, 6); hit(82, .3, 8, '255,208,122'); hit(84, .3, 9, '255,84,104'); hit(86, .95, 26, '255,208,122');
  s.f = l => { kin(w[0], l, 0, 1, 960, 540, 1.3); kin(w[1], l, 1, 2, 960, 540, 1.7); kin(w[2], l, 2, 4, 960, 540, 1.45); kin(w[3], l, 4, 6, 960, 540, 1.35); ln.style.width = (l > 4.7 && l < 6 ? 780 * expo(sg(l, 4.7, 5.4)) : 0) + 'px'; kin(w[4], l, 6, 8, 960, 540, 2); }; });
const lock = '<svg viewBox="0 0 48 48" fill="none" stroke="#ffd07a" stroke-width="3.4" stroke-linecap="round" style="overflow:visible"><rect x="8" y="21" width="32" height="22" rx="5" fill="rgba(255,208,122,.16)"/><path class="sh" d="M15 21v-7a9 9 0 0 1 18 0v7"/><circle cx="24" cy="31" r="2.6" fill="#ffd07a"/></svg>';
scene(88, 100, s => { const n = E('kw gold', '0', s.d), h = E('ttl', '$NEXORA UNLOCKS', s.d), C = [['TERMINAL', 'Ask anything about tokens and wallets.'], ['DEV MAPS', 'Every dev wallet map. Not only the 3 free ones.'], ['SCAN QUEUE', 'Send your own tokens and wallets to be scanned.']].map(([a, b]) => E('card', lock + `<h3>${a}</h3><p>${b}</p>`, s.d)), ch = ['NO PAYMENT', 'NO SIGNATURE', 'JUST HOLD'].map(x => E('chip', x, s.d));
  ch[2].style.cssText += 'border-color:#ffd07a;color:#ffd07a'; cap(s, 'The token is a *key. Hold it, and the tools open.'); [89, 91, 93].forEach(b => hit(b, .22, 8, '255,208,122')); [95, 96, 97].forEach(b => hit(b, .1, 4)); hit(88, .3, 8, '255,208,122');
  s.f = l => { const out = ein(sg(l, 11.6, 12)), V = 1 - out, v = Math.round(250000 * expo(sg(l, 0, 2))).toLocaleString('en-US'); if (n._t !== v) n.textContent = n._t = v; P(n, 660, 150, {s: .62, o: V}); P(h, 975, 156, {ax: 0, s: 1.08, o: V * sg(l, .3, .8)});
    C.forEach((c, i) => { const b0 = 1 + 2 * i, k = back(sg(l, b0, b0 + .9)); P(c, 390 + i * 570, 480 + 14 * Math.sin(l * .9 + i), {o: V * sg(l, b0, b0 + .2), s: mix(.7, 1, k) , ry: -50 * (1 - expo(sg(l, b0, b0 + 1.3))) + 5 * Math.sin(l * .6 + i), z: -300 * (1 - k), br: 1 + 1.5 * (1 - sg(l, b0, b0 + .5))}); const u = back(sg(l, b0 + .7, b0 + 1.3)); c.querySelector('.sh').setAttribute('transform', `translate(0 ${(-5 * u).toFixed(2)}) rotate(${(-20 * u).toFixed(1)} 15 21)`); });
    ch.forEach((c, i) => pop(c, l, 7 + i, 510 + i * 450, 800, {o: V})); capF(s, l, 7.5, 10.6); if (out) s.cap.style.opacity = V; }; });
// ---------- o dev
scene(100, 112, s => { const w = [E('kw', 'AND', s.d), E('kw gold', 'THE DEV?', s.d)], pc = E('kw gold', '0%', s.d), pl = E('mono', 'OF THE SUPPLY HELD', s.d), z = E('kw green', '0', s.d), zl = E('ttl', 'TOKENS SOLD', s.d), zs = E('mono', 'SINCE LAUNCH · CHECKED ON-CHAIN DEC 21, 2026', s.d), nt = E('kw', 'NOT', s.d), sl = E('kw green', 'SELLING.', s.d), up = E('chip', 'LAST BUY: DEC 21', s.d); up.style.borderColor = '#4fe0a0'; zs.style.fontSize = '22px';
  cap(s, 'The dev holds *over *4% and has *never sold a single token.'); hit(100, .35, 9); hit(101, .3, 9, '255,208,122'); hit(102, .3, 8); hit(105, .5, 16, '79,224,160'); hit(109, .5, 14); hit(110, .75, 22, '79,224,160');
  s.f = l => { kin(w[0], l, 0, 1, 960, 540, 1.7); kin(w[1], l, 1, 2, 960, 540, 1.6); const V = l < 9 ? 1 : 0, k = io(sg(l, 2, 4.6)); s.g = c => { if (l < 2 || l >= 9) return; const x = 540, y = 480, R = 270; c.lineWidth = 46; c.strokeStyle = 'rgba(110,140,255,.2)'; c.beginPath(); c.arc(x, y, R, 0, T2); c.stroke(); c.strokeStyle = '#ffd07a'; c.shadowColor = '#ffd07a'; c.shadowBlur = 50; c.lineCap = 'butt'; c.beginPath(); c.arc(x, y, R, -Math.PI / 2, -Math.PI / 2 + T2 * .04155 * k); c.stroke(); c.shadowBlur = 0; c.strokeStyle = 'rgba(255,208,122,.35)'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, R + 44, l, l + 1.4); c.stroke(); c.beginPath(); c.arc(x, y, R + 44, l + Math.PI, l + Math.PI + 1.4); c.stroke(); };
    const v = (4.15 * k).toFixed(2) + '%'; if (pc._t !== v) pc.textContent = pc._t = v; P(pc, 540, 465, {s: .5, o: V * sg(l, 2, 2.3)}); P(pl, 540, 560, {s: .72, o: V * sg(l, 2.3, 2.7)});
    if (l < 9) { kin(z, l, 5, 9.01, 1090, 440, 1.25, {keep: 1}); P(zl, 1215, 400, {ax: 0, s: 1.12, o: sg(l, 5.2, 5.5)}); P(zs, 1000, 640, {ax: 0, o: sg(l, 5.6, 6)}); pop(up, l, 7, 1200, 740); capF(s, l, 2.6, 7.4); } else [z, zl, zs, up, s.cap].forEach(e => P(e, 0, 0, {o: 0}));
    kin(nt, l, 9, 12, 960, 330, 1.45); kin(sl, l, 10, 12, 960, 720, 1.45); }; });
// ---------- em construção
scene(112, 122, s => { const a = E('kw', 'STILL', s.d), b = E('kw blue', 'BUILDING', s.d), t = E('ttl', 'IN THE LAB', s.d), R = ['AUTO-SCANS FOR BASE', 'DEV WALLET MAPS ON BASE', 'LIVE SCAN NARRATION', 'DAILY WALLET ROTATION'].map(x => E('row', `${x}<i></i><em>BUILDING</em>`, s.d));
  cap(s, 'What you see today is a *beta. We ship *every *day.'); hit(112, .4, 11); hit(113, .4, 12); [114, 115, 116, 117].forEach(x => hit(x, .14, 6));
  s.f = l => { kin(a, l, 0, 1, 960, 540, 1.8); kin(b, l, 1, 2, 960, 540, 1.6); const out = ein(sg(l, 9.6, 10)), V = 1 - out; P(t, 960, 150, {o: V * sg(l, 2, 2.3), s: 1.15}); R.forEach((e, i) => { const k = expo(sg(l, 2 + i, 3.2 + i)); P(e, 960 + (i % 2 ? 1 : -1) * 1200 * (1 - k), 300 + i * 140, {o: V * sg(l, 2 + i, 2.2 + i), bl: 12 * (1 - k), ry: (i % 2 ? -1 : 1) * 30 * (1 - k)}); e.children[0].style.backgroundPosition = (l * 40 % 400) + 'px 0'; }); capF(s, l, 5, 8.6); if (out) s.cap.style.opacity = V; }; });
scene(122, 128, s => { const w = [E('kw', 'THIS IS', s.d), E('kw', 'JUST THE', s.d), E('kw gold', 'BEGINNING', s.d)]; hit(122, .35, 9); hit(123, .35, 9); hit(124, .95, 26, '255,208,122');
  s.f = l => { kin(w[0], l, 0, 1, 960, 540, 1.6); kin(w[1], l, 1, 2, 960, 540, 1.5); kin(w[2], l, 2, 6, 960, 540, 1.45); }; });
scene(128, 138.1, s => { const lg = E('logo', 'NEXORA', s.d), b = E('kw gold', 'BETA 1.1', s.d), u = E('chip', 'nexorapons.app', s.d), x = E('chip', '𝕏 @nexora_Pons', s.d), h = E('mono', 'HOLD THE KEY · 250,000 $NEXORA', s.d), f = E('mono', 'NOT FINANCIAL ADVICE · NOTHING HERE IS A BUY SIGNAL', s.d); u.style.letterSpacing = x.style.letterSpacing = '.03em'; f.style.cssText += 'font-size:19px;color:#8f9cc8';
  hit(128, .8, 18); hit(130, .35, 9, '255,208,122');
  s.f = l => { const k = expo(sg(l, 0, 2)); P(lg, 960, 350, {s: mix(1.35, 1, k) + .004 * l, o: k, bl: 18 * (1 - k)}); kin(b, l, 2, 11, 960, 545, .48, {keep: 1}); P(h, 960, 672, {o: sg(l, 3, 3.5)}); pop(u, l, 4, 720, 800); pop(x, l, 5, 1200, 800); P(f, 960, 985, {o: .9 * sg(l, 5.5, 6)}); }; });

// ---------- desenho
const COL = {gold: ['#fff4d6', '#ffc861', '#7a4a10'], blue: ['#dfe8ff', '#3f74ff', '#0a1a66'], green: ['#d9ffee', '#2fbf83', '#06402b'], red: ['#ffe0e4', '#ff4a60', '#5c0a18']};
const SP = {}; for (const k in COL) { const c = document.createElement('canvas'); c.width = c.height = 400; const x = c.getContext('2d'), h = x.createRadialGradient(200, 200, 90, 200, 200, 200); h.addColorStop(0, COL[k][1]); h.addColorStop(1, 'rgba(0,0,0,0)'); x.globalAlpha = .45; x.fillStyle = h; x.fillRect(0, 0, 400, 400); x.globalAlpha = 1; const g = x.createRadialGradient(165, 155, 6, 200, 200, 125); g.addColorStop(0, COL[k][0]); g.addColorStop(.4, COL[k][1]); g.addColorStop(1, COL[k][2]); x.fillStyle = g; x.beginPath(); x.arc(200, 200, 120, 0, T2); x.fill(); SP[k] = c; }
function ball(c, x, y, r, k) { if (r > .5) { const q = r * 400 / 240; c.drawImage(SP[k], x - q, y - q, 2 * q, 2 * q); } }
function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
const prog = document.getElementById('prog'); for (let i = 0; i < 8; i++) prog.innerHTML += '<div><i></i></div>'; const bars = [...prog.querySelectorAll('i')];
const WARM = [[80, 112], [124, 138]];
function bg(t, b) {
  const c = cb, bp = 1 - (b % 1), pulse = Math.pow(bp, 3), warm = WARM.reduce((m, [a, z]) => Math.max(m, Math.min(sg(b, a, a + 2), 1 - sg(b, z, z + 2))), 0);
  c.fillStyle = '#02030a'; c.fillRect(0, 0, W, H);
  const g = c.createRadialGradient(960, 500, 40, 960, 540, 1150); const m = (a, z) => Math.round(mix(a, z, warm)); g.addColorStop(0, `rgba(${m(38, 92)},${m(62, 62)},${m(190, 40)},${(.42 + .2 * pulse).toFixed(3)})`); g.addColorStop(.55, `rgba(${m(14, 34)},${m(22, 22)},${m(84, 38)},.5)`); g.addColorStop(1, 'rgba(2,3,10,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  // chão em perspectiva, andando na batida
  c.lineWidth = 2; const hy = 700; for (let i = 0; i < 16; i++) { const z = ((i + (b * .5) % 1) / 16), y = hy + (H - hy + 60) * z * z; c.strokeStyle = `rgba(${m(91, 255)},${m(140, 200)},${m(255, 122)},${(.3 * z).toFixed(3)})`; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  for (let i = -14; i <= 14; i++) { c.strokeStyle = `rgba(${m(91, 255)},${m(140, 200)},${m(255, 122)},.09)`; c.beginPath(); c.moveTo(960 + i * 60, hy); c.lineTo(960 + i * 330, H + 40); c.stroke(); }
  // partículas em profundidade: correm mais nas trocas
  const v = t * .16 + SPD(b); for (let i = 0; i < 190; i++) { const z = 1 - ((hash(i) + v * (.5 + .5 * hash(i + 9))) % 1), a = hash(i + 50) * T2, r = 90 + 1000 * hash(i + 90), k = 1 / (z * 1.8 + .12), x = 960 + Math.cos(a) * r * k * .55, y = 540 + Math.sin(a) * r * k * .4; if (x < -50 || x > W + 50 || y < -50 || y > H + 50) continue; const st = 1 + 34 * SPV(b) * (1 - z), dx = Math.cos(a), dy = Math.sin(a) * .7; c.strokeStyle = `rgba(${m(170, 255)},${m(195, 220)},${m(255, 160)},${(.75 * (1 - z)).toFixed(3)})`; c.lineWidth = 1 + 2.6 * (1 - z); c.beginPath(); c.moveTo(x, y); c.lineTo(x + dx * st * 3, y + dy * st * 3); c.stroke(); }
}
let CUT = []; const SPD = b => CUT.reduce((a, x) => a + .3 * expo(sg(b, x - .3, x + 2.4)), 0), SPV = b => CUT.reduce((a, x) => Math.max(a, b > x - .4 && b < x + 1.6 ? 1 - sg(b, x, x + 1.6) : 0), 0);
CUT = scenes.map(s => s.a);
window.__ready = Promise.all([document.fonts.load('800 40px BC'), document.fonts.load('300 40px BC'), document.fonts.load('600 40px BC'), document.fonts.load('700 40px BC'), document.fonts.load('400 40px BC'), document.fonts.load('400 20px PM'), ...[...document.images].map(i => i.decode())]);
window.__dur = DUR;
window.__frame = t => { const b = t / B; bg(t, b); cf.clearRect(0, 0, W, H);
  for (const s of scenes) { const on = b >= s.a && b < s.b; if (s.on !== on) { s.d.style.visibility = on ? 'visible' : 'hidden'; s.on = on; } if (!on) continue; s.f(b - s.a, b, t); s.g && s.g(cb); }
  let f = 0, sx = 0, sy = 0, zm = 0; for (const [x, k] of FL) if (b >= x && b < x + 1) f = Math.max(f, k * Math.pow(1 - (b - x), 4)); for (const [x, k] of SH) if (b >= x && b < x + 1) { const d = Math.pow(1 - (b - x), 3) * k; sx += d * Math.sin(b * 61 + x); sy += d * Math.cos(b * 73 + x); zm += d * .0012; }
  for (const [x, c] of RG) if (b >= x && b < x + 1.7) { const k = expo((b - x) / 1.7); cf.strokeStyle = `rgba(${c},${(.5 * (1 - (b - x) / 1.7)).toFixed(3)})`; cf.lineWidth = 22 * (1 - k) + 1; cf.beginPath(); cf.ellipse(960, 540, 1250 * k, 1250 * k, 0, 0, T2); cf.stroke(); }
  // vinheta e faixas de cinema
  const g = cf.createRadialGradient(960, 540, 620, 960, 540, 1180); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,4,.4)'); cf.fillStyle = g; cf.fillRect(0, 0, W, H);
  const beat = Math.pow(1 - b % 1, 4) * .006; document.getElementById('st').style.transform = `translate(${sx.toFixed(2)}px,${sy.toFixed(2)}px) scale(${(1.006 + zm + beat).toFixed(5)})`;
  document.getElementById('fl').style.opacity = f.toFixed(3); prog.style.opacity = Math.min(sg(b, 16, 17), 1 - sg(b, 79.5, 80)).toFixed(3); bars.forEach((e, i) => e.style.width = (100 * sg(b, 16 + 8 * i, 24 + 8 * i)).toFixed(1) + '%');
  document.getElementById('bk').style.opacity = sg(b, 136.4, 137.9).toFixed(3); };
})();
