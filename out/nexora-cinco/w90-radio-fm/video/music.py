"""NEXORA RADIO FM · mixagem do vídeo (v1).
Música = as próprias estações do site, renderizadas com o motor e a cadeia do site (../../w80-radio/render_station.js →
audio/st/NN.f32, um arquivo por trecho de tl.json['ST'], com a última nota agendada no clique seguinte).
O ganho da música (xe.g do site) é simulado como no navegador (setTargetAtTime):
  troca de estação (nxRSet): no clique → 1e-4 (constante .12 s); +380 ms → .55, ou .2 se ela estiver falando (constante .6 s);
  fala da Mandy (h(1)/h(0)): → .2 ao começar e → .55 ao terminar (constante .25 s).
Efeitos = só os do site (render_sfx.js → audio/sfx/NOME.f32), no mesmo volume relativo à música que têm no site
(mesmo master .85 → compressor). Nenhum efeito sintetizado. A voz fica um pouco acima da música abaixada.
Saídas: audio/mix.wav (−14 LUFS, pico verdadeiro ≤ −1 dBTP), m_only/s_only/v_only.wav e viz.json (por quadro: espectro em
48 faixas da música, nível, batida e envelope da voz; lido pelo fm.html).
Uso: python3 music.py   (antes: node render_sfx.js swell tick blip rev, e um arquivo por estação de tl.json['ST'], i = 0, 1, 2…:
  node ../../w80-radio/render_station.js "ESTAÇÃO" PARA+3.5 audio/st/0i.f32 PARA, com PARA = clique seguinte + .1 − (1ª nota − .05);
  no último trecho, PARA = duração − (1ª nota − .05))"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', '..', 'common'))
import synth as sy
SR = 48000
TL = json.load(open(os.path.join(D, 'tl.json'))); DUR = TL['duration']; FPS = TL['fps']
sy.init(DUR, seed=9090); N = sy.N; tt = sy.tt
TARGET = float(os.environ.get('LUFS', -14.0))
VOICE_DB = float(os.environ.get('VOZ', 0.0))     # voz (RMS falado) em relação à música sem abaixar
ST = TL['ST']


def f32(p):
    return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def load_mono(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


# ---------------------------------------------------------------- estações (metade da diferença até a mediana corrigida)
segs = []
for i, (s, name, tc) in enumerate(ST):
    x = f32(os.path.join(D, 'audio', 'st', f'{i:02d}.f32'))
    stop = (ST[i + 1][2] + .1 - (s - .05)) if i + 1 < len(ST) else DUR
    r = np.sqrt(np.mean(x[:int(min(stop, 5) * SR)] ** 2)); segs.append((s - .05, x, r, name))
med = float(np.median([r for _, _, r, _ in segs]))
mL, mR = np.zeros(N), np.zeros(N)
for off, x, r, name in segs:
    g = (med / r) ** .5; i0 = int(round(off * SR)); n = min(len(x), N - i0)
    mL[i0:i0 + n] += x[:n, 0] * g; mR[i0:i0 + n] += x[:n, 1] * g
    print(f'{name:14s} {20 * np.log10(g):+.1f} dB')
MUS_RMS = med

# ---------------------------------------------------------------- ganho do bus (1 = .55), como o AudioParam do site
VO = TL['VO']
spk = [(v['t0'] - .02, v['t1'] + .12) for v in VO.values()]
speaking = lambda t: any(a <= t < b for a, b in spk)
ev = [(.15, 1.0, .5)]                                   # o terminal liga: a NEXORA FM entra
for s, name, tc in ST[1:]:
    ev.append((tc, 1e-4 / .55, .12))
    ev.append((tc + .38, (.2 if speaking(tc + .38) else .55) / .55, .6))
for a, b in spk:
    ev += [(a, .2 / .55, .25), (b, 1.0, .25)]
ev.sort()
gb = np.empty(N); v = 1e-4 / .55; k = 0; cur = None
blk = 64
for i in range(0, N, blk):
    t = i / SR
    while k < len(ev) and ev[k][0] <= t: cur = ev[k]; k += 1
    if cur: v = cur[1] + (v - cur[1]) * np.exp(-(blk / SR) / cur[2])
    gb[i:i + blk] = v
mL *= gb; mR *= gb

# fim: o terminal fecha (rev) e a música sai com o filtro descendo
t_end0 = TL['end']['close'] + .25; j = int(t_end0 * SR); fb = 1024
lpL, lpR = np.zeros(N - j), np.zeros(N - j)
for i in range(0, N - j, fb):
    q = i / max(1, N - j); f0 = 14000 * (380 / 14000) ** q
    sos = butter(2, f0, btype='low', fs=SR, output='sos'); s0 = max(0, i - 8192)
    lpL[i:i + fb] = sosfilt(sos, mL[j + s0:j + i + fb])[-len(lpL[i:i + fb]):]
    lpR[i:i + fb] = sosfilt(sos, mR[j + s0:j + i + fb])[-len(lpR[i:i + fb]):]
g = np.linspace(1, 0, N - j) ** 1.4
mL[j:] = lpL * g; mR[j:] = lpR * g

# ---------------------------------------------------------------- efeitos do site (volume relativo real)
sL, sR = np.zeros(N), np.zeros(N)
for t, name in TL['sfx']:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    sL[i0:i0 + n] += x[:n, 0]; sR[i0:i0 + n] += x[:n, 1]

# ---------------------------------------------------------------- voz
vo = np.zeros(N)
hp = butter(2, 80, btype='high', fs=SR, output='sos')
for n, v in VO.items():
    x = load_mono(os.path.join(D, 'audio', 'takes', f'vo{n}_{v["take"]}.wav'))
    a = max(0, int((v['src'] - .03) * SR)); x = sosfilt(hp, x[a:])
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); on = e > e.max() * .1
    x *= MUS_RMS * 10 ** (VOICE_DB / 20) / np.sqrt(np.mean(x[on] ** 2))
    i0 = int(round((v['t0'] - .03) * SR)); m = min(len(x), N - i0); vo[i0:i0 + m] += x[:m]

# ---------------------------------------------------------------- soma e loudness
L = mL + sL + vo; R = mR + sR + vo
fo = np.clip((DUR - tt) / .2, 0, 1); L *= fo; R *= fo
A = os.path.join(D, 'audio'); pre = os.path.join(A, 'mix_pre.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
for nm, (l, r) in dict(m_only=(mL, mR), s_only=(sL, sR), v_only=(vo, vo)).items():
    gg = sc * 10 ** (gain / 20); sy._wr(os.path.join(A, nm + '.wav'), np.clip(l * gg, -1, 1), np.clip(r * gg, -1, 1))
out = os.path.join(A, 'mix.wav')
for it in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I

db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for n, v in VO.items():
    a, b = int(v['t0'] * SR), int(v['t1'] * SR)
    print(f"fala {n}: voz − música {db(vo[a:b]) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")
for t, name in TL['sfx']:
    a, b = int(t * SR), int((t + .4) * SR)
    print(f"{name:6s} {t:6.2f}: efeito − música {db((sL[a:b] + sR[a:b]) / 2) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")

# ---------------------------------------------------------------- análise para o visualizador (por quadro)
mono = (mL + mR) / 2; NF = TL['frames']; nfft = 4096; win = np.hanning(nfft)
edges = np.geomspace(40, 7500, 49); fr = np.fft.rfftfreq(nfft, 1 / SR)   # as estações passam por um passa-baixa de 5,2 kHz no site
bidx = [np.where((fr >= edges[q]) & (fr < edges[q + 1]))[0] for q in range(48)]
bidx = [b if len(b) else np.array([np.argmin(abs(fr - edges[q]))]) for q, b in enumerate(bidx)]
spec, lev, low, voz = [], [], [], []
lp_ = sosfilt(butter(2, 140, btype='low', fs=SR, output='sos'), mono)
for f in range(NF):
    c = int((f + .5) / FPS * SR); a = max(0, c - nfft // 2); seg = mono[a:a + nfft]
    seg = np.pad(seg, (0, nfft - len(seg))) * win
    p = np.abs(np.fft.rfft(seg)) ** 2
    spec.append([10 * np.log10(p[b].mean() + 1e-14) for b in bidx])
    w = slice(max(0, c - 800), c + 800)
    lev.append(db(mono[w])); low.append(db(lp_[w])); voz.append(db(vo[w]))
spec = np.array(spec); lev = np.array(lev); low = np.array(low); voz = np.array(voz)
tilt = np.linspace(0, 14, 48)                    # agudos têm menos energia: compensa para as barras ficarem parecidas
sp = np.clip((spec + tilt - (np.percentile(spec + tilt, 97) - 52)) / 52, 0, 1)
nl = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
lv = nl(lev, np.percentile(lev[lev > -90], 5), np.percentile(lev, 99.5))
kick = np.maximum(0, np.diff(low, prepend=low[0])); kick = nl(kick, 0, np.percentile(kick, 99))
vz = nl(voz, -60 + db(vo[vo != 0]) * 0 + (db(vo[np.abs(vo) > 1e-6]) - 30), db(vo[np.abs(vo) > 1e-6]) + 4)
json.dump(dict(fps=FPS, bands=48, spec=[''.join(chr(48 + int(round(v * 74))) for v in row) for row in sp],
               lev=[round(float(v), 3) for v in lv], kick=[round(float(v), 3) for v in kick], voz=[round(float(v), 3) for v in vz]),
          open(os.path.join(D, 'viz.json'), 'w'), separators=(',', ':'))
print('viz.json', NF, 'quadros')
