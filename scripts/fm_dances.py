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

Ligações, na ordem de preferência: (1) trechos do mesmo vídeo que se encostam (0 quadros de ponte: é o próprio vídeo);
(2) ponte direta por fluxo óptico quando as poses e as mãos batem; (3) pela pose neutra (hub_frames), entre os loops "porta"
de vídeos diferentes do mesmo grupo. O site encadeia até 3 ligações (nxfmRoute) e, sem caminho, corta na batida.

Batida (26/12/2026, pedido do dono: "as danças têm que ser condizentes com a música, com bons loopings e bons encaixes aonde
troca o ciclo da animação"): cada loop com ritmo tem "batidas" no catálogo (quantas batidas cabem nele). O gerador de vídeo não
dança num tempo certinho (uma batida com 12 quadros, a seguinte com 15), então aqui as batidas de verdade são achadas no
movimento (sinal: "top" = a cabeça no ponto mais baixo; "fx", "cx", "cy", "mv"…) e o loop é reamostrado por fluxo óptico para
que todas fiquem à mesma distância (grade: 0 desliga). O manifesto leva bt (batidas) e ph (quadro da 1ª batida): o site prende
a dança na batida da música. E a tabela cuts["A>B"]: para cada batida de A, a batida de B com a pose mais parecida e o custo
(é onde o site corta de uma animação para a outra quando não há ponte).

Ponte direta entre dois loops do mesmo grupo: procura o quadro de saída do primeiro e o de entrada do segundo com a mesma pose
E o mesmo movimento (janela de quadros) e as mãos nos mesmos lugares; a ponte anda as duas pontas ao mesmo tempo e mistura pelo
fluxo óptico (não é fusão: nada de imagem dupla). Pose diferente demais = sem ponte (o sequenciador do site só anda por pontes).
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
os.environ.setdefault('SVT_LOG', '1')   # o SVT-AV1 só avisa erros

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, 'out', 'nexora-cinco', 'w90-radio-fm', 'clips')
sys.path.insert(0, CLIPS)
import biblioteca as B  # noqa: E402

OUT = os.environ.get('NXFM_OUT') or os.path.join(ROOT, 'assets', 'fm')      # NXFM_OUT / NXFM_MAN: gravar fora do site (testes)
MAN = os.environ.get('NXFM_MAN') or os.path.join(ROOT, 'data', 'fm_loops.json')
MAN_OLD = os.path.join(ROOT, 'data', 'fm_loops.json')
OW, OH, FPS = B.OW, B.OH, B.FPS
# quadros ficam em disco (uint8, lidos sob demanda): com dezenas de animações, tudo na memória em float passava de 10 GB
CACHE = os.environ.get('NXFM_CACHE') or os.path.join(tempfile.gettempdir(), 'nxfm_cache')
os.makedirs(CACHE, exist_ok=True)


def u8(f):
    return np.clip(np.asarray(f, np.float32) + .5, 0, 255).astype(np.uint8)


def decode(path, dst):
    """vídeo de alfa empilhado → quadros RGBA pré-multiplicados (uint8) num .npy em disco, aberto sem carregar tudo"""
    if not os.path.exists(dst):
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                                '-of', 'csv=p=0', path], capture_output=True, text=True, check=True).stdout.strip())
        out = np.lib.format.open_memmap(dst + '.tmp.npy', 'w+', np.uint8, (n, OH, OW, 4))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-'],
                             stdout=subprocess.PIPE)
        sz = OH * 2 * OW * 3
        for k in range(n):
            a = np.frombuffer(p.stdout.read(sz), np.uint8).reshape(OH * 2, OW, 3)
            out[k, ..., 3] = a[OH:, :, 1]; out[k, ..., :3] = np.minimum(a[:OH], a[OH:, :, 1:2])
        p.wait(); out.flush(); del out; os.replace(dst + '.tmp.npy', dst)
    return np.load(dst, mmap_mode='r')


CLIP = {}
def clip(c):
    if c not in CLIP:
        src = os.path.join(CLIPS, 'biblioteca', c, 'clipe.mp4')
        CLIP[c] = decode(src, os.path.join(CACHE, f'{c}.{int(os.path.getmtime(src))}.npy'))
    return CLIP[c]


def save_frames(name, frames):
    dst = os.path.join(CACHE, f'loop_{name}.npy')
    out = np.lib.format.open_memmap(dst, 'w+', np.uint8, (len(frames), OH, OW, 4))
    for k, f in enumerate(frames): out[k] = u8(f)
    out.flush(); del out
    return np.load(dst, mmap_mode='r')


def skin_grid(f):
    _, sk, _ = B.masks(f)
    return np.asarray(B.Image.fromarray((sk * 255).astype(np.uint8)).resize((24, 30), B.Image.BILINEAR), np.float32) / 255


def pingpong(src, de, ate, r=.14):
    """vai e volta (gestos em que nenhuma emenda fecha sem mão "fantasma", como ajustar os óculos): o trecho [de, ate) para
    frente e depois de volta, desacelerando até parar em cada ponta (velocidade em trapézio: rampas de r do tempo), com os
    quadros fracionários interpolados por fluxo óptico. Sem emenda nenhuma: é sempre o mesmo movimento de verdade."""
    L = ate - de; nh = int(round((L - 1) / (1 - r)))
    v = np.array([min(1.0, (k + .5) / (r * nh), (nh - k - .5) / (r * nh)) for k in range(nh)])
    pos = [float(x) for x in np.concatenate([[0], np.cumsum(v)])[:nh] * (L - 1) / v.sum()]
    def at(p):
        i = int(np.floor(p)); f = p - i
        if f < .08 or i + 1 >= L: return np.asarray(src[de + min(i, L - 1)], np.float32)
        if f > .92: return np.asarray(src[de + i + 1], np.float32)
        return B.morph(src[de + i], src[de + i + 1], float(f))
    fwd = [at(p) for p in pos]
    back = [at(L - 1 - p) for p in pos]
    return fwd + back


# ---------- batida: onde ela cai em cada loop, e a grade certinha ----------
def signals(fr, F=None):
    """sinais quadro a quadro: top = y do topo da cabeça (cresce para baixo), cy/cx = centro do corpo, fy/fx = centro do rosto
    (pele acima do peito), h1y/h1x e h2y/h2x = a mão da esquerda e a da direita da tela (pele abaixo do queixo), mv = quanto
    a imagem mudou (com F = medidas de pose)"""
    ys, xs = np.mgrid[0:OH, 0:OW]; out = {k: [] for k in ('top', 'cy', 'cx', 'fy', 'fx', 'h1y', 'h1x', 'h2y', 'h2x')}
    def centre(m, y, x, ky, kx):
        t = m.sum(); ok = t > 40
        out[ky].append(float((m * y).sum() / t) if ok else np.nan); out[kx].append(float((m * x).sum() / t) if ok else np.nan)
    for f in fr:
        a = np.asarray(f[..., 3], np.float32) / 255; tot = a.sum() + 1e-6
        out['cy'].append((a * ys).sum() / tot); out['cx'].append((a * xs).sum() / tot)
        rows = a[:, 150:430].sum(1); out['top'].append(float(np.argmax(rows > 12)) if (rows > 12).any() else 0.)
        _, sk, _ = B.masks(np.asarray(f, np.float32))
        centre(sk[:300], ys[:300], xs[:300], 'fy', 'fx')
        h = OW // 2
        centre(sk[300:, :h], ys[300:, :h], xs[300:, :h], 'h1y', 'h1x'); centre(sk[300:, h:], ys[300:, h:], xs[300:, h:], 'h2y', 'h2x')
    out = {k: np.array(v, np.float64) for k, v in out.items()}
    for k, v in out.items():
        bad = np.isnan(v)
        if bad.any() and not bad.all(): v[bad] = np.interp(np.nonzero(bad)[0], np.nonzero(~bad)[0], v[~bad])
        elif bad.all(): v[:] = 0
    if F is not None:
        n = len(F); out['mv'] = np.array([np.sqrt(((F[(i + 1) % n] - F[i]) ** 2).mean()) for i in range(n)])
    return out


def csmooth(x, w=1):
    n = len(x); return np.mean([np.roll(x, k) for k in range(-w, w + 1)], 0) if n > 2 * w else x


def beat_fit(x, bt, ciclo=1):
    """x = sinal circular de um loop. Devolve (batidas refinadas em quadros, força 0–1 do ritmo). ciclo = batidas por volta do
    sinal: 1 = o sinal tem um máximo por batida (a cabeça desce a cada batida); 2 = vai e volta em duas batidas (balanço de um
    lado para o outro: batida no máximo e no mínimo). A fase vem do componente que se repete; cada batida é levada ao extremo de
    verdade mais perto."""
    n = len(x); x = np.asarray(x, np.float64) - np.mean(x); per = n / bt; cyc = bt // ciclo
    if x.std() < 1e-9: return None, 0.
    c = (x * np.exp(-2j * np.pi * cyc * np.arange(n) / n)).sum()
    strength = float(2 * abs(c) / n / (x.std() * np.sqrt(2)))
    p0 = (-np.angle(c) * (n / cyc) / (2 * np.pi)) % (n / cyc)
    xs = csmooth(x, 1); out = []
    for j in range(bt):
        g = p0 + j * per; w = int(round(.34 * per)); y = xs * (-1 if ciclo == 2 and j % 2 else 1)
        cand = [int(round(g)) + k for k in range(-w, w + 1)]
        k = max(cand, key=lambda i: y[i % n] - .002 * abs(i - g) * x.std())
        y0, y1, y2 = y[(k - 1) % n], y[k % n], y[(k + 1) % n]; den = y0 - 2 * y1 + y2
        out.append(k + (float(np.clip(.5 * (y0 - y2) / den, -.5, .5)) if den < -1e-9 else 0.))
    return out, strength


def beat_grid(fr, bt, name='top', F=None, warp=True, ciclo=1, dmin=.035, dmax=.45, fmin=.5):
    """(quadros do loop na grade, ph, relatório, posição de cada quadro no loop original). Sem batida clara (força < fmin),
    batidas tortas demais (desvio > dmax de uma batida) ou já certas (< dmin): devolve None nos quadros (ficam como estão) e a
    fase da grade que menos mexe nas batidas. O mapa de tempo é suave (PCHIP periódico pelas batidas): cada batida vai para o
    seu lugar na grade e a velocidade muda aos poucos entre elas, sem degrau."""
    inv = name.startswith('-'); sg = signals(fr, F)[name.lstrip('-')]; x = csmooth(sg, 1) * (-1 if inv else 1)
    n = len(fr); per = n / bt; beats, st = beat_fit(x, bt, ciclo)
    if beats is None: return None, 0., 'sem movimento no sinal', None
    iv = np.diff(beats + [beats[0] + n]); dev = float(np.abs(iv / per - 1).max())
    ph = float(np.mean([b - j * per for j, b in enumerate(beats)]))             # grade que menos mexe nas batidas
    rep = f"sinal {name}{'/2' if ciclo == 2 else ''} força {st:.2f} · desvio {dev:.2f} · batidas {[round(b, 1) for b in beats]} (certo de {per:.1f} em {per:.1f})"
    if not warp or st < fmin or dev > dmax or dev < dmin or min(iv) <= 2:
        return None, ph % n, rep + (' · já está na grade' if dev < dmin else ' · sem reamostrar'), None
    ks = np.arange(-bt, 2 * bt + 1); gx = ph + ks * per; by = np.array([beats[k % bt] + n * (k // bt) for k in ks], np.float64)
    try:
        from scipy.interpolate import PchipInterpolator
        src = PchipInterpolator(gx, by)
    except Exception:
        src = lambda f: np.interp(f, gx, by)
    out, pos = [], []
    for f in range(n):
        p = float(src(f)) % n; i = int(np.floor(p)); t = p - i; pos.append(p)
        if t < .15: out.append(np.asarray(fr[i % n], np.float32))
        elif t > .85: out.append(np.asarray(fr[(i + 1) % n], np.float32))
        else: out.append(B.morph(np.asarray(fr[i % n], np.float32), np.asarray(fr[(i + 1) % n], np.float32), float(t)))
    sp = np.diff([float(src(f)) for f in range(n + 1)])
    return out, ph % n, rep + f' · reamostrado na grade (velocidade de {sp.min():.2f}× a {sp.max():.2f}×)', pos


def cut_points(l):
    """pontos de corte de um loop, iguais aos do site (nxfmPts): as batidas, ou um a cada 8 quadros nos loops livres"""
    n = len(l['fr'])
    if l.get('bt'): return [(l['ph'] + j * n / l['bt']) % n for j in range(l['bt'])]
    return [float(f) for f in range(0, n - 3, 8)]


def cut_table(X, Y, mref):
    """para cada ponto de corte de X: o ponto de Y com a pose (e o movimento em volta) mais parecida, e o custo ×10.
    Custo = diferença das medidas de pose ÷ movimento normal de um quadro de dança (mref) e dos dois loops."""
    FX, FY = X['F'].astype(np.float64), Y['F'].astype(np.float64); nx, ny = len(FX), len(FY)
    px, py = [int(round(p)) % nx for p in cut_points(X)], [int(round(p)) % ny for p in cut_points(Y)]
    den = .5 * mref + .25 * (X['mv'] + Y['mv']); out = []
    for a in px:
        best = None
        for j, b in enumerate(py):
            c = sum(w * np.sqrt(((FX[(a + k) % nx] - FY[(b + k) % ny]) ** 2).mean()) for k, w in ((-2, .2), (0, .4), (2, .25), (4, .15))) / den
            if best is None or c < best[1]: best = (j, c)
        out += [best[0], int(round(min(best[1], 99) * 10))]
    return out


def build_loops(cat, man_old):
    L = {}
    os.makedirs(CACHE, exist_ok=True)
    for lid, c in cat['loops'].items():
        if c.get('fonte', '').startswith('site:'):
            old = man_old['loops'][c['fonte'][5:]]
            fr = decode(os.path.join(ROOT, old['avc']), os.path.join(CACHE, 'site_' + os.path.basename(old['avc']) + '.npy'))
            bpm = old['bpm']
        elif c.get('vaivem'):
            fr = save_frames(lid, pingpong(clip(c['clipe']), c['de'], c['ate'])); bpm = None
        else:
            src = clip(c['clipe']); m = c.get('emenda', 10)
            assert c['de'] >= m, f"{lid}: o loop precisa começar depois do quadro {m} (a emenda usa os quadros antes do início)"
            fr = save_frames(lid, B.close_loop(src, c['de'], c['ate'], m))
            bpm = None
        L[lid] = {'fr': fr, 'cfg': c, 'bpm': bpm, 'src': np.arange(len(fr), dtype=np.float64)}
        # batidas na grade (loops com ritmo)
        bt = c.get('batidas') or ((old.get('bt') or int(round(old['bpm'] * len(fr) / (60 * FPS)))) if c.get('fonte') and not c.get('free') else None)
        if bt and not c.get('free') and not c.get('vaivem'):
            B.HEAD.clear(); B.HEAD['b'] = HEADBOX
            F0 = B.feats(fr) if c.get('sinal', 'top').lstrip('-') == 'mv' else None
            # (os loops que já estavam no site ficam como estão: reamostrar seria codificar o vídeo pela 2ª vez)
            wf, ph, rep_, pos = beat_grid(fr, bt, c.get('sinal', 'top'), F0, warp=c.get('grade', 0 if c.get('fonte') else 1), ciclo=c.get('ciclo', 1))
            if wf is not None: L[lid]['fr'] = save_frames(lid + '_g', wf); L[lid]['src'] = np.array(pos); L[lid]['novo'] = 1
            ph = (ph + c.get('fase', 0) * len(fr) / bt) % (len(fr) / bt)
            L[lid].update(bt=bt, ph=float(ph))
            print(f"batida {lid:10s} {bt} batidas · 1ª no quadro {ph:.1f} · {rep_}", flush=True)
    # medidas de cada loop: pose (para as pontes), mãos, ritmo
    for lid, l in L.items():
        B.HEAD.clear(); B.HEAD['b'] = HEADBOX
        l['F'] = B.feats(l['fr'])
        l['S'] = np.array([skin_grid(f) for f in l['fr']])
        n = len(l['fr']); D = np.sqrt(((l['F'][1:] - l['F'][:-1]) ** 2).mean(-1)); l['mv'] = float(np.median(D))
        if l['bpm'] is None:
            if l['cfg'].get('free'):
                l['bpm'] = 76
            else:
                bt = B.beats(np.concatenate([l['F'], l['F'][:1]]), 0, n, FPS) if n > 20 else None
                l['bpm'] = l['cfg'].get('bpm') or (bt['bpm'] if bt else 100)
                if l['cfg'].get('batidas'):          # batidas do loop (contadas olhando): BPM pelo tamanho do loop
                    l['bpm'] = l['cfg']['batidas'] * 60 * FPS / n
        if l.get('bt'):                               # o tempo da dança é o das batidas dela
            l['bpm'] = l['bt'] * 60 * FPS / n
    return L


def best_edge(X, Y, n):
    """melhor saída i de X e entrada j de Y: X[i+k] ≈ Y[j-n+k] para k = 1..n (as duas pontas andando)"""
    FX, FY = X['F'], Y['F']; nx, ny = len(FX), len(FY)
    sq = lambda A: (A.astype(np.float64) ** 2).sum(-1)              # distância por produto escalar (sem a matriz nx × ny × D)
    M = np.sqrt(np.maximum(sq(FX)[:, None] + sq(FY)[None] - 2 * FX.astype(np.float64) @ FY.astype(np.float64).T, 0) / FX.shape[1])
    C = np.zeros_like(M)
    for k in range(1, n + 1):
        C += np.roll(np.roll(M, -k, 0), -(k - n), 1)
    C /= n
    i, j = np.unravel_index(int(C.argmin()), C.shape)
    ks = range(1, n + 1)
    sx = np.array([X['S'][(i + k) % nx] for k in ks]); sy = np.array([Y['S'][(j - n + k) % ny] for k in ks])
    hands = float(np.abs(sx - sy).sum() / max(1.0, max(sx.sum(), sy.sum())))      # mãos em lugares diferentes (0 = iguais)
    sil = float(np.mean([silhouette(FX[(i + k) % nx], FY[(j - n + k) % ny]) for k in ks]))
    return float(C[i, j]) / ((X['mv'] + Y['mv']) / 2), int(i), int(j), hands, sil


NA = 48 * 60       # as primeiras 48×60 posições das medidas (B.feats) são a silhueta (alfa)
def silhouette(fa, fb):
    """pedaço do corpo que existe num quadro e não no outro (braço, manga): o fluxo óptico não cria matéria do nada, então
    isso vira um braço transparente aparecendo na ponte. 0 = mesma silhueta."""
    a, b = fa[:NA], fb[:NA]
    return float((np.abs(a - b) > .5).sum() / max(1.0, min((a > .5).sum(), (b > .5).sum())))


CLIPMAX = [48]
def inv(l, k):
    """quadro do loop que mostra o quadro k do trecho original (loops reamostrados na grade mudam de lugar)"""
    return int(np.argmin(np.abs(l['src'] - k)))


def clip_edge(X, Y, maxlen=None):
    """ligação natural entre dois loops do MESMO clipe: sai do loop X num quadro original do clipe e toca o clipe para frente
    até um quadro do loop Y (0 quadros quando os trechos se sobrepõem). Movimento de verdade, sem interpolar nada.
    Loop reamostrado na grade: a posição de cada quadro no clipe vem de src (fração de quadro: a diferença não se vê)."""
    cx, cy = X['cfg'], Y['cfg']; maxlen = maxlen or CLIPMAX[0]
    sx, sy = cx['de'], cy['de']; ux = cx['ate'] - sx - cx.get('emenda', 10); uy = cy['ate'] - sy - cy.get('emenda', 10)
    PX = [(f, sx + p) for f, p in enumerate(X['src']) if p <= ux - 1]            # (quadro do loop, posição no clipe), fora da emenda
    PY = [(f, sy + p) for f, p in enumerate(Y['src']) if p <= uy - 1]
    best = None
    for f, c in PX:
        for f2, c2 in PY:
            if c2 - c < .5: continue
            mid = range(int(np.ceil(c + .5)), int(np.floor(c2 - .5)) + 1)        # quadros do clipe entre um e outro
            if len(mid) <= maxlen and (best is None or len(mid) < len(best[0])):
                best = (mid, f, f2)
                if not len(mid): break
        if best and not len(best[0]): break
    if not best: return None
    mid, k, k2 = best
    if len(mid) and any(mid[0] < b and a <= mid[-1] for a, b in EXCL.get(cx['clipe'], [])): return None     # passaria por quadros proibidos
    return [clip(cx['clipe'])[i] for i in mid], k, k2


def bridge_frames(X, Y, i, j, n):
    nx, ny = len(X['fr']), len(Y['fr']); out = []
    for k in range(1, n + 1):
        s = k / (n + 1); t = s * s * (3 - 2 * s)
        out.append(B.morph(X['fr'][(i + k) % nx], Y['fr'][(j - n + k) % ny], t))
    return out


def via_frames(X, Y, seg, m=5):
    """ponte natural: um trecho de clipe (V), com as pontas emendadas nos loops por fluxo óptico"""
    VF = B.feats(seg); L = len(seg)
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


def neutral_point(c, ref, cfgs, dmax, hmax, smax):
    """quadro do vídeo c mais perto da pose neutra do grupo (ref = medidas do quadro de referência) e o loop "porta" desse
    vídeo: o que tem esse quadro dentro (0 quadros até ele) ou logo antes do começo. None se o vídeo nunca chega à pose neutra
    (ex.: o g07 já começa com o braço esticado: a ponte deixaria o braço sumindo em transparência)."""
    fr = clip(c); F = B.feats(fr); S = np.array([skin_grid(f) for f in fr])
    d = np.sqrt(((F - ref['F']) ** 2).mean(-1))
    h = np.abs(S - ref['S']).sum((1, 2)) / np.maximum(1, np.maximum(S.sum((1, 2)), ref['S'].sum()))
    sl = np.array([silhouette(f, ref['F']) for f in F])
    ok = (d <= dmax) & (h <= hmax) & (sl <= smax)
    best = None
    for lid, cf in cfgs:
        n = cf['ate'] - cf['de'] - cf.get('emenda', 10)
        for z in np.nonzero(ok)[0]:
            z = int(z)
            if cf['de'] <= z < cf['de'] + n: ln = 0
            elif z < cf['de']: ln = cf['de'] - z
            else: continue
            if any(min(z, cf['de']) < b and a <= max(z, cf['de']) for a, b in EXCL.get(c, [])): continue
            sc = d[z] + .0015 * ln                       # mais perto da pose neutra, sem andar muito no vídeo
            if best is None or sc < best[4]: best = (lid, z, ln, float(d[z]), sc)
    return best and {'loop': best[0], 'z': best[1], 'len': best[2], 'd': best[3], 'maos': float(h[best[1]]), 'sil': float(sl[best[1]])}


def hub_frames(X, Y, zx, zy, M=6):
    """pela pose neutra: sai de X andando no próprio vídeo até o quadro neutro dele (ao contrário, quando ele fica antes do
    loop: ela "desfaz" a entrada na dança), passa de uma pose neutra para a outra por fluxo óptico (são quase iguais) e anda no
    vídeo de Y do quadro neutro até o loop. Devolve (quadros, saída em X, entrada em Y)."""
    ca, cb = X['cfg'], Y['cfg']; A, Bc = clip(ca['clipe']), clip(cb['clipe'])
    if zx < ca['de']: rev, ea = [A[k] for k in range(ca['de'] - 2, zx - 1, -1)], len(X['fr']) - 1
    else: rev, ea = [], inv(X, zx - ca['de'])
    mid = []
    for k in range(1, M + 1):
        x = k / (M + 1); mid.append(B.morph(A[zx], Bc[zy], x * x * (3 - 2 * x)))
    if zy < cb['de']: fwd, eb = [Bc[k] for k in range(zy, cb['de'])], 0
    else: fwd, eb = [], inv(Y, zy - cb['de'])
    return rev + mid + fwd, ea, eb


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
    out, P = {}, {}
    for k, c in (('av1', ['-c:v', 'libsvtav1', '-preset', '5', '-crf', '38', '-g', str(g), '-svtav1-params', 'tune=0:scd=0']),
                 ('avc', ['-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-profile:v', 'high', '-g', str(g), '-tag:v', 'avc1'])):
        P[k] = subprocess.Popen(inp + c + tags + [f'{base}.{k}.tmp.mp4'], stdin=subprocess.PIPE)
    for f in frames:                                   # quadro a quadro para os dois codificadores (sem juntar tudo na memória)
        b = B.stacked(f).tobytes()
        for p in P.values(): p.stdin.write(b)
    for k, p in P.items():
        p.stdin.close(); assert p.wait() == 0, f'ffmpeg {k} falhou'
        tmp = f'{base}.{k}.tmp.mp4'
        h = hashlib.sha1(open(tmp, 'rb').read()).hexdigest()[:8]
        dst = f'{base}.{h}.{k}.mp4'; os.replace(tmp, dst); out[k] = os.path.relpath(dst, ROOT)
    return out


HEADBOX = None
EXCL = {}


def main():
    global HEADBOX
    ap = argparse.ArgumentParser()
    ap.add_argument('--plano', action='store_true'); ap.add_argument('--folhas', default='')
    ap.add_argument('--catalogo', default=os.path.join(CLIPS, 'conexoes.json'))
    A = ap.parse_args()
    cat = json.load(open(A.catalogo))
    EXCL.update({k: [tuple(v) for v in vs] for k, vs in cat.get('excluir', {}).items()})
    man_old = json.load(open(MAN_OLD))
    pc = cat.get('ponte', {}); N = pc.get('quadros', 12); CMAX = pc.get('custo_max', 9.0); HMAX = pc.get('maos_max', .45)
    SMAX = pc.get('silhueta_max', .03)
    HUBMAX = pc.get('neutra_max', 60)      # caminho no próprio vídeo até a pose neutra: no máximo 2 s
    CLIPMAX[0] = pc.get('clipe_max', 48)   # trecho do próprio vídeo entre dois loops: no máximo tantos quadros
    ND, NH, NS = pc.get('neutra_dist', .07), pc.get('neutra_maos', .2), pc.get('neutra_silhueta', .03)
    # caixa da cabeça fixa (todas as animações têm o mesmo enquadramento): medida no 1º quadro do 1º clipe
    first = next(c for c in cat['loops'].values() if 'clipe' in c)
    B.HEAD.clear(); B.head_box(clip(first['clipe'])[0]); HEADBOX = B.HEAD['b']
    for lid, c in cat['loops'].items():
        for a, b in cat.get('excluir', {}).get(c.get('clipe'), []):
            assert c['ate'] <= a - 0 or c['de'] - c.get('emenda', 10) >= b, f"{lid} usa quadros proibidos {a}-{b} de {c['clipe']}"
    L = build_loops(cat, man_old)
    for lid, l in L.items():
        c = l['cfg']
        print(f"loop {lid:10s} {c.get('clipe', c.get('fonte')):8s} {len(l['fr']):4d} quadros ({len(l['fr']) / FPS:.2f} s) · energia {c.get('e')} · "
              f"{c.get('g', 'base')} · {'livre' if c.get('free') else str(round(l['bpm'])) + ' BPM'}", flush=True)
    # pontes diretas
    no = {tuple(x) for x in cat.get('nao_ligar', [])}
    # pose neutra de cada grupo (quadro de referência no catálogo) e, em cada vídeo que passa por ela, o loop "porta"
    hub = {}
    for g, r in cat.get('neutra', {}).items():
        rf = clip(r['clipe'])[r.get('quadro', 0)]; ref = {'F': B.feats([rf])[0], 'S': skin_grid(rf)}
        clips_g = sorted({l['cfg']['clipe'] for l in L.values() if l['cfg'].get('clipe') and l['cfg'].get('g', 'base') == g})
        for c in clips_g:
            cfgs = [(lid, l['cfg']) for lid, l in L.items() if l['cfg'].get('clipe') == c and l['cfg'].get('neutra', True) and not l['cfg'].get('vaivem')]
            np_ = neutral_point(c, ref, cfgs, ND, NH, NS)
            if np_ and np_['len'] <= HUBMAX: hub[c] = np_
            print(f"pose neutra {g:7s} {c}: " + (f"quadro {np_['z']} (dist {np_['d']:.3f}, mãos {np_['maos']:.2f}, silhueta {np_['sil']:.3f}) "
                  f"→ porta {np_['loop']} ({np_['len']} quadros)" if np_ else 'não passa por ela'), flush=True)
    hubs = {v['loop']: v for v in hub.values()}
    vias = {(v['de'], v['para']): v for v in cat.get('vias', [])}
    plan = []
    for a in L:
        for b in L:
            if a == b or (a, b) in no: continue
            ca, cb = L[a]['cfg'], L[b]['cfg']
            if (a, b) in vias:
                plan.append(('via', a, b, vias[(a, b)])); continue
            if ca.get('clipe') and ca.get('clipe') == cb.get('clipe') and not ca.get('vaivem') and not cb.get('vaivem'):
                ce = clip_edge(L[a], L[b])
                if ce:
                    print(f"clipe {a:>10s} → {b:<10s} pelo próprio clipe ({len(ce[0])} quadros, saída {ce[1]} entrada {ce[2]})", flush=True)
                    plan.append(('clip', a, b, ce)); continue
            if ca.get('g', 'base') != cb.get('g', 'base'): continue
            if ca.get('olhos', 'abertos') == cb.get('olhos', 'abertos'):
                cost, i, j, hands, sil = best_edge(L[a], L[b], N)
                ok = cost <= CMAX and hands <= HMAX and sil <= SMAX
                print(f"ponte {a:>10s} → {b:<10s} custo {cost:5.2f} · mãos {hands:.2f} · silhueta {sil:.3f} · saída {i} "
                      f"entrada {(j + 1) % len(L[b]['fr'])} {'OK' if ok else '-- não liga direto'}", flush=True)
                if ok:
                    plan.append(('dir', a, b, (cost, i, j))); continue
            if a in hubs and b in hubs and ca['clipe'] != cb['clipe']:
                nq = hubs[a]['len'] + 6 + hubs[b]['len']
                print(f"neutra {a:>9s} → {b:<10s} pela pose neutra ({nq} quadros, {nq / FPS:.1f} s)", flush=True)
                plan.append(('hub', a, b, (hubs[a]['z'], hubs[b]['z'])))
    if A.folhas:                       # emenda de cada loop (fim → começo), para conferir
        os.makedirs(A.folhas, exist_ok=True)
        for lid, l in L.items():
            n, m = len(l['fr']), l['cfg'].get('emenda', 10)
            sheet([l['fr'][k % n] for k in range(n - m - 4, n + 6)], os.path.join(A.folhas, f'loop_{lid}.jpg'))
            if l.get('bt'):                     # o quadro de cada batida (ela tem de estar no mesmo ponto do movimento em todos)
                sheet([l['fr'][int(round(q)) % n] for q in cut_points(l)], os.path.join(A.folhas, f'batida_{lid}.jpg'))
    # cortes: para cada par do mesmo grupo, a batida de B que mais parece com cada batida de A
    rh = [l['mv'] for l in L.values() if l.get('bt')]; mref = float(np.median(rh)) if rh else float(np.median([l['mv'] for l in L.values()]))
    cuts = {}
    for a in L:
        for b in L:
            if a != b and L[a]['cfg'].get('g', 'base') == L[b]['cfg'].get('g', 'base'):
                cuts[f'{a}>{b}'] = cut_table(L[a], L[b], mref)
    cs = np.array([c for t in cuts.values() for c in t[1::2]]) / 10 if cuts else np.zeros(1)
    print(f'cortes: {len(cuts)} pares · custo do melhor encaixe por batida: mediana {np.median(cs):.1f}, 10% {np.percentile(cs, 10):.1f}, 90% {np.percentile(cs, 90):.1f}', flush=True)
    if A.plano:
        return
    os.makedirs(os.path.join(OUT, 'br'), exist_ok=True)
    if A.folhas: os.makedirs(A.folhas, exist_ok=True)
    edges, jobs = {}, []
    for kind, a, b, x in plan:
        X, Y = L[a], L[b]
        if kind == 'clip':
            fr, ea, eb = x; cost = 0.0
        elif kind == 'hub':
            fr, ea, eb = hub_frames(X, Y, *x); cost = 0.0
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
    # arquivos antigos saem (os nomes têm hash), menos os loops do site reaproveitados como estão (sem codificar de novo)
    keep = {os.path.abspath(os.path.join(ROOT, man_old['loops'][c['fonte'][5:]][k])) for lid, c in cat['loops'].items()
            if c.get('fonte', '').startswith('site:') and not L[lid].get('novo') for k in ('av1', 'avc')}
    for d in (OUT, os.path.join(OUT, 'br')):
        for f in os.listdir(d):
            if f.endswith('.mp4') and os.path.abspath(os.path.join(d, f)) not in keep: os.remove(os.path.join(d, f))
    loops = {}
    def enc_loop(lid):
        l = L[lid]; c = l['cfg']
        if c.get('fonte', '').startswith('site:') and not l.get('novo') and os.path.abspath(OUT) == os.path.abspath(os.path.join(ROOT, 'assets', 'fm')):
            old = man_old['loops'][c['fonte'][5:]]; files = {'av1': old['av1'], 'avc': old['avc']}
        else:
            files = encode(l['fr'], os.path.join(OUT, lid))
        return lid, {**files, 'bpm': round(l['bpm'], 2), 'd': round(len(l['fr']) / FPS, 3), 'n': len(l['fr']), 'e': c.get('e', 3),
                     'g': c.get('g', 'base'), **({'free': 1} if c.get('free') else {}), 'desc': c.get('desc', ''),
                     **({'bt': l['bt'], 'ph': round(l['ph'], 1)} if l.get('bt') else {}), **({'tags': c['tags']} if c.get('tags') else {})}
    with ThreadPoolExecutor(3) as ex:
        for lid, e in ex.map(enc_loop, L):
            loops[lid] = e; print('loop gravado', lid, flush=True)
        for key, files in ex.map(lambda j: (j[0], encode(j[1], j[2])), jobs):
            edges[key].update(files)
    print(f'{len(loops)} loops, {len(edges)} pontes', flush=True)
    poster = man_old.get('poster')
    if 'chill' in L:   # retrato parado (sem WebGL / reduzir movimento): 1º quadro do loop parado
        from PIL import Image
        old = poster and os.path.join(ROOT, poster)
        if old and os.path.dirname(old) == os.path.abspath(OUT) and os.path.exists(old): os.remove(old)
        f = np.asarray(L['chill']['fr'][0], np.float32); a = f[..., 3:4]
        rgb = np.where(a > .5, f[..., :3] * 255 / np.maximum(a, 1e-3), 0)
        p = os.path.join(OUT, 'mandy.webp')
        Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a], 2).astype(np.uint8), 'RGBA').save(p, 'WEBP', quality=86, method=6)
        h = hashlib.sha1(open(p, 'rb').read()).hexdigest()[:8]; dst = os.path.join(OUT, f'mandy.{h}.webp'); os.replace(p, dst)
        poster = os.path.relpath(dst, ROOT)
    man = {'crop': man_old['crop'], 'poster': poster, 'loops': loops, 'edges': edges, 'cuts': cuts}
    txt = json.dumps(man, indent=1, sort_keys=True, ensure_ascii=False)
    import re
    txt = re.sub(r'\[\s*((?:-?\d+,\s*)+-?\d+)\s*\]', lambda m: '[' + re.sub(r'\s+', '', m.group(1)) + ']', txt)   # listas de números numa linha só
    open(MAN, 'w').write(txt + '\n')
    tot = sum(os.path.getsize(os.path.join(ROOT, e[k])) for e in list(loops.values()) + list(edges.values()) for k in ('av1',) if k in e)
    print(f'manifesto {os.path.relpath(MAN, ROOT)} · AV1 total {tot / 1024:.0f} KB')


if __name__ == '__main__':
    main()
