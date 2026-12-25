"""music + noises + her voice (recorded lines: "Good to see you again, detective.", "Follow the money.", "Names can be faked. Addresses can't.") → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB).   KIT=… NXV_WORK=… python3 mix.py"""
import glob, re
import os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); K = os.environ.get('KIT', D + '/../mandy-kit'); sys.path[:0] = [D, K]; LEN = 40.4; SR = 48000; N = int(LEN * SR); t = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
mu = sf.read(f'{W}/mus.wav')[0][:N]; fx = np.fromfile(f'{W}/fx.f32', np.float32).astype(np.float64).reshape(-1, 2)[:N]; fx = np.vstack([fx, np.zeros((N - len(fx), 2))])
r = np.random.default_rng(5); n = int(.7 * SR); q = np.arange(n) / SR; ir = r.standard_normal((n, 2)) * np.exp(-6.9 * q / .7)[:, None]; ir = bq(bq(ir, 'highpass', 200), 'lowpass', 4200); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
fx = np.tanh(fx * 5.0) / 1.05; fx = fx + .20 * wet(fx); mu *= db(-15 - rms(mu, 0, LEN)); fx *= db(-2.0)
vo = np.zeros(N); duck = np.zeros(N)
def say(h, p0, p1, at, g):                                                 # the recording, evened out, its s softened
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(K + f'/bordoes/en/{h[2:]}-*.mp3')[0] if h.startswith('bd') else f'{D}/../../assets/vo/en/{h}.bt1.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64); x = np.concatenate([np.zeros(SR), x])[int((1 + p0 - .015) * SR):int((1 + p1 + .06) * SR)].copy(); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-3 * k:] *= np.linspace(1, 0, 3 * k)
    x = bq(x, 'highpass', 85); x += .22 * bq(x, 'highpass', 3000); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; h_ = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); f = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); a = f(h_, 192); v = f(x - h_, 960); L = .36 * np.sqrt((v[v > v.max() * .15] ** 2).mean()); x -= h_ * (1 - np.clip(sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(a, 1e-9))), 0, 1))
    x *= db(g) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int(at * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1; print('voice', round(at, 2), round(at + len(x) / SR, 2))
from faces import VO                                                        # when she says it in her takes (faces.py): the scenes of v.js begin at 0 and at 23.6
h, _, shift, (p0, p1) = VO['again']; say(h, p0, p1, 0 + shift + p0 - .015, -11.5)
say('bd12', .02, .80, 3.2 + .12, -11.5)                                    # over the price, nobody in the picture
h, _, shift, (p0, p1) = VO['names']; say(h, p0, p1, 23.6 + shift + p0 - .015, -11.5)
g = np.clip(sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck), 0, 1.2)[:, None]; mu *= db(-7 * g); fx *= db(-6 * g); vs = np.stack([vo, vo], 1); x = mu + fx + vs + .10 * wet(vs); x = bq(x, 'highpass', 28); x *= np.clip((LEN - .02 - t) / .32, 0, 1)[:, None] ** 1.3; x *= .7 / np.abs(x).max(); pre, out = f'{W}/pre.wav', f'{W}/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('music/noises', ' '.join(f'{rms(mu, i / 2, i / 2 + .5):.0f}/{rms(fx, i / 2, i / 2 + .5):.0f}' for i in range(int(LEN * 2))))
