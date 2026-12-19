#!/usr/bin/env python3
"""Pacote para o GPT montar os prompts de 5 animações novas da Mandy (Fase M, 19/12/2026).

Uso: python3 scripts/mandy_anim_pack.py [PASTA_SAIDA]   (padrão: out/mandy-animacoes-gpt)

Grava, no formato do kit (1080x1920, fundo verde de chroma, mesmo lugar e tamanho das poses do site):
  01_present.png, 02_count.png, 03_finger_up.png, 04_invite.png  -> poses do site, sem mudança
  05_thinking.png  -> busto "pensando" do terminal (assets/mt/b08) + pernas da pose parada (p8),
                      deslocadas 32 px no molde: o busto do terminal é recorte exato da figura inteira
                      (mesma escala), e o "pensando" fica 32 px à direita da pose parada.
  ref_A_poses_da_mandy.png, ref_B_movimento_dos_loops_atuais.png -> referências para o GPT
Cada imagem é o frame inicial E o final do vídeo (mesma imagem: o loop fecha sem pulo).
Ao converter o vídeo do "pensando", o centro dos pés no molde é ~361.8 (FEET_X do mandy_loops.py).
"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from mandy_loops import KIT, POSES  # noqa: E402

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NEW = [('01', 'present'), ('02', 'count'), ('03', 'finger_up'), ('04', 'invite'), ('05', 'thinking')]
THINK_DX = 32  # px do molde (731x1100)


def stills():
    """Poses 0-7 de corpo inteiro (731x1100, RGBA), na ordem do site."""
    fs = sorted(f for f in glob.glob(os.path.join(ROOT, 'assets', 'p[0-9].*.webp')) if '-s.' not in f)
    return {POSES[i]: Image.open(f).convert('RGBA') for i, f in enumerate(fs[:8])}


def thinking(idle):
    """Busto 'pensando' do terminal + pernas da pose parada, no molde 731x1100."""
    b = Image.open(glob.glob(os.path.join(ROOT, 'assets', 'mt', 'b08.*.webp'))[0]).convert('RGBA')
    k = 922 / b.width                                    # recorte do busto: (-132, 0, 922, 643) no molde
    b = b.resize((922, round(b.height * k)), Image.LANCZOS)
    top = Image.new('RGBA', idle.size, (0, 0, 0, 0))
    top.paste(b, (-132, 0), b)
    legs = Image.new('RGBA', idle.size, (0, 0, 0, 0))
    legs.paste(idle, (THINK_DX, 0), idle)
    A, B = (np.asarray(x, dtype=float) for x in (top, legs))
    y = np.arange(idle.height, dtype=float)[:, None, None]
    w = np.clip((y - 585) / (630 - 585), 0, 1)           # emenda no short (o busto acaba em y~643)
    pa, pb = A.copy(), B.copy()
    pa[..., :3] *= A[..., 3:] / 255
    pb[..., :3] *= B[..., 3:] / 255
    C = pa * (1 - w) + pb * w
    out = C.copy()
    out[..., :3] = np.where(C[..., 3:] > 0, C[..., :3] * 255 / np.maximum(C[..., 3:], 1e-6), 0)
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'), 'RGBA')


def kit(im):
    k = KIT['k']
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    bg = Image.new('RGB', (KIT['W'], KIT['H']), KIT['green'])
    bg.paste(im, (KIT['x0'], KIT['y0']), im)
    return bg


def label(d, xy, text, size=22, fill=(235, 238, 255), bold=False):
    d.text(xy, text, font=ImageFont.truetype(FONT_B if bold else FONT, size), fill=fill)


def ref_poses(figs, path):
    order = [('wave', 'aceno', 'JÁ TEM VÍDEO'), ('point', 'apontando', 'JÁ TEM VÍDEO'),
             ('idle', 'parada', 'JÁ TEM VÍDEO'), ('present', 'apresentando', 'NOVO · VÍDEO 1'),
             ('count', 'contando', 'NOVO · VÍDEO 2'), ('finger_up', 'dedo para cima', 'NOVO · VÍDEO 3'),
             ('invite', 'convidando', 'NOVO · VÍDEO 4'), ('thinking', 'pensando', 'NOVO · VÍDEO 5')]
    W, H, pad = 300, 452, 70
    sheet = Image.new('RGB', (W * len(order), H + pad + 60), (28, 30, 38))
    d = ImageDraw.Draw(sheet)
    label(d, (16, 12), 'MANDY · NEXORA — mesma personagem em todas as poses (não mudar rosto, cabelo, roupa nem luz)',
          24, bold=True)
    for i, (n, pt, st) in enumerate(order):
        im = figs[n].resize((W, round(figs[n].height * W / figs[n].width)), Image.LANCZOS)
        sheet.paste(im, (i * W, pad), im)
        c = (120, 230, 140) if st.startswith('NOVO') else (150, 160, 190)
        label(d, (i * W + 12, pad + H + 6), pt, 21, bold=True)
        label(d, (i * W + 12, pad + H + 32), st, 17, fill=c)
    sheet.save(path)


def ref_motion(path):
    rows = [('wave', 'Loop que já está no site: "aceno" (5,5 s). A mão balança pouco, o corpo quase não se mexe.'),
            ('idle', 'Loop que já está no site: "parada" (5,5 s). Só respiração, piscar e um leve balanço.')]
    fw, n = 220, 7
    fh = round(fw * 1100 / 732)
    sheet = Image.new('RGB', (fw * n, (fh + 50) * len(rows) + 50), (28, 30, 38))
    d = ImageDraw.Draw(sheet)
    label(d, (16, 12), 'É ESTE O RITMO: movimento pequeno e suave, pés parados, câmera parada, fim igual ao começo',
          22, bold=True)
    for r, (pose, txt) in enumerate(rows):
        src = glob.glob(os.path.join(ROOT, 'assets', 'mandy', f'{pose}-full.*.avc.mp4'))[0]
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale=732:2200', '-f', 'rawvideo',
                              '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, 2200, 732, 3)
        idx = np.linspace(0, len(fr) - 1, n).round().astype(int)
        y0 = 50 + r * (fh + 50)
        label(d, (16, y0 + 8), txt, 19)
        for j, i in enumerate(idx):
            # alfa empilhado: cor pré-multiplicada em cima, alfa embaixo -> compõe sobre o fundo da folha
            col, al = fr[i, :1100].astype(float), fr[i, 1100:, :, :1].astype(float) / 255
            rgb = col + np.array([28, 30, 38], float) * (1 - al)
            im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8'), 'RGB').resize((fw, fh), Image.LANCZOS)
            sheet.paste(im, (j * fw, y0 + 40))
    sheet.save(path)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'mandy-animacoes-gpt')
    os.makedirs(out, exist_ok=True)
    figs = stills()
    figs['thinking'] = thinking(figs['idle'])
    for num, n in NEW:
        p = os.path.join(out, f'{num}_{n}.png')
        kit(figs[n]).save(p, optimize=True)
        print('frame:', p)
    ref_poses(figs, os.path.join(out, 'ref_A_poses_da_mandy.png'))
    ref_motion(os.path.join(out, 'ref_B_movimento_dos_loops_atuais.png'))
    print('ok:', out)


if __name__ == '__main__':
    main()
