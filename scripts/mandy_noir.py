"""Mandy at her desk in MANDY FILES (24/12/2026): the pictures rendered in out/mandy-site (one folder of transparent frames per clip) become the small clips of the page.
    NXV_WORK=… python3 scripts/mandy_noir.py [idle1 no …] [--test DIR]        (needs numpy, Pillow, opencv, ffmpeg with libsvtav1, libx264 and libvpx-vp9; ~10 s a clip)
Every clip begins and ends on the same picture (the first of idle1): the first frames come out of it and the last ones go into it, so one follows the other without a cut.
The edges fade into the dark here, not in the page (no mask to compose at every picture). Output: assets/noir/ + data/mandy_noir.json:
  w, h, lead (second of the first sound in the clips of a line)   c: {clip: {d, av1, avc, webm}} (o: second of the clip where its recording begins)   s: {hash of the recording: its clip}   m: {pose: still picture}
av1 / avc = colour on top, transparency below, 30 a second (mandy_files_act.js puts them together on a canvas); webm = VP9 with its own transparency, smaller, 15 a second, for machines without a graphics card."""
import hashlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'out/mandy-site'
OUT, MAN = ROOT / 'assets/noir', ROOT / 'data/mandy_noir.json'
W, H, SW, SH = 720, 690, 480, 460
# the still pictures (premium screen, poster, "reduce motion"): pose of the lines → clip, second
STILL = {0: ('brim', 1.05), 2: ('loupe', 1.9), 3: ('look_r', 1.3), 4: ('idle1', 0), 5: ('idle3', 1.7), 7: ('yes', 1.9), 8: ('think', 1.6), 10: ('hush', 1.55), 16: ('no', 1.5)}
# recordings of the site that have a gesture of their own: clip → the words. A gesture that says something is NAME_v: NAME is the same one with the mouth shut. 'point_v' = to the side of the board (point_l_v, point_r_v)
SPOKEN = {'snap_v': "Good pick!", 'wink_v': "Great taste.", 'clap_v': "Nice. Keep them coming.", 'wow_v': "Oh, that's a good one.", 'doze': "I'm still here. What should we look at next?", 'photo_v': "Here's what I found. The details are on the screen.",
          'point_v': "Done. Take a look at the screen.", 'brim_v': "Good evening, and welcome.", 'loupe_v': "Worth watching, not following yet.", 'yes_v': "Only clean devs make the NEXORA list.", 'no_v': "Names can be faked. Addresses can't."}
sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
y, x = (y + .5) / H, (x + .5) / W
LENS = (0, 1.6, 4, 8, 14)
FADE = ((1 - sm(y, .86, .995)) * (1 - (1 - sm(x, 0, .05)) * sm(y, .35, .6)) * (1 - (1 - sm(1 - x, 0, .05)) * sm(y, .35, .6)))[..., None]


def lift(c):
    """at the size of the page her eyes are a few pixels: the middle tones go up a little, the black of the coat and the reds stay"""
    v = c @ np.array([.3, .55, .15], np.float32)
    red = np.clip(((c[..., 0] - c[..., 1:].max(-1)) / np.maximum(c[..., 0], .01) - .45) / .3, 0, 1)
    return (1 + .55 * np.clip((v - .035) / .10, 0, 1) * (1 - np.clip(v / .62, 0, 1)) ** 1.5 * (1 - red))[..., None]


FLAP = np.clip(1.5 - np.hypot((x - .690) / .098, (y - .635) / .135), 0, .5) * 2


def wool(c):
    """the side of the raised collar that faces the lamp came out as brown suede: the same cloth as the rest of the coat, black, with the light still on it (only that hue, only that corner: a glove or the watch passing there stay as they are)"""
    g = np.maximum(c[..., 1], .004)
    r, v = c[..., 0] / g, c[..., :3].max(-1)
    k = (FL := cv2.resize(FLAP, (c.shape[1], c.shape[0]))) * sm(r, 1.45, 1.62) * (1 - sm(r, 2.05, 2.45)) * (1 - sm(v, .42, .58))
    k = cv2.GaussianBlur(np.where(FL > 0, k, 0).astype(np.float32), (0, 0), 2.2)[..., None]
    grey = c @ np.array([.42, .42, .16], np.float32)
    return c * (1 - k) + (c * .70 + grey[..., None] * np.array([1.22, .95, .74], np.float32) * .30) * (1 - .46) * k


def frame(p):
    """premultiplied, at the size of the page, 0…255"""
    a = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32) / 255
    a[..., :3] = wool(a[..., :3])
    a[..., :3] = np.minimum(a[..., :3] * lift(a[..., :3]), 1) * a[..., 3:]
    return (np.clip(soft(cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)), 0, 1) * FADE * 255 + .5).astype(np.uint8)


def soft(a):
    """as a lens would: her face is in focus, the coat goes out of it little by little towards the bottom of the picture"""
    out, k = a, np.clip((y - .60) / .36, 0, 1)[..., None] ** 1.25 * (len(LENS) - 1)
    for i in range(1, len(LENS)):
        w = np.clip(k - i + 1, 0, 1)
        if w.max() > 0:
            out = out * (1 - w) + cv2.GaussianBlur(a, (0, 0), LENS[i], borderType=cv2.BORDER_REPLICATE) * w
    return out


def frames(k):
    d = Path(os.environ['NXV_WORK']) / 'clips' / k
    return sorted(d.glob('*.webp'))


def save(data, name, ext):
    n = f'{name}.{hashlib.sha1(data).hexdigest()[:8]}.{ext}'
    for old in OUT.glob(f'{name}.*.{ext}'):
        old.unlink()
    (OUT / n).write_bytes(data)
    return 'assets/noir/' + n


def ff(raw, size, args, ext, pix='rgb24', fps=30):
    tmp = OUT / f'tmp-{os.getpid()}.{ext}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pix, '-s', size, '-r', str(fps), '-i', '-', '-an', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                    '-color_trc', 'bt709', '-color_range', 'tv', *args, str(tmp)], input=raw, check=True, stderr=subprocess.DEVNULL if 'libsvtav1' in args else None)
    b = tmp.read_bytes()
    tmp.unlink()
    return b


def quiet(A):
    """the grain of the render, different in every frame, is weight for nothing: each point is averaged with the frames next to it where they say the same"""
    out = []
    for i, a in enumerate(A):
        c = a.astype(np.float32)
        s, w = c.copy(), np.ones((*c.shape[:2], 1), np.float32)
        for j in (i - 2, i - 1, i + 1, i + 2):
            if 0 <= j < len(A):
                b = A[j].astype(np.float32)
                q = np.clip(1.6 - cv2.GaussianBlur(np.abs(b - c).max(-1), (5, 5), 0) / 5, 0, 1)[..., None] * (.9 if abs(i - j) == 1 else .6)
                s += b * q
                w += q
        out.append((s / w + .5).astype(np.uint8))
    return out


def clip(k, base):
    A = quiet([frame(p) for p in frames(k)])
    n = len(A)
    gap = [float(cv2.absdiff(A[i], base).mean()) for i in (0, -1)]
    for i, w in [*enumerate((1, .7, .35)), *((-1 - i, w) for i, w in enumerate((1, .85, .6, .35, .15)))]:
        A[i] = cv2.addWeighted(A[i], 1 - w, base, w, 0)
    raw = b''.join(np.vstack([a[..., :3], np.repeat(a[..., 3:], 3, 2)]).tobytes() for a in A)
    fast = ['-movflags', '+faststart', '-pix_fmt', 'yuv420p', '-g', str(n)]
    r = {'d': round(n / 30, 3), 'av1': save(ff(raw, f'{W}x{H * 2}', ['-c:v', 'libsvtav1', '-preset', '4', '-crf', '46', *fast], 'mp4'), f'c-{k}.av1', 'mp4'),
         'avc': save(ff(raw, f'{W}x{H * 2}', ['-c:v', 'libx264', '-preset', 'veryslow', '-crf', '29', '-profile:v', 'high', *fast], 'mp4'), f'c-{k}.avc', 'mp4')}
    del raw
    small = b''.join(straight(cv2.resize(a, (SW, SH), interpolation=cv2.INTER_AREA)).tobytes() for a in A[::2])
    r['webm'] = save(ff(small, f'{SW}x{SH}', ['-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-crf', '40', '-b:v', '0', '-auto-alt-ref', '0', '-g', str(n), '-row-mt', '1', '-deadline', 'good', '-cpu-used', '1'], 'webm', 'rgba', 15), f'c-{k}', 'webm')
    print(k, n, 'frames, ends', [round(g, 2) for g in gap], {q: (ROOT / r[q]).stat().st_size // 1024 for q in ('av1', 'avc', 'webm')}, 'KB', flush=True)
    return r


def straight(a):
    """without the premultiplication: for the codecs and pictures that keep their own transparency"""
    f = a.astype(np.float32)
    f[..., :3] = np.where(f[..., 3:] > 1, f[..., :3] / np.maximum(f[..., 3:], 1) * 255, 0)
    return np.clip(f + .5, 0, 255).astype(np.uint8)


def still(a):
    b = io.BytesIO()
    Image.fromarray(straight(a), 'RGBA').save(b, 'WEBP', quality=86, method=6)
    return b.getvalue()


def sound(rel):
    """first and last sound of a recording (seconds)"""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT / rel), '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
    e = np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.ones(160) / 160, 'same'))
    on = np.where(e > max(e.max() * .035, .0025))[0]
    return on[0] / 16000, on[-1] / 16000


def write(man, acting):
    """o: the second of the clip at which the recording begins. s: recording → clip. In Portuguese the clip of the same words in English is used when the two last about the same (her lips follow the English ones);
    if they do not, she says it with one of the general clips (t)"""
    from mandy_tts import vk
    import dev_lines, mandy_files_lines
    man = {'w': W, 'h': H, 'lead': acting.LEAD, 'c': {k: man['c'][k] for k in acting.SHOTS if k in man['c']}, 's': {}, 'm': dict(sorted(man['m'].items(), key=lambda q: int(q[0])))}
    man['t'] = [k for k in acting.TALK if k in man['c']]                    # she talks: any line without a clip of its own
    voice = {lang: {k: v for g in ('files', 'dv', 'mf') for k, v in d.get(g, {}).items()} for lang, d in json.loads((ROOT / 'data/voice_lines.json').read_text()).items()}
    pt = {ln['en']: ln['pt'] for M in (dev_lines.LINES, mandy_files_lines.groups()) for g in M.values() for ln in g}
    for k, words, (_h, _w, off, (x0, _x1)) in [(k, acting.VO[k][1], acting.VO_[k]) for k in acting.VO] + [(k, w, acting.VO_[acting.SHOTS['point_l_v' if k == 'point_v' else k]['say'][0][0]]) for k, w in SPOKEN.items()]:
        cs = [c for c in (('point_l_v', 'point_r_v') if k == 'point_v' else (k,)) if c in man['c']]
        if not cs or vk(words) not in voice['en']:
            continue
        a, b = sound(voice['en'][vk(words)])
        at = off + (x0 if k in acting.VO else acting.CUT.get(words, a))      # the instant of the clip at which her lips begin
        for c in cs:
            man['c'][c]['o'] = round(at - a, 3)
        man['s'][vk(words)] = k
        q = voice['pt'].get(vk(pt.get(words, '')))
        if q:
            c, d = sound(q)
            if .72 < (d - c) / (b - a) < 1.22 and at - a + d + .15 < man['c'][cs[0]]['d']:
                man['s'][vk(pt[words])] = k
    MAN.write_text(json.dumps(man, indent=1) + '\n')


def main():
    sys.path.insert(0, str(SITE))
    import acting
    ks = [k for k in sys.argv[1:] if k in acting.SHOTS] or list(acting.SHOTS)
    man = json.loads(MAN.read_text()) if MAN.exists() else {}
    man = man if 'c' in man else {'c': {}, 'm': {}}
    base = frame(frames('idle1')[0])
    for k in ks:
        want = int(round(acting.LEN[k] * 30))
        assert abs(len(frames(k)) - want) < 2, (k, len(frames(k)), want)
        man['c'][k] = clip(k, base)
        for p, (q, t) in STILL.items():
            if q == k:
                man['m'][str(p)] = save(still(base if t == 0 else frame(frames(k)[int(t * 30)])), f'm{p}', 'webp')
        write(man, acting)


if __name__ == '__main__':
    main()
