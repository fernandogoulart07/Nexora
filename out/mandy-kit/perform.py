"""The third generation of Mandy's acting. acting.py writes the score of a shot (what she looks at, what she feels, what she says) and this file plays it the
way a body does:
  - the eyes jump first, in a few hundredths of a second; the head comes after, on a spring; and while it turns the eyes hold on to what they look at;
  - a line comes from move.py: lips, jaw, cheeks and brows of somebody who says it, with the small nods of speech; between lines the same face listens;
  - she breathes: in before a line, out while she speaks; the shoulders follow the head late and by a fifth;
  - a blink shuts in five frames and opens in fourteen, comes with the large jumps of the eyes, and one lid is a hair behind the other;
  - nothing is on a sine: what never stops is a slow noise, as in a person who stands still.
    S = play(shot)  →  S['dp'][f] … one value per frame, 60 per second; frame(S, f) → what face.Face.frame wants
A shot is a dict: rig 'W'|'T', a, b (seconds of the film), and
  head [(t, down, left, tilt)]  look [(t, right, up)] degrees from the lens  feel [(t, {name: amount}, seconds)]  say [(name, mood, take, gain)]  idle (mood, take)
  blink [t]  wink (t, hold)  nod [(t, degrees)]  breath [t]  still 0…1 (how little she moves)  mum: the mouth stays shut between lines
  mime: she says it with her head and brows only (the lips come from the sheet of ../mandy-site/lips.py)"""
import json, math, os
import numpy as np
W = os.environ['NXV_WORK']; HZ = 240; sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(np.clip((t - a) / (b - a), 0, 1))
# the faces: which handle, which way (0 x, 1 y), how far. browR and smirk are on the right of the picture
FACE = dict(smirk=[(7, 1, -.012), (17, 0, -.010), (18, 1, .012), (14, 1, -.008), (16, 1, -.0015)], browR=[(2, 1, -.016), (1, 1, -.006)], browL=[(1, 1, .016)], frown=[(2, 1, .011), (1, 1, -.006)], squint=[(13, 1, -.007), (16, 1, -.005)],
            press=[(20, 1, .005), (19, 1, -.006)], open=[(19, 1, .012)], sneer=[(20, 1, -.008), (17, 1, .004)])
LIP, EYE = [6, 12, 14, 17, 19, 20], [11, 13, 15, 16]


def curve(t, K, j):
    """through (second, …, value j, …), each stretch leaves and arrives softly"""
    o = np.full_like(t, K[0][j], dtype=float)
    for p, q in zip(K, K[1:]): k = sm(t, p[0], q[0]); o = np.where(t >= p[0], p[j] + (q[j] - p[j]) * k, o)
    return o


def spring(x, f, z, x0=None):
    """follows x like a mass on a spring: f per second, z how soon it settles"""
    w = 2 * math.pi * f; y = np.empty_like(x, dtype=float); p, v = (x[0] if x0 is None else x0), 0.; d = 1 / HZ
    for i, u in enumerate(x): v += (w * w * (u - p) - 2 * z * w * v) * d; p += v * d; y[i] = p
    return y


def drift(t, seed, amp, lo=.13, hi=1.9):
    """a slow noise: big and slow, small and fast"""
    r = np.random.default_rng(seed); f = np.geomspace(lo, hi, 9); a = f ** -.85; a *= amp / np.sqrt((a ** 2).sum() / 2); return sum(k * np.sin(2 * np.pi * q * t + r.uniform(0, 6.28)) for k, q in zip(a, f * r.uniform(.85, 1.15, 9)))


def cubic(X, u):
    """25 readings per second → any instant, without corners"""
    n = len(X); u = np.clip(u, 0, n - 1); i = np.floor(u).astype(int); k = (u - i).reshape(-1, *[1] * (X.ndim - 1)); g = lambda j: X[np.clip(i + j, 0, n - 1)]; a, b, c, d = g(-1), g(0), g(1), g(2); return b + .5 * k * (c - a + k * (2 * a - 5 * b + 4 * c - d + k * (3 * (b - c) + d - a)))


def level(x):
    """without what drifts over seconds: only the small life of the face"""
    g = np.exp(-.5 * (np.arange(-60, 61) / 22) ** 2); g /= g.sum(); y = x.reshape(len(x), -1); return (y - np.stack([np.convolve(np.pad(c, 60, 'reflect'), g, 'valid') for c in y.T], 1)).reshape(x.shape)


def take(h, mood, n):
    """one take of move.py, played now if it was not yet"""
    p = f'{W}/move/{h}.{mood.replace(":", "_")}.npz'
    if not os.path.exists(p): import subprocess, sys; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'move.py'), *(['silence', '16'] if h == 'silence' else [h]), mood, '4'], check=True)
    z = np.load(p); return z['e'][n].astype(float), z['r'][n].astype(float)


def rest(h, e):
    """the face of the take when it says nothing: that is hers with the mouth shut"""
    from align import wav; x = wav(h); q = np.array([np.sqrt((x[i * 640:i * 640 + 640] ** 2).mean() + 1e-12) for i in range(len(e))]); m = q < q.max() * .012; m = m & np.r_[True, m[:-1]]; return e[m].mean(0) if m.sum() > 3 else e[np.argsort(q)[:5]].mean(0)


def shut(u, s=1.):
    """a blink: down in .08 s, shut for .03, up in .23 and the last tenth slowly"""
    u = u / s; return np.where(u < 0, 0, np.where(u < .08, np.clip(u / .08, 0, 1) ** 1.5, np.where(u < .11, 1, (1 - sm(u, .11, .34)) * .92 + .08 * (1 - sm(u, .2, .55)))))


def play(S, VO):
    t0, t1 = S['a'], S['b']; N = int(round((t1 - t0) * 60)) + 1; t = np.arange(-HZ, int((t1 - t0) * HZ) + 5) / HZ + t0; seed = S.get('seed', 1); r = np.random.default_rng(seed); q = 1 - S.get('still', 0); o = {}; E = np.zeros((len(t), 21, 3)); R = np.zeros((len(t), 3)); talk = np.zeros(len(t))
    # ---- what is heard moves the face
    e, a = take('silence', *S.get('idle', ('neutral', 0))); e, a = level(e), level(a); u = (t - t0 + 1.) * 25 % (2 * len(e) - 2); u = np.where(u > len(e) - 1, 2 * len(e) - 2 - u, u); I, IR = cubic(e, u), cubic(a, u)
    for name, mood, n, gain in S.get('say', []):
        h, _, sh, (x, y) = VO[name]; e, a = take(h, mood, n); e = e - rest(h, e); u = (t - sh + .03) * 25; k = sm(t, x + sh - .20, x + sh - .02) * (1 - sm(t, y + sh + .03, y + sh + .26)); g = np.full((21, 1), .6 * gain); g[LIP] = 1.22 * gain; g[[1, 2]] = .9 * gain; g[LIP] *= not S.get('mime'); v = cubic(e, u); w = (t > x + sh - .5) & (t < y + sh + .5); a = cubic(a, u); a = a - a[w].mean(0)
        E += v * g * k[:, None, None]; R += a * k[:, None] * gain; talk = np.maximum(talk, k)
    q_ = np.maximum(E[:, 19, 1] - E[:, 20, 1], 1e-6); E[:, LIP, 1] *= (np.where(q_ < .038, q_, .038 + .026 * np.tanh((q_ - .038) / .026)) / q_)[:, None]                    # a detective does not shout: the jaw stops softly
    talk *= not S.get('mime')
    if S.get('mum'): I[:, LIP] *= .15                          # 'mum': no line, no movement of the lips (the owner, 25/12/2026); what she feels still moves them
    E += I * (.75 * (1 - talk))[:, None, None]; R += IR * (.8 * (1 - talk))[:, None]; E[:, EYE] = 0
    # ---- what she feels
    V = {}
    for K in S.get('feel', []):
        for n, x in K[1].items(): p = V.setdefault(n, [(t0 - 9, 0.)]); d = K[2] if len(K) > 2 else .38; p += [(max(K[0], p[-1][0] + .001), p[-1][1]), (K[0] + d, float(x))]
    V = {n: curve(t, sorted(p), 1) for n, p in V.items()}; g = lambda n: V.get(n, np.zeros(len(t)))
    # ---- breath
    B = sorted(S.get('breath', [])) or [VO[n][2] + VO[n][3][0] - .62 for n, *_ in S.get('say', [])]; B = [b for b in B if b > t0 - 1]; z = (B[0] if B else t0 + .8)
    while z > t0 - 1: z -= 3.6 + .5 * r.random(); B.insert(0, z)
    while B[-1] < t1: B.append(B[-1] + 3.5 + .8 * r.random())
    br = np.zeros(len(t))
    for i, b in enumerate(B): br = np.maximum(br, sm(t, b, b + .62) * (1 - sm(t, b + .7, (B[i + 1] if i + 1 < len(B) else b + 4) + .1)))
    # ---- where she looks: jumps of the eye, and the small ones that never stop
    L = [(t0 - 9, *S.get('look', [(0, 0, 0)])[0][1:])] + [k for k in S.get('look', []) if k[0] > t0]; J = []; z = t0 - .8; cur = lambda s: [k for k in L if k[0] <= s][-1]
    while z < t1: x = cur(z); J.append((z, x[1] + 1.15 * q * r.standard_normal(), x[2] + .7 * q * r.standard_normal())); z += .32 + .75 * r.random() ** 1.4
    J = sorted([j for j in J if all(not -.02 < j[0] - k[0] < .30 for k in L[1:])] + L); G = np.zeros((len(t), 2)); G[:] = J[0][1:]; big = []
    for p, j in zip(J, J[1:]): d = math.hypot(j[1] - p[1], j[2] - p[2]); k = sm(t, j[0], j[0] + .021 + .0024 * d + .008); G = np.where((t >= j[0])[:, None], np.array(p[1:]) + (np.array(j[1:]) - np.array(p[1:])) * k[:, None], G); d > 14 and big.append(j[0])
    # ---- lids
    BL = list(S.get('blink', [])); BL += [b + .02 for b in big if all(abs(b - x) > 1.3 for x in BL) and not S.get('stare') and not (S.get('wink') and -1. < b - S['wink'][0] < 1.)]; W_ = S.get('wink'); z = t0 + .6 + r.random()
    while z < t1 - .3 and not S.get('stare'):
        if all(abs(z - x) > 1.5 for x in BL) and not (W_ and -1.2 < z - W_[0] < 1.8): BL.append(z)
        z += 2.1 + 2.2 * r.random()
    b0, b1 = np.zeros(len(t)), np.zeros(len(t))
    for x in BL: s = .92 + .2 * r.random(); b0, b1 = np.maximum(b0, shut(t - x, s)), np.maximum(b1, shut(t - x - .006, s * 1.02))
    b = np.maximum(b0, b1); low = np.clip(g('lid') + .06 * drift(t, seed + 7, 1) * g('lid'), 0, 1); wk = np.zeros(len(t))
    if W_: x, hd = W_[:2]; wk = sm(t, x, x + .15) * (1 - sm(t, x + .15 + hd, x + .15 + hd + .30))
    # ---- the head: what the scene asks, what speech gives, and what never stops
    H = S.get('head', [(0, 0, 0, 0)]); tg = np.stack([curve(t + .085, H, j) for j in (1, 2, 3)], 1)
    for x, a in S.get('nod', []): tg[:, 0] += a * sm(t, x - .13, x + .02) * (1 - sm(t, x + .05, x + .48))
    tg += R * np.array([.85, 1.15, 1.1]) * (.5 + .5 * q); tg[:, 0] += -.9 * br + .9 * b + 1.6 * wk; tg[:, 2] += 1.2 * wk; hd = np.stack([spring(tg[:, j], f, z) for j, (f, z) in enumerate(((2.5, .74), (2.2, .70), (1.9, .72)))], 1); hd += np.stack([drift(t, seed + j, a * q) for j, a in enumerate((.42, .55, .45))], 1)
    # ---- the eyes stay on it while the head moves; a blink drops them a little
    vor = np.stack([hd[:, 1], hd[:, 0]], 1); eye = G + .96 * vor; eye[:, 1] -= 2.2 * b; eye[:, 0] = 27 * np.tanh(eye[:, 0] / 27); eye[:, 1] = np.clip(eye[:, 1], -17, 15)
    # ---- the trunk follows, late
    bo = np.stack([spring(.20 * hd[:, 1] + drift(t, seed + 21, .5 * q, .08, .5), .8, .9), spring(.22 * hd[:, 2] + drift(t, seed + 22, .35 * q, .08, .5), .8, .9), spring(.012 * hd[:, 1] + drift(t, seed + 23, .035 * q, .08, .5), .7, .9)], 1)
    F = np.zeros((len(t), 21, 3))
    for n, hs in FACE.items():
        if n in V or n == 'open':
            x = g(n) + ((0 if S.get('mum') else .22) * br * (1 - talk) * np.clip(1 - sum((t > k) * 1. for k in [t1 + 9]), 0, 1) if n == 'open' else 0)
            for i, j, a in hs: F[:, i, j] += a * x
    F += np.zeros(1); sq = np.maximum(wk, 0); F[:, 7, 1] -= .008 * wk; F[:, 17, 0] -= .006 * wk; F[:, 18, 1] += .008 * wk; F[:, 13, 1] -= .003 * wk; E = E + F * (1 - .30 * talk)[:, None, None]
    i = HZ + np.arange(N) * 4; c = lambda x: np.asarray(x)[i]
    o = dict(dp=c(hd[:, 0]), dy=c(hd[:, 1]), dr=c(hd[:, 2]), ax=c(eye[:, 0]), ay=c(eye[:, 1]), smile=c(g('smile') * (1 - .35 * talk) + .10 * wk), brow=c(g('brow') - 1.3 * b), kl=c(np.maximum(1 - (1 - b0) * (1 - low), wk)), kr=c(np.maximum(1 - (1 - b1) * (1 - low), .13 * wk)), sq=c(sq), E=E[i].astype(np.float32), br=c(br), by=c(bo[:, 0]), bz=c(bo[:, 1]), bx=c(bo[:, 2]), talk=c(talk))
    return o


def frame(o, f): return {k: (o[k][f] if k == 'E' else float(o[k][f])) for k in ('dp', 'dy', 'dr', 'ax', 'ay', 'smile', 'brow', 'kl', 'kr', 'sq', 'E')}
