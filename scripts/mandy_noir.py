"""Mandy as the detective of MANDY FILES (22/12/2026, owner: "a Mandy como detetive … estética de máfia dos filmes antigos").
The poses are the real ones of the terminal bust (assets/mt/bNN): the clothes turn into a dark coat with shirt and tie, a fedora is
painted on the head (light from the upper left, felt grain, shadow on the hair) and everything gets the sepia of an old film,
with the lips and the hat band kept red. Output: assets/noir/m<pose>.<hash>.webp + data/mandy_noir.json (mandy_files.py reads it).
    python3 scripts/mandy_noir.py [--sheet FILE.png]      (needs Pillow, numpy and opencv-python-headless)
To be replaced by the owner's animations when they come (out/mandy-detetive-grok/)."""
import glob
import hashlib
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAD = 150                                   # room above the head for the hat
# pose: (head centre x, y of the hat band line, tilt in degrees, width factor, neck x, neck y)
HEAD = {4: (641, 74, -5, 1.0, 641, 214), 5: (640, 74, 5, .97, 641, 212), 7: (641, 58, -5, .98, 641, 208), 8: (636, 52, -17, .98, 668, 214),
        10: (641, 60, -5, .98, 641, 208), 16: (640, 60, 5, .98, 641, 209)}
LIPS = {4: (648, 192), 5: (642, 189), 7: (646, 166), 8: (690, 158), 10: (648, 171), 16: (643, 175)}
W, H = 1280, 893 + PAD
FILL = 1.0


def bez(pts, n=40):
    """Smooth closed line through cubic segments: [(p0, c1, c2, p1), ...]"""
    t = np.linspace(0, 1, n)[:, None]
    return np.concatenate([(1 - t) ** 3 * np.array(a) + 3 * (1 - t) ** 2 * t * np.array(b) + 3 * (1 - t) * t ** 2 * np.array(c) + t ** 3 * np.array(d) for a, b, c, d in pts])


def mask(poly, blur=0, s=2):
    m = np.zeros((H * s, W * s), np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(poly) * s).astype(np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), blur) if blur else m


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hat(cx, cy, deg, k):
    """fedora seen from the front: returns (value 0..1, red mask, alpha, shadow mask)"""
    a = np.deg2rad(deg)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    at = lambda p: (np.asarray(p, float) * k) @ R.T + (cx, cy)                    # noqa: E731
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    q = (np.stack([xx - cx, yy - cy], -1) @ R) / k
    u, v = q[..., 0], q[..., 1]                                                    # hat coordinates: u right, v down
    crown = bez([((-99, 6), (-101, -32), (-94, -70), (-80, -94)), ((-80, -94), (-68, -114), (-32, -116), (-4, -101)),
                 ((-4, -101), (28, -118), (70, -113), (81, -92)), ((81, -92), (95, -70), (101, -32), (99, 6)), ((99, 6), (50, 20), (-50, 20), (-99, 6))])
    brim = bez([((-157, -6), (-136, -19), (-114, -16), (-96, -7)), ((-96, -7), (-50, 8), (50, 8), (96, -7)), ((96, -7), (114, -16), (136, -19), (157, -6)),
                ((157, -6), (134, 20), (72, 35), (0, 36)), ((0, 36), (-72, 35), (-134, 20), (-157, -6))])
    mc, mb = mask(at(crown)), mask(at(brim))
    # crown: a cylinder lit from the upper left, pinched in front, darker towards the band
    val = .30 + .34 * np.exp(-((u + 48) / 40) ** 2) - .16 * smooth(20, 100, u) + .05 * np.exp(-((u - 88) / 9) ** 2)
    val *= .72 + .28 * smooth(-10, -90, v)
    for s in (-1, 1):
        val -= .15 * np.exp(-(((u - s * 33) / 15) ** 2 + ((v + 68) / 28) ** 2))
        val += .06 * np.exp(-(((u - s * 33 + 15) / 9) ** 2 + ((v + 68) / 26) ** 2))
    val -= .14 * np.exp(-((u / 26) ** 2 + ((v + 102) / 10) ** 2))
    curve = v + 10 * (1 - (u / 101) ** 2)                                          # the band follows the roundness
    band = mc * smooth(-29, -26.5, curve - 12) * (1 - smooth(6, 9, curve - 16))
    bval = .20 + .34 * np.exp(-((u + 50) / 26) ** 2) - .18 * smooth(10, 100, u)
    val = val * (1 - band) + bval * band
    # brim: lit edge, dark near the crown
    bv = .27 + .30 * np.exp(-((u + 74) / 58) ** 2) - .10 * smooth(40, 170, u)
    low = 36 - 42 * (np.abs(u) / 157) ** 2.1
    bv = bv * (.62 + .38 * smooth(-6, 24, v)) + .22 * np.exp(-((v - low + 3) / 2.6) ** 2) * (.4 + .6 * smooth(120, -120, u))
    out = val * (1 - mb) + bv * mb
    out *= 1 - .45 * np.exp(-((v - (-3 + 8 * (1 - (u / 98) ** 2))) / 5) ** 2) * (np.abs(u) < 104) * mb      # contact line crown / brim
    al = np.maximum(mc, mb)
    grain = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1)
    out = np.clip(out + grain * .045 * (1 - .7 * band), 0, 1)
    sh = mask(at(np.array(brim) * [.92, 1] + [6, 26]), 11) * (1 - smooth(20, 90, v))
    return out, band * (1 - mb), al, sh


def still(pose):
    """The bust of the terminal in this pose, with room above the head."""
    src = np.zeros((H, W, 4), np.float32)
    src[PAD:] = np.array(Image.open(glob.glob(str(ROOT / f'assets/mt/b{pose:02d}.*.webp'))[0]).convert('RGBA'), np.float32) / 255
    return src


def noir(pose, src=None, head=None, lip=None, hand=None):
    """src: another picture of the same size (a video frame); head and lip: where the head, neck and mouth are in it;
    hand: a hand may be in front of the tie (keep the skin there)."""
    cx, cy, deg, k, nx, ny = head or HEAD[pose]
    lip = lip or LIPS[pose]
    iny = int(round(ny))
    hand = pose == 8 if hand is None else hand
    src = still(pose) if src is None else src
    rgb, al = src[..., :3], src[..., 3]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    lum = rgb @ np.array([.35, .5, .15], np.float32)
    blue = ((hsv[..., 0] > 205) & (hsv[..., 0] < 265) & (hsv[..., 1] > .42)).astype(np.float32)
    body = (yy > ny + PAD - 4).astype(np.float32)
    skin = ((hsv[..., 0] < 45) & (hsv[..., 1] > .16) & (rgb[..., 0] > .32)).astype(np.uint8)
    skin = cv2.morphologyEx(cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((5, 5))), cv2.MORPH_CLOSE, np.ones((9, 9))).astype(np.float32)
    skin = cv2.GaussianBlur(skin, (0, 0), 1.2)
    # clothes: folds of the blue channel become a dark cloth; the silver band and the strings take the tone around them
    cloth = np.clip(rgb.max(-1), 0, 1)
    grey = cv2.dilate(((hsv[..., 1] < .42) & (lum > .2)).astype(np.uint8) * (body > 0).astype(np.uint8) * (skin < .3).astype(np.uint8), np.ones((9, 9)))
    grey[: iny + PAD - 6] = 0
    fold = cv2.GaussianBlur(cloth, (0, 0), 9)
    fill = cv2.inpaint((np.clip(cloth, 0, 1) * 255).astype(np.uint8), (grey * 255).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32) / 255
    band_l = cv2.GaussianBlur(lum, (0, 0), 6)
    fill = fill * (FILL + .28 * (band_l - cv2.GaussianBlur(lum, (0, 0), 26)))
    g = np.clip(cv2.GaussianBlur(grey.astype(np.float32), (0, 0), 7) * 1.5, 0, 1)      # soft edge: no trace of the band
    cloth = cloth * (1 - g) + fill * g
    cloth = .045 + .34 * np.clip((cloth - .18) / .82, 0, 1) ** 1.5 + .22 * (cloth - fold)
    legs = (yy > PAD + 690).astype(np.float32)
    face = np.clip(lum * 1.12, 0, 1) ** 1.05
    hair = np.clip(rgb.min(-1) * 1.0 + .02, 0, 1)
    head = 1 - body
    isblue = cv2.GaussianBlur(blue, (0, 0), 1.0)
    v = (face * skin + (hair * (1 - isblue) + hair * isblue) * (1 - skin)) * head + (face * skin + np.where(blue + g > .2, cloth, np.minimum(cloth, .10 + lum * .5)) * (1 - skin)) * body
    v = v * (1 - .55 * legs * (1 - skin)) * (1 - .35 * smooth(PAD + 640, PAD + 880, yy))
    red = np.zeros_like(v)
    lips = (np.hypot((xx - lip[0]) / 34, (yy - (lip[1] + PAD)) / 17) < 1) & (hsv[..., 1] > .43) & ((hsv[..., 0] < 14) | (hsv[..., 0] > 340)) & (lum < .62)
    red += cv2.GaussianBlur(lips.astype(np.float32), (0, 0), 1.6) * .75
    # shirt, tie and lapels in the V of the coat
    n = np.array([nx, ny + PAD], float)
    chin = mask(n + np.array([[-60, -70], [60, -70], [60, 12], [-60, 12]]), 1)
    vee = mask(n + bez([((-46, -6), (-30, 14), (-10, 22), (0, 24)), ((0, 24), (10, 22), (30, 14), (46, -6)), ((46, -6), (40, 40), (20, 92), (2, 132)), ((2, 132), (-20, 92), (-40, 40), (-46, -6))]), .7) * (1 - hand * (xx < nx + 5) * np.clip(skin, 0, 1) * (yy > ny + PAD + 40))
    shirt = .70 + .12 * np.exp(-((xx - nx + 18) / 14) ** 2) - .22 * smooth(nx + 4, nx + 42, xx) - .16 * smooth(0, 120, yy - n[1])
    v = v * (1 - vee) + shirt * vee
    tie = mask(n + np.array([[-13, 17], [13, 17], [7, 42], [15, 104], [2, 126], [-12, 104], [-7, 42]], float), .6) * (1 - hand * (xx < nx + 5) * np.clip(skin, 0, 1) * (yy > ny + PAD + 44))
    v = v * (1 - tie) + (.10 + .16 * np.exp(-((xx - nx + 4) / 4) ** 2)) * tie
    for s in (-1, 1):
        lap = mask(n + np.array([[s * 40, -16], [s * 74, 2], [s * 96, 52], [s * 70, 60], [s * 78, 74], [s * 3, 142], [s * 26, 70], [s * 44, 20]], float), .7) * (1 - hand * (xx < nx + 5) * np.clip(skin, 0, 1) * (yy > ny + PAD + 40)) * al
        edge = np.clip(cv2.GaussianBlur(lap, (0, 0), 1.2) * 4 * (1 - cv2.GaussianBlur(lap, (0, 0), 1.2)), 0, 1)
        lv = .13 + (.10 if s < 0 else .02) + .05 * smooth(120, 0, yy - n[1])
        v = v * (1 - lap) + lv * lap
        v += edge * (.16 if s < 0 else .07) * lap
        v *= 1 - .4 * mask(n + np.array([[s * 78, 6], [s * 104, 54], [s * 84, 84], [s * 8, 156], [s * 3, 142], [s * 78, 74], [s * 96, 52]], float), 4) * (1 - lap) * (1 - skin)
    v += chin * 0
    # one lamp on the upper left, dark on the right: the light of the old films
    light = 1.16 - .50 * smooth(cx - 60, cx + 190, xx)
    v = np.clip(v * light, 0, 1)
    hv, hr, ha, hs = hat(cx, cy + PAD, deg, k)
    v = v * (1 - .72 * hs)
    v = v * (1 - ha) + hv * ha
    red = red * (1 - .35 * hs) * (1 - ha) + hr * ha
    A = np.maximum(al, ha)
    rim = np.clip(A - cv2.GaussianBlur(np.roll(A, 7, 1), (0, 0), 4), 0, 1) * A      # thin light on the left edge
    v = np.clip(v + rim * .34, 0, 1)
    v = np.clip((v - .02) * 1.06, 0, 1) ** .94
    stops = np.array([[0, 7, 5, 4], [.18, 38, 27, 20], [.45, 118, 90, 64], [.72, 205, 174, 130], [1, 252, 238, 208]], float)
    col = np.stack([np.interp(v, stops[:, 0], stops[:, c]) for c in (1, 2, 3)], -1) / 255
    rc = np.stack([np.interp(v, [0, .3, .7, 1], c) for c in ([.10, .52, .86, 1], [.01, .04, .22, .6], [.02, .06, .20, .5])], -1)
    red = np.clip(red, 0, 1)[..., None]
    col = col * (1 - red) + rc * red
    return np.dstack([np.clip(col, 0, 1), A])


def main():
    out, man, sheet = ROOT / 'assets/noir', {}, []
    out.mkdir(exist_ok=True)
    keep = set()
    for p in HEAD:
        im = Image.fromarray((noir(p) * 255 + .5).astype(np.uint8), 'RGBA').crop((250, 40, 1030, PAD + 640))
        sheet.append(im)
        im = im.resize((round(im.width * .86), round(im.height * .86)), Image.LANCZOS)
        tmp = out / 'tmp.webp'
        im.save(tmp, quality=84, method=6)
        name = f'm{p}.{hashlib.sha1(tmp.read_bytes()).hexdigest()[:8]}.webp'
        tmp.rename(out / name)
        man[str(p)] = 'assets/noir/' + name
        keep.add(name)
    for f in out.glob('m*.webp'):
        if f.name not in keep:
            f.unlink()
    (ROOT / 'data/mandy_noir.json').write_text(json.dumps(man, indent=1) + '\n')
    print({k: (ROOT / v).stat().st_size // 1024 for k, v in man.items()}, 'KB')
    if '--sheet' in sys.argv:
        h = sheet[0].height
        s = Image.new('RGB', (sheet[0].width * 3, h * 2), (46, 36, 28))
        for i, im in enumerate(sheet):
            s.paste(im, ((i % 3) * im.width, (i // 3) * h), im)
        s.resize((s.width * 2 // 3, s.height * 2 // 3), Image.LANCZOS).save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__':
    main()
