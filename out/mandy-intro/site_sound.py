"""The noises of the openings for the page → assets/noir/o-NAME.<hash>.mp3 (a click at the very start says where the file begins, whatever the decoder adds: scripts/band.js) and their loudness next to a piece of
the band, as in the films (mix.py).   KIT=… NXV_WORK=… python3 site_sound.py   (after: for n in go one two four land; node noises.js $n site)"""
import glob, hashlib, json, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); A = f'{D}/../../assets'; SR = 48000; db = lambda x: 10 ** (x / 20); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def piece(k): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(f'{A}/band/{k}.*.mp3')[0], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).astype(np.float64).reshape(-1, 2)
raw = np.mean([20 * np.log10(np.sqrt((piece(k)[int(.5 * SR):int(9 * SR)] ** 2).mean())) for k in ('i1', 'i2')])          # how loud a piece is as it is in its file
r = np.random.default_rng(5); q = np.arange(int(1.1 * SR)) / SR; ir = r.standard_normal((len(q), 2)) * np.exp(-6.9 * q / 1.1)[:, None]; ir = bq(bq(ir, 'highpass', 200), 'lowpass', 3600); ir /= np.sqrt((ir ** 2).sum(0)); out = {}
for n, pre, G in (('go', 0, -15), ('one', .35, -15), ('two', .35, -16), ('four', .35, -14), ('land', .35, -15)):
    x = np.fromfile(f'{W}/s-{n}.f32', np.float32).astype(np.float64).reshape(-1, 2); x = np.tanh(x * 4.0) / 1.05; x = x + .30 * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); x *= db(3.5) / db(G - raw)
    x = bq(x, 'highpass', 28); e = np.abs(x).max(1); last = np.nonzero(e > e.max() * .002)[0][-1]; x = x[:last + 4800]; x[-9600:] *= np.linspace(1, 0, 9600)[:, None]; k = .80 / np.abs(x).max(); p = np.vstack([np.zeros((9600, 2)), x * k]); p[:3] = .98      # .2 s: the click, silence, then the noises
    f = f'{W}/s-{n}.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', f], input=p.astype(np.float32).tobytes(), check=True); b = open(f, 'rb').read(); u = f'assets/noir/o-{n}.{hashlib.sha1(b).hexdigest()[:8]}.mp3'
    [os.remove(o) for o in glob.glob(f'{A}/noir/o-{n}.*.mp3')]; open(f'{D}/../../{u}', 'wb').write(b); out[n] = {'u': u, 'at': round(.2 + pre, 3), 'g': round(1 / k, 3), 's': round(len(x) / SR, 2)}; print(n, out[n], len(b) // 1024, 'KB')
json.dump(out, open(f'{W}/site-sound.json', 'w'))
