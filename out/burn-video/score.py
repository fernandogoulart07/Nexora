"""Trilha do vídeo da queima: original, na estética de EIGHTEEN SECONDS (ré menor, banda de verdade, 120 BPM), escrita na grade do anim.js.
NXV_MODELS = pasta com m.sf3 (MuseScore_General, licença MIT); NXV_WORK = pasta de trabalho. python3 score.py → mix.wav (−14 LUFS)"""
import os, random, subprocess, sys
import numpy as np, mido
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../nexora-trio/common'); import synth as sy
M, W = os.environ['NXV_MODELS'], os.environ['NXV_WORK']; SR, B, DUR = 48000, .5, 26; N = DUR * SR; rnd = random.Random(23); T = {}
PROG = {'bass': (0, 32), 'piano': (0, 0), 'vibes': (0, 11), 'horn': (0, 59), 'pizz': (0, 45), 'trem': (0, 44), 'str': (0, 48), 'cello': (0, 42), 'brass': (0, 61), 'bones': (0, 57), 'timp': (0, 47), 'jazz': (128, 32), 'orch': (128, 48)}
def note(p, b, n, l, v):
    c = 9 if PROG[p][0] else 0; t = max(0, b * B + rnd.gauss(0, .004)); v = int(max(1, min(127, v + rnd.gauss(0, 3)))); e = T.setdefault(p, [])
    e += [(t, 1, mido.Message('note_on', channel=c, note=n, velocity=v)), (t + l * B, 0, mido.Message('note_off', channel=c, note=n, velocity=0))]
def ch(p, b, ns, l, v, roll=0): [note(p, b + i * roll, n, l - i * roll, v) for i, n in enumerate(ns)]
def tune(p, b0, P, v):
    for b, n, l in P: note(p, b0 + b, n, l, v)
def slam(b, v=120, low=26):
    ch('brass', b, [50, 53, 57, 62], .9, v); ch('bones', b, [low + 12, low + 19], 1.2, v); note('timp', b, 38, 2, v); note('orch', b, 36, 1, v); note('jazz', b, 49, 5, v - 14); ch('piano', b, [low, low + 12, low + 24, 57, 62], 3, v - 14)
# 0–4 s: a sala escura, o contrabaixo e o número subindo
ch('piano', 0, [26, 38, 50, 57, 64], 7, 52, .04); note('bass', 0, 38, 2.6, 86); note('bass', 3, 41, .9, 72); note('bass', 4, 33, 2.4, 88); note('bass', 7, 37, .9, 88); ch('trem', 0, [50, 57], 8, 40)
for i in range(16): note('pizz', 3 + i * .25, [50, 53, 57, 61, 62, 65, 69, 73, 74, 77, 81, 85, 86, 89, 93, 97][i], .3, 46 + i * 3)
ch('vibes', 6.7, [69, 74, 77, 81], 1.6, 56, .05)
# 4–6 s: vendeu? não.
ch('brass', 8, [49, 55, 58, 61], .5, 104); note('timp', 8, 33, 1, 104); note('bass', 8, 33, .8, 108); ch('piano', 8, [33, 45, 49, 55], .8, 92)
ch('brass', 10, [50, 56, 59, 62], .6, 116); note('timp', 10, 32, 1, 114); note('bass', 10, 32, .8, 112); ch('piano', 10, [32, 44, 50, 56], .8, 100); note('orch', 10.1, 49, 1.4, 60)
# 6–12 s: o fogo. A banda inteira, a figura das cordas gira e o trompete canta por cima
slam(12); walk = [38, 41, 45, 44, 38, 41, 45, 48, 46, 45, 43, 41, 45, 43, 40, 37]
FIG = [0, 12, 3, 12, 7, 12, 3, 11]
for i in range(12):
    b = 12 + i; note('bass', b, [38, 41, 45, 44, 38, 36, 34, 33, 34, 36, 37, 45][i], .92, 104); note('jazz', b, 51, .8, 84); note('jazz', b + .5, 51, .4, 60); note('jazz', b, 36, .3, 104 if i % 2 == 0 else 60); i % 2 and note('jazz', b, 38, .3, 96)
    root = [50, 50, 50, 50, 50, 50, 46, 46, 43, 43, 45, 45][i]
    for k in range(4): note('cello', b + k * .25, root - 12 + FIG[(i * 4 + k) % 8] % (12 if k % 2 == 0 else 13), .24, 92 if k == 0 else 72)
for b, c in ((12, [50, 57, 62, 65]), (16, [50, 57, 62, 65]), (18, [46, 53, 58, 65]), (20, [43, 55, 58, 62]), (22, [45, 55, 61, 64])): ch('str', b, c, 4 if b == 12 else 2, 84)
tune('horn', 12, [(1, 69, .75), (2, 72, 1.25), (3.5, 71, .5), (4, 69, 1.75), (6, 70, .75), (7, 74, 1), (8, 77, 1.25), (9.5, 76, .5), (10, 74, .75), (11, 73, .9)], 112)
for b in (15.5, 19.5): ch('brass', b, [50, 57, 62, 65] if b < 18 else [46, 53, 58, 62], .35, 96)
for k in range(8): note('orch', 23 + k / 8, [48, 47, 45, 43][k // 2], .2, 60 + k * 7)
# 12–14 s: zero. Tudo para; piano, baixo e um vibrafone
slam(24, 108); note('bass', 25.5, 33, .4, 70); note('bass', 26, 38, 1.6, 84); ch('vibes', 25.5, [65, 69, 76, 81], 2.4, 58, .08); ch('trem', 24.6, [62, 69], 3.3, 44)
# 14–17,5 s: os blocos. Pizzicato contando, sobe por semitons até o corte
for i in range(14):
    b = 28 + i * .5; u = i // 4; note('pizz', b, [50, 57, 53, 57][i % 4] + u, .3, 66 + i * 3); note('pizz', b + .25, 62 + u, .2, 44 + i * 3); note('jazz', b, 44, .2, 50 + i * 3)
    if i % 2 == 0: note('bass', b, 38 + u, .9, 88 + i * 2)
    if i > 3: note('timp', b, 38 + u if i % 2 else 33 + u, .4, 44 + i * 4)
for u in range(4): ch('trem', 28 + u * 1.75, [50 + u, 56 + u, 62 + u, 65 + u], 1.75, 48 + u * 14)
tune('horn', 30, [(0, 74, 1.7), (2, 76, 1.6), (4, 77, .8)], 88)
# 17,5–22 s: a prova. Metade da velocidade, acorde quente, o hash batendo como máquina de escrever
slam(35, 110, 22); ch('str', 35, [46, 53, 58, 62, 65], 2.8, 74); ch('str', 38, [43, 50, 58, 62, 67], 3, 74); ch('str', 41, [45, 52, 55, 61, 64], 3, 80)
for b, n in ((36, 34), (37, 46), (38, 43), (39.5, 50), (40, 43), (41, 45), (42, 40), (43, 37)): note('bass', b, n, .9, 92)
tune('horn', 36, [(.5, 65, .5), (1, 69, .9), (2, 74, 1.8), (4, 70, .5), (4.5, 69, .5), (5, 67, .9), (6, 73, 1.8)], 92); ch('piano', 38, [50, 55, 58, 62], 2, 60, .03); ch('piano', 41, [49, 55, 58, 64], 2, 64, .03)
for k in range(12): note('orch', 42.5 + k / 8, [48, 47, 45, 43][k // 3], .2, 40 + k * 6); note('orch', 42 + k / 6, 38, .1, 24 + k * 6)
# 22–26 s: o fecho
slam(44, 124); ch('str', 44, [50, 57, 62, 65, 69, 74], 6.5, 100); ch('bones', 45.5, [38, 45], .4, 104); ch('brass', 45.5, [50, 57, 62, 65], .4, 104)
tune('horn', 44, [(1, 81, .75), (2, 84, 1.25), (3.5, 83, .5), (4, 81, 3.4)], 116)
for b, n, l in ((45, 41, .9), (46, 45, .9), (47, 44, .9), (48, 38, 3.5)): note('bass', b, n, l, 100)
for i in range(4): note('jazz', 44 + i, 51, .8, 84); note('jazz', 44 + i, 38 if i % 2 else 36, .3, 98)
ch('brass', 48, [50, 53, 57, 60, 64], 1.2, 96); note('jazz', 48, 49, 5, 90); note('timp', 48, 38, 3, 100); ch('piano', 48, [26, 38, 53, 57, 60, 64], 4, 80, .03); ch('vibes', 49.5, [69, 76, 81, 88], 3, 54, .1)

bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); db = lambda x: 10 ** (x / 20); t = np.arange(N) / SR; rng = np.random.default_rng(23)
BAND = {'bass': (-20, 0, .05), 'piano': (-23.5, -.35, .25), 'vibes': (-25, .45, .45), 'horn': (-20.5, .12, .32), 'pizz': (-23.5, .3, .3), 'trem': (-26, -.1, .45), 'str': (-23.5, 0, .5), 'cello': (-22.5, -.25, .28), 'brass': (-21, .2, .32), 'bones': (-22, -.3, .28), 'timp': (-21, .1, .35), 'jazz': (-23.5, .05, .18), 'orch': (-23, 0, .4)}
os.makedirs(W + '/stems', exist_ok=True); ps = []
for p, E in T.items():
    mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); c = 9 if PROG[p][0] else 0; tr.append(mido.MetaMessage('set_tempo', tempo=500000)); tr.append(mido.Message('program_change', channel=c, program=PROG[p][1])); last = 0
    for s, _, m in sorted(E, key=lambda e: e[:2]): k = round(s * 1920); m.time = k - last; last = k; tr.append(m)
    tr.append(mido.MetaMessage('end_of_track', time=5760)); mid.save(f'{W}/stems/{p}.mid')
    ps.append(subprocess.Popen(['fluidsynth', '-ni', '-q', '-g', '.7', '-R', '0', '-C', '0', '-r', '48000', '-O', 'float', '-T', 'wav', '-F', f'{W}/stems/{p}.wav', '-o', 'synth.dynamic-sample-loading=1', f'{M}/m.sf3', f'{W}/stems/{p}.mid'], stdout=subprocess.DEVNULL))
    if len(ps) == 4: [x.wait() for x in ps]; ps = []
[x.wait() for x in ps]
dry, send = np.zeros((N, 2)), np.zeros((N, 2))
for p, (L, pan, w) in BAND.items():
    _, x = wavfile.read(f'{W}/stems/{p}.wav'); x = x.astype(float)[:N]; x = np.pad(x, ((0, N - len(x)), (0, 0))); e = np.sqrt((x ** 2).mean(1).reshape(-1, SR // 10).mean(1)); x *= db(L) / np.sqrt((e[e > e.max() * .1] ** 2).mean())
    if p == 'bass': x = .65 * x + .35 * np.tanh(x * 7) / 5
    a = (pan + 1) * np.pi / 4; x = x * [np.cos(a) * 1.41, np.sin(a) * 1.41]; dry += x; send += x * w
n = int(1.7 * SR); q = np.arange(n) / SR; ir = bq(bq(rng.standard_normal((n, 2)), 'lowpass', 4200) * np.exp(-6.9 * q / 1.7)[:, None], 'highpass', 170); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
ramp = lambda *P: np.interp(t, [p[0] for p in P], [p[1] for p in P])[:, None]
music = np.tanh((dry + .85 * wet(send)) * ramp((0, .9), (5.75, 1), (5.9, .12), (5.985, 1), (17.3, 1), (17.46, .2), (17.49, 1), (21.8, 1), (21.93, .2), (21.985, 1), (26, 1)) * 1.3) / 1.2
# ruídos: fogo (ronco, chiado e estalos), a ignição, os golpes, a máquina de escrever do hash
fire = ramp((0, 0), (5.98, 0), (6.1, 1), (7.6, .8), (8.2, .55), (9.5, .8), (11.2, .75), (12, .16), (15, .1), (15.6, .32), (17.4, .32), (17.6, .12), (19, .22), (21.9, .2), (22.05, 1), (24, .75), (26, .3))
ns = rng.standard_normal((N, 2)); fl = .7 + .3 * bq(rng.standard_normal(N), 'lowpass', 5) / .015; roar = bq(ns, 'lowpass', 190) * 1.5 + bq(bq(ns, 'highpass', 900), 'lowpass', 5200) * .05; fx = roar * np.clip(fl, .3, 1.6)[:, None] * .42
for _ in range(620):
    i = rng.integers(0, N - 2400); k = int(rng.integers(120, 1100)); s = rng.standard_normal(k) * np.exp(-np.arange(k) / (k / 7)); s = bq(s, 'highpass', 1400); a = rng.random(); fx[i:i + k] += (s * .8 * rng.random() ** 3)[:, None] * [1 - a, a]
fx *= fire
def put(x, s, g=1, pan=0): i = int(s * SR); k = min(len(x), N - i); fx[i:i + k] += x[:k, None] * [g * min(1, 1 - pan), g * min(1, 1 + pan)]
def boom(d=1.6, f0=95, f1=34): q = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-q * 14)) / SR) * np.exp(-q * 3.6)
def whoosh(d, f0, f1, rise):
    k = int(d * SR); q = np.linspace(0, 1, k); x = rng.standard_normal(k); lo, hi = bq(bq(x, 'lowpass', f0 * 1.6), 'highpass', f0 * .5), bq(bq(x, 'lowpass', f1 * 1.6), 'highpass', f1 * .5); return (lo * (1 - q) + hi * q) * (q ** 2.4 * np.minimum(1, (1 - q) * 40) if rise else (1 - q) ** 2.2 * np.minimum(1, q * 60))
for s, g in ((6, .55), (22, .5)): put(boom(2.2), s, g); put(whoosh(1.5, 2600, 300, 0), s, .34); put(whoosh(.9, 300, 5000, 1), s - .9, .16)
for s, g in ((4, .22), (5, .3), (12, .32), (17.5, .3)): put(boom(1.1), s, g)
put(whoosh(1.2, 6000, 2500, 0), 12, .07)
click = lambda f: bq(rng.standard_normal(1400) * np.exp(-np.arange(1400) / 110), 'bandpass', [f, f * 2.2]) * 2.6
for i in range(33): put(click(1900 + 500 * rng.random()), 19 + i / 33, .20 + .06 * rng.random(), rng.random() * .6 - .3)
for i in range(18): put(click(2300), .25 + i * 1.1 / 18, .10); put(click(2300), 14.3 + i * .7 / 18, .08)
for i in range(41): put(click(700 + 26 * i), 15 + i * 1.6 / 41, .12, (i % 7 - 3) / 6)
put(whoosh(.9, 700, 3000, 1), 18.1, .12); put(boom(.7), 19, .28)
x = 1.1 * music + fx + .16 * wet(fx); x *= ramp((0, 0), (.02, 1), (24.8, 1), (25.95, 0), (26, 0)); x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max()
pre, out = W + '/pre.wav', W + '/mix.wav'; sy.SR = SR; sy._wr(pre, x[:, 0], x[:, 1]); G = -14 - sy._meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = sy._meas(out); print(f'{I:.2f} LUFS pico {P:.2f}')
    if abs(I + 14) < .15: break
    G += -14 - I
seg = lambda y, a, b: round(float(20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)), 1)
for a, b in ((0, 4), (4, 5.8), (6, 8), (8, 12), (12, 14), (14, 17.4), (17.5, 22), (22, 25)): print(a, b, 'música', seg(music, a, b), 'ruídos', seg(fx, a, b))
