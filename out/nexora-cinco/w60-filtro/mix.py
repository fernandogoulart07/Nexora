"""Vídeo do filtro da NEXORA · mixagem.
Música = a estação TECHNO do site, renderizada com o motor e a cadeia do site (../w80-radio/render_station.js → audio/techno.f32).
O ganho da música (xe.g do site) é simulado como no navegador (setTargetAtTime): fala da Mandy → .2 ao começar e .55 ao
terminar (constante .25 s). No fim, a música desce com um passa-baixa até o silêncio.
Efeitos = só os do site (render_sfx.js → audio/sfx/NOME.f32), no mesmo volume relativo à música que têm no site (mesmo
master .85 → compressor). Nenhum efeito sintetizado. Voz = audio/vo_track.wav (vo_build.py), um pouco acima da música abaixada.
Saída: audio/mix_<idioma>.wav (−14 LUFS, pico verdadeiro ≤ −1 dBTP).
Uso: NXLANG=pt python3 mix.py   (antes: node ../w80-radio/render_station.js "TECHNO" DURAÇÃO+4 audio/techno.f32 DURAÇÃO)"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
SR = 48000
LANG = os.environ.get('NXLANG', 'pt')
TL = json.load(open(os.path.join(D, f'tl_{LANG}.json'))); DUR = TL['duration']; E = TL['E']
sy.init(DUR, seed=1912); N = sy.N; tt = sy.tt
TARGET = float(os.environ.get('LUFS', -14.0))
VOICE_DB = float(os.environ.get('VOZ', 2.0))     # voz (RMS falado) em relação à música sem abaixar (o TECHNO é denso: +2 dB)


def f32(p):
    return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def load_mono(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


# ---------------------------------------------------------------- música (a estação já tocava quando o vídeo começa)
x = f32(os.path.join(D, 'audio', 'techno.f32'))
mL, mR = np.zeros(N), np.zeros(N); n = min(len(x), N)
mL[:n] = x[:n, 0]; mR[:n] = x[:n, 1]
MUS_RMS = float(np.sqrt(np.mean(x[:int(20 * SR)] ** 2)))

# ganho do bus (1 = .55), como o AudioParam do site
spk = [(v['t0'] - .02, v['t1'] + .12) for v in TL['VO'].values()]
ev = []
for a, b in spk: ev += [(a, .2 / .55, .25), (b, 1.0, .25)]
ev.sort()
gb = np.empty(N); v = 1.0; k = 0; cur = None; blk = 64
for i in range(0, N, blk):
    t = i / SR
    while k < len(ev) and ev[k][0] <= t: cur = ev[k]; k += 1
    if cur: v = cur[1] + (v - cur[1]) * np.exp(-(blk / SR) / cur[2])
    gb[i:i + blk] = v
mL *= gb; mR *= gb

# fim: depois do cartão a música sai com o filtro descendo
t_end0 = E['card'][0] + 1.2; j = int(t_end0 * SR); fb = 1024
lpL, lpR = np.zeros(N - j), np.zeros(N - j)
for i in range(0, N - j, fb):
    q = i / max(1, N - j); f0 = 14000 * (380 / 14000) ** q
    sos = butter(2, f0, btype='low', fs=SR, output='sos'); s0 = max(0, i - 8192)
    lpL[i:i + fb] = sosfilt(sos, mL[j + s0:j + i + fb])[-len(lpL[i:i + fb]):]
    lpR[i:i + fb] = sosfilt(sos, mR[j + s0:j + i + fb])[-len(lpR[i:i + fb]):]
g = np.linspace(1, 0, N - j) ** 1.4
mL[j:] = lpL * g; mR[j:] = lpR * g
mL *= np.clip(tt / .3, 0, 1); mR *= np.clip(tt / .3, 0, 1)      # entrada curta (a imagem também entra do preto)

# ---------------------------------------------------------------- efeitos do site (volume relativo real)
sL, sR = np.zeros(N), np.zeros(N)
for t, name in TL['sfx']:
    s = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(s), N - i0)
    sL[i0:i0 + n] += s[:n, 0]; sR[i0:i0 + n] += s[:n, 1]

# ---------------------------------------------------------------- voz (faixa já montada nas janelas)
vo = load_mono(os.path.join(D, 'audio', 'vo_track.wav'))
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo = sosfilt(butter(2, 80, btype='high', fs=SR, output='sos'), vo)
e = np.sqrt(np.convolve(vo ** 2, np.ones(480) / 480, 'same')); on = e > e.max() * .1
vo *= MUS_RMS * 10 ** (VOICE_DB / 20) / np.sqrt(np.mean(vo[on] ** 2))

# ---------------------------------------------------------------- soma e loudness
L = mL + sL + vo; R = mR + sR + vo
fo = np.clip((DUR - tt) / .2, 0, 1); L *= fo; R *= fo
A = os.path.join(D, 'audio'); pre = os.path.join(A, f'mix_pre_{LANG}.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy._wr(pre, L * sc, R * sc)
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
for n, v in TL['VO'].items():
    a, b = int(v['t0'] * SR), int(v['t1'] * SR)
    print(f"fala {n}: voz − música {db(vo[a:b]) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")
for t, name in TL['sfx']:
    a, b = int(t * SR), int((t + .4) * SR)
    print(f"{name:6s} {t:6.2f}: efeito − música {db((sL[a:b] + sR[a:b]) / 2) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")
