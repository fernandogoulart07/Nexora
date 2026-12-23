"""The photograph that develops in the tray, from the stills of stills.js: light and dark, what is red, where the figure stands (img/suspect.png);
and the three finds that hang on the line (img/find_*.jpg).   PAGE=stills.html node rec.js preview 0.5,1.5,2.5,3.5,4.5,5.5 16 && python3 photo.py"""
import os, numpy as np
from PIL import Image, ImageFilter
P = os.environ['NXV_WORK'] + '/prev/'; rd = lambda t: np.asarray(Image.open(P + t).convert('RGB')).astype(float) / 255
a = rd('00.50.jpg')[:, 528:1392]; k = rd('04.50.jpg')[:, 528:1392]; lum = a @ [.36, .5, .14]; d = a[..., 0] - a[..., 1:].max(-1); Y, X = np.mgrid[0:1080, 0:864]
red = np.maximum(np.clip((rd('05.50.jpg')[:, 528:1392].mean(-1) - .25) * 2.2, 0, 1), np.clip((d - .22) * 4, 0, 1) * (Y > 640) * (Y < 700))
fig = 1 - np.clip((k @ [.36, .5, .14] - .06) * 9, 0, 1); lum = np.clip((lum - .05) / .90, 0, 1); lum = lum * (1 - red) + red * (.16 + .42 * a[..., 0] * lum)
Image.fromarray((np.dstack([lum, red, fig]) * 255).astype(np.uint8)).save('img/suspect.png', optimize=True)
for t, n, x in (('01.50.jpg', 'glass', 528), ('02.50.jpg', 'glove', 520), ('03.50.jpg', 'hat', 556)): Image.open(P + t).crop((x, 0, x + 864, 1080)).save(f'img/find_{n}.jpg', quality=93)
