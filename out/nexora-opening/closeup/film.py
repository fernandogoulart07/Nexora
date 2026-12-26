"""THE EYES, second cut (26/12/2026, the owner: "sem a câmera se afastar e mostrar Nexora no painel. Coloque ela se revelando e Nexora sendo escrito enquanto a tela escurece"): two eyes open in the dark, the
name lights up in them letter by letter, a light goes round her and there she is; then the lights go down one by one while a line of neon writes NEXORA, and her eyes follow it. The camera never leaves her face.
Run by ../films.py (eyes, and eyesv for telephones, 900 × 1800). HD = the folder with hero.npz, hero_shut.npz, model.npz (hero.sh)"""
import sys, os, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); H_ = os.environ.get('HD', '.'); sys.path[:0] = [HERE, HERE + '/..']; from comp import *; from ink import Name; import alive as A; lin = A.lin
from PIL import Image, ImageDraw, ImageFont
SW = [(-84, 0), (-60, 1), (-38, 2), (-12, 3), (24, 4), (58, 5)]
def rmp(I, X, Y, fl, borderMode=cv2.BORDER_CONSTANT): return cv2.remap(I, X.astype(f32), Y.astype(f32), fl, borderMode=borderMode)
sm_ = lambda k: k * k * (3 - 2 * k); hump = lambda t, a, b, c, d: sm(t, a, b) * (1 - sm(t, c, d))


class Alive:
    """Her frames (alive.py) under the lamps of the film. `lit` gives the picture of one moment at the size of the frame: every point of it looks for its place in her frame and, bent along, in the maps of the lamps."""
    HAIR = .42
    def __init__(s):
        Z = np.load(A.W + '/lights.npz'); s.g = {k: Z[k] for k in Z.files if k[1] == '_'}; s.rel, s.hair, s.rest = Z['rel'].astype(f32), Z['hair'].astype(f32) / 255, Z['rest'].astype(f32); s.ks = [k[2:] for k in s.g if k[0] == 's']; s.F = sorted(int(n[:4]) for n in os.listdir(A.W + '/fr') if n.endswith('.npy') and n[0] != 'r')
        P = np.stack([np.load(f'{A.W}/fr/{n:04d}.npy') for n in s.F]); s.P = P if len(P) < 300 else np.stack([sum(P[np.clip(i + j, 0, len(P) - 1)] * w for j, w in ((-2, .1), (-1, .24), (0, .32), (1, .24), (2, .1))) for i in range(len(P))]); s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.dis.setFinestScale(0); s.dis.setVariationalRefinementIterations(8); s.g0 = s.grey(s.rest)
        f = lin(cv2.imread(H_ + '/f2.png')[..., ::-1].astype(f32) / 255) + .004; s.det = np.clip(f / cv2.GaussianBlur(f, (0, 0), 2.1), .35, 2.2); e = json.load(open(HERE + '/eyes.json')); s.r = [q['r'] * 255 / 2048 for q in e]
    @staticmethod
    def grey(c): g = cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA) if c.shape[0] > 512 else c; g = np.maximum(g, 0).mean(2) ** .4; m = cv2.GaussianBlur(g, (0, 0), 18); d = np.sqrt(cv2.GaussianBlur((g - m) ** 2, (0, 0), 18) + .0009); return ((g - m) / d * 42 + 128).clip(0, 255).astype(np.uint8)
    def at(s, t):
        """the frame of this moment, her points in it, and for each of its px (at 512) how far to go to find the same spot of her at rest"""
        i = int(np.argmin([abs(n - t * A.FPS) for n in s.F])); c = lin(cv2.imread(f'{A.W}/fr/{s.F[i]:04d}.png')[..., ::-1].astype(f32) / 255); v = s.dis.calc(s.grey(c), s.g0, None); v = cv2.GaussianBlur(cv2.medianBlur(v, 5), (0, 0), 2.2); return c, s.P[i], v
    def lit(s, t, W, X, Y, op):
        """X, Y: px of her frame for every px of the picture → light, matte, nearness"""
        c, p, v = s.at(t); fx = rmp(v, X / 2, Y / 2, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE) * 2; Xr, Yr = X + fx[..., 0], Y + fx[..., 1]; h, w = X.shape; S = np.zeros((512, 512, 3), f32); H = np.zeros((1024, 1024, 3), f32)
        for k, q in W.items():
            if np.max(q) > 1e-4: S += s.g['s_' + k].astype(f32) * np.asarray(q, f32); H += s.g['h_' + k].astype(f32) * np.asarray(q, f32)
        f = np.maximum(rmp(c, X, Y, cv2.INTER_CUBIC, cv2.BORDER_REPLICATE), 0); gr = np.clip((f[..., 1] - np.maximum(f[..., 0], f[..., 2])) / .10, 0, 1); a = 1 - gr; f[..., 1] = np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]))
        gx, gy = Xr / A.PPG + A.O[0], Yr / A.PPG + A.O[1]; d = rmp(s.det, (gx - 346.) * 1024 / 255 - .5, (gy - 112.) * 1024 / 255 - .5, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE); y = np.zeros((h, w), f32)
        for o in (0, 24): q = p[o:o + 24]; c0, r0 = (q.min(0) + q.max(0)) / 2, (q.max(0) - q.min(0)) / 2; y = np.maximum(y, np.clip(1.6 - np.hypot((X - c0[0]) / (r0[0] + 8), (Y - c0[1]) / 26.), 0, .6) / .6)
        d = 1 + (d - 1) * (1 - y * (1 - .45 * op))[..., None]; hm = rmp(s.hair, Xr, Yr, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE); hm = np.clip(cv2.GaussianBlur(hm, (0, 0), 2.) * 1.5, 0, 1) * (1 - np.clip((f.mean(2) - .035) / .07, 0, 1)); hm = cv2.GaussianBlur(hm, (0, 0), 1.2)[..., None]
        sk = f * d * rmp(S, (Xr - .5) / 2, (Yr - .5) / 2, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE); hr = np.maximum(rmp(H, Xr, Yr, cv2.INTER_LINEAR), 0) * s.HAIR; return sk * (1 - hm) * a[..., None] + hr * hm, np.maximum(a, hm[..., 0]), rmp(s.rel, Xr, Yr, cv2.INTER_LINEAR, cv2.BORDER_REPLICATE), p


class Eyes:
    dur = 6.6; size = (1920, 1080); K0, HY, GC = 6.02, .5, (468., 213.); EM, YB, YE = 228., .925, .585; OPEN, LET, REV, WR, OUT = .72, 1.10, 2.02, (3.62, 5.22), (3.50, 5.55); SOFT = 1.
    def __init__(s):
        s.w, s.h = s.size; s.u = max(s.size) / 1920; s.M = Alive(); s.N = Name(s.w / 2, s.YB * s.h, s.EM); s.d = Dust(120 if s.w > s.h else 90); F = ImageFont.truetype(HERE + '/../bc600.ttf', round(s.EM * 4)); s.L = []
        for c, x in zip('NEXORA', s.N.X):                                                    # the real letters, that fill with light once they are written
            i = Image.new('L', (s.w * 2, int(s.EM * 2.4)), 0); q = ImageFont.truetype(F.path, s.EM * 2); ImageDraw.Draw(i).text((x * 2, s.EM * 1.9), c, 255, font=q, anchor='ls'); a = np.array(i).astype(f32) / 255; a = cv2.resize(a, (s.w, a.shape[0] // 2), interpolation=cv2.INTER_AREA); f = np.zeros((s.h, s.w), f32); y = int(round(s.N.y - s.EM * .95)); f[y:y + a.shape[0]] = a[:max(0, s.h - y)]; s.L.append(f)
        F2 = ImageFont.truetype(F.path, 150); X = 30; s.T = []; W_ = sum(F2.getlength(c) + 34 for c in 'NEXORA') + 26
        for c in 'NEXORA': i = Image.new('L', (int(W_), 190)); ImageDraw.Draw(i).text((X, 0), c, 255, font=F2); X += F2.getlength(c) + 34; s.T.append(np.array(i).astype(f32) / 255)
        r = np.random.default_rng(9); s.sp = r.random((150, 5))
    def pen(s, t): return cl((t - s.WR[0]) / (s.WR[1] - s.WR[0]))
    def glint(s, n, p, X, Y, k, c, dim):
        """the name on the wet of each eye: bent round the ball, cut by the lids. p: the points of her face; X, Y: from px of her frame to px of the picture"""
        T = sum(a * v for a, v in zip(s.T, n)); h_, w_ = T.shape; w, h = s.size
        for o, r0, pu in ((0, s.M.r[0], 197), (24, s.M.r[1], 198)):
            q = p[o:o + 24]; up, lo = q[:13], np.vstack([q[12:], q[:1]])[::-1]; R = r0 * k; m0 = (q.min(0) + q.max(0)) / 2; c0 = p[pu] * .8 + m0 * .2; cx, cy = X(c0[0]), Y(c0[1]); x0, x1, y0, y1 = [int(v) for v in (max(0, cx - 1.8 * R), min(w, cx + 1.8 * R), max(0, cy - 1.8 * R), min(h, cy + 1.8 * R))]
            if x1 <= x0 or y1 <= y0: continue
            y, x = np.mgrid[y0:y1, x0:x1].astype(f32); a, b = [np.interp(x[0], X(l[:, 0]), Y(l[:, 1])) for l in (up, lo)]; m = np.clip((np.minimum(y - a[None], b[None] - y) - .4) / 2.4, 0, 1); u, v = (x - cx) / R, (y - cy) / R; r2 = u * u + v * v
            z = 1 + .42 * r2; g = rmp(T, ((u * z / 1.62 + .5) * w_).astype(f32), ((v + .10 - .10 * u * u) * z / 1.62 * w_ + h_ / 2).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); g = cv2.GaussianBlur(g, (0, 0), max(.5, R * .012)); gl = cv2.GaussianBlur(g, (0, 0), R * .16); fl = np.exp(-((v + .10) / .5) ** 2 - (u / .95) ** 2) * sum(n) / 6
            c[y0:y1, x0:x1] += (g[..., None] * np.array([2.4, 2.9, 4.0], f32) + gl[..., None] * np.array([.30, .52, 1.5], f32) + fl[..., None] * np.array([.012, .022, .07], f32)) * m[..., None] * dim
    def __call__(s, t):
        w, h = s.size; O0, O1 = s.OUT; let = [strike(t, s.LET + .145 * i, i) for i in range(6)]; ll = sum(let) / 6; u = s.pen(t); (px, py), on = s.N.head(u); wr = hump(t, s.WR[0], s.WR[0] + .12, s.WR[1], s.WR[1] + .5); done = [sm(t, s.WR[0] + (s.WR[1] - s.WR[0]) * max(b for (a, b), q in zip(s.N.T, s.N.S) if q[0] == i) - .02, s.WR[0] + (s.WR[1] - s.WR[0]) * max(b for (a, b), q in zip(s.N.T, s.N.S) if q[0] == i) + .30) for i in range(6)]
        rv = io(t, s.REV, s.REV + 1.35); hum = sm(t, .12, .75) * (.93 + .07 * np.sin(t * 47)) * (1 - .55 * sm(t, s.REV, s.REV + .6)); off = lambda a, b: 1 - sm(t, O0 + a, O0 + b)
        # the light that goes round her: one softbox between the six places it was rendered from
        az = mix(-86, -47, rv) + 5 * sm(t, s.REV + 1.35, O0 + .5); key = sm(t, s.REV, s.REV + .55) * off(.10, 1.25) * mix(.85, 1., rv); W = {f's{i}': 0. for i in range(6)}
        for (a, i), (b, j) in zip(SW, SW[1:]):
            if a <= max(az, -84) < b: f = (max(az, -84) - a) / (b - a); W[f's{i}'], W[f's{j}'] = (1 - f) * .62 * key, f * .62 * key
        xp = np.array([-.27, -.09, .09, .27]); X_ = (px / w - .5) * (.80 if w > h else .52); pw = np.clip(1 - np.abs(xp - np.clip(X_, -.27, .27)) / .18, 0, 1) * wr * (.55 + .45 * on) * .52 + .07 * sm(t, s.WR[0] + .3, s.WR[1]) * (1 - sm(t, s.WR[1] - .1, O1 + .15))
        tail = 1 - sm(t, s.WR[1] - .75, O1 - .05); pw = pw * (1 - .72 * sm(t, s.WR[0] + .35, s.WR[1])); W.update({f'p{i}': v * np.array([.62, .90, 1.16], f32) for i, v in enumerate(pw)}, scr=(.05 * hum + .34 * ll * (1 - .72 * sm(t, s.REV + .2, s.REV + 1.2)) * (1 - sm(t, O0, O0 + 1.0))), rr=(.22 * hum + .34 * ll * (1 - rv) + .62 * rv * off(.7, 1.75)), rl=(.05 * hum + .40 * rv * off(.5, 1.5)), hair=.62 * out3(t, s.REV + .35, s.REV + 1.5) * off(.25, 1.35), top=.36 * out3(t, s.REV + .5, s.REV + 1.6) * off(.45, 1.6), soft=.07 * rv * off(.0, 1.0))
        W = {k: v * (tail if k[0] != 'p' else 1) for k, v in W.items()}
        # the camera: by hand, close, never still, a little nearer all the time. Her frame is K px of the picture for one of its own
        op = 1 - A.act(t)['kl']; K = s.K0 * (.985 + .06 * (t / s.dur)) / A.PPG; hx, hy = 1.3 * np.sin(t * 1.3 + 1) + .7 * np.sin(t * 2.9), 1.1 * np.sin(t * 1.1) + .6 * np.sin(t * 2.3 + 2); gx, gy = (s.GC[0] + hx - A.O[0]) * A.PPG, (s.GC[1] + hy - A.O[1]) * A.PPG; ro = np.radians(.35 * np.sin(t * .9 + .5)); y, x = np.mgrid[0:h, 0:w].astype(f32); u_, v_ = (x - w / 2) / K, (y - h * s.HY) / K
        L, a, rel, p = s.M.lit(t, W, (u_ * np.cos(ro) - v_ * np.sin(ro) + gx).astype(f32), (u_ * np.sin(ro) + v_ * np.cos(ro) + gy).astype(f32), op); X = lambda q: (q - gx) * K + w / 2; Y = lambda q: (q - gy) * K + h * s.HY; a = a[..., None]
        cool = np.array([.77, .95, 1.18], f32) ** (1 - rv * .92); L = L * cool * np.array([.97, 1., 1.07], f32); m = (p[:24].mean(0) + p[24:48].mean(0)) / 2; ex, ey = X(m[0]), Y(m[1]); fall = sm_(np.clip((y - ey - 62 * s.K0) / (95 * s.K0), 0, 1)); L *= (1 - fall ** .8)[..., None]                # below her jaw the light is held back
        gd = mix(1., .34, rv) + .10 * sm(t, s.WR[0], s.WR[1]); gd *= 1 - sm(t, s.WR[1] + .05, O1 + .35); s.glint(let, p, X, Y, K * A.PPG, L, gd)
        # the lens is wide open: only her eyes are sharp; what is nearer, farther or away from them melts
        near = np.median([rel[int(cl(Y(q[1]) / h) * (h - 1)), int(cl(X(q[0]) / w) * (w - 1))] for q in (p[:24].mean(0), p[24:48].mean(0))]); d = np.hypot((x - ex) / 1.55, y - ey) / (s.K0 * 100); z = np.clip(np.abs(rel - near) / 26., 0, 1.3) * 7. + np.clip(d - .30, 0, 1.4) ** 1.25 * 17.; L = s.melt(L, z * s.K0 / 6.02 * s.SOFT); a = cv2.GaussianBlur(a, (0, 0), 6.)[..., None]
        fog = smoke(w, h, t + 5)[..., None]; c = L; nn = ll * (1 - rv); c = c + fog * np.array([.05, .07, .16], f32) * (.012 * nn + .03 * wr) + (1 - a) * fog * np.array([.9, .85, .8], f32) * .012 * key; s.d.add(c, t, s.air(c, 3.) * .7 + .003, .9)
        if t > s.WR[0]:                                                                    # written under her chin; when she has gone the name rises to the middle
            up = (s.YB - s.YE) * h * io(t, s.WR[1] - .10, s.dur - .22)
            if up < .01: s.write(c, t, u, px, py, on, done)
            else: q = np.zeros_like(c); s.write(q, t, u, px, py, on, done); c = c + cv2.warpAffine(q, np.array([[1, 0, 0], [0, 1, -up]], f32), (w, h), flags=cv2.INTER_LINEAR)
        return lens(c, sm(t, 0, .3), 1., .006 * wr + .004 * sum(done) / 6, seed=int(t * 60))
    def melt(s, c, z):
        R = (0., 1.6, 3.6, 7.5, 14., 24.); z = cv2.GaussianBlur(z.astype(f32), (0, 0), 5.); o = np.zeros_like(c); top = float(z.max())
        for i, r_ in enumerate(R):
            if i and R[i - 1] > top: break
            lo = R[i - 1] if i else -1.; hi = R[i + 1] if i + 1 < len(R) else 1e9; k = np.clip(np.minimum((z - lo) / (r_ - lo), (hi - z) / (hi - r_)), 0, 1); o += (defocus(c, r_) if r_ else c) * k[..., None]
        return o
    def air(s, c, k=5., z=12): w, h = s.size; q = cv2.GaussianBlur(cv2.resize(np.minimum(c, k), (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), z); return cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)
    def write(s, c, t, u, px, py, on, done):
        w, h = s.size; em = s.EM; y0, y1 = max(0, int(s.N.y - 1.25 * em)), min(h, int(s.N.y + .55 * em)); m, hot = s.N.draw(u, w, h); m, hot = m[y0:y1], hot[y0:y1]; gl = lambda q, z: cv2.GaussianBlur(q, (0, 0), z * em)[..., None]; blue, ice = np.array([.10, .26, 1.], f32), np.array([.72, .86, 1.], f32)
        fin = 1 + .22 * np.exp(-max(0, t - s.WR[1]) / .25) * (t > s.WR[1]); core = cv2.GaussianBlur(m, (0, 0), .006 * em)[..., None]; f = sum(l[y0:y1] * d for l, d in zip(s.L, done)); inner = cv2.GaussianBlur(f, (0, 0), .010 * em)
        o = core * ice * 2.6 * fin + (gl(m, .022) * 1.4 + gl(m, .06) * 1.1) * blue * 1.5 * fin + gl(m, .20) * blue * .55 + f[..., None] * (np.array([.16, .30, .95], f32) * 1.15 + ice * .85) * fin + gl(hot, .008) * np.array([7., 7.6, 9.], f32) + gl(hot, .05) * np.array([1.2, 2.2, 5.], f32) + gl(hot, .22) * np.array([.3, .7, 2.4], f32); c[y0:y1] += o
        if on:
            y, x = np.ogrid[0:h, 0:w]; d = np.hypot(x - px, y - py).astype(f32) / em; c += (np.exp(-(d / .030) ** 2) * 14 + .30 / (1 + (d / .07) ** 2.4))[..., None] * np.array([.75, .88, 1.], f32) * (.85 + .15 * np.sin(t * 190))
        for i, (a, b, e, g, z) in enumerate(s.sp):                                           # sparks that the pen leaves: short, thin, falling
            t0 = s.WR[0] + (s.WR[1] - s.WR[0]) * (i + a) / len(s.sp); q = t - t0; life = .16 + .30 * b * b
            if not 0 < q < life: continue
            (x0, y0_), o1 = s.N.head(s.pen(t0))
            if not o1: continue
            an = -np.pi * (.08 + .84 * e); v = em * (1.2 + 3.2 * g); P = lambda q: (x0 + np.cos(an) * v * q * (1 - q), y0_ + np.sin(an) * v * q * (1 - q) + 2.6 * em * q * q); p, r = P(q), P(max(0, q - .014)); k = (1 - q / life) ** 1.5; X0, Y0 = int(min(p[0], r[0])) - 6, int(min(p[1], r[1])) - 6; X1, Y1 = int(max(p[0], r[0])) + 7, int(max(p[1], r[1])) + 7
            if X0 < 0 or Y0 < 0 or X1 > w or Y1 > h: continue
            im = np.zeros((Y1 - Y0, X1 - X0), np.uint8); cv2.line(im, tuple(int((v_ - o_) * 16) for v_, o_ in zip(p, (X0, Y0))), tuple(int((v_ - o_) * 16) for v_, o_ in zip(r, (X0, Y0))), 255, 1, cv2.LINE_AA, 4); c[Y0:Y1, X0:X1] += im[..., None].astype(f32) / 255 * np.array([1., .92, .85], f32) * 4.5 * k * (.4 + .6 * z)
    @classmethod
    def name(c): w, h = c.size; n = Name(w / 2, c.YB * h, c.EM); return dict(x=[round(v / w, 5) for v in n.X], y=c.YE, em=round(c.EM / h, 5), dur=c.dur)
class EyesV(Eyes): size = (900, 1800); K0, HY, GC = 5.75, .46, (468., 197.); EM, YB, YE = 192., .815, .57
