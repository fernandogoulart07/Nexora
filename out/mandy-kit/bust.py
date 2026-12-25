"""The people round the table: a head (a tailor's dummy: brow, nose, mouth, ears, jaw, and nothing that says who) and a double-breasted jacket, both
as solids. python3 bust.py → bust.json + bust.bin. Units of the film (1 = 2.9 cm); the head stands on y = 0 (the collar), the jacket on the table."""
import json, os
import numpy as np
from skimage.measure import marching_cubes
from shapes import cap, smin, ell
D = os.path.dirname(os.path.abspath(__file__)); A = np.array; smax = lambda a, b, k: -smin(-a, -b, k)


def mesh(field, lo, hi, h):
    g = [np.arange(a, b, h) for a, b in zip(lo, hi)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1); V = np.concatenate([field(p) for p in np.array_split(X.reshape(-1, 3), 40)]).reshape(X.shape[:3]); v, f, _, _ = marching_cubes(V, 0, spacing=(h,) * 3); v = v + A(lo); e = h * .35
    n = np.stack([field(v + np.eye(3)[i] * e) - field(v - np.eye(3)[i] * e) for i in range(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; return v.astype(np.float32), n.astype(np.float32), f[:, ::-1].astype(np.uint32)


def head(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T
    d = ell(P, A([0, 5.3, -.25]), A([2.45, 2.75, 3.05])); d = smin(d, ell(P, A([0, 3.5, .75]), A([1.95, 2.5, 2.1])), 1.1)                 # skull, face
    d = smin(d, cap(q, A([.0, 1.55, 2.0]), A([.55, 1.62, 1.85]), .62, .60), .8); d = smin(d, cap(q, A([.8, 1.7, 1.55]), A([1.85, 3.0, -.2]), .52, .50), .9)      # chin, jaw
    d = smin(d, cap(q, A([.25, 4.82, 2.62]), A([1.45, 4.86, 2.05]), .34, .30), .5); d = smin(d, cap(q, A([1.35, 3.55, 1.85]), A([1.9, 3.95, .9]), .42, .40), .7)      # brow, cheek bone
    d = smax(d, -ell(q, A([.98, 4.28, 2.95]), A([.60, .36, .62])), .5); d = smin(d, ell(q, A([.95, 4.22, 2.10]), A([.50, .34, .44])), .18)                    # the hollow of the eye, a closed lid
    d = smin(d, cap(P, A([0, 4.55, 2.72]), A([0, 3.35, 3.38]), .20, .34), .32); d = smin(d, ell(q, A([.30, 3.20, 3.05]), A([.28, .22, .30])), .18)                  # nose
    d = smin(d, cap(q, A([0, 2.47, 2.84]), A([.72, 2.38, 2.50]), .20, .09), .18); d = smin(d, cap(q, A([0, 2.12, 2.80]), A([.60, 2.20, 2.48]), .22, .09), .18); d = smax(d, -cap(q, A([0, 2.29, 3.16]), A([.82, 2.27, 2.72]), .10, .05), .12)      # lips
    ear = ell(q - A([2.52, 3.95, -.35]), A([0, 0, 0]), A([.30, .82, .52])); ear = smax(ear, -ell(q - A([2.78, 4.0, -.22]), A([0, 0, 0]), A([.22, .52, .30])), .15); d = smin(d, ear, .22)
    n = cap(P, A([0, 2.6, -.9]), A([0, -1.6, -1.2]), 1.62, 1.85); return smax(smin(d, n, .8), -y - 1.2, .1)


W_, H_ = 8.0, 13.6                                                               # half the shoulders, height of the neck over the table
def coat(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]
    d = cap(q * [1, 1, 1.45], A([.0, 11.8, 0]), A([W_ - 1.9, 10.5, 0]), 2.9, 2.25) / 1.15; d = smin(d, ell(P, A([0, 5.0, .15]), A([6.6, 9.4, 3.9])), 1.8); d = smin(d, ell(P, A([0, -3.5, .1]), A([6.0, 8.0, 3.7])), 2)
    fold = .07 * np.sin(ax * 2.1 + y * .9) * np.exp(-((y - 4) / 5) ** 2) + .06 * np.sin(y * 1.9 + ax * .8 + 2 * np.sin(x * .4)) * np.clip((9 - y) / 6, 0, 1); d = d + fold
    f = z + 3.0 > 0
    # the opening for the shirt: a V down to the button; the lapels lie on the chest, thicker than the cloth, with their notch
    v = np.clip((y - 4.2) / 8.6, 0, 1.2); hw = 2.15 * v ** .9; d = np.where(f, smax(d, -(np.maximum(ax - hw, 0) * -1 + 0.0 + (np.where(ax < hw, 1, -1) * .34)), .06), d) if False else d
    lap = hw + np.where(y > 9.4, 2.55 - .75 * np.clip((y - 9.4) / 2.4, 0, 1), 2.9 * np.clip((y - 4.2) / 5.2, 0, 1) ** .75); notch = np.clip(1 - np.abs(y - 9.55 - .28 * (ax - hw)) / .16, 0, 1) * np.clip((ax - hw - 1.1) / .3, 0, 1)
    on = np.clip((lap - ax) / .10, 0, 1) * np.clip((ax - hw + .05) / .12, 0, 1) * (z > 0) * np.clip((y - 4.0) / .3, 0, 1) * (1 - notch); d = d - .20 * on
    wrap = np.clip((x + 1.9 + .02 * y) / .08, 0, 1) * (z > 0) * np.clip((4.6 - y) / .5, 0, 1); d = d - .09 * wrap                    # the left front lies over the right one
    d = d + .55 * np.clip((hw - ax) / .10, 0, 1) * (z > 0) * np.clip((y - 4.2) / .4, 0, 1)                                             # and the shirt lies deeper
    c = cap(P, A([0, 11.0, -1.0]), A([0, 14.3, -1.2]), 2.35, 2.05); c = smax(c, -cap(P, A([0, 10.0, -.9]), A([0, 16.0, -1.0]), 1.95, 1.75), .1); front = z - .9 - .55 * (13.9 - y); c = smax(c, front, .15); d = smin(d, c, .35)      # collar of the jacket
    hole = cap(P, A([0, 12.2, -.55]), A([0, 17.0, -1.0]), 2.18, 2.45); d = smax(d, -smax(hole, 12.1 - .32 * z - y, .1), .14); return smax(d, -y - 5, .1)


if __name__ == '__main__':
    J, blob = {'H': H_, 'W': W_}, b''
    for n, f, lo, hi, h in (('head', head, (-3.4, -1.6, -4.2), (3.4, 8.6, 4.2), .115), ('coat', coat, (-9.6, -5.6, -5.0), (9.6, 15.6, 5.2), .15)):
        v, nn, t = mesh(f, lo, hi, h); J[n] = dict(at=len(blob), n=len(v), m=len(t)); blob += v.tobytes() + nn.tobytes() + t.tobytes(); print(n, len(v), 'points')
    def front(x, y):                                            # where the cloth is, looking from the front
        z = np.arange(5.2, -1, -.02); v = coat(np.c_[np.full_like(z, x), np.full_like(z, y), z]); return float(z[np.argmax(v < 0)])
    ys = np.linspace(4.25, 12.7, 40); J['edge'] = [[round(2.15 * min(1.2, (y - 4.2) / 8.6) ** .9 + .03, 3), round(float(y), 3), round(front(2.15 * min(1.2, (y - 4.2) / 8.6) ** .9 + .16, y), 3)] for y in ys]
    lp = lambda y: 2.15 * min(1.2, (y - 4.2) / 8.6) ** .9 + (2.55 - .75 * min(1, max(0, (y - 9.4) / 2.4)) if y > 9.4 else 2.9 * ((y - 4.2) / 5.2) ** .75)
    for n, a, b in (('lap', 4.4, 9.36), ('col', 9.8, 12.2)): J[n] = [[round(lp(y) - .06, 3), round(float(y), 3), round(front(lp(y) - .16, y), 3)] for y in np.linspace(a, b, 26)]
    open(f'{D}/bust.bin', 'wb').write(blob); json.dump(J, open(f'{D}/bust.json', 'w')); print(len(blob) // 1024, 'KB')
