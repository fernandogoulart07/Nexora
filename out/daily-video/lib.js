// Base dos vídeos curtos do dia (15 s, 32 batidas a 128 BPM, batida = 0,46875 s). Tudo é função pura do tempo: __frame(t).
// Cada v1.js/v2.js/v3.js define as cenas com scene(a, b, f) e o fundo com BG = (c, t, b) => …
const B = 60 / 128, W = 1920, H = 1080, T2 = Math.PI * 2, BEATS = 32;
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k), ein = k => k * k * k, io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const back = k => 1 + 2.4 * Math.pow(k - 1, 3) + 1.4 * Math.pow(k - 1, 2), hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const $ = i => document.getElementById(i), cb = $('bg').getContext('2d'), cf = $('fg').getContext('2d');
const el = (c, h, p) => { const d = document.createElement('div'); d.className = c; d.innerHTML = h || ''; (p || $('dom')).appendChild(d); return d; };
const E = (c, h, p) => el('e ' + c, h, p), scenes = [], txt = (e, v) => { if (e._t !== v) e.textContent = e._t = v; };
let BG = () => {};
const scene = (a, b, f) => { const s = {a, b, d: el('sc')}; f(s); scenes.push(s); };
function P(e, x, y, o = {}) {
  const op = o.o === undefined ? 1 : o.o; if (op <= .003) { if (e._v !== 0) { e.style.opacity = 0; e._v = 0; } return; } e._v = 1;
  e.style.opacity = op.toFixed(3); if (o.ax === 0 && !e._l) { e._l = 1; e.style.transformOrigin = '0 50%'; }
  e.style.transform = `translate3d(${x.toFixed(2)}px,${y.toFixed(2)}px,${(o.z || 0).toFixed(1)}px) translate(${o.ax === undefined ? -50 : o.ax}%,-50%) rotateX(${(o.rx || 0).toFixed(3)}deg) rotateY(${(o.ry || 0).toFixed(3)}deg) rotate(${(o.r || 0).toFixed(3)}deg) scale(${(o.s === undefined ? 1 : o.s).toFixed(4)})`;
  e.style.filter = (o.bl > .15 ? `blur(${o.bl.toFixed(1)}px) ` : '') + (o.br > 1.01 ? `brightness(${o.br.toFixed(2)})` : '') || 'none';
}
// palavra que bate na batida b0 e corta em b1
function kin(e, b, b0, b1, x, y, s = 1, o = {}) {
  if (b < b0 || b >= b1) return P(e, 0, 0, {o: 0});
  const a = (b - b0) * B, k = expo(cl(a / .34)), f = Math.max(0, 1 - a / .15), ex = o.keep ? 0 : ein(sg(b, b1 - .22, b1)), c = (22 * f).toFixed(1);
  e.style.textShadow = f > .01 ? `-${c}px 0 rgba(255,40,100,.8),${c}px 0 rgba(40,210,255,.8)` : `0 0 70px ${o.glow || 'rgba(80,120,255,.45)'},0 8px 50px rgba(2,3,10,.6)`;
  P(e, x, y, {s: s * mix(1.75, 1, k) * (1 + .03 * a) * (1 + .5 * ex), o: (1 - ex) * (o.o === undefined ? 1 : o.o), bl: (1 - k) * 16 + ex * 18, br: 1 + 1.6 * f, r: o.r || 0});
}
const pop = (e, b, b0, x, y, o = {}) => { if (b < b0) return P(e, 0, 0, {o: 0}); const a = (b - b0) * B, k = back(cl(a / .42)); P(e, x, y + (o.dy === undefined ? 50 : o.dy) * (1 - cl(k)), {...o, s: (o.s || 1) * mix(.6, 1, k), o: cl(a / .09) * (o.o === undefined ? 1 : o.o), br: 1 + 1.4 * Math.max(0, 1 - a / .18)}); };
const slam = (e, b, b0, x, y, o = {}) => { if (b < b0) return P(e, 0, 0, {o: 0}); const k = ein(sg(b, b0, b0 + .3)), a = b - b0; P(e, x, y, {...o, s: (o.s || 1) * (mix(3.2, 1, k) + .012 * a), o: sg(b, b0, b0 + .15) * (o.o === undefined ? 1 : o.o), bl: 14 * (1 - k)}); };
const FL = [], SH = [], RG = [];
const hit = (b, f = .4, s = 9, c = '91,140,255') => { FL.push([b, f]); SH.push([b, s]); RG.push([b, c]); };
const COL = {gold: ['#fff4d6', '#ffc861', '#7a4a10'], blue: ['#dfe8ff', '#3f74ff', '#0a1a66'], green: ['#d9ffee', '#2fbf83', '#06402b'], red: ['#ffe0e4', '#ff4a60', '#5c0a18'], dim: ['#5d6a94', '#26305a', '#0a0f26']}, SP = {};
for (const k in COL) { const c = document.createElement('canvas'); c.width = c.height = 400; const x = c.getContext('2d'), h = x.createRadialGradient(200, 200, 90, 200, 200, 200);
  h.addColorStop(0, COL[k][1]); h.addColorStop(1, 'rgba(0,0,0,0)'); x.globalAlpha = k === 'dim' ? .12 : .5; x.fillStyle = h; x.fillRect(0, 0, 400, 400); x.globalAlpha = 1;
  const g = x.createRadialGradient(162, 150, 6, 200, 200, 122); g.addColorStop(0, COL[k][0]); g.addColorStop(.42, COL[k][1]); g.addColorStop(1, COL[k][2]); x.fillStyle = g; x.beginPath(); x.arc(200, 200, 120, 0, T2); x.fill(); SP[k] = c; }
function ball(c, x, y, r, k, a = 1) { if (r > .5 && a > .004) { const q = r * 400 / 240; c.globalAlpha = a; c.drawImage(SP[k], x - q, y - q, 2 * q, 2 * q); c.globalAlpha = 1; } }
const CUTS = () => scenes.map(s => s.a), SPD = b => CUTS().reduce((a, x) => a + .3 * expo(sg(b, x - .3, x + 2.4)), 0);
// partículas em profundidade: correm mais nas trocas de cena
function dust(c, t, b, rgb, n = 170, al = .8) { const v = t * .13 + SPD(b); c.lineCap = 'round'; for (let i = 0; i < n; i++) { const z = 1 - ((hash(i) + v * (.5 + .5 * hash(i + 9))) % 1), a = hash(i + 50) * T2, r = 90 + 1000 * hash(i + 90), p = z2 => { const k = 1 / (z2 * 1.8 + .12); return [960 + Math.cos(a) * r * k * .55, 540 + Math.sin(a) * r * k * .4]; }, [x, y] = p(z), [x2, y2] = p(z + .012);
  c.strokeStyle = `rgba(${rgb},${(al * (1 - z) * sg(z, 0, .08)).toFixed(3)})`; c.lineWidth = .8 + 3 * (1 - z) ** 3; c.beginPath(); c.moveTo(x, y); c.lineTo(x2, y2); c.stroke(); } }
function floor(c, b, rgb, hy = 720) { c.lineWidth = 2; for (let i = 0; i < 16; i++) { const z = (i + (b * .5) % 1) / 16, y = hy + (H - hy + 60) * z * z; c.strokeStyle = `rgba(${rgb},${(.3 * z).toFixed(3)})`; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.strokeStyle = `rgba(${rgb},.09)`; for (let i = -14; i <= 14; i++) { c.beginPath(); c.moveTo(960 + i * 60, hy); c.lineTo(960 + i * 330, H + 40); c.stroke(); } }
// cartão final, igual nos três (muda a frase e a cor)
function endCard(line, cls, small, rgb, glow) { hit(28, .75, 18, rgb); hit(29, .3, 8, rgb);
  scene(28, 32.1, s => { const lg = E('logo', 'NEXORA', s.d), k = E('kw ' + cls, line, s.d), u = E('chip', 'nexorapons.app', s.d), x = E('chip', '𝕏 @nexora_Pons', s.d), f = E('mono', small, s.d); f.style.cssText += 'font-size:25px;line-height:1.6;letter-spacing:.12em;color:#cbd7f7;text-align:center';
    s.f = l => { const q = expo(sg(l, 0, 1.6)); P(lg, 960, 330, {s: mix(1.35, 1, q) + .006 * l, o: q, bl: 18 * (1 - q)}); kin(k, l, 1, 9, 960, 545, .56, {keep: 1, glow}); pop(u, l, 1.75, 720, 755); pop(x, l, 2.1, 1200, 755); P(f, 960, 935, {o: sg(l, 2, 2.5)}); }; }); }
window.__frame = t => { const b = t / B; cb.globalAlpha = 1; BG(cb, t, b); cf.clearRect(0, 0, W, H);
  for (const s of scenes) { const on = b >= s.a && b < s.b; if (s.on !== on) { s.d.style.visibility = on ? 'visible' : 'hidden'; s.on = on; } if (!on) continue; s.f(b - s.a, b, t); s.g && s.g(cb, b - s.a, t); cb.globalAlpha = 1; }
  let f = 0, sx = 0, sy = 0, zm = 0; for (const [x, k] of FL) if (b >= x && b < x + 1) f = Math.max(f, k * Math.pow(1 - (b - x), 4)); for (const [x, k] of SH) if (b >= x && b < x + 1) { const d = Math.pow(1 - (b - x), 3) * k; sx += d * Math.sin(b * 61 + x); sy += d * Math.cos(b * 47 + x); zm += d * .0012; }
  for (const [x, c] of RG) if (b >= x && b < x + 1.7) { const k = expo((b - x) / 1.7); cf.strokeStyle = `rgba(${c},${(.5 * (1 - (b - x) / 1.7)).toFixed(3)})`; cf.lineWidth = 22 * (1 - k) + 1; cf.beginPath(); cf.arc(960, 540, 1250 * k, 0, T2); cf.stroke(); }
  const g = cf.createRadialGradient(960, 540, 620, 960, 540, 1180); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,4,.42)'); cf.fillStyle = g; cf.fillRect(0, 0, W, H);
  $('st').style.transform = `translate(${sx.toFixed(2)}px,${sy.toFixed(2)}px) scale(${(1.012 + zm + Math.pow(1 - b % 1, 4) * .006).toFixed(5)})`;
  $('fl').style.opacity = f.toFixed(3); $('bk').style.opacity = sg(b, 31.3, 31.95).toFixed(3); };
window.__ready = Promise.all([['300', 'BC'], ['400', 'BC'], ['600', 'BC'], ['700', 'BC'], ['800', 'BC'], ['400', 'PM']].map(([w, f]) => document.fonts.load(`${w} 40px ${f}`)));
