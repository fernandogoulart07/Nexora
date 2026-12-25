"""the band of the page (one of its own pieces, from its first beat) + the noises → $NXV_WORK/NAME.wav (−15 LUFS, true peak ≤ −1 dB).   NXV_WORK=… python3 mix.py one"""
import glob, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); K = sys.argv[1]; SR = 48000; B = 60 / 76; S0 = 2.6
LEN, PIECE, GAIN = {'one': (12.2, 'i1', -15), 'two': (13.6, 'i1', -16), 'three': (12.2, 'i1', -15), 'four': (12.2, 'i2', -14)}[K]
N = int(LEN * SR); t = np.arange(N) / SR; db = lambda x: 10 ** (x / 20); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sorted(glob.glob(f'{D}/../../assets/band/{PIECE}.*.mp3'))[0], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; p = np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)
on = int(np.argmax(np.abs(p).max(1) > 1e-3)); mu = np.zeros((N, 2)); a = int((S0 - .35) * SR); n = min(N - a, len(p)); mu[a:a + n] = p[:n]                         # a piece has .35 s before its first beat
fx = np.fromfile(f'{W}/{K}.f32', np.float32).astype(np.float64).reshape(-1, 2)[:N]; fx = np.vstack([fx, np.zeros((N - len(fx), 2))])
r = np.random.default_rng(5); q = np.arange(int(1.1 * SR)) / SR; ir = r.standard_normal((len(q), 2)) * np.exp(-6.9 * q / 1.1)[:, None]; ir = bq(bq(ir, 'highpass', 200), 'lowpass', 3600); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x: np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
fx = np.tanh(fx * 4.0) / 1.05; fx = fx + .30 * wet(fx); mu *= db(GAIN - rms(mu, S0, LEN)); fx *= db(3.5)
x = mu + fx; x = bq(x, 'highpass', 28); x *= np.clip((LEN - .02 - t) / .9, 0, 1)[:, None] ** 1.2; x *= .7 / np.abs(x).max(); pre, out = f'{W}/pre-{K}.wav', f'{W}/{K}.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -15 - meas(pre)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 15) < .15: break
    G += -15 - I
print(K, f'{I:.2f} LUFS, peak {P:.2f} dB, gain {G:.1f}, first sound of the piece {on / SR:.3f}'); print('music/noises', ' '.join(f'{rms(mu, i / 2, i / 2 + .5):.0f}/{rms(fx, i / 2, i / 2 + .5):.0f}' for i in range(int(LEN * 2))))
