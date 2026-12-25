"""Mandy's eyeballs. LivePortrait turns her eyes six degrees at most, and turns them with the head: when the head moved, she looked away. Here each iris
is taken off the still and laid back where the ball of the eye would carry it (20 px of iris on a ball of 41), with the white behind it, the shadow of
the lid over it and the light of the window, which slides half as far. So she can look aside, or keep her eyes on somebody while her head turns."""
import cv2, numpy as np
from lids import EYE, P, sm
IR = {'l': (596.7, 524., 20.2, (598., 518.)), 'r': (808.6, 518.6, 20., (805., 512.))}; B = 41.          # centre and radius of the iris in the 1440 px still, where the light is
_m = {}


def parts(im, e):
    """what the eye is made of: curves of the lids, white without the iris, iris without the light, the light"""
    if e in _m: return _m[e]
    cx, cy, R, hl = IR[e]; T = np.array(EYE[e], float); x0, x1, y0, y1 = int(T[0, 0]) - 4, int(T[-1, 0]) + 5, 488, 562; Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); C = im[y0:y1, x0:x1].astype(np.float32)
    q = np.clip(np.arange(x0, x1), T[0, 0], T[-1, 0]); U, L = [P(T[:, 0], T[:, i])(q).astype(np.float32)[None] for i in (1, 2)]; r = np.hypot(X - cx, Y - cy); lum = C.mean(-1)
    # the white: what is seen of it, spread under the iris; darker near the upper lid
    ok = ((r > R + 3.2) & (r < R + 20) & (Y > U + 5) & (Y < L - 1.5) & (lum > .40)).astype(np.float32); w = C.copy(); k = ok.copy(); num, den = C * ok[..., None], ok
    for s in (3, 6, 12, 24):
        a, b = cv2.GaussianBlur(num, (0, 0), s), cv2.GaussianBlur(den, (0, 0), s); f = np.clip(b * 12, 0, 1) * (1 - np.clip(k, 0, 1)); w = np.where(ok[..., None] > 0, C, w * (1 - f[..., None]) + a / (b[..., None] + 1e-5) * f[..., None]) if s > 3 else np.where(ok[..., None] > 0, C, a / (b[..., None] + 1e-5)); k = np.maximum(k, f)
    w = cv2.GaussianBlur(w, (0, 0), 3.0) * (1 - .60 * np.exp(-np.maximum(0, Y - U - 4) / 4.5))[..., None]
    # the iris in rings: the lower half is seen, the upper one is its mirror; the light is taken off
    n = 96; th = np.linspace(0, 2 * np.pi, 180, endpoint=False); rr = np.linspace(0, R + 3, n); px = lambda t: cv2.remap(C, (cx - x0 + np.outer(np.cos(t), rr)).astype(np.float32), (cy - y0 + np.outer(np.sin(t), rr)).astype(np.float32), cv2.INTER_CUBIC)
    A = px(th); low = A[(np.sin(th) > .15)]; med = np.median(low, 0); med = cv2.GaussianBlur(med[None], (0, 0), sigmaX=1.5, sigmaY=.1)[0]; D = A.copy(); up = np.sin(th) < .30; D[up] = A[(-np.arange(180)[up]) % 180]; hot = np.clip((D.mean(-1) - med.mean(-1)[None] - .03) / .06, 0, 1)[..., None]; D = D * (1 - hot) + med[None] * hot; D = np.clip(.65 * D + .35 * med[None], 0, 1)
    g = np.clip(C.mean(-1) - .30, 0, 1) * (np.hypot((X - hl[0]) / 1.25, Y - hl[1]) < 7.5) * (r < R - 2); g = cv2.GaussianBlur(np.clip(g * 1.5, 0, 1).astype(np.float32), (0, 0), .7)
    M = sm(Y, U + 2.2, U + 6.2) * (1 - sm(Y, L - 2.2, L + .2)); _m[e] = (x0, x1, y0, y1, X, Y, U, L, w, D, g, M, r); return _m[e]


def ball(im, e, ax, ay):
    """ax: degrees to the right of the picture · ay: degrees up"""
    if abs(ax) < .05 and abs(ay) < .05: return im
    x0, x1, y0, y1, X, Y, U, L, w, D, g, M, r = parts(im, e); cx, cy, R, _ = IR[e]; a, b = np.radians(ax), np.radians(ay); dx, dy = B * np.sin(a) * np.cos(b), -B * np.sin(b); o = im[y0:y1, x0:x1].astype(np.float32).copy()
    old = (1 - sm(r, R + 1.5, R + 4.0)) * M; o = o * (1 - old[..., None]) + w * old[..., None]                       # the white where the iris was
    u, v = (X - cx - dx) / np.cos(a), (Y - cy - dy) / np.cos(b); q = np.hypot(u, v); t = np.arctan2(v, u) % (2 * np.pi); I = cv2.remap(np.concatenate([D, D[:1]]), (q / (R + 3) * 95).astype(np.float32), (t / (2 * np.pi) * 180).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    I *= (.30 + .70 * sm(q, 7.2, 9.6))[..., None]; I *= (1 - .78 * np.exp(-np.maximum(0, Y - U - 4) / 5.5))[..., None]; m = (1 - sm(q, R - .8, R + 1.6)) * M; o = o * (1 - m[..., None]) + I * m[..., None]
    h = cv2.warpAffine(g, np.float32([[1, 0, dx * .5], [0, 1, dy * .5]]), (g.shape[1], g.shape[0])) * M * (1 - sm(q, R - 3, R)); o = o + (np.array([.88, .95, 1.]) - o) * h[..., None]
    out = im.copy(); out[y0:y1, x0:x1] = np.clip(o, 0, 1); return out
