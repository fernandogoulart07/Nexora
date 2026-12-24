"""The suit of the pack: a double-breasted jacket with padded shoulders and sleeves that hang, a shirt, a collar with two points, a tie with its knot, every piece a solid of its own.
python3 suit.py → suit.json + suit.bin. The same seat as bust.py: the collar at y = 13.6, the button at 4.2."""
import json, os, sys
import numpy as np
from shapes import cap, smin, ell
from bust import mesh, smax
D = os.path.dirname(os.path.abspath(__file__)); A = np.array; Y0, Y1 = 3.6, 13.1; ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
hw = lambda y: 2.35 * np.clip((y - Y0) / 9.2, 0, 1.2) ** .85                                                                       # half the opening of the V
lap = lambda y: hw(y) + np.where(y > 9.5, 2.75 - .85 * np.clip((y - 9.5) / 2.6, 0, 1), 3.35 * np.clip((y - Y0) / 5.9, 0, 1) ** .72)           # and how far the lapel lies out


def body(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]
    d = cap(q * [1, 1, 1.30], A([.0, 11.9, -.1]), A([6.7, 11.1, -.2]), 2.75, 1.75) / 1.12; d = smin(d, ell(P, A([0, 6.4, .15]), A([7.0, 8.2, 4.1])), 1.6); return smin(d, ell(P, A([0, -3.5, .1]), A([6.4, 9.0, 3.9])), 2.2)


def sleeves(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; d = cap(q, A([7.35, 10.75, -.2]), A([8.55, 3.4, -.1]), 1.98, 1.78); d = smin(d, cap(q, A([8.55, 3.4, -.1]), A([8.35, -4.5, 1.6]), 1.78, 1.50), .8)
    return d + .10 * np.sin(y * 1.7 + 1.6 * np.sin(z * .9 + x * .3)) * ss(y, 9.5, 4) + .05 * np.sin(y * 3.3 + 2 * z) * ss(y, 7, 3)


def jacket(P):
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]; d = body(P); f = (z > 0)
    d = d + .08 * np.sin(ax * 2.0 + y * .85) * np.exp(-((y - 3.5) / 3.5) ** 2) + .05 * np.sin(y * 1.7 + ax * .9 + 2 * np.sin(x * .4)) * np.clip((9 - y) / 6, 0, 1)
    h, l = hw(y), lap(y); nw = np.clip(.30 * (ax - h - 1.35), 0, .5); notch = np.clip(1 - np.maximum(0, np.abs(y - 9.65 - .30 * (ax - h)) - nw) / .13, 0, 1) * np.clip((ax - h - 1.35) / .16, 0, 1); on = ss(l - ax, 0, .17) * np.clip((ax - h + .05) / .14, 0, 1) * f * np.clip((y - Y0 + .1) / .3, 0, 1) * (1 - notch); roll = 1 + .9 * np.exp(-((ax - h) / .35) ** 2)
    d = d - .17 * on * roll; d = d - .10 * np.clip((x + 2.1 + .02 * y) / .08, 0, 1) * f * np.clip((Y0 + .4 - y) / .5, 0, 1); d = d + 1.05 * np.clip((h - ax) / .10, 0, 1) * f * np.clip((y - Y0) / .4, 0, 1)
    d = smin(d, sleeves(P), .16)
    c = cap(P, A([0, 11.2, -1.0]), A([0, 14.4, -1.3]), 2.75, 2.30); c = smax(c, -cap(P, A([0, 10.0, -.9]), A([0, 16.5, -1.1]), 2.30, 2.02), .1); c = smax(c, z - .8 - .60 * (13.9 - y), .15); d = smin(d, c, .35)
    hole = cap(P, A([0, 12.3, -.55]), A([0, 17.0, -1.0]), 2.35, 2.6); return smax(smax(d, -smax(hole, 12.2 - .30 * z - y, .1), .14), -y - 4.5, .1)


def line(xs, ys, f):                                             # where the cloth is, looking from the front
    z = np.arange(5.6, -1, -.02); return [float(z[np.argmax(f(np.c_[np.full_like(z, x), np.full_like(z, y), z]) < 0)]) for x, y in zip(xs, ys)]
YT = np.linspace(2.5, 14.5, 60); ZT = A(line(np.zeros(60), YT, body)); chest = lambda x, y: np.interp(y, YT, ZT) - .035 * x * x - .30 * ss(y, 11.5, 13.6)
def shirt(P): x, y, z = P.T; ax = np.abs(x); s = chest(x, y) - .52 + .035 * np.sin(y * 2.3 + x) * ss(ax, .3, 1.6); return np.maximum.reduce([z - s, s - .5 - z, ax - hw(y) - .55, y - 13.4, Y0 - .4 - y]) * .8 - .02 * np.exp(-(ax / .30) ** 2)
def tie(P):
    x, y, z = P.T; ax = np.abs(x); w = np.interp(y, [3, 5, 9, 11.6, 12.4], [1.02, .95, .74, .44, .36]); s = chest(x, y) - .30 + .17 * np.maximum(0, 1 - (ax / w) ** 2) - .16 * np.exp(-(x / .15) ** 2) * ss(y, 9.6, 11.9) + .03 * np.sin(y * 1.1); return np.maximum.reduce([np.abs(z - s) - .055, ax - w, y - 12.5, 3.0 - y]) * .8
def knot(P): x, y, z = P.T; ax = np.abs(x); u = (y - 12.62) / .52; w = .56 + .14 * u; return np.maximum((np.sqrt((x / w) ** 2 + ((z - chest(0, y) + .16) / .34) ** 2) - 1) * .3, np.abs(y - 12.62 - .10 * (x / .6) ** 2) - .50) - .03
def wings(P):                                                    # the collar: a band round the neck, folded down in two points
    q = P.copy(); q[:, 0] = np.abs(q[:, 0]); x, y, z = P.T; ax = q[:, 0]; lo = 12.55 - 1.15 * np.exp(-((ax - 1.55) / .42) ** 2) - .25 * ss(ax, .3, 1.2); s = chest(x, y) - .06 - .10 * (ax - .8) - .55 * ss(y, 12.6, 13.8); return np.maximum.reduce([np.abs(z - s) - .080, lo - y, y - 13.7, .26 + .34 * (13.5 - y) - ax, ax - 1.62 - .32 * ss(y, 11.4, 12.6)]) * .75


if __name__ == '__main__':
    J, blob = {}, b''
    for n, f, lo, hi, h in (('jacket', jacket, (-11, -4.8, -5.2), (11, 15.4, 5.6), .078), ('shirt', shirt, (-3.4, 3.0, 1.2), (3.4, 13.8, 4.8), .11), ('tie', tie, (-1.2, 2.8, 2.0), (1.2, 12.8, 5.0), .042), ('knot', knot, (-1, 11.8, 1.6), (1, 13.4, 4.6), .042), ('wings', wings, (-2.4, 10.8, .8), (2.4, 14.0, 4.6), .036)):
        v, nn, t = mesh(f, lo, hi, h); J[n] = dict(at=len(blob), n=len(v), m=len(t)); blob += v.tobytes() + nn.tobytes() + t.tobytes(); print(n, len(v), 'points')
    F = lambda x, y: line([x], [y], lambda P: jacket(P))[0]
    def skin(x, y, h):                                               # a point h above the cloth, straight out of it: where the shoulder slopes away, in front is not enough
        p = A([[x, y, F(x, y)]]); n = np.array([(jacket(p + np.eye(3)[i] * .12) - jacket(p - np.eye(3)[i] * .12))[0] for i in range(3)]); return p[0] + n / np.linalg.norm(n) * h
    J['edge'] = [[round(float(hw(y)) + .03, 3), round(float(y), 3), round(F(float(hw(y)) + .16, y), 3)] for y in np.linspace(Y0 + .06, 12.6, 40)]
    for n, a, b in (('lap', Y0 + .3, 9.86), ('col', 10.98, 12.75)): J[n] = [[round(float(v), 3) for v in skin(float(lap(A(y))) - .17, y, -.022) + A([.10, 0, .02])] for y in np.linspace(a, b, 40)]
    def cutline(k):                                                  # the two sides of the notch, from its corner to the rim
        o = []
        for u in np.linspace(1.42, 2.62, 16):
            y = 10.1
            for _ in range(6): y = 9.65 + .30 * u + k * min(.5, .30 * max(0, u - 1.35)) + k * .09
            x = float(hw(A(y))) + u
            if x < float(lap(A(y))) - .10: o.append([round(float(v), 3) for v in skin(x, y, -.015)])
        return o
    J['nlo'], J['nup'] = cutline(-1), cutline(1)
    J['btn'] = [[x, y, round(F(x, y), 3)] for x in (-1.75, 1.95) for y in (2.4, -.4, -3.2)]
    open(f'{D}/suit.bin', 'wb').write(blob); json.dump(J, open(f'{D}/suit.json', 'w')); print(len(blob) // 1024, 'KB')
