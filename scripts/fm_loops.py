#!/usr/bin/env python3
"""Loops de dança da Mandy para a NEXORA FM do site (Fase D9 do CLAUDE.md).

Uso:
  python3 scripts/fm_loops.py EDL PASTA_RGBA [id ...]

  EDL         out/nexora-cinco/w90-radio-fm/clips/edl_site.json (lista "loops": id, bpm, batidas)
  PASTA_RGBA  saída do montar.py com --rgba: PASTA_RGBA/<id>/NNNN.webp (busto sem fundo, 1080×1080, 30 qps)
  id ...      só estes loops (padrão: todos os da EDL que têm quadros)

Como gerar os quadros (dentro de out/nexora-cinco/w90-radio-fm/clips/):
  NXFM_WORK=PASTA_TRABALHO python3 montar.py edl_site.json SAIDA --rgba --so chill,groove,house,claps,metal,aku
  python3 ../../../../scripts/fm_loops.py edl_site.json SAIDA/rgba

Grava assets/fm/<id>.<hash>.av1.mp4 e .avc.mp4 em "alfa empilhado" (cor pré-multiplicada em cima, transparência embaixo,
como os loops da Fase M), o retrato parado assets/fm/mandy.<hash>.webp (para quem não tem WebGL) e o manifesto
data/fm_loops.json. Todos os loops usam o MESMO recorte (a Mandy fica no mesmo lugar em todos). bpm × batidas = a duração do
ciclo na velocidade natural do movimento; o site acelera ou desacelera pelo BPM da estação (loop "chill" = livre, sem BPM).
Animação nova do dono: acrescentar o clipe e o loop no edl_site.json, gerar os quadros, rodar este script e ligar a estação
ao loop em MOVES (scripts/radio_fm.py).
"""
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'fm')
MAN = os.path.join(ROOT, 'data', 'fm_loops.json')
OW, OH, FPS = 576, 720, 30          # 4:5, cada metade do vídeo empilhado
FREE = {'chill'}                    # loops sem BPM (velocidade natural sempre)


def frames(d):
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.webp'))


def bbox(paths):
    """Caixa que contém a Mandy em todos os quadros (amostrados) de todos os loops."""
    x0 = y0 = 10 ** 9; x1 = y1 = 0
    for p in paths:
        a = np.asarray(Image.open(p).getchannel('A')) > 8
        ys, xs = np.nonzero(a)
        if len(xs):
            x0, x1, y0, y1 = min(x0, xs.min()), max(x1, xs.max()), min(y0, ys.min()), max(y1, ys.max())
    return x0, y0, x1, y1


def crop_box(b, W=1080, H=1080):
    """Recorte 4:5 com folga, centrado na Mandy, dentro do quadro."""
    x0, y0, x1, y1 = b; pad = 18
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    if w / h > OW / OH: h = w * OH / OW
    else: w = h * OW / OH
    cx = (x0 + x1) / 2; top = max(0, y0 - pad)
    L = int(round(min(max(0, cx - w / 2), W - w))); T = int(round(min(top, H - h)))
    return L, T, int(round(L + w)), int(round(T + h))


def stacked(im):
    """RGBA → cor pré-multiplicada em cima, transparência em cinza embaixo (OW×2·OH, RGB)."""
    f = np.asarray(im, np.uint16)
    a = f[..., 3:4]
    rgb = ((f[..., :3] * a + 127) // 255).astype(np.uint8)
    return np.concatenate([rgb, np.repeat(a.astype(np.uint8), 3, axis=2)], axis=0)


def encode(stack, base):
    g = FPS * 3
    vf = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    tags = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    inp = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH * 2}', '-framerate', str(FPS), '-i', '-', '-vf', vf]
    tail = tags + ['-movflags', '+faststart', '-an']
    cmds = {'av1': inp + ['-c:v', 'libsvtav1', '-preset', '5', '-crf', '38', '-g', str(g), '-svtav1-params', 'tune=0:scd=0'] + tail + [base + '.av1.mp4'],
            'avc': inp + ['-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-profile:v', 'high', '-g', str(g), '-tag:v', 'avc1'] + tail + [base + '.avc.mp4']}
    raw = b''.join(s.tobytes() for s in stack)
    for c in cmds.values():
        subprocess.run(c, input=raw, check=True)
    return {k: base + ('.av1.mp4' if k == 'av1' else '.avc.mp4') for k in cmds}


def hashed(path, ext):
    h = hashlib.sha1(open(path, 'rb').read()).hexdigest()[:8]
    stem = os.path.basename(path)[:-len(ext)]
    dst = os.path.join(OUT, f'{stem}.{h}{ext}')
    os.replace(path, dst)
    return os.path.relpath(dst, ROOT)


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    edl, src = sys.argv[1], sys.argv[2]
    only = set(sys.argv[3:])
    cfg = json.load(open(edl))
    loops = [lp for lp in cfg['loops'] if os.path.isdir(os.path.join(src, lp['id'])) and (not only or lp['id'] in only)]
    if not loops:
        raise SystemExit('nenhum loop com quadros em ' + src)
    os.makedirs(OUT, exist_ok=True)
    man = json.load(open(MAN)) if os.path.exists(MAN) else {'loops': {}}
    # o recorte é guardado no manifesto: loops novos usam o mesmo (a Mandy não muda de lugar entre os loops)
    if 'crop' not in man:
        sample = [p for lp in cfg['loops'] if os.path.isdir(os.path.join(src, lp['id'])) for p in frames(os.path.join(src, lp['id']))[::3]]
        man['crop'] = list(crop_box(bbox(sample)))
    box = tuple(man['crop'])
    print('recorte', box)
    for lp in loops:
        fs = frames(os.path.join(src, lp['id']))
        ims = [Image.open(p).convert('RGBA').crop(box).resize((OW, OH), Image.LANCZOS) for p in fs]
        old = man['loops'].get(lp['id'], {})
        for k in ('av1', 'avc'):
            if old.get(k) and os.path.exists(os.path.join(ROOT, old[k])):
                os.remove(os.path.join(ROOT, old[k]))
        files = encode([stacked(im) for im in ims], os.path.join(OUT, lp['id']))
        e = {k: hashed(v, '.av1.mp4' if k == 'av1' else '.avc.mp4') for k, v in files.items()}
        e.update(bpm=lp['bpm'], d=round(len(fs) / FPS, 3), n=len(fs))
        if lp['id'] in FREE:
            e['free'] = 1
        man['loops'][lp['id']] = e
        kb = {k: os.path.getsize(os.path.join(ROOT, v)) // 1024 for k, v in e.items() if k in ('av1', 'avc')}
        print(f"{lp['id']}: {len(fs)} quadros ({e['d']} s, {lp['bpm']} BPM) · AV1 {kb['av1']} KB · H.264 {kb['avc']} KB")
        if lp['id'] == 'chill':
            if man.get('poster') and os.path.exists(os.path.join(ROOT, man['poster'])):
                os.remove(os.path.join(ROOT, man['poster']))
            p = os.path.join(OUT, 'mandy.webp')
            ims[0].save(p, 'WEBP', quality=86, method=6)
            man['poster'] = hashed(p, '.webp')
    json.dump(man, open(MAN, 'w'), indent=1, sort_keys=True)
    print('manifesto:', os.path.relpath(MAN, ROOT))


if __name__ == '__main__':
    main()
