#!/usr/bin/env python3
"""Frames das 5 animações novas da Mandy, para gerar no Grok (Fase M, 19/12/2026).

Uso: python3 scripts/mandy_anim_pack.py [PASTA_SAIDA]   (padrão: out/mandy-animacoes-grok)
As instruções e os prompts do Grok ficam à mão na mesma pasta (00_INSTRUCOES_PARA_O_GROK.md).

Grava, no formato do kit (1080x1920, fundo verde de chroma, mesmo lugar e tamanho das poses do site):
  01_present.png, 02_count.png, 03_finger_up.png, 04_invite.png  -> poses do site, sem mudança
  05_thinking.png  -> busto "pensando" do terminal (assets/mt/b08) + pernas da pose parada (p8),
                      deslocadas 32 px no molde: o busto do terminal é recorte exato da figura inteira
                      (mesma escala), e o "pensando" fica 32 px à direita da pose parada.
Cada imagem é o frame inicial E o final do vídeo (mesma imagem: o loop fecha sem pulo).
Ao converter o vídeo do "pensando", o centro dos pés no molde é ~361.8 (FEET_X do mandy_loops.py).
"""
import glob, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from mandy_loops import KIT, POSES  # noqa: E402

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


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'mandy-animacoes-grok')
    os.makedirs(out, exist_ok=True)
    figs = stills()
    figs['thinking'] = thinking(figs['idle'])
    for num, n in NEW:
        p = os.path.join(out, f'{num}_{n}.png')
        kit(figs[n]).save(p, optimize=True)
        print('frame:', p)
    print('ok:', out)


if __name__ == '__main__':
    main()
