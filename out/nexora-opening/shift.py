"""shift.py DY EYEL EYER … : the face of a picture put where the lids of the kit expect it (eyes at y = 518 of src.png)"""
import os, sys, json, numpy as np
from PIL import Image
W = os.environ['NXV_WORK']; dy = int(sys.argv[1]); a = np.array(Image.open(W + '/raw_src.png')); b = np.zeros_like(a); b[:] = (0, 158, 0)
if dy > 0: b[dy:] = a[:-dy]
elif dy < 0: b[:dy] = a[-dy:]
else: b = a
Image.fromarray(b).save(W + '/src.png'); json.dump(dict(dy=dy), open(W + '/shift.json', 'w'))
