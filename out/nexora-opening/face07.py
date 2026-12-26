"""The living face of the Mandy of the site (picture b07), with the machinery of the MANDY KIT (LivePortrait + GFPGAN + drawn lids) set to this picture.
KIT=folder of out/mandy-kit; NXV_WORK must hold src.png.   face07.py lab OUT.jpg 'dict(…)' …   |  face07.py gen DIR i n   (frames listed in DIR/plan.json)"""
import os, sys, json, numpy as np, cv2
KIT = os.environ['KIT']; sys.path[:0] = [KIT, KIT + '/../eighteen-seconds']; W = os.environ['NXV_WORK']
from PIL import Image
import importlib.util
import lids, eyes
P7 = json.load(open(f'{W}/marks.json')) if os.path.exists(f'{W}/marks.json') else None
if P7:
    for e in 'lr': lids.EYE[e] = [tuple(p) for p in P7['eye'][e]]; eyes.IR[e] = tuple(P7['iris'][e])
sys.argv, av = sys.argv[:1], sys.argv
_s = importlib.util.spec_from_file_location('kitface', KIT + '/face.py'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); sys.argv = av
RG = eval(os.environ.get('RG', '(704, 604, 600)')); K.f18.RIG['M'] = RG; K.RIG['M'] = RG
if P7: K.PT = np.array(P7['pt'], np.float32)
class F7(K.Face):
    def paint(s, im, p): return im                                                                    # her own lips
    def lash(s, im, *a): return im
if __name__ == '__main__':
    if av[1] == 'marks':
        import onnxruntime as ort; im = np.array(Image.open(f'{W}/src.png')).astype(np.float32) / 255; lm = K.S('landmark'); pt = np.array([[600, 518], [808, 518], [713, 639], [616, 716], [797, 713]], float); c = pt.mean(0) - [0, 10]; k = 224 / (np.linalg.norm(pt[0] - pt[1]) * 2.7)
        for it in range(3):
            T = np.array([[k, 0, 112 - c[0] * k], [0, k, 112 - c[1] * k]], np.float32); q = (lm.run(None, {'input': cv2.warpAffine(im, T, (224, 224), flags=cv2.INTER_AREA).transpose(2, 0, 1)[None].astype(np.float32)})[2].reshape(-1, 2) * 224 - T[:, 2]) / k; c = q.mean(0) * .5 + c * .5
        np.save(f'{W}/q.npy', q); v = (im * 255).astype(np.uint8)[..., ::-1].copy(); [cv2.circle(v, (int(x), int(y)), 2, (0, 255, 0), -1) for x, y in q]; [cv2.putText(v, str(i), (int(x), int(y)), 0, .32, (0, 255, 255), 1) for i, (x, y) in enumerate(q) if i < 48 or i > 105]; cv2.imwrite(f'{W}/marks.jpg', cv2.resize(v[340:640, 420:840], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
    if av[1] == 'lab':
        L = F7('M'); P = [eval(x) for x in av[3:]]; n = min(4, len(P)); o = Image.new('RGB', (600 * n, 600 * -(-len(P) // n)))
        for i, m in enumerate(P): o.paste(Image.fromarray((L.frame(m) * 255).astype(np.uint8)).crop((120, 160, 904, 944)).resize((600, 600), 3), (i % n * 600, i // n * 600))
        o.save(av[2], quality=93)
    if av[1] == 'gen':                                                                              # the takes, 60 a second: open (the lids go up), smile, look (from the side to the lens)
        ez = lambda t: t * t * (3 - 2 * t); T = {}
        for i in range(27): k = i / 26; o = 1 - (1 - k) ** 2.4; T[f'open{i:02d}'] = dict(kl=max(0., 1 - ez(k) ** .9), kr=max(0., 1 - ez(max(0, k - .015) / .985) ** .9), brow=2.2 * np.sin(np.pi * k) * k, smile=-.12 + .12 * ez(k))
        for i in range(1, 49): k = ez(i / 48); T[f'smile{i:02d}'] = dict(smile=.46 * k, brow=1.6 * k)
        for i in range(17): k = ez(i / 16); T[f'look{i:02d}'] = dict(ax=-13 * (1 - k), ay=-3 * (1 - k), smile=0., kl=.16 * np.sin(np.pi * k), kr=.16 * np.sin(np.pi * k))
        os.makedirs(f'{W}/raw', exist_ok=True); L = F7('M'); i, n = int(av[2]), int(av[3])
        for k in sorted(T)[i::n]:
            p = f'{W}/raw/{k}.png'
            if not os.path.exists(p): Image.fromarray((L.frame(T[k]) * 255).astype(np.uint8)).save(p); np.save(p[:-4] + '.npy', L.pts); print(k, flush=True)
