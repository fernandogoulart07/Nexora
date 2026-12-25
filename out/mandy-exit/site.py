"""The folder that shuts on the office when a visitor leaves (the owner took number 3) → the page: assets/noir/o-paper.*.webp, o-ink.*.webp, o-shut.*.mp3 and their names in data/mandy_open.json (x, s.shut).
KIT=… NXV_WORK=… node site.js && node noises.js folder site && python3 site.py   (the build of the site after it). The sound is made as the ones of the opening are (../mandy-intro/site_sound.py)."""
import glob, hashlib, json, os, subprocess
import numpy as np
from PIL import Image
from scipy.signal import butter, sosfilt, fftconvolve
W = os.environ['NXV_WORK']; R = os.path.realpath(os.path.dirname(os.path.abspath(__file__)) + '/../..'); SR = 48000; db = lambda x: 10 ** (x / 20); bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def keep(src, name, ext):
    b = open(src, 'rb').read(); u = f'assets/noir/{name}.{hashlib.sha1(b).hexdigest()[:8]}.{ext}'; [os.remove(o) for o in glob.glob(f'{R}/assets/noir/{name}.????????.{ext}')]; open(f'{R}/{u}', 'wb').write(b); print(u, len(b) // 1024, 'KB'); return u
Image.open(f'{W}/exit/paper.png').convert('RGB').resize((1200, 750), Image.LANCZOS).save(f'{W}/exit/paper.webp', quality=84, method=6)
a = Image.open(f'{W}/exit/ink.png').getchannel('A').resize((480, 133), Image.LANCZOS); m = Image.new('RGBA', a.size, (0, 0, 0, 0)); m.putalpha(a); m.save(f'{W}/exit/ink.webp', quality=50, alpha_quality=60, method=6)
def piece(k): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', glob.glob(f'{R}/assets/band/{k}.*.mp3')[0], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).astype(np.float64).reshape(-1, 2)
raw = np.mean([20 * np.log10(np.sqrt((piece(k)[int(.5 * SR):int(9 * SR)] ** 2).mean())) for k in ('i1', 'i2')])
r = np.random.default_rng(5); q = np.arange(int(.9 * SR)) / SR; ir = r.standard_normal((len(q), 2)) * np.exp(-6.9 * q / .9)[:, None]; ir = bq(bq(ir, 'highpass', 200), 'lowpass', 3600); ir /= np.sqrt((ir ** 2).sum(0))
x = np.fromfile(f'{W}/s-folder.f32', np.float32).astype(np.float64).reshape(-1, 2); x = np.tanh(x * 4.0) / 1.05; x = x + .30 * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); x *= db(3.5) / db(-15 - raw); x = bq(x, 'highpass', 28)
f = int(.05 * SR); x[int(1.2 * SR) - f:int(1.2 * SR)] *= np.linspace(1, 0, f)[:, None]; e = np.abs(x).max(1); last = np.nonzero(e > e.max() * .002)[0][-1]; x = x[:last + 4800]; x[-9600:] *= np.linspace(1, 0, 9600)[:, None]; k = .80 / np.abs(x).max(); p = np.vstack([np.zeros((9600, 2)), x * k]); p[:3] = .98
o = f'{W}/s-shut.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '96k', o], input=p.astype(np.float32).tobytes(), check=True)
J = f'{R}/data/mandy_open.json'; d = json.load(open(J)); d['x'] = {'paper': keep(f'{W}/exit/paper.webp', 'o-paper', 'webp'), 'ink': keep(f'{W}/exit/ink.webp', 'o-ink', 'webp')}; d['s']['shut'] = {'u': keep(o, 'o-shut', 'mp3'), 'at': .2, 'g': round(1 / k, 3), 's': round(len(x) / SR, 2), 'fall': 1.2}
json.dump(d, open(J, 'w'), separators=(',', ':')); print(d['x'], d['s']['shut'], 'peak on the page %.2f' % (.8 / k * .374), 'parts', [round(float(np.abs(x[int(a * SR):int(b * SR)]).max()), 2) for a, b in ((0, .19), (.19, .5), (1.2, 1.8))])
