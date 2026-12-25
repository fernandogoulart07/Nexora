"""Her mouth for any recording, in any language (25/12/2026, the owner: "voce tambem fara um trabalho de sincronizar as falas com a boca da mandy para nao ficar estranho"). Before, a line needed a clip of
its own: minutes of work each, only in English. Now there is one sheet with the shapes her mouth takes when she talks, taken from the same model and the same light as the clips, and for each recording only
the number of the shape at every thirtieth of a second. The page (scripts/mandy_files_act.js) lays the shape on her face, wherever her head is, by the clock of the sound. A new line costs a few seconds.
    python3 lips.py hear [n i]     every recording of the page that was not heard yet (move.py listens: the lips of somebody who says it) → $NXV_WORK/lips/*.npy
    python3 lips.py shapes [K]     the K shapes that say them all best → shapes.npy (then: acting.py gen/tex/poses mouths · loop.js mouths: the sheet, one shape a picture)
    python3 lips.py track [CLIP…]  where the mouth is in every picture of the clips, and how much light falls on it → $NXV_WORK/lips/track.json
    python3 lips.py write          assets/noir/lips.*.webp + data/mandy_lips.json
    python3 lips.py words          NEW RECORDINGS (after scripts/mandy_tts.py en | pt): hears them and adds only their letters to data/mandy_lips.json; needs the models of Ditto, not the clips. Then the build."""
import glob, hashlib, io, json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(f'{D}/../..'); sys.path[:0] = [D, f'{D}/../mandy-kit', f'{R}/scripts']
W = os.environ['NXV_WORK']; L = f'{W}/lips'; os.makedirs(L, exist_ok=True); SHAPES = f'{D}/shapes.npy'
LIP = [6, 12, 14, 17, 19, 20]; FPS = 30
# how much each handle shows on her face: what opens the mouth, what pulls the corners, what purses the lips
MOOD = 'neutral:.5,contempt:.25,happy:.25'
smooth = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(np.clip((t - a) / (b - a), 0, 1))


def said():
    """{name: words} of the recordings the page can play: 'd54c0ecc' in English, 'pt_…' in Portuguese"""
    import mandy_files as mf, dev_lines as dl; from mandy_tts import vk; man = json.load(open(f'{R}/data/voice_lines.json')); o = {}
    T = {l: [i[0] for v in g.values() for i in v] + list(dl.texts(l)) for l, g in mf.lines().items()}
    for l, x in T.items():
        f = {k: v for g in ('files', 'dv', 'mf') for k, v in man.get(l, {}).get(g, {}).items()}
        for w in x:
            p = f.get(vk(w))
            if p and os.path.exists(f'{R}/{p}'): o[('pt_' if l == 'pt' else '') + os.path.basename(p).split('.')[0]] = w
    return o


def hear(h):
    """the handles of the lips, 30 times a second of the recording, shut when she does not speak"""
    p = f'{L}/{h}.npy'
    if os.path.exists(p): return np.load(p)
    from move import hear as ear, play; from align import wav; from perform import cubic; x = wav(h); n = f'{W}/move/lip_{h}.npz'
    if os.path.exists(n): e = np.load(n)['e'].astype(float)
    else: e = play(ear(x), MOOD, 1)[0][0].astype(float); np.savez(n, e=e.astype(np.float32))
    q = np.array([np.sqrt((x[i * 640:i * 640 + 640] ** 2).mean() + 1e-12) for i in range(len(e))]); m = q < q.max() * .012; m &= np.r_[True, m[:-1]]; e = e - (e[m].mean(0) if m.sum() > 3 else e[np.argsort(q)[:5]].mean(0))
    # where there is a voice
    v = np.abs(x[:len(x) // 160 * 160]).reshape(-1, 160).max(1); s = np.where(v > .035 * v.max())[0] / 100; t = np.arange(int(np.ceil(len(x) / 16000 * FPS)) + 1) / FPS; k = smooth(t, s[0] - .20, s[0] - .02) * (1 - smooth(t, s[-1] + .04, s[-1] + .27))
    for a, b in zip(s, s[1:]):
        if b - a > .42: k *= 1 - smooth(t, a + .04, a + .2) * (1 - smooth(t, b - .2, b - .02))      # a pause: the lips meet
    E = cubic(e, (t + .03) * 25)[:, LIP] * 1.16; d = np.maximum(E[:, 4, 1] - E[:, 5, 1], 1e-6); E[:, :, 1] *= (np.where(d < .038, d, .038 + .026 * np.tanh((d - .038) / .026)) / d)[:, None]; E *= k[:, None, None]; np.save(p, E.astype(np.float32)); return E


def path(E, S, stay=.10):
    """the shape of every picture: the nearest one, but not a new one for nothing"""
    X, Y = E.reshape(len(E), -1), S.reshape(len(S), -1); c = np.linalg.norm(X[:, None] - Y[None], axis=2); u = np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)) + 1e-9; J = np.linalg.norm(Y[:, None] - Y[None], axis=2); A = stay * J + .15 * u * (J > 0); C = c[0].copy(); B = np.zeros(c.shape, int)
    for i in range(1, len(c)): z = C[:, None] + A; B[i] = z.argmin(0); C = z.min(0) + c[i]
    o = [int(C.argmin())]
    for i in range(len(c) - 1, 0, -1): o.append(int(B[i][o[-1]]))
    return o[::-1]


# ---- where the mouth is in the pictures of the page (720 × 690: mandy_noir.frame)
BOX = (296, 306, 132, 104)                                # the piece of the sheet, in the picture of the pose they all share: left, top, width, height
def eye(im, q=None, M=[None]):
    """203 points of the face. q: where they were in the picture before"""
    import cv2, onnxruntime as ort
    if M[0] is None: so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('TH', 4)); M[0] = ort.InferenceSession(os.environ['NXV_MODELS'] + '/landmark.onnx', so, providers=['CPUExecutionProvider'])
    c, k = ((360, 305), 1.) if q is None else (q[[0, 12, 24, 36, 48, 66]].mean(0) + [0, 6], 224 / (np.linalg.norm(q[[0, 12]].mean(0) - q[[24, 36]].mean(0)) * 2.7)); T = np.array([[k, 0, 112 - c[0] * k], [0, k, 112 - c[1] * k]], np.float32)
    a = np.clip((im[..., :3].astype(np.float32) / 255) ** .8, 0, 1); return (M[0].run(None, {'input': cv2.warpAffine(a, T, (224, 224), flags=cv2.INTER_AREA).transpose(2, 0, 1)[None]})[2].reshape(-1, 2) * 224 - T[:, 2]) / k


def points(A): 
    o = []
    for a in A: q = eye(a, o[-1] if o else None); o.append(eye(a, q) if not o else q)
    return np.stack(o)


MASK = (.50, .54, .39, .44)                              # the soft oval inside the piece: centre and radii (parts of its width and height)
Q = (1 / 1000, 1 / 1000, 1 / 10, 1 / 1000, 1 / 1000, 1 / 10, 1 / 100, 1 / 100, 1 / 100, 1 / 100, 1 / 100); STEP = 2     # the numbers of a picture are kept small and whole; one picture in two
BUSY = {'doze': [[.2, 4.55]], 'laugh': [[.27, 2.63]]}     # asleep: nothing is said; the laugh has a mouth of its own
COVER = .11                                               # above this difference a hand or the cup is before the mouth (they give .15 and more; a turned head at most .10, and the mouth still sits well)
def oval():
    y, x = np.mgrid[0:BOX[3], 0:BOX[2]] + .5; r = (np.abs((x / BOX[2] - MASK[0]) / MASK[2]) ** 2.4 + np.abs((y / BOX[3] - MASK[1]) / MASK[3]) ** 2.4) ** (1 / 2.4); k = np.clip((r - .78) / .22, 0, 1); return (1 - k * k * (3 - 2 * k)).astype(np.float32)


def lay(im, cell, A, g=(1, 1, 1, 0, 0), k=1.):
    """what the page does: a piece of the sheet laid on a picture. A: a b x c d y (from the middle of the piece) · g: the light: red, green, blue, more to the right, more below"""
    import cv2; X, Y, w, h = BOX; cx, cy = X + w / 2, Y + h / 2; a, b, x, c, d, y = A; T = np.array([[a, b, cx + x - a * w / 2 - b * h / 2], [c, d, cy + y - c * w / 2 - d * h / 2]], np.float32); f = lambda v: cv2.warpAffine(v, T, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
    m = f(oval())[..., None] * k; o = im.astype(np.float32).copy(); o[..., :3] = o[..., :3] * (1 - m) + np.minimum(f(cell.astype(np.float32) * slope(*g[3:])) * np.array(g[:3], np.float32), 255) * m; return o


def slope(p, q): y, x = np.mgrid[0:BOX[3], 0:BOX[2]]; return (1 + p * ((x + .5) / BOX[2] * 2 - 1) + q * ((y + .5) / BOX[3] * 2 - 1)).astype(np.float32)[..., None]


def track(k, ref=None):
    import cv2, mandy_noir as N; cv2.setNumThreads(1); X, Y, w, h = BOX; r = N.frame(ref or N.frames('mouths')[0]); q0 = eye(r, eye(r)); A = [N.frame(p) for p in N.frames(k)]; P = points(A); I = np.r_[48:108, 112:138, 186:197, 199:203]; wt = np.r_[np.ones(60), np.full(26, .6), np.ones(15)]; c = np.array([X + w / 2, Y + h / 2])
    B = np.c_[q0[I] - c, np.ones(len(I))] * wt[:, None]; M = np.stack([np.linalg.lstsq(B, (p[I] - c) * wt[:, None], rcond=None)[0].T.reshape(-1) for p in P]); g = np.exp(-.5 * (np.arange(-4, 5) / 1.1) ** 2); g /= g.sum(); M = np.stack([np.convolve(np.pad(v, 4, 'edge'), g, 'valid') for v in M.T], 1)
    cell = r[Y:Y + h, X:X + w, :3]; one = np.ones_like(cell) * 255; G, E = [], []; U = [np.repeat(((slope(*z) - 1) * 100 + 128).clip(0, 255), 3, 2) for z in ((1, 0), (0, 1))]
    for a, m, p in zip(A, M, P):
        z = np.zeros_like(a); b = lambda i: cv2.GaussianBlur(i, (0, 0), 6); v = lay(z, one, m)[..., :1] / 255; s_ = lay(z, cell, m)[..., :3]; f = a[..., :3].astype(np.float32) * v; u = [(lay(z, q, m)[..., :1] / np.maximum(v, .01) - 128) / 100 for q in U]; at = v[..., 0] > .3
        S_, F_ = b(s_).mean(-1), b(f).mean(-1); D = np.stack([S_[at], (S_ * u[0][..., 0])[at], (S_ * u[1][..., 0])[at]], 1); q = np.linalg.solve(D.T @ D + np.diag([0, 1, 1]) * (S_[at] ** 2).sum() * .02, D.T @ F_[at]); gx, gy = np.clip(q[1:] / max(q[0], .1), -.45, .45)
        s_ = s_ * (1 + gx * u[0] + gy * u[1]); ga = f.sum((0, 1)) / (s_.sum((0, 1)) + 1); ga = ga.mean() + .4 * (ga - ga.mean()); G.append([*ga, gx, gy]); e = np.abs(b(f) - b(s_ * ga)).mean(-1); E.append(float((e * v[..., 0]).sum() / (f.mean(-1).sum() + 1)))
    return k, M, np.array(G), np.array(E)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:]
    if cmd == 'hear':
        n, i = (int(a[0]), int(a[1])) if a else (1, 0); H = sorted(said())[i::n]
        for h in H: print(h, hear(h).shape, flush=True)
    ch = lambda i: chr(i + 35 + (i + 35 >= 92)); J_ = f'{R}/data/mandy_lips.json'
    if cmd == 'words':
        o = json.load(open(J_)); S = np.load(SHAPES); T = said(); o['s'] = {q.split('_')[-1]: o['s'].get(q.split('_')[-1]) or ''.join(ch(i) for i in path(hear(q), S)).rstrip('#') + '#' for q in sorted(T)}; json.dump(o, open(J_, 'w'), separators=(',', ':')); print(len(T), 'recordings')
    if cmd == 'shapes':
        K = int((a + ['128'])[0]); X = np.concatenate([hear(h) for h in sorted(said())]); X = X[np.abs(X).max((1, 2)) > 1e-3].reshape(-1, 18); r = np.random.default_rng(4)
        C = [np.zeros(18)]; d = np.linalg.norm(X, axis=1)
        for _ in range(K - 1): p = X[r.choice(len(X), p=d ** 2 / (d ** 2).sum())]; C.append(p); d = np.minimum(d, np.linalg.norm(X - p, axis=1))
        C = np.array(C)
        for _ in range(40):
            g = np.linalg.norm(X[:, None] - C[None], axis=2).argmin(1)
            for j in range(1, K):
                if (g == j).any(): C[j] = X[g == j].mean(0)      # 0 stays the shut mouth
        C = C[np.argsort(np.where(np.arange(K) == 0, -9, C[:, 13] - C[:, 16]))]; e = np.linalg.norm(X[:, None] - C[None], axis=2).min(1); print('pictures', len(X), 'error', e.mean().round(4), 'of', np.linalg.norm(X, axis=1).mean().round(4)); np.save(SHAPES, C.reshape(K, 6, 3).astype(np.float32))
    if cmd == 'track':
        import acting, mandy_noir as N; from multiprocessing import Pool; os.environ['TH'] = '1'; ks = a or [k for k in acting.SHOTS if k != 'mouths']; J = f'{L}/track.json'; o = json.load(open(J)) if os.path.exists(J) else {}
        with Pool(int(os.environ.get('NP', 4))) as p:
            for k, M, G, E in p.imap_unordered(track, ks):
                bad = E > COVER; b = [list(x) for x in BUSY.get(k, [])]; f = 0
                while f < len(bad):
                    if bad[f]:
                        e = f
                        while e < len(bad) and bad[e]: e += 1
                        b.append([round(max(0, f - 2) / 30, 2), round((e + 2) / 30, 2)]); f = e
                    f += 1
                b.sort(); j = []
                for x in b:
                    if j and x[0] - j[-1][1] < .25: j[-1][1] = max(j[-1][1], x[1])
                    else: j.append(x)
                ok = ~bad; t = np.arange(len(G)); G = np.clip(np.stack([np.interp(t, t[ok], v[ok]) for v in G.T], 1) if ok.any() else G * 0 + [1, 1, 1, 0, 0], -.45, 1.8); o[k] = dict(M=M.round(5).tolist(), G=G.round(4).tolist(), b=j); print(k, len(E), 'worst', E.max().round(3), 'middle', np.median(E).round(3), 'light', G.min().round(2), G.max().round(2), 'busy', j, flush=True)
        json.dump(o, open(J, 'w'))
    if cmd == 'write':
        import acting, mandy_noir as N; from PIL import Image; S = np.load(SHAPES); K = len(S); assert K <= 90, 'one letter each'; C = 10; X, Y, w, h = BOX; F = N.frames('mouths')[:K]; assert len(F) == K, (len(F), K)
        im = Image.new('RGB', (C * w, -(-K // C) * h)); [im.paste(Image.fromarray(N.frame(p)[Y:Y + h, X:X + w, :3]), (i % C * w, i // C * h)) for i, p in enumerate(F)]; b = io.BytesIO(); im.save(b, 'WEBP', quality=88, method=6); u = N.save(b.getvalue(), 'lips', 'webp'); s = {}
        for q in sorted(said()): s[q.split('_')[-1]] = ''.join(ch(i) for i in path(hear(q), S)).rstrip('#') + '#'
        T = json.load(open(f'{L}/track.json')); I = np.array([1, 0, 0, 0, 1, 0]); m = {k: dict(m=np.rint(np.c_[np.array(t['M']) - I, np.array(t['G'])][np.r_[0:len(t['M']) - 1:STEP, len(t['M']) - 1]] / np.array(Q)).astype(int).reshape(-1).tolist(), **({'b': t['b']} if t['b'] else {})) for k, t in T.items() if k in acting.SHOTS}
        any_ = ''.join(v for k, v in sorted(s.items()) if 40 < len(v) < 130)[:900]
        json.dump(dict(u=u, n=K, c=C, b=BOX, m=MASK, k=STEP, q=Q, any=any_, s=s, t=m), open(J_, 'w'), separators=(',', ':')); print(u, os.path.getsize(f'{R}/{u}') // 1024, 'KB', len(s), 'recordings', len(m), 'clips', os.path.getsize(J_) // 1024, 'KB')
