"""Where the iris of her nearer eye is in every frame of the eye close-up: the darkest round thing in the eye, followed from frame to frame, and
smoothed (r1 = one eye, r1b = the other). python3 iris.py r3 X Y R [FRAME:X,Y …] (guesses, 0..1 of the picture: the search never goes far from the line between them) → iris.json {shot: [[u, v, r], …]}"""
import json, os, sys
import cv2, numpy as np
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); key, X, Y, R = sys.argv[1], *map(float, sys.argv[2:5]); shot = key[:2]; F = sorted(os.listdir(f'{W}/tex/{shot}')); S = 1536; r = R * S; k = int(r * 1.5) * 2 + 1
yy, xx = np.mgrid[-(k // 2):k // 2 + 1, -(k // 2):k // 2 + 1] / r; d = np.hypot(xx, yy); T = np.where(d < 1, -1., np.where((d < 1.45) & (np.abs(yy) < .75), 1., 0)).astype(np.float32); T[d < 1] /= (d < 1).sum(); T[T > 0] /= (T > 0).sum(); P = []; x, y = X * S, Y * S; VMIN = float(os.environ.get('VMIN', .06))
GU = [(0, X, Y)] + [(int(a.split(':')[0]), *map(float, a.split(':')[1].split(','))) for a in sys.argv[5:]]; gx, gy = [np.interp(np.arange(len(F)), [g[0] for g in GU], [g[j] * S for g in GU]) for j in (1, 2)]
GUESS = len(GU) > 1; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); last = None
for i, f in enumerate(F):
    g = cv2.imread(f'{W}/tex/{shot}/{f}', 0)[:S, :S]; sm = cv2.resize(g, (S // 3, S // 3), interpolation=cv2.INTER_AREA)
    if GUESS: x, y = gx[i], gy[i]
    elif last is not None:                                                                                 # the head moves: the skin around the eye says how much, also with the lids down
        fl = dis.calc(last, sm, None); u, v_, h = int(x / 3), int(y / 3), int(4.5 * r / 3); q = fl[max(0, v_ - h // 2):v_ + h, max(0, u - h):u + h].reshape(-1, 2); x, y = np.array([x, y]) + 3 * np.median(q, 0)
    last = sm; l = g.astype(np.float32) / 255; w = int(r * (1.5 if GUESS else 2.4 if i == 0 else 1.0)) + k // 2; x0, y0 = int(x) - w, int(y) - w; c = cv2.filter2D(l[y0:y0 + 2 * w, x0:x0 + 2 * w], -1, T, borderType=cv2.BORDER_REPLICATE); m = k // 2; c = c[m:-m, m:-m]; _, v, _, (a, b) = cv2.minMaxLoc(c)
    (x, y) = (x0 + m + a, y0 + m + b) if v > VMIN else (x, y); P.append((x, y, v))                       # a closed lid: it goes where the face goes
P = np.array(P); q = np.exp(-.5 * (np.arange(-4, 5) / 1.6) ** 2); q /= q.sum(); s = lambda a: np.convolve(np.pad(a, 4, 'edge'), q, 'valid'); J = f'{D}/iris.json'; O = json.load(open(J)) if os.path.exists(J) else {}; op = np.clip((P[:, 2] - VMIN) / .015, 0, 1); op = np.array([op[max(0, i - 4):i + 5].min() for i in range(len(op))]); op = np.convolve(np.pad(op, 1, 'edge'), [.25, .5, .25], 'valid');       # gone before the lid is there
O[key] = [[round(a / S + .08 * R, 5), round(1 - b / S + .10 * R, 5), round(R * 1.07, 5), round(float(o), 3)] for a, b, o in zip(s(P[:, 0]), s(P[:, 1]), op)]; json.dump(O, open(J, 'w')); os.environ.get('DBG') and print([round(float(a), 2) for a in P[:, 2]]); print(len(P), 'x', P[:, 0].min(), P[:, 0].max(), 'y', P[:, 1].min(), P[:, 1].max(), 'score', P[:, 2].min().round(2), P[:, 2].mean().round(2))
