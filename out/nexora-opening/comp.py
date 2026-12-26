"""The camera, the air and the lens of the opening films. Everything arrives as light (linear, one picture per lamp: set.py, mandy.py, light.py) and is added up here for every frame, so any lamp can be struck, moved or dimmed.
A film (films.py) is a function of time that says how strong each lamp is, where the camera is, which face she makes. NXO = the folder with the pictures of light."""
import numpy as np, cv2, os, functools
D = os.environ['NXO']; cv2.setNumThreads(1); f32 = np.float32
cl = lambda x, a=0., b=1.: min(b, max(a, x)); sm = lambda t, a, b: (lambda k: k * k * (3 - 2 * k))(cl((t - a) / (b - a))); mix = lambda a, b, k: a + (b - a) * k
out3 = lambda t, a, b: 1 - (1 - cl((t - a) / (b - a))) ** 3; io = lambda t, a, b: (lambda k: 4 * k ** 3 if k < .5 else 1 - (2 - 2 * k) ** 3 / 2)(cl((t - a) / (b - a)))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(f32)
def h1(n): return (np.sin(n * 127.1 + 3.7) * 43758.5453) % 1
def strike(t, t0, seed=0, warm=.30):                                                    # a neon tube catches: two or three tries, then it holds and settles
    x = t - t0
    if x < 0: return 0.
    a = [0, .035, .075, .12, .17, .235, .27]; v = [.9, .06, .75, .10, 1.15, .45, 1.28]
    if x < a[-1]: i = max(k for k in range(len(a)) if x >= a[k]); return v[i] * (.8 + .4 * h1(seed * 7 + i))
    return 1 + .28 * np.exp(-(x - .27) / warm) + .012 * np.sin(x * 71 + seed) + .01 * np.sin(x * 37 + seed * 3)
def lampon(t, t0): x = t - t0; return 0. if x < 0 else (.5 if x < .04 else .12 if x < .09 else .8 if x < .13 else .35 if x < .16 else 1 - .45 * np.exp(-(x - .16) / .22))


@functools.lru_cache(None)
def noise(seed=1, n=1024):                                                              # smoke: soft noise that repeats, five sizes
    r = np.random.default_rng(seed); o = np.zeros((n, n), f32)
    for k, w in ((4, .5), (8, .28), (16, .14), (32, .07), (64, .035)): g = r.random((k, k)).astype(f32); g = np.pad(g, 2, 'wrap'); g = cv2.resize(g, (n * (k + 4) // k,) * 2, interpolation=cv2.INTER_CUBIC); p = 2 * n // k; o += w * g[p:p + n, p:p + n]
    return (o - o.min()) / (o.max() - o.min())
def smoke(w, h, t, sx=.018, sy=-.006, seed=1, z=1.):
    def one(s, dx, dy, q): a = noise(s); M = np.array([[q, 0, (dx % 1) * 1024], [0, q, (dy % 1) * 1024]], f32); return cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
    k = 900 / max(w, h) * z; a = one(seed, t * sx, t * sy, k); b = one(seed + 1, -t * sx * .7 + .3, t * sy * 1.6 + .2, k * 1.7); return np.clip((a * .62 + b * .38 - .30) * 1.9, 0, 1.3)


class Layer:
    def __init__(s, name, half=False):
        Z = np.load(f'{D}/{name}.npz'); s.g = {k: Z[k].astype(f32) for k in Z.files if k not in 'za'}; s.z = Z['z'].astype(f32); s.a = Z['a'].astype(f32) if 'a' in Z.files else None; s.h, s.w = s.z.shape
    def lit(s, W):
        o = None
        for k, v in W.items():
            if v is None or np.max(v) <= 1e-4: continue
            c = s.g[k] * np.asarray(v, f32); o = c if o is None else o + c
        return np.zeros((s.h, s.w, 3), f32) if o is None else o


class Mandy(Layer):
    """geo: centre x, y and width of the picture, geo px (mandy.py)"""
    FS = 600 / 8 * 3
    def __init__(s, name, geo, face='f07', src='m'):
        super().__init__(name); s.geo = geo; import facemap; F = s.F = facemap.Map(f'{D}/../{src}'); k = s.k = s.w / (geo[2] * 8 / 3); s.x0 = (geo[0] * 8 / 3) - s.w / 2 / k; s.y0 = (geo[1] * 8 / 3) - s.h / 2 / k; s.fd, s.src = face, src
        b = np.load(f'{D}/../{src}/base.npy').astype(f32) / 255; H, W = b.shape[:2]; ov = np.load(f'{D}/../{src}/ov.npy').astype(f32); T = np.array([[k, 0, -s.x0 * k + k / 2 - .5], [0, k, -s.y0 * k + k / 2 - .5]], f32); s.T = T
        x0, y0, x1, y1 = [int(v) for v in ((F.x0 - s.x0) * k, (F.y0 - s.y0) * k, (F.x0 + 600 - s.x0) * k, (F.y0 + 600 - s.y0) * k)]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(s.w, x1), min(s.h, y1); s.b = (x0, y0, x1, y1); T2 = T.copy(); T2[0, 2] -= x0; T2[1, 2] -= y0; s.T2 = T2
        wa = lambda a: cv2.warpAffine(a, T2, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); s.base, s.ov = wa(b), np.clip(wa(ov), 0, 1)[..., None]; s.den = lin(np.clip(s.base, 0, 1)) + .014
        ok = (s.a > .9).astype(f32); m = np.median(s.z[ok > 0]); r = np.where(ok > 0, m - np.minimum(s.z, 9), 0).astype(f32); q = lambda a, z: cv2.GaussianBlur(cv2.resize(a, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), z)
        o = None                                                                         # how near every part of her is, m; it goes on smoothly outside her, so that turning the camera never tears the edge
        for z in (60, 25, 10, 4, 1.6): n, d = q(r, z), q(ok, z); v = n / (d + 1e-6); f = np.clip(d / .25, 0, 1); o = v if o is None else o * (1 - f) + v * f
        s.rel = cv2.resize(o, (s.w, s.h), interpolation=cv2.INTER_CUBIC)
        y0, y1 = [int(((v * 8 / 3) - s.y0) * k) for v in (-20, 60)]                        # the light behind her does not come through the parting on top of her head
        if y1 > 20: y0 = max(0, y0); n = int(15 * 8 / 3 * k) | 1; c = s.a[y0:y1]; s.a[y0:y1] = np.maximum(c, cv2.GaussianBlur(cv2.morphologyEx(c, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))), (0, 0), 1.2))
    @functools.lru_cache(160)
    def ratio(s, f):
        im = cv2.imread(f'{D}/../{s.src}/{s.fd}/raw/{f}.png')[..., ::-1].astype(f32) / 255; sk = np.clip((im[..., 0] - im[..., 2]) / .15, 0, 1)[..., None] * .06; im = im * (1 - sk) + im.mean(2, keepdims=True) * sk; x0, y0, x1, y1 = s.b
        q = s.F.lay(im, s.x0 + x0 / s.k, s.y0 + y0 / s.k, s.k, x1 - x0, y1 - y0); a = s.base * (1 - s.ov) + q * s.ov; return ((lin(np.clip(a, 0, 1)) + .014) / s.den).astype(np.float16)
    def lit(s, W, face=None):
        o = super().lit(W)
        if face: x0, y0, x1, y1 = s.b; o[y0:y1, x0:x1] *= s.ratio(face).astype(f32)
        return o


def disk(r):
    n = int(np.ceil(r)) * 2 + 1; y, x = np.mgrid[0:n, 0:n] - n // 2; k = np.clip(r + .5 - np.hypot(x, y), 0, 1); e = 1 + .35 * np.clip((np.hypot(x, y) / r - .7) / .3, 0, 1); k = k * e; return (k / k.sum()).astype(f32)
def defocus(c, r):                                                                      # what is not in focus: every point becomes a small disc of light
    if r < .6: return c
    if r > 7: h, w = c.shape[:2]; q = cv2.resize(c, (w // 2, h // 2), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.filter2D(q, -1, disk(r / 2), borderType=cv2.BORDER_REFLECT), (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.filter2D(c, -1, disk(r), borderType=cv2.BORDER_REFLECT)
def view(c, w, h, zoom=1., px=0., py=0., over=1.15, flags=cv2.INTER_LINEAR):             # the window of the camera on a picture rendered `over` times wider
    H, W = c.shape[:2]; k = h * over / H * zoom; M = np.array([[k, 0, w / 2 - (W / 2 + px) * k], [0, k, h / 2 - (H / 2 + py) * k]], f32); return cv2.warpAffine(c, M, (w, h), flags=cv2.INTER_AREA if k < .8 else flags, borderMode=cv2.BORDER_REPLICATE)
def rays(src, cx, cy, reach=.55, n=5):                                                   # light that streams past her from (cx, cy): the picture drawn out along the lines that leave that point (at a quarter of the size)
    h, w = src.shape[:2]; s = 4; q = cv2.resize(src, (w // s, h // s), interpolation=cv2.INTER_AREA); c = (cx / s, cy / s); R = float(np.hypot(w, h) / s); P = cv2.warpPolar(q, (int(R), 720), c, R, cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS); L = int(R * reach); o = np.zeros_like(P); acc = np.zeros((P.shape[0], 3), f32); d = np.exp(-1 / (L / 2.2))
    cs = np.cumsum(np.pad(P, ((0, 0), (L, 0), (0, 0)), 'edge'), 1); a = cs[:, L:] - cs[:, :-L]; b = cs[:, L:] - cs[:, L - L // 3:-(L // 3) or None][:, :P.shape[1]]; o = a / L * .6 + b / (L // 3) * .4
    return cv2.resize(cv2.warpPolar(o, (w // s, h // s), c, R, cv2.WARP_POLAR_LINEAR | cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS), (w, h), interpolation=cv2.INTER_LINEAR)
def orb(w, h, cx, cy, r, p=3.):
    y, x = np.mgrid[0:h, 0:w].astype(f32); return 1 / (1 + (np.hypot(x - cx, y - cy) / r) ** p)
class Dust:
    def __init__(s, n, seed=5): r = np.random.default_rng(seed); s.p = r.random((n, 3)); s.v = (r.random((n, 2)) - .5) * [.030, .022] + [.004, -.006]; s.r = 1.1 + 6.5 * r.random(n) ** 5; s.f = r.random(n) * 6.3; s.b = .35 + .65 * r.random(n)
    def add(s, c, t, light, k=1.):                                                       # light: picture of how much light there is in the air
        h, w = c.shape[:2]; u = max(w, h) / 1920
        for (x, y, z), (vx, vy), r, f, b in zip(s.p, s.v, s.r, s.f, s.b):
            X, Y = ((x + vx * t * (1 + z) + .01 * np.sin(t * .7 + f)) % 1) * w, ((y + vy * t * (1 + z) + .012 * np.sin(t * .5 + f * 2)) % 1) * h; R = r * u; n = int(R + 2); x0, y0 = int(X) - n, int(Y) - n
            if x0 < 0 or y0 < 0 or x0 + 2 * n + 1 > w or y0 + 2 * n + 1 > h: continue
            L = light[int(Y), int(X)]; yy, xx = np.mgrid[0:2 * n + 1, 0:2 * n + 1]; a = np.clip(R + .5 - np.hypot(xx + x0 - X, yy + y0 - Y), 0, 1) * (b * k * (.6 + .4 * np.sin(t * 2.1 + f)) / max(1., R * .8)); c[y0:y0 + 2 * n + 1, x0:x0 + 2 * n + 1] += (a[..., None] * L).astype(f32)
M_ = np.array([[.86, .10, .04], [.05, .87, .08], [.03, .10, .87]], f32)
@functools.lru_cache(4)
def vig(w, h, k=.42): y, x = np.mgrid[0:h, 0:w].astype(f32); r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) if w > h else np.hypot((x - w / 2) / (w * .75), (y - h / 2) / (h / 2)); return (1 - k * np.clip(r - .35, 0, 2) ** 2 * .9)[..., None].astype(f32)
def lens(c, ex=1., glow=1., streak=0., seed=0, grain=.9):
    """bloom in five sizes, the red ring of film round what is very bright, a dark corner, the curve of the film"""
    h, w = c.shape[:2]; u = max(w, h) / 1920; q = np.minimum(cv2.resize(c, (w // 2, h // 2), interpolation=cv2.INTER_AREA), 30.); B = np.zeros_like(q)
    a = cv2.GaussianBlur(q, (0, 0), 2.2 * u); B += a * .070
    p = cv2.resize(q, (w // 8, h // 8), interpolation=cv2.INTER_AREA); G = np.zeros_like(p)
    for s_, k in ((3.2, .050), (8, .034), (20, .026), (44, .018)): G += cv2.GaussianBlur(p, (0, 0), s_ * u) * k
    hal = cv2.GaussianBlur(np.maximum(q - 1.2, 0), (0, 0), 6 * u); B += hal * np.array([.034, .006, .002], f32)
    if streak: k = np.maximum(p - .9, 0); G += cv2.blur(cv2.blur(k, (int(150 * u) | 1, 1)), (int(90 * u) | 1, 1)) * np.array([.25, .45, 1.], f32) * streak
    B += cv2.resize(G, (w // 2, h // 2), interpolation=cv2.INTER_CUBIC); c = (c * .93 + cv2.resize(B, (w, h), interpolation=cv2.INTER_LINEAR) * glow) * ex * vig(w, h); c = np.maximum(c, 0) @ M_.T
    c = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2)
    if grain: r = np.random.default_rng(seed); n = r.normal(0, 1, (h // 1, w // 1)).astype(f32); n = n * .7 + cv2.GaussianBlur(n, (0, 0), .8) * .9; c = c + n[..., None] * (grain / 255) * (.8 + 1.2 * np.sqrt(np.clip(c.mean(2, keepdims=True), 0, 1)) * (1 - c.mean(2, keepdims=True)))
    return np.clip(c, 0, 1)
