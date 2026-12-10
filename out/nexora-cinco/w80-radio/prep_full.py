"""Quadros da Mandy de corpo inteiro (loops `*-full` do site, alfa empilhado: cor em cima, alfa embaixo) → full/<pose>/NNN.webp
no tamanho em que a figura aparece na tela (1920×1080: 612 px de altura). Mesmo tratamento do shader do scripts/mandy_video.py:
alfa reescalado ((a−0,016)/0,968), cor sem pré-multiplicação e borda do alfa suavizada com os 4 vizinhos."""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(D, '..', '..', '..'))
H = int(sys.argv[1]) if len(sys.argv) > 1 else 612
M = json.load(open(os.path.join(R, 'data', 'mandy_loops.json')))['loops']
meta = {}
for pose in ('idle', 'point', 'wave', 'listening'):
    e = M[pose]['full']; src = os.path.join(R, e['avc']); w, h = e['w'], e['h']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 2 * h, w, 3).astype(np.float32) / 255
    out = os.path.join(D, 'full', pose); os.makedirs(out, exist_ok=True)
    W = round(H * w / h)
    for i, f in enumerate(fr):
        c, a0 = f[:h], f[h:, :, :, ][:, :, 0]
        A = lambda x: np.clip((x - .016) / .968, 0, 1)
        a = A(a0); p = np.pad(a, 1, mode='edge')
        n = p[1:-1, 2:] + p[1:-1, :-2] + p[2:, 1:-1] + p[:-2, 1:-1]
        ae = np.clip(((2 * a + n) / 6 - .14) / .8, 0, 1)
        s = np.minimum(c / np.maximum(a0, .004)[..., None], 1)
        im = Image.fromarray((np.dstack([s, ae]) * 255 + .5).astype(np.uint8), 'RGBA').resize((W, H), Image.LANCZOS)
        im.save(os.path.join(out, f'{i:03d}.webp'), quality=92, alpha_quality=100, method=4)
    meta[pose] = dict(n=len(fr), fps=M[pose]['fps'], w=W, h=H)
    print(pose, len(fr), 'quadros', W, 'x', H)
json.dump(meta, open(os.path.join(D, 'full', 'meta.json'), 'w'))
