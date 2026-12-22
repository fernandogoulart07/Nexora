"""The living close-up of Mandy for EIGHTEEN SECONDS. One still of hers (the stern pose of the terminal, assets/mt/b05) is enlarged
(Real-ESRGAN), gets the red lipstick, and is moved frame by frame with LivePortrait (ONNX, on the CPU): head, eyes, lids and a mouth
that follows her recorded voice. Models go in $NXV_MODELS (github.com/facefusion/facefusion-assets, models-3.0.0; depth-anything-v2-small
of onnx-community). Everything heavy goes to $NXV_WORK.
    python3 face.py source            the enlarged still on green + relief
    python3 face.py sheet             calibration sheet
    python3 face.py gen SHOT [i n]    the frames of one shot (part i of n)
    python3 face.py tex SHOT          textures for film.js"""
import glob, json, os, sys, time
import cv2, numpy as np, onnxruntime as ort
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, '..', '..')
M, W = os.environ['NXV_MODELS'], os.environ['NXV_WORK']; Q = 1.44
RIG = {'W': (490 * Q, 385 * Q, 900), 'T': (490 * Q, 418 * Q, 560)}      # centre and side of the crop in the 1440 px still


def S(n, t=None):
    so = ort.SessionOptions(); so.intra_op_num_threads = t or int(os.environ.get('TH', 4))
    return ort.InferenceSession(f'{M}/{n}.onnx', so, providers=['CPUExecutionProvider'])


def up(sess, im, tile=192, pad=12):
    h, w = im.shape[:2]; out = np.zeros((h * 4, w * 4, 3), np.float32); x = np.pad(im, ((pad, pad), (pad, pad), (0, 0)), 'reflect').astype(np.float32)
    for y in range(0, h, tile):
        for k in range(0, w, tile):
            hh, ww = min(tile, h - y), min(tile, w - k)
            r = sess.run(None, {'input': x[y:y + hh + 2 * pad, k:k + ww + 2 * pad].transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
            out[y * 4:(y + hh) * 4, k * 4:(k + ww) * 4] = r[pad * 4:(pad + hh) * 4, pad * 4:(pad + ww) * 4]
    return np.clip(out, 0, 1)


def source():
    a = np.array(Image.open(glob.glob(f'{ROOT}/assets/mt/b05.*.webp')[0]).convert('RGBA')).astype(np.float32)[0:330, 470:830] / 255
    al = a[..., 3:]; rgb = a[..., :3] * al + np.array([.03, .03, .03]) * (1 - al)
    big = up(S('real_esrgan_x4'), rgb.astype(np.float32)); A = cv2.resize(al[..., 0], (1440, 1320), interpolation=cv2.INTER_CUBIC)
    A = np.clip((cv2.GaussianBlur(A, (0, 0), 1.5) - .3) / .5, 0, 1)
    yy, xx = np.mgrid[0:1320, 0:1440].astype(np.float32)
    A *= 1 - ((xx < 192 * Q + 6) & (yy > 370 * Q)) * (1 - ((big[..., 2] > big[..., 0] * 1.5) & (xx > 120 * Q)))      # the hand goes away
    # lipstick: the red of the hat band
    hsv = cv2.cvtColor(big, cv2.COLOR_RGB2HSV); lx, ly = 494 * Q, 524 * Q
    e = np.clip(1.25 - np.hypot((xx - lx) / (56 * Q), (yy - ly) / (25 * Q)), 0, .25) * 4
    warm = np.clip((big[..., 0] - big[..., 1] - .155) / .07, 0, 1) * e
    lips = cv2.GaussianBlur(cv2.morphologyEx(warm, cv2.MORPH_CLOSE, np.ones((11, 11))), (0, 0), 2.2)[..., None]
    lum = big.mean(-1, keepdims=True); lipc = np.clip(np.concatenate([lum * 1.02 + .02, lum * .10, lum * .13], -1), 0, 1)
    big = big * (1 - .92 * lips) + lipc * .92 * lips
    g = big * A[..., None] + np.array([0, .62, 0]) * (1 - A[..., None])
    Image.fromarray((g * 255).astype(np.uint8)).save(f'{W}/src.png')
    # relief: depth of the still, on neutral grey
    n = big * A[..., None] + .25 * (1 - A[..., None]); i = cv2.resize(n.astype(np.float32), (518, 518), interpolation=cv2.INTER_AREA)
    d = S('depth').run(None, {'pixel_values': ((i - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    d = cv2.resize(d, (1440, 1320), interpolation=cv2.INTER_CUBIC); np.save(f'{W}/depth.npy', d.astype(np.float32)); print('depth', d.min(), d.max())
    v = (d - d.min()) / (d.max() - d.min()); Image.fromarray((np.hstack([g, np.repeat(v[..., None], 3, 2)]) * 255).clip(0, 255).astype(np.uint8)).save(f'{W}/look_src.jpg')


class LP:
    def __init__(s, rig):
        src = np.array(Image.open(f'{W}/src.png')); cx, cy, side = RIG[rig]; k = 512 / side
        s.fe, s.me, s.gen, s.st = [S('live_portrait_' + n) for n in ('feature_extractor', 'motion_extractor', 'generator', 'stitcher')]
        s.A = np.array([[k, 0, -(cx - side / 2) * k], [0, k, -(cy - side / 2) * k]], np.float32)
        c = cv2.warpAffine(src, s.A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        i = cv2.resize(c, (256, 256), interpolation=cv2.INTER_AREA).astype(np.float32).transpose(2, 0, 1)[None] / 255
        s.f = s.fe.run(None, {'input': i})[0]; o = s.me.run(None, {'input': i}); s.p, s.y, s.r = [float(np.ravel(v)[0]) for v in o[:3]]
        s.sc, s.t, s.e, s.k = o[3:7]; s.t = s.t.copy(); s.t[:, 2] = 0; s.src = s.kp({})

    def rot(s, m): return Ro.from_euler('xyz', [s.p + m.get('dp', 0), s.y + m.get('dy', 0), s.r + m.get('dr', 0)], degrees=True).as_matrix()

    def kp(s, m):
        t = s.t + np.array([[m.get('tx', 0), m.get('ty', 0), 0]], np.float32)
        return (s.sc * m.get('ds', 1) * (s.k[0] @ s.rot(m).T.astype(np.float32) + s.e[0] + ex(m)) + t)[None].astype(np.float32)

    def run(s, m):
        a = s.kp(m); kd = s.st.run(None, {'source': a, 'target': s.src})[0].reshape(1, 21, 3).astype(np.float32); s.off = (kd - a)[0].mean(0)
        return np.clip(s.gen.run(None, {'feature_volume': s.f, 'source': kd, 'target': s.src})[0][0].transpose(1, 2, 0), 0, 1)


def ex(m):
    """gx, gy: gaze · lid: closes the eyes · wink · brow · smile · a, e, w: mouth shapes"""
    d = np.zeros((21, 3), np.float32); g = lambda k: m.get(k, 0)
    gx, gy, b, wk, br, sm, a, e, w = [g(k) for k in ('gx', 'gy', 'lid', 'wink', 'brow', 'smile', 'a', 'e', 'w')]; b = -b
    k1, k2 = (.0007, .001) if gx > 0 else (.001, .0007); d[11, 0] += gx * k1; d[15, 0] += gx * k2; d[11, 1] -= gy * .001; d[15, 1] -= gy * .001; b -= gy / 2
    d[11, 1] -= b * .001; d[13, 1] += b * .0003; d[15, 1] -= b * .001; d[16, 1] += b * .0003
    d[11, 1] += wk * .001; d[13, 1] -= wk * .0003; d[17, 0] += wk * .0003; d[17, 1] += wk * .0003; d[3, 1] -= wk * .0003
    if br > 0: d[1, 1] += br * .001; d[2, 1] -= br * .001
    else: d[1, 0] -= br * .001; d[2, 0] += br * .001; d[1, 1] += br * .0003; d[2, 1] -= br * .0003
    d[20, 1] -= sm * .01; d[14, 1] -= sm * .02; d[17, 1] += sm * .0065; d[17, 2] += sm * .003; d[13, 1] -= sm * .00275; d[16, 1] -= sm * .00275; d[3, 1] -= sm * .0035; d[7, 1] -= sm * .0035
    d[19, 1] += a * .001; d[19, 2] += a * .0001; d[17, 1] -= a * .0001; d[20, 2] -= e * .001; d[20, 1] -= e * .001; d[14, 1] -= e * .001
    d[14, 1] += w * .001; d[3, 1] -= w * .0005; d[7, 1] -= w * .0005; d[17, 2] -= w * .0005
    return d


def sheet():
    i, n = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1); rig = 'TW'[i]
    T = [[{}, dict(lid=10), dict(lid=20), dict(lid=30), dict(gx=12), dict(gy=-12), dict(gy=12), dict(smile=.7), dict(a=50), dict(a=22, e=14), dict(a=30, w=14), dict(a=-10)],
         [{}, dict(dy=16), dict(dy=-16), dict(dp=12), dict(dp=-12), dict(dr=10), dict(wink=22), dict(brow=12), dict(brow=-12), dict(smile=1.2), dict(dp=-18, gy=8), dict(dy=-12, dp=6, gx=10)]][i]
    L = LP(rig); s = Image.new('RGB', (6 * 330, 2 * 330)); print(rig, L.p, L.y, L.r, L.sc, L.t); print(np.round(L.k[0], 2).tolist())
    for j, m in enumerate(T): r = L.run(m); print(m, np.round(L.off, 4)); s.paste(Image.fromarray((r * 255).astype(np.uint8)).resize((330, 330)), (j % 6 * 330, j // 6 * 330))
    s.save(f'{W}/look_sheet{rig}.jpg')


def tex(shot, rig, fps, i=0, n=1):
    """512 px frames → 60 per second, enlarged, as one grey atlas: light of the skin (1536²), matte and red (768²), relief nx ny z (384²)"""
    cv2.setNumThreads(1); cx, cy, side = RIG[rig]; k = 512 / side; A = np.array([[k, 0, -(cx - side / 2) * k], [0, k, -(cy - side / 2) * k]], np.float32)
    d = cv2.GaussianBlur(np.load(f'{W}/depth.npy'), (0, 0), 5); face = d[420:700, 560:860]; z = (d - np.median(face)) * 260 / (np.percentile(d, 99.5) - np.percentile(d, 40)); np.clip(z, -260, 260, z)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8; q = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); nm = np.dstack([-gx * q, gy * q, z / 260]).astype(np.float32)
    nm = cv2.warpAffine(nm, A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); ref = cv2.warpAffine(np.array(Image.open(f'{W}/src.png')), A, (512, 512), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    g8 = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0)
    src = sorted(glob.glob(f'{W}/raw/{shot}/*.png')); step = 60 // fps; os.makedirs(f'{W}/tex/{shot}', exist_ok=True); cr = S('clear_reality_x4', 1); yy, xx = np.mgrid[0:512, 0:512].astype(np.float32); box = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1); memo = {}

    def big(f):
        if f in memo: return memo[f]
        a = np.array(Image.open(src[f])); u = cv2.resize(up(cr, a.astype(np.float32) / 255, 512, 8), (1536, 1536), interpolation=cv2.INTER_AREA); r, g, b = u[..., 0], u[..., 1], u[..., 2]; Y = np.linspace(0, 1, 1536, dtype=np.float32)[:, None]
        al = 1 - box(g - np.maximum(r, b), .05, .26); low = .70 if rig == 'W' else .86; al *= 1 - box(b - np.maximum(r, g), .05, .10) * box(Y, low, low + .03); al = np.clip((cv2.GaussianBlur(al, (0, 0), 2.) - .25) / .65, 0, 1)
        m = box(r / (g + .02), 2.6, 4.) * box(r, .10, .2) * box(Y, .5, .55); lum = .62 * r + .30 * g + .08 * b; lum = lum * (1 - m) + (r * .80 + .02) * m
        F = dis.calc(g8(a), g8(ref), None); N = cv2.remap(nm, xx + F[..., 0], yy + F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for o in [o for o in memo if o < f - 1]: del memo[o]
        memo[f] = (np.dstack([lum, al, m]).astype(np.float32), N, g8(a)); return memo[f]

    def warp(I, F, w, h):
        k = w / 512; f = cv2.resize(F, (w, h)) * k; y, x = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(I, x + f[..., 0], y + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    N = len(src); c = range(i * (N - 1) // n, (i + 1) * (N - 1) // n)
    for f in c:
        for j in range(step + (f == N - 2)):
            p = f'{W}/tex/{shot}/{f * step + j:04d}.jpg'
            if os.path.exists(p): continue
            a, b = big(f), big(f + 1)
            if j == 0: I, Nn = a[:2]
            elif j == step: I, Nn = b[:2]
            else:
                w = j / step; F = dis.calc(a[2], b[2], None); G = dis.calc(b[2], a[2], None)
                I = warp(a[0], -w * F, 1536, 1536) * (1 - w) + warp(b[0], -(1 - w) * G, 1536, 1536) * w; Nn = warp(a[1], -w * F, 512, 512) * (1 - w) + warp(b[1], -(1 - w) * G, 512, 512) * w
            o = np.zeros((1920, 2304), np.float32); o[:1536, :1536] = I[..., 0]; o[:768, 1536:] = cv2.resize(I[..., 1], (768, 768), interpolation=cv2.INTER_AREA); o[768:1536, 1536:] = cv2.resize(I[..., 2], (768, 768), interpolation=cv2.INTER_AREA)
            for t in range(3): o[1536:, t * 384:(t + 1) * 384] = cv2.resize(Nn[..., t], (384, 384), interpolation=cv2.INTER_AREA) * .5 + .5
            cv2.imwrite(p, (o * 255 + .5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == '__main__':
    {'source': source, 'sheet': sheet}.get(sys.argv[1], lambda: __import__('acting').main(sys.argv[1:]))()
