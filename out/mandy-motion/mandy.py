"""Quadros da Mandy com contorno branco de adesivo, prontos para o canvas: work/m/<nome>/NNN.webp. Uso: python3 mandy.py"""
import glob, json, os, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
R = os.path.abspath('../..'); W = os.environ.get('NXV_WORK', 'work')
FM = ['claps', 'party', 'pump', 'groove']; FULL = ['invite', 'wave', 'point', 'thinking', 'finger_up', 'present', 'count']
def src(n):
    if n in FM: return glob.glob(f'{R}/assets/fm/{n}.*.avc.mp4')[0], 576, 720, 1.6, (1.0, 1.06, 1.0)
    e = json.load(open(f'{R}/data/mandy_loops.json'))['loops'][n]['full']; return f"{R}/{e['avc']}", e['w'], e['h'], 1.15, (1.0, 1.1, .98)
def one(a):
    n, i, raw, w, h, z, L = a
    f = np.frombuffer(raw, np.uint8).reshape(h * 2, w, 3).astype(np.float32) / 255; c, a0 = f[:h], f[h:, :, 0]
    al = np.clip((np.clip((a0 - .016) / .968, 0, 1) - .12) / .82, 0, 1); s = np.minimum(c / np.maximum(a0, .004)[..., None], 1)
    s = np.clip((s * L[0] - .5) * L[1] + .5, 0, 1)
    P = 16; W2, H2 = round(w * z), round(h * z)
    rgb = Image.fromarray((s * al[..., None] * 255).round().astype(np.uint8)).resize((W2, H2), Image.LANCZOS)
    A = Image.fromarray((al * 255).round().astype(np.uint8)).resize((W2, H2), Image.LANCZOS)
    rgb = rgb.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    Ap = np.zeros((H2 + P * 2, W2 + P * 2), np.float32); Ap[P:-P, P:-P] = np.asarray(A, np.float32) / 255
    Cp = np.zeros((*Ap.shape, 3), np.float32); Cp[P:-P, P:-P] = np.asarray(rgb, np.float32) / 255
    # dilatação redonda por desfoque + corte: contorno liso de ~8 px
    o = np.asarray(Image.fromarray((Ap * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255
    o = np.clip((o - .42) / .2, 0, 1); o = np.maximum(o, Ap)
    out = Cp + (1 - Ap)[..., None] * o[..., None]; rgba = np.dstack([np.clip(out / np.maximum(o, 1e-3)[..., None], 0, 1), o])
    Image.fromarray((rgba * 255).round().astype(np.uint8), 'RGBA').save(f'{W}/m/{n}/{i:03d}.webp', quality=92, method=2)
if __name__ == '__main__':
    J, meta = [], json.load(open('data/mandy.json')) if os.path.exists('data/mandy.json') else {}
    for n in FM + FULL:
        if n in meta and glob.glob(f'{W}/m/{n}/*.webp'): continue
        os.makedirs(f'{W}/m/{n}', exist_ok=True); p, w, h, z, L = src(n)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; k = w * h * 6
        J += [(n, i, raw[i * k:(i + 1) * k], w, h, z, L) for i in range(len(raw) // k)]; meta[n] = {'n': len(raw) // k, 'w': round(w * z) + 32, 'h': round(h * z) + 32}
    with Pool(4) as q: q.map(one, J, 8)
    json.dump(meta, open('data/mandy.json', 'w')); print(meta)
