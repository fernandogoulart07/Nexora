"""The match lights her from below and her fringe throws no shadow there: the skin between her eyebrows came out as a bright patch with a torn edge. This follows that patch through the frames lit by the flame and puts the soft shadow of the fringe on it.
NXV_WORK=… python3 brow.py   ($NXV_WORK/clips/match, after `masters.sh unpack`; what was there is kept in clips/match-raw)"""
import glob, os, shutil, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
D = os.environ['NXV_WORK'] + '/clips/match'; RAW = D + '-raw'; X0, X1, Y0, Y1 = 660, 1120, 380, 700; Z = range(10, 110)
lum = lambda a: a[..., :3] @ np.float32([.3, .6, .1])
def find(i):        # the first long lit run of each column under the brim: the patch is where it begins highest
    l = lum(np.asarray(Image.open(f'{RAW}/{i:04d}.webp').convert('RGBA'), np.float32) / 255)[Y0:Y1, X0:X1]; top = np.percentile(l, 97)
    if top < .3: return None
    b = l > .5 * top; y = np.full(b.shape[1], 999)
    for x in range(b.shape[1]):
        n = 0
        for r in range(b.shape[0]):
            n = n + 1 if b[r, x] else 0
            if n == 45: y[x] = r - 44; break
    m = np.sort(y)[8]; g = np.where(y < m + 14)[0]; return (float(np.median(y[g])) + Y0, float(np.median(g)) + X0, len(g))
def shade(a):
    i, y, x, w = a; im = np.asarray(Image.open(f'{RAW}/{i:04d}.webp').convert('RGBA'), np.float32); yy, xx = np.mgrid[:im.shape[0], :im.shape[1]].astype(np.float32); d = np.maximum(0, yy - y + 4)
    im = im.copy(); im[..., :3] *= (1 - .72 * np.exp(-(d / 30) ** 2) * np.clip((yy - y + 26) / 12, 0, 1) * np.exp(-(np.abs(xx - x) / (w * 1.5 + 30)) ** 4))[..., None] ** np.float32([1, 1.45, 2.1]); Image.fromarray(im.round().astype(np.uint8), 'RGBA').save(f'{D}/{i:04d}.webp', quality=95, method=4)
if __name__ == '__main__':
    if not os.path.isdir(RAW): shutil.copytree(D, RAW)
    with ProcessPoolExecutor(4) as p:
        f = {i: q for i, q in zip(Z, p.map(find, Z)) if q}; k = sorted(f); v = np.array([f[i] for i in k]); s = np.array([sum(v[j] * (g := np.exp(-((k[j] - i) / 2.5) ** 2)) for j in range(len(k))) / sum(np.exp(-((k[j] - i) / 2.5) ** 2) for j in range(len(k))) for i in k])
        print(len(k), 'frames', k[0], k[-1], 'moved by the smoothing', np.abs(v - s).max(0).round(1)); print(s[::12].round(0).tolist()); list(p.map(shade, [(i, *map(float, q)) for i, q in zip(k, s)]))
