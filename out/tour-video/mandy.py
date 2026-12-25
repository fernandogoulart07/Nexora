"""Mandy of the site with the hat of Santa: her loop (alpha-stacked video) + the hat of hat.js (30 a second) → pictures with transparency, 60 a second, lit by red on one side and gold on the other.
python3 mandy.py POSE CLIPS [first/of]   → CLIPS/m-POSE/0000.webp (1152 × 1004: 200 lines more than the loop, above, for the hat)
HAT=0: without the hat, lit by blue and gold → CLIPS/n-POSE (film 8)"""
import json, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); pose, CL = sys.argv[1:3]; J, OF = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); HAT = os.environ.get('HAT') != '0'; out = f"{CL}/{'m' if HAT else 'n'}-{pose}"; os.makedirs(out, exist_ok=True); UP = 200
L = ((255, 74, 58) if HAT else (86, 128, 255), (255, 214, 150))                                              # light from the left, light from the right
e = json.load(open(ROOT + '/data/mandy_loops.json'))['loops'][pose]['bust']; w, h = e['w'], e['h']; n = len([f for f in os.listdir(f'{CL}/hat-{pose}') if f.endswith('.webp')]) if HAT else 10 ** 6
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/{e["avc"]}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h * 2, w, 3); N = min(n, len(F)); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); H = h + UP
def rgba(i):
    f = F[i].astype(np.float32) / 255; c, a0 = f[:h], f[h:, :, 0]; a = np.clip((a0 - .016) / .968, 0, 1); q = cv2.blur(a, (3, 3)); a = np.clip((a * .4 + q * .6 - .14) / .8, 0, 1)
    s = np.minimum(c / np.maximum(a0, .004)[..., None], 1) * .97; s = np.clip((s - .5) * 1.08 + .5, 0, 1); B = np.zeros((H, w, 4), np.float32); B[UP:] = np.dstack([s * a[..., None], a])
    if not HAT: return B
    t = cv2.imread(f'{CL}/hat-{pose}/{i:04d}.webp', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; ta, tc = t[..., 3], t[..., :3]; mx = np.maximum(tc[..., 0], tc[..., 2]); g = np.clip(tc[..., 1] - mx, 0, 1); k = np.clip(g / .72, 0, 1)      # the green head goes; where it was darker, the band leaves its shadow
    al = ta * (1 - k); tc = tc.copy(); tc[..., 1] = np.minimum(tc[..., 1], mx); tc = np.clip(tc / np.maximum(1 - k, .05)[..., None], 0, 1); on = cv2.GaussianBlur((B[..., 3] > .5).astype(np.float32), (0, 0), 1.5); dark = (tc.max(-1) < .20) & (k > .12); al = np.where(dark, al * on * .8, al)
    return np.dstack([tc * al[..., None], al]) + B * (1 - al[..., None])
gy, gx = np.mgrid[0:H, 0:w].astype(np.float32); gray = lambda q: (cv2.cvtColor(np.clip(q[..., :3] + .25 * (1 - q[..., 3:]), 0, 1), cv2.COLOR_BGR2GRAY) * 255).astype(np.uint8)
warp = lambda q, f, k: cv2.remap(q, gx + f[..., 0] * k, gy + f[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def lit(q):
    a = q[..., 3]; o = q[..., :3].copy()
    for (r, g, b), dx in zip(L, (1, -1)):                                          # a thin light inside the outline, on the side the colour comes from
        e1 = np.clip(a - cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 9 * dx], [0, 1, 5]]), (w, H), borderMode=cv2.BORDER_REPLICATE), (0, 0), 5), 0, 1); e2 = np.clip(a - cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 34 * dx], [0, 1, 16]]), (w, H), borderMode=cv2.BORDER_REPLICATE), (0, 0), 22), 0, 1)
        k = (e1 * .72 + e2 * .15)[..., None] * a[..., None]; o = 1 - (1 - o) * (1 - np.clip(k * np.float32([b, g, r]) / 255, 0, 1))
    o = np.where(a[..., None] > .004, o / np.maximum(a, .004)[..., None], 0); return (np.dstack([np.clip(o, 0, 1), a]) * 255).round().astype(np.uint8)
def save(m, q): cv2.imwrite(f'{out}/{m:04d}.webp', lit(q), [cv2.IMWRITE_WEBP_QUALITY, 92])
a, z = N * J // OF, N * (J + 1) // OF; A = rgba(a)
for i in range(a, z):
    save(2 * i, A); B = rgba((i + 1) % N); ga, gb = gray(A), gray(B); fa, fb = dis.calc(ga, gb, None), dis.calc(gb, ga, None); P, Q = warp(A, fa, -.5), warp(B, fb, -.5); d = cv2.dilate(cv2.blur(np.abs(P - Q).max(-1), (7, 7)), np.ones((9, 9), np.uint8)); v = cv2.dilate(np.maximum(np.linalg.norm(fa, axis=2), np.linalg.norm(fb, axis=2)), np.ones((41, 41), np.uint8)); m = cv2.GaussianBlur(np.clip(np.maximum((d - .16) / .14, (v - 9) / 6), 0, 1), (0, 0), 6)[..., None]
    save(2 * i + 1, (P + Q) / 2 * (1 - m) + A * m); A = B                          # a fast hand: the nearest real picture, never two at once
print(pose, a, z, 'of', N)
