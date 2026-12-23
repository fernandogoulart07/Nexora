// CLEAN HANDS: the room. A round table with a hole in the middle, twelve places: the one who launched the token, and the eleven that received it.
import {T, L, PI, cl, sg, mix, sm, out, hash, v3, col, cvs, ctex, scene, M3, mat, surf} from './gfx.js';
import * as P from './props.js'; import * as H from './hands.js';
const G = () => new T.Group(), TAU = 2 * PI;
export const RW = 27.5, RS = 41, N_ = 12, ang = i => -i * TAU / N_;               // where the wrists are, where they sit
export const CASEROWS = [['0xd0b3…e440', 1], ['0x8ab8…364c', 1], ['0xe913…5a22', 2], ['0x0a6e…119e', 0], ['0x1bcc…1143', 0], ['0x06de…f2d1', 0], ['0xaf3a…5359', 3], ['0x52c7…a037', 0], ['0x8afc…380c', 0], ['0xa067…6bce', 1], ['0xd0f7…c32f', 0]];
export function table() { const g = G(), r = P.lacquer(0); r.geometry.dispose(); r.geometry = new T.RingGeometry(14, 35, 160, 6); g.add(r);
  const rim = mat({c: col(.030, .018, .012), ro: .2, sp: .8, many: 1}), br = P.brass({ro: .22, many: 1}), tor = (R, y, a, m) => { const o = M3(new T.TorusGeometry(R, a, 14, 220), m, g); o.rotation.x = PI / 2; o.position.y = y; return o; }; tor(35.2, -.35, .42, rim); tor(14, -.35, .42, rim); tor(34.3, .0, .07, br); tor(14.8, .0, .06, br); return g; }
// a hand on the table: lie(roll) 0 palm down … 1 palm up; the arm stays where it is. hand.py is a RIGHT hand: thumb towards +x with the palm down.
// The left one is its mirror (side -1), and it turns the other way, so that both thumbs start inside and go over the top to the outside
export function onTable(kind, o = {}) {
  const g = G(), h = H.hand(kind, o.size || 'far', o); g.add(h); const c = H.cuff(); g.add(c); g.rotation.order = 'YXZ'; g.rotation.x = PI / 2;
  const R_ = {side: 1}, lie = (roll, lift = 0, tilt = 0) => { h.rotation.y = R_.side * PI * roll; g.position.y = .78 + .55 * Math.sin(PI * roll) + lift; g.rotation.x = PI / 2 - tilt; }; lie(0); return Object.assign(R_, {g, h, lie, pose: h.userData.set, u: h.userData.u, tip: h.userData.tip});
}
// somebody at his place: facing the middle of the ring, both arms on the table. h: the hand that will be turned over, l: the other one
export function seat(i, o = {}) {
  const g = G(), a = ang(i), s = o.none ? null : H.sitter(i + (o.tone || 0)); g.position.set(Math.sin(a) * RS, 0, Math.cos(a) * RS); g.rotation.y = a + PI; if (s) g.add(s);
  const m = H.suit(i + (o.tone || 0)), arm = (q, w, e) => { const sh = [q * 6.4, 10.2, .1], el = [q * e[0], e[1], e[2]], d = v3(w[0] - el[0], 0, w[1] - el[2]).normalize(), yaw = Math.atan2(d.x, d.z), h = onTable(o.kind || 'white', {size: o.size, seed: i * 2 + (q > 0 ? 1 : 0)}); h.g.position.set(w[0], .78, w[1]); h.g.rotation.y = yaw; if (q > 0) { h.h.scale.x = -1; h.side = -1; } g.add(h.g); if (s) g.add(H.arm(sh, el, [w[0] - d.x * 2.0, .95, w[1] - d.z * 2.0], m)); else h.g.children[1].visible = false; h.yaw = yaw; return h; };
  const R = {i, g, s, h: arm(-1, o.w || [-2.3, RS - RW], o.e || [6.6, 1.9, 4.2])}; if (!o.none) R.l = arm(1, o.w2 || [6.2, RS - RW - 2.6], o.e2 || [9.4, 1.9, 2.6]); return R;
}
export const wallS = () => { const o = M3(new T.PlaneGeometry(150, 80), mat({c: col(.185, .135, .098), ro: .78, sp: .10, many: 1, fs: 'float pn=smoothstep(.05,.0,abs(fract(oP.x*.07)-.5)*14.);A*=(.62+.75*fbm(oP*.35))*(.94+.12*vn(oP*7.))*(oP.y<-19.?mix(1.,.4,pn):1.);A*=1.-.5*smoothstep(.35,.0,abs(oP.y+19.));N=normalize(N+(vec3(fbm(oP*1.6),fbm(oP*1.6+6.),.47)-.47)*.22);'})); return o; };

// her, seen from far away: hat with its red band, trench coat, the torch in her hand
export function her() { const g = G(), TR = [.115, .088, .062], cl_ = H.suit(TR), s = H.sitter(7, {cloth: TR, band: [.42, .010, .016]}); s.position.y = 5.5; g.add(s); const t = H.torch(); t.scale.setScalar(.62); t.position.set(-4.6, 13.6, 8.6); g.add(t);
  g.add(H.arm([-6.4, 15.6, .1], [-7.6, 9.6, 3.2], [-4.9, 13.2, 5.6], cl_)); g.add(H.arm([6.4, 15.6, .1], [8.2, 8.4, -1.0], [6.8, 1.6, 1.4], cl_)); const h = H.hand('black', 'far'); h.userData.set('grip'); h.rotation.set(PI / 2, 0, 0); h.position.set(-5.2, 13.4, 5.0); g.add(h);
  M3(surf((u, v) => { const a = u * TAU, r = mix(5.6, 8.4, v ** 1.2) + .28 * Math.sin(a * 7 + 1) * v, q = 1 - .16 * v; return [Math.cos(a) * r, mix(9.2, -14, v), Math.sin(a) * r * .72 * q]; }, 90, 40, 1), cl_, g); { const b = M3(new T.TorusGeometry(5.72, .42, 10, 60), H.suit([.075, .056, .040]), g); b.rotation.x = PI / 2; b.scale.set(1, .72, 1.7); b.position.y = 8.6; }
  M3(surf((u, v) => { const a = u * TAU, back_ = .5 - .5 * Math.sin(a), r = mix(2.5, 3.5, v), y = mix(17.0, 18.6 + 2.6 * back_, v); return [Math.cos(a) * r, y, -.8 + Math.sin(a) * r * .95]; }, 50, 12, 1), cl_, g);                     // the collar, turned up
M3(surf((u, v) => { const a = PI * (.92 + 1.16 * u), w = 2.55 + .75 * Math.sin(PI * Math.min(1, v * .82 + .12)) ** 1.2 - .5 * v * v, y = mix(24.6, 15.6 + .9 * Math.sin(u * 23) * .5 + .5 * Math.sin(u * 51), v); return [Math.cos(a) * w, y, -.9 + Math.sin(a) * w * 1.02 + .13 * Math.sin(u * 60 + v * 5)]; }, 160, 30), mat({c: col(.030, .021, .016), ro: .40, sp: .55, many: 1}), g); g.torch = t; return g; }
// small lamps of a room where people drink: what is far behind her
export function bulbs(n = 26) { const g = G(), O = []; for (let i = 0; i < n; i++) { const red = hash(i + 2) > .74, k = .5 + 1.2 * hash(i + 9), m = new T.MeshBasicMaterial({color: 0xffffff}), o = M3(new T.SphereGeometry(.16 + .22 * hash(i + 4), 14, 10), m, g); m.color.setRGB(...(red ? [6 * k, .3 * k, .2 * k] : [5.5 * k, 3.6 * k, 1.7 * k])); o.layers.disable(1); o.position.set((hash(i) - .5) * 86, 3 + 24 * hash(i + 60) ** 1.4, -14 - 34 * hash(i + 30)); O.push([o, m.color.clone(), hash(i + 90)]); } g.dim = (k, t = 0) => O.forEach(([o, c, s]) => o.material.color.copy(c).multiplyScalar(k * (.94 + .06 * Math.sin(t * (5 + 9 * s) + s * 40)))); return g; }
