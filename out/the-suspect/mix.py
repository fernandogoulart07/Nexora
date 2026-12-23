"""The sound of THE SUSPECT: the band of score.py (one stem per player), Mandy's recorded lines (acting.VO and OFF) and the noises of fx.js. The
music gives way to her voice as on the site, and is silent when she says "Oh." in her head.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB)"""
import os, subprocess, sys
import numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../nexora-trio/common']
import synth as sy
from acting import VO, OFF
VO = {**VO, **OFF}
W = os.environ['NXV_WORK']; SR = 48000; N = int(74 * SR); T = np.arange(N) / SR; rng = np.random.default_rng(42); db = lambda x: 10 ** (x / 20)
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
ramp = lambda *P: np.interp(T, [p[0] for p in P], [p[1] for p in P])
# part: loudness while it plays (dB), share of the room (the places on the stage are in score.py)
BAND = {'bass': (-20.0, .05), 'piano': (-23.0, .24), 'vibes': (-25.5, .40), 'bowed': (-28, .5), 'trumpet': (-21.5, .30), 'open': (-22.5, .30), 'bone': (-22, .28), 'tuba': (-25, .25), 'stab': (-24, .3), 'ctrem': (-27, .42), 'vtrem': (-29, .5),
        'cello': (-25, .5), 'violin': (-23.5, .5), 'viola': (-26, .5), 'pizz': (-23.5, .32), 'cpizz': (-22.5, .30), 'glock': (-28, .45), 'horn': (-25, .34), 'violin2': (-26, .5), 'glass': (-26.5, .55), 'bandoneon': (-19.0, .26), 'bandoneonl': (-24.0, .22), 'drums': (-23, .18), 'brush': (-29, .16), 'orch': (-20.5, .40)}


def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for c in (0, 1):
        x = r.standard_normal(n); lo = bq(x, 'lowpass', damp); hi = x - lo; y = lo * np.exp(-6.9 * t / sec) + .5 * hi * np.exp(-6.9 * t / (sec * .38))
        for k in range(9): y[int((.007 + .055 * r.random()) * SR)] += 7 * r.choice([-1, 1]) * (1 - k / 12)
        out[:, c] = bq(y * np.minimum(1, t / .004), 'highpass', 170)
    return out / np.sqrt((out ** 2).sum(0))
def wet(x, ir): return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)


dry, send = np.zeros((N, 2)), np.zeros((N, 2)); lev = {}
for p, (L, w) in BAND.items():
    sr, x = wavfile.read(f'{W}/stems/{p}.wav'); x = x.astype(np.float64)[:N]
    b = np.sqrt((bq(x, 'highpass', 60) ** 2).mean(1).reshape(-1, SR // 10).mean(1)); on = b[b > b.max() * .10]; x *= db(L) / np.sqrt((on ** 2).mean())
    if p == 'bass': x = bq(x, 'highpass', 32); x = .62 * x + .38 * np.tanh(x * 7) / 5.2
    if p in ('trumpet', 'open', 'bone'): x = np.tanh(x * 2.0) / 1.85
    if p in ('piano', 'cello', 'ctrem'): x = bq(x, 'highpass', 48)
    dry += x; send += x * w; lev[p] = round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)
R = room(1.45, 3600, 3); Hl = room(2.9, 4200, 9)                             # her office, and the hall of mirrors
hall = ramp((0, .8), (3.9, .8), (4.1, .35), (7.9, .35), (8, .6), (15.9, .6), (16, .7), (19.9, .7), (20, .35), (29.9, .35), (30, .6), (34.9, .9), (35.0, .3), (45.9, .3), (46, .9), (49.9, .9), (50, .8), (53.9, .8), (54.2, .45), (59.9, .45), (60, .8), (63.9, .7), (64.1, .3), (66.9, .3), (67.5, .55), (74, .55))[:, None]
hush = ramp((0, 1), (15.85, 1), (15.97, .15), (16.0, 1), (34.93, 1), (35.0, .10), (35.10, .55), (36, 1), (74, 1)); music = dry + (.75 * wet(send, R) + .62 * wet(send, Hl) * hall) * hush[:, None]
# her voice
vo = np.zeros(N); duck = np.zeros(N); spans = []
for n, (h, _, shift, (p0, p1)) in VO.items():
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/../../assets/vo/en/{h}.bt1.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64); p1 += .06; t0, d = shift + p0 - .015, p1 - p0 + .015
    x = np.concatenate([np.zeros(SR), x])[int((1 + p0 - .015) * SR):int((1 + p1) * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38
    r = np.sqrt((x[e > e.max() * .15] ** 2).mean()); x *= db(-16.4) / r; i = int(t0 * SR); vo[i:i + len(x)] += x; spans.append((t0, t0 + d)); duck[max(0, i - int(.10 * SR)):i + len(x)] = {'check': 1.0, 'like': 1.0, 'yes': .7, 'mandy': 1.0, 'never': 1.0, 'burned': 2.3, 'verdict': 1.5}[n]
g = sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck); music *= db(-6.5 * np.clip(g, 0, 2.4))[:, None]
vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, room(.7, 4200, 5))
rd = lambda n: np.fromfile(f'{W}/{n}.f32', np.float32).astype(np.float64).reshape(-1, 2)[:N]
fx = rd('fx'); fx = fx * 2.3 + .30 * wet(fx, R); air = rd('air') * 1.0
music = np.tanh(music * 1.25) / 1.18                                         # a little warmth of the tape
x = 1.12 * music + vs + fx + air; x *= ramp((0, 0), (.02, 1), (73.2, 1), (73.95, 0), (74, 0))[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max()
pre, out = W + '/pre.wav', W + '/mix.wav'; sy.SR = SR; sy._wr(pre, x[:, 0], x[:, 1]); G = -14 - sy._meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
r = lambda q, a, b: round(float(20 * np.log10(np.sqrt((q[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)), 1)
print(f'{I:.2f} LUFS, peak {TP:.2f} dB, gain {G:.1f}'); print('peaks', lev); print('voice over music and noises:', {n: (r(vs, *s), r(music, *s), r(fx + air, *s)) for n, s in zip(VO, spans)})
print('sec  music fx'); print(' '.join(f'{s}:{r(music, s, s + 1):.0f}/{r(fx + air, s, s + 1):.0f}' for s in range(74)))
sr, y = wavfile.read(out) if 0 else (SR, None); m = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'f32le', '-'], capture_output=True).stdout; y = np.frombuffer(m, np.float32).reshape(-1, 2)
F = np.abs(np.fft.rfft(y.mean(1)[4 * SR:72 * SR])) ** 2; fr = np.fft.rfftfreq(68 * SR, 1 / SR); B = [20, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000]; e = [F[(fr >= a) & (fr < b)].sum() for a, b in zip(B, B[1:])]; print('spectrum', {b: round(float(10 * np.log10(q / sum(e))), 1) for b, q in zip(B, e)}, 'stereo', round(float(np.corrcoef(y.T)[0, 1]), 2))
