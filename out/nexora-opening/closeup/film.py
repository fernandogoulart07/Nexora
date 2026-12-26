"""THE EYES, second cut (26/12/2026, the owner: "sem a câmera se afastar e mostrar Nexora no painel. Coloque ela se revelando e Nexora sendo escrito enquanto a tela escurece"): two eyes open in the dark, the
name lights up in them letter by letter, a light goes round her and there she is; then the lights go down one by one while a line of neon writes NEXORA, and her eyes follow it. The camera never leaves her face.
Run by ../films.py (eyes, and eyesv for telephones, 900 × 1800). HD = the folder with hero.npz, hero_shut.npz, model.npz (hero.sh)"""
import sys, os, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); H_ = os.environ.get('HD', '.'); sys.path[:0] = [HERE, HERE + '/..']; from comp import *; from ink import Name
from PIL import Image, ImageDraw, ImageFont
GX, GY, KG = 296., 17.5, 6.                                                                     # hero.npz: the corner of it, and px of it for one geo px
SW = [(-84, 0), (-60, 1), (-38, 2), (-12, 3), (24, 4), (58, 5)]
def rmp(I, X, Y, fl, borderMode=cv2.BORDER_CONSTANT): return cv2.remap(I, X.astype(f32), Y.astype(f32), fl, borderMode=borderMode)
hump = lambda t, a, b, c, d: sm(t, a, b) * (1 - sm(t, c, d))


class Hero:
    def __init__(s):
        global KG
        Z, N = np.load(H_ + '/hero.npz'), np.load(H_ + '/hero_shut.npz'); ks = [k for k in Z.files if k not in 'za']; s.g = {k: Z[k] for k in ks}; s.a, s.z = Z['a'].astype(f32), Z['z'].astype(f32); s.h, s.w = s.z.shape; KG = s.w / 344.; s.b = (int(round(92 * s.w / 344)), int(round(120 * s.w / 344))); s.n = {k: N[k] for k in ks}; s.nh, s.nw = N['a'].shape
        M = np.load(H_ + '/model.npz'); q, x0, y0 = int(M['q']), float(M['x0']), float(M['y0']); T = np.array([[q / KG, 0, (GX - x0) * q], [0, q / KG, (GY - y0) * q]], f32); s.rel = cv2.GaussianBlur(cv2.warpAffine(float(M['z0']) - M['z'], T, (s.w, s.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), (0, 0), 14.)                          # how near every part is, geo px, soft
        E = json.load(open(HERE + '/eyes.json')); G = lambda p: ((np.asarray(p, float) * 255 / 2048 - .5 + [346.5, 112.5]) - [GX, GY] + .5) * KG - .5; s.E = [dict(up=G(e['up']), low=G(e['low']), shut=G(e['shut']), c=G(e['c']), r=e['r'] * 255 / 2048 * KG) for e in E]
        r = lambda n: np.load(f'{D}/../m/f07/raw/{n}.npy') * 600 / 1024 * .375 + [964 * .375, 247 * .375]; A, B = r('open26'), r('smile48'); d = (B - A)[48:108]; p = (A[48:108] - [GX, GY]) * KG; k = 8; y, x = np.mgrid[0:s.h // k, 0:s.w // k].astype(f32) * k; W = [np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2) / 2 / (7.5 * KG) ** 2) for q in p]; tot = sum(W); fall = np.clip(tot / (tot.max() * .30), 0, 1); fall = fall * fall * (3 - 2 * fall)
        s.sm = [cv2.resize((sum(w * v[i] for w, v in zip(W, d)) / (tot + 1e-3) * fall * KG).astype(f32), (s.w, s.h), interpolation=cv2.INTER_CUBIC) for i in (0, 1)]
    @staticmethod
    def add(g, W, box=None):
        o = None
        for k, v in W.items():
            if np.max(v) <= 1e-4: continue
            c = (g[k] if box is None else g[k][box]).astype(f32) * np.asarray(v, f32); o = c if o is None else o + c
        return o
    def lids(s, e, op):                                                                     # the edges of the lids when they are `op` open, over the columns of the box round this eye
        a, b = e['up'][0, 0], e['up'][-1, 0]; x0, x1 = int(min(a, e['shut'][0, 0]) - 9 * KG), int(max(b, e['shut'][-1, 0]) + 9 * KG); x = np.arange(x0, x1, dtype=f32); f = lambda p: np.interp(x, p[:, 0], p[:, 1]).astype(f32); U, L, S = f(e['up']), f(e['low']), f(e['shut']); w = np.clip(np.minimum(x - x0, x1 - x) / 9. / KG, 0, 1); w = w * w * (3 - 2 * w); return x0, x1, U, L, S, S + (U - S) * op, S + (L - S) * op, w
    def lit(s, W, op=1., look=0.):
        """her, by these lights, her eyes `op` open and turned by `look` (geo px, to the right of the picture)"""
        o = s.add(s.g, W)
        if o is None: return np.zeros((s.h, s.w, 3), f32)
        if op < .995 or abs(look) > .02:
            bx, by = s.b; box = (slice(by, by + s.nh), slice(bx, bx + s.nw)); O = o[box].copy(); N = s.add(s.n, W) if op < .995 else None
            for e in s.E:
                x0, x1, U, L, S, Mu, Ml, w = s.lids(e, op); y0, y1 = by + 6, by + s.nh - 6; y, x = np.mgrid[y0:y1, x0:x1].astype(f32); u = lambda v: v[None] ; ap = (y > u(Mu)) & (y < u(Ml)); cx, cy = e['c']; r = np.hypot(x - cx, y - cy) / e['r']
                sx = x - look * KG * np.clip((2.2 - r) / .9, 0, 1) if abs(look) > .02 else x; g = lambda I, X, Y: rmp(I, X - bx, Y - by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); inn = g(O, sx, y)
                if op < .995:
                    hu, hl = 17 * KG, 13 * KG; f = np.where(y <= u((Mu + Ml) / 2), np.clip(1 - (u(Mu) - y) / hu, 0, 1), np.clip(1 - (y - u(Ml)) / hl, 0, 1)); f = f * f * (3 - 2 * f) * u(w); up = y <= u((Mu + Ml) / 2)
                    yo, ys = y + np.where(up, u(U - Mu), u(L - Ml)) * f, y + np.where(up, u(S - Mu), u(S - Ml)) * f; lid = g(O, x, yo) * op + g(N, x, ys) * (1 - op)
                else: lid = O[y0 - by:y1 - by, x0 - bx:x1 - bx]
                m = np.clip(np.minimum(y - u(Mu), u(Ml) - y) / 1.6 + .5, 0, 1)[..., None]; sh = 1 - .55 * (1 - op) * np.exp(-np.maximum(y - u(Mu), 0) / (3.2 * KG))[..., None]; o[y0:y1, x0:x1] = inn * sh * m + lid * (1 - m)
        return o


class Eyes:
    dur = 6.6; size = (1920, 1080); K0, HY, GC = 6.02, .5, (468., 213.); EM, YB, YE = 228., .925, .585; OPEN, LET, REV, WR, OUT = .72, 1.10, 2.02, (3.62, 5.22), (3.50, 5.55); SMILE = 2.5
    def __init__(s):
        s.w, s.h = s.size; s.u = max(s.size) / 1920; s.M = Hero(); s.N = Name(s.w / 2, s.YB * s.h, s.EM); s.d = Dust(120 if s.w > s.h else 90); F = ImageFont.truetype(HERE + '/../bc600.ttf', round(s.EM * 4)); s.L = []
        for c, x in zip('NEXORA', s.N.X):                                                    # the real letters, that fill with light once they are written
            i = Image.new('L', (s.w * 2, int(s.EM * 2.4)), 0); q = ImageFont.truetype(F.path, s.EM * 2); ImageDraw.Draw(i).text((x * 2, s.EM * 1.9), c, 255, font=q, anchor='ls'); a = np.array(i).astype(f32) / 255; a = cv2.resize(a, (s.w, a.shape[0] // 2), interpolation=cv2.INTER_AREA); f = np.zeros((s.h, s.w), f32); y = int(round(s.N.y - s.EM * .95)); f[y:y + a.shape[0]] = a[:max(0, s.h - y)]; s.L.append(f)
        F2 = ImageFont.truetype(F.path, 150); X = 30; s.T = []; W_ = sum(F2.getlength(c) + 34 for c in 'NEXORA') + 26
        for c in 'NEXORA': i = Image.new('L', (int(W_), 190)); ImageDraw.Draw(i).text((X, 0), c, 255, font=F2); X += F2.getlength(c) + 34; s.T.append(np.array(i).astype(f32) / 255)
        r = np.random.default_rng(9); s.sp = r.random((150, 5))
    def pen(s, t): return cl((t - s.WR[0]) / (s.WR[1] - s.WR[0]))
    def glint(s, n, k, X, Y, op, look, c, dim):
        """the name on the wet of each eye: bent round the ball, cut by the lids. X, Y: from px of hero.npz to px of the frame"""
        T = sum(a * v for a, v in zip(s.T, n)); h_, w_ = T.shape; w, h = s.size
        for e in s.M.E:
            x0_, x1_, U, L, S, Mu, Ml, _ = s.M.lids(e, op); R = e['r'] * k; cx, cy = X(e['c'][0] + look * KG * .55), Y(e['c'][1]); x0, x1, y0, y1 = [int(v) for v in (max(0, cx - 1.8 * R), min(w, cx + 1.8 * R), max(0, cy - 1.8 * R), min(h, cy + 1.8 * R))]
            if x1 <= x0 or y1 <= y0: continue
            y, x = np.mgrid[y0:y1, x0:x1].astype(f32); q = X(np.arange(x0_, x1_)); a, b = np.interp(x[0], q, Y(Mu)), np.interp(x[0], q, Y(Ml)); m = np.clip(np.minimum(y - a[None], b[None] - y) / 1.8, 0, 1); u, v = (x - cx) / R, (y - cy) / R; r2 = u * u + v * v
            z = 1 + .42 * r2; g = rmp(T, ((u * z / 1.62 + .5) * w_).astype(f32), ((v + .10 - .10 * u * u) * z / 1.62 * w_ + h_ / 2).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); g = cv2.GaussianBlur(g, (0, 0), max(.5, R * .012)); gl = cv2.GaussianBlur(g, (0, 0), R * .16); fl = np.exp(-((v + .10) / .5) ** 2 - (u / .95) ** 2) * sum(n) / 6
            c[y0:y1, x0:x1] += (g[..., None] * np.array([2.4, 2.9, 4.0], f32) + gl[..., None] * np.array([.30, .52, 1.5], f32) + fl[..., None] * np.array([.012, .022, .07], f32)) * m[..., None] * dim
    def __call__(s, t):
        w, h = s.size; O0, O1 = s.OUT; let = [strike(t, s.LET + .145 * i, i) for i in range(6)]; ll = sum(let) / 6; u = s.pen(t); (px, py), on = s.N.head(u); wr = hump(t, s.WR[0], s.WR[0] + .12, s.WR[1], s.WR[1] + .5); done = [sm(t, s.WR[0] + (s.WR[1] - s.WR[0]) * max(b for (a, b), q in zip(s.N.T, s.N.S) if q[0] == i) - .02, s.WR[0] + (s.WR[1] - s.WR[0]) * max(b for (a, b), q in zip(s.N.T, s.N.S) if q[0] == i) + .30) for i in range(6)]
        rv = io(t, s.REV, s.REV + 1.35); hum = sm(t, .12, .75) * (.93 + .07 * np.sin(t * 47)) * (1 - .55 * sm(t, s.REV, s.REV + .6)); off = lambda a, b: 1 - sm(t, O0 + a, O0 + b)
        # the light that goes round her: one softbox between the six places it was rendered from
        az = mix(-86, -33, rv) + 5 * sm(t, s.REV + 1.35, O0 + .5); key = sm(t, s.REV, s.REV + .55) * off(.10, 1.25) * mix(.85, 1., rv); W = {f's{i}': 0. for i in range(6)}
        for (a, i), (b, j) in zip(SW, SW[1:]):
            if a <= max(az, -84) < b: f = (max(az, -84) - a) / (b - a); W[f's{i}'], W[f's{j}'] = (1 - f) * .66 * key, f * .66 * key
        xp = np.array([-.27, -.09, .09, .27]); X_ = (px / w - .5) * (.80 if w > h else .52); pw = np.clip(1 - np.abs(xp - np.clip(X_, -.27, .27)) / .18, 0, 1) * wr * (.55 + .45 * on) * .52 + .07 * sm(t, s.WR[0] + .3, s.WR[1]) * (1 - sm(t, s.WR[1] - .1, O1 + .15))
        tail = 1 - sm(t, s.WR[1] - .75, O1 - .05); pw = pw * (1 - .72 * sm(t, s.WR[0] + .35, s.WR[1])); W.update({f'p{i}': v * np.array([.62, 1.10, 1.06], f32) for i, v in enumerate(pw)}, scr=(.06 * hum + .34 * ll * (1 - .72 * sm(t, s.REV + .2, s.REV + 1.2)) * (1 - sm(t, O0, O0 + 1.0))), rr=(.22 * hum + .34 * ll * (1 - rv) + .62 * rv * off(.7, 1.75)), rl=(.05 * hum + .40 * rv * off(.5, 1.5)), hair=.62 * out3(t, s.REV + .35, s.REV + 1.5) * off(.25, 1.35), top=.36 * out3(t, s.REV + .5, s.REV + 1.6) * off(.45, 1.6), soft=.13 * rv * off(.0, 1.0))
        W = {k: v * (tail if k[0] != 'p' else 1) for k, v in W.items()}
        # her eyes: they open, look along the letters, come to us, then follow the pen
        op = .0 + out3(t, s.OPEN, s.OPEN + .42) * (.86 + .14 * sm(t, s.OPEN + .3, s.OPEN + .9)); bl = 1.93
        if 0 <= t - bl < .30: k = (t - bl) / .30; op *= 1 - (cl(k / .32) if k < .32 else 1 - out3(k, .38, 1.))
        lk = mix(-1.1, 1.1, sm(t, s.LET, s.LET + .95)) * hump(t, s.LET - .15, s.LET + .05, bl + .06, bl + .16) + np.clip((px / w - .5) * 4.2, -1.25, 1.25) * hump(t, s.WR[0] + .12, s.WR[0] + .42, 9, 10)
        L = s.M.lit(W, op, lk); br = 1 + .0014 * np.sin(t * 1.9); K = s.K0 * (.965 + .055 * (t / s.dur)) / KG; turn = np.radians(-1.5 + 2.4 * io(t, -.5, 5.2)); gx, gy = (s.GC[0] - GX) * KG, (s.GC[1] - GY) * KG
        y, x = np.mgrid[0:h, 0:w].astype(f32); mx, my = (x - w / 2) / K + gx, (y - h * s.HY) / (K * br) + gy; rel = rmp(s.M.rel, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); mx = (mx - (rel + 6) * KG * np.tan(turn)).astype(f32); sk = .55 * io(t, s.SMILE, s.SMILE + 1.1)
        if sk > .01: ax, ay = [rmp(q, mx, my, cv2.INTER_LINEAR) for q in s.M.sm]; mx, my = mx - ax * sk, my - ay * sk
        fl = cv2.INTER_CUBIC if K > .9 else cv2.INTER_AREA; L = np.maximum(rmp(L, mx, my, fl, borderMode=cv2.BORDER_CONSTANT), 0); a = np.clip(rmp(s.M.a, mx, my, fl, borderMode=cv2.BORDER_CONSTANT), 0, 1)[..., None]; cool = np.array([.77, .95, 1.18], f32) ** (1 - rv * .92); L = L * cool * np.array([.97, 1., 1.07], f32) * (1 - (lambda k: k * k * (3 - 2 * k))(np.clip((my / KG + GY - 250) / 98, 0, 1)) ** .8)[..., None]                # below her jaw the light is held back
        e0 = s.M.E[0]['c']; re = float(s.M.rel[int(e0[1]), int(e0[0])]); X = lambda q: (q - gx + (re + 6) * KG * np.tan(turn)) * K + w / 2; Y = lambda q: (q - gy) * K * br + h * s.HY
        gd = mix(1., .34, rv) + .10 * sm(t, s.WR[0], s.WR[1]); gd *= 1 - sm(t, s.WR[1] + .05, O1 + .35); s.glint(let, K, X, Y, op, lk, L, gd)
        fog = smoke(w, h, t + 5)[..., None]; c = L; nn = ll * (1 - rv); c = c + fog * np.array([.05, .07, .16], f32) * (.012 * nn + .03 * wr) + (1 - a) * fog * np.array([.9, .85, .8], f32) * .012 * key; s.d.add(c, t, s.air(c, 3.) * .7 + .003, .9)
        if t > s.WR[0]:                                                                    # written under her chin; when she has gone the name rises to the middle
            up = (s.YB - s.YE) * h * io(t, s.WR[1] - .10, s.dur - .22)
            if up < .01: s.write(c, t, u, px, py, on, done)
            else: q = np.zeros_like(c); s.write(q, t, u, px, py, on, done); c = c + cv2.warpAffine(q, np.array([[1, 0, 0], [0, 1, -up]], f32), (w, h), flags=cv2.INTER_LINEAR)
        return lens(c, sm(t, 0, .3), 1., .006 * wr + .004 * sum(done) / 6, seed=int(t * 60))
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
