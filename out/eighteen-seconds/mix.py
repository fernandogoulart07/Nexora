"""The sound of EIGHTEEN SECONDS: the band of score.py (one stem per player), Mandy's recorded lines (acting.VO) and the noises of fx.js.
The music starts behind a wall, opens at the title, stops like a tape at second 26 and lowers under her voice as on the site.
    NXV_WORK=… python3 mix.py → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB)"""
import os, subprocess, sys
import numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../nexora-trio/common']
import synth as sy
from acting import VO
W = os.environ['NXV_WORK']; SR = 48000; N = int(51.5 * SR); T = np.arange(N) / SR; rng = np.random.default_rng(18); db = lambda x: 10 ** (x / 20)
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
ramp = lambda *P: np.interp(T, [p[0] for p in P], [p[1] for p in P])
# part: loudness while it plays (dB), place (−1 left … 1 right), share of the room
BAND = {'bass': (-20.5, 0, .05), 'piano': (-24.5, -.35, .22), 'vibes': (-25, .45, .40), 'horn': (-21.5, .12, .30), 'sax': (-22, -.22, .30), 'pizz': (-24, .25, .30), 'trem': (-27, -.1, .45), 'str': (-26, 0, .5), 'brass': (-21, .28, .28),
        'bones': (-23, -.30, .25), 'timp': (-22, .1, .35), 'brush': (-28.5, .22, .14), 'jazz': (-24, .05, .16), 'orch': (-24, 0, .4)}


def room(sec, damp, seed):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for c in (0, 1):
        x = r.standard_normal(n); lo = bq(x, 'lowpass', damp); hi = x - lo; y = lo * np.exp(-6.9 * t / sec) + .5 * hi * np.exp(-6.9 * t / (sec * .38))
        for k in range(9): y[int((.007 + .055 * r.random()) * SR)] += 7 * r.choice([-1, 1]) * (1 - k / 12)
        out[:, c] = bq(y * np.minimum(1, t / .004), 'highpass', 170)
    return out / np.sqrt((out ** 2).sum(0))
def wet(x, ir): return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)


dry, send, clockwork = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)); lev = {}
for p, (L, pan, w) in BAND.items():
    sr, x = wavfile.read(f'{W}/stems/{p}.wav'); x = x.astype(np.float64)[:N]; x = np.pad(x, ((0, N - len(x)), (0, 0)))
    b = np.sqrt((bq(x, 'highpass', 60) ** 2).mean(1).reshape(-1, SR // 10).mean(1)); on = b[b > b.max() * .10]; x *= db(L) / np.sqrt((on ** 2).mean())
    if p == 'bass': x = x.mean(1, keepdims=True).repeat(2, 1); x = bq(x, 'highpass', 34); x = .62 * x + .38 * np.tanh(x * 7) / 5.2
    if p in ('horn', 'sax'): x = np.tanh(x * 2.2) / 2.0
    if p in ('brush', 'jazz'): x = bq(x, 'highpass', 38)
    a = (pan + 1) * np.pi / 4; x = x * np.array([np.cos(a), np.sin(a)]) * 1.41
    if p in ('timp', 'trem', 'orch'): q = (T >= 25.9)[:, None]; clockwork += x * q; send += x * w * q; x = x * ~q
    dry += x; send += x * w; lev[p] = round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)
# the tape runs out: from 25.45 the band slows down to a stop, and is not heard again until the sale
a, z = 25.45, 26.05; s = np.where(T < a, 1, np.where(T < z, np.maximum(0, 1 - (T - a) / (z - a)) ** 1.3, 1)); pos = np.cumsum(s) - 1; pos[T >= z] = np.arange(N)[T >= z]
tape = lambda x: np.stack([np.interp(pos, np.arange(N), x[:, c]) for c in (0, 1)], 1) * ramp((0, 1), (a, 1), (z - .12, .9), (z, 0), (29.86, 0), (29.875, 1), (50, 1))[:, None]
clockwork *= ramp((0, 1), (25.9, 1), (26.2, 1.9), (29.7, 2.3), (29.86, 1), (50, 1))[:, None]; R = room(1.35, 3600, 3); music = tape(dry) + clockwork + .85 * wet(tape(send) + clockwork * .5, R)
# behind the wall until the title: a radio in the next room, with the slow wobble of the record
wob = np.arange(N) + SR * (.0011 * np.sin(2 * np.pi * .55 * T) + .00012 * np.sin(2 * np.pi * 6.3 * T)) * ramp((0, 1), (3.6, 1), (4, 0), (50, 0)); old = np.stack([np.interp(wob, np.arange(N), music[:, c]) for c in (0, 1)], 1)
old = bq(bq(old.mean(1, keepdims=True).repeat(2, 1), 'lowpass', 1500), 'highpass', 110) * 1.5; k = ramp((0, 1), (.9, 1), (3.7, .35), (3.98, 0), (50, 0))[:, None]; music = old * np.sqrt(k) + music * np.sqrt(1 - k)
music *= ramp((0, .9), (3.8, .95), (3.94, .25), (3.985, 1), (25, 1), (29.6, 1), (29.85, .15), (29.88, 1), (50, 1))[:, None]
# her voice
vo = np.zeros(N); duck = np.zeros(N); spans = []
for n, (t0, off, K) in VO.items():
    x = np.fromfile(f'{W}/vo/{n}.f32', np.float32).astype(np.float64); d = K[-1][0] + .12; x = x[int(off * SR):int((off + d) * SR)]; f = int(.012 * SR); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f * 4:] *= np.linspace(1, 0, f * 4)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000) + .16 * bq(bq(x, 'lowpass', 260), 'highpass', 110); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38
    r = np.sqrt((x[e > e.max() * .15] ** 2).mean()); x *= db(-16.6 + (n == 'flag')) / r; i = int(t0 * SR); vo[i:i + len(x)] += x; spans.append((t0, t0 + d)); duck[max(0, i - int(.10 * SR)):i + len(x)] = 1.45 if n == 'flag' else 1
g = sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck); music *= db(-7.5 * np.clip(g, 0, 1.45))[:, None]
vs = np.stack([vo, vo], 1); vs += .10 * wet(vs, room(.7, 4200, 5))
rd = lambda n: np.fromfile(f'{W}/{n}.f32', np.float32).astype(np.float64).reshape(-1, 2)[:N]
fx = rd('fx'); fx = fx * 1.0 + .22 * wet(fx, R); air = rd('air') * 1.0
music = np.tanh(music * 1.25) / 1.18                                         # a little warmth of the tape
x = 1.12 * music + vs + fx + air; x *= ramp((0, 0), (.02, 1), (50.4, 1), (51.45, 0), (51.5, 0))[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max()
pre, out = W + '/pre.wav', W + '/mix.wav'; sy.SR = SR; sy._wr(pre, x[:, 0], x[:, 1]); G = -14 - sy._meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
r = lambda q, a, b: round(float(20 * np.log10(np.sqrt((q[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)), 1)
print(f'{I:.2f} LUFS, peak {TP:.2f} dB, gain {G:.1f}'); print('peaks', lev); print('voice over music and noises:', {n: (r(vs, *s), r(music, *s), r(fx + air, *s)) for n, s in zip(VO, spans)})
print('sec  music fx'); print(' '.join(f'{s}:{r(music, s, s + 1):.0f}/{r(fx + air, s, s + 1):.0f}' for s in range(50)))
sr, y = wavfile.read(out) if 0 else (SR, None); m = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-f', 'f32le', '-'], capture_output=True).stdout; y = np.frombuffer(m, np.float32).reshape(-1, 2)
F = np.abs(np.fft.rfft(y.mean(1)[4 * SR:46 * SR])) ** 2; fr = np.fft.rfftfreq(42 * SR, 1 / SR); B = [20, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000]; e = [F[(fr >= a) & (fr < b)].sum() for a, b in zip(B, B[1:])]; print('spectrum', {b: round(float(10 * np.log10(q / sum(e))), 1) for b, q in zip(B, e)}, 'stereo', round(float(np.corrcoef(y.T)[0, 1]), 2))
