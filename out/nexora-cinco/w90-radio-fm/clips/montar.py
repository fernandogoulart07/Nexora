# Monta as animações da Mandy para o vídeo NEXORA FM (rádio), estação por estação.
#
#   python3 montar.py edl.json PASTA_SAIDA [--work PASTA_TRABALHO] [--so 03_aku,04_metal] [--rgba]
#
# O que faz, a partir dos clipes que o dono gera (Grok/ChatGPT, 24 qps):
#   1. Usa um "master" de 120 qps de cada clipe (minterpolate do ffmpeg; ver masters.sh) para poder mudar a velocidade
#      sem trancos.
#   2. Corta e muda a velocidade de cada trecho conforme o edl.json. A velocidade é escolhida para os movimentos dela
#      caírem no ritmo da estação, e cada estação fica com a duração exata do bloco no vídeo. As mudanças de velocidade
#      são suaves (rampa de 0,25 s), e os cortes dentro do mesmo clipe são feitos em poses quase iguais, com uma fusão
#      curta (0,1 s).
#   3. Tira o fundo com IA (rembg, isnet-general-use), desfaz o zoom da câmera (zoom_track.py) e deixa a Mandy sempre do
#      mesmo tamanho e no mesmo lugar em todos os clipes: topo da cabeça em y=96 e cabeça em x=540 (quadro 1080×1080),
#      igual ao enquadramento do terminal.
#   4. Grava cada estação em PASTA_SAIDA/NN_estacao.mp4 (60 qps, sem som) e a sequência inteira, com as emendas entre
#      estações, em PASTA_SAIDA/sequencia.mp4. Com --rgba grava também os quadros com transparência (para o terminal).
import json, os, sys, subprocess, argparse
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('edl'); ap.add_argument('out')
ap.add_argument('--work', default=os.environ.get('NXFM_WORK', '/tmp/nxfm-work'))
ap.add_argument('--so', default=''); ap.add_argument('--rgba', action='store_true')
ap.add_argument('--sem-sequencia', action='store_true')
ap.add_argument('--plano', action='store_true', help='só mostra os tempos de cada estação')
A = ap.parse_args()
BASE = os.path.dirname(os.path.abspath(A.edl))
cfg = json.load(open(A.edl)); os.makedirs(A.out, exist_ok=True); os.makedirs(A.work, exist_ok=True)
FPS, MFPS = cfg['fps'], cfg['master_fps']; DT = 1 / FPS
W, H = cfg['quadro']; K, HREF = cfg['escala'], cfg['altura_ref']; OX, OY = cfg['ancora']; F0, F1 = cfg['fade']
RAMPA = int(round(cfg.get('rampa', .25) * FPS)); FUSAO = int(round(cfg.get('fusao_corte', .1) * FPS))
CLIPS = cfg['clips']


# ---------- tempo: trechos → tempo de origem de cada quadro de saída ----------
def runs_of(st):
    """Divide os trechos em blocos contínuos (um corte começa um bloco novo)."""
    runs = []
    for p in st['trechos']:
        if not runs or p.get('corte'): runs.append([])
        runs[-1].append(p)
    return runs


def run_times(run, scale, extra_a=0, extra_b=0):
    """Tempo de origem de cada quadro de um bloco contínuo, com velocidade suavizada nas trocas.
    extra_a/extra_b: quadros a mais antes/depois (para as fusões), na velocidade da ponta."""
    v = np.concatenate([np.full(max(1, int(round((p['ate'] - p['de']) / (p['vel'] * scale) * FPS))), p['vel'] * scale) for p in run])
    n = len(v)
    if RAMPA > 1 and len(run) > 1:
        k = np.ones(RAMPA) / RAMPA
        v = np.convolve(np.pad(v, (RAMPA // 2, RAMPA - 1 - RAMPA // 2), mode='edge'), k, 'valid')
    t = run[0]['de'] + DT * np.concatenate([[0], np.cumsum(v)[:-1]])
    span = run[-1]['ate'] - run[0]['de']
    t = run[0]['de'] + (t - run[0]['de']) * span / (DT * v.sum())        # termina exatamente no fim do trecho
    pre = run[0]['de'] - DT * v[0] * np.arange(extra_a, 0, -1)
    post = t[-1] + DT * v[-1] * np.arange(1, extra_b + 1)
    return np.concatenate([pre, t, post]), n


def station_frames(st, extra_a=0, extra_b=0):
    """Quadros da estação: cada quadro = [(peso, tempo_origem)]. Dura exatamente st['dur'] (+ extra_a/extra_b quadros
    de sobra nas pontas, para as fusões entre estações). Os cortes entre blocos viram fusões curtas, centradas no corte."""
    runs = runs_of(st); nout = int(round(st['dur'] * FPS))
    nat = sum((p['ate'] - p['de']) / p['vel'] for p in st['trechos']); scale = nat / st['dur']
    lens = [run_times(r, scale)[1] for r in runs]; lens[-1] += nout - sum(lens)
    h = FUSAO // 2; total = nout + extra_a + extra_b
    frames = [[] for _ in range(total)]; pos = extra_a; cuts = []
    for i, r in enumerate(runs):
        ea = h if i > 0 else extra_a; eb = h if i < len(runs) - 1 else extra_b
        t, n = run_times(r, scale, ea, eb)
        core = np.interp(np.linspace(0, n - 1, lens[i]), np.arange(n), t[ea:ea + n])
        t = np.concatenate([t[:ea], core, t[ea + n:]])
        for j, ts in enumerate(t):
            k = pos - ea + j
            if 0 <= k < total: frames[k].append(float(ts))
        if i > 0: cuts.append(pos)
        pos += lens[i]
    out = []
    for k, f in enumerate(frames):
        if len(f) == 1: out.append([(1.0, f[0])]); continue
        c = min(cuts, key=lambda c: abs(c - k))
        w = float(np.clip((k - (c - h) + .5) / (2 * h), 0, 1))
        out.append([(1 - w, f[0]), (w, f[1])])
    return out


# ---------- quadros do master e alfa ----------
def master_info(c):
    m = os.path.join(A.work, f'{c}_120.mp4')
    w, h, n = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                                       'stream=width,height,nb_read_packets', '-of', 'csv=p=0', m]).decode().strip().split(',')
    return m, int(w), int(h), int(n)


INFO = {}
def idx_of(c, t):
    return int(np.clip(round(t * MFPS), 0, INFO[c][3] - 1))


def extract(c, need):
    """Decodifica o master uma vez e guarda só os quadros necessários (PNG no cache)."""
    d = os.path.join(A.work, 'frames', c); os.makedirs(d, exist_ok=True)
    miss = sorted(i for i in need if not os.path.exists(f'{d}/{i:05d}.png'))
    if not miss: return
    m, w, h, n = INFO[c]; ms = set(miss)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', m, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for i in range(n):
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        if i in ms: Image.frombytes('RGB', (w, h), b).save(f'{d}/{i:05d}.png', compress_level=1)
        if i >= miss[-1]: break
    p.stdout.close(); p.kill()


SESS = None
def alpha(c, i):
    f = os.path.join(A.work, 'alpha', c, f'{i:05d}.png')
    if not os.path.exists(f):
        global SESS
        from rembg import new_session, remove
        SESS = SESS or new_session('isnet-general-use')
        os.makedirs(os.path.dirname(f), exist_ok=True)
        remove(Image.open(os.path.join(A.work, 'frames', c, f'{i:05d}.png')), session=SESS, only_mask=True).save(f)
    return Image.open(f).convert('L')


# ---------- enquadramento ----------
ZOOM = {}
for c, v in CLIPS.items():
    if v.get('zoom'):
        z = json.load(open(os.path.join(BASE, v['zoom']))); ZOOM[c] = (np.array(z['z']), z['fps'], np.array(z['c'], float))


def figure(c, t):
    """Mandy sem fundo, já no enquadramento do terminal: RGBA W×H."""
    i = idx_of(c, t)
    rgb = Image.open(os.path.join(A.work, 'frames', c, f'{i:05d}.png'))
    a = alpha(c, i).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    rgb.putalpha(a)
    cv = CLIPS[c]; s = K * HREF / cv['altura0']; rx, ry = cv['ref']          # ref = cabeça no 1º quadro (x do centro, y do topo)
    z, cx, cy = 1.0, 0.0, 0.0
    if c in ZOOM:
        zz, zf, cc = ZOOM[c]; z = float(np.interp(t * zf, np.arange(len(zz)), zz)); cx, cy = cc
    f = s / z                                                                # escala final do quadro de origem
    qx = OX + s * (cx * (1 - 1 / z) - rx); qy = OY + s * (cy * (1 - 1 / z) - ry)
    im = rgb.convert('RGBa').transform((W, H), Image.AFFINE, (1 / f, 0, -qx / f, 0, 1 / f, -qy / f), resample=Image.BICUBIC).convert('RGBA')
    r, g, b, al = im.split()
    sharp = Image.merge('RGB', (r, g, b)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    ramp = np.clip((F1 - np.arange(H)) / (F1 - F0), 0, 1)[:, None]          # some embaixo, como um busto
    al = Image.fromarray((np.asarray(al) * ramp).astype(np.uint8))
    sharp.putalpha(al); return sharp


def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


BGC = {}
def background(col):
    if col not in BGC:
        y, x = np.mgrid[0:H, 0:W]; d = np.sqrt((x - OX) ** 2 + ((y - 470) * 1.15) ** 2) / 620
        g = np.clip(1 - d, 0, 1) ** 2 * .26
        base = np.array([3, 4, 9], float); cc = np.array(hexrgb(col), float)
        BGC[col] = Image.fromarray((base + (cc - base) * g[..., None]).astype(np.uint8))
    return BGC[col]


def frame_rgb(st, comps):
    """Quadro final de uma estação: fundo com brilho na cor da estação, contorno de luz e a Mandy."""
    acc = None
    for w, t in comps:
        fig = figure(st['clip'], t)
        bg = background(st['cor']).copy()
        glow = fig.getchannel('A').filter(ImageFilter.GaussianBlur(38)).point(lambda v: int(v * .42))
        bg.paste(Image.new('RGB', (W, H), hexrgb(st['cor'])), (0, 0), glow)
        bg.paste(fig, (0, 0), fig)
        arr = np.asarray(bg, float) * w
        acc = arr if acc is None else acc + arr
    return acc


def encoder(path):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                             '-i', '-', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                             '-movflags', '+faststart', path], stdin=subprocess.PIPE)


def sintonia(a, b, w, seed):
    """Troca de estação entre clipes diferentes: glitch de sintonia (bandas deslocadas, cores separadas, linhas e ruído)
    que cresce até o meio, corte seco no meio e some depois. Esconde a mudança de pose sem deixar imagem dupla."""
    base = a if w < .5 else b; I = 1 - abs(w - .5) * 2                      # intensidade: 0 → 1 (no corte) → 0
    I = I ** 1.5; rng = np.random.default_rng(seed); out = base.copy()
    y = 0
    while y < H:                                                            # faixas horizontais deslocadas
        hh = int(rng.integers(8, 70)); dx = int(rng.normal(0, 55 * I))
        if rng.random() < .55 * I + .1: out[y:y + hh] = np.roll(base[y:y + hh], dx, axis=1)
        y += hh
    d = int(16 * I)                                                         # cores separadas
    if d: out[..., 0] = np.roll(out[..., 0], d, axis=1); out[..., 2] = np.roll(out[..., 2], -d, axis=1)
    out[::2] *= 1 - .28 * I                                                 # linhas de TV
    out += rng.normal(0, 14 * I, out.shape[:2])[..., None]                  # chuvisco
    out *= 1 + .18 * I * (abs(w - .5) < .06)                                # clarão no corte
    return np.clip(out, 0, 255)


# ---------- plano: estações e sequência ----------
ST = {s['id']: s for s in cfg['estacoes']}
order = [s['id'] for s in cfg['estacoes']]
only = [x for x in A.so.split(',') if x]
D = int(round(cfg.get('fusao_estacoes', .3) * FPS)); h = D // 2; TRANS = cfg.get('transicao_estacoes', 'sintonia')

plans = {}
for k, sid in enumerate(order):
    st = ST[sid]
    cont_prev = k > 0 and st.get('emenda') == 'continua'
    cont_next = k + 1 < len(order) and ST[order[k + 1]].get('emenda') == 'continua'
    ea = 0 if (k == 0 or cont_prev) else h
    eb = 0 if (k + 1 == len(order) or cont_next) else h
    plans[sid] = (station_frames(st, ea, eb), ea, eb)

if A.plano:
    for sid in order:
        fr, ea, eb = plans[sid]; t = np.array([sum(w * x for w, x in c) for c in fr]); v = np.diff(t) * FPS
        print(f"{sid}: {len(fr) - ea - eb} quadros ({(len(fr) - ea - eb) / FPS:.3f} s) +{ea}/{eb} de sobra | origem {t[ea]:.3f} → {t[len(fr) - eb - 1]:.3f} s"
              f" | velocidade {v.min():.2f}–{v.max():.2f} | fusões {sum(len(c) > 1 for c in fr)}")
        print('   vel a cada 0,5 s:', ' '.join(f'{x:.2f}' for x in v[ea::30]))
    sys.exit()
for c in CLIPS: INFO[c] = master_info(c)
need = {c: set() for c in CLIPS}
for sid, (fr, ea, eb) in plans.items():
    if only and sid not in only and A.sem_sequencia: continue
    for comps in fr:
        for w, t in comps: need[ST[sid]['clip']].add(idx_of(ST[sid]['clip'], t))
for c in CLIPS:
    if need[c]: extract(c, need[c]); print('quadros', c, len(need[c]), flush=True)

# estações (e a sequência ao mesmo tempo: só as pontas ficam na memória para a fusão entre estações)
do_seq = not A.sem_sequencia and not only
seq = encoder(os.path.join(A.out, 'sequencia.mp4')) if do_seq else None
pending = []
for sid in order:
    if only and sid not in only: continue
    fr, ea, eb = plans[sid]; st = ST[sid]; n = len(fr) - ea - eb
    enc = encoder(os.path.join(A.out, f'{sid}.mp4'))
    if A.rgba: os.makedirs(os.path.join(A.out, 'rgba', sid), exist_ok=True)
    tail = []
    for j, comps in enumerate(fr):
        img = frame_rgb(st, comps); core = ea <= j < ea + n
        if core: enc.stdin.write(img.astype(np.uint8).tobytes())
        if A.rgba and core:
            fig = figure(st['clip'], comps[0][1]) if len(comps) == 1 else None
            if fig: fig.save(os.path.join(A.out, 'rgba', sid, f'{j - ea:04d}.webp'), quality=92)
        if seq:
            if ea and j < ea + h:                          # fusão com o fim da estação anterior (0,3 s)
                w = (j + .5) / (2 * h)
                mix = sintonia(pending[j], img, w, order.index(sid) * 1000 + j) if TRANS == 'sintonia' else pending[j] * (1 - w) + img * w
                seq.stdin.write(mix.astype(np.uint8).tobytes())
            elif core and eb and j - ea >= n - h: tail.append(img)
            elif core: seq.stdin.write(img.astype(np.uint8).tobytes())
            elif j >= ea + n: tail.append(img)
        if j % 60 == 0: print(sid, j, '/', len(fr), flush=True)
    enc.stdin.close(); enc.wait(); pending = tail; print('ok', sid, flush=True)
if seq: seq.stdin.close(); seq.wait(); print('ok sequencia', flush=True)
