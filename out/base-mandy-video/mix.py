"""Som do vídeo "a Mandy na Base": a voz (voice.py), a estação DEEP HOUSE do rádio do site a 120 BPM
(BPM=120 node render_station.js "DEEP HOUSE" 62 audio/house120.f32 59) e os efeitos do site no volume real
(node render_sfx.js swell swoosh token wallet chime rise pulse blip tick). A música abaixa na fala como no site (0,55 → 0,2).
Uso: python3 mix.py en|pt → audio/mix_<idioma>.wav (−14 LUFS)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR, BEAT = 48000, 52.0, .5
LANG = sys.argv[1]; N = int(DUR * SR); tt = np.arange(N) / SR; TARGET = -14.0
SFX = [(0.1, 'swell'), (4.0, 'pulse'), (5.5, 'rise'), (10.75, 'swoosh'), (12, 'tick'), (12.5, 'tick'), (13, 'tick'), (13.5, 'tick'), (14, 'token'), (14.25, 'token'), (14.5, 'token'), (14.75, 'token'),
       (16.25, 'swoosh'), (19.5, 'pulse'), (22.75, 'swoosh'), (23.75, 'wallet'), (24.75, 'wallet'), (30.75, 'swoosh'), (31.25, 'token'), (31.5, 'token'), (31.75, 'token'), (35.75, 'swoosh'), (44.5, 'pulse'), (44.5, 'chime')]


def f32(p):
    return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def sweep(x, a, b, kind, f0, f1, blk=128):
    """filtro de 2ª ordem com a frequência indo de f0 a f1 (exponencial) entre as amostras a e b; o estado passa de bloco a bloco"""
    y = x.copy(); zi = None
    for i in range(a, b, blk):
        k = (i - a) / max(1, b - a); f = f0 * (f1 / f0) ** k
        sos = butter(2, f, btype=kind, fs=SR, output='sos')
        seg = x[i:min(b, i + blk)]
        if zi is None: zi = sosfilt_zi(sos)[:, :, None] * seg[0][None, None, :]
        out, zi = sosfilt(sos, seg, axis=0, zi=zi); y[i:i + len(seg)] = out
    return y


m = f32(os.path.join(D, 'audio', 'house120.f32'))[int(.05 * SR):][:N].copy(); assert len(m) == N
m = sweep(m, 0, int(4 * SR), 'lowpass', 300, 16000)
for t0 in (11.0, 16.5, 23.0, 31.0, 36.0, 44.5):
    a, b = int((t0 - BEAT) * SR), int(t0 * SR); m[a:b] = sweep(m, a, b, 'highpass', 30, 700)[a:b]
vo = np.fromfile(os.path.join(D, 'audio', f'vo_{LANG}.f32'), np.float32).astype(float)[:N]
import json
cues = json.load(open(os.path.join(D, f'cues_{LANG}.json')))['cues']; duck = np.ones(N)
for c in cues:
    a, b = c['t0'], c['t1']; duck = np.minimum(duck, 1 - (1 - .2 / .55) * np.clip((tt - a + .2) / .2, 0, 1) * np.clip((b + .4 - tt) / .4, 0, 1))
g = duck * np.clip((DUR - .1 - tt) / 1.6, 0, 1); m *= g[:, None]
s = np.zeros((N, 2))
for t, name in SFX:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(t * SR); n = min(len(x), N - i0); s[i0:i0 + n] += x[:n]
on = duck < .4; r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
sp = np.zeros(N, bool)
for c in cues: sp |= (tt >= c['t0']) & (tt <= c['t1'])
G = 10 ** ((r(m.mean(1)[sp]) + 11 - r(vo[sp])) / 20); vo *= G   # voz 11 dB acima da música abaixada
print('ganho da voz %.1f dB; música cheia %.1f dB abaixo da voz' % (20 * np.log10(G), r(vo[sp]) - r(m.mean(1)[(duck > .99) & (tt > 5)])))
m = m + vo[:, None]
L = m[:, 0] + s[:, 0]; R = m[:, 1] + s[:, 1]
A = os.path.join(D, 'audio'); pre = os.path.join(A, f'mix_pre_{LANG}.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy.SR = SR; sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
out = os.path.join(A, f'mix_{LANG}.wav')
for it in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
os.remove(pre)
