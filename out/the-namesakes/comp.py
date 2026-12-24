"""THE NAMESAKES, put together: the pieces of the film (rec.js part), the frames of the page (site.js) with the words on them (rec.js caps), and between the two
the strip of film: a picture stands still in the gate, the claw pulls, the next one comes from below. Then mix.wav.
    NXV_WORK=… python3 comp.py            → The-Namesakes-en.mp4        · python3 comp.py 630,640,1410 → those frames, for a look ($NXV_WORK/cprev)"""
import cv2, numpy as np, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); W = os.environ['NXV_WORK']; w, h = 1920, 1080; N = 3840; cv2.setNumThreads(4)
RUN = [(0, 640), (1408, 1792), (2048, 2560), (2944, 3840)]; PIECE = [(a + i, a + i + 128) for a, b in RUN for i in range(0, b - a, 128)]
CUTS = {640: 13, 1792: 13, 2048: 13, 2560: 13, 2944: 13}                     # half of the length of the pull, in frames
only = sorted(int(x) for x in sys.argv[1].split(',')) if len(sys.argv) > 1 else None
rng = np.random.default_rng(11); CACHE = {}
def seg(k):                                                                   # one piece of the film, decoded in its own colours (BT.709)
    if CACHE.get('k') != k:
        p = f'{W}/seg/{k}.mp4'; b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; CACHE.update(k=k, v=np.frombuffer(b, np.uint8).reshape(-1, h, w, 3))
    return CACHE['v']
def film(f):
    for k, (a, b) in enumerate(PIECE):
        if a <= f < b:
            if only and not os.path.exists(f'{W}/seg/{k}.mp4'): return np.full((h, w, 3), 40, np.uint8)
            return seg(k)[f - a]
yy, xx = np.mgrid[:h, :w]; r2 = ((xx - w / 2) / (w / 2)) ** 2 * .8 + ((yy - h / 2) / (h / 2)) ** 2; VIG = (1 - .20 * np.clip(r2 - .55, 0, 1.3) / 1.3)[..., None].astype(np.float32)
GR = [np.repeat(cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), .75)[..., None], 3, 2) * 3.6 for _ in range(7)]
def page(f):                                                                  # the page: a little vignette and the grain of the film, so that it lives in the same room
    x = cv2.imread(f'{W}/site/{f:05d}.jpg')
    if x is None: x = cv2.imread(f'{W}/sprev/{f:05d}.jpg')
    if x.shape[:2] != (h, w): x = cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA)
    x = x.astype(np.float32) * VIG; c = f'{W}/caps/{f:05d}.png'
    if os.path.exists(c): q = cv2.imread(c, -1).astype(np.float32); a = q[..., 3:] / 255; x[820:] = x[820:] * (1 - a) + q[..., :3] * a
    return np.clip(x + GR[f % 7], 0, 255).astype(np.uint8)
is_film = lambda f: any(a <= f < b for a, b in RUN)
get = lambda f: film(f) if is_film(f) else page(f)
# ---- the strip: 3 pictures high; dark base, rounded corners, four holes for every picture, the letters on the edge
SW, GAP, SC = 2560, 96, 1; CELL = h + GAP; X0 = (SW - w) // 2
def rrect(im, x0, y0, x1, y1, r, c): cv2.rectangle(im, (x0 + r, y0), (x1 - r, y1), c, -1, cv2.LINE_AA); cv2.rectangle(im, (x0, y0 + r), (x1, y1 - r), c, -1, cv2.LINE_AA); [cv2.circle(im, p, r, c, -1, cv2.LINE_AA) for p in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r))]
BASE = np.full((CELL * 4, SW, 3), (13, 18, 24), np.uint8); LIGHT = np.zeros((CELL * 4, SW), np.uint8)
for i in range(16):
    y = int((i + .5) * CELL / 4)
    for x in (X0 - 190, SW - X0 + 70): rrect(LIGHT, x, y - 82, x + 120, y + 82, 26, 255)
g = cv2.GaussianBlur(LIGHT, (0, 0), 26).astype(np.float32)[..., None] / 255; k = LIGHT.astype(np.float32)[..., None] / 255; col = np.array([148, 206, 240], np.float32); BASE = np.clip(BASE * (1 - k) + col * k + col * g * .30, 0, 255).astype(np.uint8)
for i in range(4):
    t = np.zeros((40, 620), np.uint8); cv2.putText(t, f'MANDY FILES   011   {21 + i // 2}{"A" if i % 2 else ""}', (4, 28), cv2.FONT_HERSHEY_DUPLEX, .82, 255, 1, cv2.LINE_AA); t = cv2.rotate(t, cv2.ROTATE_90_CLOCKWISE); y = i * CELL + 260; a = t[..., None] / 255.; z = BASE[y:y + 620, X0 - 54:X0 - 14]; BASE[y:y + 620, X0 - 54:X0 - 14] = (z * (1 - a) + np.array([70, 150, 214]) * a).astype(np.uint8)
MASK = np.zeros((h, w), np.uint8); rrect(MASK, 0, 0, w - 1, h - 1, 34, 255); MASK = cv2.GaussianBlur(MASK, (0, 0), 1)[..., None].astype(np.float32) / 255
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def strip(f, c, n):
    A, B = get(min(f, c - 1)), get(max(f, c)); S = BASE.copy(); zo = lambda u: ease(min(u, 1 - u) * 2.9)
    for i, P in enumerate((A, A, B, B)):
        y = i * CELL + GAP // 2; m = MASK; S[y:y + h, X0:X0 + w] = (S[y:y + h, X0:X0 + w] * (1 - m) + P * m).astype(np.uint8)
    out = np.zeros((h, w, 3), np.float32); K = 12
    for q in range(K):
        u = (f + .5 + (q + .5) / K * .62 - .31 - (c - n)) / (2 * n); e = ease((u - .10) / .80); e += .035 * np.sin(np.pi * min(1, max(0, (u - .84) / .16))); s = 1 - .235 * zo(u); y = (1 + e) * CELL + CELL / 2; dx = 7 * np.sin(u * 23) * zo(u); r = .012 * np.sin(u * 5 + c) * zo(u)
        cs, sn = s * np.cos(r), s * np.sin(r); cx = SW / 2 + dx; M = np.float32([[cs, -sn, w / 2 - cs * cx + sn * y], [sn, cs, h / 2 - sn * cx - cs * y]]); out += cv2.warpAffine(S, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(6, 8, 11))
    u = (f + .5 - (c - n)) / (2 * n); fl = 1 + .10 * zo(u) * np.sin(f * 2.7); return np.clip(out / K * fl, 0, 255).astype(np.uint8)
def frame(f):
    for c, n in CUTS.items():
        if c - n <= f < c + n: return strip(f, c, n)
    x = get(f)
    if 1408 <= f < 1416: x = np.clip(x.astype(np.float32) + 34 * (1 - (f - 1408) / 8) ** 2, 0, 255).astype(np.uint8)      # from the page to the same wall, in the same picture
    return x
if only:
    os.makedirs(W + '/cprev', exist_ok=True); [cv2.imwrite(f'{W}/cprev/{f:05d}.jpg', frame(f), [1, 93]) for f in only]; sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-framerate', '60', '-i', '-', '-i', W + '/mix.wav', '-map', '0:v', '-map', '1:a', '-vf', "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,lutyuv=y='17+219*pow(max(val-16,0)/219,1/1.08)'", '-c:v', 'libx264', '-preset', 'medium', '-crf', '21.5', '-maxrate', '18M', '-bufsize', '36M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', D + '/The-Namesakes-en.mp4'], stdin=subprocess.PIPE)
for f in range(N): ff.stdin.write(frame(f).tobytes())
ff.stdin.close(); sys.exit(ff.wait())
