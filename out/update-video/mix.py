"""Som do vídeo "LAST 24 HOURS": só música e efeitos do site, sem voz.
Música: TECHNO (batidas 0–84) e SYNTHWAVE (84 em diante) do rádio do site a 128 BPM (BPM=128 node render_station.js …);
a 1ª nota cai em 0,05 s. Só filtro e ganho por cima. Efeitos: os do site, no volume real ou abaixo dele (node render_sfx.js …).
Uso: python3 mix.py → audio/mix.wav (−14 LUFS, pico ≤ −1 dBTP). A grade de batidas é a do anim.js."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, BEAT, LANG = 48000, 60 / 128, 'en'
DUR = 138 * BEAT; N = int(round(DUR * SR)); TARGET = float(os.environ.get('LUFS', -14.0))
U = [16 + 8 * i for i in range(8)]
FX = [(0, 'pulse'), (0, 'swell'), (6, 'token'), (8, 'pulse'), (15.4, 'swoosh'), (21, 'tick'), (29, 'rev'), (30, 'tick'),
      (77, 'chime'), (82, 'token'), (84, 'rev'), (86, 'pulse'), (86, 'chime'), (89, 'wallet'), (91, 'wallet'), (93, 'wallet'),
      (95, 'tick'), (96, 'tick'), (97, 'token'), (105, 'pulse'), (107, 'token'), (110, 'pulse'), (114, 'tick'), (115, 'tick'),
      (116, 'tick'), (117, 'tick'), (120, 'rise'), (124, 'pulse'), (128, 'swell'), (130, 'chime'), (132, 'tick'), (133, 'tick')]
FX += [(u + 1.7, 'swoosh') for u in U] + [(u, 'pulse') for u in U[1:]]
VOL = {'pulse': -8, 'chime': -5, 'swell': -5}   # dB abaixo do volume do site: aqui eles se repetem muito
SFX = [(b * BEAT, n) for b, n in sorted(FX)]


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


S = lambda b: int(round(b * BEAT * SR))
o = int(.05 * SR); A1, A2 = f32(D + '/audio/a.f32')[o:], f32(D + '/audio/b.f32')[o:]
rms = lambda x: np.sqrt(np.mean(x ** 2))
A2 = A2 * rms(A1[S(16):S(80)]) / rms(A2[S(4):S(44)])          # as duas estações na mesma altura
m = np.zeros((N, 2)); c = S(84); m[:c] = A1[:c]; n = min(len(A2), N - c); m[c:c + n] = A2[:n]
m[:S(8)] = sweep(m, 0, S(8), 'lowpass', 260, 15000)[:S(8)]    # abre até o "8 UPDATES"
m[c:S(86)] = sweep(m, c, S(86), 'lowpass', 300, 1400)[c:S(86)]  # abafada em "NOT HYPE", cheia em "UTILITY"
for b in U[1:] + [80, 100, 112, 128]:                          # 1 tempo de passa-alta antes de cada troca
    m[S(b - 1):S(b)] = sweep(m, S(b - 1), S(b), 'highpass', 30, 800)[S(b - 1):S(b)]
g = np.ones(N)
for b, w in ((8, .5), (86, .5), (110, .5), (124, .5)): g[S(b - w):S(b)] = np.linspace(1, .12, S(b) - S(b - w))  # respiros
m[S(134):] = sweep(m, S(134), N, 'lowpass', 16000, 250)[S(134):]
g[S(134):] *= np.linspace(1, 0, N - S(134)) ** 1.3
x = S(84); w = 480; g[x - w:x] *= np.linspace(1, 0, w); g[x:x + w] *= np.linspace(0, 1, w)
m *= g[:, None]

s = np.zeros((N, 2))
for t, name in SFX:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    if n > 0: s[i0:i0 + n] += x[:n] * 10 ** (VOL.get(name, 0) / 20)

L = m[:, 0] + s[:, 0]; R = m[:, 1] + s[:, 1]
A = os.path.join(D, 'audio'); pre = os.path.join(A, f'mix_pre.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy.SR = SR; sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
out = os.path.join(A, f'mix.wav')
for it in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
os.remove(pre)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
mm = m.mean(1)
for t, name in SFX:
    a, b = int(t * SR), int((t + .4) * SR)
    print(f"{name:7s} {t:6.2f}: efeito − música {db(s[a:b].mean(1)) - db(mm[a:b]):+.1f} dB")
