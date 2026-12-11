"""Recorta a Mandy do torso para cima (do alto da cabeça até a barra do moletom) com o mesmo tamanho de cabeça em todas as poses:
quadros do busto (out/nexora-cinco/mandy/<pose>/NNN.png) e poses paradas de corpo inteiro do site (assets/pN.*.webp) → img/<nome>.webp"""
import glob, os
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
OUT_H = 1010                                        # do alto da cabeça (y=70) até a borda de baixo do quadro (1080)
def top(a):                                         # 1ª linha com alfa
    return int(np.argmax((np.asarray(a)[..., 3] > 40).any(1)))
def crop(im, hem):                                  # hem = barra do moletom, medida a partir do alto da cabeça
    im = im.convert('RGBA'); t = top(im); box = im.crop((0, t, im.width, min(im.height, t + int(hem * 1.04))))
    s = OUT_H / box.height; return box.resize((round(box.width * s), OUT_H), Image.LANCZOS)
B = os.path.join(R, 'out', 'nexora-cinco', 'mandy')
for name, pose, n in (('idle', 'idle', 0), ('point', 'point', 70), ('wave', 'wave', 40), ('listen', 'listening', 60), ('idle2', 'idle', 90)):
    crop(Image.open(f'{B}/{pose}/{n:03d}.png'), 600).save(f'{D}/img/{name}.webp', quality=90, alpha_quality=95, method=5)
P = {'p1': 'wave_s', 'p2': 'present', 'p3': 'count', 'p4': 'point_s', 'p5': 'arms', 'p6': 'finger', 'p7': 'invite', 'p8': 'idle_s'}
for k, name in P.items():
    f = [x for x in glob.glob(f'{R}/assets/{k}.*.webp') if '-s.' not in x][0]
    crop(Image.open(f), 515).save(f'{D}/img/{name}.webp', quality=90, alpha_quality=95, method=5)
for f in sorted(glob.glob(f'{D}/img/*.webp')): print(os.path.basename(f), Image.open(f).size)
# centro da cabeça (média do alfa nos 16% de cima) para alinhar todas as poses no mesmo ponto do quadro
import json
meta = {}
for f in sorted(glob.glob(f'{D}/img/*.webp')):
    a = np.asarray(Image.open(f))[..., 3] > 60; h = a.shape[0]; top_ = a[:int(h * .16)]
    xs = np.nonzero(top_.any(0))[0]; cols = np.nonzero(top_)[1]
    meta[os.path.basename(f)[:-5]] = dict(w=a.shape[1], h=h, hx=round(float(cols.mean()), 1))
open(f'{D}/img/meta.js', 'w').write('window.META = ' + json.dumps(meta) + ';\n')
print(meta)
# imagens de referência para os geradores de vídeo (fundo preto): ../ref/mandy_referencia_torso.png e _corpo.png
os.makedirs(f'{D}/../ref', exist_ok=True)
im = Image.open(f'{D}/img/idle.webp'); bg = Image.new('RGBA', (1920, 1080), (0, 0, 0, 255))
bg.alpha_composite(im, ((1920 - im.width) // 2, 70)); bg.convert('RGB').save(f'{D}/../ref/mandy_referencia_torso.png')
f = [x for x in glob.glob(f'{R}/assets/p8.*.webp') if '-s.' not in x][0]
b = Image.open(f).convert('RGBA'); b = b.resize((round(b.width * 1000 / b.height), 1000), Image.LANCZOS)
bg = Image.new('RGBA', (1080, 1080), (0, 0, 0, 255)); bg.alpha_composite(b, ((1080 - b.width) // 2, 40)); bg.convert('RGB').save(f'{D}/../ref/mandy_referencia_corpo.png')
