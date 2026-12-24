# fase da dança: em que quadro o movimento "bate" (mínimo de velocidade), para cair no tempo da música → off em data/mandy.json
import json, os, numpy as np
from PIL import Image
from multiprocessing import Pool
W = os.environ.get('NXV_WORK', 'work'); M = json.load(open('data/mandy.json'))
def rd(a): return np.asarray(Image.open(f'{W}/m/{a[0]}/{a[1]:03d}.webp').convert('RGBA').resize((120, 148)), np.float32)
if __name__ == '__main__':
    with Pool(4) as p:
        for n in ('claps', 'party', 'pump', 'groove'):
            N = M[n]['n']; F = np.stack(p.map(rd, [(n, i) for i in range(N)])); v = np.abs(F - np.roll(F, 1, 0)).mean((1, 2, 3)); v = np.convolve(np.r_[v[-2:], v, v[:2]], np.ones(5) / 5, 'valid')
            per = N / 8; ph = np.arange(0, per, .5); s = [np.mean([v[int(round(q + k * per)) % N] for k in range(8)]) for q in ph]; M[n]['off'] = float(ph[int(np.argmin(s))]); print(n, N, 'off', M[n]['off'], 'min/max', round(min(s), 2), round(max(s), 2))
    json.dump(M, open('data/mandy.json', 'w'))
