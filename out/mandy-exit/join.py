"""The frames of an exit → the demonstration: the office, the exit at its real speed, the site; once more four times slower; once more at its real speed. The band of the page plays while the office is there, as on the site.
NXV_WORK=… python3 join.py hat → MANDY-FILES-Exit-1-The-Hat.mp4"""
import glob, io, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.signal import butter, sosfilt, fftconvolve
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); K = sys.argv[1]; SR = 48000; FPS = 60
OUT, PIECE, AT = {'hat': ('1-The-Hat', 'i2', 0), 'photo': ('2-The-Photograph', 'i1', 0), 'folder': ('3-The-Folder', 'i2', 12.6)}[K]
fr = sorted(glob.glob(f'{W}/exit/{K}/0*.jpg')); n = len(fr) - 1; lab = {k: Image.open(f'{W}/exit/{K}/lab-{k}.jpg').convert('RGB') for k in ('real', 'slow')}
seq, cues, bed, t = [], [], [], 0.0                                                       # (frame, label), when each exit begins, when the band plays
for slow, before, after in ((0, 1.1, 1.0), (1, .8, .7), (0, .8, 1.3)):
    a = len(seq); seq += [(0, slow)] * round(before * FPS); cues.append((len(seq) / FPS, slow)); step = 1 if slow else 4
    seq += [(i, slow) for i in range(0, n + 1, step)]; bed.append((a / FPS, cues[-1][0], slow)); seq += [(n, slow)] * round(after * FPS)
N = int(len(seq) / FPS * SR); mu = np.zeros((N, 2)); dec = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, 2)
p = dec(glob.glob(f'{D}/../../assets/band/{PIECE}.*.mp3')[0])[int((AT + .32) * SR):]; at = 0
for a, b, slow in bed:                                                                     # the band goes on where it had stopped
    i, j = int(a * SR), int((b + .10) * SR); x = p[at:at + j - i].copy(); f = int(.16 * SR); x[:480] *= np.linspace(0, 1, 480)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; mu[i:i + len(x)] += x; at += j - i
fx = np.fromfile(f'{W}/x-{K}.f32', np.float32).astype(np.float64).reshape(-1, 2); fx = np.tanh(fx * 4) / 1.05; q = np.arange(int(.9 * SR)) / SR; ir = np.random.default_rng(5).standard_normal((len(q), 2)) * np.exp(-6.9 * q / .9)[:, None]; ir = sosfilt(butter(2, [200, 3600], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
fx = np.vstack([fx, np.zeros((SR, 2))]); fx = fx + .3 * np.stack([fftconvolve(fx[:, c], ir[:, c])[:len(fx)] for c in (0, 1)], 1); s = np.arange(0, len(fx) - 1, .25); low = np.stack([np.interp(s, np.arange(len(fx)), fx[:, c]) for c in (0, 1)], 1)
nz = np.zeros((N, 2))
for c, slow in cues:
    x = low * .75 if slow else fx; i = int((c - .10 * (4 if slow else 1)) * SR); m = min(N - i, len(x)); nz[i:i + m] += x[:m]
mu *= .085 / np.sqrt((mu[np.abs(mu).max(1) > 1e-4] ** 2).mean()); nz *= .62 / np.abs(fx).max(); x = mu + nz; g = int(.25 * SR); x[-g:] *= np.linspace(1, 0, g)[:, None]; x *= .84 / max(.84, np.abs(x).max()) * (.72 if K == "photo" else 1); (x.astype(np.float32)).tofile(f'{W}/x-{K}-mix.f32')
print(K, f'{len(seq) / FPS:.2f} s, exits at', [round(c, 2) for c, _ in cues], f'peak {np.abs(x).max():.2f}, noises {np.abs(nz).max():.2f}')
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{W}/x-{K}-mix.f32', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '2', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', f'{D}/MANDY-FILES-Exit-{OUT}.mp4'], stdin=subprocess.PIPE)
last = None
for k in seq:
    if k != last: im = Image.open(fr[k[0]]).convert('RGB'); im.paste(lab['slow' if k[1] else 'real'], (1120, 40)); raw = im.tobytes(); last = k
    ff.stdin.write(raw)
ff.stdin.close(); sys.exit(ff.wait())
