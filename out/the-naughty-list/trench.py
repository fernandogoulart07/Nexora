"""Her trench coat, cut like the suit of the pack (suit.py): the body with its lapels folded back, the straps on the shoulders and the flap against the rain, a sleeve, the shirt, the tie and its knot, each a solid
of its own, in the units of mandy.js (the chin at y = -2.4, the lens in front, +z). python3 trench.py → trench.json + trench.bin"""
import json, os
import numpy as np
from shapes import cap, smin, ell
from bust import mesh, smax
D = os.path.dirname(os.path.abspath(__file__)); A = np.array; Y0 = -13.4; ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1)); ridge = lambda x: 1 - np.abs(np.sin(x)) ** .7
hw = lambda y: 1.95 * np.clip((y - Y0) / 8.2, 0, 1.15) ** .80
lap = lambda y: hw(y) + 3.05 * np.clip((y - Y0) / 6.3, 0, 1.06) ** .62                       # how far the lapel lies out
top = lambda t: -5.15 - .66 * t + .14 * t * t * .5                                                                              # where it ends under the collar, t = from the fold outwards


def torso(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T
    d = cap(q * [1, 1, 1.18], A([0, -5.35, -2.45]), A([5.75, -6.45, -2.45]), 1.95, 1.45) / 1.08; d = smin(d, ell(P, A([0, -10.4, -1.85]), A([5.55, 6.0, 3.05])), 1.5); d = smin(d, ell(q, A([2.0, -10.3, -.35]), A([1.95, 1.8, 1.75])), 1.3)
    return smin(d, ell(P, A([0, -20.5, -1.9]), A([5.6, 6.2, 3.3])), 2.6)


YT = np.linspace(-15, -4, 60)
def first(f, xs, ys):
    z = np.arange(3.5, -5, -.02); return [float(z[np.argmax(f(np.c_[np.full_like(z, x), np.full_like(z, y), z]) < 0)]) for x, y in zip(xs, ys)]
ZT = A(first(torso, np.zeros(60), YT)); chest = lambda x, y: np.minimum(np.interp(y, YT, ZT), np.interp(y, [-6.6, -5.4, -4.4], [9, -.05, -.62])) - .045 * x * x


def coat(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]; d = torso(P); f = z > -2.0; h, l = hw(y), lap(y)
    th = np.arctan2(y + 8.4, 6.2 - ax); r = np.hypot(y + 8.4, 6.2 - ax); d = d - .20 * ridge(th * 5.0 + .4 * np.sin(r)) * np.exp(-((r - 1.9) / 1.5) ** 2) * ss(ax, 5.9, 4.6) - .17 * ridge(ax * 1.15 + (y + 13) * .22 + .8 * np.sin(x * .8)) * ss(y, -11.0, -14.5) - .09 * np.sin(ax * 1.7 + y * .9 + x * .2) * ss(y, -8, -11)
    d = d - .13 * np.clip((-x - .9) / .18, 0, 1) * np.clip((y + 9.6 + .10 * (x + 3.4) ** 2 - .4) / .18, 0, 1) * np.clip((ax - h - .3) / .3, 0, 1) * f                                                                     # the flap over the right shoulder
    s = (ax - 5.05) / 1.75; w = .66 + .08 * s; tip = np.clip(1 - np.maximum(0, (-s - .62) / .38) ** 2, 0, 1); st = np.clip((w * np.sqrt(tip) - np.abs(z + 1.75)) / .16, 0, 1) * np.clip((ax - 3.35) / .16, 0, 1) * (y > -7.6); d = d - .16 * st                          # the straps
    on = np.clip((l - ax) / .11, 0, 1) * np.clip((ax - h + .06) / .14, 0, 1) * f * np.clip((y - Y0 + .1) / .3, 0, 1) * np.clip((top(ax - h) - y) / .11, 0, 1); lift = .13 + .17 * np.exp(-((ax - h) / .42) ** 2) + .09 * ss(ax, l - 1.0, l); d = d - lift * on
    d = smin(d, sleeve(q), .32) + .060 * np.exp(-((ax - 5.75 - .12 * (y + 6.4) - .10 * (z + 2.4) ** 2 * .5) / .13) ** 2) * (y > -10.2); d = d - .08 * np.clip((x + 2.0 + .02 * y) / .07, 0, 1) * f * np.clip((Y0 + .4 - y) / .5, 0, 1); d = d + .95 * np.clip((h - ax) / .08, 0, 1) * f * np.clip((y - Y0) / .4, 0, 1)
    d = smax(d, np.minimum(np.minimum(y - top(ax - h), z + 1.7), 3.0 - ax), .05)
    hole = cap(P, A([0, -5.6, -2.5]), A([0, -1.0, -2.8]), 2.25, 2.7); return smax(smax(d, -smax(hole, -5.0 - .42 * (z + 2.4) - y, .1), .14), -y - 20.2, .1)


def sleeve(P):                                                   # the one at +x
    x, y, z = P.T; d = cap(P, A([5.95, -6.72, -2.45]), A([7.15, -13.2, -2.25]), 1.60, 1.42); d = smin(d, cap(P, A([7.15, -13.2, -2.25]), A([6.7, -20.5, -.4]), 1.42, 1.20), .8)
    return smax(d - .19 * ridge(y * .95 + .9 * np.sin(np.arctan2(z + 2.3, x - 6.8) + .6)) * ss(y, -7.6, -10.5) - .05 * np.sin(y * 2.6 + 2.2 * z + x) * ss(y, -9, -12), -y - 20.4, .1)
def shirt(P): x, y, z = P.T; ax = np.abs(x); s = chest(x, y) - .50 + .030 * np.sin(y * 2.1 + x) * ss(ax, .3, 1.6); return np.maximum.reduce([z - s, s - .45 - z, ax - np.minimum(hw(y) + .55, 2.6), y + 4.35 + .34 * np.maximum(0, ax - 1.1) ** 1.5, Y0 - .3 - y]) * .8 - .02 * np.exp(-(ax / .26) ** 2)
def tie(P):
    x, y, z = P.T; ax = np.abs(x); w = np.interp(y, [-14, -11, -8, -6, -5.3], [.80, .74, .56, .34, .27]); s = chest(x, y) - .33 + .13 * np.maximum(0, 1 - (ax / w) ** 2) - .12 * np.exp(-(x / .11) ** 2) * ss(y, -7.0, -5.6) + .03 * np.sin(y * 1.1); return np.maximum.reduce([np.abs(z - s) - .05, ax - w, y + 5.15, -13.9 - y]) * .8
def knot(P): x, y, z = P.T; u = (y + 5.06) / .42; w = .37 + .13 * u; r = np.sqrt((x / w) ** 2 + ((z - chest(0, y) + .24) / (.27 - .05 * u * u)) ** 2); return smax((r - 1) * .22 + .05 * np.exp(-(x / .10) ** 2) * ss(y, -5.1, -5.5), np.abs(y + 5.06 - .05 * (x / .45) ** 2) - .42, .08) - .02


if __name__ == '__main__':
    J, blob = {}, b''
    for n, f, lo, hi, h in (('coat', coat, (-9.2, -20.6, -6.0), (9.2, -3.0, 2.8), .072), ('shirt', shirt, (-3, -14, -1.6), (3, -4.0, 2.2), .08), ('tie', tie, (-1, -14.1, -1.6), (1, -4.9, 2.2), .034), ('knot', knot, (-.8, -5.7, -1.4), (.8, -4.3, .8), .030)):
        v, nn, t = mesh(f, lo, hi, h); J[n] = dict(at=len(blob), n=len(v), m=len(t)); blob += v.tobytes() + nn.tobytes() + t.tobytes(); print(n, len(v), 'points')
    F = lambda x, y: first(coat, [x], [y])[0]; H = lambda y: float(hw(A(y))); O = lambda y: float(lap(A(y))); r3 = lambda *a: [round(float(x), 3) for x in a]                          # the rolled edges, side by side: the flap makes the right one thicker
    J['edge'] = [[r3(s * (H(y) + .02), y, F(s * (H(y) + .13), y) - .03) for y in np.linspace(Y0 + .06, -5.6, 40)] for s in (-1, 1)]; J['lap'] = [[r3(s * (O(y) - .05), y, F(s * (O(y) - .20), y) - .055) for y in np.linspace(Y0 + .3, float(top(3.0)) - .02, 60)] for s in (-1, 1)]
    J['top'] = [[r3(s * (H(top(t)) + t), top(t) - .05, F(s * (H(top(t)) + t), float(top(t)) - .20) - .055) for t in np.linspace(.12, 3.02, 40)] for s in (-1, 1)]
    J['btn'] = [[x, y, round(F(x, y), 3)] for x in (-1.9, 1.9) for y in (-14.6, -17.2)]; J['strap'] = [[s * 3.95, round(float(max(np.arange(-3, -8, -.01)[coat(np.c_[np.full(500, s * 3.95), np.arange(-3, -8, -.01), np.full(500, -1.75)]) < 0])), 3), -1.75] for s in (-1, 1)]; J['neck'] = [round(float(chest(0, A(y))), 3) for y in (-4.4, -5, -6)]; print(J['strap'], J['neck'])
    open(f'{D}/trench.bin', 'wb').write(blob); json.dump(J, open(f'{D}/trench.json', 'w')); print(len(blob) // 1024, 'KB')
