"""Her suit for the office (25/12/2026): cut to her measure, not a coat worn over it. A jacket with peak lapels that roll out of the cloth, a collar that lies round the neck, sleeves set into padded shoulders,
a shirt whose collar holds the neck, a silk tie with its dimple under a gold bar. Units of mandy.js (chin at y = -3, the lens in front, +z).
The body and the sleeves are solids; everything that is folded cloth is a sheet laid over them ("drape"), with a rolled edge. python3 tailor.py → tailor.json + tailor.bin (read by tailor.js)"""
import json, os
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from shapes import cap, smin, ell
from bust import mesh, smax
D = os.path.dirname(os.path.abspath(__file__)); A = np.array; ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); lerp = lambda a, b, k: a + (b - a) * k
SX = 6.05                                                                       # where the sleeve is set in


def body(P):                                                                    # shoulders with their pads, chest, waist
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); s = A([1, 1, 1.14])
    d = cap(q * s, A([0, -5.35, -2.75]) * s, A([5.45, -6.34, -2.62]) * s, 1.62, 1.12) / 1.05
    d = smin(d, ell(P, A([0, -10.9, -2.05]), A([4.95, 6.0, 2.75])), 1.7); d = smin(d, ell(q, A([2.05, -10.4, -.62]), A([2.05, 2.0, 1.55])), 1.5)
    d = smin(d, ell(P, A([0, -21.5, -2.0]), A([5.3, 6.4, 3.1])), 2.6); return smin(d, cap(P, A([0, -5.6, -2.70]), A([0, -3.9, -2.78]), 2.05, 1.62), 1.5)


def sleeve(P):                                                                  # the one at +x: a full head, an arm a little bent, the cloth breaking at the elbow
    x, y, z = P.T; d = cap(P, A([5.78, -6.66, -2.60]), A([6.75, -13.0, -2.45]), 1.24, 1.22); d = smin(d, cap(P, A([6.75, -13.0, -2.45]), A([6.30, -20.8, -.7]), 1.22, 1.0), .8)
    a = np.arctan2(z + 2.5, x - 6.2); return smax(d - .10 * (1 - np.abs(np.sin(y * .80 + .55 * np.sin(a + .5) + .6))) ** 1.5 * ss(y, -9.0, -12.0) - .035 * np.sin(y * 1.9 + 1.6 * a) * ss(y, -7.4, -9.5), -y - 20.6, .1)


def jacket(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]
    d = body(P) - .055 * np.sin(ax * 1.5 + y * 1.05 + .6) * ss(y, -9.5, -12.5)      # the pull towards the button
    d = d + .10 * np.exp(-((ax - 4.95 - .05 * (y + 7)) / .55) ** 2) * ss(y, -6.6, -8.2) * (z > -2.6)                                   # the hollow in front of the arm
    sl = sleeve(q); d = smin(d, sl, .26); d = d + .050 * np.exp(-((d_seam(q)) / .10) ** 2) * (y > -10.5)
    return smax(smax(d, -y - 20.4, .1), -cap(P, A([0, -5.3, -2.70]), A([0, -2.0, -2.75]), 1.98, 2.02), .06)
def d_seam(q): return q[:, 0] - 5.62 - .10 * (q[:, 1] + 6.4) - .055 * (q[:, 2] + 2.6) ** 2


# ---- cloth laid over the body
GX, GY = np.linspace(-6.5, 6.5, 131), np.linspace(-15, -3.6, 116)
def front():                                                                    # how far forward the cloth is, seen from the lens
    X, Y = np.meshgrid(GX, GY, indexing='ij'); z = np.full(X.shape, 3.0)
    for _ in range(90): z -= np.clip(jacketless(np.c_[X.ravel(), Y.ravel(), z.ravel()]), -.4, .4).reshape(X.shape) * .8
    return RegularGridInterpolator((GX, GY), z, bounds_error=False, fill_value=None)
def jacketless(P): return body(P)
def grad(f, P, e=.04): n = np.stack([f(P + np.eye(3)[i] * e) - f(P - np.eye(3)[i] * e) for i in range(3)], 1); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
def drape(P, off, w, f=body, it=8):                                             # moved until it is `off` above the cloth below (w: how strictly)
    s = P.shape; P = P.reshape(-1, 3).copy(); off, w = np.broadcast_to(off, s[:-1]).reshape(-1), np.broadcast_to(w, s[:-1]).reshape(-1)
    for _ in range(it): d = f(P); P -= grad(f, P) * ((d - off) * np.where(d < off, 1, w) * .9)[:, None]
    return P.reshape(s)
def smooth(P, k, ax):
    for _ in range(k): Q = P.copy(); P = np.moveaxis(P, ax, 0); Q = P.copy(); Q[1:-1] = .25 * P[:-2] + .5 * P[1:-1] + .25 * P[2:]; P = np.moveaxis(Q, 0, ax)
    return P
def spline(K, n, at=None):                                                      # through points, evenly: K = [(x, y, z)…]
    from scipy.interpolate import PchipInterpolator, CubicSpline
    K = A(K, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; t /= t[-1]; return PchipInterpolator(t, K)(np.linspace(0, 1, n) if at is None else at)


def finish(P, uv, th=.075, roll=0., rows=6):
    """P[u, v]: the upper face of a sheet, v = 0 the inner line, v = 1 the free edge. The free edge is turned under (th = thickness); roll: the inner line is a fold, turned under with this radius"""
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    if n[..., 2].mean() < 0: n = -n
    e = P[:, -1] - P[:, -3]; e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; m = n[:, -2]; r = th / 2; E = [P[:, -1] + e * r * np.sin(a) - m * r * (1 - np.cos(a)) for a in np.linspace(0, np.pi, rows + 1)[1:]]
    back = P[:, ::-1] - n[:, ::-1] * th; B = [back[:, 1:, :]] ; C = [P, np.stack(E, 1), *B]; U = [uv, np.repeat(uv[:, -1:], rows, 1), uv[:, ::-1][:, 1:]]
    if roll:
        i = P[:, 0] - P[:, 2]; i /= np.linalg.norm(i, axis=1, keepdims=True) + 1e-9; m = n[:, 1]; F = [P[:, 0] + i * roll * np.sin(a) - m * roll * (1 - np.cos(a)) for a in np.linspace(np.pi, 0, 10)[:-1]]; C = [np.stack(F, 1), P, np.stack(E, 1)]; s_ = uv[:, :1] - uv[:, 1:2]; s_ = s_ / (np.linalg.norm(P[:, :1] - P[:, 1:2], axis=2, keepdims=True) + 1e-9); U = [uv[:, :1] + s_ * roll * np.linspace(np.pi, 0, 10)[:-1][None, :, None], uv, np.repeat(uv[:, -1:], rows, 1)]
    return np.concatenate(C, 1), np.concatenate(U, 1)
def solid(P, uv):                                                               # grid → points, normals, uv, triangles
    nu, nv = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    i = np.arange(nu * nv).reshape(nu, nv); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(); t = np.r_[np.c_[a, b, c], np.c_[b, d, c]]
    return P.reshape(-1, 3).astype(np.float32), n.reshape(-1, 3).astype(np.float32), uv.reshape(-1, 2).astype(np.float32), t.astype(np.uint32)
def mirror(s): v, n, u, t = s; k = A([-1, 1, 1], np.float32); return v * k, n * k, u * A([-1, 1], np.float32), t[:, ::-1]
def join(L): o = 0; V, N, U, T_ = [], [], [], []; [(V.append(v), N.append(n), U.append(u), T_.append(t + o), o := o + len(v)) for v, n, u, t in L]; return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(T_).astype(np.uint32)


# the pattern, right half (x > 0): roll line R, free edge O, peak, notch
BTN = (.10, -13.6); NE = (1.92, -5.55); PK = (4.36, -6.00); NC = (3.06, -6.50); CT = (3.62, -5.92)
def lapel(Z):
    n, k = 120, 14; u = np.r_[np.linspace(0, 1, n), np.linspace(1, 1.0, 0)]; up = .90
    r = lambda t: np.c_[lerp(BTN[0], NE[0], t) - .16 * np.sin(np.pi * t), lerp(BTN[1], NE[1], t)]                                          # from the button to the neck, with a little belly
    t1 = np.linspace(0, up, n) ** 1.0; t2 = np.linspace(up, 1, k + 1)[1:]; ro = r(np.r_[t1, t2] ** 1.0)
    b = lambda s: ((1 - s) ** 3)[:, None] * A([BTN]) + (3 * s * (1 - s) ** 2)[:, None] * A([[2.55, -13.0]]) + (3 * s * s * (1 - s))[:, None] * A([[3.52, -9.6]]) + (s ** 3)[:, None] * A([PK])
    ed = np.r_[b(np.linspace(0, 1, n)), A([PK]) + np.linspace(0, 1, k + 1)[1:, None] * (A([NC]) - A([PK])) + np.c_[np.zeros(k), -.05 * np.sin(np.pi * np.linspace(0, 1, k + 1)[1:])]]
    v = np.linspace(0, 1, 40); XY = ro[:, None] + v[None, :, None] * (ed - ro)[:, None]; ds = np.linalg.norm(ed - ro, axis=1)[:, None]; dist = ds * v; edge = ds * (1 - v); tall = ss(ro[:, 1], -13.6, -11.5)[:, None]
    off = .10 + tall * (.30 * np.exp(-(dist / .60) ** 2) + .075 * ss(dist, .5, 2.3) + .05 * np.sin(np.clip(dist / 2.6, 0, 1) * np.pi)) - .05 * np.exp(-(edge / .12) ** 2); gorge = np.r_[np.zeros(n), np.linspace(0, 1, k)][:, None]; off = off - .06 * gorge ** 3 * ss(v, 1.0, .9)[None]
    P = np.concatenate([XY, (Z(XY.reshape(-1, 2)).reshape(XY.shape[:2]) + off)[..., None]], 2); low = drape(P, .10, 0.); P[..., 2] = np.maximum(P[..., 2], low[..., 2])
    # the thread runs along the free edge, as a good tailor lays it: u across the lapel (from the edge), v along it
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ed, axis=0), axis=1))]; q = ed[: n]; ye = np.r_[q[:, 1], q[-1, 1] + 1.5]; xe = np.r_[q[:, 0], q[-1, 0] + 1.5 * (q[-1, 0] - q[-12, 0]) / (q[-1, 1] - q[-12, 1])]; o = np.argsort(ye); E_ = (np.interp(XY[..., 1], ye[o], xe[o]) - XY[..., 0]) * .955
    uv = np.stack([np.maximum(E_, 0) + .0, np.repeat(L_[:, None], 40, 1)], -1); return finish(P, uv, .085, .10), P


def collar(Z):                                                                  # from the notch, over the shoulder, to the middle of the back
    n, k = 90, 8; z2 = lambda x, y: float(Z([[x, y]])[0]); E, C_, T_ = (*NE, z2(*NE) + .34), (*NC, z2(*NC) + .16), (*CT, z2(*CT) + .20)
    ro = spline([E, (2.10, -4.98, -1.42), (2.18, -4.50, -2.35), (2.00, -4.14, -3.45), (1.30, -3.92, -4.35), (0, -3.84, -4.72)], n + k); out = spline([T_, (3.72, -5.42, -1.30), (3.62, -5.06, -2.35), (3.15, -4.95, -3.60), (2.0, -5.25, -4.75), (0, -5.55, -5.20)], n)
    ed = np.r_[A([C_]) + np.linspace(0, 1, k + 1)[:-1, None] * (A([T_]) - A([C_])), out]; v = np.linspace(0, 1, 30); P = ro[:, None] + v[None, :, None] * (ed - ro)[:, None]; ds = np.linalg.norm(ed - ro, axis=1)[:, None]; dist = ds * v
    P[..., 1] += .20 * np.sin(np.pi * v ** .7) * ss(np.arange(n + k), 6, 30)[:, None]; w = ss(v, .25, .9)[None] * .9; off = .13 + .05 * ss(dist, .4, 1.6) + .16 * np.exp(-(dist / .5) ** 2); P = drape(P, off, w); P = smooth(smooth(P, 3, 0), 1, 1)
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ro, axis=0), axis=1))]; uv = np.stack([np.repeat(L_[:, None], 30, 1), dist * np.ones_like(P[..., 0])], -1); return finish(P, uv, .085, .10), P


NR, NZ = 1.74, -2.66                                                             # the neck: radius, axis
ring = lambda a, r=NR + .05: np.stack([np.sin(a) * r, -3.86 - .30 * np.cos(a) - .16 * np.cos(a) ** 2, NZ + np.cos(a) * r * .95], -1)
def shirt(Z):
    x, y = np.linspace(-2.75, 2.75, 90), np.linspace(-13.6, -4.35, 150); X, Y = np.meshgrid(x, y, indexing='ij'); X = X / 2.75 * np.minimum(2.75, lerp(BTN[0], NE[0], np.clip((Y - BTN[1]) / (NE[1] - BTN[1]), 0, 2)) + .42); s = np.abs(X); z = Z(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape) + .035 + .022 * np.sin(Y * 1.7 + X * 1.3) * ss(s, .4, 1.4) + .030 * np.exp(-(X / .30) ** 8)
    z = np.minimum(z, NZ + 1.80 + (-4.35 - Y) * .38); P = np.stack([X, Y, z], -1); return P, np.stack([X, Y], -1)
def shirt_collar(Z):                                                             # it stands round the neck and falls over itself in two long points
    n = 110; a = np.r_[np.linspace(.022, np.pi, n)]; T_ = ring(a); T_[:, 1] += .02; z2 = lambda x, y: float(Z([[x, y]])[0]); tip = A([1.34, -6.02, z2(1.34, -6.02) + .20])
    lo = spline([tip, (1.72, -5.42, z2(1.72, -5.42) + .26), (2.10, -4.86, -1.62), (2.12, -4.52, -2.60), (1.70, -4.36, -3.9), (0, -4.25, -4.62)], n); v = np.linspace(0, 1, 34); P = T_[:, None] + v[None, :, None] * (lo - T_)[:, None]
    nr = P - A([0, 0, NZ]); nr[..., 1] = 0; nr /= np.linalg.norm(nr, axis=2, keepdims=True); ds = np.linalg.norm(lo - T_, axis=1)[:, None]; P = P + nr * (.10 * np.sin(np.pi * np.clip(v, 0, 1) ** .6) + .05 * (1 - np.exp(-v * 14)))[None, :, None]
    P = drape(P, .10, 0.); L_ = np.linspace(0, 1, n); return finish(P, np.stack([np.repeat(L_[:, None], 34, 1), np.repeat(v[None], n, 0)], -1), .06, .045), P
def band():                                                                      # the inside of the collar, against the neck
    a = np.linspace(.0, np.pi, 80); v = np.linspace(0, 1, 8); T_ = ring(a, NR + .03); P = T_[:, None] + v[None, :, None] * A([0, -1.0, 0]) + 0.; return P, np.stack(np.meshgrid(a, v, indexing='ij'), -1)
def tie(Z):
    y = np.linspace(-5.35, -13.4, 140); w = np.interp(-y, [5.3, 5.9, 7.2, 9.5, 13.4], [.27, .36, .52, .68, .84]); c = .045 * np.sin((y + 5.3) * .7); k = np.linspace(-1, 1, 41); X = c[:, None] + w[:, None] * k; z0 = Z(np.c_[np.zeros_like(y), y]) + .16
    pl = ss(-y, 5.3, 6.6)[:, None]; dim = np.exp(-(k / .26) ** 2)[None] * np.exp(-((-y - 5.55) / .85) ** 2)[:, None]; fl = .13 * (1 - np.abs(k) ** 2.2)[None] * (.55 + .45 * pl) - .125 * dim + .05 * np.exp(-((np.abs(k) - .42) / .16) ** 2)[None] * np.exp(-((-y - 5.7) / 1.1) ** 2)[:, None]
    P = np.stack([X, np.repeat(y[:, None], 41, 1), z0[:, None] + fl + .02 * np.sin(y * 1.3)[:, None]], -1); uv = np.stack([X, P[..., 1]], -1); return P, uv
def knot(P):                                                                     # four in hand: a wedge a little askew, one turn of silk across it
    x, y, z = P.T; u = (y + 4.84) / .46; xx = x - .03 - .05 * u; w = .385 + .115 * u; dz = .30 + .03 * u; z0 = KZ + .10 * (-u); r = (np.abs(xx / w) ** 2.6 + np.abs((z - z0) / dz) ** 2.4) ** (1 / 2.5)
    d = smax((r - 1) * .26, np.abs(y + 4.84 - .03 * (x / .4) ** 2) - .47, .22); return d - .022 * np.exp(-((y + 4.91 + .55 * x) / .05) ** 2) * 0 + .030 * np.exp(-((y + 4.61 - .50 * x) / .055) ** 2) + .022 * np.exp(-((y + 5.05 - .42 * x) / .05) ** 2) - .015


if __name__ == '__main__':
    J, blob = {}, b''
    def put(name, s):
        global blob; v, n, u, t = s; J[name] = dict(at=len(blob), n=len(v), m=len(t)); blob += v.astype(np.float32).tobytes() + n.astype(np.float32).tobytes() + u.astype(np.float32).tobytes() + t.astype(np.uint32).tobytes(); print(name, len(v), 'points', len(t), 'triangles')
    Z = front(); (lp, lu), LP = lapel(Z); (cp, cu), CP = collar(Z); KZ = float(Z([[0, -5.05]])[0]) + .30
    put('lapel', join([solid(lp, lu), mirror(solid(lp, lu))])); put('collar', join([solid(cp, cu), mirror(solid(cp, cu))])); put('shirt', solid(*shirt(Z))); (sp, su), _ = shirt_collar(Z); b = solid(*band()); put('points', join([solid(sp, su), mirror(solid(sp, su))])); put('band', join([b, mirror(b)])); put('tie', solid(*tie(Z)))
    for n, f, lo, hi, h in (('jacket', jacket, (-8.4, -20.8, -6.4), (8.4, -3.2, 2.2), .075), ('knot', knot, (-.75, -5.6, KZ - .6), (.75, -4.3, KZ + .6), .024)): v, nn, t = mesh(f, lo, hi, h); put(n, (v, nn, np.c_[v[:, 0], v[:, 1]], t[:, ::-1]))
    z = lambda x, y, o=0.: round(float(Z([[x, y]])[0]) + o, 3); J['knot_z'] = KZ
    open(f'{D}/tailor.bin', 'wb').write(blob); json.dump(J, open(f'{D}/tailor.json', 'w')); print(len(blob) // 1024, 'KB')
