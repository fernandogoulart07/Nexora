#!/usr/bin/env python3
"""Animações da Mandy na NEXORA FM: os loops de cada animação e as pontes entre eles (pedido do dono, 13/12/2026:
"várias animações fluidas se conectando de maneira fluida e inteligente", "gerar variações e loopings para cada rádio").

Uso:
  python3 scripts/fm_dances.py            gera loops e pontes, grava assets/fm/ e data/fm_loops.json
  python3 scripts/fm_dances.py --plano    só mostra os loops e o custo de cada ponte (nada é gravado)
  python3 scripts/fm_dances.py --folhas PASTA   também grava uma folha de contato de cada ponte (para conferir)

Entrada: out/nexora-cinco/w90-radio-fm/clips/conexoes.json (catálogo) e a biblioteca (clips/biblioteca/gNN/clipe.mp4: o clipe
tratado inteiro, sem fundo, cor igualada, alfa empilhado; ver clips/biblioteca.py).
  loops: id → {clipe, de, ate (quadros do clipe tratado), emenda (quadros da ponte que fecha o loop), e (energia 1–5),
         g (grupo: base, oculos, mascara, metal), free (velocidade livre, sem BPM), olhos ("fechados" só liga por via)}
         ou {fonte: "site:ID"} para reaproveitar um loop que já está no site.
  vias:  pontes naturais: {de, para, clipe, trecho: [ini, fim]} (fim < ini = trecho tocado ao contrário), com as pontas
         emendadas por fluxo óptico. Ex.: do loop parado para o balanço de olhos fechados pelo trecho em que ela fecha os olhos.
  nao_ligar: pares que não podem ter ponte direta.

Ponte direta entre dois loops do mesmo grupo: procura o quadro de saída do primeiro e o de entrada do segundo com a mesma pose
E o mesmo movimento (janela de quadros) e as mãos nos mesmos lugares; a ponte anda as duas pontas ao mesmo tempo e mistura pelo
fluxo óptico (não é fusão: nada de imagem dupla). Pose diferente demais = sem ponte (o sequenciador do site só anda por pontes).
"""
import argparse, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, 'out', 'nexora-cinco', 'w90-radio-fm', 'clips')
sys.path.insert(0, CLIPS)
import biblioteca as B  # noqa: E402

OUT = os.path.join(ROOT, 'assets', 'fm')
MAN = os.path.join(ROOT, 'data', 'fm_loops.json')
OW, OH, FPS = B.OW, B.OH, B.FPS


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, OH * 2, OW, 3)
    f = np.concatenate([a[:, :OH], a[:, OH:, :, 1:2]], axis=3).astype(np.float32)
    f[..., :3] = np.minimum(f[..., :3], f[..., 3:4])
    return f


CLIP = {}
def clip(c):
    if c not in CLIP:
        CLIP[c] = decode(os.path.join(CLIPS, 'biblioteca', c, 'clipe.mp4'))
    return CLIP[c]


def skin_grid(f):
    _, sk, _ = B.masks(f)
    return np.asarray(B.Image.fromarray((sk * 255).astype(np.uint8)).resize((24, 30), B.Image.BILINEAR), np.float32) / 255


def build_loops(cat, man_old):
    L = {}
    for lid, c in cat['loops'].items():
        if c.get('fonte', '').startswith('site:'):
            old = man_old['loops'][c['fonte'][5:]]
            fr = list(decode(os.path.join(ROOT, old['avc'])))
            bpm, beats = old['bpm'], None
        else:
            src = clip(c['clipe'])
            fr = B.close_loop(src, c['de'], c['ate'], c.get('emenda', 10))
            bpm = None
        L[lid] = {'fr': fr, 'cfg': c, 'bpm': bpm}
    # medidas de cada loop: pose (para as pontes), mãos, ritmo
    for lid, l in L.items():
        B.HEAD.clear(); B.HEAD['b'] = HEADBOX
        l['F'] = B.feats(np.array(l['fr']))
        l['S'] = np.array([skin_grid(f) for f in l['fr']])
        n = len(l['fr']); D = np.sqrt(((l['F'][1:] - l['F'][:-1]) ** 2).mean(-1)); l['mv'] = float(np.median(D))
        if l['bpm'] is None:
            if l['cfg'].get('free'):
                l['bpm'] = 76
            else:
                bt = B.beats(np.concatenate([l['F'], l['F'][:1]]), 0, n, FPS) if n > 20 else None
                l['bpm'] = l['cfg'].get('bpm') or (bt['bpm'] if bt else 100)
    return L


def best_edge(X, Y, n):
    """melhor saída i de X e entrada j de Y: X[i+k] ≈ Y[j-n+k] para k = 1..n (as duas pontas andando)"""
    FX, FY = X['F'], Y['F']; nx, ny = len(FX), len(FY)
    M = np.sqrt(((FX[:, None] - FY[None]) ** 2).mean(-1))
    C = np.zeros_like(M)
    for k in range(1, n + 1):
        C += np.roll(np.roll(M, -k, 0), -(k - n), 1)
    C /= n
    i, j = np.unravel_index(int(C.argmin()), C.shape)
    ks = range(1, n + 1)
    sx = np.array([X['S'][(i + k) % nx] for k in ks]); sy = np.array([Y['S'][(j - n + k) % ny] for k in ks])
    hands = float(np.abs(sx - sy).sum() / max(1.0, max(sx.sum(), sy.sum())))      # mãos em lugares diferentes (0 = iguais)
    return float(C[i, j]) / ((X['mv'] + Y['mv']) / 2), int(i), int(j), hands


def clip_edge(X, Y, maxlen=48):
    """ligação natural entre dois loops do MESMO clipe: sai do loop X num quadro original do clipe e toca o clipe para frente
    até o 1º quadro do loop Y (0 quadros quando os trechos se sobrepõem). Movimento de verdade, sem interpolar nada."""
    cx, cy = X['cfg'], Y['cfg']
    sx, sy = cx['de'], cy['de']; nx = len(X['fr']) - cx.get('emenda', 10); ny = len(Y['fr']) - cy.get('emenda', 10)
    best = None
    for k in range(nx):                       # quadro k do loop X = quadro sx+k do clipe (fora da emenda)
        c = sx + k
        for k2 in range(ny):
            d = sy + k2 - c - 1               # quadros do clipe entre um e outro
            if 0 <= d <= maxlen and (best is None or d < best[0]):
                best = (d, k, k2)
                if d == 0: break
    if not best: return None
    d, k, k2 = best
    return list(clip(cx['clipe'])[sx + k + 1:sx + k + 1 + d]), k, k2


def bridge_frames(X, Y, i, j, n):
    nx, ny = len(X['fr']), len(Y['fr']); out = []
    for k in range(1, n + 1):
        s = k / (n + 1); t = s * s * (3 - 2 * s)
        out.append(B.morph(X['fr'][(i + k) % nx], Y['fr'][(j - n + k) % ny], t))
    return out


def via_frames(X, Y, seg, m=5):
    """ponte natural: um trecho de clipe (V), com as pontas emendadas nos loops por fluxo óptico"""
    VF = B.feats(np.array(seg)); L = len(seg)
    dx = np.sqrt(((X['F'] - VF[0]) ** 2).mean(-1)); dy = np.sqrt(((Y['F'] - VF[-1]) ** 2).mean(-1))
    i, j = int(dx.argmin()), int(dy.argmin()); nx, ny = len(X['fr']), len(Y['fr'])
    out = []
    for k in range(L):
        f = seg[k]
        if k < m:
            s = (k + 1) / (m + 1); f = B.morph(X['fr'][(i + 1 + k) % nx], f, s * s * (3 - 2 * s))
        elif k >= L - m:
            s = (k - (L - m) + 1) / (m + 1); f = B.morph(f, Y['fr'][(j - (L - 1 - k)) % ny], s * s * (3 - 2 * s))
        out.append(f)
    # saída depois do quadro i de X; entra no quadro j+1 de Y (o último da ponte já é ~Y[j])
    cost = (float(dx.min()) + float(dy.min())) / 2 / ((X['mv'] + Y['mv']) / 2)
    return out, i, (j + 1) % ny, cost


def sheet(frames, path, pre=None, post=None):
    from PIL import Image
    seq = (pre or []) + frames + (post or [])
    tiles = []
    for f in seq:
        rgb = f[..., :3] + np.array([30, 30, 40]) * (1 - f[..., 3:4] / 255)
        tiles.append(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).crop((60, 0, 516, 560)).resize((114, 140)))
    cols = 12; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (114 * cols, 140 * rows))
    for k, t in enumerate(tiles):
        sh.paste(t, ((k % cols) * 114, (k // cols) * 140))
    sh.save(path, quality=82)


def encode(frames, base):
    """alfa empilhado (cor pré-multiplicada em cima, transparência embaixo), AV1 + H.264, como os loops da Fase M"""
    g = FPS * 3
    vf = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    tags = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', '-an']
    inp = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH * 2}', '-framerate', str(FPS), '-i', '-', '-vf', vf]
    raw = b''.join(B.stacked(f).tobytes() for f in frames)
    out = {}
    for k, c in (('av1', ['-c:v', 'libsvtav1', '-preset', '5', '-crf', '38', '-g', str(g), '-svtav1-params', 'tune=0:scd=0']),
                 ('avc', ['-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-profile:v', 'high', '-g', str(g), '-tag:v', 'avc1'])):
        tmp = f'{base}.{k}.tmp.mp4'
        subprocess.run(inp + c + tags + [tmp], input=raw, check=True)
        h = hashlib.sha1(open(tmp, 'rb').read()).hexdigest()[:8]
        dst = f'{base}.{h}.{k}.mp4'; os.replace(tmp, dst); out[k] = os.path.relpath(dst, ROOT)
    return out


HEADBOX = None


def main():
    global HEADBOX
    ap = argparse.ArgumentParser()
    ap.add_argument('--plano', action='store_true'); ap.add_argument('--folhas', default='')
    ap.add_argument('--catalogo', default=os.path.join(CLIPS, 'conexoes.json'))
    A = ap.parse_args()
    cat = json.load(open(A.catalogo))
    man_old = json.load(open(MAN))
    pc = cat.get('ponte', {}); N = pc.get('quadros', 12); CMAX = pc.get('custo_max', 9.0); HMAX = pc.get('maos_max', .45)
    # caixa da cabeça fixa (todas as animações têm o mesmo enquadramento): medida no 1º quadro do 1º clipe
    first = next(c for c in cat['loops'].values() if 'clipe' in c)
    B.HEAD.clear(); B.head_box(clip(first['clipe'])[0]); HEADBOX = B.HEAD['b']
    L = build_loops(cat, man_old)
    for lid, l in L.items():
        c = l['cfg']
        print(f"loop {lid:10s} {c.get('clipe', c.get('fonte')):8s} {len(l['fr']):4d} quadros ({len(l['fr']) / FPS:.2f} s) · energia {c.get('e')} · "
              f"{c.get('g', 'base')} · {'livre' if c.get('free') else str(round(l['bpm'])) + ' BPM'}", flush=True)
    # pontes diretas
    no = {tuple(x) for x in cat.get('nao_ligar', [])}
    vias = {(v['de'], v['para']): v for v in cat.get('vias', [])}
    plan = []
    for a in L:
        for b in L:
            if a == b or (a, b) in no: continue
            ca, cb = L[a]['cfg'], L[b]['cfg']
            if (a, b) in vias:
                plan.append(('via', a, b, vias[(a, b)])); continue
            if ca.get('clipe') and ca.get('clipe') == cb.get('clipe'):
                ce = clip_edge(L[a], L[b])
                if ce:
                    print(f"clipe {a:>10s} → {b:<10s} pelo próprio clipe ({len(ce[0])} quadros, saída {ce[1]} entrada {ce[2]})", flush=True)
                    plan.append(('clip', a, b, ce)); continue
            if ca.get('g', 'base') != cb.get('g', 'base'): continue
            if ca.get('olhos', 'abertos') != cb.get('olhos', 'abertos'): continue
            cost, i, j, hands = best_edge(L[a], L[b], N)
            ok = cost <= CMAX and hands <= HMAX
            print(f"ponte {a:>10s} → {b:<10s} custo {cost:5.2f} · mãos {hands:.2f} · saída {i} entrada {(j + 1) % len(L[b]['fr'])} "
                  f"{'OK' if ok else '-- não liga'}", flush=True)
            if ok:
                plan.append(('dir', a, b, (cost, i, j)))
    if A.plano:
        return
    os.makedirs(os.path.join(OUT, 'br'), exist_ok=True)
    if A.folhas: os.makedirs(A.folhas, exist_ok=True)
    edges, jobs = {}, []
    for kind, a, b, x in plan:
        X, Y = L[a], L[b]
        if kind == 'clip':
            fr, ea, eb = x; cost = 0.0
        elif kind == 'dir':
            cost, i, j = x; n = N if cost < CMAX * .6 else N + 4
            fr = bridge_frames(X, Y, i, j, n); ea, eb = i, (j + 1) % len(Y['fr'])
        else:
            src = clip(x['clipe']); s0, s1 = x['trecho']
            seg = list(src[s0:s1]) if s1 > s0 else list(src[s1:s0][::-1])
            fr, ea, eb, cost = via_frames(X, Y, seg)
            print(f"via   {a:>10s} → {b:<10s} pelo trecho {x['clipe']} {s0}–{s1} ({len(fr)} quadros), custo das pontas {cost:.2f}", flush=True)
        if A.folhas and fr:
            nx, ny = len(X['fr']), len(Y['fr'])
            sheet(fr, os.path.join(A.folhas, f'{a}-{b}.jpg'), [X['fr'][(ea - 3 + k) % nx] for k in range(1, 4)], [Y['fr'][(eb + k) % ny] for k in range(3)])
        edges[f'{a}>{b}'] = {'a': ea, 'b': eb, 'n': len(fr), 'c': round(cost, 2), 'k': kind}
        if fr:
            jobs.append((f'{a}>{b}', fr, os.path.join(OUT, 'br', f'{a}-{b}')))
    # arquivos antigos saem (os nomes têm hash)
    for d in (OUT, os.path.join(OUT, 'br')):
        for f in os.listdir(d):
            if f.endswith('.mp4'): os.remove(os.path.join(d, f))
    loops = {}
    def enc_loop(lid):
        l = L[lid]; c = l['cfg']
        files = encode(l['fr'], os.path.join(OUT, lid))
        return lid, {**files, 'bpm': round(l['bpm'], 2), 'd': round(len(l['fr']) / FPS, 3), 'n': len(l['fr']), 'e': c.get('e', 3),
                     'g': c.get('g', 'base'), **({'free': 1} if c.get('free') else {}), 'desc': c.get('desc', '')}
    with ThreadPoolExecutor(3) as ex:
        for lid, e in ex.map(enc_loop, L):
            loops[lid] = e; print('loop gravado', lid, flush=True)
        for key, files in ex.map(lambda j: (j[0], encode(j[1], j[2])), jobs):
            edges[key].update(files)
    print(f'{len(loops)} loops, {len(edges)} pontes', flush=True)
    poster = man_old.get('poster')
    if 'chill' in L:   # retrato parado (sem WebGL / reduzir movimento): 1º quadro do loop parado
        from PIL import Image
        if poster and os.path.exists(os.path.join(ROOT, poster)): os.remove(os.path.join(ROOT, poster))
        f = L['chill']['fr'][0]; a = f[..., 3:4]
        rgb = np.where(a > .5, f[..., :3] * 255 / np.maximum(a, 1e-3), 0)
        p = os.path.join(OUT, 'mandy.webp')
        Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a], 2).astype(np.uint8), 'RGBA').save(p, 'WEBP', quality=86, method=6)
        h = hashlib.sha1(open(p, 'rb').read()).hexdigest()[:8]; dst = os.path.join(OUT, f'mandy.{h}.webp'); os.replace(p, dst)
        poster = os.path.relpath(dst, ROOT)
    json.dump({'crop': man_old['crop'], 'poster': poster, 'loops': loops, 'edges': edges}, open(MAN, 'w'), indent=1, sort_keys=True, ensure_ascii=False)
    tot = sum(os.path.getsize(os.path.join(ROOT, e[k])) for e in list(loops.values()) + list(edges.values()) for k in ('av1',))
    print(f'manifesto {os.path.relpath(MAN, ROOT)} · AV1 total {tot / 1024:.0f} KB')


if __name__ == '__main__':
    main()
