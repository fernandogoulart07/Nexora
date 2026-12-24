"""Trilhas originais e o mapa das batidas usado pela animação. Os instrumentos ficam aqui; o arranjo de cada vídeo, em arr/<v>.py.
Uso: python3 beat.py alt|dip|fomo → audio/<v>.wav + data/<v>.beat.json (instante de cada bumbo, palma, chimbal, grave, acorde e nota)."""
import json, os, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
V = sys.argv[1]; HEAD, ARR = open(f'arr/{V}.py').read().split('# ----- arranjo', 1); ARR = '#' + ARR; SFX = []; exec(HEAD)
SR = 48000; BEAT = 60 / BPM; BAR = 4 * BEAT; DUR = NB * BAR + 2.; N = int(DUR * SR); rng = np.random.default_rng(SEED); EV = {}
os.makedirs('audio', exist_ok=True); os.makedirs('data', exist_ok=True)
def ev(k, t, *a): EV.setdefault(k, []).append([round(t, 4), *a])
def flt(x, f, kind='low', o=2): return sosfilt(butter(o, np.array(f) / (SR / 2), kind, output='sos'), x, axis=-1)
def tt(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def bus(): return np.zeros((2, N))
def put(b, x, t, g=1., pan=0.):
    i = int(round(t * SR)); n = min(x.shape[-1], N - i)
    if n <= 0: return
    if x.ndim == 1: x = np.vstack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)]) * 1.414
    b[:, i:i + n] += x[:, :n] * g
def saw(f, d, ph=0.):
    t = tt(d); p = (f * t + ph) % 1; dt = f / SR; y = 2 * p - 1          # polyBLEP: sem chiado digital
    a = p < dt; q = p[a] / dt; y[a] -= q + q - q * q - 1; a = p > 1 - dt; q = (p[a] - 1) / dt; y[a] -= q * q + q + q + 1; return y
def fade(x, a=.002, r=.004):
    n = int(a * SR); m = int(r * SR); x = x.copy(); x[..., :n] *= np.linspace(0, 1, n); x[..., -m:] *= np.linspace(1, 0, m); return x
# ---------- instrumentos
def kick():
    t = tt(.42); f = 47 + 125 * np.exp(-t * 38) + 210 * np.exp(-t * 190); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.6)
    return np.tanh(fade(y + .35 * flt(rng.standard_normal(len(t)), 3500, 'high') * np.exp(-t * 420), .0006, .03) * 1.9) * .92
def clap():
    t = tt(.34); n = rng.standard_normal((2, len(t))); e = sum(np.where(t >= d, np.exp(-(t - d) * 210), 0) for d in (0, .011, .022)) * .75 + np.where(t >= .031, np.exp(-(t - .031) * 21), 0)
    return fade(flt(flt(n, 900, 'high'), 7800) * e, .0004, .04) * .5
def hat(d=.05, k=95): t = tt(d); return fade(flt(rng.standard_normal(len(t)), 7600, 'high', 4) * np.exp(-t * k), .0004, .01) * .55
def ohat(): t = tt(.24); return fade(flt(rng.standard_normal(len(t)), 6600, 'high', 4) * np.exp(-t * 13), .001, .05) * .5
def shaker(): t = tt(.085); e = np.minimum(t / .02, 1) * np.exp(-np.maximum(t - .02, 0) * 60); return fade(flt(rng.standard_normal(len(t)), [4200, 11500], 'band') * e) * .8
def rim(): t = tt(.08); return fade((np.sin(2 * np.pi * 1720 * t) + .7 * np.sin(2 * np.pi * 2480 * t) + .3 * rng.standard_normal(len(t))) * np.exp(-t * 95), .0004) * .4
def conga(f): t = tt(.26); g = f * (1 + .28 * np.exp(-t * 60)); return fade((np.sin(2 * np.pi * np.cumsum(g) / SR) + .12 * flt(rng.standard_normal(len(t)), 2200, 'high') * np.exp(-t * 140)) * np.exp(-t * 15), .0008, .05) * .6
def logdrum(m, d):                                                      # log drum de amapiano: seno com queda de tom, FM e saturação
    t = tt(d + .12); f = hz(m) * (1 + .9 * np.exp(-t * 46)); p = 2 * np.pi * np.cumsum(f) / SR; env = np.where(t < d, np.exp(-t * 3.4), np.exp(-d * 3.4) * np.exp(-(t - d) * 40))
    y = np.sin(p + (1.7 * np.exp(-t * 20) + .35) * np.sin(2 * p)) * env; return fade(np.tanh(y * 2.3) * .7, .001, .02)
def stab(ms, d=.3, cut=2600):
    t = tt(d + .25); L = np.zeros((2, len(t)))
    for m in ms:
        for j, dt in enumerate((-.09, 0, .08)):
            s = saw(hz(m + dt), d + .25, rng.random()); L[0] += s * (1 - .35 * (j == 2)); L[1] += s * (1 - .35 * (j == 0))
    e = np.minimum(t / .004, 1) * np.exp(-t * 9.5); b = flt(L, 520); h = flt(L, cut); m = np.exp(-t * 12); return fade((h * m + b * (1 - m)) * e, .001, .03) * .085
def pluck(m, d=.5):                                                     # marimba/sino curto
    t = tt(d); f = hz(m); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 8) + .42 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26) + .16 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60); return fade(y, .001, .05) * .42
def pad(ms, d):
    t = tt(d); L = np.zeros((2, len(t)))
    for m in ms:
        for c in (0, 1): L[c] += saw(hz(m + (-.06 if c else .06)), d, rng.random()) + saw(hz(m + (.05 if c else -.04)), d, rng.random())
    return fade(L, .25, .3) * .03
def rise(d, a=300, b=9000):
    n = int(d * SR); x = rng.standard_normal((2, n)); o = np.zeros_like(x); K = 48; z = n // K + 1
    for k in range(K):
        f = a * (b / a) ** (k / K); i0 = max(0, k * z - 2000); y = flt(x[:, i0:min(n, (k + 1) * z)], [f * .7, min(f * 1.5, 20000)], 'band'); o[:, k * z:min(n, (k + 1) * z)] = y[:, k * z - i0:]
    return fade(o * np.linspace(0, 1, n) ** 2.2, .01, .006) * .55
def crash(d=2.2): t = tt(d); return fade(flt(rng.standard_normal((2, len(t))), 3800, 'high') * np.exp(-t * 2.6), .001, .2) * .28
def boom(): t = tt(1.5); f = 34 + 62 * np.exp(-t * 9); return fade(np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3) * 1.5), .001, .2) * .75
def rbass(m, d, cut=520):                                                # grave rolante (melodic house): duas serras + seno, filtro que fecha
    t = tt(d + .05); f = hz(m); y = saw(f, d + .05, .1) + saw(f * 1.006, d + .05, .6); e = np.exp(-t * 11); y = flt(y, cut) * (1 - e) + flt(y, cut * 3.2) * e; y = y * .5 + np.sin(2 * np.pi * f * t) * .9
    return fade(np.tanh(y * np.where(t < d, 1, np.exp(-(t - d) * 90)) * 1.3) * .6, .002, .02)
def arp(m, d=.32, cut=2400):                                            # sintetizador picado, aberto pelo corte do filtro
    t = tt(d); o = np.zeros((2, len(t)))
    for c, q in ((0, -.07), (1, .07)): o[c] = saw(hz(m + q), d, rng.random()) + .6 * saw(hz(m - q + 12), d, rng.random())
    e = np.exp(-t * 16); return fade((flt(o, cut) * e + flt(o, cut * .35) * (1 - e)) * np.exp(-t * 9), .0015, .04) * .16
def organ(m, d, br=1.):                                                  # órgão de house (M1): harmônicos de seno + clique
    t = tt(d + .06); f = hz(m); y = sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((1, 1), (2, .62), (3, .34 * br), (4, .2 * br), (6, .1 * br))); y += .5 * np.sin(2 * np.pi * f * 5.02 * t) * np.exp(-t * 60)
    return fade(np.tanh(y * .8) * np.where(t < d, np.exp(-t * 2.4), np.exp(-d * 2.4) * np.exp(-(t - d) * 55)), .0015, .015) * .42
def snap():
    t = tt(.2); n = rng.standard_normal((2, len(t))); return fade(flt(n, [1500, 5200], 'band') * (np.exp(-t * 70) + .25 * np.exp(-t * 16)) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 55) * .5, .0004, .03) * .6
def heart(): t = tt(.5); f = 44 + 46 * np.exp(-t * 26); return fade(np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 1.7), .002, .08) * .85
KK, CL, RM = kick(), clap(), rim()
B = {k: bus() for k in 'kick clap hats perc bass stab lead pad fx'.split()}
SW = .012                                                               # suingue das semicolcheias ímpares
def st(bar, s): return bar * BAR + s * BEAT / 4 + (SW if s % 2 else 0)
def K_(t, g=1.): put(B['kick'], KK, t, g); ev('kick', t, g)
def C_(t, g=1.): put(B['clap'], CL, t, g); ev('clap', t, g)
def groove(b, bass=1, st_=0, lead=0, shk=1, prc=1, hats=1, clap_=1, kick_=1, last=16):
    c = b % 4
    for s in range(16):
        if s >= last: break
        t = st(b, s); 
        if kick_ and s % 4 == 0: K_(b * BAR + s * BEAT / 4)
        if clap_ and s in (4, 12): C_(b * BAR + s * BEAT / 4)
        if hats and s % 4 == 2: put(B['hats'], ohat(), t, .62, .12); ev('ohat', t)
        if shk: g = (1., .42, .7, .5)[s % 4]; put(B['hats'], shaker(), t, .3 * g, -.3); ev('hat', t, g)
        if prc and s in (3, 6, 11, 14): f = {3: 196, 6: 262, 11: 233, 14: 175}[s]; put(B['perc'], conga(f), t, .5, .35 if s % 2 else -.35); ev('perc', t)
        if prc and s in (7, 10, 15): put(B['perc'], RM, t, .42, .2)
        if st_ and s in STAB: put(B['stab'], stab(CH[c], .2, 2100 + 700 * st_), t, .8 * st_); ev('stab', t)
    if bass:
        for s, iv, d in BASS:
            if s < last: put(B['bass'], logdrum(RT[c] + iv + (12 if RT[c] < 28 else 0), d * .25 * BEAT * .95), st(b, s), .9); ev('bass', st(b, s), RT[c] + iv)
    if lead:
        for s, m in LEAD[c]:
            if s < last: put(B['lead'], pluck(m), st(b, s), .62 * lead, .15 if s % 2 else -.15); ev('lead', st(b, s), m)
# ---------- arranjo (compasso de 2 s)
exec(compile(ARR, 'arranjo', 'exec'))
# ---------- mixagem
duck = np.ones(N)                                                       # o bumbo abre espaço para o resto (sidechain)
for t, g in EV['kick']:
    i = int(t * SR); n = min(int(.3 * SR), N - i); x = np.arange(n) / SR; duck[i:i + n] = np.minimum(duck[i:i + n], 1 - g * .78 * np.exp(-(x / .11) ** 2) )
n = int(1.7 * SR); t = np.arange(n) / SR; ir = flt(flt(rng.standard_normal((2, n)), 380, 'high'), 7500) * np.exp(-t * 4.2); ir[:, :int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
def rev(x, g): return np.stack([fftconvolve(x[c], ir[c])[:N] for c in (0, 1)]) * g
def delay(x, d=.375, g=.32):
    o = np.zeros_like(x)
    for k in range(1, 4): s = int(d * k * SR); o[k % 2, s:] += x.mean(0)[:-s] * g ** k * 1.5
    return o
low = duck; mid = .35 + .65 * duck
B = {k: v * G[k] for k, v in B.items()}
stab_, lead_ = flt(B['stab'], 180, 'high'), flt(B['lead'], 300, 'high'); send = rev(B['clap'] * .5 + B['perc'] * .35 + stab_ * .7 + lead_ * .8 + B['fx'] * .3, .34)
mix = B['kick'] + B['clap'] + B['hats'] * (.6 + .4 * duck) + B['perc'] * mid + B['bass'] * low + (stab_ + B['pad'] + send + delay(lead_)) * mid + lead_ * mid + B['fx'] * mid
bs_ = flt(B['bass'], 260, 'high'); mix += np.tanh(bs_ * 3.2) * .3 * low                    # harmônicos do grave: ele aparece também no celular
mix = flt(mix, 30, 'high'); mix += flt(mix, 2600, 'high', 1) * .35; mix /= np.percentile(np.abs(mix), 99.95); mix = np.tanh(mix * 1.15) / np.tanh(1.15); mix /= np.abs(mix).max()
end = int((NB * BAR + 1.9) * SR); mix[:, end - int(1. * SR):end] *= np.linspace(1, 0, int(1. * SR)) ** 1.5; mix[:, end:] = 0
from scipy.io import wavfile
wavfile.write(f'audio/{V}.wav', SR, (mix.T * .84 * 32767).astype(np.int16))
for k in EV: EV[k].sort()
json.dump({'bpm': BPM, 'dur': NB * BAR + 1.75, 'ev': EV, 'sfx': SFX}, open(f'data/{V}.beat.json', 'w'), separators=(',', ':')); print({k: len(v) for k, v in EV.items()}, 'rms', np.sqrt((mix ** 2).mean()).round(3))
