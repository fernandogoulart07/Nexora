"""Mandy alive for THE EYES (26/12/2026, the owner on the first cut: "Ela ficou muito estranha e artificial. Coloque algum blur pra disfarçar e dê uma animação"). A lit statue looks like a doll however fine it is, so her
picture itself moves now: the fine photograph (paint.py) is animated frame by frame with the machinery of the MANDY KIT (LivePortrait + GFPGAN + drawn lids), and the 3D model only tells how each lamp falls on her.
S = work folder, KIT = out/mandy-kit; NXV_MODELS, NXV_OV as there; NXV_WORK = $S/f2w
  python alive.py src            the photograph on green → f2w/src.png          python alive.py lights       hero.npz → f2w/lights.npz, every lamp as a map that can be bent along with her
  python alive.py gen i n [k]    her frames, 60 a second (every k-th first) → f2w/fr/%04d.png + .npy (the points of the face)"""
import sys, os, json, numpy as np, cv2
S = os.environ.get('S', '.'); W = os.environ.get('NXV_WORK', S + '/f2w'); HERE = os.path.dirname(os.path.abspath(__file__)); f32 = np.float32; RG = (704, 640, 940); FPS, DUR = 60, 6.6
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(f32)
def sm(t, a, b): k = np.clip((t - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
KEY = np.array([[-.3, 13., 8.5, 4.5], [.70, 12., 7.5, 4.2], [1.15, 10.5, 4.5, 3.4], [1.92, 8., 2.6, 2.4], [2.40, 2.0, 1.2, -.2], [2.95, -2.6, -.9, -1.9], [3.55, -1.6, -.2, -1.7], [3.95, 3.0, 1.6, .4], [5.20, -4.4, 1.9, -2.3], [5.85, -1.0, .4, -1.2], [6.9, -.2, .6, -.6]])
def act(t):
    """what she does at t: the head follows the eyes, the eyes lead by a little, nothing is ever quite still"""
    from scipy.interpolate import PchipInterpolator as Pc
    dy, dp, dr = Pc(KEY[:, 0], KEY[:, 1:])(t); n = lambda a, b, c: np.sin(t * a + c) * .6 + np.sin(t * b + c * 2.3) * .4; dy += .35 * n(2.1, 5.3, .4); dp += .30 * n(1.7, 4.7, 1.9); dr += .22 * n(1.3, 3.9, 3.1)
    op = .60 * sm(t, .72, .98) + .40 * sm(t, 1.02, 1.36); bl = 0.
    for b, d in ((1.95, .30), (5.32, .32)):                                                          # a blink: down fast, up slower
        k = (t - b) / d
        if 0 < k < 1: bl = max(bl, sm(k, 0, .32) * (1 - sm(k, .42, 1.)))
    hd = lambda a, b, c, d: sm(t, a, b) * (1 - sm(t, c, d)); pen = np.clip((t - 3.62) / 1.6, 0, 1); wr = hd(3.56, 3.70, 5.34, 5.46)                      # 0..1 along the name; looking at it
    ax = .78 * dy * (1 - .5 * wr) + (-3 + 6 * sm(t, 1.15, 1.95)) * hd(1.05, 1.2, 1.98, 2.06) + (-17 + 34 * pen) * wr; ay = .5 * dp - 10. * wr
    m = dict(dy=dy, dp=dp, dr=dr, ax=ax, ay=ay, smile=-.10 + .10 * sm(t, 1., 1.5) + .19 * sm(t, 2.55, 3.45) - .08 * wr + .08 * sm(t, 5.4, 6.1), brow=2.4 * hd(1.0, 1.3, 1.6, 2.0) + 3.0 * hd(2.35, 2.75, 3.0, 3.6) + .8, ty=.0045 * np.sin(2 * np.pi * t / 3.3), ds=1 + .003 * np.sin(2 * np.pi * t / 3.3 + 1))
    v = np.clip(1 - op + bl, 0, 1); return {k: float(x) for k, x in dict(m, kl=v, kr=v).items()}
# px of her frames (1024) → px of the site (geo)
g_of = lambda x, y: ((x * RG[2] / 1024 + RG[0] - RG[2] / 2 + 560) * .375, (y * RG[2] / 1024 + RG[1] - RG[2] / 2 - 57) * .375); PPG = 1024 / RG[2] / .375; O = g_of(0., 0.)
if __name__ == '__main__':
    c = sys.argv[1]; os.makedirs(W + '/fr', exist_ok=True)
    if c == 'src':
        B = np.load(S + '/m/bust.npz'); rgb, a = B['rgb'][:1400].astype(f32) / 255, B['a'][:1400].astype(f32) / 255; b = cv2.resize(cv2.imread(S + '/hd/f2.png')[..., ::-1].astype(f32) / 255, (680, 680), interpolation=cv2.INTER_AREA)
        r = np.clip(np.minimum(np.arange(680), 679 - np.arange(680)) / 60, 0, 1); w = np.minimum.outer(r, r).astype(f32); w = (w * w * (3 - 2 * w))[..., None]; rgb[300:980, 924:1604] = rgb[300:980, 924:1604] * (1 - w) + b * w
        a = np.clip(cv2.GaussianBlur(a, (0, 0), 1.6) * 1.9 - .92, 0, 1)[..., None]; o = np.zeros((1320, 1440, 3), f32) + [0, .55, 0]; q = rgb * a + np.array([0, .55, 0], f32) * (1 - a); o[57:] = q[:1263, 560:2000]; cv2.imwrite(W + '/src.png', (o[..., ::-1] * 255).clip(0, 255).astype(np.uint8))
    if c == 'gen':
        os.environ['RG'] = str(RG); i, n = int(sys.argv[2]), int(sys.argv[3]); k = int(sys.argv[4]) if len(sys.argv) > 4 else 1; sys.argv = sys.argv[:1]; sys.path.insert(0, HERE + '/..'); from face07 import F7
        L = F7('M'); N = int(DUR * FPS); J = [None] * (i == 0) + list(range(0, N, k))[i::n]
        for j in J:
            p = f'{W}/fr/' + ('rest' if j is None else f'{j:04d}')
            if os.path.exists(p + '.npy'): continue
            im = L.frame({} if j is None else act(j / FPS)); cv2.imwrite(p + '.png', (im[..., ::-1] * 255).round().astype(np.uint8)); np.save(p + '.npy', L.pts)
    if c == 'lights':                                                                               # each lamp: how much of the photograph's own light it gives to every part of the skin (soft), and the hair as it lights it
        from PIL import Image
        Z = np.load(S + '/hd/hero.npz'); M = np.load(S + '/hd/model.npz'); k0 = Z['a'].shape[1] / 344.; N = 1024; T = lambda q, x0, y0: np.array([[q / PPG, 0, (O[0] - x0) * q], [0, q / PPG, (O[1] - y0) * q]], f32); fl = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
        at = lambda a, q, x0, y0, b=cv2.BORDER_REPLICATE: cv2.warpAffine(cv2.GaussianBlur(a.astype(f32), (0, 0), max(.01, .38 * q / PPG)) if q > 1.2 * PPG else a.astype(f32), T(q, x0, y0), (N, N), flags=fl, borderMode=b)
        q, x0, y0 = int(M['q']), float(M['x0']), float(M['y0']); hair = at(M['mk'][..., 6], q, x0, y0) / 255; skin = at(M['skin'], q, x0, y0) / 255; rel = cv2.GaussianBlur(at(float(M['z0']) - M['z'], q, x0, y0), (0, 0), 5.); R0 = lin(cv2.imread(W + '/fr/rest.png')[..., ::-1].astype(f32) / 255)
        green = np.clip((R0[..., 1] - R0[..., [0, 2]].max(2)) / .06, 0, 1); keep = cv2.erode(np.clip(1 - hair * 1.3, 0, 1) * (1 - green), np.ones((5, 5)))[..., None]; b = lambda v, z: cv2.GaussianBlur(v, (0, 0), z); o = dict(rel=rel.astype(np.float16), hair=(hair * 255).astype(np.uint8), rest=R0.astype(np.float16)); half = lambda v: cv2.resize(v, (N // 2, N // 2), interpolation=cv2.INTER_AREA)
        for n in Z.files:
            if n in 'za': continue
            l = at(Z[n], k0, 296., 17.5, cv2.BORDER_CONSTANT); num, den = b(l * keep, 3.2) + .02 * b(l * keep, 14.) + 1e-4 * b(l * keep, 60.), b(R0 * keep, 3.2) + .02 * b(R0 * keep, 14.) + 1e-4 * b(R0 * keep, 60.); r = num / (den + 1e-7); o['s_' + n] = half(np.clip(r, 0, 30)).astype(np.float16); o['h_' + n] = np.clip(l, 0, 60).astype(np.float16)
        np.savez(W + '/lights.npz', **o); print('lights', len(o))
