"""Som do vídeo "Base na batida": a estação TECHNO do rádio do site a 120 BPM (BPM=120 node render_station.js TECHNO 42 audio/techno120.f32 40)
e os efeitos do site (audio/sfx, render_sfx.js). Só filtro e ganho na música: abre até a entrada (4 s), some por meio tempo antes de cada
virada (3,75 · 15,75 · 23,75 · 31,75) e volta cheia no bumbo. Sem voz. Uso: python3 mix.py → audio/mix_en.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR, TARGET = 48000, 36.0, -14.0; N = int(DUR * SR); tt = np.arange(N) / SR; A = os.path.join(D, 'audio')
SFX = [(0, 'swell'), (2.6, 'rise'), (4, 'pulse'), (5, 'chime'), (9.75, 'swoosh'), (12, 'wallet'), (12.5, 'wallet'), (13, 'wallet'), (13.5, 'wallet'), (14, 'pulse'), (15.75, 'swoosh'), (17, 'token'), (18.5, 'token'), (20, 'token'), (21.5, 'token'),
       (21.75, 'swoosh'), (22.5, 'pulse'), (23.75, 'swoosh')] + [(25.25 + k * .125, 'tick') for k in range(15)] + [(28, 'token'), (28.5, 'token'), (29, 'token'), (29.75, 'swoosh'), (32, 'pulse'), (32, 'chime')]
f32 = lambda p: np.fromfile(p, np.float32).astype(float).reshape(-1, 2)


def sweep(x, a, b, kind, f0, f1, blk=128):
    y = x.copy(); zi = None; a, b = int(a * SR), int(b * SR)
    for i in range(a, b, blk):
        sos = butter(2, f0 * (f1 / f0) ** ((i - a) / (b - a)), btype=kind, fs=SR, output='sos'); s = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * s[0][None, None, :]
        o, zi = sosfilt(sos, s, axis=0, zi=zi); y[i:i + len(s)] = o
    return y


m = f32(os.path.join(A, 'techno120.f32'))[int(.05 * SR):][:N]; m = sweep(m, 0, 3.75, 'lowpass', 350, 9000)
for t0 in (10, 22, 30): m = sweep(m, t0 - .5, t0, 'highpass', 30, 900)
g = np.ones(N)
for t0 in (4, 16, 24, 32): g *= 1 - .94 * np.clip((tt - t0 + .25) / .02, 0, 1) * (tt < t0 - .002)
g *= np.clip((35.9 - tt) / .9, 0, 1); m = m * g[:, None]; s = np.zeros((N, 2))
for t, n in SFX: x = f32(os.path.join(A, 'sfx', n + '.f32')); i = int(t * SR); k = min(len(x), N - i); s[i:i + k] += x[:k]
y = m + s; p = os.path.join(A, 'pre.wav'); o = os.path.join(A, 'mix_en.wav'); sy.SR = SR; q = .7 / np.abs(y).max(); sy._wr(p, y[:, 0] * q, y[:, 1] * q); gain = TARGET - sy._meas(p)[0]
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', o], check=True)
    I, TP = sy._meas(o); print(f'{I:.2f} LUFS, pico {TP:.2f}')
    if abs(I - TARGET) < .15: break
    gain += TARGET - I
