"""music + noises → $NXV_WORK/mix.wav (−14 LUFS, true peak ≤ −1 dB).   NXV_WORK=… python3 mix.py"""
import os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../mandy-kit']; LEN = 40.0; SR = 48000; N = int(LEN * SR); t = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
mu = sf.read(f'{W}/music.wav')[0][:N]; fx = np.fromfile(f'{W}/fx.f32', np.float32).astype(np.float64).reshape(-1, 2)[:N]; fx = np.vstack([fx, np.zeros((N - len(fx), 2))])
r = np.random.default_rng(5); n = int(.7 * SR); q = np.arange(n) / SR; ir = r.standard_normal((n, 2)) * np.exp(-6.9 * q / .7)[:, None]; ir = bq(bq(ir, 'highpass', 200), 'lowpass', 4200); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
fx = np.tanh(fx * 5.0) / 1.05; fx = fx + .20 * wet(fx); mu *= db(-15 - rms(mu, 0, LEN)); fx *= db(-3.5)
x = mu + fx; x = bq(x, 'highpass', 28); x *= np.clip((LEN - .02 - t) / .45, 0, 1)[:, None] ** 1.3; x *= .7 / np.abs(x).max(); pre, out = f'{W}/pre.wav', f'{W}/mix.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}'); print('music/noises', ' '.join(f'{rms(mu, i / 2, i / 2 + .5):.0f}/{rms(fx, i / 2, i / 2 + .5):.0f}' for i in range(int(LEN * 2))))
