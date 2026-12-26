"""The sound of each intro: the site's own effects (swell, pulse, chime, wallet…, at the volume of the site or near it), glass, air and lamps made here in the key of NEXORA FM (C / F with the seventh), and NEXORA FM itself from the moment the page is there.
NXV_WORK=… python3 mix.py one → $NXV_WORK/one.wav (−15 LUFS, true peak ≤ −1 dB).   Before: node times.js; sfx/*.f32 (render_sfx.js of update-video) and fm.f32 (render_station.js "NEXORA FM" 14)"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
try: from numba import njit
except ImportError: njit = lambda f: f
W = os.environ['NXV_WORK']; K = sys.argv[1]; SR = 48000; LEN = {'one': 9.8, 'two': 8.7, 'three': 9.6, 'four': 7.3, 'spot': 8.7, 'money': 9.6}[K]; N = int(LEN * SR); T = json.load(open(W + '/times.json')); R = np.random.default_rng(12)
dry, wet = np.zeros((N + SR * 6, 2)), np.zeros((N + SR * 6, 2)); db = lambda x: 10 ** (x / 20); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def put(x, t, g=0., send=.25, pan=0.):
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
    i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), len(dry) - i); dry[i:i + n] += x[:n] * db(g); wet[i:i + n] += x[:n] * db(g) * send
tt = lambda d: np.arange(int(d * SR)) / SR
site = lambda n: np.fromfile(f'{W}/sfx/{n}.f32', np.float32).astype(float).reshape(-1, 2)
@njit
def _svf(x, G, d, k, y, m):
    a = b = 0.
    for i in range(len(x)):
        v3 = x[i] - b; v1 = d[i] * (a + G[i] * v3); v2 = b + G[i] * v1; a = 2 * v1 - a; b = 2 * v2 - b; y[i] = v1 * k if m == 0 else v2 if m == 1 else x[i] - k * v1 - v2
def sweep(x, f, q=1.2, kind='band'):                                                        # a filter that moves: f = frequency at each sample
    g = np.tan(np.pi * np.clip(f, 20, 20000) / SR); y = np.empty(len(x)); k = 1 / q
    B = 16; G = g[::B].repeat(B)[:len(x)]; d = 1 / (1 + G * (G + k))
    x = np.ascontiguousarray(x, float); _svf(x, np.ascontiguousarray(G), np.ascontiguousarray(d), k, y, 0 if kind == 'band' else 1 if kind == 'low' else 2)
    return y
def air(d, f0, f1, peak=.6, q=.9, p0=-.5, p1=.5, curve=2.):                                   # something large that goes by
    t = tt(d); u = t / d; e = np.where(u < peak, (u / peak) ** curve, np.clip((1 - u) / (1 - peak), 0, 1) ** 1.6); f = f0 * (f1 / f0) ** (np.where(u < peak, u / peak, 1 - (u - peak) / (1 - peak) * .6)); x = sweep(R.standard_normal(len(t)), f, q) * e; a = (p0 + (p1 - p0) * u + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * .5
def boom(f=46, d=1.8, drop=2.6, click=.25):
    t = tt(d); ph = 2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t * 26))) / SR; x = np.sin(ph) * np.exp(-t * 3 / d * 1.4) + .35 * np.sin(2 * ph) * np.exp(-t * 9); n = bq(R.standard_normal(len(t)), 'lowpass', 1800) * np.exp(-t * 60) * click; return np.tanh((x + n) * 1.3) * np.minimum(1, t / .002) * .8
def glass(m, d=1.6, br=.5, a=.002):                                                          # a touch on glass
    t = tt(d); f = hz(m); return sum(g * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * k / d) for r, g, k, p in ((1, 1, 5, 0), (2.756, .42 * br, 9, 1), (5.404, .22 * br, 15, 2), (8.93, .10 * br, 24, 3))) * np.minimum(1, t / a) * .3
def tick(m, br=1.): t = tt(.16); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 42) + .4 * br * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 80)) * np.minimum(1, t / .0007) * .3
def pad(ns, d, a=1., r=1., f0=300, f1=2200, w=6):                                              # a warm chord that opens
    t = tt(d); y = np.zeros((len(t), 2))
    for i, m in enumerate(ns):
        for s in (-1, 0, 1):
            f = hz(m) * 2 ** (s * w / 1200); p = R.random() * 6.28; x = sum(np.sin(2 * np.pi * f * h * t + p * h) / h ** 1.25 for h in range(1, 9) if f * h < 9000); a2 = (s * .75 * (1 if i % 2 else -1) + 1) * np.pi / 4; y += np.stack([x * np.cos(a2), x * np.sin(a2)], 1)
    u = np.clip(t / (d * .75), 0, 1); f = f0 * (f1 / f0) ** u; y = np.stack([sweep(y[:, c], f, .8, 'low') for c in (0, 1)], 1); return y * (np.clip(t / a, 0, 1) ** 1.4 * np.clip((d - t) / r, 0, 1) ** 1.3)[:, None] / len(ns) * .22
def rise(d, m=45, top=3800):                                                                  # it is about to happen
    t = tt(d); u = t / d; y = sum(np.sin(2 * np.pi * np.cumsum(hz(m + k) * 2 ** (u * u * 1.0 + s * .006)) / SR * h) / h for k in (0, 7, 12) for s in (-1, 1) for h in (1, 2, 3, 4)) * .05; n = R.standard_normal(len(t)) * .5; x = sweep(y + n * .35, 160 * (top / 160) ** u, .9, 'low'); return x * u ** 2.2 * (1 + .25 * np.sin(2 * np.pi * np.cumsum(5 + 13 * u) / SR))
def lamp(on=True):                                                                            # a stage lamp: the iron first, then the light
    t = tt(.5); x = bq(R.standard_normal(len(t)), 'bandpass', [900, 4200]) * np.exp(-t * 190) * 1.2 + np.sin(2 * np.pi * 152 * t) * np.exp(-t * 34) * .9 + np.sin(2 * np.pi * 418 * t) * np.exp(-t * 60) * .4 + np.sin(2 * np.pi * 1130 * t) * np.exp(-t * 95) * .22; j = int(.028 * SR); y = x.copy(); y[j:] += x[:-j] * (.5 if on else .75); return np.tanh(y * 2.2) * .62
def neon(d, f=100):                                                                            # the gas in the tube
    t = tt(d); x = sum(np.sin(2 * np.pi * f * h * t + h) / h ** .8 for h in range(1, 26)); g = np.ones(len(t)); e = t; g[(e > .045) & (e < .085)] = .06; g[(e > .13) & (e < .16)] = .2; return bq(bq(x, 'highpass', 380), 'lowpass', 5200) * g * np.exp(-t * 4.2 / d) * np.minimum(1, t / .002) * .06
def music(t0, g=0.):                                                                           # NEXORA FM, as when the page starts it
    x = np.fromfile(W + '/fm.f32', np.float32).astype(float).reshape(-1, 2)[int(.045 * SR):]; put(x, t0, g, 0)
PENTA = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]
CLICK = .95; put(site('metal'), CLICK, 6, .3); put(glass(84, .7, .8), CLICK, -13, .5)
if K == 'one':
    P = [2.05, 2.72, 3.32]; CONV, HOLD, GO, LAND = 4.62, 5.86, 6.50, 7.80
    put(air(1.5, 260, 3400, .16, .8, -.2, .2), CLICK, -5, .5); put(boom(52, 1.3), CLICK, -8, .25); put(site('swell'), CLICK, 2, .2); put(pad([33, 45, 52, 60, 64, 67], 4.3, 1.4, .9, 180, 1300), CLICK + .1, 0, .35)
    for i, p in enumerate(P):                                                                   # the radar
        put(boom([44, 49, 55][i], 1.5, 1.6), p, -3.5 + i, .3); put(glass([69, 72, 76][i], 2.4, .9), p, -5, 1.); put(glass([81, 84, 88][i], 2.2, .5), p + .005, -10, 1.); put(air(.95, 500, 5200, .3, .8, 0, 0), p, -11 + i, .5)
    for h in T['one']['hits'][::3]: put(tick(R.choice([60, 62, 64, 67, 69, 72, 74, 76]) + 12 - 5 * (h > P[1]) * 0, .6), h + R.random() * .012, -25 + 4 * R.random(), .35, R.uniform(-.9, .9))
    for j in range(46): h = R.choice(T['one']['hits']); t = tt(.5); f = hz(R.choice([57, 60, 64, 67])); put(np.sin(2 * np.pi * np.cumsum(f * (1 - .55 * t / .5)) / SR) * np.exp(-t * 9) * np.minimum(1, t / .01) * .3, h + .04, -21, .5, R.uniform(-.8, .8))
    put(glass(76, 2.6), 4.02, -6, 1.); put(glass(83, 2.6), 4.09, -9, 1.); put(glass(88, 2.6), 4.16, -11, 1.)
    put(rise(1.24, 45), CONV, -9, .3); put(air(1.5, 300, 2600, .72, .8, -.7, .7), CONV - .05, -7, .5)
    for t0, pn in T['one']['land']: put(tick(R.choice(PENTA[3:]) + int(4 * (t0 - 5.4)) * 0, .8), min(t0, HOLD + .1), -20 + 3 * R.random(), .5, pn * .9)
    put(boom(43.65, 2.2), HOLD, -1, .35); put(site('chime'), HOLD, 3, .5); put(pad([41, 53, 57, 60, 64, 67, 72], 2.5, .05, 1.5, 1500, 2600), HOLD, 1, .5)
    for i, m in enumerate([72, 76, 79, 84, 88, 91]): put(glass(m, 1.6), HOLD - .02 + i * .085, -11, .9, -.8 + i * .32)
    put(air(1.35, 380, 4200, .5, .8, .5, -.5), GO, -6, .4); put(boom(50, .9), GO + .02, -9, .2)
    for t0, pn in T['one']['go']: put(tick(R.choice([60, 64, 67, 69, 72, 76]) + 12, .4), t0, -23 + 3 * R.random(), .35, pn * .9)
    put(site('wallet'), LAND - .08, 3, .2); put(boom(41, 1.2, 1.2, .1), LAND - .06, -9, .2); music(LAND - .10, 12)
if K == 'two':
    ON, HIT, FACE, CUT, BACK, GO, LAND = 1.50, [2.24, 2.62, 3.00], 3.44, 5.02, 5.18, 5.24, 6.46
    t = tt(.9); put(lamp(False), CLICK, 2, .7); put(np.sin(2 * np.pi * np.cumsum(118 * np.exp(-t * 2.6)) / SR) * np.exp(-t * 4) * .5, CLICK, -8, .4)
    put(lamp(), ON, 5, 1.); put(boom(40, 1.7, 1.4), ON, -4, .5); put(neon(.9), ON, 4, .3); put(pad([33, 40, 45, 52], 2.4, .9, .5, 160, 700), ON, 2, .4); put(air(2.2, 160, 420, .5, .6, -.2, .2), ON, -10, .3)
    for i, h in enumerate(HIT):
        put(lamp(), h, 1, .6, -.45); put(lamp(), h + .012, 1, .6, .45); put(neon(1.1, [100, 100, 100][i]), h, 5, .3); put(boom([49, 55, 58.3][i], 1.1), h, -3 + i, .35); put(pad([[45, 57, 64], [45, 57, 60, 67], [41, 53, 60, 65, 69]][i], 1.5, .02, 1., 900, 1700), h, -1 + i, .5); put(glass([69, 72, 77][i], 2.), h, -10, 1.)
    put(rise(.5, 50), FACE - .5, -11, .2)
    put(boom(32.7 * 1.5, 2.6), FACE, 1, .4); put(site('pulse'), FACE, -3, .3); put(site('chime'), FACE + .03, 4, .5); put(pad([36, 48, 55, 60, 64, 67, 71, 74], 2.0, .04, .35, 1500, 3200), FACE, 5, .5); put(air(1.7, 260, 5200, .28, .7, 0, 0), FACE, -5, .5)
    for i, m in enumerate([79, 83, 86, 91]): put(glass(m, 1.8), FACE + .12 + i * .11, -13, 1., (-.6, .6, -.3, .3)[i])
    put(lamp(False), CUT, 4, 1.); put(lamp(), BACK, 5, .7); put(neon(.5), BACK, 1, .3); put(air(1.4, 300, 3600, .5, .8, .55, -.55), GO, -5, .4); put(boom(48, .9), GO + .04, -8, .2)
    for i in range(70): put(tick(R.choice(PENTA) - 0, .7), GO + .54 + .62 * (i / 70) ** 1.1 + R.random() * .02, -19 + 3 * R.random(), .4, R.uniform(-.2, .8))
    put(site('wallet'), LAND - .1, 3, .2); music(LAND - .12, 12)
if K == 'three':
    RUN, END, UP, TOP, GO, LAND = 1.50, 4.62, 4.34, 5.62, 6.42, 7.72; S16 = (END - RUN) / 26
    put(air(1.15, 4200, 260, .55, .7, .4, -.4), CLICK - .02, -4, .4); put(boom(46, 1.3), RUN - .02, -3, .3); put(glass(88, 1.4), CLICK + .05, -12, 1.)
    put(pad([33, 45, 52, 60], 3.6, .8, .8, 200, 1500), CLICK + .3, 2, .3)
    for i in range(26):                                                                         # the light runs
        b = [45, 45, 57, 45, 45, 57, 45, 55][i % 8] - (4 if 8 <= i < 16 else 0) + (3 if i >= 16 else 0) * 0 + (-2 if i >= 16 else 0); t = tt(.22); f = hz(b); x = sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * (10 + 5 * h)) for h in range(1, 10)); put(np.tanh(x * 1.2) * np.minimum(1, t / .002) * .34, RUN + i * S16, -5 + 3 * i / 26, .12, .25 * (-1) ** i)
        if i % 4 == 0: put(boom(50, .5, 1.6, .1), RUN + i * S16, -5, .1)
        if i % 2: put(bq(R.standard_normal(int(.05 * SR)), 'highpass', 6500) * np.exp(-tt(.05) * 90) * .25, RUN + i * S16, -13, .15, -.3 * (-1) ** (i // 2))
    for i, (t0, pn) in enumerate(T['three']['hits']): put(tick(PENTA[i % 5] + 12 * (i % 3 == 0), .8), t0, -17, .45, np.clip(pn, -1, 1) * .8)
    for i, (t0, pn) in enumerate(T['three']['stops']): put(glass([69, 72, 76, 79, 81, 84, 76, 79, 81, 84, 88, 81, 84, 88, 91][i], 1.3, .7), t0, -8, .8, np.clip(pn, -1, 1) * .7)
    for t0, p0 in ((1.9, -1), (2.5, 1), (3.0, -1), (3.55, 1), (4.05, -1)): put(air(.55, 420, 2100, .5, 1., p0, p0 * .1), t0 - .27, -13, .3)
    put(air(1.6, 200, 4600, .68, .8, .6, -.1), UP - .08, -3, .5); put(rise(TOP - UP, 41), UP, -8, .3)
    put(boom(43.65, 2.4), TOP, 0, .4); put(site('chime'), TOP, 4, .5); put(site('pulse'), TOP, -5, .3); put(pad([41, 53, 57, 60, 64, 67, 72, 76], 2.3, .05, 1.3, 1600, 3000), TOP, 4, .5)
    for i, m in enumerate([72, 76, 79, 84, 88, 91]): put(glass(m, 1.6), TOP + .02 + i * .06, -11, .9, -.8 + i * .32)
    put(air(1.35, 380, 4200, .5, .8, .5, -.5), GO, -6, .4); put(boom(50, .9), GO + .02, -9, .2)
    for t0, pn in T['one']['go']: put(tick(R.choice([60, 64, 67, 69, 72, 76]) + 12, .4), t0 - 6.5 + GO, -23 + 3 * R.random(), .35, pn * .9)
    put(site('wallet'), LAND - .08, 3, .2); music(LAND - .10, 12)
if K == 'four':
    IN, OUT = 3.02, 4.42; g0 = CLICK + .10
    t = tt(3.6); e = t; grow = np.where(e < .62, (np.clip(e / .62, 0, 1) ** 2) * (3 - 2 * np.clip(e / .62, 0, 1)), 1.) + np.where(e > .30, .13 * np.sin((e - .30) * 8.2) * np.exp(-(e - .30) * 3.6), 0)
    x = sum(a * np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * (grow - 1))) / SR * r) for f, r, a in ((hz(60), 1, 1), (hz(60), 2.01, .35), (hz(67), 1, .5), (hz(76), 1, .28), (hz(83), 1.002, .14))); x *= np.clip(t / .5, 0, 1) ** 1.5 * np.clip((3.6 - t) / 1.4, 0, 1) * (1 + .12 * np.sin(2 * np.pi * 5.1 * t)) * .11; put(x, g0, 1, .9)                       # a wet finger on a glass
    t = tt(.7); put(np.sin(2 * np.pi * np.cumsum(90 + 260 * np.clip(t / .5, 0, 1) ** 2) / SR) * np.sin(np.pi * np.clip(t / .62, 0, 1)) ** 2 * .4, g0, -7, .4); put(boom(44, 1.2, 1.), CLICK, -9, .3)
    put(site('swell'), CLICK, 4, .3); put(pad([36, 48, 55, 59, 64, 67], 3.6, 1.2, .9, 240, 1700), CLICK + .1, 1, .5); put(glass(79, 2.2), g0 + .62, -9, 1.); put(glass(86, 2.2), g0 + .70, -13, 1.)
    for i, m in enumerate([84, 88, 91, 95]): put(glass(m, 1.4), 2.43 + i * .08, -17, 1., -.7 + i * .45)
    put(rise(1.02, 43, 5200), IN, -7, .3); put(air(1.5, 180, 3400, .66, .8, 0, 0, 2.6), IN - .02, -1, .4)
    t = tt(.9); put(np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t * 7) + 95) / SR) * np.exp(-t * 6) * np.minimum(1, t / .004) * .6, 3.98, -4, .7)                                                    # through the surface
    for i in range(16): t = tt(.12); f0 = R.uniform(500, 1500); put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.4 * t / .12)) / SR) * np.sin(np.pi * t / .12) ** 2 * .2, 4.0 + .5 * R.random() ** 1.4, -16, .6, R.uniform(-.8, .8))
    put(boom(43.65, 2.2), OUT - .28, -1, .4); put(site('chime'), OUT - .12, 3, .5); put(pad([41, 53, 60, 64, 69, 72], 2.2, .08, 1.5, 700, 2600), OUT - .28, 1, .5); music(OUT + .02, 12)
# --- the second versions of films 2 and 3: deeper, electric, larger
def zap(d=.42, f=100, dens=.62):                                                             # an arc that does not hold, then holds
    t = tt(d); B = int(.0035 * SR); g = (R.random(len(t) // B + 1) < dens * np.exp(-np.arange(len(t) // B + 1) * B / SR * 5.5)).astype(float).repeat(B)[:len(t)]; g = bq(g, 'lowpass', 900, 1); n = bq(R.standard_normal(len(t)), 'bandpass', [1300, 9500]); b = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * 7 * t) * .3
    return np.tanh((n * 1.1 + bq(b, 'highpass', 500) * .8) * g * 2.2) * np.exp(-t * 3.2) * .5
def strike(f=100, d=1.5):                                                                     # the tube catches: a slap, the gas, its ring
    t = tt(d); s = bq(R.standard_normal(len(t)), 'bandpass', [700, 7000]) * np.exp(-t * 95) * 1.1; h = sum(np.sin(2 * np.pi * f * k * t + k * 1.7) / k ** .72 for k in range(3, 34)); h = sweep(h, 5200 * np.exp(-t * 5) + 620, .9, 'low') * np.exp(-t * 3.1) * .10; r = sum(a * np.sin(2 * np.pi * q * t + q) * np.exp(-t * k) for q, a, k in ((1187, .16, 9), (2310, .10, 13), (3671, .07, 18), (5230, .04, 26))); return np.tanh((s + h + r) * 1.5) * np.minimum(1, t / .0012) * .62
def tinks(t0, n, g=-24, spread=.8, pan=0.):                                                     # hot metal on a wet floor
    for _ in range(n): t = tt(.10 + .12 * R.random()); f = R.uniform(3200, 8200); put((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.53 * t)) * np.exp(-t * R.uniform(38, 90)) * np.minimum(1, t / .0004) * .3, t0 + spread * R.random() ** .8, g + 7 * R.random() - 7, .55, np.clip(pan + R.uniform(-.35, .35), -1, 1))
def slam(f=41, d=2.6, body=1.):                                                                # the room is hit
    t = tt(d); ph = 2 * np.pi * np.cumsum(f * (1 + 2.2 * np.exp(-t * 20))) / SR; lo = np.sin(ph) * np.exp(-t * 2.6 / d * 1.5) + .5 * np.sin(2 * ph + .4) * np.exp(-t * 5.5); m = sum(a * np.sin(2 * np.pi * q * t + q) * np.exp(-t * k) for q, a, k in ((139, .5, 7), (231, .34, 9), (367, .22, 11), (611, .13, 15))); n = sweep(R.standard_normal(len(t)), 5200 * np.exp(-t * 9) + 140, .8, 'low') * np.exp(-t * 7) * .9; return np.tanh((lo + m * body + n) * 1.25) * np.minimum(1, t / .0015) * .85
def voices(ns, d, a=.6, r=1.2):                                                                 # far away, people
    t = tt(d); y = np.zeros((len(t), 2))
    for i, m in enumerate(ns):
        for s in range(4): vib = 1 + .0045 * np.sin(2 * np.pi * (4.7 + .35 * s) * t + s * 1.9 + i) * np.clip(t / .8, 0, 1); ph = 2 * np.pi * np.cumsum(hz(m) * 2 ** ((s - 1.5) * 7 / 1200) * vib) / SR + R.random() * 6; x = sum(np.sin(ph * h) / h for h in range(1, 18) if hz(m) * h < 7000); a2 = ((s - 1.5) * .5 + 1) * np.pi / 4; y += np.stack([x * np.cos(a2), x * np.sin(a2)], 1)
    f = sum(bq(y, 'bandpass', [c / 1.13, c * 1.13], 1) * g for c, g in ((690, 1.), (1120, .62), (2650, .26), (3400, .14))) + bq(y, 'lowpass', 420, 1) * .28; return f * (np.clip(t / a, 0, 1) ** 1.3 * np.clip((d - t) / r, 0, 1) ** 1.4)[:, None] / len(ns) * .22
def brass(ns, d, a=.05, top=2600):                                                               # wide, low, once
    t = tt(d); y = np.zeros((len(t), 2))
    for i, m in enumerate(ns):
        for s in (-1, 0, 1): x = sum(np.sin(2 * np.pi * hz(m) * 2 ** (s * 8 / 1200) * h * t + s * h) / h for h in range(1, 22) if hz(m) * h < 8000); a2 = (s * .8 + 1) * np.pi / 4; y += np.stack([x * np.cos(a2), x * np.sin(a2)], 1)
    f = 170 + (top - 170) * np.minimum(1, t / (a * 2.2)) * np.exp(-np.maximum(0, t - a * 2.2) * 1.9); return np.tanh(np.stack([sweep(y[:, c], f, 1.0, 'low') for c in (0, 1)], 1) / len(ns) * .9) * (np.clip(t / a, 0, 1) * np.clip((d - t) / (d * .5), 0, 1) ** 1.3)[:, None] * .40
def suck(x, d=1.1):                                                                            # the room before the sound
    m = x if x.ndim == 1 else x.mean(1); q = tt(d); r = fftconvolve(m, R.standard_normal(len(q)) * np.exp(-q * 5.2))[:len(q)][::-1]; r = bq(r, 'highpass', 300); u = q / d; r = r / np.abs(r).max() * u ** 1.6; return np.stack([r, np.roll(r, 211)], 1) * .4
def piano(m, d=2.6, br=.6):                                                                      # felt and strings
    t = tt(d); f = hz(m); x = sum(np.sin(2 * np.pi * f * h * np.sqrt(1 + .00038 * h * h) * t * (1 + s * .0006) + h) * np.exp(-t * (1.1 + .55 * h)) / h ** (1.9 - br * .7) for h in range(1, 13) if f * h < 11000 for s in (-1, 1)); n = bq(R.standard_normal(len(t)), 'lowpass', 900) * np.exp(-t * 130) * .35; return (x * .22 + n * .3) * np.minimum(1, t / .003)
if K == 'spot':
    ON, HIT, FACE, CUT, BACK, GO, LAND = 1.50, [2.24, 2.62, 3.00], 3.44, 5.02, 5.18, 5.24, 6.46; L = [-.75, -.48, -.2, 0, .2, .48, .75]
    # the name loses its power
    t = tt(1.0); put(lamp(False), CLICK, 1, .8); put(np.tanh(sum(np.sin(2 * np.pi * np.cumsum(112 * h * np.exp(-t * 2.3)) / SR) / h for h in range(1, 14)) * .8) * np.exp(-t * 3.6) * .30, CLICK, -7, .5); put(zap(.30, 100, .5), CLICK + .02, -9, .4, .1); put(boom(38, 1.1, 1.2, .1), CLICK + .03, -8, .3); put(suck(slam(), .52), ON - .52, 1, .2)
    # the lamp behind her
    put(lamp(), ON, 4, 1.1); put(slam(38, 2.4, .8), ON, 1, .7); put(brass([33, 40, 45], 1.9, .05, 1500), ON + .01, 0, .6); put(voices([57, 64, 69], 2.4, .7, 1.), ON + .05, -1, .9); put(pad([33, 40, 45, 52], 2.6, .5, .5, 180, 900), ON, 2, .4); t = tt(2.0); put(sum(np.sin(2 * np.pi * 100 * h * t + h) / h for h in (2, 4, 6, 8, 11)) * .05 * np.clip(t / .05, 0, 1) * np.clip((2.0 - t) / .5, 0, 1), ON, -4, .2); put(air(2.0, 150, 900, .75, .7, -.5, .5), ON + .05, -10, .4)
    put(piano(69), ON + .30, -3, 1.); put(piano(64), ON + .50, -6, 1.)
    # the letters, two by two, from her to the sides
    for i, h in enumerate(HIT):
        w = .25 + .3 * i
        for s in (-1, 1): put(zap(.34, 100), h - .13 + .02 * (s > 0), -4, .5, s * w); put(strike([110, 110, 87.3][i], 1.5), h + .006 * (s > 0), -1 + i * .5, .6, s * w); tinks(h + .16, 13, -17, .75, s * w)
        put(slam([49, 55, 43.65][i], 1.3, .7), h, -4 + i, .5); put(pad([[45, 57, 64, 69], [45, 57, 60, 67, 72], [41, 53, 60, 65, 69, 76]][i], 1.4, .02, .9, 900, 2200), h, 0 + i * .5, .6); put(piano([72, 76, 77][i]), h, -2, 1.); put(piano([60, 64, 65][i]), h, -4, .8)
    put(rise(.62, 50, 5200), FACE - .62, -8, .3); put(suck(slam(), .40), FACE - .40, 2, .3)
    # seven lamps: and there she is
    for i, p in enumerate(L): put(lamp(), FACE + .016 * abs(i - 3), 0 if i == 3 else -5, .9, p)
    put(slam(32.7 * 1.25, 3., 1.), FACE, 4, .8); put(brass([36, 43, 48, 55], 2.2, .04, 3400), FACE, 2, .7); put(voices([60, 64, 67, 71, 74], 2.1, .10, .55), FACE, 4, 1.); put(pad([36, 48, 55, 60, 64, 67, 71, 74], 2.0, .04, .35, 1500, 3600), FACE, 4, .5); put(site('chime'), FACE + .03, 4, .6); put(site('pulse'), FACE, -3, .3); put(air(1.7, 240, 5600, .22, .7, 0, 0), FACE, -5, .6); tinks(FACE + .1, 30, -18, 1.1)
    for i, m in enumerate([79, 83, 86, 91, 95]): put(glass(m, 2.), FACE + .14 + i * .13, -11, 1., (-.6, .6, -.3, .3, 0)[i])
    for i, m in enumerate([72, 76, 79]): put(piano(m, 1.6), FACE + .42 + i * .24, -4, .9)
    # she shows the way
    put(lamp(False), CUT, 4, 1.2); put(slam(36, .9, .4), CUT, -8, .5); put(suck(slam(), .16), BACK - .16, 0, .1); put(lamp(), BACK, 5, .8); put(strike(100, .6), BACK, -5, .4); put(air(1.5, 260, 4400, .5, .8, -.7, .7), GO, -1, .5); put(air(1.1, 900, 7000, .45, .9, .5, -.4), GO + .12, -9, .5); put(slam(46, 1.0, .4), GO + .03, -5, .3)
    for i in range(96): put(tick(R.choice(PENTA), .7), GO + .54 + .62 * (i / 96) ** 1.1 + R.random() * .02, -19 + 3 * R.random(), .5, R.uniform(-.2, .8))
    for i, m in enumerate([72, 76, 79, 84, 88]): put(glass(m, 1.2), GO + .66 + i * .11, -13, .8, .1 + i * .12)
    put(site('wallet'), LAND - .1, 3, .3); put(boom(41, 1.2, 1.2, .1), LAND - .08, -7, .3); music(LAND - .12, 22)
if K == 'money':
    DROP, RUN, END, UP, TOP, GO, LAND = 1.40, 1.50, 4.62, 4.34, 5.70, 6.42, 7.72; S16 = (END - RUN) / 26
    # the light leaves the name, from the right to the left, and falls
    t = tt(.6); put(glass(88, 1.4), CLICK, -10, 1.); put(air(.62, 700, 6800, .72, .8, .7, -.6), CLICK - .06, -2, .5); put(suck(slam(), .46), DROP - .46, 3, .3)
    for i in range(110): u = (i + R.random()) / 110; put(tick(R.choice(PENTA) + int(10 * u), .9), CLICK + .03 + .40 * u, -20 + 5 * u, .5, .7 - 1.4 * u)
    x = np.sin(2 * np.pi * np.cumsum(1900 * np.exp(-tt(.34) * 5.5) + 60) / SR) * (tt(.34) / .34) ** 1.4 * .35; put(x, DROP - .34, -5, .5, -.4)
    # the floor: glass, and a wave that goes to the horizon
    put(slam(38, 2.8, .9), DROP, 4, .8); put(brass([33, 40, 45, 52], 2.2, .05, 2200), DROP, 0, .7); put(voices([57, 60, 64, 69], 3.0, .35, 1.6), DROP, 1, 1.); put(glass(69, 2.8, 1.), DROP, -2, 1.); put(glass(76, 2.6, .8), DROP + .004, -6, 1.); put(glass(84, 2.2, .6), DROP + .01, -10, 1.); put(air(1.9, 5200, 220, .06, .7, -.2, .9, .6), DROP, -1, .7); put(site('swell'), DROP, 1, .3); tinks(DROP + .05, 46, -16, 1.2)
    put(pad([33, 45, 52, 60, 64], 3.4, .4, .6, 260, 2600), DROP, 3, .4)
    # it runs
    for i in range(26):
        u = i / 26; root = 45 if i < 8 else 41 if i < 16 else 43; b = root + [0, 0, 12, 0, 7, 12, 0, 10][i % 8]; t = tt(.24); f = hz(b); x = sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * (8 + (6 - 3.4 * u) * h)) for h in range(1, 16)); a = RUN + i * S16; put(np.tanh(x * 1.5) * np.minimum(1, t / .002) * .36, a, -4 + 2.5 * u, .15, .3 * (-1) ** i)
        if i % 4 == 0: put(boom(49, .55, 2.2, .3), a, -1, .12)
        if i % 4 == 2: put(bq(R.standard_normal(int(.22 * SR)), 'bandpass', [900, 7800]) * np.exp(-tt(.22) * 24) * .45, a, -6, .4)
        put(bq(R.standard_normal(int(.05 * SR)), 'highpass', 6500) * np.exp(-tt(.05) * (60 if i % 2 else 120)) * .26, a, -11 if i % 2 else -16, .2, -.35 * (-1) ** (i // 2))
        put(tick([69, 76, 81, 84, 81, 76, 72, 76][i % 8] + (0 if i < 8 else -4 if i < 16 else -2), .5), a, -15 + 3 * u, .5, .5 * (-1) ** i)
    d = END - RUN; t = tt(d); u = t / d; hu = np.interp(t, np.linspace(0, d, 40), np.convolve(R.standard_normal(46), np.ones(7) / 7, 'valid')[:40]); x = sum(np.sin(2 * np.pi * np.cumsum(hz(57) * (1 + .5 * u + .05 * hu) * h) / SR) / h ** .9 for h in range(1, 12)); x = sweep(x, 700 + 2600 * u, 2.2) * .10 + sweep(R.standard_normal(len(t)), 1500 + 3000 * u, 1.3) * .05; put(x * np.clip(t / .25, 0, 1) * np.clip((d - t) / .15, 0, 1) * (1 + .3 * np.sin(2 * np.pi * 27 * t)), RUN, -3, .35)                                                # the light itself
    t = tt(d); c = (R.random(len(t)) < 34 / SR) * R.uniform(.3, 1., len(t)); put(bq(np.convolve(c, np.exp(-tt(.012) * 420), 'full')[:len(t)], 'highpass', 1800) * .8, RUN, -6, .4)
    for i, (t0, pn) in enumerate(T['money']['hits']): put(glass(PENTA[[0, 2, 4, 3, 5, 7, 6, 4][i % 8]] + (0 if t0 < 2.46 else -3 if t0 < 3.42 else 2), .8, .5), t0, -14, .55, np.clip(pn * 1.6, -1, 1) * .85)
    for i, (t0, pn) in enumerate(T['money']['stops']): put(piano([69, 72, 76, 81, 77, 81, 84, 88, 79, 83, 86, 91][i % 12], 1.8), t0, -1, .9, np.clip(pn * 1.4, -1, 1) * .7); put(site('token'), t0, -7, .4)
    for t0, p0 in ((1.98, -1), (2.52, 1), (3.02, -1), (3.55, 1), (4.05, -1)): put(air(.62, 380, 3000, .5, 1., p0, -p0 * .5), t0 - .30, -7, .4)
    # and from above
    put(air(1.7, 180, 6200, .74, .8, .6, -.2), UP - .06, 1, .6); put(rise(TOP - UP, 41, 6000), UP, -3, .4); put(voices([53, 60, 65, 69], TOP - UP + .3, 1.1, .3), UP, 0, .9); put(suck(slam(), .8), TOP - .8, 3, .3)
    for i in range(18): put(boom(49 + i, .3, 1.8, .4), UP + .30 + (TOP - UP - .34) * (1 - (1 - i / 18) ** 1.7), -13 + 7 * i / 18, .2)
    put(slam(43.65, 3., 1.), TOP, 5, .8); put(brass([41, 48, 53, 60], 2.2, .04, 3600), TOP, 2, .7); put(voices([65, 69, 72, 76, 79], 2.2, .08, 1.2), TOP, 4, 1.); put(site('chime'), TOP, 4, .6); put(site('pulse'), TOP, -4, .3); put(pad([41, 53, 57, 60, 64, 67, 72, 76], 2.3, .05, 1.3, 1600, 3600), TOP, 4, .5); put(air(1.5, 5200, 400, .05, .7, 0, 0, .6), TOP, -5, .6)
    for i, m in enumerate([72, 76, 79, 84, 88, 91]): put(glass(m, 1.8), TOP - .004 + i * .081, -8, .9, -.8 + i * .32); put(piano(m - 12, 1.8), TOP - .004 + i * .081, -8, .7, -.6 + i * .24)
    put(air(1.4, 300, 4800, .5, .8, .6, -.6), GO, -2, .5); put(slam(48, 1., .4), GO + .02, -6, .2)
    for t0, pn in T['one']['go']: put(tick(R.choice([60, 64, 67, 69, 72, 76]) + 12, .4), t0 - 6.5 + GO, -21 + 3 * R.random(), .45, pn * .9)
    put(site('wallet'), LAND - .08, 3, .3); put(boom(41, 1.2, 1.2, .1), LAND - .06, -7, .3); music(LAND - .10, 22)
# the room
big = K in ('spot', 'money'); q = tt(4.2 if big else 2.6); ir = R.standard_normal((len(q), 2)) * np.exp(-6.9 * q / (3.6 if big else 2.4))[:, None]; ir[:int(.012 * SR)] = 0; ir = bq(bq(ir, 'highpass', 220), 'lowpass', 5200); ir /= np.sqrt((ir ** 2).sum(0)); rv = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
x = dry[:N] + rv * .9
if big:                                                                                        # room for each blow: quieter on the way, a breath before, all of it when it lands
    P = [(0, 0), (1.44, -1), (1.5, -3), (2.1, -6), (2.2, -4), (3.30, -3.4), (3.43, -11), (3.44, 2), (4.6, 1), (5.1, 0), (8.7, 0)] if K == 'spot' else [(0, 0), (1.30, 0), (1.39, -8), (1.40, 1), (1.9, -2.5), (4.2, -3.2), (5.4, -1), (5.62, -3), (5.69, -10), (5.70, 2.4), (6.5, 0), (9.6, 0)]
    x *= db(np.interp(np.arange(N) / SR, *zip(*P)))[:, None]
x = bq(x, 'highpass', 26); x = x - .34 * bq(x, 'lowpass', 105, 1) + .30 * bq(x, 'highpass', 750, 1); lo = bq(x, 'lowpass', 120); m = lo.mean(1, keepdims=True); x = x - lo + m; t = np.arange(N) / SR; x *= np.clip((LEN - .02 - t) / .8, 0, 1)[:, None] ** 1.2; x = np.tanh(x * 1.1 / np.abs(x).max() * 1.05) * .8
pre, out = f'{W}/pre-{K}.wav', f'{W}/{K}.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -15 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, Pk = meas(out)
    if abs(I + 15) < .15: break
    G += -15 - I
print(K, f'{I:.2f} LUFS, peak {Pk:.2f} dB, gain {G:.1f}'); y = sf.read(out)[0]; print('dB each .25 s:', ' '.join(f'{20 * np.log10(np.sqrt((y[int(i * SR / 4):int((i + 1) * SR / 4)] ** 2).mean()) + 1e-6):.0f}' for i in range(int(LEN * 4))))
