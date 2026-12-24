"""The before / after film of the kit: the same take with the old model and with the new one, four pictures of model.html under a moving edge, and the new gestures, on the music of test-score.py.
    python3 test-film.py PARTS OLD NEW MUSIC OUT.mp4      PARTS: a0…a3 b0…b3 c0…c3 d0…d3.mp4 (test-rec.js, FULL=1) · OLD, NEW: folders with 03.00.jpg 04.00.jpg … (model.html)"""
import os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); PARTS, OLD, NEW, MUSIC, OUT = sys.argv[1:6]; W, H, FPS = 1920, 1080, 60
sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1)); E = lambda k: 1 - (1 - np.clip(k, 0, 1)) ** 3
F = lambda s, n='elite': ImageFont.truetype(f'{D}/fonts/{next(f for f in os.listdir(D + "/fonts") if n in f.lower() and f.endswith((".ttf", ".otf", ".woff2")))}', s)
def text(s, size, font='elite', fill=(238, 222, 190), track=0):
    f = F(size, font); im = Image.new('RGBA', (1400, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for ch in s: d.text((x + 3, size * .3 + 3), ch, font=f, fill=(0, 0, 0, 190)); d.text((x, size * .3), ch, font=f, fill=(*fill, 255)); x += d.textlength(ch, font=f) + track
    a = np.array(im)[:, :int(x) + 20].astype(np.float32); return a[..., :3][..., ::-1], a[..., 3:] / 255
def put(im, t, x, y, k=1.0, shown=1.0):
    c, a = t; w = int(c.shape[1] * shown); h = c.shape[0]; x, y = int(x), int(y)
    if w > 0 and k > 0: r = im[y:y + h, x:x + w]; im[y:y + h, x:x + w] = r + (c[:h, :w] - r) * a[:h, :w] * k
RED = (214, 26, 30); T = dict(before=text('BEFORE', 46, 'lime', track=6), now=text('NOW', 46, 'lime', RED, 6), glass=text('new: the magnifying glass', 34), shh=text('new: quiet, please', 34), old=text('BEFORE', 40, 'lime', track=5), new=text('NOW', 40, 'lime', RED, 5))
def frames(k, n0=4):
    for i in range(n0):
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{PARTS}/{k}{i}.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        while True:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
PAIRS = [[cv2.imread(f'{d}/{n:02d}.00.jpg').astype(np.float32) for d in (OLD, NEW)] for n in (6, 5, 4, 3)]; LAB = [text(s, 34) for s in ('hair', 'hat', 'coat', 'light')]
def zoom(im, k): return cv2.warpAffine(im, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR)
def wipes():
    for i, (a, b) in enumerate(PAIRS):
        for f in range(90):
            u = f / 90; k = 1.0 + .035 * u; x = int(W * sm(u, .24, .60)); im = zoom(a, k); n = zoom(b, k); im[:, :x] = n[:, :x]
            if 0 < x < W: g = np.exp(-(((np.arange(W) - x) / 5.) ** 2))[None, :, None] * 210 + np.exp(-(((np.arange(W) - x) / 60.) ** 2))[None, :, None] * 26; im = im + g * np.array([150, 215, 255]) / 255
            put(im, T['new'], 20, 940, min(1, x / 420)); put(im, T['old'], W - 330, 940, min(1, (W - x) / 420)); put(im, LAB[i], 80, 60, E(u / .10)); yield im * (1 + .55 * np.exp(-f / 2.6))
def film():
    for f, im in enumerate(frames('a')): put(im, T['before'], 20, 940, E(f / 14), E(f / 22)); yield im
    for f, im in enumerate(frames('b')): put(im, T['now'], 20, 940, E(f / 14), E(f / 16)); yield im * (1 + .6 * np.exp(-f / 2.6))
    yield from wipes()
    for f, im in enumerate(frames('c')): put(im, T['glass'], 70, 60, E((f - 20) / 10) * (1 - sm(f, 130, 160)), np.clip((f - 20) / 40, 0, 1)); yield im * (1 + .5 * np.exp(-f / 2.6))
    for f, im in enumerate(frames('d')): put(im, T['shh'], 70, 60, E((f - 96) / 10) * (1 - sm(f, 190, 215)), np.clip((f - 96) / 26, 0, 1)); yield im * (1 + .5 * np.exp(-f / 2.6)) * (1 - sm(f, 285, 322))
    for f in range(36): yield np.zeros((H, W, 3), np.float32)
if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', MUSIC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE); n = 0
    for im in film(): p.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes()); n += 1
    p.stdin.close(); p.wait(); print(n, 'frames', n / FPS, 's')
