"""Som dos 3 vídeos curtos: música do rádio do site (1 SYNTHWAVE, 2 TRAP, 3 TECHNO a 128 BPM: BPM=128 node render_station.js …) e os
efeitos do site (node render_sfx.js …). Só filtro e ganho por cima; sem voz. Uso: python3 mix.py 1|2|3 → audio/mixN.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
V = int(sys.argv[1]); SR, BEAT = 48000, 60 / 128; N = 15 * SR; TARGET = -14.0
S = lambda b: int(round(b * BEAT * SR))
# FX: (batida, efeito) · LP: (de, até, f0, f1) · HP = 1 tempo de passa-alta antes · GAP = respiro antes do impacto
C = {1: dict(FX=[(0, 'pulse'), (0, 'chime'), (2, 'rev'), (6, 'pulse'), (6.5, 'token'), (7.5, 'token'), (12, 'chime'), (13.6, 'swoosh'), (14, 'pulse'), (16.5, 'rev'), (18.7, 'swoosh'), (19, 'pulse'), (20, 'token'),
                (21, 'pulse'), (21, 'rev'), (22, 'rise'), (24, 'pulse'), (24, 'swell'), (25.5, 'wallet'), (28, 'pulse'), (28, 'chime'), (29.75, 'tick'), (30.1, 'tick')],
            LP=[(2, 6, 350, 700), (6, 14, 700, 15000), (19, 24, 900, 1600)], HP=[14, 28], GAP=[(2, .3), (21, .4), (24, .5)]),
     2: dict(FX=[(0, 'pulse'), (1, 'pulse'), (2, 'pulse'), (3.6, 'swoosh'), (4.4, 'wallet')] + [(b, 'tick') for b in range(6, 16)] + [(8, 'rise'), (10, 'pulse'), (10, 'rev'), (14, 'rise'), (16, 'pulse'), (16, 'rev'),
                (18, 'pulse'), (19, 'pulse'), (21, 'chime'), (22.8, 'swoosh'), (23.3, 'token'), (23.9, 'token'), (24.5, 'token'), (26, 'pulse'), (26, 'rev'), (28, 'pulse'), (28, 'swell'), (29.75, 'tick'), (30.1, 'tick')],
            LP=[(4, 10, 500, 2500), (21, 23, 1200, 14000)], HP=[4, 21, 28], GAP=[(10, .4), (16, .75), (26, .3)]),
     3: dict(FX=[(0, 'pulse'), (1, 'pulse'), (2, 'pulse'), (3.7, 'swoosh'), (4, 'wallet'), (4.5, 'token'), (5, 'wallet'), (5.5, 'token'), (6, 'wallet'), (9.6, 'rev'), (10.6, 'chime'), (11.4, 'swoosh'), (12, 'pulse')]
               + [(12.8 + i * 1.1 + .9, 'token') for i in range(4)] + [(17, 'rise'), (19, 'pulse'), (19, 'rev'), (22, 'pulse'), (24, 'pulse'), (26, 'pulse'), (26, 'chime'), (28, 'pulse'), (28, 'swell'), (29.75, 'tick'), (30.1, 'tick')],
            LP=[(0, 4, 400, 9000), (12, 18.6, 1100, 6000)], HP=[4, 12, 22, 28], GAP=[(4, .3), (19, .45), (22, .3)])}[V]
VOL = {'pulse': -8, 'chime': -5, 'swell': -5, 'rise': -6}
f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def sweep(x, a, b, kind, f0, f1, blk=128):
    y = x.copy(); zi = None
    for i in range(a, b, blk):
        sos = butter(2, f0 * (f1 / f0) ** ((i - a) / max(1, b - a)), btype=kind, fs=SR, output='sos'); seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = out
    return y


# compassos do meio da estação quando ela já está cheia
off = float(os.environ.get('OFF', 0)); m = f32(f'{D}/audio/m{V}.f32')[int(.05 * SR) + S(off):][:N].copy()
for a, b, f0, f1 in C['LP']: m = sweep(m, S(a), min(N, S(b)), 'lowpass', f0, f1)
for b in C['HP']: m = sweep(m, S(b - 1), S(b), 'highpass', 30, 800)
m[S(30):] = sweep(m, S(30), N, 'lowpass', 16000, 300)[S(30):]
g = np.ones(N)
for b, w in C['GAP']: g[S(b - w):S(b)] = np.linspace(1, .08, S(b) - S(b - w))
g[S(30.2):] *= np.linspace(1, 0, N - S(30.2)) ** 1.2; m *= g[:, None]
s = np.zeros((N, 2))
for b, n in C['FX']:
    x = f32(f'{D}/audio/sfx/{n}.f32'); i = S(b); k = min(len(x), N - i); s[i:i + k] += x[:k] * 10 ** (VOL.get(n, 0) / 20)
s[S(31.2):] *= np.linspace(1, 0, N - S(31.2))[:, None]
x = m + s; x *= .7 / np.abs(x).max(); pre, out = f'{D}/audio/pre{V}.wav', f'{D}/audio/mix{V}.wav'
sy.SR = SR; sy._wr(pre, x[:, 0], x[:, 1]); gain = TARGET - sy._meas(pre)[0]
for it in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    if abs(I - TARGET) < .15 and TP <= -1: break
    gain += TARGET - I
os.remove(pre); db = lambda q: 20 * np.log10(np.sqrt(np.mean(q ** 2)) + 1e-9)
print(V, f'{I:.2f} LUFS, pico {TP:.2f}; música por compasso:', [round(db(m[S(b):S(b + 4)])) for b in range(0, 32, 4)], 'efeitos:', [round(db(s[S(b):S(b + 4)])) for b in range(0, 32, 4)])
