"""The pieces of paper of opening 4: her own parts (shot.js open x 150 5 "light=1&part=…"), printed in a few flat inks and cut out by hand, each with its white edge.  NXV_WORK=… python3 paper.py → $NXV_WORK/paper/*.webp"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as edt
W = os.environ['NXV_WORK']; O = f'{W}/paper'; os.makedirs(O, exist_ok=True); h = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float) / 255; INK, CREAM, RED, BR, DR = map(h, ('#0e0908', '#f4e6c8', '#c9141f', '#d9a95c', '#5a0d13'))
ss = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); rng = np.random.default_rng(4)
def noise(sh, s): n = G(rng.standard_normal(sh), s); return n / n.std()
def piece(n, inks, blur=2.4, edge=9):
    a = np.array(Image.open(f'{W}/prev/open-{n}-150.webp').convert('RGBA')).astype(float) / 255; al = a[..., 3]
    if n == 'face': y, x = np.mgrid[0:al.shape[0], 0:al.shape[1]]; al = al * (y < 776 + 26 * np.sqrt(np.clip(1 - ((x - 903) / 132) ** 2, 0, 1)))      # the neck ends where the turtleneck begins
    rgb = a[..., :3]; m = G(al, 1.6) > .5; q = np.stack([G(rgb[..., i] * al, blur) / np.maximum(G(al, blur), .05) for i in range(3)], -1); l = q @ [.3, .59, .11]; red = (q[..., 0] > 2.6 * q[..., 1]) & (q[..., 0] > inks.get('rmin', .30)); c = np.zeros((*l.shape, 3))
    k = inks['steps']; c[:] = k[0][1]
    for t, col in k[1:]: w = ss(l + .010 * noise(l.shape, 3), t - .008, t + .008)[..., None]; c = c * (1 - w) + col * w                                    # flat inks, a soft hand on the knife
    if inks.get('red'): w = G(red.astype(float), 1.2)[..., None]; w = ss(w, .35, .65); c = c * (1 - w) + RED * w
    d = edt(~m); d = np.where(m, 0, d + 1.6 * noise(l.shape, 9) + .7 * noise(l.shape, 2.5) + .01); A = ss(edge - d, 0, 1.6); A = np.where(m, 1, A); w = ss(d, 1.2, 2.4)[..., None]; c = c * (1 - w) + (CREAM * (.97 + .02 * noise(l.shape, 2)[..., None])) * w
    c *= (1 + .018 * noise(l.shape, .8) + .02 * noise(l.shape, 14))[..., None]; Image.fromarray((np.dstack([c, A]).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{n}.webp', quality=92); print(n, m.sum(), [round(float(x), 3) for x in np.percentile(l[m], [5, 30, 50, 70, 95])])
piece('hat', dict(steps=[(0, INK), (.105, h('#3b2a20'))], red=1, rmin=.34)); piece('hair', dict(steps=[(0, INK), (.17, DR), (.33, h('#96141c'))]))
piece('face', dict(steps=[(0, INK), (.13, h('#6b2f1c')), (.24, h('#b9743f')), (.38, h('#e6bf80')), (.54, CREAM)], red=1, rmin=.36), blur=1.0); piece('coat', dict(steps=[(0, INK), (.060, h('#241713')), (.105, h('#4a3125'))]), blur=4.0); piece('hand', dict(steps=[(0, INK), (.12, h('#7d1a1c')), (.24, h('#b8553a')), (.36, BR)]))
