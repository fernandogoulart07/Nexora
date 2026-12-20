"""Folhas de contato das prévias (8 quadros por folha, 2 colunas, com o tempo escrito) para olhar com o Read.
Uso: python3 folha.py PASTA_DO_CURTA/prev   → PASTA_DO_CURTA/prev/folha_0.jpg, folha_1.jpg…"""
import glob, os, sys
from PIL import Image, ImageDraw
d = sys.argv[1]
fs = sorted(glob.glob(os.path.join(d, 'f_*.jpg')), key=lambda p: float(os.path.basename(p)[2:-4].replace('_', '.')))
for old in glob.glob(os.path.join(d, 'folha_*.jpg')): os.remove(old)
for n in range(0, len(fs), 8):
    ch = fs[n:n + 8]; W, H = 640, 360; rows = (len(ch) + 1) // 2
    sh = Image.new('RGB', (W * 2, H * rows))
    for i, f in enumerate(ch):
        im = Image.open(f).resize((W, H)); t = os.path.basename(f)[2:-4].replace('_', '.')
        ImageDraw.Draw(im).text((8, 8), t + ' s', fill=(255, 255, 0)); sh.paste(im, ((i % 2) * W, (i // 2) * H))
    out = os.path.join(d, f'folha_{n // 8}.jpg'); sh.save(out, quality=85); print(out)
