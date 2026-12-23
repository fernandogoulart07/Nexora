// THE PARTNER: case 005. A slow waltz, 90 to the minute: a beat is 2/3 s, a bar of three is 2 s, and every cut falls on a bar. The chair of THE BOSS was
// empty: just a wallet. A second wallet comes back in 20 launches, 17 of them the Boss's. It is a wolf in a double-breasted suit. Numbers of case.json,
// read on the chain on 23 December 2026, 22:36 UTC.
import {T, W, H, PI, cl, sg, mix, sm, out, inn, back, hash, v3, col, cvs, ctex, scene, L, F, R, lamp, lights, blinds, white, render, plate, ov, OV, M3, mat, surf, NOISE} from './gfx.js';
import {mandy} from './mandy.js';
import * as P from './props.js';
import {wallet, token} from './boss_props.js';
const TAU = 2 * PI, f = (n, u) => new FontFace(n, `url(${u})`).load().then(x => document.fonts.add(x)); await Promise.all([f('Lime', 'fonts/lime.woff2'), f('Elite', 'fonts/elite.woff2')]);
const HA = await import('./hands.js'), D = await import('./den.js'), WO = await import('./wolf.js');
const J = async u => (await fetch(u)).json(), CREAM = '#fdf0d2', RED = '#d3141c', GOLD = '#e8bd6c', SAY = await J('lines.json'), BR = 2, B = BR / 3, b = (n, q = 0) => n * BR + q * B;
// ---- type
function letters(s, size, x, y, t, t0, t1, o = {}) {                          // every letter lands on its own, and the line leaves in one breath
  if (t < t0 || t > t1) return; ov.save(); ov.font = `${size}px ${o.f || 'Lime'}`; ov.textBaseline = 'alphabetic'; ov.textAlign = 'center'; const ls = (o.ls ?? .02) * size, w = [...s].map(c => ov.measureText(c).width + ls), q = inn(t, t1 - .16, t1, 2), sp = 1 + .012 * (t - t0) + q * .10, tot = (w.reduce((a, b) => a + b, 0) - ls) * sp; let X = x - tot * (o.al ?? .5);
  [...s].forEach((c, i) => { const a = t0 + i * (o.d ?? .022), k = out(t, a, a + .34, 4), cx = X + (w[i] - ls) * sp / 2; X += w[i] * sp; if (t < a || c === ' ') return; const bl = (1 - k) * 16 + q * 14, z = mix(o.from ?? 1.9, 1, k); ov.save(); ov.translate(cx, y + (1 - k) * (o.dy ?? 0)); ov.scale(z, z); ov.globalAlpha = sg(t, a, a + .06) * (1 - q) * (o.a ?? 1); if (bl > .4) ov.filter = `blur(${bl.toFixed(1)}px)`; ov.shadowColor = 'rgba(4,2,1,.95)'; ov.shadowBlur = o.sh ?? 34; ov.shadowOffsetY = 5; ov.fillStyle = o.c || CREAM; ov.fillText(c, 0, 0); if (bl <= .4) { ov.shadowBlur = 8; ov.fillText(c, 0, 0); } ov.restore(); }); ov.restore();
}
function typed(s, size, x, y, t, t0, t1, o = {}) {                            // typewriter: whole words, in time with the voice when w is given
  if (t < t0 || t > t1) return; ov.save(); ov.font = `${size}px Elite`; ov.textBaseline = 'alphabetic'; ov.textAlign = 'left'; const W_ = ov.measureText(s).width; let X = x - W_ * (o.al ?? .5); const n = o.w ? (() => { let c = 0; s.split(' ').forEach((p, i) => { if (t >= t0 + o.w[i]) c += p.length + 1; }); return c; })() : Math.floor((t - t0) * (o.cps || 30)) + 1; ov.shadowColor = 'rgba(4,2,1,1)'; ov.shadowBlur = 22; ov.fillStyle = o.c || CREAM; ov.globalAlpha = 1 - sg(t, t1 - .15, t1);
  [...s].forEach((c, i) => { const cw = ov.measureText(c).width; if (i < n && c !== ' ') { ov.save(); ov.translate(X + cw / 2, y + (hash(i + size) - .5) * size * .05); ov.rotate((hash(i * 3 + 1) - .5) * .035); ov.textAlign = 'center'; for (let k = 0; k < 2; k++) ov.fillText(c, 0, 0); ov.restore(); } X += cw; }); ov.restore();
}
const shadeBox = (x, y, w, h, a) => { ov.save(); ov.globalAlpha = a; ov.translate(x, y); ov.scale(w, h); const g = ov.createRadialGradient(0, 0, .05, 0, 0, 1); g.addColorStop(0, 'rgba(20,8,3,.92)'); g.addColorStop(.6, 'rgba(20,8,3,.5)'); g.addColorStop(1, 'rgba(20,8,3,0)'); ov.fillStyle = g; ov.fillRect(-1, -1, 2, 2); ov.restore(); };
const says = (n, a, b, size, y, t, t1, o = {}) => { const l = SAY[n], w = l.t.split(' ').slice(a, b); typed(w.join(' '), size, o.x ?? 960, y, t, l.shift + l.w[a], t1, {w: l.w.slice(a, b).map(x => x - l.w[a] - .03), ...o}); };
const near = (h, x, y, dx = 0, dy = 0, z = 0) => { const d = h * 2.352; return {p: [x + dx * d, y + dy * d, z + d * Math.sqrt(Math.max(.1, 1 - dx * dx - dy * dy))], to: [x, y, z], fov: 24, foc: d, vol: .5, v0: d * .35, v1: d + 14}; }, dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
const P0 = {ex: 1, bl: .5, vg: 1, gr: 1, fl: 0, rd: 0, bk: 0, ab: .0025, sp: .80, rn: 0, fg: 0}, post = o => { for (const k in P0) F[k].value = o[k] ?? P0[k]; F.ir.value.set(...(o.ir || [.5, .5, 3])); F.ry.value.set(...(o.ry || [.5, .5, 0, 0])); F.sh.value.set((hash(Math.floor(o.t * 24)) - .5) * .0011 + (o.sx || 0), (hash(Math.floor(o.t * 24) + 50) - .5) * .0013 + (o.sy || 0)); };
const kick = (t, t0, a = .012) => { const u = t - t0; return u < 0 || u > .5 ? 0 : a * Math.exp(-u * 9) * Math.sin(u * 70); }, flick = t => .92 + .10 * Math.sin(t * 13.7) * Math.sin(t * 5.1) + .05 * Math.sin(t * 31);
