"""Quadros RGBA da Mandy (loops originais do site, variante corpo inteiro, alfa empilhado), com o mesmo tratamento de cor e borda
do mandy_extract.py dos filmes anteriores. 'point' é espelhado (ela fica à direita e aponta para os dados à esquerda).
Uso: python3 mandy_frames.py point:flip idle"""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
REPO = '/home/user/Nexora'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mandy')
loops = json.load(open(os.path.join(REPO, 'data', 'mandy_loops.json')))['loops']
LOOK = [.97, 1.08, 1]
meta = {}
for arg in sys.argv[1:]:
    pose, _, fl = arg.partition(':'); e = loops[pose]['full']; w, h = e['w'], e['h']
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(REPO, e['avc']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    od = os.path.join(OUT, pose); os.makedirs(od, exist_ok=True); n = 0
    while True:
        raw = p.stdout.read(w * h * 2 * 3)
        if len(raw) < w * h * 2 * 3: break
        f = np.frombuffer(raw, np.uint8).reshape(h * 2, w, 3).astype(np.float32) / 255
        c, a0 = f[:h], f[h:, :, 0]
        a = np.clip((a0 - .016) / .968, 0, 1)
        pad = np.pad(a, 1, mode='edge'); nb = pad[1:-1, 2:] + pad[1:-1, :-2] + pad[2:, 1:-1] + pad[:-2, 1:-1]
        ae = np.clip(((2 * a + nb) / 6 - .14) / .8, 0, 1)
        s = np.minimum(c / np.maximum(a0, .004)[..., None], 1) * LOOK[0]
        s = (s - .5) * LOOK[1] + .5
        lum = (s * [.2126, .7152, .0722]).sum(-1, keepdims=True); s = np.clip(lum + (s - lum) * LOOK[2], 0, 1)
        rgb = Image.fromarray((s * 255).round().astype(np.uint8), 'RGB').filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))
        al = Image.fromarray((ae * 255).round().astype(np.uint8), 'L').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
        rgb.putalpha(al)
        if fl == 'flip': rgb = rgb.transpose(Image.FLIP_LEFT_RIGHT)
        rgb.save(os.path.join(od, f'{n:03d}.png'), compress_level=1); n += 1
    p.wait(); meta[pose] = dict(n=n, fps=24, w=w, h=h, flip=fl == 'flip')
    print(pose, n, 'quadros', w, h, fl)
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), indent=1)
