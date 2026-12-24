"""Mandy's own loops of the site (alpha-stacked video) → pictures with transparency at 60 per second, lit by the colour of each film.
python3 mandy.py FILM POSE SECONDS[@START] OUT   (FILM scan) → OUT/FILM-POSE/000.webp"""
import json, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); film, pose, sec, out = sys.argv[1], sys.argv[2], float(sys.argv[3].split('@')[0]), f'{sys.argv[4]}/{sys.argv[1]}-{sys.argv[2]}'
os.makedirs(out, exist_ok=True); off = float((sys.argv[3] + '@0').split('@')[1])                # 4.2@0.7 = from 0.7 s of the loop on
L = {'scan': ((70, 105, 255), (226, 232, 255)), 'fomo': ((86, 112, 255), (214, 220, 255)), 'alt': ((40, 90, 255), (56, 255, 147))}[film]                 # light from the left, light from the right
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
N = round(sec * 60); cache = {}; q = lambda i: cache.setdefault(i, rgba(F[min(i, len(F) - 1)]))
for n in range(N):
    t = (n / 60 + off) * fps; i = int(t + 1e-6); k = t - i; A = q(i)
    if k > .02:
        B = q(i + 1); fl = cache.get(('f', i))
        if fl is None: fl = cache[('f', i)] = (dis.calc(gray(A), gray(B), None), dis.calc(gray(B), gray(A), None))
        P, Q = warp(A, fl[0], -k), warp(B, fl[1], -(1 - k)); d = cv2.dilate(cv2.blur(np.abs(P - Q).max(-1), (7, 7)), np.ones((9, 9), np.uint8)); v = cv2.dilate(np.maximum(np.linalg.norm(fl[0], axis=2), np.linalg.norm(fl[1], axis=2)), np.ones((41, 41), np.uint8)); m = cv2.GaussianBlur(np.clip(np.maximum((d - .10) / .12, (v - 9) / 6), 0, 1), (0, 0), 6)[..., None]
        A = (P * (1 - k) + Q * k) * (1 - m) + (A if k < .5 else B) * m                                            # a fast hand: the nearest real picture, never two at once
    cv2.imwrite(f'{out}/{n:03d}.webp', lit(A), [cv2.IMWRITE_WEBP_QUALITY, 93]); [cache.pop(z) for z in list(cache) if (z if isinstance(z, int) else z[1]) < i]
print(film, pose, N, fps)
