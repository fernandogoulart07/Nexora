"""Folha de prévias: python3 sheet.py saida.jpg f1.jpg f2.jpg ... (3 por linha, 640 px cada)"""
import sys
from PIL import Image, ImageDraw
out, fs = sys.argv[1], sys.argv[2:]
cols = 3 if len(fs) > 2 else len(fs); w = 640; h = 360
im = Image.new('RGB', (cols * w, ((len(fs) + cols - 1) // cols) * (h + 22)), (20, 20, 20))
d = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * (h + 22)
    im.paste(Image.open(f).resize((w, h)), (x, y + 22)); d.text((x + 6, y + 5), f.split('/')[-1], fill=(220, 220, 220))
im.save(out, quality=88)
