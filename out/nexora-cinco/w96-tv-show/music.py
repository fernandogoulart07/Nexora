"""NEXORA LIVE · mixagem.
Música = a estação SYNTHWAVE do site (100 BPM), renderizada com o motor e a cadeia do site (../w80-radio/render_station.js).
Ela entra com o filtro abrindo (1 compasso), fecha antes da virada para o gráfico e abre de uma vez quando o token dispara;
no fim sai com o filtro descendo.
Efeitos = só os do site, no volume do site (../w90-radio-fm/video/render_sfx.js → audio/sfx/*.f32): lista SFX do tl.json.
Voz = Brittney (audio/takes/voN.mp3), com de-esser, 3,5 dB acima da música (na janela da fala), que abaixa 4 dB enquanto ela fala.
Saídas: audio/mix.wav (−14 LUFS, pico ≤ −1 dBTP) e viz.json (por quadro: espectro, nível, batida e abertura da boca).
Uso: python3 music.py SYNTHWAVE.f32   (render_station.js "SYNTHWAVE" 66 SAIDA.f32 63; ver README.md)"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
SR = 48000
TL = json.load(open(os.path.join(D, 'tl.json'))); DUR = TL['duration']; FPS = TL['fps']
SFX = os.path.join(D, '..', 'w90-radio-fm', 'video', 'audio', 'sfx')
sy.init(DUR, seed=96); N = sy.N; tt = sy.tt
TARGET, DUCK_DB, VOICE_DB = -14.0, -4.0, 3.5
BAR = 2.4
sc_t = {s['id']: s for s in TL['scenes']}


def f32(p): return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def load_mono(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


ease = lambda x: np.where(x < .5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2)

# ---------------------------------------------------------------- música: SYNTHWAVE do começo, com o filtro do "programa"
st = f32(sys.argv[1])[:N]
st = np.pad(st, ((0, N - len(st)), (0, 0)))
fc = np.full(N, 20000.0)                         # frequência de corte do passa-baixa a cada amostra
lvl = np.ones(N)
a = int(BAR * SR); fc[:a] = 260 * (20000 / 260) ** ease(np.linspace(0, 1, a)); lvl[:a] = .35 + .65 * ease(np.linspace(0, 1, a))
p0, p1 = sc_t['pump']['t0'] - 2.3, sc_t['pump']['t0']   # fecha antes da virada para o gráfico, abre de uma vez no tempo 1
i0, i1 = int(p0 * SR), int(p1 * SR); fc[i0:i1] = 20000 * (900 / 20000) ** ease(np.linspace(0, 1, i1 - i0))
e0 = int((DUR - 1.25) * SR); n = N - e0
fc[e0:] = 12000 * (240 / 12000) ** np.minimum(1, np.linspace(0, 1.4, n)); lvl[e0:] = np.clip(1 - np.linspace(0, 1, n), 0, 1) ** 1.5
mL, mR = np.zeros(N), np.zeros(N); BLK = 256; zi = np.zeros((2, 1, 2))
for j in range(0, N, BLK):
    sl = slice(j, min(j + BLK, N)); sos = butter(2, min(float(fc[sl].mean()), 20000), btype='low', fs=SR, output='sos')
    for ch, m in ((0, mL), (1, mR)):
        m[sl], zi[ch] = sosfilt(sos, st[sl, ch], zi=zi[ch])
mL *= lvl; mR *= lvl

# ---------------------------------------------------------------- abaixamento da música + voz (5 dB acima da música da hora)
spk = np.zeros(N)
for v in TL['vo']: spk[int(v['words'][0][1] * SR):int((v['t1'] + .1) * SR)] = 1
duck = np.zeros(N); v = 0.0
for i in range(0, N, 64):
    tgt = spk[i]; tau = .06 if tgt > v else .25; v = tgt + (v - tgt) * np.exp(-(64 / SR) / tau); duck[i:i + 64] = v
dg = 10 ** (DUCK_DB * duck / 20); mL *= dg; mR *= dg
vo = np.zeros(N); vraw = np.zeros(N)
hpv = butter(2, 80, btype='high', fs=SR, output='sos')
HS = butter(4, 5000, btype='high', fs=SR, output='sos')


def deess(x, r):
    """de-esser: a música do site passa por um passa-baixa de 5,2 kHz, então os "s" da voz ficariam estridentes."""
    h = sosfilt(HS, x); lo = x - h
    env = np.sqrt(np.convolve(h ** 2, np.ones(96) / 96, 'same')) + 1e-9
    g = np.minimum(1, (.35 * r / env) ** .7); g = np.convolve(g, np.ones(240) / 240, 'same')
    return lo + h * g * .71


def vlimit(x, r, k=2.6):
    """limitador de picos só na voz, para o limitador final quase não mexer nela"""
    env = maximum_filter1d(np.abs(x), 96); g = np.minimum(1, k * r / (env + 1e-9))
    out = np.empty_like(g); v = 1.0; rel = np.exp(-1 / (SR * .06))
    for i in range(len(g)):
        v = g[i] if g[i] < v else g[i] + (v - g[i]) * rel; out[i] = v
    return x * out


for v in TL['vo']:
    x = sosfilt(hpv, load_mono(os.path.join(D, 'audio', 'takes', f"vo{v['n']}.mp3")))
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); act = e > e.max() * .1
    r = np.sqrt(np.mean(x[act] ** 2)); y = vlimit(deess(x, r), r)
    w0, w1 = v['words'][0][1], v['t1']
    mus = np.sqrt(np.mean(((mL + mR) / 2)[int(w0 * SR):int(w1 * SR)] ** 2))
    k = int(round(v['t'] * SR)); m = min(len(y), N - k)
    yw = y[int(w0 * SR) - k:int(w1 * SR) - k]                 # mesma janela da música: a voz fica VOICE_DB acima dela
    y *= mus * 10 ** (VOICE_DB / 20) / np.sqrt(np.mean(yw ** 2))
    vo[k:k + m] += y[:m]; vraw[k:k + m] += x[:m] / r

# ---------------------------------------------------------------- efeitos do site, no volume do site
sL, sR = np.zeros(N), np.zeros(N)
for t, name in TL['sfx']:
    x = f32(os.path.join(SFX, name + '.f32')); k = int(round(t * SR)); m = min(len(x), N - k)
    sL[k:k + m] += x[:m, 0]; sR[k:k + m] += x[:m, 1]
for v in TL['vo']:                                   # o site toca o blip quando a Mandy começa a falar
    x = f32(os.path.join(SFX, 'blip.f32')); k = int(round((v['t'] - .04) * SR)); m = min(len(x), N - k)
    sL[k:k + m] += x[:m, 0]; sR[k:k + m] += x[:m, 1]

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
pre_m = (L + R) / 2 * sc * 10 ** (gain / 20)
over = np.abs(pre_m) > .8
print(f'limitador: {100 * over.mean():.3f}% das amostras acima de 0,8; pico antes {20 * np.log10(np.abs(pre_m).max() / .8):+.1f} dB acima do teto')
hot = np.nonzero(np.abs(pre_m) > .8 * 10 ** (3 / 20))[0]
if len(hot):
    segs = np.split(hot, np.nonzero(np.diff(hot) > SR // 50)[0] + 1)
    print('acima de +3 dB do teto:', ', '.join(f'{g[0] / SR:.2f}s ({1000 * (g[-1] - g[0]) / SR:.0f} ms)' for g in segs[:12]))
os.remove(pre)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for v in TL['vo']:
    a, b = int(v['words'][0][1] * SR), int(v['t1'] * SR)
    print(f"voz {v['n']} “{v['text'][:28]}”: voz − música {db(vo[a:b]) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")
for t, name in TL['sfx']:
    a = int(t * SR); b = a + int(.5 * SR)
    print(f"efeito {name:7s} {t:5.2f}s: efeito − música {db((sL[a:b] + sR[a:b]) / 2) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB")

# ---------------------------------------------------------------- análise por quadro (visual): espectro, nível, batida e boca
mono = (mL + mR) / 2; NF = TL['frames']; nfft = 4096; win = np.hanning(nfft)
edges = np.geomspace(40, 7500, 33); fr = np.fft.rfftfreq(nfft, 1 / SR)
bidx = [np.where((fr >= edges[q]) & (fr < edges[q + 1]))[0] for q in range(32)]
bidx = [bb if len(bb) else np.array([np.argmin(abs(fr - edges[q]))]) for q, bb in enumerate(bidx)]
lp_ = sosfilt(butter(2, 140, btype='low', fs=SR, output='sos'), mono)
# boca: envelope da voz (sem a música), 30 ms de subida e 70 ms de descida, normalizado pela fala de cada linha
ve = np.sqrt(np.convolve(sosfilt(butter(2, [200, 3500], btype='band', fs=SR, output='sos'), vraw) ** 2, np.ones(960) / 960, 'same'))
spec, lev, low, mo = [], [], [], []
for f in range(NF):
    c = int((f + .5) / FPS * SR); a = max(0, c - nfft // 2); seg = mono[a:a + nfft]
    seg = np.pad(seg, (0, nfft - len(seg))) * win; p = np.abs(np.fft.rfft(seg)) ** 2
    spec.append([10 * np.log10(p[bb].mean() + 1e-14) for bb in bidx])
    w = slice(max(0, c - 800), c + 800)
    lev.append(db(mono[w])); low.append(db(lp_[w])); mo.append(20 * np.log10(ve[min(c, N - 1)] + 1e-9))
spec = np.array(spec); lev = np.array(lev); low = np.array(low); mo = np.array(mo)
tilt = np.linspace(0, 14, 32)
sp = np.clip((spec + tilt - (np.percentile(spec + tilt, 97) - 50)) / 50, 0, 1)
nl = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
lv = nl(lev, np.percentile(lev[lev > -90], 5), np.percentile(lev, 99.5))
kick = np.maximum(0, np.diff(low, prepend=low[0])); kick = nl(kick, 0, np.percentile(kick, 99))
ref = np.percentile(mo[mo > -60], 90)
op = nl(mo, ref - 24, ref - 2) ** .85
sm = np.zeros_like(op); v = 0.0
for i, x in enumerate(op):                           # por quadro: sobe rápido, desce um pouco mais devagar
    v = x if x > v else v + (x - v) * .55; sm[i] = v
json.dump(dict(fps=FPS, bands=32, spec=[''.join(chr(48 + int(round(v * 74))) for v in row) for row in sp],
               lev=[round(float(v), 3) for v in lv], kick=[round(float(v), 3) for v in kick], mouth=[round(float(v), 3) for v in sm]),
          open(os.path.join(D, 'viz.json'), 'w'), separators=(',', ':'))
print('viz.json', NF, 'quadros')
