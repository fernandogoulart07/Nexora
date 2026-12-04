"""Extrai os quadros da Mandy (vídeo de alfa empilhado do site) como PNG RGBA, com o mesmo tratamento do shader do site.
Uso: python3 mandy_frames.py POSE [kind=full] [saida]"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
pose = sys.argv[1]; kind = sys.argv[2] if len(sys.argv) > 2 else 'full'
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mandy', f'{pose}-{kind}')
os.makedirs(out, exist_ok=True)
e = json.load(open(os.path.join(ROOT, 'data', 'mandy_loops.json')))['loops'][pose][kind]
w, h = e['w'], e['h']
LOOK = {'full': [.98, 1.1, .95], 'bust': [.97, 1.08, 1]}[kind]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, e['avc']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     stdout=subprocess.PIPE)
n = 0
while True:
    raw = p.stdout.read(w * h * 2 * 3)
    if len(raw) < w * h * 2 * 3:
        break
    f = np.frombuffer(raw, np.uint8).reshape(h * 2, w, 3).astype(np.float32) / 255
    c, a0 = f[:h], f[h:, :, 0]
    A = lambda q: np.clip((q - .016) / .968, 0, 1)
    a = A(a0)
    pad = np.pad(a, 1, mode='edge')
    nb = pad[1:-1, 2:] + pad[1:-1, :-2] + pad[2:, 1:-1] + pad[:-2, 1:-1]
    ae = np.clip(((2 * a + nb) / 6 - .14) / .8, 0, 1)
    s = np.minimum(c / np.maximum(a0, .004)[..., None], 1)
    s = s * LOOK[0]
    s = (s - .5) * LOOK[1] + .5
    lum = (s * [.2126, .7152, .0722]).sum(-1, keepdims=True)
    s = np.clip(lum + (s - lum) * LOOK[2], 0, 1)
    rgba = np.dstack([s, ae]) * 255
    Image.fromarray(rgba.round().astype(np.uint8), 'RGBA').save(os.path.join(out, f'{n:03d}.png'), compress_level=1)
    n += 1
p.wait()
print(pose, kind, n, 'quadros ->', out)
