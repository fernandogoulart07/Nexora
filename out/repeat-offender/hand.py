"""A hand that moves: the glove of shapes.py made once, nearly straight, and tied to seventeen bones (forearm, palm, three for each finger), so that
hands.js can bend every finger by itself. python3 hand.py → hand.json + hand.bin (positions, normals, which bones and how much, triangles), in two sizes:
'fine' for the hands seen near, 'far' for the ones round the table."""
import json, os
import numpy as np
from shapes import F, THUMB, finger, thumb, glove, cap, rx, ry, rz
D = os.path.dirname(os.path.abspath(__file__)); N = ['index', 'middle', 'ring', 'pinky', 'thumb']
BIND = {'index': (5, 7, 5, 7), 'middle': (4, 7, 5, 1), 'ring': (5, 8, 5, -5), 'pinky': (6, 9, 6, -13), 'thumb': (50, 2, 6, 5, 0)}


def frames(n, a):
    """the turn of each of the three bones of a finger"""
    a = np.radians(np.array(a, float))
    if n == 'thumb': M = rz(-a[0]) @ rx(a[1]) @ ry(a[4]); T = [0, a[2], a[2] + a[3]]; return [M @ rz(t * .85) @ rx(t * .25) for t in T]
    M = rz(-a[3]); T = np.cumsum(a[:3]); return [M @ rx(t) for t in T]


def weights(v):
    P = {n: (thumb if n == 'thumb' else lambda a, n=n: finger(n, a))(BIND[n]) for n in N}; d = np.full((len(v), 17), 9e9); sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
    chain = np.stack([np.min([cap(v, P[n][i], P[n][i + 1], *(THUMB[2] if n == 'thumb' else F[n][2])[i:i + 2]) for i in range(3)], 0) for n in N], 1); own = chain.argmin(1)
    palm = np.full(len(v), 9e9)
    for n, r0 in (('index', 1.45), ('middle', 1.50), ('ring', 1.45), ('pinky', 1.30)): b = np.array(F[n][0]); palm = np.minimum(palm, cap(v, np.array([b[0] * .55, .8, .1]), b - [0, .9, 0], r0, 1.0))
    palm = np.minimum(palm, cap(v * [1, 1, 1.28], np.array([0, 1.0, .1]), np.array([0, -13., 0]), 2.35, 2.9)); w = np.zeros((len(v), 17))
    for j, n in enumerate(N):
        m = own == j; q = v[m]; r = (THUMB[2] if n == 'thumb' else F[n][2]); L = [np.linalg.norm(P[n][i + 1] - P[n][i]) for i in range(3)]; u = [((q - P[n][i]) @ (P[n][i + 1] - P[n][i])) / L[i] for i in range(3)]      # how far along each bone
        k1 = sm(u[1], -.75 * r[1], .75 * r[1]); k2 = sm(u[2], -.75 * r[2], .75 * r[2]); s = 2 + 3 * j; W = np.zeros((len(q), 17)); W[:, s] = 1 - k1; W[:, s + 1] = k1 * (1 - k2); W[:, s + 2] = k1 * k2
        kp = sm(u[0], (-1.0 if n == 'thumb' else -.6) * r[0], (1.3 if n == 'thumb' else 1.05) * r[0]) * (1 - .0 * palm[m]); W *= kp[:, None]; W[:, 1] += 1 - kp; w[m] = W
    f = 1 - sm(v[:, 1], -4.6, -1.6); w *= (1 - f)[:, None]; w[:, 0] += f; ix = np.argsort(-w, 1)[:, :3]; q = np.take_along_axis(w, ix, 1); q /= q.sum(1, keepdims=True); return ix.astype(np.uint8), q.astype(np.float32)


def smooth(v, f, w, ix, n):
    """neighbours agree on their bones: no creases where two fingers meet"""
    import scipy.sparse as sp
    W = np.zeros((len(v), 17)); np.put_along_axis(W, ix.astype(int), w, 1); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(v),) * 2).tocsr(); A.data[:] = 1; A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(n): W = .5 * W + .5 * (A @ W)
    i = np.argsort(-W, 1)[:, :4]; q = np.take_along_axis(W, i, 1); q[q < .01] = 0; q /= q.sum(1, keepdims=True); return i.astype(np.uint8), q.astype(np.float32)


if __name__ == '__main__':
    J, blob = {'bind': BIND, 'base': {**{n: F[n][0] for n in F}, 'thumb': THUMB[0]}, 'len': {**{n: F[n][1] for n in F}, 'thumb': THUMB[1]}, 'rad': {**{n: F[n][2] for n in F}, 'thumb': THUMB[2]}}, b''
    for name, h, it in (('fine', .165, 14), ('far', .27, 6)):
        v, nn, f, b = glove({k: np.array(a, float) for k, a in BIND.items()}, h, darts=False); ix, w = weights(v.astype(float)); ix, w = smooth(v, f.astype(int), w, ix, it)
        while len(blob) % 4: blob += b'\0'
        J[name] = dict(at=len(blob), n=len(v), m=len(f)); blob += v.tobytes() + nn.tobytes() + w.tobytes() + ix.tobytes(); blob += b'\0' * (-len(blob) % 4); J[name]['tri'] = len(blob); blob += f.tobytes(); print(name, len(v), 'points', len(f), 'triangles')
    open(f'{D}/hand.bin', 'wb').write(blob); json.dump(J, open(f'{D}/hand.json', 'w'), separators=(',', ':')); print(len(blob) // 1024, 'KB')
