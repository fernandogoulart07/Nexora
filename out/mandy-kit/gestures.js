// What her hand does near her face. salute: two gloved fingers come up, touch the brim and leave with a flick of the wrist (the hat gives a little).
import {T, PI, v3, col, cl, sm, mix, hash} from './gfx.js';
import * as H from './hands.js';
const TWO = {index: [6, 10, 8, 3], middle: [5, 9, 7, -2], ring: [74, 88, 52, -2], pinky: [80, 86, 50, -5], thumb: [26, 46, 34, 44, -30], w: [0, 0]};
export function salute(M, o = {}) {
  const g = new T.Group(), h = H.hand(o.kind || 'black', 'fine'), s = H.sleeve({c: col(.150, .118, .086), len: 22}); g.add(h, s); g.scale.setScalar(.80); g.visible = false; const G_ = new T.Group(); G_.add(g); if (o.side) G_.scale.x = -1; M.g.add(G_);
  const P = [[-.62, [-7.8, -9.5, 4.4]], [-.20, [-3.6, .2, 4.0]], [0, [-1.95, 1.80, 2.85]], [.11, [-1.92, 1.86, 2.87]], [.30, [-4.3, 3.0, 4.2]], [.52, [-5.4, 1.2, 4.9]], [.95, [-8.8, -9.5, 4.6]]], B = v3(0, 0, 0), X = v3(0, 0, 0), Y = v3(0, 0, 0), Z = v3(0, 0, 0), R = new T.Matrix4();
  const at = u => { let i = 0; while (i < P.length - 2 && u > P[i + 1][0]) i++; const [a, p] = P[i], [b, q] = P[i + 1], k = cl((u - a) / (b - a), 0, 1), m = (j, c) => { const A = P[Math.max(0, j - 1)], C = P[Math.min(P.length - 1, j + 1)]; return (C[1][c] - A[1][c]) / (C[0] - A[0]) * (j === 2 || j === 3 ? .12 : 1); }, d = b - a; return p.map((x, c) => { const k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * x + (k3 - 2 * k2 + k) * d * m(i, c) + (3 * k2 - 2 * k3) * q[c] + (k3 - k2) * d * m(i + 1, c); }); };
  // t0: the instant the fingers touch the brim; o.side 1: the hand on the right of the picture
  const set = (t, t0) => { const u = t - t0; g.visible = u > -.62 && u < .95; const touch = Math.exp(-(((u - .06) / .10) ** 2)) * (u > -.1 ? 1 : 0), after = u > .06 ? Math.exp(-(u - .06) * 5) * Math.sin((u - .06) * 17) : 0; M.tl.x = -.022 * touch + .010 * after; M.tl.z = (o.side ? -1 : 1) * (.016 * touch - .008 * after); if (!g.visible) return;
    const fl = sm(u, .08, .26), dn = sm(u, .34, .85), up = 1 - sm(u, -.55, -.08); h.userData.set(H.alive({...TWO, w: [mix(mix(-14, 20, sm(u, -.3, 0)), -26, fl) * (1 - .6 * dn), mix(0, -16, fl)]}, t, 1, .7));
    // fingers up and inwards, the back of the hand to the lens
    Y.set(mix(.52, -.12, fl) + .10 * up, .84, mix(-.26, .05, fl) + .35 * dn).normalize(); Z.set(.22, .10, -1); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y); R.makeBasis(X, Y, Z); g.quaternion.setFromRotationMatrix(R); const p = at(u), q = h.userData.tip.middle || [0, 9, 0], e = v3(...q).multiplyScalar(.345 * .80).applyQuaternion(g.quaternion); g.position.set(p[0] - e.x, p[1] - e.y, p[2] - e.z); };
  return {g, h, set};
}
