"""Trilha original do caso da NEXORA CABALS: noir calmo e misterioso (68 BPM, Ré menor).
Contrabaixo acústico caminhando, escovinha na caixa, piano elétrico, vibrafone com tremolo, pad grave e chiado de vinil.
Sintetizado aqui (numpy), sem amostras de terceiros. Para na virada (sting) e volta mais baixo; resolve no fim.

Uso: python3 musica.py DURAÇÃO saida.wav [deixas.json]   deixas: {"groove": s, "sting": s, "resume": s}
"""
import json
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
DUR = float(sys.argv[1])
OUT = sys.argv[2]
CUE = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
GROOVE = CUE.get('groove', 7.0)
STING = CUE.get('sting')
RESUME = CUE.get('resume')
N = int(DUR * SR)
R = np.random.default_rng(4663)

BPM = 68
BEAT = 60 / BPM
BAR = 4 * BEAT
# Dm9 · B♭maj7 · Gm9 · A7(♭9)   (voicings médios, piano elétrico)
CH = [[50, 53, 57, 60, 64], [46, 50, 53, 57, 62], [43, 46, 50, 53, 57], [45, 49, 52, 55, 58]]
ROOT = [38, 34, 31, 33]
WALK = [[38, 41, 45, 44], [34, 38, 41, 40], [31, 34, 38, 37], [33, 37, 40, 39]]   # caminhada com cromatismo
MOTIF = [74, 77, 76, 72, 69, None, 70, 69]   # vibrafone: oito colcheias por dois compassos


def T(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)


def bp(x, a, b, o=2):
    return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)


class Bus:
    def __init__(self):
        self.L, self.R = np.zeros(N), np.zeros(N)

    def add(self, s, at, pan=0.0, g=1.0):
        i = int(round(at * SR))
        if i >= N or i + len(s) <= 0:
            return
        if i < 0:
            s, i = s[-i:], 0
        s = s[:N - i] * g
        self.L[i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4) * 1.414
        self.R[i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4) * 1.414


def bass(m, d):
    t = T(d)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .25) + .15 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / .12)
    thump = lp(R.standard_normal(len(t)), 900) * np.exp(-t / .012) * .35
    e = np.exp(-t / .55) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .05)
    return lp(s * e + thump, 1800)


def epiano(ms, d):
    t = T(d)
    s = np.zeros(len(t))
    for m in ms:
        f = hz(m) * (1 + R.uniform(-.0008, .0008))
        s += np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * f * t) * np.exp(-t / .3))      # leve FM = brilho do tine
        s += .18 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .08)
    e = np.exp(-t / 1.8) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .3)
    trem = 1 + .12 * np.sin(2 * np.pi * 4.2 * t)
    return s * e * trem / len(ms)


def vibe(m, d=1.6):
    t = T(d)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .15) + .08 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t / .03)
    e = np.exp(-t / .9) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .2)
    return s * e * (1 + .35 * np.sin(2 * np.pi * 5.5 * t))


def brush(d=.32, g=1.0):
    t = T(d)
    n = bp(R.standard_normal(len(t)), 1800, 9000)
    return n * np.sin(np.pi * np.minimum(1, t / d)) ** 2 * .35 * g


def tap(g=1.0):
    t = T(.08)
    return (bp(R.standard_normal(len(t)), 2500, 8000) * np.exp(-t / .01) + .3 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / .02)) * g


def pad(ms, d):
    t = T(d)
    s = np.zeros(len(t))
    for m in ms:
        for det in (-.07, .07):
            ph = (hz(m) * (1 + det / 100) * t + R.random()) % 1
            s += (2 * ph - 1) * .3
        s += np.sin(2 * np.pi * hz(m) * t) * .6
    return lp(s, 900) * np.minimum(1, t / 2.0) * np.minimum(1, (d - t) / 2.0)


music = Bus()
nbars = int(DUR / BAR) + 1
silent = lambda a, b: STING is not None and RESUME is not None and a < RESUME and b > STING   # trecho calado da virada
level = lambda t: .6 if (RESUME is not None and t >= RESUME) else 1.0                         # volta mais baixo

# pad grave: o tempo todo (some na virada), um acorde por compasso
for k in range(nbars):
    t0 = k * BAR
    if silent(t0, t0 + BAR):
        continue
    music.add(pad([CH[k % 4][0] - 12, CH[k % 4][2] - 12], BAR + 2.0), t0, 0, .12 * level(t0))

# piano elétrico: um acorde por compasso, a partir do 2º compasso
for k in range(1, nbars):
    t0 = k * BAR
    if silent(t0, t0 + BAR) or t0 >= DUR - 1:
        continue
    music.add(epiano(CH[k % 4], BAR * .95), t0 + BEAT * .02, -.25, .35 * level(t0))
    music.add(epiano(CH[k % 4][1:4], BEAT * 1.4), t0 + BEAT * 2.5, -.25, .18 * level(t0))

# contrabaixo e escovinha: entram no groove
for k in range(nbars):
    t0 = k * BAR
    for b in range(4):
        tb = t0 + b * BEAT
        if tb < GROOVE or silent(tb, tb + BEAT) or tb >= DUR - BAR:
            continue
        music.add(bass(WALK[k % 4][b], BEAT * .95), tb, 0, .55 * level(tb))
        music.add(brush(BEAT * .9, .8 if b % 2 else .45), tb, .3, .5 * level(tb))
        if b % 2:
            music.add(tap(.5), tb, .35, .5 * level(tb))
        # colcheia "swingada" da escovinha
        music.add(brush(BEAT * .35, .3), tb + BEAT * .66, .3, .5 * level(tb))

# vibrafone: o motivo a cada dois compassos, a partir do 3º
for k in range(2, nbars, 2):
    t0 = k * BAR
    for j, m in enumerate(MOTIF):
        tj = t0 + j * BEAT
        if m is None or silent(tj, tj + BEAT) or tj >= DUR - 2:
            continue
        music.add(vibe(m + (0 if (k // 2) % 2 == 0 else -2)), tj, .4, .16 * level(tj))

# virada: golpe grave + drone até a volta
if STING is not None and RESUME is not None:
    t = T(2.6)
    hit = np.sin(2 * np.pi * np.cumsum(55 + 40 * np.exp(-t / .05)) / SR) * np.exp(-t / .7)
    hit += lp(R.standard_normal(len(t)), 300) * np.exp(-t / .18) * .4
    music.add(hit, STING, 0, .9)
    d = RESUME - STING + 1.5
    td = T(d)
    drone = (np.sin(2 * np.pi * hz(26) * td) + .5 * np.sin(2 * np.pi * hz(38) * td) + .2 * np.sin(2 * np.pi * hz(45) * td * 1.002))
    drone *= np.minimum(1, td / .8) * np.minimum(1, (d - td) / 1.2) * .25
    music.add(drone, STING + .1, 0, 1)

# final: acorde de Ré menor com 9ª que fica soando
fin = DUR - 2.8
if fin > 0:
    music.add(epiano([50, 53, 57, 64, 69], 2.8), fin, 0, .4)
    music.add(vibe(74, 2.8), fin + .05, .4, .2)
    music.add(bass(26, 2.8), fin, 0, .5)

# chiado de vinil: bem baixo
crack = np.zeros(N)
pos = R.integers(0, N, int(DUR * 7))
crack[pos] = R.uniform(-1, 1, len(pos))
crack = hp(crack, 2500) * .18 + lp(R.standard_normal(N), 4000) * .004
music.L += crack
music.R += np.roll(crack, 37)

# sala: reverb curto
n = int(2.2 * SR)
ir = lp(R.standard_normal(n) * np.exp(-np.arange(n) / SR / .38), 6000)
m = (music.L + music.R) / 2
wet = fftconvolve(m, ir)[:N] * .03
L, Rr = music.L + wet, music.R + np.roll(wet, 211)
fade = np.minimum(1, np.arange(N) / (.8 * SR)) * np.minimum(1, (N - np.arange(N)) / (1.2 * SR))
L, Rr = L * fade, Rr * fade
pk = max(np.abs(L).max(), np.abs(Rr).max())
L, Rr = L / pk * .8, Rr / pk * .8
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.stack([L, Rr], 1) * 32767).astype('<i2').tobytes())
print(OUT, DUR)
