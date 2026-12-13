# Biblioteca de animações da Mandy para a NEXORA FM: cada animação que o dono manda vira um "clipe tratado" guardado aqui,
# pronto para ser ligado às outras depois (pedido do dono em 13/12/2026: "você faz o trabalho nelas, deixando suaves e no
# padrão da rádio em looping; depois que eu mandar todas e pedir, você conecta tudo de uma vez").
#
#   1. montar.py edl_site.json PASTA --rgba-clipe gNN   (clipe inteiro sem fundo, sem tranco, no enquadramento do terminal)
#   2. python3 biblioteca.py PASTA gNN --tipo interacao|danca --energia 1-5 --tags calma,cabeca --desc "..."
#
# O que este script faz com os quadros:
#   - recorta igual aos loops do site (caixa "crop" de data/fm_loops.json, 576×720) e iguala a cor à das animações que já
#     estão no site (ganho por canal medido no moletom e na pele, contra a referência biblioteca/_ref_cor.json);
#   - acha os loops (trechos em que o último quadro volta ao primeiro com a mesma pose E o mesmo movimento) e fecha a emenda
#     com uma ponte interpolada por movimento (fluxo óptico, as duas pontas andando: sem fusão, sem imagem dupla);
#   - mede, quadro a quadro, a distância até a pose neutra (de pé, olhando para a câmera, como todas as animações começam):
#     são os pontos de ligação entre animações diferentes, usados quando tudo for conectado;
#   - grava biblioteca/gNN/clipe.mp4 (o clipe tratado inteiro, alfa empilhado, alta qualidade), loop_K.mp4 (cada loop em
#     alfa empilhado, igual ao formato do site), previa.mp4 (como fica na rádio, para o dono ver) e info.json.
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
BIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'biblioteca')
OW, OH, FPS = 576, 720, 30


# ---------- quadros ----------
_x = np.arange(OW, dtype=np.float32)
EDGE = np.clip(np.minimum(_x + .5, OW - .5 - _x) / 26, 0, 1)[None, :] ** 1.5   # 26 px de esfumado nas laterais
def load(d, box):
    fs = sorted(f for f in os.listdir(d) if f.endswith('.webp'))
    out = []
    for f in fs:
        im = Image.open(os.path.join(d, f)).convert('RGBA').crop(box).resize((OW, OH), Image.LANCZOS)
        a = np.asarray(im, np.float32)
        a[..., 3] *= EDGE                                     # braço que passa da moldura some suave, sem corte reto
        a[..., :3] *= a[..., 3:4] / 255                     # cor pré-multiplicada (como no site)
        out.append(a)
    return np.array(out)


def masks(f):
    """moletom (azul) e pele, para medir cor e achar as mãos"""
    r, g, b, a = f[..., 0], f[..., 1], f[..., 2], f[..., 3]
    al = np.maximum(a, 1) / 255
    R, G, B = r / al, g / al, b / al
    hood = (a > 200) & (B > R * 1.6) & (B > 60)
    skin = (a > 200) & (R > B + 20) & (R > 70) & (R > G)
    return hood, skin, (R, G, B)


def color_stats(fr):
    hs, ss = [], []
    for f in fr[::max(1, len(fr) // 12)]:
        hood, skin, (R, G, B) = masks(f)
        hs.append([R[hood].mean(), G[hood].mean(), B[hood].mean()]); ss.append([R[skin].mean(), G[skin].mean(), B[skin].mean()])
    return np.mean(hs, 0), np.mean(ss, 0)


def feats(fr):
    out = []
    for f in fr:
        a = f[..., 3] / 255; lum = (.3 * f[..., 0] + .59 * f[..., 1] + .11 * f[..., 2]) / 255
        _, skin, _ = masks(f)
        ds = lambda x: np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).resize((48, 60), Image.BILINEAR), np.float32) / 255
        # rosto em detalhe (olhos abertos/fechados, boca, para onde olha): no corpo inteiro reduzido isso some
        hy, hx = head_box(f); face = lum[hy[0]:hy[1], hx[0]:hx[1]]
        fd = np.asarray(Image.fromarray((np.clip(face, 0, 1) * 255).astype(np.uint8)).resize((40, 44), Image.BILINEAR), np.float32) / 255
        out.append(np.concatenate([ds(a).ravel(), ds(lum).ravel(), 2 * ds(skin.astype(np.float32)).ravel(), 1.5 * fd.ravel()]))
    return np.array(out)


HEAD = {}
def head_box(f):
    """Caixa fixa em volta da cabeça (medida uma vez, no 1º quadro analisado: todas as animações têm o mesmo enquadramento)."""
    if 'b' not in HEAD:
        a = f[..., 3] > 128; ys, xs = np.nonzero(a); top = ys.min()
        row = np.nonzero(a[top + 40])[0]; cx = int((row.min() + row.max()) / 2)
        HEAD['b'] = ((max(0, top - 20), top + 260), (max(0, cx - 140), min(OW, cx + 140)))
    return HEAD['b']


# ---------- ponte por fluxo óptico ----------
def _flow():
    import cv2
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    return cv2, d


CV = None
def morph(I0, I1, t):
    """Quadro intermediário entre I0 e I1 (peso t), movendo os pixels pelo fluxo óptico dos dois lados (não é fusão)."""
    global CV
    CV = CV or _flow(); cv2, dis = CV
    g = lambda f: np.clip(.3 * f[..., 0] + .59 * f[..., 1] + .11 * f[..., 2] * .8 + f[..., 3] * .2, 0, 255).astype(np.uint8)
    F01 = dis.calc(g(I0), g(I1), None); F10 = dis.calc(g(I1), g(I0), None)
    Ft0 = -(1 - t) * t * F01 + t * t * F10; Ft1 = (1 - t) ** 2 * F01 - t * (1 - t) * F10
    h, w = I0.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wp = lambda I, F: cv2.remap(I, gx + F[..., 0], gy + F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    o = (1 - t) * wp(I0, Ft0) + t * wp(I1, Ft1)
    o[..., :3] = np.minimum(o[..., :3], o[..., 3:4]); return o


def close_loop(fr, s, e, m):
    """Loop [s, e): os últimos m quadros andam até a pose dos quadros antes de s (as duas pontas em movimento)."""
    seg = [f.copy() for f in fr[s:e]]
    for k in range(m):
        x = (k + 1) / (m + 1); t = x * x * (3 - 2 * x)
        seg[e - s - m + k] = morph(fr[e - m + k], fr[s - m + k], t)
    return seg


# ---------- busca dos loops ----------
def seam(D, s, e, m):
    """custo da emenda e → s: a janela [e-m, e+1] tem de bater com [s-m, s+1] (mesma pose e mesmo movimento)"""
    ks = [k for k in range(-m, 2) if e + k < len(D)]
    return np.mean([D[e + k, s + k] for k in ks]) if len(ks) > m // 2 else 9


def find_loops(F, fps, lmin, lmax, m, want):
    n = len(F); D = np.sqrt(((F[:, None] - F[None]) ** 2).mean(-1))
    step = np.array([D[i, i + 1] for i in range(n - 1)]); mv = np.median(step)
    cand = []
    for s in range(m, n):
        for e in range(s + int(lmin * fps), min(n, s + int(lmax * fps)) + 1):
            if e - m < s + 4: continue
            # a pose de e (e o movimento em volta) tem de bater com a de s: compara a janela [e-m, e+1] com [s-m, s+1]
            cand.append((seam(D, s, e, m) / mv, s, e))
    cand.sort()
    pick = []
    for c, s, e in cand:
        if c > 2 * cand[0][0] + 4: break                       # emenda bem pior que a melhor: não vale
        # diferente dos já escolhidos: não pode ser quase o mesmo trecho (pontas a menos de 0,5 s ou 60% em comum)
        if all((abs(s - s2) > fps * .5 or abs(e - e2) > fps * .5) and min(e, e2) - max(s, s2) < .6 * min(e - s, e2 - s2) for _, s2, e2 in pick):
            pick.append((c, s, e))
        if len(pick) >= want: break
    return pick, mv, D


def beats(F, s, e, fps):
    """BPM natural do loop [s, e): o loop tem um número inteiro de batidas b; escolhe o b cuja batida (L/b) mais se repete no
    movimento (autocorrelação da quantidade de movimento quadro a quadro). Batida entre 0,33 e 0,9 s (67–180 BPM)."""
    m = np.sqrt(((F[s + 1:e] - F[s:e - 1]) ** 2).mean(-1)); m = m - m.mean(); L = (e - s) / fps
    mm = np.concatenate([m, m])                                           # o loop se repete: correlação circular
    ac = lambda lag: float(np.dot(m, mm[lag:lag + len(m)]) / max(np.dot(m, m), 1e-9))
    best = None
    # loop de dança = compassos inteiros (4 tempos): é o que deixa trocar de animação no fim da frase musical
    bs = [b for b in range(4, 33, 4) if .33 <= L / b <= .9] or [b for b in range(2, 33, 2) if .33 <= L / b <= .9] or list(range(1, 33))
    for b in bs:
        per = L / b
        if not .3 <= per <= 1.2: continue
        lag = per * fps; sc = (ac(int(np.floor(lag))) * (1 - lag % 1) + ac(int(np.ceil(lag))) * (lag % 1))
        sc += .15 * (b % 2 == 0) + .1 * (b % 4 == 0)                       # frases de 2 e 4 tempos são mais comuns
        sc -= .4 * abs(np.log2(60 / per / 115))                             # dança de rádio: perto de 90–140 BPM
        if best is None or sc > best[0]: best = (sc, b)
    if not best: return None
    return {'batidas': best[1], 'bpm': round(60 * best[1] / L, 2), 'confianca': round(float(best[0]), 2)}


# ---------- vídeo ----------
def stacked(f):
    a = np.clip(f[..., 3:4], 0, 255)
    return np.concatenate([np.clip(f[..., :3], 0, 255), np.repeat(a, 3, 2)], 0).astype(np.uint8)


def enc(frames, path, crf, codec='avc'):
    vf = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    tags = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    c = (['-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-profile:v', 'high', '-g', str(FPS * 3), '-tag:v', 'avc1'] if codec == 'avc'
         else ['-c:v', 'libsvtav1', '-preset', '5', '-crf', str(crf), '-g', str(FPS * 3), '-svtav1-params', 'tune=0:scd=0'])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH * 2}', '-framerate', str(FPS),
                          '-i', '-', '-vf', vf] + c + tags + ['-movflags', '+faststart', '-an', path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(stacked(f).tobytes())
    p.stdin.close(); p.wait()


def preview(loops, path, cor='#7d8fff', secs=8):
    """Como fica na rádio: fundo escuro com brilho na cor da estação e cada loop repetido ~secs segundos."""
    from PIL import ImageFilter
    W, H = 720, 900; cc = np.array([int(cor[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt((x - W / 2) ** 2 + ((y - 470) * 1.15) ** 2) / 560
    bg = np.array([3, 4, 9], np.float32) + (cc - np.array([3, 4, 9], np.float32)) * (np.clip(1 - d, 0, 1) ** 2 * .3)[..., None]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    ox, oy = (W - OW) // 2, 120
    for seg in loops:
        reps = max(2, int(round(secs * FPS / len(seg)))) if secs else 1
        for _ in range(reps):
            for f in seg:
                a = f[..., 3:4] / 255
                glow = np.asarray(Image.fromarray(f[..., 3].astype(np.uint8)).filter(ImageFilter.GaussianBlur(30)), np.float32)[..., None] / 255 * .4
                o = bg.copy(); reg = o[oy:oy + OH, ox:ox + OW]
                reg[:] = reg * (1 - glow) + cc * glow
                reg[:] = f[..., :3] + reg * (1 - a)
                p.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rgba'); ap.add_argument('id')
    ap.add_argument('--tipo', default='danca', choices=['danca', 'interacao'])
    ap.add_argument('--energia', type=int, default=3, help='1 = bem calma … 5 = agitada')
    ap.add_argument('--tags', default=''); ap.add_argument('--desc', default='')
    ap.add_argument('--loops', type=int, default=3, help='quantos loops procurar')
    ap.add_argument('--lmin', type=float, default=1.5); ap.add_argument('--lmax', type=float, default=8)
    ap.add_argument('--emenda', type=int, default=6, help='quadros da ponte que fecha cada loop')
    ap.add_argument('--fixo', default='', help='loops escolhidos à mão: de-ate,de-ate (quadros), no lugar da busca')
    ap.add_argument('--entrada', default='', help='de-ate: trecho natural da pose neutra até o começo do loop (para frente = entra, '
                    'ao contrário = sai); a prévia mostra entrada, loop e saída')
    ap.add_argument('--cor', default='#7d8fff', help='cor da estação na prévia')
    A = ap.parse_args()
    man = json.load(open(os.path.join(ROOT, 'data', 'fm_loops.json')))
    box = tuple(man['crop'])
    fr = load(A.rgba, box)
    print(A.id, len(fr), 'quadros', flush=True)

    # cor igual à das animações do site (referência medida nos loops atuais)
    refp = os.path.join(BIB, '_ref_cor.json')
    hood, skin = color_stats(fr)
    if os.path.exists(refp):
        ref = json.load(open(refp)); gain = np.clip((np.array(ref['moletom']) + np.array(ref['pele'])) / (hood + skin), .85, 1.15)
    else:
        gain = np.ones(3)
    fr[..., :3] = np.minimum(fr[..., :3] * gain, fr[..., 3:4])
    print('cor: moletom', hood.round(1), 'pele', skin.round(1), '→ ganho', gain.round(3))

    # loops: busca automática ou trechos escolhidos à mão (conferidos na prévia: olhos, mãos, rosto)
    F = feats(fr)
    if A.fixo:
        D = np.sqrt(((F[:, None] - F[None]) ** 2).mean(-1)); mv = np.median([D[i, i + 1] for i in range(len(F) - 1)])
        pick = [(seam(D, s, e, A.emenda) / mv, s, e) for s, e in (map(int, x.split('-')) for x in A.fixo.split(','))]
    else:
        pick, mv, D = find_loops(F, FPS, A.lmin, A.lmax, A.emenda, A.loops)
    os.makedirs(os.path.join(BIB, A.id), exist_ok=True)
    loops, segs = [], []
    for k, (c, s, e) in enumerate(sorted(pick, key=lambda x: x[1])):
        seg = close_loop(fr, s, e, A.emenda)
        enc(seg, os.path.join(BIB, A.id, f'loop_{k + 1}.mp4'), 20)
        segs.append(seg)
        bt = beats(F, s, e, FPS) if A.tipo == 'danca' else None
        loops.append({'n': k + 1, 'de': s, 'ate': e, 'quadros': e - s, 'seg': round((e - s) / FPS, 3), 'emenda': A.emenda,
                      'custo_emenda': round(float(c), 2), 'ritmo': bt or 'livre'})
        print(f'loop {k + 1}: quadros {s}–{e} ({(e - s) / FPS:.2f} s) · emenda {c:.2f}× o movimento de 1 quadro'
              + (f" · {bt['batidas']} batidas, {bt['bpm']} BPM (confiança {bt['confianca']})" if bt else ' · velocidade livre'), flush=True)
    neutral = [round(float(x / mv), 2) for x in D[0]]          # distância de cada quadro até a pose do 1º quadro
    enc(fr, os.path.join(BIB, A.id, 'clipe.mp4'), 14)
    ent = None
    if A.entrada:
        a, b = map(int, A.entrada.split('-')); ent = {'de': a, 'ate': b, 'seg': round((b - a) / FPS, 3)}
        show = [list(fr[a:b])] + [seg * max(2, int(round(8 * FPS / len(seg)))) for seg in segs[:1]] + [list(fr[a:b][::-1])]
        show += [seg * max(2, int(round(6 * FPS / len(seg)))) for seg in segs[1:]]
        preview(show, os.path.join(BIB, A.id, 'previa.mp4'), A.cor, secs=0)
    else:
        preview(segs, os.path.join(BIB, A.id, 'previa.mp4'), A.cor)
    info = {'id': A.id, 'tipo': A.tipo, 'energia': A.energia, 'tags': [t for t in A.tags.split(',') if t], 'desc': A.desc,
            'fps': FPS, 'quadros': len(fr), 'recorte': list(box), 'ganho_cor': [round(float(x), 4) for x in gain],
            'loops': loops, 'entrada': ent, 'dist_neutra': neutral, 'movimento_quadro': round(float(mv), 5),
            'origem': json.load(open(os.path.join(A.rgba, 'info.json'))) if os.path.exists(os.path.join(A.rgba, 'info.json')) else {}}
    info['origem'].pop('tempo_origem', None)
    json.dump(info, open(os.path.join(BIB, A.id, 'info.json'), 'w'), indent=1, ensure_ascii=False)
    print('gravado', os.path.relpath(os.path.join(BIB, A.id), ROOT))


if __name__ == '__main__':
    main()
