"""NEXORA FM · videoclipe 1:1 · mixagem.
Música = as estações do site, renderizadas com o motor e a cadeia do site (../w80-radio/render_station.js → audio/st/N.f32).
Trocas = o sintonizador da NEXORA FM (scripts/radio_tuner.js), com as mesmas contas:
  sinal de uma estação  s = 1 − (|f − fe| − 0,06) / 0,44   (travada a ±0,06 MHz; some a 0,5 MHz)
  música  × s^0,9 · (1 − respiro), passa-baixa 700 + 19 300 · s^2,2 Hz;  chiado = ruído branco (passa-alta 420, passa-baixa
  7200) × 0,06 · (1 − s)^1,1 · (0,8 + 0,4 · acaso)
O ponteiro (f) varre de uma estação à outra em tl.sweep segundos, terminando no 1º tempo da estação nova.
Efeitos = só os do site (render_sfx.js do vídeo da rádio): swell quando o monitor liga, rev quando desliga.
Voz = Brittney (tomadas do vídeo da rádio + audio/takes/chip_a.mp3), com de-esser, 5 dB acima da música, que abaixa 4 dB enquanto ela fala.
Saídas: audio/mix.wav (−14 LUFS, pico ≤ −1 dBTP) e viz.json (por quadro: espectro, nível, batida, voz, ponteiro e sinal).
Uso: python3 music.py PASTA_ESTACOES   (PASTA com 0.f32 … 7.f32 do render_station.js, 44 s cada; ver README.md)"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
SR = 48000
TL = json.load(open(os.path.join(D, 'tl.json'))); DUR = TL['duration']; FPS = TL['fps']; SEGS = TL['segs']
ST_DIR = sys.argv[1]
SFX = os.path.join(D, '..', 'w90-radio-fm', 'video', 'audio', 'sfx')
sy.init(DUR, seed=4242); N = sy.N; tt = sy.tt
TARGET, DUCK_DB, VOICE_DB = -14.0, -4.0, 5.0
rng = np.random.default_rng(1985)


def f32(p): return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def load_mono(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


ease = lambda x: np.where(x < .5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2)

# ---------------------------------------------------------------- ponteiro do dial (MHz) a cada amostra
dial = np.full(N, SEGS[0]['freq'])
a, b = int(.25 * SR), int(TL['first'] * SR)
dial[:a] = 87.5; dial[a:b] = 87.5 + (SEGS[0]['freq'] - 87.5) * ease(np.linspace(0, 1, b - a))
for p, q in zip(SEGS, SEGS[1:]):
    a, b = int((q['t0'] - TL['sweep']) * SR), int(q['t0'] * SR)
    dial[b:] = q['freq']; dial[a:b] = p['freq'] + (q['freq'] - p['freq']) * ease(np.linspace(0, 1, b - a))
sig_of = lambda fe: np.clip(1 - (np.abs(dial - fe) - .06) / .44, 0, 1)

# ---------------------------------------------------------------- estações, cada uma com o próprio sinal
cache = {}
def station(i):
    if i not in cache: cache[i] = f32(os.path.join(ST_DIR, f'{i}.f32'))
    return cache[i]

rms = []
for s in SEGS:
    x = station(s['st']); i0 = int(s['src0'] * SR); i1 = int((s['src0'] + s['bars'] * s['bar']) * SR)
    y = sosfilt(butter(2, 120, btype='high', fs=SR, output='sos'), x[i0:i1].mean(1))
    rms.append(np.sqrt(np.mean(y ** 2)))
med = float(np.median(rms))
mL, mR = np.zeros(N), np.zeros(N); smax = np.zeros(N)
ms_now = tt * 1000
breath = .45 * (.5 + .5 * np.sin(ms_now / 97) * np.sin(ms_now / 41.3))
BLK = 128
for k, s in enumerate(SEGS):
    g = min(10 ** (3 / 20), max(10 ** (-5 / 20), (med / rms[k]) ** .8))   # aproxima as estações, sem empurrar demais a 8-BIT
    sg = sig_of(s['freq'])
    # só a janela em que essa estação é a da vez (a mesma frequência volta no fim: NEXORA FM)
    lo = (SEGS[k - 1]['t1'] - TL['sweep']) if k else 0.0
    hi = (s['t1'] if k + 1 < len(SEGS) else DUR)
    w = np.zeros(N, bool); w[int(lo * SR):int(hi * SR)] = True; sg = np.where(w, sg, 0)
    smax = np.maximum(smax, sg)
    idx = np.nonzero(sg > 0)[0]
    if not len(idx): continue
    a, b = idx[0], idx[-1] + 1
    src = station(s['st']); off = int(round((s['src0'] - s['t0']) * SR))     # amostra do arquivo = amostra do vídeo + off
    seg = src[a + off:b + off] * g
    sv = sg[a:b]; gm = sv ** .9 * (1 - (1 - sv) * breath[a:b] * (sv < 1))
    out = np.zeros_like(seg); zi = np.zeros((2, 1, 2))           # o passa-baixa do site é transparente com o sinal cheio
    for j in range(0, b - a, BLK):
        sl = slice(j, min(j + BLK, b - a)); v = float(sv[sl].mean())
        sos = butter(2, min(700 + 19300 * v ** 2.2, 20000), btype='low', fs=SR, output='sos')
        for ch in range(2):
            out[sl, ch], zi[ch] = sosfilt(sos, seg[sl, ch], zi=zi[ch])
    mL[a:b] += out[:, 0] * gm; mR[a:b] += out[:, 1] * gm
    print(f"{s['name']:13s} {20 * np.log10(g):+.1f} dB")

# ---------------------------------------------------------------- chiado do sintonizador (ruído do site, mesmo filtro e nível)
nz = rng.uniform(-1, 1, N)
nz = sosfilt(butter(2, 7200, btype='low', fs=SR, output='sos'), sosfilt(butter(2, 420, btype='high', fs=SR, output='sos'), nz))
flut = np.repeat(.8 + .4 * rng.random(N // 800 + 1), 800)[:N]
flut = np.convolve(flut, np.ones(480) / 480, 'same')              # setTargetAtTime .02 s a cada quadro do navegador
on = np.clip((tt - .2) / .15, 0, 1) * np.clip((TL['end'] + .25 - tt) / .1, 0, 1)
gs = .06 * (1 - smax) ** 1.1 * flut * on * .85
nzR = np.roll(nz, 9000)                                           # o chiado do site é mono; pequena diferença dá largura
mL += nz * gs; mR += nzR * gs * .97

# ---------------------------------------------------------------- fim: o monitor desliga, a música sai com o filtro descendo
j = int((TL['end'] + .02) * SR); fb = 1024; n = N - j
for ch, m in ((0, mL), (1, mR)):
    o = np.zeros(n); zi = np.zeros((1, 2))
    for i in range(0, n, fb):
        q = i / max(1, n); fc = 9000 * (260 / 9000) ** min(1, q * 1.6)
        sos = butter(2, fc, btype='low', fs=SR, output='sos'); o[i:i + fb], zi = sosfilt(sos, m[j + i:j + i + fb], zi=zi)
    m[j:] = o * np.clip(1 - np.arange(n) / (SR * .55), 0, 1) ** 1.6

# ---------------------------------------------------------------- abaixamento da música + voz (5 dB acima da música da hora)
spk = np.zeros(N)
for s in SEGS:
    w0, w1 = s['vo']['words'][0][1], s['vo']['words'][-1][2]; spk[int(w0 * SR):int((w1 + .1) * SR)] = 1
duck = np.zeros(N); v = 0.0
for i in range(0, N, 64):
    tgt = spk[i]; tau = .06 if tgt > v else .25; v = tgt + (v - tgt) * np.exp(-(64 / SR) / tau); duck[i:i + 64] = v
dg = 10 ** (DUCK_DB * duck / 20); mL *= dg; mR *= dg
vo = np.zeros(N)
hpv = butter(2, 80, btype='high', fs=SR, output='sos')
HS = butter(4, 5000, btype='high', fs=SR, output='sos')


def deess(x, r):
    """de-esser: a música do site passa por um passa-baixa de 5,2 kHz, então os "s" da voz ficavam estridentes.
    Banda acima de 5 kHz com −3 dB fixos e compressão quando passa de 0,35 × o RMS da fala."""
    h = sosfilt(HS, x); lo = x - h
    env = np.sqrt(np.convolve(h ** 2, np.ones(96) / 96, 'same')) + 1e-9
    g = np.minimum(1, (.35 * r / env) ** .7); g = np.convolve(g, np.ones(240) / 240, 'same')
    return lo + h * g * .71


def vlimit(x, r, k=2.6):
    """limitador de picos só na voz (crista em 2,6 × o RMS da fala), para o limitador final quase não mexer nela"""
    from scipy.ndimage import maximum_filter1d
    env = maximum_filter1d(np.abs(x), 96); g = np.minimum(1, k * r / (env + 1e-9))
    out = np.empty_like(g); v = 1.0; rel = np.exp(-1 / (SR * .06))
    for i in range(len(g)):
        v = g[i] if g[i] < v else g[i] + (v - g[i]) * rel; out[i] = v
    return x * out
for s in SEGS:
    x = sosfilt(hpv, load_mono(os.path.join(D, s['vo']['mp3'])))
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); act = e > e.max() * .1
    r = np.sqrt(np.mean(x[act] ** 2)); x = vlimit(deess(x, r), r)
    w0, w1 = s['vo']['words'][0][1], s['vo']['words'][-1][2]
    mus = np.sqrt(np.mean(((mL + mR) / 2)[int(w0 * SR):int(w1 * SR)] ** 2))
    x *= mus * 10 ** (VOICE_DB / 20) / np.sqrt(np.mean(x[act] ** 2))
    i0 = int(round(s['vo']['t'] * SR)); m = min(len(x), N - i0); vo[i0:i0 + m] += x[:m]

# ---------------------------------------------------------------- efeitos do site
sL, sR = np.zeros(N), np.zeros(N)
for t, name in ((.05, 'swell'), (TL['end'] - .02, 'rev')):
    x = f32(os.path.join(SFX, name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    sL[i0:i0 + n] += x[:n, 0]; sR[i0:i0 + n] += x[:n, 1]

# ---------------------------------------------------------------- soma e loudness
L = mL + sL + vo; R = mR + sR + vo
A = os.path.join(D, 'audio'); os.makedirs(A, exist_ok=True); pre = os.path.join(A, 'mix_pre.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
out = os.path.join(A, 'mix.wav')
for it in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico {TP:.2f} dBFS')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'f32le', '-ac', '1', '-'], capture_output=True).stdout
fin = np.frombuffer(raw, np.float32); pre_m = (L + R)[:len(fin)] / 2 * sc * 10 ** (gain / 20)
over = np.abs(pre_m) > .8; print(f'limitador: {100 * over.mean():.3f}% das amostras acima de 0,8; pico antes {20 * np.log10(np.abs(pre_m).max() / .8):+.1f} dB acima do teto')
os.remove(pre)

db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for s in SEGS:
    a, b = int(s['vo']['words'][0][1] * SR), int(s['vo']['words'][-1][2] * SR)
    print(f"voz “{s['vo']['text'][:24]}”: voz − música {db(vo[a:b]) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")

# ---------------------------------------------------------------- análise por quadro (visual)
mono = (mL + mR) / 2; NF = TL['frames']; nfft = 4096; win = np.hanning(nfft)
edges = np.geomspace(40, 7500, 33); fr = np.fft.rfftfreq(nfft, 1 / SR)
bidx = [np.where((fr >= edges[q]) & (fr < edges[q + 1]))[0] for q in range(32)]
bidx = [bb if len(bb) else np.array([np.argmin(abs(fr - edges[q]))]) for q, bb in enumerate(bidx)]
lp_ = sosfilt(butter(2, 140, btype='low', fs=SR, output='sos'), mono)
spec, lev, low, voz, dl, sgn = [], [], [], [], [], []
for f in range(NF):
    c = int((f + .5) / FPS * SR); a = max(0, c - nfft // 2); seg = mono[a:a + nfft]
    seg = np.pad(seg, (0, nfft - len(seg))) * win; p = np.abs(np.fft.rfft(seg)) ** 2
    spec.append([10 * np.log10(p[bb].mean() + 1e-14) for bb in bidx])
    w = slice(max(0, c - 800), c + 800)
    lev.append(db(mono[w])); low.append(db(lp_[w])); voz.append(db(vo[w]))
    cc = min(c, N - 1); dl.append(round(float(dial[cc]), 3)); sgn.append(round(float(smax[cc]), 3))
spec = np.array(spec); lev = np.array(lev); low = np.array(low); voz = np.array(voz)
tilt = np.linspace(0, 14, 32)
sp = np.clip((spec + tilt - (np.percentile(spec + tilt, 97) - 50)) / 50, 0, 1)
nl = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
lv = nl(lev, np.percentile(lev[lev > -90], 5), np.percentile(lev, 99.5))
kick = np.maximum(0, np.diff(low, prepend=low[0])); kick = nl(kick, 0, np.percentile(kick, 99))
vr = db(vo[np.abs(vo) > 1e-6]); vz = nl(voz, vr - 30, vr + 4)
json.dump(dict(fps=FPS, bands=32, spec=[''.join(chr(48 + int(round(v * 74))) for v in row) for row in sp],
               lev=[round(float(v), 3) for v in lv], kick=[round(float(v), 3) for v in kick], voz=[round(float(v), 3) for v in vz],
               dial=dl, sig=sgn), open(os.path.join(D, 'viz.json'), 'w'), separators=(',', ':'))
print('viz.json', NF, 'quadros')
