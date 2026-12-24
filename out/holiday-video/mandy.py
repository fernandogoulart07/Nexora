"""Mandy's own loops of the site (alpha-stacked video) → pictures with transparency at 60 per second, lit by the colour of each film.
The Santa hat (hat.js) follows her head: the head is tracked from the first picture of the loop (optical flow), as the hat of the detective is (scripts/mandy_noir_loops.py).
python3 mandy.py FILM POSE SECONDS[@START] OUT   (FILM warm, cool) → OUT/FILM-POSE/000.webp (1152 × 1064: 260 rows above her for the hat)
python3 mandy.py test POSE T OUT.png  → one picture"""
import json, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); film, pose, sec, out = sys.argv[1], sys.argv[2], float(sys.argv[3].split('@')[0]), f'{sys.argv[4]}/{sys.argv[1]}-{sys.argv[2]}'
TEST = film == 'test'; film = 'warm' if TEST else film; TEST or os.makedirs(out, exist_ok=True); off = float((sys.argv[3] + '@0').split('@')[1])                # 4.2@0.7 = from 0.7 s of the loop on
L = {'warm': ((84, 112, 255), (255, 206, 150)), 'cool': ((70, 105, 255), (226, 232, 255))}[film]                 # light from the left, light from the right
e = json.load(open(ROOT + '/data/mandy_loops.json'))['loops'][pose]['bust']; w, h = e['w'], e['h']
fps = eval(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', f'{ROOT}/{e["avc"]}'], capture_output=True, text=True).stdout.strip())
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/{e["avc"]}', '-t', str(sec + off + .2), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h * 2, w, 3); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def rgba(f):
    f = f.astype(np.float32) / 255; c, a0 = f[:h], f[h:, :, 0]; a = np.clip((a0 - .016) / .968, 0, 1); n = cv2.blur(a, (3, 3)); a = np.clip((a * .4 + n * .6 - .14) / .8, 0, 1)
    s = np.minimum(c / np.maximum(a0, .004)[..., None], 1) * .97; s = np.clip((s - .5) * 1.08 + .5, 0, 1); return np.dstack([s * a[..., None], a])
gy, gx = np.mgrid[0:h, 0:w].astype(np.float32); gray = lambda q: (cv2.cvtColor(np.clip(q[..., :3] + .25 * (1 - q[..., 3:]), 0, 1), cv2.COLOR_BGR2GRAY) * 255).astype(np.uint8)
warp = lambda q, f, k: cv2.remap(q, gx + f[..., 0] * k, gy + f[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def lit(q):
    a = q[..., 3]; o = q[..., :3].copy()
    for (r, g, b), dx in zip(L, (1, -1)):                                                                       # a thin light inside the outline, on the side the colour comes from
        e1 = np.clip(a - cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 9 * dx], [0, 1, 5]]), (w, h), borderMode=cv2.BORDER_REPLICATE), (0, 0), 5), 0, 1); e2 = np.clip(a - cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 34 * dx], [0, 1, 16]]), (w, h), borderMode=cv2.BORDER_REPLICATE), (0, 0), 22), 0, 1)
        k = (e1 * .80 + e2 * .17)[..., None] * a[..., None]; o = 1 - (1 - o) * (1 - np.clip(k * np.float32([b, g, r]) / 255, 0, 1))
    o = np.where(a[..., None] > .004, o / np.maximum(a, .004)[..., None], 0); return (np.dstack([np.clip(o, 0, 1), a]) * 255).round().astype(np.uint8)
# ---- the hat: pose → view, middle of the fur band (x, y), tilt in degrees, half width of the band in pixels, box of the head to follow
UP = 260; HAT = {'wave': ('front', 570, 50, -3, 101, (470, 0, 670, 190)), 'finger_up': ('front', 575, 53, 3, 99, (470, 0, 680, 190)), 'idle': ('front', 578, 46, -2, 100, (470, 0, 680, 170)),
  'thinking': ('left', 600, 46, 8, 101, (510, 0, 700, 190)), 'present': ('right', 552, 47, -8, 103, (460, 0, 660, 180)), 'invite': ('right', 556, 50, -8, 103, (460, 0, 670, 180))}[pose]
hv, hx, hy, hd, hw, hb = HAT; hi = cv2.imread(f'{os.path.dirname(os.path.abspath(__file__))}/data/hat-{hv}.png', -1).astype(np.float32) / 255; hi[..., :3] *= hi[..., 3:]; UN = 1600 / 4.4; hc = (800., 3.1 * UN); sc = hw / (1.2 * UN); hi = cv2.GaussianBlur(hi, (0, 0), .42 / sc)
a0 = np.deg2rad(hd); H0 = np.array([[np.cos(a0) * sc, -np.sin(a0) * sc, 0], [np.sin(a0) * sc, np.cos(a0) * sc, 0], [0, 0, 1]]); H0[:2, 2] = np.array([hx, hy + UP]) - H0[:2, :2] @ np.array(hc)
def track():                                                                                                   # similarity from the first picture to each one
    g = [cv2.cvtColor(F[i, :h], cv2.COLOR_BGR2GRAY) for i in range(len(F))]; m = np.zeros_like(g[0]); x0, y0, x1, y1 = hb; m[max(0, y0 + 70):y1, x0:x1] = 255; p = cv2.goodFeaturesToTrack(g[0], 160, .008, 5, mask=m); M, q = [], p.copy()
    for f in g:
        q2, ok, _ = cv2.calcOpticalFlowPyrLK(g[0], f, p, q.copy(), winSize=(31, 31), maxLevel=3, flags=cv2.OPTFLOW_USE_INITIAL_FLOW); k = ok[:, 0] == 1; t, _ = cv2.estimateAffinePartial2D(p[k], q2[k], ransacReprojThreshold=2.5); t = M[-1] if t is None else t; M.append(t); q = cv2.transform(p, t).astype(np.float32)
    M = np.array(M); n, r = len(M), np.arange(-4, 5); k = np.exp(-(r / 1.7) ** 2 / 2); k /= k.sum(); return np.stack([sum(M[min(max(i + d, 0), n - 1)] * w for d, w in zip(r, k)) for i in range(n)])
TR = track()
def dress(o, t):
    """o: her picture (h rows, straight alpha, 0..255) at the time t of the loop → with the hat, UP rows taller"""
    i = min(int(t), len(TR) - 1); m = TR[i] * (1 - (t - int(t))) + TR[min(i + 1, len(TR) - 1)] * (t - int(t)); m = np.vstack([m, [0, 0, 1]]); up = np.array([[1, 0, 0], [0, 1, UP], [0, 0, 1.]]); A = (up @ m @ np.linalg.inv(up) @ H0)[:2]
    q = np.zeros((h + UP, w, 4), np.float32); q[UP:] = o.astype(np.float32) / 255; q[..., :3] *= q[..., 3:]; ht = cv2.warpAffine(hi, A, (w, h + UP), flags=cv2.INTER_AREA if sc < .5 else cv2.INTER_LINEAR); a = ht[..., 3]
    sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 2], [0, 1, 15]]), (w, h + UP)), (0, 0), 7) * .62; q[..., :3] *= (1 - sh)[..., None]                                   # its shadow on the hair
    for (R_, G_, B_), dx in zip(L, (1, -1)):                                                                 # the same two lights on its outline
        e = np.clip(a - cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 7 * dx], [0, 1, 4]]), (w, h + UP)), (0, 0), 4), 0, 1) * a * .5; ht[..., :3] = a[..., None] - (a[..., None] - ht[..., :3]) * (1 - e[..., None] * np.float32([B_, G_, R_]) / 255)
    q = ht + q * (1 - a)[..., None]; al = q[..., 3:]; return (np.dstack([np.clip(np.where(al > .004, q[..., :3] / np.maximum(al, .004), 0), 0, 1), al]) * 255).round().astype(np.uint8)
if TEST: t = sec * fps; cv2.imwrite(sys.argv[4], dress(lit(rgba(F[int(t)])), t)); sys.exit()
N = round(sec * 60); cache = {}; q = lambda i: cache.setdefault(i, rgba(F[min(i, len(F) - 1)]))
for n in range(N):
    t = (n / 60 + off) * fps; i = int(t + 1e-6); k = t - i; A = q(i)
    if k > .02:
        B = q(i + 1); fl = cache.get(('f', i))
        if fl is None: fl = cache[('f', i)] = (dis.calc(gray(A), gray(B), None), dis.calc(gray(B), gray(A), None))
        P, Q = warp(A, fl[0], -k), warp(B, fl[1], -(1 - k)); d = cv2.dilate(cv2.blur(np.abs(P - Q).max(-1), (7, 7)), np.ones((9, 9), np.uint8)); v = cv2.dilate(np.maximum(np.linalg.norm(fl[0], axis=2), np.linalg.norm(fl[1], axis=2)), np.ones((41, 41), np.uint8)); m = cv2.GaussianBlur(np.clip(np.maximum((d - .10) / .12, (v - 9) / 6), 0, 1), (0, 0), 6)[..., None]
        A = (P * (1 - k) + Q * k) * (1 - m) + (A if k < .5 else B) * m                                            # a fast hand: the nearest real picture, never two at once
    cv2.imwrite(f'{out}/{n:03d}.webp', dress(lit(A), t), [cv2.IMWRITE_WEBP_QUALITY, 93]); [cache.pop(z) for z in list(cache) if (z if isinstance(z, int) else z[1]) < i]
print(film, pose, N, fps)
