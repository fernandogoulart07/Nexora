"""Mandy's living face, second generation (the first: ../eighteen-seconds/face.py, still used for the still, the relief and the motion model).
New here: the lids are drawn on the still for every frame (lids.py), so both eyes close, together and all the way; every frame is then
sharpened by a face model (GFPGAN 1.4: iris, lashes, lips, skin) laid back on the moving head; blinks and the wink have a real frame at
each of the 60 frames per second.
    python3 face.py lab OUT.jpg RIG 'dict(…)' …   trial sheet · python3 face.py gen SHOT [i n] · python3 face.py tex SHOT [i n]"""
import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]; sys.path.append(os.path.join(D, '..', 'eighteen-seconds'))
import importlib.util
_s = importlib.util.spec_from_file_location('face18', os.path.join(D, '..', 'eighteen-seconds', 'face.py')); f18 = importlib.util.module_from_spec(_s); _s.loader.exec_module(f18)
import cv2, glob, numpy as np; from PIL import Image; from lids import lid, EYE, P, sm
S, W, RIG, up = f18.S, f18.W, f18.RIG, f18.up


class OV:
    """The same models in OpenVINO: with the AMX units of the processor (bf16) a frame takes a quarter of the time. NXV_OV = the folder where openvino was installed; without it, onnxruntime."""
    def __init__(s, n, t=None):
        sys.path.append(os.environ['NXV_OV']); import openvino as ov; s.c = ov.Core().compile_model(f'{f18.M}/{n}.onnx', 'CPU', {'INFERENCE_PRECISION_HINT': 'bf16' if n in ('live_portrait_generator', 'gfpgan_1.4') else 'f32', 'INFERENCE_NUM_THREADS': t or int(os.environ.get('TH', 4))}); s.r = s.c.create_infer_request(); s.i = [type('I', (), {'name': x.get_any_name(), 'shape': list(x.partial_shape)}) for x in s.c.inputs]
    def get_inputs(s): return s.i
    def run(s, _, d): r = s.r.infer(d); return [np.array(r[o]) for o in s.c.outputs]


if os.environ.get('NXV_OV'): S = f18.S = OV
FF = np.array([[192.98, 239.95], [318.90, 240.19], [256.63, 314.02], [201.26, 371.41], [313.09, 371.15]], np.float32)      # where the model wants eyes, nose and mouth
PT = np.array([[597, 519], [809, 517], [708, 652], [646, 757], [775, 757]], np.float32)                                    # where they are in the still
KP = [1, 2, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20]


class Face(f18.LP):
    def __init__(s, rig):
        super().__init__(rig); s.full = np.array(Image.open(f'{W}/src.png')).astype(np.float32) / 255; s.f0 = s.f; s.gf = S('gfpgan_1.4'); s.inp = s.gf.get_inputs()[0].name
        y, x = np.mgrid[0:512, 0:512].astype(np.float32); r = np.hypot((x - 256) / 172, (y - 300) / 205); s.oval = np.clip((1.06 - r) / .22, 0, 1); s.eyes = [np.exp(-(((x - a) / 46) ** 2 + ((y - 240) / 26) ** 2) ** 2) for a in (193, 319)]

    def lids(s, kl, kr, sq):
        if max(kl, kr, sq) < .003: s.f = s.f0; return
        c = cv2.warpAffine(lid(lid(s.full, 'l', kl, sq), 'r', kr), s.A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        s.f = s.fe.run(None, {'input': cv2.resize(c, (256, 256), interpolation=cv2.INTER_AREA).transpose(2, 0, 1)[None].astype(np.float32)})[0]

    def frame(s, m, k=.85):
        """m: the keys of f18.ex plus kl, kr (lids) and sq (the cheek that pushes the lid)"""
        m = dict(m); kl, kr, sq = [m.pop(q, 0) for q in ('kl', 'kr', 'sq')]; s.lids(kl, kr, sq); a = s.kp(m); kd = s.st.run(None, {'source': a, 'target': s.src})[0].reshape(1, 21, 3).astype(np.float32); s.off = (kd - a)[0].mean(0)
        r = np.clip(s.gen.run(None, {'feature_volume': s.f, 'source': kd, 'target': s.src})[0][0].transpose(1, 2, 0), 0, 1)
        P = np.c_[PT, np.ones(5)] @ s.A.T; A, _ = cv2.estimateAffinePartial2D(((s.src[0, KP, :2] + 1) * 256).astype(np.float32), ((kd[0, KP, :2] + 1) * 256).astype(np.float32), method=cv2.LMEDS); Q = np.c_[P, np.ones(5)] @ A.T
        M, _ = cv2.estimateAffinePartial2D(Q.astype(np.float32), FF, method=cv2.LMEDS); c = np.clip(cv2.warpAffine(r, M, (512, 512), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)
        o = np.clip(s.gf.run(None, {s.inp: ((c - .5) / .5).transpose(2, 0, 1)[None].astype(np.float32)})[0][0].transpose(1, 2, 0) * .5 + .5, 0, 1)
        o *= (cv2.GaussianBlur(c, (0, 0), 40) + .02) / (cv2.GaussianBlur(o, (0, 0), 40) + .02)                    # the light stays the one of the still
        w = s.oval * k * (1 - (.55 + .35 * sq) * kl * s.eyes[0]) * (1 - .55 * kr * s.eyes[1]); z = 2; Z = np.array([[z, 0, z / 2 - .5], [0, z, z / 2 - .5], [0, 0, 1]], np.float64)
        I = (Z @ np.vstack([cv2.invertAffineTransform(M), [0, 0, 1]]))[:2]; big = cv2.resize(r, (1024, 1024), interpolation=cv2.INTER_CUBIC); oo = cv2.warpAffine(o, I, (1024, 1024), flags=cv2.INTER_CUBIC); ww = cv2.warpAffine(w, I, (1024, 1024))[..., None]
        out = np.clip(big * (1 - ww) + oo * ww, 0, 1)                                                           # 1024 px
        return s.lash(out, A, kl, sq) if sq > .2 and kl > .5 else out

    def lash(s, im, A, k, sq):
        """the wink: the model pales the line of lashes, so it is inked again exactly where the lids meet (the darkest point near the place expected)"""
        T = np.array(EYE['l'], float); X = np.linspace(T[0, 0] + 3, T[-1, 0] - 12, 60); U, L = [P(T[:, 0], T[:, i])(X) for i in (1, 2)]; y = L - (L - U) * (.16 * k + .30 * sq * k); y = U + (y - U) * k
        p = np.c_[np.c_[X, y, np.ones(60)] @ s.A.T, np.ones(60)] @ A.T * 2 + .5; g = cv2.GaussianBlur(im.mean(-1).astype(np.float32), (0, 0), 1.5); d = np.arange(-13, 14); v = np.stack([cv2.remap(g, p[:, :1].astype(np.float32), (p[:, 1:] + q).astype(np.float32), cv2.INTER_LINEAR)[:, 0] for q in d], 1) + (d / 13.) ** 2 * .05
        o = d[v.argmin(1)]; o = np.polyval(np.polyfit(np.linspace(-1, 1, 60), o, 3), np.linspace(-1, 1, 60)); p[:, 1] += np.clip(o, -10, 10); S_ = 4; x0, y0 = int(p[:, 0].min()) - 40, int(p[:, 1].min()) - 30; w, h = int(p[:, 0].max()) + 30 - x0, int(p[:, 1].max()) + 40 - y0; c = np.zeros((h * S_, w * S_), np.float32); q = (p - [x0, y0]) * S_; f = float(sm(k, .5, .95)); rng = np.random.default_rng(5)
        for i in range(59): t = 1 - i / 59; cv2.line(c, tuple(int(a) for a in q[i]), tuple(int(a) for a in q[i + 1]), 1., max(2, int(S_ * (2.0 + 2.2 * t))), cv2.LINE_AA)
        for i in range(30):
            t = (i + rng.random()) / 30; b = q[int((1 - t) * 59)]; l = S_ * (7 + 15 * t ** 1.4) * (.8 + .4 * rng.random()) * f; dx = -(.10 + .75 * t ** 1.4) + .12 * (rng.random() - .5)
            for u in np.linspace(0, 1, 18): cv2.circle(c, (int(b[0] + dx * l * u), int(b[1] + l * (.62 * u - .28 * t * u * u))), max(1, int(round(S_ * (1.05 - .9 * u)))), .85, -1, cv2.LINE_AA)
        c = cv2.resize(cv2.GaussianBlur(c, (0, 0), 2.4), (w, h), interpolation=cv2.INTER_AREA)[..., None] * f * .92; R = im[y0:y0 + h, x0:x0 + w]; im = im.copy(); im[y0:y0 + h, x0:x0 + w] = R * (1 - c) + np.array([.045, .03, .028]) * c; return im


def lab(out, rig, *P):
    L = Face(rig); P = [eval(x) for x in P]; n = min(4, len(P)); o = Image.new('RGB', (480 * n, 480 * -(-len(P) // n)))
    for i, m in enumerate(P): o.paste(Image.fromarray((L.frame(m) * 255).astype(np.uint8)).resize((480, 480), 3), (i % n * 480, i // n * 480))
    o.save(out, quality=93)


def tex(shot, rig, N, i=0, n=1):
    """the frames, 60 per second, as one grey atlas: light of the skin (1536²), matte and red (768²), relief nx ny z (384²). A frame that was
    not made is the two next to it, moved half way along the motion between them."""
    cv2.setNumThreads(1); A = f18.S and np.array([[512 / RIG[rig][2], 0, -(RIG[rig][0] - RIG[rig][2] / 2) * 512 / RIG[rig][2]], [0, 512 / RIG[rig][2], -(RIG[rig][1] - RIG[rig][2] / 2) * 512 / RIG[rig][2]]], np.float32); warpA = lambda a: cv2.warpAffine(a, A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    d = cv2.GaussianBlur(np.load(f'{W}/depth.npy'), (0, 0), 5); face = d[420:700, 560:860]; z = np.clip((d - np.median(face)) * 260 / (np.percentile(d, 99.5) - np.percentile(d, 40)), -260, 260)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8; q = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nm = warpA(np.dstack([-gx * q, gy * q, z / 260]).astype(np.float32)); g8 = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); ref = g8(warpA(np.array(Image.open(f'{W}/src.png'))))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0); yy, xx = np.mgrid[0:512, 0:512].astype(np.float32); box = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); memo = {}; Y = np.linspace(0, 1, 1024, dtype=np.float32)[:, None]; os.makedirs(f'{W}/tex/{shot}', exist_ok=True); has = lambda f: os.path.exists(f'{W}/raw/{shot}/{f:04d}.png')

    def big(f):
        if f in memo: return memo[f]
        a = np.array(Image.open(f'{W}/raw/{shot}/{f:04d}.png')); s5 = cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA); u = a.astype(np.float32) / 255; r, g, b = u[..., 0], u[..., 1], u[..., 2]
        al = 1 - box(g - np.maximum(r, b), .05, .26); low = .70 if rig == 'W' else .86; al *= 1 - box(b - np.maximum(r, g), .05, .10) * box(Y, low, low + .03); al = np.clip((cv2.GaussianBlur(al, (0, 0), 1.4) - .25) / .65, 0, 1)
        m = box(r / (g + .02), 2.4, 3.6) * box(r, .10, .2) * box(Y, .5, .55); lum = .62 * r + .30 * g + .08 * b; lum = lum * (1 - m) + (r * .80 + .02) * m
        l = cv2.resize(lum, (1536, 1536), interpolation=cv2.INTER_CUBIC); l = np.clip(l + .7 * (l - cv2.GaussianBlur(l, (0, 0), 1.6)), 0, 1); F = dis.calc(g8(s5), ref, None); N_ = cv2.remap(nm, xx + F[..., 0], yy + F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for o in [o for o in memo if o < f - 3]: del memo[o]
        memo[f] = (l.astype(np.float32), cv2.resize(np.dstack([al, m]), (768, 768), interpolation=cv2.INTER_AREA), N_, g8(s5)); return memo[f]

    def warp(I, F, w): f = cv2.resize(F, (w, w)) * (w / 512); y, x = np.mgrid[0:w, 0:w].astype(np.float32); return cv2.remap(I, x + f[..., 0], y + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for f in range(i * N // n, (i + 1) * N // n):
        p = f'{W}/tex/{shot}/{f:04d}.jpg'
        if os.path.exists(p): continue
        if has(f): l, am, nn = big(f)[:3]
        else:
            x = next(k for k in range(f, -1, -1) if has(k)); y = next(k for k in range(f, N) if has(k)); a, b = big(x), big(y); w = (f - x) / (y - x); F, G = dis.calc(a[3], b[3], None), dis.calc(b[3], a[3], None); l, am, nn = [warp(p_, -w * F, s_) * (1 - w) + warp(q_, -(1 - w) * G, s_) * w for p_, q_, s_ in zip(a[:3], b[:3], (1536, 768, 512))]
        o = np.zeros((1920, 2304), np.float32); o[:1536, :1536] = l; o[:768, 1536:] = am[..., 0]; o[768:1536, 1536:] = am[..., 1]
        for t in range(3): o[1536:, t * 384:(t + 1) * 384] = cv2.resize(nn[..., t], (384, 384), interpolation=cv2.INTER_AREA) * .5 + .5
        cv2.imwrite(p, (o * 255 + .5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == '__main__': lab(*sys.argv[2:]) if sys.argv[1] == 'lab' else __import__('acting').main(sys.argv[1:])
