// What her hand does near her face. salute: two gloved fingers come up, touch the brim and leave with a flick of the wrist (the hat gives a little).
import {T, PI, v3, col, cl, sm, mix, hash, mat, M3, GLASS} from './gfx.js';
import {lathe, brass} from './props.js';
import * as H from './hands.js';
const TWO = {index: [6, 10, 8, 3], middle: [5, 9, 7, -2], ring: [74, 88, 52, -2], pinky: [80, 86, 50, -5], thumb: [26, 46, 34, 44, -30], w: [0, 0]};
export function salute(M, o = {}) {
  const g = new T.Group(), h = H.hand(o.kind || 'black', 'fine'), s = H.sleeve({c: col(.150, .118, .086), len: 22}); g.add(h, s); const S = H.SIZE.s; g.scale.setScalar(S); g.visible = false; const G_ = new T.Group(); G_.add(g); if (o.side) G_.scale.x = -1; M.g.add(G_);
  const P = [[-.62, [-7.8, -9.5, 4.4]], [-.20, [-3.6, .2, 4.0]], [0, [-1.95, 1.80, 2.85]], [.11, [-1.92, 1.86, 2.87]], [.30, [-4.5, 1.55, 3.3]], [.52, [-6.6, -.6, 3.7]], [.95, [-9.6, -9.5, 4.2]]], B = v3(0, 0, 0), X = v3(0, 0, 0), Y = v3(0, 0, 0), Z = v3(0, 0, 0), R = new T.Matrix4();
  const at = u => { let i = 0; while (i < P.length - 2 && u > P[i + 1][0]) i++; const [a, p] = P[i], [b, q] = P[i + 1], k = cl((u - a) / (b - a), 0, 1), m = (j, c) => { const A = P[Math.max(0, j - 1)], C = P[Math.min(P.length - 1, j + 1)]; return (C[1][c] - A[1][c]) / (C[0] - A[0]) * (j === 2 || j === 3 ? .12 : 1); }, d = b - a; return p.map((x, c) => { const k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * x + (k3 - 2 * k2 + k) * d * m(i, c) + (3 * k2 - 2 * k3) * q[c] + (k3 - k2) * d * m(i + 1, c); }); };
  // t0: the instant the fingers touch the brim; o.side 1: the hand on the right of the picture
  const set = (t, t0) => { const u = t - t0; g.visible = u > -.62 && u < .95; const touch = Math.exp(-(((u - .06) / .10) ** 2)) * (u > -.1 ? 1 : 0), after = u > .06 ? Math.exp(-(u - .06) * 5) * Math.sin((u - .06) * 17) : 0; M.tl.x = -.022 * touch + .010 * after; M.tl.z = (o.side ? -1 : 1) * (.016 * touch - .008 * after); if (!g.visible) return;
    const fl = sm(u, .08, .26), dn = sm(u, .34, .85), up = 1 - sm(u, -.55, -.08); h.userData.set(H.alive({...TWO, w: [mix(mix(-14, 20, sm(u, -.3, 0)), -26, fl) * (1 - .6 * dn), mix(0, -16, fl)]}, t, 1, .7));
    // fingers up and inwards, the back of the hand to the lens
    Y.set(mix(.52, .16, fl) + .10 * up, .84, mix(-.26, .05, fl) + .35 * dn).normalize(); Z.set(.22, .10, -1); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y); R.makeBasis(X, Y, Z); g.quaternion.setFromRotationMatrix(R); const p = at(u), q = h.userData.tip.middle || [0, 9, 0], e = v3(...q).multiplyScalar(.345 * S).applyQuaternion(g.quaternion); g.position.set(p[0] - e.x, p[1] - e.y, p[2] - e.z); };
  return {g, h, set};
}

// a path through points in time: [instant, [x, y, z]…], smooth, and still where two points say the same
const way = P => u => { let i = 0; while (i < P.length - 2 && u > P[i + 1][0]) i++; const [a, p] = P[i], [b, q] = P[i + 1], d = b - a, k = cl((u - a) / d, 0, 1), m = (j, c) => { const A = P[Math.max(0, j - 1)], C = P[Math.min(P.length - 1, j + 1)]; const l = P[j][1][c] - A[1][c], r = C[1][c] - P[j][1][c]; return l * r <= 0 ? 0 : (C[1][c] - A[1][c]) / (C[0] - A[0]); }, k2 = k * k, k3 = k2 * k; return p.map((x, c) => (2 * k3 - 3 * k2 + 1) * x + (k3 - 2 * k2 + k) * d * m(i, c) + (3 * k2 - 2 * k3) * q[c] + (k3 - k2) * d * m(i + 1, c)); };
// the magnifying glass: brass rim with its screw, a ferrule, a turned black handle. It stands on its handle (+y), the lens faces z
export function lupe(R = 1.15) {
  const g = new T.Group(), b = brass({ro: .26, me: .94, c: col(.95, .74, .44), sp: 1.0, many: 2, fz: .15, post: '{vec3 q=reflect(-V,N);float g=smoothstep(.15,.75,q.y+.35*q.x)+.55*smoothstep(-.35,-.75,q.y)+.30*smoothstep(.5,.9,-q.x);C+=A*g*(.10+kC*.16);}'}), wood = mat({c: col(.020, .015, .013), ro: .24, sp: .85, many: 2, fs: 'A*=.8+.5*fbm(vec3(oP.x*3.,oP.y*.6,oP.z*3.));'});
  const ring = M3(new T.TorusGeometry(R + .075, .085, 20, 120), b, g); ring.scale.z = 1.7; for (const z of [-.115, .115]) { const r = M3(new T.TorusGeometry(R + .025, .034, 12, 120), b, g); r.position.z = z; }
  const h = new T.Group(); h.position.y = -R - .12; g.add(h);
  lathe([[.0, .02], [.10, .02], [.13, -.02], [.13, -.16], [.17, -.20], [.17, -.26], [.12, -.31], [.11, -.52], [.15, -.58], [.19, -.62], [.20, -.70], [.19, -.95], [.21, -1.0], [.19, -1.05]], b, h, 48);
  lathe([[.185, -1.05], [.20, -1.3], [.235, -1.9], [.25, -2.5], [.235, -3.1], [.20, -3.6], [.21, -3.8], [.15, -3.98], [0, -4.02]], wood, h, 48); const s = M3(new T.SphereGeometry(.055, 16, 10), b, h); s.position.set(.15, -.09, 0); return g;
}
// she lifts the glass to one eye, looks through it, and lowers it. t0: the glass is in place; o.hold: how long; o.eye 1: the eye on the right of the picture
const PINCH = {index: [44, 44, 22, 0], middle: [50, 46, 24, 1], ring: [60, 62, 34, -1], pinky: [64, 66, 36, -4], thumb: [34, 40, 16, 18, -30], w: [-8, 0]};
export function loupe(M, o = {}) {
  const R = o.r || 1.06, S = H.SIZE.s, g = new T.Group(), h = H.hand(o.kind || 'black', 'fine', {seed: 3}), s = H.sleeve({c: col(.150, .118, .086), len: 22}), lu = lupe(R / S); g.add(h, s, lu); g.scale.setScalar(S); g.visible = false; const side = o.side ?? 1, G_ = new T.Group(); G_.add(g); G_.scale.x = side > 0 ? -1 : 1; M.g.add(G_);
  const hold = o.hold ?? 2.4, w = way([[-.85, [5.2, -9.6, 1.9]], [-.34, [1.15, -2.0, .75]], [0, [0, .03, 0]], [.14, [0, 0, 0]], [hold * .55, [-.05, .03, .05]], [hold, [0, -.02, 0]], [hold + .34, [.9, -2.3, .55]], [hold + .85, [5.6, -10.4, 1.4]]]), X = v3(0, 0, 0), Y = v3(0, 0, 0), Z = v3(0, 0, 0), Q = new T.Matrix4(), P0 = v3(0, 0, 0);
  // the pinch: the handle passes between the pads of the thumb and of the two first fingers
  h.userData.set(PINCH); { const a = h.userData.tip.index, c = h.userData.tip.middle, d = h.userData.tip.thumb; P0.set(...a).add(v3(...c)).multiplyScalar(.5).lerp(v3(...d), .5).multiplyScalar(.345); }
  const set = (t, t0, cp = [0, 0, 14.8]) => { const u = t - t0; g.visible = u > -.85 && u < hold + .85; GLASS.on = 0; if (!g.visible) return 0;
    const e = o.eye ?? 1, I = M.U.ir.value[e], sc = M.face.scale.x, ex = (I.w > 0 || I.z < 1 ? I.x - .075 * I.z - .5 : .15 * (e ? 1 : -1)) * sc, ey = M.face.position.y + (I.z < 1 ? I.y - .093 * I.z - .5 : .15) * sc, d = w(u), cz = 4.15 + d[2], on = (a, b) => a + (b - a) * cz / cp[2], up = sm(u, -.8, -.05) * (1 - sm(u, hold + .02, hold + .8)), tr = .018 * up, cx = on(ex, cp[0]) + side * d[0] + tr * Math.sin(t * 5.1) + tr * Math.sin(t * 2.3 + 1), cy = on(ey, cp[1]) - .02 + d[1] + tr * Math.sin(t * 4.3 + 2);
    h.userData.set(H.alive({...PINCH, w: [mix(-34, -8, up) + 1.5 * Math.sin(t * 1.3), mix(14, 0, up)]}, t, 2, .35));
    Y.set(mix(.10, .46, up) + .015 * Math.sin(t * 1.7), .86, mix(-.35, .06, up)).normalize(); Z.set(.10 + .5 * (1 - up), .06, -1); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y); Q.makeBasis(X, Y, Z); g.quaternion.setFromRotationMatrix(Q);
    // the glass sits in the fingers; the hand is where the glass needs it
    const hy = 1.80; lu.position.set(P0.x, P0.y + hy + R / S, P0.z); const c = lu.position.clone().multiplyScalar(S).applyQuaternion(g.quaternion); g.position.set((side > 0 ? -cx : cx) - c.x, cy - c.y, cz - c.z);
    g.updateMatrixWorld(true); G_.updateMatrixWorld(true); lu.updateMatrixWorld(true); const m = lu.matrixWorld, r = R / S * .985; GLASS.c.setFromMatrixPosition(m); GLASS.x.set(r, 0, 0).applyMatrix4(m).sub(GLASS.c); GLASS.y.set(0, r, 0).applyMatrix4(m).sub(GLASS.c); GLASS.on = 1; GLASS.m = o.m ?? 1.9; return up; };
  return {g, h, set, lupe: lu};
}
// a gloved finger on her lips. t0: the finger is there; o.hold: how long; o.side 1: the hand on the right of the picture. The finger follows her mouth, wherever the head goes
const ONE = {index: [3, 5, 4, 0], middle: [70, 92, 54, 0], ring: [76, 92, 56, -2], pinky: [78, 88, 54, -4], thumb: [18, 46, 36, 48, -38], w: [4, 0]};
export function hush(M, o = {}) {
  const S = H.SIZE.s, g = new T.Group(), h = H.hand(o.kind || 'black', 'fine', {seed: 7}), s = H.sleeve({c: col(.150, .118, .086), len: 22}); g.add(h, s); g.scale.setScalar(S); g.visible = false; const side = o.side ?? 1, G_ = new T.Group(); G_.add(g); G_.scale.x = side > 0 ? -1 : 1; M.g.add(G_);
  const hold = o.hold ?? 1.5, w = way([[-.80, [4.4, -9.8, 2.4]], [-.30, [.95, -2.1, .95]], [-.03, [.05, -.06, .12]], [.05, [0, 0, 0]], [hold, [0, .03, 0]], [hold + .12, [.02, .05, .16]], [hold + .42, [1.2, -1.6, 1.0]], [hold + .95, [5.0, -10.2, 1.9]]]), X = v3(0, 0, 0), Y = v3(0, 0, 0), Z = v3(0, 0, 0), Q = new T.Matrix4(), last = [0, -1.6];
  const mouth = () => { const I = M.U.ir.value, sc = M.face.scale.x; if (I[0].w > .15 && I[1].w > .15) { const [a, b] = I.map(i => [i.x - .075 * i.z - .5, i.y - .093 * i.z - .5]), [l, r] = a[0] < b[0] ? [a, b] : [b, a], d = [r[0] - l[0], r[1] - l[1]]; last[0] = ((l[0] + r[0]) / 2 + d[1] * 1.10) * sc; last[1] = M.face.position.y + ((l[1] + r[1]) / 2 - d[0] * 1.10) * sc; } return last; };
  const set = (t, t0, cp = [0, 0, 14.8]) => { const u = t - t0; g.visible = u > -.80 && u < hold + .95; if (!g.visible) return 0; const d = w(u), up = sm(u, -.75, -.04) * (1 - sm(u, hold + .06, hold + .9)), [mx, my] = mouth(), cz = (o.z ?? 1.75) + d[2], on = (a, b) => a + (b - a) * cz / cp[2], kiss = Math.exp(-(((u - .07) / .07) ** 2)), tr = .010 * up;
    h.userData.set(H.alive({...ONE, index: [ONE.index[0] + 5 * kiss + 12 * (1 - up), 5 + 3 * kiss + 16 * (1 - up), 4 + 10 * (1 - up), 0], w: [mix(-30, 4, up), mix(18, 0, up)]}, t, 3, .30));
    const yaw = o.yaw ?? .62; Y.set(mix(.55, .13, up) + .012 * Math.sin(t * 1.9), .98, mix(-.30, .05, up)).normalize(); Z.set(Math.sin(yaw), .04, -Math.cos(yaw)); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y); Q.makeBasis(X, Y, Z); g.quaternion.setFromRotationMatrix(Q);
    const e = v3(...h.userData.tip.index).multiplyScalar(.345 * S).applyQuaternion(g.quaternion), x = on(mx, cp[0]) + side * d[0] + tr * Math.sin(t * 3.7), y = on(my, cp[1]) + .42 + d[1] + tr * Math.sin(t * 2.9 + 1); g.position.set((side > 0 ? -x : x) - e.x, y - e.y, cz - e.z); return up; };
  return {g, h, set, hold};
}
