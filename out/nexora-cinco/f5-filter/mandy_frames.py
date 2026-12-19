"""Quadros da Mandy para o filme (PNG RGBA recortados), a partir dos loops do site (data/mandy_loops.json).
Mesmo tratamento do out/nexora-mandy-film/mandy_extract.py (cor e borda do shader do site), mas com o qps de cada loop
(os loops novos da Fase M são de 30 qps e fecham sem emenda) e a variante escolhida (bust ou full).
Uso: python3 mandy_frames.py bust present thinking   → ../mandy/<pose>/NNN.png e ../mandy/meta.json
Os quadros não vão para o git (são gerados de novo a partir dos loops)."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, '..', '..', '..'))
OUT = os.path.join(D, '..', 'mandy')
loops = json.load(open(os.path.join(ROOT, 'data', 'mandy_loops.json')))['loops']
meta_p = os.path.join(OUT, 'meta.json')
meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
LOOK = [.97, 1.08, 1]  # mesmo "bust" do site

variant, poses = sys.argv[1], sys.argv[2:]
for pose in poses:
    e = loops[pose][variant]
    w, h = e['w'], e['h']
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, e['avc']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    frames = []
    while True:
        raw = p.stdout.read(w * h * 2 * 3)
        if len(raw) < w * h * 2 * 3:
            break
        f = np.frombuffer(raw, np.uint8).reshape(h * 2, w, 3).astype(np.float32) / 255
        c, a0 = f[:h], f[h:, :, 0]
        a = np.clip((a0 - .016) / .968, 0, 1)
        pad = np.pad(a, 1, mode='edge')
        nb = pad[1:-1, 2:] + pad[1:-1, :-2] + pad[2:, 1:-1] + pad[:-2, 1:-1]
        ae = np.clip(((2 * a + nb) / 6 - .14) / .8, 0, 1)
        s = np.minimum(c / np.maximum(a0, .004)[..., None], 1)
        s = s * LOOK[0]
        s = (s - .5) * LOOK[1] + .5
        lum = (s * [.2126, .7152, .0722]).sum(-1, keepdims=True)
        s = np.clip(lum + (s - lum) * LOOK[2], 0, 1)
        frames.append((s, ae))
    p.wait()
    A = np.max([fa for _, fa in frames], 0)
    ys, xs = np.where(A > .02)
    x0, x1 = max(0, xs.min() - 8), min(w, xs.max() + 9)
    y0, y1 = max(0, ys.min() - 8), min(h, ys.max() + 9)
    out = os.path.join(OUT, pose)
    os.makedirs(out, exist_ok=True)
    for n, (s, ae) in enumerate(frames):
        rgb = Image.fromarray((s[y0:y1, x0:x1] * 255).round().astype(np.uint8), 'RGB')
        rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
        al = Image.fromarray((ae[y0:y1, x0:x1] * 255).round().astype(np.uint8), 'L')
        al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
        rgb.putalpha(al)
        rgb.save(os.path.join(out, f'{n:03d}.png'), compress_level=1)
    meta[pose] = dict(n=len(frames), fps=loops[pose].get('fps', 24), crop=[int(x0), int(y0), int(x1), int(y1)], src=[w, h], variant=variant)
    print(pose, len(frames), 'quadros, recorte', meta[pose]['crop'])
json.dump(meta, open(meta_p, 'w'), indent=1)
