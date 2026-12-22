"""Frames for new detective animations (out/mandy-detetive-grok/): the noir poses on plain green, 1080 x 1080.
    python3 scripts/mandy_noir_pack.py"""
from pathlib import Path

import numpy as np
from PIL import Image

import mandy_noir as N

OUT = Path(__file__).resolve().parents[1] / 'out/mandy-detetive-grok'
NAMES = {4: '1_caso_fechado', 5: '2_prova', 7: '3_chapeu', 8: '4_pensando', 10: '5_apresentando'}
for pose, name in NAMES.items():
    im = Image.fromarray((N.noir(pose) * 255 + .5).astype(np.uint8), 'RGBA').crop((250, 40, 1030, N.PAD + 640)).resize((1080, 1038), Image.LANCZOS)
    bg = Image.new('RGB', (1080, 1080), (0, 190, 60))
    bg.paste(im, (0, 42), im)
    bg.save(OUT / f'{name}.png', optimize=True)
    print(name)
