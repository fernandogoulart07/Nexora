"""Where the iris of her nearer eye is in every frame of the eye close-up: the darkest round thing in the eye, followed from frame to frame, and
smoothed. python3 iris.py m3 X Y R (first guess, 0..1 of the picture) → iris.json {shot: [[u, v, r], …]}"""
import json, os, sys
import cv2, numpy as np
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); shot, X, Y, R = sys.argv[1], *map(float, sys.argv[2:5]); F = sorted(os.listdir(f'{W}/tex/{shot}')); S = 1536; r = R * S; k = int(r * 1.5) * 2 + 1
yy, xx = np.mgrid[-(k // 2):k // 2 + 1, -(k // 2):k // 2 + 1] / r; d = np.hypot(xx, yy); T = np.where(d < 1, -1., np.where((d < 1.45) & (np.abs(yy) < .75), 1., 0)).astype(np.float32); T[d < 1] /= (d < 1).sum(); T[T > 0] /= (T > 0).sum(); P = []; x, y = X * S, Y * S
for i, f in enumerate(F):
    l = cv2.imread(f'{W}/tex/{shot}/{f}', 0)[:S, :S].astype(np.float32) / 255; w = int(r * (2.4 if i == 0 else .9)) + k // 2; x0, y0 = int(x) - w, int(y) - w; c = cv2.filter2D(l[y0:y0 + 2 * w, x0:x0 + 2 * w], -1, T, borderType=cv2.BORDER_REPLICATE); m = k // 2; c = c[m:-m, m:-m]; _, v, _, (a, b) = cv2.minMaxLoc(c); a, b, v = (lambda _, v2, __, p: (p[0], p[1], v2))(*cv2.minMaxLoc(c))
    x, y = x0 + m + a, y0 + m + b; P.append((x, y, v))
P = np.array(P); q = np.exp(-.5 * (np.arange(-4, 5) / 1.6) ** 2); q /= q.sum(); s = lambda a: np.convolve(np.pad(a, 4, 'edge'), q, 'valid'); J = f'{D}/iris.json'; O = json.load(open(J)) if os.path.exists(J) else {}; O[shot] = [[round(a / S, 5), round(1 - b / S, 5), round(R, 5)] for a, b in zip(s(P[:, 0]), s(P[:, 1]))]; json.dump(O, open(J, 'w')); print(len(P), 'x', P[:, 0].min(), P[:, 0].max(), 'y', P[:, 1].min(), P[:, 1].max(), 'score', P[:, 2].min().round(2), P[:, 2].mean().round(2))
