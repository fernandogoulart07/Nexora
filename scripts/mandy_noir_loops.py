"""Mandy the detective in video (22/12/2026, owner: "colocamos a animacao da mandy como detetive nessa parte").
The loops of the terminal bust that are already on the site (data/mandy_loops.json) go through the noir look of mandy_noir.py
frame by frame: the head and the neck are followed from the first frame (optical flow), so the hat, the lips, the shirt and the
tie move with her. Same format as the other loops (color on top, alpha below, AV1 + H.264), read by nxMV.place in the page.
    python3 scripts/mandy_noir_loops.py [idle thinking …] [--test DIR]      (~1 min per loop with 4 cores; needs opencv, Pillow)
Output: assets/noir/v-<loop>.<hash>.<codec>.mp4 + data/mandy_noir_loops.json."""
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import mandy_noir as N

ROOT = Path(__file__).resolve().parents[1]
# loop: (terminal pose whose measures fit its first frame, other head measures, other mouth)
LOOPS = {'idle': (7, None, None), 'thinking': (8, None, None), 'finger_up': (5, None, None),
         'listening': (7, (641, 60, -1, 1.02, 641, 214), (646, 178)),
         # greeting, counting on the fingers, pointing at the desk (22/12/2026)
         'wave': (7, (633, 60, -4, 1.0, 633, 208), (640, 169)), 'count': (7, (643, 55, -1, .99, 668, 208), (694, 151)),
         'point': (7, (533, 58, 4, .99, 539, 208), (603, 151))}
STILL = {'wave': 0, 'count': 2, 'point': 3}            # poses that only exist as a loop: number of the pose in the page
CROP, OUT = (250, 40, 1030, N.PAD + 640), (624, 600)


def frames(loop):
    e = json.loads((ROOT / 'data/mandy_loops.json').read_text())['loops'][loop]['bust']
    w, h = e['w'], e['h']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT / e['avc']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h * 2, w, 3), w, h


def follow(gray, pts):
    """similarity (2x3) from the first frame to each one, smoothed around the loop"""
    M, guess = [], pts.copy()
    for g in gray:
        q, ok, err = cv2.calcOpticalFlowPyrLK(gray[0], g, pts, guess.copy(), winSize=(31, 31), maxLevel=3, flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
        good = ok[:, 0] == 1
        m, _ = cv2.estimateAffinePartial2D(pts[good], q[good], ransacReprojThreshold=3)
        M.append(m)
        guess = cv2.transform(pts, m).astype(np.float32)
    M = np.array(M)
    n, r = len(M), np.arange(-5, 6)
    k = np.exp(-(r / 1.8) ** 2 / 2)
    k /= k.sum()
    return sum(M[(np.arange(n) + d) % n] * w for d, w in zip(r, k))


def hood(rgb, al, nx):
    """row where the hood starts beside the neck (picture of N.W columns)"""
    hsv = cv2.cvtColor(rgb.astype(np.float32), cv2.COLOR_RGB2HSV)
    b = (hsv[..., 0] > 205) & (hsv[..., 0] < 265) & (hsv[..., 1] > .5) & (hsv[..., 2] > .16) & (al > .5)
    r = []
    for x in list(range(int(nx) - 62, int(nx) - 40, 3)) + list(range(int(nx) + 40, int(nx) + 62, 3)):
        c = b[150:330, x]
        run = np.convolve(c, np.ones(14), 'valid') >= 13
        if run.any():
            r.append(150 + int(run.argmax()))
    return float(np.median(r))


def skull(al, s):
    """centre x and top of the head in one frame, from its outline (site picture coordinates)"""
    m = al > 128
    top = int(np.argmax(m.sum(1) > 12))
    c = [(np.flatnonzero(m[y])[[0, -1]]).mean() for y in range(top + round(38 / s), top + round(96 / s))]
    return np.median(c) * s, top * s


def one(a):
    fr, w, h, pose, head, lip, hand = a
    rgb, al = fr[:h].astype(np.float32) / 255, np.clip((fr[h:, :, 0].astype(np.float32) / 255 - .016) / .968, 0, 1)
    rgb = np.clip(rgb / np.maximum(al, .02)[..., None], 0, 1) * (al > .02)[..., None]
    src = np.zeros((N.H, N.W, 4), np.float32)
    src[N.PAD:] = np.clip(cv2.resize(np.dstack([rgb, al]), (N.W, N.H - N.PAD), interpolation=cv2.INTER_CUBIC), 0, 1)
    im = N.noir(pose, src, head, lip, hand)
    c = im[CROP[1]:CROP[3], CROP[0]:CROP[2]]
    c = np.dstack([c[..., :3] * c[..., 3:], c[..., 3]]).astype(np.float32)
    c = cv2.resize(c, OUT, interpolation=cv2.INTER_AREA)
    top, low = c[..., :3], np.repeat(c[..., 3:], 3, -1)
    return (np.clip(np.vstack([top, low]), 0, 1) * 255 + .5).astype(np.uint8)


def loop(name, test=None):
    pose, head, lip = LOOPS[name]
    head, lip = head or N.HEAD[pose], lip or N.LIPS[pose]
    fr, w, h = frames(name)
    s = N.W / w
    gray = [cv2.cvtColor(f[:h], cv2.COLOR_RGB2GRAY) for f in fr]
    al0 = fr[0][h:, :, 0]

    def pts(x0, y0, x1, y1):
        m = np.zeros((h, w), np.uint8)
        m[max(0, int(y0 / s)):int(y1 / s), int(x0 / s):int(x1 / s)] = 255
        m &= cv2.erode((al0 > 200).astype(np.uint8) * 255, np.ones((9, 9)))
        return cv2.goodFeaturesToTrack(gray[0], 160, .01, 7, mask=m)
    A = follow(gray, pts(head[0] - 120, 0, head[0] + 120, lip[1] - 12))
    B = follow(gray, pts(head[4] - 110, head[5] + 6, head[4] + 110, head[5] + 150))
    k = np.exp(-(np.arange(-5, 6) / 1.8) ** 2 / 2)
    sk = np.array([skull(f[h:, :, 0], s) for f in fr])
    sk = sum(sk[(np.arange(len(sk)) + d) % len(sk)] * x for d, x in zip(range(-5, 6), k / k.sum()))      # smooth around the loop
    first = np.dstack([cv2.resize(fr[0][:h].astype(np.float32) / 255, (N.W, N.H - N.PAD)), cv2.resize(al0.astype(np.float32) / 255, (N.W, N.H - N.PAD))])
    st = N.still(pose)[N.PAD:]
    dy = hood(first[..., :3], first[..., 3], head[4]) - hood(st[..., :3], st[..., 3], N.HEAD[pose][4])
    print(name, 'hood', round(dy, 1), 'px lower than in the picture')
    head = (*head[:5], head[5] + dy)
    jobs = []
    for i, f in enumerate(fr):
        a, b = A[i].copy(), B[i].copy()
        a[:, 2] *= s
        b[:, 2] *= s
        at = lambda m, x, y: m[:, :2] @ (x, y) + m[:, 2]                            # noqa: E731
        c, l, n = at(a, head[0], head[1]), at(a, *lip), at(b, head[4], head[5])
        if name == 'thinking':       # she turns the head a lot: the outline says where the hat sits
            c = (.15 * c[0] + .85 * (head[0] + sk[i][0] - sk[0][0]), c[1])
        elif name in ('count', 'point'):                                             # turned to the side: the top of the outline too
            c = tuple(.15 * np.array(c) + .85 * (np.array(head[:2]) + sk[i] - sk[0]))
        jobs.append((f, w, h, pose, (c[0], c[1], head[2] + (.35 if name == 'count' else 1) * np.degrees(np.arctan2(a[1, 0], a[0, 0])), head[3] * np.hypot(a[0, 0], a[1, 0]), n[0], n[1]), tuple(l), name == 'thinking'))
    mv = np.array([j[4][:3] for j in jobs])
    print(name, len(fr), 'frames; head moves', np.round(np.ptp(mv, 0), 1).tolist(), '(x, y, degrees)', flush=True)
    if test:
        jobs = jobs[::max(1, len(jobs) // 8)][:8]
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, jobs, chunksize=4 if not test else 1))
    if test:
        bg = np.array([46, 36, 28], np.float32) / 255
        t = [np.clip(o[:OUT[1]] / 255 + bg * (1 - o[OUT[1]:, :, :1] / 255), 0, 1) for o in out]
        im = np.vstack([np.hstack(t[:4]), np.hstack(t[4:])])
        Image.fromarray((im * 255).astype(np.uint8)).save(Path(test) / f'n-{name}.png')
        return None
    raw, res = b''.join(o.tobytes() for o in out), {'w': OUT[0], 'h': OUT[1]}
    if name in STILL:            # first frame as the picture of this pose (the others have theirs in mandy_noir.py)
        a = out[0].astype(np.float32) / 255
        al = a[OUT[1]:, :, :1]
        im = Image.fromarray((np.clip(np.dstack([a[:OUT[1]] / np.maximum(al, .02), al]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
        tmp = ROOT / f'assets/noir/tmp-{name}.webp'
        im.save(tmp, quality=84, method=6)
        n = f's-{name}.{hashlib.sha1(tmp.read_bytes()).hexdigest()[:8]}.webp'
        for old in (ROOT / 'assets/noir').glob(f's-{name}.*.webp'):
            old.unlink()
        tmp.rename(ROOT / 'assets/noir' / n)
        res['still'], res['pose'] = 'assets/noir/' + n, STILL[name]
    base = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OUT[0]}x{OUT[1] * 2}', '-r', '30', '-i', '-', '-an', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
            '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', str(len(out))]
    for codec, args in (('av1', ['-c:v', 'libsvtav1', '-preset', '4', '-crf', '34']), ('avc', ['-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-profile:v', 'high'])):
        tmp = ROOT / f'assets/noir/tmp-{name}.mp4'
        subprocess.run(base + args + ['-movflags', '+faststart', str(tmp)], input=raw, check=True, stderr=subprocess.DEVNULL if codec == 'av1' else None)
        n = f'v-{name}.{hashlib.sha1(tmp.read_bytes()).hexdigest()[:8]}.{codec}.mp4'
        for old in (ROOT / 'assets/noir').glob(f'v-{name}.*.{codec}.mp4'):
            old.unlink()
        tmp.rename(ROOT / 'assets/noir' / n)
        res[codec] = 'assets/noir/' + n
    print(name, {c: (ROOT / res[c]).stat().st_size // 1024 for c in ('av1', 'avc')}, 'KB', flush=True)
    return res


def main():
    a = sys.argv[1:]
    test = a.pop(a.index('--test') + 1) if '--test' in a else None
    names = [x for x in a if x in LOOPS] or list(LOOPS)
    man = ROOT / 'data/mandy_noir_loops.json'
    d = json.loads(man.read_text()) if man.exists() else {}
    for n in names:
        r = loop(n, test)
        if r:
            d[n] = r
            man.write_text(json.dumps(d, indent=1) + '\n')


if __name__ == '__main__':
    main()
