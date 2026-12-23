"""Solid shapes that are not worth writing by hand in the scene: Mandy's glove (a hand made of bones and leather, posed by solving where the
finger tips must meet) and the outline of the neon letters. python3 shapes.py → shapes.json + shapes.bin (positions, normals, triangles)."""
import json, os, sys
import numpy as np
from scipy.optimize import minimize
from skimage.measure import marching_cubes
D = os.path.dirname(os.path.abspath(__file__))
# ---- the hand: right hand, fingers along +y, back of the hand towards −z, thumb on +x… centimetres
F = {'index': ((2.75, 8.6, .0), (4.3, 2.7, 2.2), (.98, .90, .82, .70)), 'middle': ((.80, 9.0, -.1), (4.8, 3.1, 2.3), (1.0, .92, .84, .71)), 'ring': ((-1.15, 8.7, -.05), (4.5, 2.9, 2.3), (.96, .88, .80, .68)), 'pinky': ((-2.95, 7.9, .1), (3.5, 2.2, 2.0), (.86, .77, .70, .60))}
THUMB = ((2.7, 2.3, .7), (4.3, 3.4, 2.7), (1.35, 1.08, .98, .80))
rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); rz = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); ry = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


def finger(n, a):
    """a: bend at the three joints, spread (degrees) → the four points of the bones"""
    b, l, r = F[n]; p = np.array(b, float); a = np.radians(a); M = rz(-a[3]); P = [p]; t = 0
    for i in range(3): t += a[i]; p = p + M @ rx(t) @ np.array([0, l[i], 0]); P.append(p)
    return np.array(P)


def thumb(a):
    """a: away from the palm, across the palm, bend of the two joints, roll"""
    b, l, r = THUMB; p = np.array(b, float); a = np.radians(a); M = rz(-a[0]) @ rx(a[1]) @ ry(a[4]); P = [p]; t = 0
    for i in range(3): t += a[1 + i] if i else 0; p = p + M @ rz(t * .85) @ rx(t * .25) @ np.array([0, l[i], 0]); P.append(p)
    return np.array(P)


def solve(tips, rest):
    """bends that put the pads of the fingers on a point: tips = {finger: point}"""
    out = {}
    for n, q in tips.items():
        q = np.array(q, float); x0 = np.array(rest[n], float); f = thumb if n == 'thumb' else (lambda a, n=n: finger(n, a)); lo = [5, -20, -5, 0, -60] if n == 'thumb' else [-5, 5, 3, -9]; hi = [75, 85, 55, 65, 60] if n == 'thumb' else [88, 100, 65, 9]
        c = lambda a: ((f(a)[-1] - q) ** 2).sum() + .0006 * ((a - x0) ** 2).sum() + (0 if n == 'thumb' else .004 * (a[2] - .62 * a[1]) ** 2)
        best = min((minimize(c, np.clip(x0 + d, lo, hi), bounds=list(zip(lo, hi)), method='L-BFGS-B') for d in (0, 12, -12, 25)), key=lambda r: r.fun); out[n] = best.x; print('  ', n, np.round(best.x), 'off by %.2f' % np.linalg.norm(f(best.x)[-1] - q))
    return {**{k: np.array(v, float) for k, v in rest.items()}, **out}


def cap(P, a, b, ra, rb):
    ab = b - a; h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - h[:, None] * ab, axis=1) - (ra + (rb - ra) * h)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def ell(P, c, r): q = (P - c) / r; k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q / r, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def glove(pose, h=.17, darts=True):
    B = {n: finger(n, pose[n]) for n in F}; B['thumb'] = thumb(pose['thumb']); allp = np.vstack(list(B.values()) + [[[-5, -13.5, -4]], [[5, 0, 4]]]); lo, hi = allp.min(0) - 1.9, allp.max(0) + 1.9; lo[1] = -13.2; g = [np.arange(a, b, h) for a, b in zip(lo, hi)]
    def field(P):
        # palm: four bones to the knuckles, a wrist, and a forearm that opens into the cuff
        d = np.full(len(P), 9e9); w = np.array([0, .2, .1])
        for n, r0 in (('index', 1.45), ('middle', 1.50), ('ring', 1.45), ('pinky', 1.30)): b = np.array(F[n][0]); d = smin(d, cap(P, np.array([b[0] * .55, .8, .1]), b - [0, .5, 0], r0, 1.12), 1.1)
        d = smin(d, ell(P, np.array([2.3, 3.6, .9]), np.array([1.7, 3.0, 1.5])), 1.2); d = smin(d, ell(P, np.array([-2.5, 3.4, .7]), np.array([1.3, 3.2, 1.3])), 1.0)
        q = P * [1, 1, 1.28]; d = smin(d, cap(q, np.array([0, 1.0, .1]), np.array([0, -3.2, 0]), 2.35, 2.25), 1.6)
        y = P[:, 1]; k = np.clip((-y - 2.6) / 10, 0, 1); rr = 2.35 + 1.35 * k ** .8; cuff = np.maximum(np.hypot(P[:, 0], P[:, 2] * 1.22) - rr - .10 * np.sin(y * 2.3 + 1.3 * np.sin(P[:, 0])) * np.exp(-((y + 3.4) / 2.2) ** 2), y + 2.2); d = smin(d, cuff, 1.2)
        for n, bp in B.items():
            r = THUMB[2] if n == 'thumb' else F[n][2]; f = np.full(len(P), 9e9)
            for i in range(3): f = smin(f, cap(P, bp[i], bp[i + 1], r[i], r[i + 1]), .28)
            for i in (1, 2): f = smin(f, np.linalg.norm(P - bp[i], axis=1) - r[i] * 1.06, .3)
            d = smin(d, f, .85 if n == 'thumb' else .55)
        for x, y1 in ((2.3, 7.6), (.75, 8.0), (-.85, 7.6)) if darts else (): ln = cap(P * [1, 1, .6], np.array([x, y1, -1.0]), np.array([x * .42, 2.6, -1.02]), .20, .12); d = smin(d, ln + .02, .25)      # the three stitched lines on the back
        rim = np.abs(np.hypot(P[:, 0], P[:, 2] * 1.22) - (2.35 + 1.35 * np.clip((-y - 2.6) / 10, 0, 1) ** .8) - .05); d = smin(d, np.hypot(rim, y + 12.4) - .30, .3)
        return np.maximum(d, -y - 12.75)
    X, Y, Z = np.meshgrid(*g, indexing='ij'); P = np.stack([X, Y, Z], -1).reshape(-1, 3); V = np.concatenate([field(p) for p in np.array_split(P, 24)]).reshape(X.shape); v, f, _, _ = marching_cubes(V, 0, spacing=(h,) * 3); v = v + lo
    e = .06; N = np.stack([field(v + np.eye(3)[i] * e) - field(v - np.eye(3)[i] * e) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return v.astype(np.float32), N.astype(np.float32), f[:, ::-1].astype(np.uint32), {n: b.round(3).tolist() for n, b in B.items()}


REST = {'index': (28, 35, 20, 3), 'middle': (32, 38, 22, 0), 'ring': (40, 45, 26, -3), 'pinky': (46, 48, 28, -7), 'thumb': (42, 18, 18, 14, 10)}
POSES = {'pinch': lambda: solve({'index': (2.6, 11.0, 6.2), 'middle': (1.3, 10.8, 6.6), 'thumb': (2.4, 9.3, 6.5)}, {**REST, 'index': (55, 40, 25, 3), 'middle': (58, 42, 26, 1), 'ring': (52, 48, 30, -3), 'pinky': (40, 42, 26, -8)}),
         'flat': lambda: {k: np.array(v, float) for k, v in {'index': (14, 16, 9, 5), 'middle': (12, 18, 10, 1), 'ring': (16, 20, 12, -4), 'pinky': (20, 24, 14, -11), 'thumb': (48, 2, 10, 8, 0)}.items()}}


def neon(text, size=1.0, font='lime'):
    """closed outlines of a word, evenly spaced points, in ems"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = TTFont(f'{D}/fonts/{font}.woff2'); gs, cm, up = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm; x = 0; out = []
    for ch in text:
        g = cm.get(ord(ch), '.notdef'); pen = DecomposingRecordingPen(gs); gs[g].draw(pen); C = []; cur = None
        for op, a in pen.value:
            if op == 'moveTo': C = [np.array(a[0], float)]
            elif op == 'lineTo': C += [C[-1] + (np.array(a[0], float) - C[-1]) * k for k in np.linspace(0, 1, 8)[1:]]
            elif op == 'qCurveTo':
                q = [np.array(p, float) for p in a]; p0 = C[-1]
                for i in range(len(q) - 1):
                    c = q[i]; e = q[-1] if i == len(q) - 2 else (q[i] + q[i + 1]) / 2; C += [(1 - k) ** 2 * p0 + 2 * k * (1 - k) * c + k * k * e for k in np.linspace(0, 1, 9)[1:]]; p0 = e
            elif op == 'curveTo': a_, b_, c_ = [np.array(p, float) for p in a]; p0 = C[-1]; C += [(1 - k) ** 3 * p0 + 3 * k * (1 - k) ** 2 * a_ + 3 * k * k * (1 - k) * b_ + k ** 3 * c_ for k in np.linspace(0, 1, 13)[1:]]
            elif op in ('closePath', 'endPath'):
                P = np.array(C + [C[0]]) / up; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(12, int(s[-1] / .022)); u = np.linspace(0, s[-1], n, endpoint=False); keep = np.r_[True, np.diff(s) > 1e-9]; Q = np.c_[np.interp(u, s[keep], P[keep, 0]), np.interp(u, s[keep], P[keep, 1])]; Q[:, 0] += x; out.append((Q * size).round(4).tolist())
        x += gs[g].width / up + .06
    return out, x * size


if __name__ == '__main__':
    J, blob = {'hand': {}, 'neon': {}}, b''
    for n, p in POSES.items():
        print(n); v, N, f, b = glove(p()); print('  ', len(v), 'points', len(f), 'triangles'); J['hand'][n] = dict(at=len(blob), n=len(v), m=len(f), bones=b); blob += v.tobytes() + N.tobytes() + f.tobytes()
    for w in ('MANDY', 'FILES'): o, l = neon(w); J['neon'][w] = dict(w=l, c=o); print(w, len(o), 'outlines', round(l, 2))
    open(f'{D}/shapes.bin', 'wb').write(blob); json.dump(J, open(f'{D}/shapes.json', 'w'), separators=(',', ':')); print(len(blob) // 1024, 'KB')
