"""Quadros das danças da NEXORA FM para o curta (PNG RGBA, mesmo recorte para todas), a partir dos loops do site
(data/fm_loops.json, alfa empilhado: cor pré-multiplicada em cima, alfa embaixo, como o shader do radio_fm.js).
O qps de cada loop vira 30 × 120 / BPM do loop: a dança cai na grade de 120 BPM do curta (como o site, que acompanha o BPM
da estação). Grava ../mandy/fm_<loop>/NNN.png e as entradas fm_<loop> em ../mandy/meta.json (os quadros não vão para o git).
Uso: python3 fm_frames.py chill groove house robot aku metal"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, '..', '..', '..'))
OUT = os.path.join(D, '..', 'mandy')
L = json.load(open(os.path.join(ROOT, 'data', 'fm_loops.json')))['loops']
meta_p = os.path.join(OUT, 'meta.json')
meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
BPM = 120


def frames_of(name):
    e = L[name]; src = os.path.join(ROOT, e['avc'])
    w, h2 = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                              '-of', 'csv=p=0', src]).decode().strip().split(','))
    h = h2 // 2
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out = []
    while True:
        raw = p.stdout.read(w * h2 * 3)
        if len(raw) < w * h2 * 3: break
        f = np.frombuffer(raw, np.uint8).reshape(h2, w, 3).astype(np.float32) / 255
        c, a0 = f[:h], f[h:, :, 1]
        a = np.clip((a0 - .02) * 1.03, 0, 1)
        s = np.clip(c / np.maximum(a, .004)[..., None], 0, 1)
        out.append((s, a))
    p.wait()
    return out, w, h


names = sys.argv[1:]
data = {n: frames_of(n) for n in names}
A = np.max([fa for fr, _, _ in data.values() for _, fa in fr], 0)
ys, xs = np.where(A > .02)
w, h = next(iter(data.values()))[1:]
x0, x1 = max(0, xs.min() - 6), min(w, xs.max() + 7)
y0, y1 = max(0, ys.min() - 6), min(h, ys.max() + 7)
for n, (fr, _, _) in data.items():
    od = os.path.join(OUT, 'fm_' + n); os.makedirs(od, exist_ok=True)
    for i, (s, a) in enumerate(fr):
        rgb = Image.fromarray((s[y0:y1, x0:x1] * 255).round().astype(np.uint8), 'RGB').filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))
        al = Image.fromarray((a[y0:y1, x0:x1] * 255).round().astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.5))
        rgb.putalpha(al); rgb.save(os.path.join(od, f'{i:03d}.png'), compress_level=1)
    bpm = L[n].get('bpm', BPM); fps = 30.0 if L[n].get('free') else 30.0 * BPM / bpm
    meta['fm_' + n] = dict(n=len(fr), fps=round(fps, 3), crop=[int(x0), int(y0), int(x1), int(y1)], src=[w, h], variant='fm', bpm=bpm)
    print(n, len(fr), 'quadros,', round(fps, 2), 'qps, recorte', [int(x0), int(y0), int(x1), int(y1)])
json.dump(meta, open(meta_p, 'w'), indent=1)
