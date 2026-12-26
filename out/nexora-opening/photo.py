"""A picture of Mandy of the site made four times larger and read as a relief. In a folder of its own (one per picture), with NXV_MODELS of the MANDY KIT and M3D = metric3d-vit-large.onnx (onnx-community, CC0):
photo.py up b07 i n   |   photo.py join b07   |   photo.py normals full|top|head   → bust.npz, n_*.npz (then geo.py, strands.py)"""
import sys, glob, os, numpy as np, cv2
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/mt/'); X0, X1 = 330, 950
pic = lambda b: np.array(Image.open(glob.glob(R + b + '.*.webp')[0]).convert('RGBA')).astype(np.float32)[:, X0:X1] / 255
if sys.argv[1] == 'up':
    sys.path.insert(0, os.environ['KIT'] + '/../eighteen-seconds'); import face as f; b, i, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); a = pic(b); al = a[..., 3:]; rgb = (a[..., :3] * al + .03 * (1 - al)).astype(np.float32); H = rgb.shape[0]; T = 149; s = f.S('real_esrgan_x4', 1)
    for y in list(range(0, H, T))[i::n]:
        if os.path.exists(f'up{y}.npy'): continue
        y0, y1 = max(0, y - 12), min(H, y + T + 12); o = f.up(s, rgb[y0:y1], tile=155); np.save(f'up{y}.npy', o[(y - y0) * 4:(min(H, y + T) - y0) * 4].astype(np.float16)); print(y, flush=True)
if sys.argv[1] == 'join':
    y = sorted(int(f[2:-4]) for f in glob.glob('up*.npy')); A = np.concatenate([np.load(f'up{k}.npy') for k in y]).astype(np.float32); a = pic(sys.argv[2]); al = cv2.resize(a[..., 3], (A.shape[1], A.shape[0]), interpolation=cv2.INTER_CUBIC); al = np.clip((cv2.GaussianBlur(al, (0, 0), 2.) - .35) / .4, 0, 1)
    np.savez('bust.npz', rgb=(A * 255).astype(np.uint8), a=(al * 255).astype(np.uint8)); g = A * al[..., None] + .45 * (1 - al[..., None]); Image.fromarray((g * 255).astype(np.uint8)).save('bust.png'); os.makedirs('f07', exist_ok=True)
    im = A[:1320, 560:2000]; a_ = al[:1320, 560:2000, None]; g = im * a_ * 255 + np.array([0, 158, 0]) * (1 - a_); Image.fromarray(g.clip(0, 255).astype(np.uint8)).save('f07/raw_src.png')
if sys.argv[1] == 'normals':
    import onnxruntime as ort; so = ort.SessionOptions(); so.intra_op_num_threads = 3; s = ort.InferenceSession(os.environ['M3D'], so, providers=['CPUExecutionProvider']); im = np.array(Image.open('bust.png'))
    for k in sys.argv[2:]:
        (x0, y0, x1, y1), W = {'full': ((0, 0, 2480, im.shape[0]), 700), 'head': ((500, 0, 1980, 1320), 980), 'top': ((250, 0, 2230, 1980), 980), 'legs': ((250, 3200, 2230, im.shape[0]), 760)}[k]; H = round(W * (y1 - y0) / (x1 - x0) / 28) * 28; p = cv2.resize(im[y0:y1, x0:x1], (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); o = s.run(None, {s.get_inputs()[0].name: p.transpose(2, 0, 1)[None]}); np.savez(f'n_{k}.npz', **{q.name: v for q, v in zip(s.get_outputs(), o)}); print(k, flush=True)
