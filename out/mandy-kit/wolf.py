"""The pack: the head of a wolf for the jacket of bust.py, second sculpture. The skull and the jaw are two solids (the mouth opens), the eye has its hollow, the ear is a cupped leaf; the coat is
grown hair by hair along the way a wolf's hair lies, gathers in tufts, and carries the mask of a wolf: dark on the crown and round the eyes, pale on the muzzle, the cheeks and the throat.
python3 wolf.py → wolf.json + wolf.bin. The head stands on y = 0 (the collar) and looks to +z."""
import json, os
import numpy as np
from scipy.spatial import cKDTree
from shapes import cap, smin, ell
from bust import mesh, smax
D = os.path.dirname(os.path.abspath(__file__)); A = np.array; rng = np.random.default_rng(11); ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
EYE, RE, HINGE = A([1.13, 4.86, 1.40]), .43, A([0, 3.55, -.30])                      # the eyeball, its size, where the jaw turns
def rot(P, a, ax): c, s = np.cos(a), np.sin(a); Q = P.copy(); i, j = [(1, 2), (2, 0), (0, 1)][ax]; Q[:, i], Q[:, j] = c * P[:, i] - s * P[:, j], s * P[:, i] + c * P[:, j]; return Q
lip = lambda z: 3.16 + .10 * np.exp(-((z - 5.7) / .8) ** 2) - .13 * np.exp(-((z - 4.55) / .75) ** 2) + .07 * np.exp(-((z - 3.2) / .9) ** 2)      # the edge of the upper lip: it hangs over the fang


def ear(q):                                                      # wide at the root, a round tip, cupped to the front and turned a little out
    p = rot(rot(rot(q - A([1.70, 6.10, -1.15]), .20, 2), -.05, 0), -.34, 1); y = p[:, 1]; t = np.clip(y / 3.75, 0, 1); w = 1.12 * np.maximum(0, 1 - t ** 1.45) ** .74 * (1 + .14 * np.sin(np.pi * t)) + .03; th = .46 * np.maximum(0, 1 - t ** 2) ** .5 + .06
    d = (np.sqrt((p[:, 0] / (w + .02)) ** 2 + (p[:, 2] / (th + .02)) ** 2) - 1) * np.minimum(w, th) * .8; d = np.maximum(d, np.maximum(-y - 1.4, y - 3.75))
    hol = (np.sqrt((p[:, 0] / (w * .74 + .01)) ** 2 + ((p[:, 2] - th * 1.15) / (th * 1.25 + .01)) ** 2) - 1) * np.minimum(w, th) * .6; return smax(d, -np.maximum(hol, -y - .1), .12)


def skull(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]
    d = ell(P, A([0, 5.10, -1.0]), A([2.42, 1.80, 2.55])); d = smin(d, cap(q, A([2.05, 4.30, -.7]), A([1.18, 4.12, 1.75]), .80, .60), .9)                                     # the vault, the cheek bone
    top = cap(P, A([0, 4.62, 1.30]), A([0, 4.10, 5.45]), .86, .60); side = cap(q, A([.60, 3.86, 1.2]), A([.37, 3.66, 5.35]), .90, .56); d = smin(d, smin(top, side, .5), .85)          # the bridge, the lips on both sides
    d = smin(d, ell(q, A([.52, 3.62, 4.75]), A([.46, .44, .95])), .30)                                                                                                           # the pads the whiskers grow from
    d = smin(d, cap(q, A([.40, 5.24, 1.78]), A([1.80, 5.70, .72]), .40, .38), .50); d = smax(d, -cap(P, A([0, 5.55, 2.45]), A([0, 7.25, .9]), .20, .34), .45)                       # the brow, and the furrow between
    d = smax(d, -ell(q, A([1.18, 4.86, 2.22]), A([.60, .36, .62])), .24); d = smax(d, -(np.linalg.norm(q - EYE, axis=1) - RE - .03), .06)                                           # the hollow under it, the seat of the eye
    d = smin(d, ell(q, A([2.30, 3.35, -1.1]), A([1.30, 1.95, 1.5])), .9); d = smin(d, ell(q, A([1.45, 2.15, -.9]), A([1.45, 1.6, 1.8])), .9)                                    # the ruff
    n = cap(P, A([0, 3.0, -1.9]), A([0, -1.4, -1.7]), 2.35, 2.75); d = smin(d, n, 1.3); d = smin(d, ell(P, A([0, .3, .0]), A([2.4, 2.2, 2.0])), 1.2); d = smin(d, ear(q), .34)
    cut = lip(z) - y - 4 * np.clip((1.55 - z) / .55, 0, 1); d = smax(d, cut, .10); d = smax(d, -cap(P, A([0, 3.02, 1.0]), A([0, 3.12, 5.05]), .70, .40), .10)                      # the mouth: the edge of the lip, the palate
    nose = smin(ell(q, A([.20, 4.16, 5.86]), A([.34, .32, .38])), ell(P, A([0, 4.30, 5.78]), A([.42, .20, .42])), .14); nose = smin(nose, ell(P, A([0, 3.88, 5.96]), A([.17, .30, .20])), .12); nose = smax(nose, -cap(q, A([.19, 4.13, 6.30]), A([.47, 4.02, 6.00]), .105, .06), .07); nose = smax(nose, -cap(P, A([0, 3.5, 6.20]), A([0, 4.24, 6.26]), .03, .03), .06)
    return smax(smin(d, nose, .16), -y - 1.3, .1)


def jaw(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T
    d = cap(q, A([.92, 2.92, .3]), A([.27, 2.84, 4.95]), .56, .33); d = smin(d, ell(P, A([0, 2.62, 2.9]), A([.80, .36, 2.5])), .35); d = smin(d, ell(P, A([0, 2.78, 5.06]), A([.44, .40, .38])), .25)
    d = smin(d, cap(P, A([0, 2.55, .9]), A([0, 2.1, -.9]), .95, 1.35), .8); d = smax(d, y - (3.20 - .05 * np.exp(-((z - 4.4) / .5) ** 2)), .09); return smax(d, -cap(P, A([0, 3.30, .8]), A([0, 3.20, 4.72]), .62, .24), .09)


def lie(V, N, J):                                                # which way the hair lies
    x, y, z = V.T; s = np.sign(x); ax = np.abs(x)
    if J: f = np.c_[.35 * x, -.30 + 0 * x, -1.0 + 0 * x]
    else:
        f = np.c_[.42 * x, .22 + 0 * x, -1.0 + 0 * x]; k = ss(z, 1.7, -.6)[:, None]; f = f * (1 - k) + k * np.c_[.75 * x, -.85 - .10 * y, -.75 + 0 * x]                         # back from the nose, then down over the cheeks
        k = (ss(y, 5.05, 5.7) * ss(z, 2.6, 1.4) * ss(z, -2.6, -1.2) * ss(-ax, -3.0, -1.9))[:, None]; f = f * (1 - k) + k * np.c_[.22 * x, .85 + 0 * x, -.70 + 0 * x]                                # up over the forehead
        k = (ss(y, 5.9, 7.0) * (ax > .5))[:, None]; f = f * (1 - k) + k * np.c_[.10 * s, 1 + 0 * x, -.06 + 0 * x]; k = (ss(y, 2.4, .4) * ss(z, -1.2, .1))[:, None]; f = f * (1 - k) + k * np.c_[.20 * x, -1.2 + 0 * x, .22 + 0 * x]
    f = f - N * (f * N).sum(1, keepdims=True); return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-6)


def tone(R, M, J):                                               # the mask: 0 black … 1 pale
    x, y, z = R.T; ax = np.abs(x); n = rng.normal(0, .07, len(R))
    if J: return np.clip(.86 - .25 * ss(z, 1.2, -.2) + n, 0, 1)
    t = .40 - .24 * ss(y, 5.3, 6.3); pale = ss(z, 1.6, 3.2) * ss(y, 4.45, 3.95) + ss(y, 4.35, 3.3) * ss(z, -1.4, .9); t = t + (.90 - t) * np.clip(pale, 0, 1)
    t += (.40 - t) * ss(z, 1.6, 2.8) * ss(y, 4.15, 4.55) * ss(-ax, -.85, -.35); t += (.78 - t) * np.exp(-((ax - .90) / .34) ** 2 - ((y - 5.52) / .22) ** 2) * (z > .8) * .9          # the bridge; the pale spot over the eye
    g = np.exp(-((np.hypot(ax - 1.17, (y - 4.87) * 1.25) - .42) / .20) ** 2) * (z > .7); t += (.05 - t) * g * .92; ln = np.abs((y - 4.86) + .34 * (ax - 1.6)); t += (.07 - t) * np.exp(-(ln / .20) ** 2) * ss(ax, 1.45, 1.75) * ss(-ax, -3.1, -2.4) * .8      # the dark line of the eye, drawn back over the cheek
    ln = np.abs((ax - .66) - .22 * (z - 2.4)); t += (.10 - t) * np.exp(-(ln / .15) ** 2) * ss(z, 1.9, 2.2) * ss(-z, -3.4, -2.6) * (y > 4.2) * .75; t += (.10 - t) * ss(ax, 2.6, 3.3) * ss(y, 5.4, 4.4) * ss(y, 1.4, 2.8) * .75      # the tear line; the dark edge of the ruff
    e = ss(y, 6.5, 6.9) * (ax > .5); inn = e * ss(M[:, 2], .15, .5); t = t * (1 - e) + e * .16; t = t * (1 - inn) + inn * .62; t += (.72 - t) * ss(y, 2.6, 1.6) * ss(z, -1.0, .4); return np.clip(t + n, 0, 1)


def fur(v, n, f, N_, J=0):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); m = (a + b + c) / 3; w = ar * (1 + 3.4 * ss(m[:, 2], .6, 2.2) + 1.3 * ss(m[:, 1], 6.2, 6.8)) * (1 - .82 * ss(m[:, 2], -2.2, -3.6))      # closer together where it is short, thin at the back nobody sees
    i = rng.choice(len(f), N_, p=w / w.sum()); r = rng.random((N_, 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; R = a[i] + (b[i] - a[i]) * r[:, :1] + (c[i] - a[i]) * r[:, 1:]; M = n[f[i, 0]]; x, y, z = R.T; ax = np.abs(x); T = lie(R, M, J)
    if J: lr = .16; L = .16 + .75 * ss(z, 2.6, .2) + .10 * ss(z, 4.6, 5.2); keep = ~((y > 2.98) & (M[:, 1] > .25)) & ~((y > 3.06)); lift = np.full(N_, .22)
    else:
        ruff = ss(ax, 1.5, 2.6) * ss(y, 4.8, 3.4) * ss(z, 1.4, .1); L = .26 + .42 * ss(z, 1.6, -.4) + 1.50 * ruff + 1.05 * ss(y, 2.4, .6) + .22 * ss(y, 5.2, 6.2) * ss(z, 1.6, .2); L = np.where((y > 5.7) & (ax > 1.1), .24 + .12 * ss(z, .5, -2), L); L = np.where(z > 2.6, .17 + .05 * ss(y, 4.1, 3.5), L); L = np.where((z > 1.2) & (z <= 2.6), .17 + (L - .17) * ss(z, 2.7, 1.2), L)
        E = y > 6.75; inn = E & (M[:, 2] > .2); L = np.where(E, .24, L); L = np.where(inn, .28 + .42 * rng.random(N_) ** 2 * ss(y, 8.6, 6.8), L); T = np.where(inn[:, None], np.c_[-.55 * np.sign(x), .9 + 0 * x, .25 + 0 * x], T); T = T + ruff[:, None] * np.c_[1.35 * np.sign(x), -.45 + 0 * x, .10 + 0 * x]; T /= np.linalg.norm(T, axis=1, keepdims=True)
        eye = np.hypot((ax - 1.17) * .80, y - 4.87 - .16 * (ax - 1.17)) < .285; keep = ~(eye & (z > .9)) & ~((np.hypot(x / .50, (y - 4.12) / .42) < 1) & (z > 5.62)) & ~((y < lip(z) + .07) & (z > 1.2) & (M[:, 1] < -.55)) & ~((y < lip(z) + .035) & (z > 1.7)); lift = np.where(z > 2.4, .0, .30) + .16 * ruff; lr = np.where(z > 2.0, .14, .22)[:, None]
    L = L * (.62 + .72 * rng.random(N_)); d = T + M * (lift[:, None] + lr * rng.random((N_, 1))) + rng.normal(0, .10, (N_, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d *= L[:, None]
    R, M, d, L, keep = R[keep], M[keep], d[keep], L[keep], None; g = rng.choice(len(R), len(R) // 26, replace=False); dist, k = cKDTree(R[g]).query(R); k = g[k]; q = np.clip((L - .22) / .8, 0, 1)[:, None] * .68; tip = R + d; to = R[k] + d[k] * (L / L[k])[:, None] + (R - R[k]) * .30; d = d + (to - tip) * q      # tufts: long hairs lean to the one in the middle
    return np.c_[R, d, M, rng.random(len(R)), tone(R, M, J)].astype(np.float32)


if __name__ == '__main__':
    J, blob = {'eye': EYE.tolist(), 're': RE, 'hinge': HINGE.tolist()}, b''
    for nm, fn, lo, hi, h, N_ in (('skull', skull, (-4.6, -1.6, -5.4), (4.6, 10.2, 6.9), .092, 170000), ('jaw', jaw, (-2.6, .4, -2.8), (2.6, 3.6, 5.8), .060, 16000)):
        v, n, t = mesh(fn, lo, hi, h); J[nm] = dict(at=len(blob), n=len(v), m=len(t)); blob += v.tobytes() + n.tobytes() + t.tobytes(); F = fur(v, n, t, N_, nm == 'jaw'); J[nm + 'fur'] = dict(at=len(blob), n=len(F)); blob += F.tobytes()
    open(f'{D}/wolf.bin', 'wb').write(blob); json.dump(J, open(f'{D}/wolf.json', 'w')); print(J, len(blob) // 1024, 'KB')
