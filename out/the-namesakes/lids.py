"""Mandy's eyelids, drawn on the still before the face is animated. LivePortrait never closes her left eye (and swells it when pushed), so
the blink of the first film looked wrong. Here the skin of each lid comes down with its line of lashes, the lower lid rises to meet it, and
the lashes turn over: the same motion in both eyes, at any point between open (0) and shut (1)."""
import cv2, numpy as np
from scipy.interpolate import PchipInterpolator as P
# in the 1440 px still: x, line of the upper lashes, line of the lower lid, lower edge of the brow
EYE = {'l': [(530, 525, 526, 481), (540, 520.5, 527.5, 482), (552, 514, 532, 483), (570, 507, 541.5, 485), (592, 503.5, 547, 489), (612, 505, 547, 493), (628, 516, 545.5, 496), (640, 529.5, 544.5, 499), (652, 542, 545, 503), (662, 545, 546, 507)],
       'r': [(749, 541, 542, 505), (757, 537, 541.5, 502), (768, 522, 541.5, 498), (782, 509, 541.5, 494), (800, 501.5, 542, 490), (820, 501, 542, 486), (840, 505, 537.5, 481), (856, 512.5, 530.5, 477), (867, 519.5, 524, 474), (877, 523, 524, 473)]}
OUT = {'l': -1, 'r': 1}                                                       # where the outer corner is
sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))


def lid(im, e, k, sq=0.):
    """im: float RGB 0…1 · k: how shut · sq: how much the cheek pushes the lower lid up (the wink)"""
    if k <= .002 and sq <= .002: return im
    T = np.array(EYE[e], float); x0, x1 = int(T[0, 0]), int(T[-1, 0]); X = np.arange(x0, x1 + 1); U, L, B = [P(T[:, 0], T[:, i])(X) for i in (1, 2, 3)]
    y0, y1 = 462, 600; Y = np.arange(y0, y1, dtype=np.float32)[:, None]; g = L - U; Lk = L - g * (.16 * k + .30 * sq * k); Uk = U + (Lk - U) * k; z = 6.                   # z: thickness of the line of lashes
    a = B + 3; top = np.minimum(U - z, np.maximum(a + 1, U - z)); s = np.repeat(Y, len(X), 1)
    up = a + (Y - a) * (top - a) / np.maximum(1, Uk - z - a); s = np.where((Y > a) & (Y <= Uk - z), up, s); s = np.where((Y > Uk - z) & (Y <= Uk + 5), Y - (Uk - U), s)
    end = L + 34; low = end - (end - Y) * (end - L) / np.maximum(1, end - Lk); s = np.where((Y > np.maximum(Lk, Uk + 5)) & (Y < end), low, s)
    mx = np.repeat(X[None].astype(np.float32), len(Y), 0); R = im[y0:y1, x0:x1 + 1]; w = lambda m: cv2.remap(im.astype(np.float32), mx, m.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    o = w(s); st = (np.clip((Y - B) / 6, 0, 1) * np.clip((Uk - z - Y) / 5, 0, 1) * k)[..., None]; o = o * (1 - st) + cv2.GaussianBlur(o, (0, 0), sigmaX=5.5, sigmaY=1.6, borderType=cv2.BORDER_REPLICATE) * st                                 # stretched skin has no stripes
    inner = (Y > Uk - 1) & (Y <= Uk + 5); lum = o.mean(-1, keepdims=True)                                                   # under the lashes: only what is dark comes along
    eye = np.where((Y < Lk)[..., None], R, o); m = 1 - sm(lum, .20, .36); fade = (1 - sm(Y - Uk, 1.5, 5))[..., None]; o = np.where(inner[..., None], o * m * fade + eye * (1 - m * fade), o)
    sh = np.exp(-np.maximum(0, Y - Uk - 1) / 4.5) * (Y > Uk) * (Y < Lk) * .55 * np.minimum(1, 3 * k); o *= 1 - sh[..., None]
    # the lid is round: a fold where it was, light in the middle, a shade at both ends
    d = np.minimum(1, g / g.max()) ** .8; crease = np.exp(-((Y - (U - 7 - 1.5 * k)) / (3.4 + 1.6 * np.abs(2 * (X - x0) / (x1 - x0) - 1))) ** 2) * d ** 1.6 * k * .17; h = np.clip((Y - (U - 5)) / np.maximum(1, Uk - U + 1), 0, 1); on = ((Y > U - 5) & (Y < Uk - 3)) * d * k
    o = o * (1 - crease[..., None] * np.array([.8, 1, 1])); o *= (1 + on * (.36 * np.sin(np.pi * np.clip(h, 0, 1)) + .06))[..., None]
    o = np.clip(o, 0, 1); r = 1 - np.exp(-((X - x0) / 5.) ** 2) - np.exp(-((x1 - X) / 5.) ** 2); r = np.clip(r, 0, 1)[None, :, None]; q = im.copy(); q[y0:y1, x0:x1 + 1] = R * (1 - r) + o * r
    # the lashes: short, curved, longer towards the outer corner; they point down when the eye is shut
    v = sm(k, .40, .85)
    if v > 0:
        S = 4; c = np.zeros(((y1 - y0) * S, (x1 - x0 + 60) * S), np.float32); f = OUT[e]; rng = np.random.default_rng(5 if e == 'l' else 6); n = 26
        for i in range(n):
            t = (i + .5 + .5 * (rng.random() - .5)) / n; xx = x0 + 6 + (x1 - x0 - 14) * t; j = int(np.clip(xx - x0, 0, len(X) - 1)); o_ = t if f > 0 else 1 - t; l = (4.5 + 9.5 * o_ ** 1.3) * (.85 + .3 * rng.random()) * v; dx = f * (.15 + .85 * o_ ** 1.5) + .12 * (rng.random() - .5)
            for u in np.linspace(0, 1, 14): cv2.circle(c, (int((xx - x0 + 30 + dx * l * u ** .8) * S), int((Uk[j] - y0 + 1 + l * (.78 * u - .20 * o_ * u * u)) * S)), max(1, int(round(S * (1.05 - .85 * u)))), 1., -1, cv2.LINE_AA)
        line = np.zeros_like(c); pts = np.stack([(X - x0 + 30) * S, (Uk - y0 + .5) * S], 1).astype(np.int32); cv2.polylines(line, [pts[4:-5]], False, 1., int(S * (2.6 + 1.5 * sq)), cv2.LINE_AA)
        c = cv2.resize(cv2.GaussianBlur(np.maximum(c * .8, line * (.9 + .1 * sq) * v), (0, 0), S * .45), (x1 - x0 + 60, y1 - y0), interpolation=cv2.INTER_AREA)[..., None]; W = q[y0:y1, x0 - 30:x1 + 30]; q[y0:y1, x0 - 30:x1 + 30] = W * (1 - (.88 + .12 * sq) * c * v) + np.array([.055, .035, .03]) * (.88 * (1 - sq)) * c * v
    return q


if __name__ == '__main__':
    import os; from PIL import Image; W = os.environ['NXV_WORK']; s = np.array(Image.open(f'{W}/src.png')).astype(np.float32) / 255; o = Image.new('RGB', (980 * 2, 420 * 4))
    for i, (a, b, q) in enumerate([(0, 0, 0), (.2, .2, 0), (.4, .4, 0), (.6, .6, 0), (.8, .8, 0), (.93, .93, 0), (1, 1, 0), (1, .12, 1)]): r = lid(lid(s, 'l', a, q), 'r', b); o.paste(Image.fromarray((r * 255).clip(0, 255).astype(np.uint8)).crop((470, 455, 960, 665)).resize((980, 420), 3), (i % 2 * 980, i // 2 * 420))
    o.save(f'{W}/look/lids.jpg', quality=93)
