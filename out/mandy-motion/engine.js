// Motor dos vídeos da Mandy: tudo é função do tempo. F(ctx, t) desenha o quadro; as formas leem as batidas de data/<vídeo>.beat.json.
const W = 1920, H = 1080, TAU = Math.PI * 2;
let K = '#000', WH = '#fff', G = '#0f0', B = '#00f', D = '#030', CAP = .686, BT = .5, TR = -.012;   // cores, altura da maiúscula e batida: cada vídeo define
let GL, EV, MN, TX, FX, LG = 'en', IC, WM, c, TQ = 0;   // TQ = instante do quadro (contadores não borram)
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, P = (t, a, d) => cl((t - a) / d), mix = (a, b, k) => a + (b - a) * k;
const eo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x), ei = x => x <= 0 ? 0 : Math.pow(2, 10 * x - 10), io = x => x < .5 ? 8 * x ** 4 : 1 - Math.pow(-2 * x + 2, 4) / 2;
const bk = (x, s = 1.9) => { x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x * x; }, el = x => x <= 0 ? 0 : x >= 1 ? 1 : Math.pow(2, -9 * x) * Math.sin((x * 9 - .75) * TAU / 3) + 1;
const rnd = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function last(n, t) { const a = EV[n] || []; let lo = 0, hi = a.length - 1, r = -1; while (lo <= hi) { const m = lo + hi >> 1; if (a[m][0] <= t + 1e-6) { r = m; lo = m + 1; } else hi = m - 1; } return r; }
const env = (n, t, d = .12) => { const i = last(n, t); if (i < 0) return 0; const e = EV[n][i]; return Math.exp(-(t - e[0]) / d) * (n === 'bass' || n === 'lead' ? 1 : e[1] ?? 1); };
const num = v => Math.round(v).toString().replace(/\B(?=(\d{3})+$)/g, TX.sep);
// ---- letras (contornos interpolados entre as larguras 62, 100 e 125)
const wk = w => w <= 100 ? [0, 1, (w - 62) / 38] : [1, 2, (w - 100) / 25];
function adv(s, w, wt, tr = 0) { const g = GL[wt], [a, b, k] = wk(w); let x = 0; for (let i = 0; i < s.length; i++) { const q = g.g[s[i]]; x += mix(q.a[a], q.a[b], k) + (i < s.length - 1 ? tr : 0); const kn = g.k[s[i] + s[i + 1]]; if (kn) x += mix(kn[a], kn[b], k); } return x; }
function glyph(ch, w, wt) { const q = GL[wt].g[ch], [a, b, k] = wk(w), A = q.d[a], D = q.d[b], v = i => A[i] + (D[i] - A[i]) * k; let j = 0; c.beginPath(); for (const o of q.o) { if (o === 'M') { c.moveTo(v(j), -v(j + 1)); j += 2; } else if (o === 'L') { c.lineTo(v(j), -v(j + 1)); j += 2; } else if (o === 'Q') { c.quadraticCurveTo(v(j), -v(j + 1), v(j + 2), -v(j + 3)); j += 4; } else if (o === 'C') { c.bezierCurveTo(v(j), -v(j + 1), v(j + 2), -v(j + 3), v(j + 4), -v(j + 5)); j += 6; } else c.closePath(); } }
// texto: x,y = âncora na linha de base; al 0 esquerda .5 meio 1 direita; f(i,n,xc) → {x,y,sx,sy,r,a} por letra
function T(s, o) {
  const { x = W / 2, y = H / 2, s: z = 100, w = 100, wt = 900, al = .5, c: col = WH, tr = TR, sx = 1, sy = 1, r = 0, f = null, st = 0 } = o; const g = GL[wt], [a, b, k] = wk(w), tot = adv(s, w, wt, tr);
  c.save(); c.translate(x, y); r && c.rotate(r); c.scale(z * sx, z * sy); c.translate(-tot * al, 0); c.fillStyle = col; if (st) { c.strokeStyle = col; c.lineWidth = st / z; c.lineJoin = 'round'; }
  let p = 0; for (let i = 0; i < s.length; i++) { const q = g.g[s[i]], ad = mix(q.a[a], q.a[b], k); if (s[i] !== ' ') { const m = f ? f(i, s.length, p + ad / 2) : null; if (!m || m.a !== 0) { c.save(); c.translate(p, 0); if (m) { c.translate(ad / 2 + (m.x || 0), (m.y || 0)); m.r && c.rotate(m.r); c.scale(m.sx ?? 1, m.sy ?? 1); c.translate(-ad / 2, 0); if (m.a != null) c.globalAlpha *= m.a; } glyph(s[i], w, wt); st ? c.stroke() : c.fill(); c.restore(); } } p += ad + tr; const kn = g.k[s[i] + s[i + 1]]; if (kn) p += mix(kn[a], kn[b], k); }
  c.restore(); return tot * z * sx;
}
const fit = (s, mw, w = 100, max = 1e4, wt = 900, tr = TR) => Math.min(max, mw / adv(s, w, wt, tr));
const rise = (t, a, d = .34, st = .022, amp = 1) => i => { const k = eo(P(t, a + i * st, d)); return { y: (1 - k) * amp, a: k > .001 ? 1 : 0 }; };           // sobe de trás da linha
function line(s, o, t, a, st = .022) { const z = o.s; c.save(); c.beginPath(); c.rect(-200, o.y - z * .98, W + 400, z * 1.22); c.clip(); T(s, { ...o, f: rise(t, a, .36, st) }); c.restore(); }
const pop = (t, a, d = .3, st = .03) => i => { const k = bk(P(t, a + i * st, d)); return { sx: k, sy: k, y: (1 - k) * -.3, a: k > .01 ? 1 : 0 }; };
// ---- formas
const bg = q => { c.fillStyle = q; c.fillRect(-60, -60, W + 120, H + 120); };
const dot = (x, y, r, q = G, sx = 1, sy = 1) => { if (r <= 0) return; c.fillStyle = q; c.beginPath(); c.ellipse(x, y, r * sx, r * sy, 0, 0, TAU); c.fill(); };
const ring = (x, y, r, lw, q) => { if (r <= 0 || lw <= 0) return; c.strokeStyle = q; c.lineWidth = lw; c.beginPath(); c.arc(x, y, r, 0, TAU); c.stroke(); };
const rr = (x, y, w, h, r, q) => { if (w <= 0 || h <= 0) return; c.fillStyle = q; c.beginPath(); c.roundRect(x, y, w, h, Math.min(r, w / 2, h / 2)); c.fill(); };
const at = (x, y, z, r, fn) => { c.save(); c.translate(x, y); r && c.rotate(r); Array.isArray(z) ? c.scale(z[0], z[1]) : c.scale(z, z); fn(); c.restore(); };
const note = (s, y, q, a = 1, x = W / 2, al = .5, z = 34) => { c.save(); c.globalAlpha *= a; T(s, { x, y, s: Math.min(z, fit(s, 1780, 100, 99, 600, .004)), wt: 600, w: 100, al, c: q, tr: .004 }); c.restore(); };
// ---- Mandy (quadros com contorno) e o Altcoinist
const IM = new Map(); let miss = [];
function mandy(n, i, x, y, h, fl = 1) { const m = MN[n]; i = ((Math.floor(i) % m.n) + m.n) % m.n; const k = n + '/' + String(i).padStart(3, '0'), b = IM.get(k); if (!b) { miss.push(k); return; } IM.delete(k); IM.set(k, b); const z = h / m.h; c.save(); c.translate(x, y); c.scale(z * fl, z); c.drawImage(b, -m.w / 2, -m.h); c.restore(); }
const dance = (n, t, x, y, h, fl) => mandy(n, (MN[n].off || 0) + t * MN[n].n / 4, x, y, h, fl);      // 8 tempos por volta
async function load(ks) { await Promise.all(ks.map(async k => { const r = await fetch(`work/m/${k}.webp`); IM.set(k, await createImageBitmap(await r.blob())); })); while (IM.size > 90) { const k = IM.keys().next().value; IM.get(k).close(); IM.delete(k); } }
const icon = (x, y, z, q) => at(x, y, z / 128, 0, () => { c.translate(-88, -87.5); c.fillStyle = q; c.fill(IC, 'evenodd'); });     // só o "A", sem a moldura
const mark = (x, y, h, q) => { const z = h / 86; at(x, y, z, 0, () => { c.translate(-232, -88); c.fillStyle = q; WM.forEach(p => c.fill(p, 'evenodd')); }); return 680 * z; };   // esquerda, centro vertical
// ---- entradas de cena (o recorte abre em cima da cena anterior)
const wipe = { circ: (t, x, y) => () => { c.beginPath(); c.arc(x, y, eo(t) * 1300, 0, TAU); c.clip(); }, right: t => () => { c.beginPath(); c.rect(-60, -60, (W + 120) * eo(t), H + 120); c.clip(); }, left: t => () => { const w = (W + 120) * eo(t); c.beginPath(); c.rect(W + 60 - w, -60, w, H + 120); c.clip(); }, up: t => () => { const h = (H + 120) * eo(t); c.beginPath(); c.rect(-60, H + 60 - h, W + 120, h); c.clip(); }, down: t => () => { c.beginPath(); c.rect(-60, -60, W + 120, (H + 120) * eo(t)); c.clip(); },
  cols: t => () => { c.beginPath(); for (let i = 0; i < 8; i++) { const h = (H + 120) * eo(cl(t * 1.7 - i * .09)); i % 2 ? c.rect(i * 240, -60, 241, h) : c.rect(i * 240, H + 60 - h, 241, h); } c.clip(); }, cut: () => () => {} };
const S = [], scene = (a, b, tr, d, fn) => S.push({ a, b, tr, d, fn }); let DROPS = [], V = "";
// ============================================================ quadro
function F(ctx, t) {
  c = ctx; c.setTransform(1, 0, 0, 1, 0, 0); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; let i = S.length - 1; while (i > 0 && S[i].a > t + 1e-6) i--; const s = S[i], drop = DROPS.reduce((m, d) => Math.max(m, t >= d ? Math.exp(-(t - d) / .16) : 0), 0);
  c.save(); const z = 1 + .010 * env('kick', t, .11) + .03 * drop; c.translate(960 + Math.sin(t * 95) * 16 * drop, 540 + Math.cos(t * 83) * 12 * drop); c.scale(z, z); c.translate(-960, -540);
  const u = s.d ? (t - s.a) / s.d : 1; if (u < 1 && i) { c.save(); S[i - 1].fn(t); c.restore(); } c.save(); if (u < 1) wipe[s.tr](cl(u), 960, 540)(); c.globalAlpha = 1; s.fn(t); c.restore(); c.restore();
}
async function init(v) {
  V = v; const j = async f => (await fetch(f)).json(); GL = await j(`data/${v}.glyphs.json`); for (const w in GL) GL[w].g['−'] ??= GL[w].g['–']; CAP = GL[900].cap; const bt = await j(`data/${v}.beat.json`); EV = bt.ev; BT = 60 / bt.bpm; MN = await j('data/mandy.json'); TX = await j(`data/${v}.text.json`); FX = await j(`data/${v}.facts.json`);
  if (typeof setup === 'function') await setup();
}
// desfoque de movimento: n subquadros somados dentro do obturador
const CV = document.createElement('canvas'), AC = document.createElement('canvas'); CV.width = AC.width = W; CV.height = AC.height = H; const cx1 = CV.getContext('2d', { alpha: false }), ax = AC.getContext('2d', { alpha: false });
async function frame(n, fps, sub, sh = .7) { TQ = n / fps; for (let k = 0; k < sub; k++) { const t = n / fps + (k / sub) * sh / fps; miss = []; F(cx1, t); if (miss.length) { await load([...new Set(miss)]); miss = []; F(cx1, t); } ax.globalAlpha = 1 / (k + 1); ax.drawImage(CV, 0, 0); } ax.globalAlpha = 1; }
async function shot(n, fps, sub, q = .95) { await frame(n, fps, sub); const b = await new Promise(r => AC.toBlob(r, 'image/jpeg', q)); const u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); }
