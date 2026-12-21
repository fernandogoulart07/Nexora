"""Som do vídeo "copie o CA" (out/scan-flow-video): música TECHNO do rádio do site renderizada a 120 BPM (render_station.js do
out/scan-video, cadeia do site: bus → passa-baixa 5,2 kHz → ganho .55 → master .85 → compressor) e só os efeitos do site no volume
real (render_sfx.js do out/scan-video). SEM voz (pedido do dono: "faça sem a voz dela, somente com legendas"). Nada sintetizado.
Os arquivos de som ficam em audio/ (fora do git): audio/techno120.f32 e audio/sfx/*.f32, copiados do out/scan-video/audio.
Grade: a 1ª nota da estação cai em 0,05 s; cortando 0,05 s, a batida k cai em 0,5·k s, a mesma grade do rec.js (BEAT = .5).
Edição da música (só filtro e ganho sobre a própria estação):
  vinheta: passa-baixa abrindo de 220 Hz a 16 kHz nos 4 primeiros tempos (as palavras do título entram nos tempos 2, 3 e 4);
  antes de cada cena (fila de tokens, fila de carteiras, sinais) e do cartão final: 1 tempo com passa-alta subindo (30 → 900 Hz)
  e volta cheia na batida;
  fim: passa-baixa descendo e silêncio junto com o preto.
Uso: python3 mix.py en|pt   → audio/mix_<idioma>.wav (−14 LUFS, pico verdadeiro ≤ −1 dBTP)"""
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
TARGET = float(os.environ.get('LUFS', -14.0)); VOICE_DB = float(os.environ.get('VOZ', 0.0))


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


# ---------------------------------------------------------------- música
src = os.path.join(D, 'audio', 'techno120.f32')  # node render_station.js TECHNO 90 audio/techno120.f32 87 (BPM=120)
mus = f32(src)[int(.05 * SR):]
if len(mus) < N: raise SystemExit(f'música curta: {len(mus) / SR:.1f} s < {DUR} s (renderize de novo com mais segundos)')
m = mus[:N].copy(); MUS_RMS = float(np.sqrt(np.mean(m[:int(20 * SR)] ** 2)))
m = sweep(m, 0, int(4 * BEAT * SR), 'lowpass', 220, 16000)
fin = next(e for e in E if e['k'] == 'final')
for t0 in [e['t0'] for e in E if e['k'] in ('section', 'sort', 'sig')] + [fin['t0']]:
    a, b = int((t0 - BEAT) * SR), int(t0 * SR)
    m[a:b] = sweep(m, a, b, 'highpass', 30, 900)[a:b]
# fim: filtro descendo e silêncio com o preto
blk = next(e for e in E if e['k'] == 'black'); a = int((blk['t0'] - BEAT) * SR)
m[a:] = sweep(m, a, N, 'lowpass', 16000, 250)[a:]
g = np.ones(N); j = int(blk['t0'] * SR); g[j:] = np.clip(1 - (tt[j:] - blk['t0']) / (DUR - blk['t0']), 0, 1) ** 1.4
m *= g[:, None]

# ganho do bus (1 = .55 do site): abaixa enquanto a Mandy fala, como o AudioParam (setTargetAtTime)
SAY = [e for e in E if e['k'] == 'say' and e.get('f')]   # só falas com áudio (aqui nenhuma: legendas)
ev = []
for s in SAY: ev += [(s['t'] - .02, .2 / .55, .25), (s['t'] + s['d'] + .12, 1.0, .25)]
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
for t, name in SFX:
    a, b = int(t * SR), int((t + .4) * SR)
    print(f"{name:6s} {t:6.2f}: efeito − música {db(s[a:b].mean(1)) - db(mm[a:b]):+.1f} dB")
