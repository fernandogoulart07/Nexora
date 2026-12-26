"""The relief of Mandy, so that light can fall on her: from each picture of her (idle/NNN.jpg: colour over mask; still.png) a map of where the surface looks → $NXV_WORK/nrm/NNN.jpg, still.jpg.
Red and green = the direction (x right, y down), blue = how near the edge.   NXV_WORK=… python3 normals.py"""
import glob, os, sys
import cv2, numpy as np
from multiprocessing import Pool
W = os.environ['NXV_WORK']; os.makedirs(W + '/nrm', exist_ok=True); cv2.setNumThreads(1); g = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def relief(rgb, a):
    m = (a > .5).astype(np.uint8); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); h = np.zeros_like(d)
    for R, k in ((14, 1.0), (38, 1.0), (86, .9)): q = np.clip(d / R, 0, 1); h += k * R * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1))          # a body is round
    h = g(h, 6.) * .66; l = rgb.astype(np.float32).mean(2) / 255; w = np.maximum(g(a, 7), .02); f = (l * a); low = g(f, 7) / w; det = np.clip((g(f, 1.1) / np.maximum(g(a, 1.1), .02) - low), -.16, .16) * a; y = np.arange(len(a))[:, None] / len(a); h += det * np.where(y < .150, 2.0, np.where(y > .54, 3.0, 9.0)).astype(np.float32)                                                        # folds, hair and the face
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; n = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * n, -gy * n; e = np.exp(-d / 9.)
    out = np.stack([e, ny * .5 + .5, nx * .5 + .5], 2); near = cv2.dilate(out.astype(np.float32), np.ones((9, 9))); out = np.where(m[..., None] > 0, out, near); return (np.clip(out, 0, 1) * 255).astype(np.uint8)
def one(p):
    o = W + '/nrm/' + ('still' if 'still' in p else os.path.basename(p)[:-4]) + '.jpg'
    if os.path.exists(o) and '-f' not in sys.argv: return
    im = cv2.imread(p, -1)
    if 'still' in p: rgb, a = im[..., :3], im[..., 3].astype(np.float32) / 255
    else: rgb, a = im[:1100], np.clip((im[1100:, :, 1].astype(np.float32) / 255 - .22) / .56, 0, 1)
    cv2.imwrite(o, relief(rgb, a), [cv2.IMWRITE_JPEG_QUALITY, 94, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
with Pool(4) as p: p.map(one, [W + '/still.png'] + sorted(glob.glob(W + '/idle/*.jpg'))[:270], 8)
