"""Where her lids and her brows are in every frame, so that real lashes and real hairs can be planted on them (mandy.js, lashes): the points face.py found (raw/SHOT/*.npy), quieted a little.
Each curve goes from the nose to the temple: upper lid 13, lower lid 13, brow above 10, brow below 10; first the eye on the left of the picture. python3 lash.py [SHOT …] → lash.json {shot: [first frame, frames]} + lash.bin (uint16, u v)"""
import json, os, sys
import numpy as np
W = os.environ['NXV_WORK']; D = os.environ.get('SITE_OV') or os.path.dirname(os.path.abspath(__file__)); r = lambda a, b: list(range(a, b)) if a < b else list(range(a, b, -1)); IX = r(12, -1) + r(12, 24) + [0] + r(154, 144) + r(155, 165) + r(24, 37) + [24] + r(47, 35) + r(166, 176) + [165] + r(184, 175)
g = np.exp(-.5 * (np.arange(-3, 4) / 1.0) ** 2); g /= g.sum(); SHOTS = sys.argv[1:] or sorted(json.load(open(f'{D}/poses.json'))['q']); N = {k: len(v['f']) for k, v in json.load(open(f'{D}/poses.json'))['q'].items()}; J, out, at = {}, [], 0
for s in SHOTS:
    have = [f for f in range(N[s]) if os.path.exists(f'{W}/raw/{s}/{f:04d}.npy')]; P = np.stack([np.load(f'{W}/raw/{s}/{f:04d}.npy')[IX] for f in have]) / 1024; Q = np.stack([np.interp(np.arange(N[s]), have, P[:, i, j]) for i in range(len(IX)) for j in (0, 1)], 1); Q = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, 'edge'), g, 'valid'), 0, Q); Q[:, 1::2] = 1 - Q[:, 1::2]
    J[s] = [at, N[s]]; at += N[s]; out.append((Q.clip(0, 1) * 65535 + .5).astype('<u2'))
open(f'{D}/lash.bin', 'wb').write(np.concatenate(out).tobytes()); json.dump(J, open(f'{D}/lash.json', 'w')); print(J, len(IX), 'points')
