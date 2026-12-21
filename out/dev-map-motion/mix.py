"""Som do vídeo animado da CARTEIRA DO DEV (motion graphics, sem gravação do site).
Música: a estação TECHNO do rádio do site no andamento dela (128 BPM), renderizada pelo motor do site (render_station.js).
Efeitos: só os do site, no volume real (render_sfx.js). Voz: os mp3 já gravados da Mandy (assets/vo). Nada sintetizado.
Grade: a 1ª nota da estação cai em 0,05 s; cortando 0,05 s, a batida k cai em k·0,46875 s, a mesma grade do timeline.js.
Edição da música (só filtro e ganho sobre a própria estação), pelos eventos "mus" do timeline:
  lp     passa-baixa indo de f0 a f1 entre t0 e t1 (abertura do gancho; fechamento no fim, que fica fechado até o fim);
  hp     passa-alta subindo de f0 a f1 entre t0 e t1 (subida antes da virada);
  lpHold passa-baixa parado em f entre t0 e t1 (música abafada na virada para os casos reprovados);
  gap    silêncio curto antes da batida de entrada (o "respiro" antes do drop);
  fade   ganho descendo até zero entre t0 e t1.
Fala da Mandy: a música abaixa ~6 dB (constante de 0,2 s) e volta depois da fala.
Uso: node render.js tl pt|en; python3 mix.py pt|en → audio/mix_<idioma>.wav (−14 LUFS, pico verdadeiro ≤ −1 dBTP)"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(D, '..', '..'))
sys.path.insert(0, os.path.join(D, '..', 'nexora-trio', 'common'))
import synth as sy
SR = 48000
LANG = sys.argv[1]
TL = json.load(open(os.path.join(D, f'tl_{LANG}.json'))); DUR = TL['dur']; E = TL['E']; BEAT = TL['beat']
N = int(round(DUR * SR)); tt = np.arange(N) / SR
TARGET = float(os.environ.get('LUFS', -14.0)); VOICE_DB = float(os.environ.get('VOZ', 2.5)); DUCK = float(os.environ.get('DUCK', 0.5))


def f32(p):
    return np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)


def load_mono(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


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


def ramp_gain(g, t0, t1, ramp=.006):
    """zera o ganho entre t0 e t1 com rampas curtas (sem estalo)"""
    a, b, r = int(t0 * SR), int(t1 * SR), int(ramp * SR)
    g[a:b] = 0
    g[max(0, a - r):a] *= np.linspace(1, 0, a - max(0, a - r))
    g[b:b + r] *= np.linspace(0, 1, len(g[b:b + r]))


# ---------------------------------------------------------------- música
mus = f32(os.path.join(D, 'audio', 'techno128.f32'))[int(.05 * SR):]
if len(mus) < N: raise SystemExit(f'música curta: {len(mus) / SR:.1f} s < {DUR} s (renderize de novo com mais segundos)')
m = mus[:N].copy(); MUS_RMS = float(np.sqrt(np.mean(m[:int(20 * SR)] ** 2)))
g = np.ones(N)
MUS = sorted([e for e in E if e['k'] == 'mus'], key=lambda e: e['t0'])
for e in MUS:
    a, b = int(e['t0'] * SR), min(N, int(e['t1'] * SR))
    if e['type'] == 'lp':
        m[a:b] = sweep(m, a, b, 'lowpass', e['f0'], e['f1'])[a:b]
        if e['f1'] < e['f0'] and b < N: m[b:] = sweep(m, b, N, 'lowpass', e['f1'], e['f1'])[b:]
    elif e['type'] == 'hp': m[a:b] = sweep(m, a, b, 'highpass', e['f0'], e['f1'])[a:b]
    elif e['type'] == 'lpHold': m[a:b] = sweep(m, a, b, 'lowpass', e['f'], e['f'])[a:b]
    elif e['type'] == 'gap': ramp_gain(g, e['t0'], e['t1'])
    elif e['type'] == 'fade': g[a:] *= np.clip(1 - (tt[a:] - e['t0']) / (e['t1'] - e['t0']), 0, 1) ** 1.4
m *= g[:, None]

# a música abaixa enquanto a Mandy fala
SAY = [e for e in E if e['k'] == 'say']
ev = []
for s in SAY: ev += [(s['t'] - .03, DUCK, .2), (s['t'] + s['d'] + .1, 1.0, .25)]
ev.sort(); gb = np.empty(N); v = 1.0; k = 0; cur = None; hop = 64
for i in range(0, N, hop):
    t = i / SR
    while k < len(ev) and ev[k][0] <= t: cur = ev[k]; k += 1
    if cur: v = cur[1] + (v - cur[1]) * np.exp(-(hop / SR) / cur[2])
    gb[i:i + hop] = v
m *= gb[:, None]

# ---------------------------------------------------------------- efeitos do site (volume relativo real)
s = np.zeros((N, 2)); SFX = [(e['t'], e['n']) for e in E if e['k'] == 'sfx']
for t, name in SFX:
    x = f32(os.path.join(D, 'audio', 'sfx', name + '.f32')); i0 = int(round(t * SR)); n = min(len(x), N - i0)
    if n > 0: s[i0:i0 + n] += x[:n]

# ---------------------------------------------------------------- voz (os mp3 do site)
vo = np.zeros(N); hp = butter(2, 80, btype='high', fs=SR, output='sos')
for e in SAY:
    x = sosfilt(hp, load_mono(os.path.join(ROOT, e['f'])))
    env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); on = env > env.max() * .1
    x *= MUS_RMS * 10 ** (VOICE_DB / 20) / np.sqrt(np.mean(x[on] ** 2))
    i0 = int(round(e['t'] * SR)); n = min(len(x), N - i0); vo[i0:i0 + n] += x[:n]

# ---------------------------------------------------------------- soma e loudness
L = m[:, 0] + s[:, 0] + vo; R = m[:, 1] + s[:, 1] + vo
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
for e in SAY:
    a, b = int(e['t'] * SR), int((e['t'] + e['d']) * SR)
    print(f"{e['t']:6.2f} {e['key']:8s} voz − música {db(vo[a:b]) - db(mm[a:b]):+.1f} dB")
