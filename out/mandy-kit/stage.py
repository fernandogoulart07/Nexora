"""The room where the band plays: a small club, 9 m wide, 11 m deep, 3.4 m high, with two microphones in front of the bandstand. Every player stands somewhere; what comes back from the walls,
the floor and the ceiling is worked out for that place (image sources, three bounces), so one hears who is near and who is at the back. After that, one soft tail for everybody, lows longer than highs.
    dry, early, far = place(x, 'sax')     x: (N, 2) · the three are (N, 2): add dry + early, and send far to tail()"""
import itertools, math
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; ROOM = (9.0, 11.0, 3.4); MIC = np.array([4.5, 2.2, 1.55]); C = 343.0
# where they stand: metres to the right of the middle, metres from the microphones, height of the bell or of the strings, how much of the room they get
AT = dict(sax=(-.7, 1.9, 1.15, 1.0), trumpet=(.8, 2.1, 1.45, 1.05), clar=(-.5, 2.0, 1.1, 1.0), slo=(.6, 2.2, 1.2, 1.05), flute=(.7, 2.2, 1.5, 1.0), bsn=(-1.2, 2.4, 1.1, 1.0), bdn=(.5, 2.0, .9, 1.0), strum=(1.1, 2.0, 1.0, .9), violin=(1.9, 3.2, 1.4, 1.1), viola=(.4, 3.6, 1.3, 1.1), cello=(-1.6, 3.2, .7, 1.05),
          harp=(-2.5, 3.0, 1.0, 1.0), piano=(-2.0, 2.8, 1.0, .85), bass=(-.35, 3.0, .8, .28), brush=(1.2, 3.3, .8, .7), drums=(1.2, 3.4, .8, .8), vibes=(2.2, 2.6, .95, 1.0), bowed=(2.2, 2.6, .95, 1.1), glock=(2.6, 3.4, 1.0, 1.1), glass=(.2, 2.6, .9, 1.2), orch=(.3, 5.2, .9, 1.0), bone=(-1.2, 4.4, 1.35, 1.1), bonest=(-1.5, 4.4, 1.35, 1.1),
          tuba=(-.4, 4.8, 1.3, .9), horn=(-2.6, 4.6, 1.0, 1.25), open=(1.5, 4.4, 1.5, 1.1), stab=(1.8, 4.4, 1.5, 1.1), ctrem=(-1.8, 4.2, .7, 1.15), vtrem=(2.2, 4.2, 1.4, 1.15), pizz=(2.4, 3.6, 1.4, 1.1), cpizz=(-2.2, 3.6, .7, 1.0))
bq = lambda x, k, f, o=1: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)


def ears(p):
    """how loud and how late the two microphones hear a point: 17 cm apart, turned 55 degrees away from each other"""
    o = []
    for s in (-1, 1):
        d = p - (MIC + [s * .085, 0, 0]); r = float(np.linalg.norm(d)); a = d / r; f = np.array([s * math.sin(math.radians(55)), math.cos(math.radians(55)), 0]); o.append((.5 + .5 * float(a @ f), r))
    return o


def early(name):
    """the first 70 thousandths of a second, without the straight sound. The walls keep the highs: every bounce is duller (plaster and curtains; the floor is wood)"""
    x, y, z, _ = AT[name]; P = MIC + [x, y, 0]; P[2] = z; n = int(.075 * SR); H = [np.zeros((n, 2)) for _ in range(4)]; r0 = np.mean([e[1] for e in ears(P)]); rng = np.random.default_rng(sum(map(ord, name)))
    for i in itertools.product(range(-2, 3), range(-2, 3), range(-1, 2)):
        for q in itertools.product((0, 1), repeat=3):
            k = sum(abs(2 * a - b) if a else b for a, b in zip(i, q)); k = sum(abs(a - b) + abs(a) for a, b in zip(i, q))
            if not 1 <= k <= 3: continue
            S = np.array([(1 - 2 * b) * c + 2 * a * L for a, b, c, L in zip(i, q, P, ROOM)]); S += rng.normal(0, .035, 3)
            for c, (g, r) in enumerate(ears(S)):
                t = (r - r0) / C * SR
                if 0 < t < n - 2: j = int(t); f = t - j; v = g * (r0 / r) * .74 ** k * (1 if rng.random() < .8 else -1); H[k][j, c] += v * (1 - f); H[k][j + 1, c] += v * f
    return sum(bq(H[k], 'low', (0, 6200, 3600, 2200)[k], 1) for k in (1, 2, 3))


def place(x, name, w=1.0):
    X, y, z, wet = AT[name]; e = ears(MIC + [X, y, z - MIC[2]]); m = x.mean(1); s = (x[:, 0] - x[:, 1]) * .5; g = np.array([v[0] / v[1] for v in e]); g /= np.sqrt((g ** 2).mean()); d = [int(round((v[1] - min(q[1] for q in e)) / C * SR)) for v in e]
    air = bq(m, 'low', 19000 / (1 + .10 * y ** 1.4)) if y > 2.5 else m; dry = np.zeros_like(x)      # farther away the air has taken some of the highs
    for c in (0, 1): dry[d[c]:, c] = air[:len(m) - d[c]] * g[c] + (1 - 2 * c) * s[:len(m) - d[c]] * .7
    h = early(name) * w * wet * .62; E = np.stack([fftconvolve(m, h[:, c])[:len(m)] for c in (0, 1)], 1); return dry, E, (dry * .3 + E) * wet * (.55 + .16 * y) * w


def tail(x, t60=(1.55, 1.25, .62), pre=.021, seed=5, n=2.4):
    """what is left of everybody together: no two of its echoes are alike in the two ears; it moves a little, as air does"""
    r = np.random.default_rng(seed); N = int(n * SR); t = np.arange(N) / SR; h = np.zeros((N, 2)); B = ((None, 380), (380, 2600), (2600, 7800))
    for (a, b), T in zip(B, t60): q = r.standard_normal((N, 2)); q = sosfilt(butter(2, b, 'low', fs=SR, output='sos') if a is None else butter(2, [a, b], 'band', fs=SR, output='sos'), q, 0); h += q * 10 ** (-3 * t / T)[:, None] * {None: .55, 380: 1.0, 2600: .62}[a]
    h *= np.clip(t / .030, 0, 1)[:, None] ** 1.3; h = bq(h, 'high', 160, 2); h /= np.sqrt((h ** 2).sum(0)); h = np.concatenate([np.zeros((int(pre * SR), 2)), h]); return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)


if __name__ == '__main__':
    for k in AT: h = early(k); print(k, 'first echo', round(1000 * float(np.argmax(np.abs(h).max(1) > 1e-3)) / SR, 1), 'ms, energy', round(float(10 * np.log10((h ** 2).sum() + 1e-9)), 1), 'dB')
