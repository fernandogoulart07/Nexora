"""The partner: a wolf's head for the jacket of bust.py. The skull, the muzzle, the ears are solids melted into each other; the coat of hair is grown on
it, hair by hair, along the way a wolf's hair lies. python3 wolf.py → wolf.json + wolf.bin. The head stands on y = 0 (the collar) and looks to +z."""
import json, os, sys
import numpy as np
from shapes import cap, smin, ell
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../clean-hands')
from bust import mesh, smax
D = os.path.dirname(os.path.abspath(__file__)); A = np.array; O3 = A([0, 0, 0]); rng = np.random.default_rng(7)
def rot(P, a, ax): c, s = np.cos(a), np.sin(a); Q = P.copy(); i, j = [(1, 2), (2, 0), (0, 1)][ax]; Q[:, i], Q[:, j] = c * P[:, i] - s * P[:, j], s * P[:, i] + c * P[:, j]; return Q


def ear(q):                                                      # a leaf, cupped, turned a little out: the tip high, the root wide
    p = rot(rot(q - A([1.62, 6.00, -1.25]), .16, 2), .06, 0); y = p[:, 1]; t = np.clip(y / 3.9, 0, 1); w = 1.22 * (1 - t) ** .78 * (1 + .30 * np.sin(np.pi * t) * (1 - t)); th = .50 * (1 - t) ** .5 + .05
    d = (np.sqrt((p[:, 0] / (w + .02)) ** 2 + (p[:, 2] / (th + .02)) ** 2) - 1) * np.minimum(w, th) * .8; d = np.maximum(d, np.maximum(-y - 1.2, y - 3.9))
    hol = (np.sqrt((p[:, 0] / (w * .68 + .01)) ** 2 + ((p[:, 2] - th * 1.05) / (th * 1.1 + .01)) ** 2) - 1) * np.minimum(w, th) * .6; return smax(d, -np.maximum(hol, y - 3.4), .10)


def head(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T
    d = ell(P, A([0, 4.95, -.75]), A([2.50, 1.80, 2.65])); d = smin(d, ell(q, A([1.35, 4.30, .55]), A([1.35, 1.35, 1.75])), .9)                       # the skull, the cheek bones
    top = cap(P, A([0, 4.30, 1.70]), A([0, 3.92, 5.60]), 1.00, .66); side = cap(q, A([.66, 3.75, 1.6]), A([.36, 3.46, 5.55]), .98, .56); d = smin(d, smin(top, side, .5), .95)      # the muzzle, long and square
    d = smin(d, cap(P, A([0, 4.02, 5.75]), A([0, 3.88, 6.30]), .50, .38), .26); d = smax(d, -cap(q, A([.22, 3.88, 6.72]), A([.46, 3.84, 6.30]), .10, .10), .08)                      # the nose
    jaw = cap(P, A([0, 2.62, 1.0]), A([0, 2.62, 5.00]), .92, .40); d = smin(d, jaw, .34); d = smax(d, -cap(q, A([.0, 3.08, 6.4]), A([1.62, 2.96, 2.1]), .075, .06), .10)             # the lower jaw, the line of the mouth
    d = smin(d, cap(q, A([.30, 5.02, 1.75]), A([1.95, 5.72, .70]), .40, .40), .45); d = smax(d, -ell(q, A([1.18, 4.88, 2.02]), A([.62, .40, .55])), .30)                             # the brow, and the hollow under it
    d = smin(d, ell(q, A([2.35, 3.45, -1.0]), A([1.30, 1.9, 1.5])), .9); d = smin(d, ell(q, A([1.55, 2.30, -.6]), A([1.4, 1.5, 1.8])), .9)                                          # the ruff of the cheeks
    n = cap(P, A([0, 3.0, -1.9]), A([0, -1.4, -1.7]), 2.35, 2.75); d = smin(d, n, 1.3); d = smin(d, ell(P, A([0, .3, .2]), A([2.3, 2.3, 2.0])), 1.2); d = smin(d, ear(q), .30); return smax(d, -y - 1.3, .1)


def lie(V, N):                                                   # which way the hair lies: from the nose back over the skull, down over the cheeks and the neck, up the ears
    x, y, z = V.T; f = np.c_[.55 * x, .35 + 0 * x, -1.0 + 0 * x]; b = np.clip((1.6 - z) / 3, 0, 1)[:, None]; f = f * (1 - b) + b * np.c_[.50 * x, -.9 - .1 * y, -.75 + 0 * x]
    e = np.clip((y - 6.1) / .5, 0, 1)[:, None] * (np.abs(x) > .5)[:, None]; f = f * (1 - e) + e * np.c_[.12 * np.sign(x), 1 + 0 * x, -.1 + 0 * x]; c = np.clip((1.2 - y) / 2, 0, 1)[:, None] * np.clip((z + 1) / 1, 0, 1)[:, None]; f = f * (1 - c) + c * np.c_[.22 * x, -1.2 + 0 * x, .25 + 0 * x]
    f -= N * (f * N).sum(1, keepdims=True); return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-6)


def fur(v, n, f, N_=64000):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); y = (a[:, 1] + b[:, 1] + c[:, 1]) / 3; i = rng.choice(len(f), N_, p=ar / ar.sum()); r = rng.random((N_, 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
    R = a[i] + (b[i] - a[i]) * r[:, :1] + (c[i] - a[i]) * r[:, 1:]; M = n[f[i, 0]]; T = lie(R, M); x, y, z = R.T; ax = np.abs(x)
    L = .28 + .50 * np.clip((1.8 - z) / 2.2, 0, 1) + 1.75 * np.clip((ax - 1.4) / 1.4, 0, 1) * np.clip((4.6 - y) / 1.6, 0, 1) * np.clip((1.4 - z) / 1.2, 0, 1) + .9 * np.clip((2.2 - y) / 2, 0, 1)      # short on the muzzle, long on the ruff and the neck
    L = np.where(z > 3.2, .13, L); L = np.where(y > 6.6, .20 + .22 * (rng.random(N_) < .3), L); L *= .65 + .7 * rng.random(N_); T = T + (np.clip((ax - 1.6) / 1.2, 0, 1) * np.clip((4.8 - y) / 1.4, 0, 1) * np.clip((1.2 - z) / 1.4, 0, 1) * np.clip((y - 1.2) / 1.2, 0, 1))[:, None] * np.c_[1.5 * np.sign(x), -.35 + 0 * x, 0 * x]; T /= np.linalg.norm(T, axis=1, keepdims=True); keep = ~((np.hypot(ax - 1.18, y - 4.86) < .44) & (z > 1.0)) & ~((z > 5.85) & (y > 3.4)); lift = np.where(z > 2.5, .16, .34)[:, None] + .25 * rng.random((N_, 1)); d = T + M * lift + rng.normal(0, .16, (N_, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    return np.c_[R, d * L[:, None], M, rng.random(N_)][keep].astype(np.float32)


if __name__ == '__main__':
    J, blob = {}, b''; v, n, t = mesh(head, (-4.6, -1.6, -5.4), (4.6, 9.8, 6.8), .105); J['head'] = dict(at=len(blob), n=len(v), m=len(t)); blob += v.tobytes() + n.tobytes() + t.tobytes(); F = fur(v, n, t); J['fur'] = dict(at=len(blob), n=len(F)); blob += F.tobytes()
    z = np.arange(4, -1, -.02); q = head(np.c_[np.full_like(z, 1.18), np.full_like(z, 4.86), z]); J['eye'] = [1.18, 4.86, round(float(z[np.argmax(q < 0)]), 3)]
    open(f'{D}/wolf.bin', 'wb').write(blob); json.dump(J, open(f'{D}/wolf.json', 'w')); print(J, len(blob) // 1024, 'KB')
