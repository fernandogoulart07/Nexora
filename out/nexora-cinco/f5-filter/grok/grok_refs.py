"""Primeiros quadros (16:9) das tomadas do Grok do filme The Filter · 39 of 482, no tom da NEXORA.
Uso: python3 grok_refs.py   (grava A_chuva.png, B_inspecao.png e D_mandy.png nesta pasta; a tomada C é só texto)
Cores da NEXORA: fundo #030409, azul-marinho #0a1233, cobalto #2445ff, dourado #ffc56e.
"""
import glob, os
import numpy as np
from PIL import Image, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
W, H = 1920, 1080
rng = np.random.default_rng(482)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


BG, NAVY, COB, COB3, GOLD, AMBER = map(hexc, ['030409', '0a1233', '2445ff', '8fa3ff', 'ffc56e', 'f0a83c'])


def vgrad(top, bot, y0=0, y1=H):
    k = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)[..., None]
    return top * (1 - k) + bot * k


def glow(img, cx, cy, r, col, a):
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    img += col * (a * np.exp(-d * d))[..., None]


def orb(img, cx, cy, r, core, a=1.0, glow_a=.35):
    """bolha de vidro: volume translúcido, aro fino e reflexo (mesmo desenho dos sprites do filme)"""
    x0, x1, y0, y1 = int(max(0, cx - r * 3)), int(min(W, cx + r * 3)), int(max(0, cy - r * 3)), int(min(H, cy + r * 3))
    if x1 <= x0 or y1 <= y0:
        return
    sx, sy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
    d = np.sqrt((sx - cx) ** 2 + (sy - cy) ** 2) / r
    reg = img[y0:y1, x0:x1]
    reg += core * (glow_a * a * np.exp(-(d / 1.6) ** 2))[..., None]
    inside = np.clip((1 - d) * r, 0, 1)
    dh = np.sqrt((sx - (cx - r * .16)) ** 2 + (sy - (cy - r * .28)) ** 2) / r
    body = np.clip(.18 + .55 * d ** 2.2, 0, 1)
    col = core * body[..., None] + np.array([1, 1, 1]) * (.5 * np.exp(-(dh / .28) ** 2))[..., None]
    rim = np.exp(-((d - .93) / .035) ** 2) * .5
    col = col + np.array([1, 1, 1]) * rim[..., None] * .6
    k = (inside * a * np.clip(.35 + .65 * d ** 1.5 + .6 * np.exp(-(dh / .3) ** 2), 0, 1))[..., None]
    reg[:] = reg * (1 - k * .55) + col * k


def grain(img, s=.018):
    return img + rng.normal(0, s, img.shape).astype(np.float32)


def save(img, name):
    im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8))
    im.save(os.path.join(D, name), optimize=True)
    print('gravado', name, im.size)


# ---------------------------------------------------------------- A · chuva de lançamentos (mar escuro, bolhas subindo)
def shot_a(plate=False):
    hz = 610
    img = vgrad(np.array([.004, .006, .014]), NAVY * .9, 0, hz)
    img[hz:] = vgrad(NAVY * .35, BG * .6, hz, H)[hz:]
    glow(img, W * .5, hz, 900, COB * .55, .55)
    glow(img, W * .5, hz, 300, COB3 * .5, .35)
    sea = yy > hz
    rip = (np.sin(yy * .9 + np.sin(xx * .004) * 6) * .5 + .5) * np.exp(-(yy - hz) / 380)
    img[sea] += (COB * .07)[None] * rip[sea][:, None]
    orbs = []
    for _ in range(170):
        z = rng.uniform(0, 1) ** 1.6                    # 0 = longe (horizonte), 1 = perto
        x = rng.uniform(-.1, 1.1) * W
        r = 3 + 26 * z
        y = hz - 8 - rng.uniform(0, 1) ** 1.8 * (60 + 520 * z) + 40 * z
        c = GOLD if rng.uniform() < .22 else (COB3 if rng.uniform() < .5 else COB * 1.25)
        orbs.append((z, x, y, r, c))
    orbs.sort(key=lambda o: o[0])
    if plate:
        orbs = []   # fundo da cena substituta: as bolhas são desenhadas no filme, em movimento
    refl = np.zeros_like(img)
    for z, x, y, r, c in orbs:   # reflexo esticado no mar
        yr = 2 * hz - y
        if yr < H:
            d = np.sqrt(((xx - x) / (r * 1.2)) ** 2 + ((yy - yr) / (r * 4)) ** 2)
            refl += c * (np.exp(-d * d) * .25)[..., None]
    refl = np.array(Image.fromarray((np.clip(refl, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
    img += refl * sea[..., None]
    for z, x, y, r, c in orbs:
        orb(img, x, y, r, c, a=.55 + .45 * z, glow_a=.5)
    haze = np.exp(-((yy - hz) / 160) ** 2)[..., None] * COB3 * .08
    img += haze
    vig = 1 - .55 * (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .75)) ** 2)
    img *= np.clip(vig, .2, 1)[..., None]
    save(img if plate else grain(img), '../plates/A_plate.png' if plate else 'A_chuva.png')


# ---------------------------------------------------------------- B · inspeção do contrato (bolha única no pedestal)
def shot_b(plate=False):
    img = vgrad(np.array([.006, .008, .02]), BG, 0, H)
    glow(img, W * .5, 300, 700, NAVY * 2.2, .5)
    floor = 770
    img[floor:] = vgrad(np.array([.016, .02, .045]), BG * .5, floor, H)[floor:]
    # pedestal (cilindro escuro com aro de luz)
    pw, ph, px = 300, 230, W * .5
    m = (np.abs(xx - px) < pw / 2) & (yy > floor - ph) & (yy < floor + 20)
    shade = .03 + .05 * np.cos((xx - px) / (pw / 2) * 1.4) ** 2
    img[m] = (np.array([.02, .025, .05]) + shade[m][:, None] * COB3 * .5)
    top = np.exp(-(((xx - px) / (pw / 2)) ** 2 + ((yy - (floor - ph)) / 16) ** 2) * 1.0) * (np.abs(xx - px) < pw / 2)
    img += (COB3 * .35)[None, None] * top[..., None]
    cy, r = floor - ph - 172, 170
    orb(img, px, cy, r, COB * 1.1, a=1, glow_a=.55)
    # rede dourada bem fraca dentro (o laser vai revelar no vídeo)
    d = np.sqrt((xx - px) ** 2 + (yy - cy) ** 2) / r
    net = ((np.abs(np.sin((xx - px) * .09)) < .06) | (np.abs(np.sin((yy - cy) * .09)) < .06)) & (d < .82)
    if not plate:
        img[net] += GOLD * .06
    # plano do laser entrando pela esquerda
    lz = np.exp(-((xx - (px - r * 1.55)) / 3.0) ** 2) * (np.abs(yy - cy) < r * 1.35)
    if not plate:   # na cena substituta o laser é desenhado no filme, em movimento
        img += (COB3 * .9)[None, None] * lz[..., None]
        glow(img, px - r * 1.55, cy, 120, COB3, .25)
    # reflexo no chão
    refl = img[::-1].copy()
    rk = np.clip((yy - floor) / 260, 0, 1)
    ref_src = np.roll(refl, 2 * floor - H, axis=0)
    img[floor:] += (ref_src[floor:] * .18 * (1 - rk[floor:])[..., None])
    img += (COB3 * .05) * np.exp(-((yy - 520) / 380) ** 2)[..., None]
    vig = 1 - .6 * (((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
    img *= np.clip(vig, .15, 1)[..., None]
    save(img if plate else grain(img), '../plates/B_plate.png' if plate else 'B_inspecao.png')


# ---------------------------------------------------------------- C · a venda (pilha de moedas numa plataforma de vidro)
def coin(img, cx, cy, rx, ry, th, a=1):
    """moeda dourada vista de lado/cima: corpo (espessura) + face elíptica com aro"""
    side = (np.abs(xx - cx) < rx) & (yy > cy) & (yy < cy + th) & (((xx - cx) / rx) ** 2 <= 1)
    shade = .55 + .45 * np.cos((xx - cx) / rx * 1.4)
    img[side] = img[side] * (1 - a) + (AMBER * .55 * shade[side][:, None]) * a
    eb = ((xx - cx) / rx) ** 2 + ((yy - (cy + th)) / ry) ** 2 <= 1
    img[eb & (yy > cy + th - 1)] = img[eb & (yy > cy + th - 1)] * (1 - a) + AMBER * .45 * a
    e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    face = e <= 1
    hi = np.exp(-(((xx - (cx - rx * .3)) / (rx * .5)) ** 2 + ((yy - (cy - ry * .3)) / (ry * .6)) ** 2))
    col = GOLD * (.7 + .3 * hi)[..., None] + np.array([1, 1, 1]) * (.35 * hi)[..., None]
    ring = (e > .72) & (e <= .8)
    col[ring] *= .8
    img[face] = img[face] * (1 - a) + col[face] * a


def shot_c():
    img = vgrad(np.array([.012, .008, .006]), BG, 0, H)
    glow(img, W * .5, 560, 600, AMBER * .5, .35)
    py = 700
    # plataforma de vidro
    plat = (np.abs(xx - W * .5) < 470) & (yy > py) & (yy < py + 26)
    img[plat] = img[plat] * .4 + np.array([.12, .1, .07])
    edge = np.exp(-((yy - py) / 2.2) ** 2) * (np.abs(xx - W * .5) < 470)
    img += (GOLD * .7)[None, None] * edge[..., None]
    under = np.exp(-((yy - (py + 40)) / 60) ** 2) * np.exp(-((xx - W * .5) / 520) ** 2)
    img += (AMBER * .18)[None, None] * under[..., None]
    # pilha de moedas
    cx, rx, ry, th = W * .5 + 40, 118, 34, 15
    for k in range(9):
        jitter = rng.uniform(-6, 6)
        coin(img, cx + jitter, py - 8 - k * (th + 2) - ry * .15, rx, ry, th)
    # uma moeda no alto, já deslizando para a borda
    coin(img, cx + 190, py - 8 - 9 * (th + 2) - ry * .15 + 6, rx, ry, th)
    # duas moedas soltas ao lado
    coin(img, cx - 330, py - 6 - ry * .2, rx * .9, ry * .9, th * .9)
    coin(img, cx - 205, py - 6 - ry * .2, rx * .9, ry * .9, th * .9)
    img += (GOLD * .05) * np.exp(-((yy - 420) / 300) ** 2)[..., None]
    vig = 1 - .62 * (((xx - W / 2) / (W * .58)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
    img *= np.clip(vig, .12, 1)[..., None]
    save(grain(img), 'C_venda.png')


# ---------------------------------------------------------------- D · a Mandy apresentando os sobreviventes (plano médio)
def shot_d():
    img = vgrad(np.array([.006, .008, .022]), BG, 0, H)
    glow(img, W * .62, 470, 820, NAVY * 2.4, .6)
    # bolhas sobreviventes à direita (douradas, fora de foco algumas)
    pts = []
    for _ in range(39):
        x = rng.uniform(.56, 1.02) * W; y = rng.uniform(.1, .92) * H
        r = rng.uniform(10, 42)
        pts.append((r, x, y))
    pts.sort()
    layer = np.zeros_like(img)
    for r, x, y in pts:
        orb(layer, x, y, r, GOLD if rng.uniform() < .7 else COB3, a=.9, glow_a=.6)
    far = np.array(Image.fromarray((np.clip(layer, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    img += far * .9
    # Mandy (arte oficial do site, pose "present"), plano médio à esquerda
    src = sorted(f for f in glob.glob(os.path.join(ROOT, 'assets', 'p[0-9].*.webp')) if '-s.' not in f)[1]
    m = Image.open(src).convert('RGBA')
    s = 2.25
    m = m.resize((int(m.width * s), int(m.height * s)), Image.LANCZOS)
    a = np.asarray(m, np.float32) / 255
    ox, oy = 90, 46
    h = min(H - oy, a.shape[0]); w = min(W - ox, a.shape[1])
    rgb, al = a[:h, :w, :3], a[:h, :w, 3:]
    # luz de recorte: fria à esquerda, quente à direita (como no site), por dentro da silhueta
    alb = np.asarray(Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    edge = np.clip(al[..., 0] - alb, 0, 1)
    gx = np.gradient(alb, axis=1)
    cool = np.clip(gx * 40, 0, 1) * edge; warm = np.clip(-gx * 40, 0, 1) * edge
    rgb = rgb * .92 + cool[..., None] * COB3 * 1.4 + warm[..., None] * GOLD * 1.2
    reg = img[oy:oy + h, ox:ox + w]
    reg[:] = reg * (1 - al) + np.clip(rgb, 0, 1) * al
    vig = 1 - .5 * (((xx - W / 2) / (W * .65)) ** 2 + ((yy - H / 2) / (H * .8)) ** 2)
    img *= np.clip(vig, .2, 1)[..., None]
    save(grain(img, .012), 'D_mandy.png')


if __name__ == '__main__':
    shot_a(); shot_b(); shot_d()
    shot_a(plate=True); shot_b(plate=True)   # C é só texto (sem imagem): o desenho das moedas puxaria o vídeo para o estilo de desenho
