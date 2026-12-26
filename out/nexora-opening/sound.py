"""The sound of the four opening films, made with the instruments of ../nexora-intro/mix.py (synthesis, and the effects of the site) in the key of NEXORA FM, which the page starts when the film leaves.
NXV_WORK=folder with sfx/ python3 sound.py lamp OUT.wav   (−15 LUFS, true peak ≤ −1 dB)"""
import ast, os, re, subprocess, sys
D_ = os.path.dirname(os.path.abspath(__file__)); K, OUT = sys.argv[1:3]; LEN = dict(lamp=6.3, search=6.2, eyes=6.6, puddle=6.6)[K]
src = open(D_ + '/../nexora-intro/mix.py').read(); tree = ast.parse(src); keep = []
for n in tree.body:                                                                             # the instruments only, not the scores
    if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.Try)): keep.append(n)
    if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]).split(',')[0].strip('(') in ('dry', 'bq', 'tt', 'site', 'PENTA'): keep.append(n)
import numpy as np; SR = 48000; W = os.environ['NXV_WORK']; N = int(LEN * SR); R = np.random.default_rng(12); exec(compile(ast.Module(keep, []), 'mix', 'exec'), globals()); PENTA = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]
db = lambda x: 10 ** (x / 20); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def die(t0):                                                                                    # the name of the first screen loses its power
    t = tt(.9); put(lamp(False), t0, 0, .8); put(np.tanh(sum(np.sin(2 * np.pi * np.cumsum(112 * h * np.exp(-t * 2.4)) / SR) / h for h in range(1, 14)) * .8) * np.exp(-t * 4) * .3, t0, -9, .5); put(site('metal'), t0, 2, .3)
def big(t0, notes, g=0.):                                                                       # she is lit, the name is whole
    put(slam(32.7 * 1.25, 3., 1.), t0, 4 + g, .8); put(brass(notes[:4], 2.4, .04, 3200), t0, 1 + g, .7); put(voices(notes[-5:], 2.6, .10, 1.1), t0, 4 + g, 1.); put(pad(notes, 2.7, .04, 1.4, 1500, 3400), t0, 4 + g, .5); put(site('chime'), t0 + .03, 4 + g, .6); put(site('pulse'), t0, -4 + g, .3); put(air(1.6, 240, 5600, .22, .7, 0, 0), t0, -7 + g, .6)
CM9 = [36, 43, 48, 55, 60, 64, 67, 71, 74]
if K == 'lamp':
    ON, HIT, FOC, KEY = .42, (1.72, 2.12, 2.52), 2.62, 3.30; die(.02)
    put(lamp(), ON, 4, 1.1); put(slam(38, 2.4, .8), ON, 1, .7); put(brass([33, 40, 45], 1.9, .05, 1500), ON + .01, 0, .6); put(voices([57, 64, 69], 2.8, .7, 1.), ON + .05, -1, .9); put(pad([33, 40, 45, 52], 2.9, .5, .5, 180, 900), ON, 2, .4); put(neon(.9), ON, -2, .4); put(piano(69), ON + .36, -3, 1.); put(piano(64), ON + .62, -6, 1.); put(air(2.6, 160, 420, .5, .6, -.2, .2), ON, -10, .3)
    for i, h in enumerate(HIT):
        w = .75 - .25 * i
        for s in (-1, 1): put(zap(.34, 100), h - .02 + .02 * (s > 0), -5, .5, s * w); put(strike([110, 110, 87.3][i], 1.5), h + .006 * (s > 0), -1 + i * .5, .6, s * w); tinks(h + .16, 9, -19, .75, s * w)
        put(slam([49, 55, 43.65][i], 1.3, .7), h, -4 + i, .5); put(pad([[45, 57, 64, 69], [45, 57, 60, 67, 72], [41, 53, 60, 65, 69, 76]][i], 1.4, .02, .9, 900, 2200), h, i * .5, .6); put(piano([72, 76, 77][i]), h, -2, 1.)
    put(sweep(R.standard_normal(int(.8 * SR)), np.linspace(400, 5200, int(.8 * SR)), 1.4) * np.sin(np.pi * tt(.8) / .8) ** 2 * .4, FOC, -9, .5); put(rise(.62, 50, 5200), KEY - .62, -7, .3); put(suck(slam(), .40), KEY - .40, 2, .3); put(lamp(), KEY, 1, .8); big(KEY, CM9)
    for i, m in enumerate([79, 83, 86, 91]): put(glass(m, 2.), KEY + .14 + i * .13, -11, 1., (-.6, .6, -.3, .3)[i])
    for i, m in enumerate([72, 76, 79, 84]): put(piano(m, 1.8), KEY + .90 + i * .22, -4, .9)
    CURVE = [(0, 0), (.4, -1), (1.6, -5), (2.6, -3.5), (3.27, -10), (3.30, 2), (4.6, 0), (7, -2)]
if K == 'search':
    ON, PASS, STOP, BACK, LOCK, NAME = .34, 1.72, 2.05, 2.30, 2.86, 3.62; die(.0); put(lamp(), ON, 4, 1.1, -.6); put(slam(40, 1.8, .6), ON, -2, .6)
    d = 1.75; t = tt(d); u = t / d; hum = sum(np.sin(2 * np.pi * 60 * h * t + h) / h for h in range(1, 12)) * .10 + sweep(R.standard_normal(len(t)), 500 + 1500 * u, 2.) * .22; put(hum * np.clip(t / .2, 0, 1) * np.clip((d - t) / .25, 0, 1), ON, -6, .4)                # the spot goes along
    for i in range(6): put(tick([57, 60, 64, 57, 60, 65][i] + 12, .5), ON + .30 + i * .20, -13, .8, -.8 + i * .26); put(boom(46, .5, 1.6, .2), ON + .30 + i * .20, -9 + i * .8, .2)
    put(pad([33, 45, 52, 57], 2.4, .4, .5, 220, 1500), ON, 2, .5); put(air(.75, 500, 3800, .55, 1., -.2, .9), PASS - .40, -1, .5); put(suck(slam(), .22), PASS - .22, 0, .2); put(glass(88, 1.4), PASS, -8, 1.)
    put(lamp(False), STOP, -1, 1., .7); put(slam(36, .8, .4), STOP, -6, .6); put(air(.62, 3400, 420, .4, 1., .9, .2), BACK, -2, .5); put(slam(44, 1.5, .8), LOCK, -1, .6); put(lamp(), LOCK, 1, .9, .2); put(piano(69), LOCK, 0, 1.); put(piano(76), LOCK + .22, -3, 1.); put(piano(72), LOCK + .44, -4, 1.); put(voices([57, 64, 69], 1.2, .3, .4), LOCK, 0, 1.)
    put(rise(.60, 50, 5600), NAME - .62, -6, .3); put(suck(slam(), .36), NAME - .36, 2, .3)
    for i in range(6): h = NAME + .085 * i; p = -.75 + .22 * i; put(zap(.26, 100), h - .02, -7, .4, p); put(strike([98, 98, 110, 110, 131, 131][i], 1.4), h, -3, .6, p); put(piano([60, 64, 67, 71, 72, 76][i] + 12, 1.8), h, -4, .9, p); tinks(h + .15, 6, -19, .8, p)
    big(NAME, CM9)
    for i, m in enumerate([79, 83, 86, 91]): put(glass(m, 1.8), NAME + .72 + i * .12, -11, 1., (-.6, .6, -.3, .3)[i])
    CURVE = [(0, 0), (1.6, -2), (2.1, -3), (2.86, -2.5), (3.58, -10), (3.62, 2), (5, 0), (7, -2)]
if K == 'eyes':
    OPEN, LET, REV, KEY, W0, W1 = .72, 1.10, 2.02, 2.56, 3.62, 5.22; die(.0); put(neon(1.8), .16, -8, .5, .5)
    for i in range(2): put(boom(48, .28, .8, .05), .28 + i * .24, -5, .15); put(boom(48, .28, .8, .05), 1.02 + i * .24, -5, .15)                                                        # a heart, close
    put(sweep(R.standard_normal(int(.5 * SR)), np.linspace(1200, 4200, int(.5 * SR)), 1.6) * np.sin(np.pi * tt(.5) / .5) ** 2 * .3, OPEN - .06, -10, .6); put(glass(81, 2.2), OPEN + .10, -9, 1.); put(voices([57, 60, 64], 1.6, .5, .4), OPEN, -1, 1.); put(pad([33, 45, 52], 1.9, .7, .4, 160, 900), .3, 0, .4)
    for i in range(6): h = LET + .145 * i; p = -.6 + .24 * i; put(zap(.20, 100), h - .01, -9, .5, p); put(strike([98, 98, 110, 110, 131, 131][i], .8), h, -6, .6, p); put(piano([69, 72, 76, 77, 79, 83][i], 1.5), h, -2, 1., p); put(glass([81, 84, 88, 89, 91, 95][i], 1.3), h, -12, 1., p)
    put(rise(.60, 45, 5600), KEY - .62, -5, .4); put(air(1.5, 220, 5200, .45, .8, -.9, .3, 2.0), REV - .04, -1, .6); put(suck(slam(), .36), KEY - .36, 2, .3); put(lamp(), KEY, 1, .8, -.3); big(KEY, [33, 40, 45, 52, 57, 60, 64, 67, 71], -1.)                 # the light goes round her: there she is
    for i, m in enumerate([72, 76, 79, 83]): put(piano(m, 1.6), KEY + .34 + i * .16, -5, .9)
    for i, (h, p) in enumerate(((3.92, -.5), (4.32, .4), (4.72, -.2), (5.12, .5))): put(lamp(False), h, -1 - i * .5, .9, p); put(slam([55, 49, 44, 41.2][i], .9, .5), h, -8, .5)                                                               # the lights go down, one by one
    put(pad([29, 41, 48, 53, 57, 64], 2.0, .5, .5, 1200, 260), W0 - .10, 1, .5); T_ = [0, .197, .349, .504, .668, .85, 1.]                                                                                               # the pen: when each letter begins
    for i in range(6):
        a, b = W0 + (W1 - W0) * T_[i], W0 + (W1 - W0) * T_[i + 1]; p = -.65 + .26 * i; d = b - a; t = tt(d); hiss = sweep(R.standard_normal(len(t)), 2600 + 2600 * t / d, 2.2) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 100 * t))) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .05, 0, 1) * .34
        put(hiss, a, -8, .5, p); put(zap(min(.24, d), 100), a - .01, -8, .5, p); put(strike([98, 98, 110, 110, 131, 131][i], 1.0), b, -5, .6, p); put(piano([72, 74, 76, 79, 81, 83][i], 1.8), b, -2, 1., p); put(glass([84, 86, 88, 91, 93, 95][i], 1.5), b, -11, 1., p); tinks(a + d * .5, 5, -22, .8, p)
    put(suck(slam(), .34), W1 - .34, -1, .3); big(W1, CM9, -2.5)
    for i, m in enumerate([79, 83, 86, 91]): put(glass(m, 1.6), W1 + .16 + i * .12, -11, 1., (-.6, .6, -.3, .3)[i])
    CURVE = [(0, 0), (1.0, -2), (1.95, -3), (2.52, -8), (2.56, 1), (3.5, -2), (5.18, -5), (5.22, 1.5), (7, -1)]
if K == 'puddle':
    LET, TILT, KEY = .62, (1.75, 3.45), 3.40; die(.0)
    for t0, g, p in ((.50, 0, 0), (1.02, -3, -.4), (1.62, -3, .4), (2.2, -7, -.5), (2.62, -9, .3), (4.4, -9, -.4)):                                                       # drops
        t = tt(.30); f0 = R.uniform(620, 980); put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * (t / .3) ** .7)) / SR) * np.exp(-t * 17) * np.minimum(1, t / .002) * .5, t0, -4 + g, 1.2, p); put(glass(R.choice([88, 91, 93]), 1.2, .3), t0 + .03, -17 + g, 1., p)
    put(pad([33, 40, 45, 52], 3.2, .8, .6, 170, 900), .3, 1, .5); put(bq(R.standard_normal(int(3.6 * SR)), 'bandpass', [500, 1500]) * np.sin(np.pi * tt(3.6) / 3.6) * .035, .1, -3, .6)
    for i in range(6): h = LET + .165 * i; p = -.7 + .28 * i; put(zap(.26, 100), h - .02, -7, .6, p); put(strike([98, 98, 110, 110, 87.3, 87.3][i], 1.3), h, -3, .8, p); put(piano([57, 60, 64, 67, 69, 72][i] + 12, 2.), h, -3, 1.2, p); put(slam(49, .7, .4), h, -10, .5)
    put(voices([57, 60, 64, 69], 2.2, .9, .6), TILT[0], 1, 1.); put(air(1.8, 170, 3800, .72, .8, 0, 0, 2.2), TILT[0], -3, .5); put(rise(1.1, 43, 5200), KEY - 1.12, -7, .4); put(suck(slam(), .5), KEY - .5, 2, .3); put(lamp(), KEY, 2, 1.); big(KEY, CM9)
    for i, m in enumerate([72, 76, 79, 83, 84]): put(piano(m, 1.8), KEY + .70 + i * .24, -4, .9); put(glass(m + 12, 1.8), KEY + .16 + i * .12, -12, 1., (-.6, .6, -.3, .3, 0)[i])
    CURVE = [(0, 0), (.6, -1), (1.7, -3), (3.36, -9), (3.40, 2), (4.8, 0), (7, -2)]
import soundfile as sf
from scipy.signal import fftconvolve
q = tt(4.); ir = R.standard_normal((len(q), 2)) * np.exp(-6.9 * q / 3.4)[:, None]; ir[:int(.012 * SR)] = 0; ir = bq(bq(ir, 'highpass', 220), 'lowpass', 5200); ir /= np.sqrt((ir ** 2).sum(0)); rv = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1); x = dry[:N] + rv * .9; x *= db(np.interp(np.arange(N) / SR, *zip(*CURVE)))[:, None]
x = bq(x, 'highpass', 26); x = x - .34 * bq(x, 'lowpass', 105, 1) + .30 * bq(x, 'highpass', 750, 1); lo = bq(x, 'lowpass', 120); m = lo.mean(1, keepdims=True); x = x - lo + m; t = np.arange(N) / SR; x *= np.clip((LEN - .02 - t) / 1.1, 0, 1)[:, None] ** 1.2; x = np.tanh(x * 1.1 / np.abs(x).max() * 1.05) * .8; pre = OUT[:-4] + '-pre.wav'; sf.write(pre, x, SR, subtype='FLOAT'); G = -15 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', OUT], check=True); I, Pk = meas(OUT)
    if abs(I + 15) < .15: break
    G += -15 - I
os.remove(pre); print(K, f'{I:.2f} LUFS, peak {Pk:.2f} dB'); y = sf.read(OUT)[0]; print('dB each .25 s:', ' '.join(f'{20 * np.log10(np.sqrt((y[int(i * SR / 4):int((i + 1) * SR / 4)] ** 2).mean()) + 1e-6):.0f}' for i in range(int(LEN * 4))))
