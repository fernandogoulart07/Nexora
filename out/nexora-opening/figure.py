"""Her whole figure: the large bust (bust.npz of b07) and, from the thighs down, the full length picture of the site (p8, the same photograph) enlarged to the same size.   figure.py BUST.npz   → bust.npz, bust.png here"""
import sys, glob, os, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/'); from PIL import Image
B = np.load(sys.argv[1]); rgb, a = B['rgb'].astype(np.float32) / 255, B['a'].astype(np.float32) / 255; p = np.array(Image.open(glob.glob(R + 'p8.*.webp')[0]).convert('RGBA')).astype(np.float32) / 255; pa = p[..., 3]; pp = p[..., :3] * p[..., 3:]
t = cv2.resize(rgb * a[..., None], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)[:860]; best = (0,)
for s in np.arange(.700, .726, .001):
    q = cv2.resize(t, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); r = cv2.matchTemplate(pp.astype(np.float32), q.astype(np.float32), cv2.TM_CCOEFF_NORMED); m = float(r.max())
    if m > best[0]: best = (m, s, np.unravel_index(r.argmax(), r.shape))
print(best); m, s, (oy, ox) = best; K = 4 / s; H = int((1092 - oy) * K / 8) * 8; W = rgb.shape[1]; T = np.array([[K, 0, -ox * K], [0, K, -oy * K]], np.float32); wa = lambda x: cv2.warpAffine(x.astype(np.float32), T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
q, qa = wa(p[..., :3] * pa[..., None]), np.clip((cv2.GaussianBlur(wa(pa), (0, 0), 2.4) - .4) / .35, 0, 1); q = q / np.maximum(cv2.GaussianBlur(wa(pa), (0, 0), .8), .05)[..., None]; q = np.clip(q + .5 * (q - cv2.GaussianBlur(q, (0, 0), 6)), 0, 1)
k = np.clip((np.arange(H) - 3380) / 120, 0, 1)[:, None]; A, C = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32); n = rgb.shape[0]; A[:n], C[:n] = a, rgb; A = A * (1 - k) + qa * k; C = C * (1 - k[..., None]) + q * k[..., None]
np.savez('bust.npz', rgb=(C.clip(0, 1) * 255).astype(np.uint8), a=(A * 255).astype(np.uint8)); g = C * A[..., None] + .45 * (1 - A[..., None]); Image.fromarray((g.clip(0, 1) * 255).astype(np.uint8)).save('bust.png'); print(H, 'soles at geo', np.flatnonzero((A > .5).any(1))[-1] * .375)
