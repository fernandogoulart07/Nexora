"""Som do vídeo "Base na NEXORA" (out/base-video): só música e efeitos, sem voz (pedido do dono: "não precisa de fala, apenas
música e legenda piscando na tela").
Música: a estação SYNTHWAVE do rádio do site, renderizada a 120 BPM com a cadeia do site (node render_station.js SYNTHWAVE 34
audio/synth120.f32 31, com BPM=120). A 1ª nota cai em 0,05 s; cortando 0,05 s, a batida k cai em 0,5·k s, a mesma grade do anim.js.
Efeitos: os do site no volume real (node render_sfx.js swell swoosh token wallet chime rise pulse). Nada sintetizado.
Edição (só filtro e ganho sobre a própria estação):
  abertura: passa-baixa abrindo de 220 Hz a 16 kHz até o BASE entrar (2 s), com um respiro no último meio tempo;
  antes de cada troca de cena (6, 11 e 17 s): 1 tempo com passa-alta subindo (30 → 900 Hz) e volta cheia na batida;
  fim: passa-baixa descendo e silêncio junto com o preto (21–22 s).
Uso: python3 mix.py en|pt → audio/mix_<idioma>.wav (−14 LUFS, pico verdadeiro ≤ −1 dBTP). O som é o mesmo nos dois idiomas."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR, DUR, BEAT = 48000, 22.0, .5
LANG = sys.argv[1]
N = int(round(DUR * SR)); tt = np.arange(N) / SR
TARGET = float(os.environ.get('LUFS', -14.0))
SFX = [(0.0, 'swell'), (2.0, 'pulse'), (5.72, 'swoosh'), (9.0, 'token'), (9.25, 'token'), (9.5, 'token'), (9.75, 'token'),
       (10.78, 'swoosh'), (12.5, 'wallet'), (14.7, 'rise'), (17.0, 'pulse'), (17.0, 'chime')]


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


mus = f32(os.path.join(D, 'audio', 'synth120.f32'))[int(.05 * SR):]
if len(mus) < N: raise SystemExit(f'música curta: {len(mus) / SR:.1f} s < {DUR} s')
m = mus[:N].copy()
m = sweep(m, 0, int(2.0 * SR), 'lowpass', 220, 16000)
g = np.ones(N)
a, b = int(1.75 * SR), int(2.0 * SR); g[a:b] = np.linspace(1, .35, b - a)  # respiro antes do BASE
for t0 in (6.0, 11.0, 17.0):
    a, b = int((t0 - BEAT) * SR), int(t0 * SR)
    m[a:b] = sweep(m, a, b, 'highpass', 30, 900)[a:b]
a = int(21.0 * SR); m[a:] = sweep(m, a, N, 'lowpass', 16000, 250)[a:]
j = int(21.0 * SR); g[j:] *= np.clip(1 - (tt[j:] - 21.0) / (DUR - 21.0), 0, 1) ** 1.4
m *= g[:, None]

s = np.zeros((N, 2))
for t, name in SFX:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    if n > 0: s[i0:i0 + n] += x[:n]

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
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
mm = m.mean(1)
for t, name in SFX:
    a, b = int(t * SR), int((t + .4) * SR)
    print(f"{name:7s} {t:6.2f}: efeito − música {db(s[a:b].mean(1)) - db(mm[a:b]):+.1f} dB")
