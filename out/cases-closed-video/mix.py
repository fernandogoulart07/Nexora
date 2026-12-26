"""music (two parts of the band of the site, assets/band: 76 to the minute, the first beat .35 s into each file) + noises + the folder of the site that shuts,
twice + her voice (two of her lines, as recorded and kept in the kit: bordoes/en) → $NXV_WORK/mix_<f>.wav (−14 LUFS, true peak ≤ −1 dB).   F=a|b KIT=… NXV_WORK=… python3 mix.py"""
import glob, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); K = os.environ.get('KIT', D + '/../mandy-kit'); sys.path[:0] = [K]; B = 60 / 76; BAR = 4 * B; LEN = 10.25 * BAR; FILM = os.environ.get('F', 'a'); SR = 48000; N = int(LEN * SR); t = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
dec = lambda p, ss=0: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, 2); P = [dec(sorted(glob.glob(D + f'/../../assets/band/{n}.*.mp3'))[0], .35) for n in ({'a': ('a1', 'a2'), 'b': ('a3', 'a1')}[FILM])]; n8 = int(8 * BAR * SR); mu = np.vstack([P[0][:n8], P[1][:N - n8]]); mu = np.vstack([mu, np.zeros((N - len(mu), 2))]); fx = np.fromfile(f'{W}/fx_{FILM}.f32', np.float32).astype(np.float64).reshape(-1, 2)[:N]; fx = np.vstack([fx, np.zeros((N - len(fx), 2))])
r = np.random.default_rng(5); n = int(.7 * SR); q = np.arange(n) / SR; ir = r.standard_normal((n, 2)) * np.exp(-6.9 * q / .7)[:, None]; ir = bq(bq(ir, 'highpass', 200), 'lowpass', 4200); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
fx = np.tanh(fx * 5.0) / 1.05; fx = fx + .20 * wet(fx); mu *= db(-15 - rms(mu, 0, LEN)); fx *= db(-2.0); sh = dec(glob.glob(D + '/../../assets/noir/o-shut.*.mp3')[0]); 
for q in (7, 8): i = int((q * BAR - .02) * SR); fx[i:i + len(sh)] += sh[:N - i] * db(-9)
#      # the folder of the site, as the page plays it
vo = np.zeros(N); duck = np.zeros(N)
def say(h, at, g):                                                 # the recording, evened out, its s softened
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{K}/bordoes/en/{h}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).copy(); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-3 * k:] *= np.linspace(1, 0, 3 * k)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; h_ = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); f = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); a = f(h_, 192); v = f(x - h_, 960); L = .36 * np.sqrt((v[v > v.max() * .15] ** 2).mean()); x -= h_ * (1 - np.clip(sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(a, 1e-9))), 0, 1))
    x *= db(g) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int(at * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; print('voice', round(at, 2), round(at + len(x) / SR, 2))
if FILM == 'a': say('03-Heres-what-I-found', .38, -12.0); say('12-Follow-the-money', BAR + 2.75 * B, -12.0)
else: say('13-Back-already', BAR + .30, -12.0); say('02-Red-flag-the-dev-sold', 2 * BAR + .20, -12.0)
g = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.2)[:, None]; mu *= db(-7 * g); fx *= db(-6 * g); vs = np.stack([vo, vo], 1); x = mu + fx + vs + .10 * wet(vs); x = bq(x, 'highpass', 28); x *= np.clip((LEN - .02 - t) / .32, 0, 1)[:, None] ** 1.3; x *= .7 / np.abs(x).max(); pre, out = f'{W}/pre_{FILM}.wav', f'{W}/mix_{FILM}.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('music/noises', ' '.join(f'{rms(mu, i / 2, i / 2 + .5):.0f}/{rms(fx, i / 2, i / 2 + .5):.0f}' for i in range(int(LEN * 2))))
