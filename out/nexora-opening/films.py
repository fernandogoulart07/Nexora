"""The four opening films of NEXORA. One idea, the spotlight, told four ways; every one ends with the name lit and Mandy looking at us, and the page takes it from there.
python films.py still FILM OUT.jpg t1 t2 …  |  python films.py part FILM i/n [fps]  (frames → $NXO/v/FILM)  |  python films.py names   (where each letter is in the last frame → names.json)
FILM: lamp, search, eyes, puddle; with v at the end the same for phones (900 × 1800)"""
import sys, os, json, numpy as np, cv2, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from comp import *
MM = .000813                                                                                # one geo px of her picture, in metres
def face_at(t, op, smile=None, blink=None, n=48):                                           # which frame of the face: op the lids go up, smile the corners of the mouth, blink
    if t < op: return 'open00'
    f = int((t - op) * 60)
    if f <= 26: return f'open{f:02d}'
    if blink and 0 <= t - blink < .30: b = (t - blink) / .30; k = 1 - (cl(b / .30) if b < .30 else 1 - out3(b, .36, 1.)); return f'open{int(round(26 * k)):02d}'
    if smile and t >= smile: return f'smile{min(n, 1 + int((t - smile) * 60 / 1.25)):02d}'
    return 'open26'


class Film:
    size = (1920, 1080); over = 1.15
    def __init__(s): s.w, s.h = s.size; s.u = max(s.size) / 1920; s.d = Dust(170 if s.w > s.h else 120)
    def put(s, M, W, face, k, x, y, gx, gy, turn=0., t=0.):
        """her picture in the frame: k px for one geo px, the point (gx, gy) of the picture at (x, y); turn: degrees the camera has gone round her"""
        q = k / (M.k * 8 / 3); br = 1 + .0016 * np.sin(t * 1.9); ox, oy = (gx * 8 / 3 - M.x0) * M.k, (gy * 8 / 3 - M.y0) * M.k; w, h = s.size
        mx, my = np.meshgrid((np.arange(w, dtype=f32) - x) / q + ox, (np.arange(h, dtype=f32) - y) / (q * br) + oy); mx, my = mx.astype(f32), my.astype(f32)
        if turn: mx = (mx - cv2.remap(M.rel, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (M.k * 8 / 3 / MM) * np.tan(np.radians(turn))).astype(f32)
        u = M.k * 8 / 3; X, Y = ((mx / u + M.x0 * 3 / 8 - 465)).astype(f32), (my / u + M.y0 * 3 / 8).astype(f32)                                           # the photograph ends right at the top of her head: a rounder crown
        if Y.min() < 150: up, top = (np.interp(np.abs(X), (0, 20, 40, 60, 80, 100, 120, 140, 160), v).astype(f32) for v in ((3, 3, 4.6, 7.8, 10, 11.5, 10, 5, 0), (5, 6, 12, 23, 37, 59, 100, 178, 330))); my = (my + up * u * np.clip(1 - (Y - top + up) / 115, 0, 1) ** 1.5).astype(f32)
        L = M.lit(W, face)
        if q < .62: s_ = .42 / q; L, a = cv2.GaussianBlur(L, (0, 0), s_), cv2.GaussianBlur(M.a, (0, 0), s_)
        else: a = M.a
        dim = 1 - .97 * np.exp(-(X / 11) ** 4 - ((Y - 3) / 15) ** 4); fl = cv2.INTER_CUBIC if q > 1 else cv2.INTER_LINEAR; return np.maximum(cv2.remap(L, mx, my, fl, borderMode=cv2.BORDER_CONSTANT), 0) * dim[..., None], np.clip(cv2.remap(a, mx, my, fl, borderMode=cv2.BORDER_CONSTANT), 0, 1)[..., None]
    def air(s, c, k=5., z=12):                                                              # how much light there is about, for the dust
        w, h = s.size; q = cv2.GaussianBlur(cv2.resize(np.minimum(c, k), (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), z); return cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR)
    def on_set(s, x, z):                                                                    # a point of the plane of the letters (m) in the last frame, and how many px a metre is there
        q = SETS[s.setn]; k = (q['c'] + q['d']) / q['c']; H = q['res'][1] if 'sh' in q else s.h; f = H / q['fh']; Z = s.last(); return s.w / 2 + x / k * f * Z, s.h / 2 + (H / 2 - ((z - q['z']) / k - q.get('sh', 0)) * f - s.h / 2) * Z, f / k * Z


class Lamp(Film):
    """THE LAMP: it goes on behind her head. The name catches out of focus, two letters at a time, and the lens finds it; the light comes round and she opens her eyes"""
    dur = 6.3; ON, HIT, KEY, OPEN, SMILE = .42, (1.72, 2.12, 2.52), 3.30, 3.42, 4.20; setn, K, HY, MG = 'A', 1080 / 775, .5 - .125, ('m_A', (445, 300, 930))
    def __init__(s): super().__init__(); s.S = Layer('set_' + s.setn); s.M = Mandy(*s.MG)
    def last(s): return 1.02 + .010 * (s.dur - 3.1) * .42
    def __call__(s, t):
        w, h = s.size; on = lampon(t, s.ON); name = sm(t, s.HIT[0] - .2, s.HIT[2] + .4); key = out3(t, s.KEY, s.KEY + .5); lamp = on * mix(1., .30, name) * mix(1, .55, key); z = 1.0 + .20 * (1 - io(t, .2, 3.1)) + .010 * max(0, t - 3.1)
        n = [strike(t, s.HIT[k], i) for i, k in enumerate((0, 1, 2, 2, 1, 0))]; nn = sum(n) / 6; bl = mix(24., .8, io(t, 2.62, 3.36)) * s.u
        W = {f'n{i}': v for i, v in enumerate(n)}; W.update(top=.55 * sm(t, 2.5, 3.6), fill=.4 * on, warm=.25 * key, back=.10 * lamp); bg = defocus(view(s.S.lit(W), w, h, 1.02 + (z - 1) * .42, over=s.over), bl)
        k = s.K * z; hx, hy = w / 2, h * s.HY + (h * .5 - h * s.HY) * (1 - z) * .8; cx, cy = hx, hy + 8 * k; R = 150 * k; warm = np.array([1., .88, .72], f32) * (1 - name) + np.array([.80, .90, 1.], f32) * name
        fog = smoke(w, h, t + 3)[..., None]; bg = bg + (orb(w, h, cx, cy, R * mix(.86, .78, name), 5.)[..., None] * (9. * lamp) + orb(w, h, cx, cy, R * 1.15, 3.)[..., None] * (.34 * lamp)) * warm * (.55 + .6 * fog)
        L, a = s.put(s.M, dict(back=1.35 * lamp, high=.55 * lamp + .35 * key, rl=.10 * lamp + .75 * (n[0] + n[1] + n[2]) / 3, rr=.10 * lamp + .75 * (n[3] + n[4] + n[5]) / 3, k1=1.25 * key, k0=.10 * key, floor=.10 * nn, soft=.12 * nn), face_at(t, s.OPEN, s.SMILE), k, hx, hy, 468, 165, 1.1 * np.sin((t - 3) * .55), t)
        ry = rays(np.minimum(bg, 14) * (1 - a), cx, cy, .62) * (.55 + .75 * fog); c = bg * (1 - a) + L + ry * (1 - .72 * a) * mix(.42, .11, name) + fog * np.array([.05, .07, .16], f32) * (.10 * nn + .05 * on)
        s.d.add(c, t, s.air(bg) * .9 + .02 * on, 1.1); return lens(c, sm(t, 0, .25), 1., .012 * lamp + .006 * nn, seed=int(t * 60))
class LampV(Lamp): size = (900, 1800); setn, K, HY, MG = 'Av', 1800 / (1.12 / MM), .485, ('m_Av', (468, 380, 930))


class Search(Film):
    """THE SEARCH: a follow spot goes along the dead letters, passes over her, stops, and comes back. She was waiting; the whole name goes on"""
    dur = 6.2; ON, NAME = .34, 3.62; setn, K, HX, HY = 'B', 1080 / 984, .735, .30; R0 = .245
    PATH = [(.34, -.06, .66), (.80, .10, .56), (1.72, .74, .40), (2.02, .93, .47), (2.30, .95, .48), (2.86, .725, .37), (3.10, .737, .375), (9, .737, .375)]
    def __init__(s): super().__init__(); s.S = Layer('set_' + s.setn); s.M = Mandy('m_B', (470, 400, 800), 'f07', 'm4')
    def last(s): return 1 + .008 * (s.dur - 4.4) * .5
    def spot(s, t):
        T = [p[0] for p in s.PATH]; i = max(0, min(len(T) - 2, int(np.searchsorted(T, t)) - 1)); (a, x0, y0), (b, x1, y1) = s.PATH[i], s.PATH[i + 1]; k = cl((t - a) / (b - a)); k = {0: k * k * .5 + k * .5, 1: k, 2: 1 - (1 - k) ** 2, 4: io(k, 0, 1), 5: sm(k, 0, 1)}.get(i, k); return mix(x0, x1, k) * s.w, mix(y0, y1, k) * s.h
    def __call__(s, t):
        w, h = s.size; on = lampon(t, s.ON); px, py = s.spot(t); n = [strike(t, s.NAME + .085 * i, i) for i in range(6)]; nn = sum(n) / 6; full = out3(t, s.NAME + .1, s.NAME + .9); z = 1.045 - .045 * io(t, 2.2, 4.4) + .008 * max(0, t - 4.4)
        y, x = np.mgrid[0:h, 0:w].astype(f32); r = s.R0 * h * (1 + .10 * np.sin(t * 9) * np.exp(-max(0, t - 2.86) * 3) * .3) * mix(1, 1.9, full); d = np.hypot(x - px, (y - py) * 1.04) / r; m = np.clip((1.0 - d) / .055, 0, 1); m = (m * m * (3 - 2 * m) * (.80 + .35 * np.exp(-d * d * 2.2) + .10 * np.clip((d - .8) / .2, 0, 1)) + .030 * np.exp(-np.maximum(d - 1, 0) * 1.6))[..., None] * on * mix(1, .62, full)
        W = {f'n{i}': v for i, v in enumerate(n)}; W.update(top=.5 * full, fill=.35, warm=.12 * full); zz = 1 + (z - 1) * .5; bg = view(s.S.lit(W), w, h, zz, over=s.over); fr = view(s.S.g['front'], w, h, zz, over=s.over)
        k = s.K * z; hx, hy = w * s.HX, h * s.HY; fc = 'look00' if t < 2.62 else f'look{min(16, int((t - 2.62) * 60 / 1.1)):02d}' if t < 3.0 else 'smile%02d' % min(48, 1 + int(max(0, t - 3.05) * 60 / 1.2))
        L, a = s.put(s.M, dict(k1=1.), fc, k, hx, hy, 470, 165, 1.2 * np.sin((t - 4) * .5), t); L = L * m * 1.5; L2, _ = s.put(s.M, dict(rl=.95 * nn, rr=.30 * nn + .02, high=.45 * full + .02 * on, floor=.10 * nn, soft=.14 * nn, back=.10 * full), fc, k, hx, hy, 470, 165, 1.2 * np.sin((t - 4) * .5), t); L = L + L2
        sh = cv2.warpAffine(a[..., 0], np.array([[1.06, 0, -.06 * hx + .105 * h], [0, 1.06, -.06 * hy + .055 * h]], f32), (w, h)); sh = cv2.GaussianBlur(sh, (0, 0), 7 * s.u)[..., None]; bg = defocus(bg + fr * m * (1 - .90 * sh) * 1.25, 1.1 * s.u)
        fog = smoke(w, h, t + 9, .03)[..., None]; sx, sy = -.16 * w, -.42 * h; vx, vy = px - sx, py - sy; l = np.hypot(vx, vy); u = ((x - sx) * vx + (y - sy) * vy) / l / l; q = np.abs((x - sx) * vy - (y - sy) * vx) / l / np.maximum(r * u, 1); cone = np.clip((1.02 - q) / .28, 0, 1) * (u > 0) * np.clip((1.06 - u) / .10, 0, 1) * (.10 + .16 / np.maximum(u, .25)); cone = (cv2.GaussianBlur(cone.astype(f32), (0, 0), 3 * s.u)[..., None] * (.35 + 1.0 * fog)) * np.array([1., .97, .92], f32) * on * mix(1., .30, full)
        c = bg * (1 - a) + L + cone * (1 - .84 * a) * .62 + fog * np.array([.05, .07, .16], f32) * (.12 * nn + .01); s.d.add(c, t, s.air(cone * 2.2 + bg * .5, 5., 6) + .004, 1.2); return lens(c, sm(t, 0, .25), 1., .006 * nn, seed=int(t * 60))
class SearchV(Search):
    size = (900, 1800); setn, K, HX, HY = 'Bv', 1800 / (1.16 / MM), .5, .47; R0 = .150
    PATH = [(.34, -.10, .40), (.80, .16, .27), (1.55, .86, .245), (1.95, .60, .52), (2.24, .40, .66), (2.32, .40, .66), (2.90, .515, .49), (3.12, .50, .495), (9, .50, .495)]


from closeup.film import Eyes, EyesV                                                         # THE EYES is a film of its own: closer, with her face made again (closeup/)


class Puddle(Film):
    """THE PUDDLE: the name lights up upside down, in water on the floor; the camera tilts up and she is standing under it"""
    dur = 6.6; LET, TILT, KEY = .62, (1.75, 3.45), 3.40; setn, over = 'D', 1.15; PM = 1080 / 1.98; WIN = (-1.73, 1.535, 1.10, 1.04)          # the camera on the tall picture: the height it looks at (m, where she stands) and how close, first and last
    def __init__(s): super().__init__(); s.S = Layer('set_' + s.setn); s.M = Mandy('m_D', (465, 1146, 930), None, 'm8'); s.dr = [(1.02, .33, .62), (1.62, .71, .74), (.50, .52, .55), (2.2, .24, .80), (2.62, .6, .7), (3.3, .8, .9), (4.4, .3, .93)]
    def last(s): return s.WIN[3] + .012 * (s.dur - 3.4)
    def on_set(s, x, z):
        q = SETS[s.setn]; k = (q['c'] + q['d']) / q['c']; f = s.PM; Z = s.last(); return s.w / 2 + x / k * f * Z, s.h / 2 - ((z - q['z']) / k + q['z'] - s.WIN[1]) * f * Z, f / k * Z
    def __call__(s, t):
        w, h = s.size; tl = io(t, *s.TILT); n = [strike(t, s.LET + .165 * i, i) for i in range(6)]; nn = sum(n) / 6; key = out3(t, s.KEY, s.KEY + .55); z = mix(s.WIN[2] - .05 * (1 - io(t, 0, 1.9)), s.WIN[3], tl) + .012 * max(0, t - 3.4); q = SETS[s.setn]; ph = q['res'][1]
        W = {f'n{i}': v for i, v in enumerate(n)}; W.update(top=.6 * sm(t, 2.6, 3.8), warm=1.1 * key, fill=.3, back=.25 * key); P = view(s.S.lit(W), w, ph, 1., over=s.over)
        # she stands on the floor at y = 0: her picture, and the same picture turned over for the water
        f = s.PM; cy = ph / 2; yz = lambda m: cy - (m - (q['z'] + q['sh'])) * f; foot = yz(0.); k = f * MM * .93; W2 = dict(rl=.62 * nn, rr=.62 * nn, high=.9 * nn * .5 + .7 * key, k1=.95 * key, floor=.16 * nn, soft=.05 * nn); keep = s.size; s.size = (w, ph); L, a = s.put(s.M, W2, None, k, w / 2, foot, 465, FEET, 0, t); s.size = keep
        fl = lambda A: cv2.warpAffine(A, np.array([[1, 0, 0], [0, -1, 2 * foot]], f32), (w, ph)); wet = np.array([.36, .40, .50], f32); rl, ra = cv2.GaussianBlur(fl(L), (0, 0), 2.2) * wet, cv2.GaussianBlur(fl(a[..., 0]), (0, 0), 2.2)[..., None] * .92; P = P * (1 - ra) + rl; con = np.exp(-((np.arange(ph) - foot) / 10.) ** 2)[:, None] * np.exp(-((np.arange(w) - w / 2) / (150 * k)) ** 4)[None]; P = P * (1 - .6 * con[..., None].astype(f32)); P = P * (1 - a) + L
        # rings on the water: a drop falls, the picture in the floor bends
        y, x = np.mgrid[0:ph, 0:w].astype(f32); dx = np.zeros((ph, w), f32); dy = np.zeros((ph, w), f32); fy = foot + .02 * ph; deep = np.clip((y - fy) / (ph - fy), 0, 1); lay = .5 + .5 * smoke(w, ph, t * 3, .05, .02, 5, 2.5); dy += (lay - .8) * 7 * deep; dx += (smoke(w, ph, t * 3 + 9, .04, .03, 7, 2.5) - .5) * 5 * deep
        for t0, u, v in s.dr:
            e = t - t0
            if not 0 < e < 2.4: continue
            X, Y = u * w, fy + (ph - fy) * v; r = np.hypot(x - X, (y - Y) * 3.2) / s.u; R = 190 * e ** .8; g = np.exp(-((r - R) / (16 + 26 * e)) ** 2) * np.sin((r - R) / (6.5 + 5 * e)) * np.exp(-e * 1.5) * (r < R + 60); dy += g * 15 * s.u; dx += g * 7 * s.u * np.sign(x - X)
        P = cv2.remap(P, x + dx, y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        lo, hi = yz(s.WIN[0]), yz(s.WIN[1]); Y = mix(lo, hi, tl); M = np.array([[z, 0, w / 2 * (1 - z)], [0, z, h / 2 - Y * z]], f32); c = cv2.warpAffine(P, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); v = abs(np.gradient([io(t + d, *s.TILT) for d in (-.008, 0, .008)])[1]) * (lo - hi)
        if v > 1.5: kb = np.ones((int(v * .5) | 1, 1), f32); c = cv2.filter2D(c, -1, kb / kb.size, borderType=cv2.BORDER_REPLICATE)
        fog = smoke(w, h, t + 11)[..., None]; c = c + fog * np.array([.05, .07, .16], f32) * (.13 * nn * tl + .02) + s.air(c, 6., 22) * fog * .10; s.d.add(c, t, s.air(c, 4.) * .9 + .003, 1.); return lens(c, sm(t, 0, .3), 1., .008 * nn, seed=int(t * 60))
class PuddleV(Puddle): size = (900, 1800); setn = 'Dv'; PM = 2692 / 5.85; WIN = (-1.90, .80, 1.06, 1.03)


FEET = 2268                                                                                  # geo px: where her soles are (figure.py)
def sets():
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'set.py')).read(); a = s.index('SHOTS = {'); return eval(s[a + 8:s.index('\n}\n', a) + 2], dict(dict=dict))
ADV = dict(N=.488, E=.427, X=.423, O=.451, R=.436, A=.391)
def names(f):                                                                                # the six letters in the last frame: left side of each, the line they stand on, their size (all as parts of the width or height)
    q = SETS[f.setn]; em = q['em']; g = q['gap']; x = q['x'] - (sum(ADV.values()) * em + (4 if g else 5) * q['trk'] * em + g) / 2; X = []
    for i, c in enumerate('NEXORA'): X.append(x); x += ADV[c] * em + (g if i == 2 and g else q['trk'] * em)
    p = [f.on_set(v, q['sz']) for v in X]; return dict(x=[round(v[0] / f.size[0], 5) for v in p], y=round(p[0][1] / f.size[1], 5), em=round(p[0][2] * em / f.size[1], 5))
SETS = sets(); FILMS = dict(lamp=Lamp, lampv=LampV, search=Search, searchv=SearchV, eyes=Eyes, eyesv=EyesV, puddle=Puddle, puddlev=PuddleV)
if __name__ == '__main__' and sys.argv[1] == 'names':
    o = {}
    for k, C in FILMS.items(): F = C.__new__(C); Film.__init__(F) if not hasattr(C, 'name') else 0; o[k] = C.name() if hasattr(C, 'name') else dict(names(F), dur=C.dur)
    json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.json'), 'w'), indent=0); print(o)
elif __name__ == '__main__':
    m, f = sys.argv[1:3]; F = FILMS[f]()
    if m == 'still':
        P = []; ts = [float(v) for v in sys.argv[4:]]
        for t in ts: a = time.time(); P.append((F(t)[..., ::-1] * 255).astype(np.uint8)); print(t, round(time.time() - a, 2), flush=True)
        if len(P) > 1: n = 2 if P[0].shape[1] > P[0].shape[0] else 6; q = [cv2.resize(p, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA) for p in P]; q += [q[0] * 0] * (-len(q) % n); P = [np.vstack([np.hstack(q[i:i + n]) for i in range(0, len(q), n)])]
        cv2.imwrite(sys.argv[3], P[0], [cv2.IMWRITE_JPEG_QUALITY, 93])
    else:
        i, n = map(int, sys.argv[3].split('/')); fps = int(sys.argv[4]) if len(sys.argv) > 4 else 60; N = round(F.dur * fps); O = f'{D}/v/{f}'; os.makedirs(O, exist_ok=True)
        for k in range(i, N, n):
            p = f'{O}/{k:04d}.png'
            if not os.path.exists(p): cv2.imwrite(p, (F(k / fps)[..., ::-1] * 65535 + .5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 1])
