# Monta as animações da Mandy para o vídeo NEXORA FM (rádio), estação por estação.
#
#   python3 montar.py edl.json PASTA_SAIDA [--work PASTA_TRABALHO] [--so 03_aku,04_metal] [--rgba]
#
# O que faz, a partir dos clipes que o dono gera (Grok/ChatGPT, 24 qps):
#   1. Usa um "master" de 120 ou 240 qps de cada clipe (minterpolate do ffmpeg; gerado sozinho) para poder mudar a velocidade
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
#   5. "ritmo" (ritmo.py): tira o tranco de 4 quadros que alguns clipes trazem do gerador, redistribuindo o tempo de
#      cada intervalo de origem (o movimento na tela fica com velocidade constante).
#   6. "loops": um ciclo que emenda o fim no começo sem salto. O clipe de loop ("loop": de, ate, ponte) é um trecho de
#      outro clipe mais uma ponte interpolada por movimento (minterpolate) do último quadro de volta ao primeiro, em vez
#      de fusão (que deixaria imagem dupla). Grava PASTA_SAIDA/loop_X.mp4 (enquadramento do terminal) e
#      loop_X_corpo.mp4 (quadro original de corpo inteiro, sem tirar o fundo). A duração é um número inteiro de batidas.
# Os masters que faltam (120 ou 240 qps, "master_fps" por clipe) são gerados sozinhos na pasta de trabalho.
import json, os, sys, subprocess, argparse
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('edl'); ap.add_argument('out')
ap.add_argument('--work', default=os.environ.get('NXFM_WORK', '/tmp/nxfm-work'))
ap.add_argument('--so', default=''); ap.add_argument('--rgba', action='store_true')
ap.add_argument('--sem-sequencia', action='store_true')
ap.add_argument('--plano', action='store_true', help='só mostra os tempos de cada estação')
ap.add_argument('--so-masters', action='store_true', help='só gera os masters que faltam')
ap.add_argument('--rgba-seq', default='', help='grava a sequência inteira com transparência (PASTA/NNNNN.webp), para o vídeo do terminal')
ap.add_argument('--rgba-clipe', default='', help='grava o clipe inteiro sem fundo, no enquadramento do terminal (SAIDA/NNNN.webp), para a biblioteca')
A = ap.parse_args()
BASE = os.path.dirname(os.path.abspath(A.edl))
cfg = json.load(open(A.edl)); os.makedirs(A.out, exist_ok=True); os.makedirs(A.work, exist_ok=True)
FPS, MFPS = cfg['fps'], cfg['master_fps']; DT = 1 / FPS
W, H = cfg['quadro']; K, HREF = cfg['escala'], cfg['altura_ref']; OX, OY = cfg['ancora']; F0, F1 = cfg['fade']
RAMPA = int(round(cfg.get('rampa', .25) * FPS)); FUSAO = int(round(cfg.get('fusao_corte', .1) * FPS))
CLIPS = cfg['clips']
MI = 'mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=none'      # interpolação de movimento (masters e pontes)


def src_of(c):
    """Clipe de origem (o próprio, ou o clipe-base de um loop)."""
    return CLIPS[c].get('base', c)


def mfps(c): return CLIPS[c].get('master_fps', CLIPS[src_of(c)].get('master_fps', MFPS))
def master_path(c): return os.path.join(A.work, f'{c}_{mfps(c)}.mp4')


def probe(path):
    o = dict(l.split('=', 1) for l in subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
             'stream=width,height,nb_read_packets,r_frame_rate', '-of', 'default=noprint_wrappers=1', path]).decode().split())
    return int(o['width']), int(o['height']), int(o['nb_read_packets']), o['r_frame_rate']


def raw_frames(cmd, w, h, want):
    """Lê quadros RGB de um ffmpeg; want = conjunto de índices (para cedo depois do último)."""
    p = subprocess.Popen(cmd + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    out = {}; last = max(want)
    for i in range(last + 1):
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        if i in want: out[i] = b
    p.stdout.close(); p.kill(); p.wait(); return out


def x264(path, w, h, fps, crf='10', preset='veryfast'):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                             '-an', '-c:v', 'libx264', '-crf', crf, '-preset', preset, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path],
                            stdin=subprocess.PIPE)


def ensure_master(c):
    m = master_path(c)
    if os.path.exists(m) and os.path.getsize(m) > 0: return
    cv = CLIPS[c]; mf = mfps(c); tmp = m + '.tmp.mp4'
    if not cv.get('loop'):
        print('master', c, mf, 'qps', flush=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(BASE, cv['video']), '-map', '0:v:0', '-an', '-vf',
                        f'minterpolate=fps={mf}:{MI}', '-c:v', 'libx264', '-crf', '10', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], check=True)
        os.replace(tmp, m); return
    # loop: trecho [de, ate) do master do clipe-base + ponte interpolada de ate → de (em 'ponte' intervalos de origem)
    b = src_of(c); ensure_master(b); lo = cv['loop']; de, ate, pt = lo['de'], lo['ate'], lo['ponte']
    vid = os.path.join(BASE, CLIPS[b]['video']); w, h, n, r = probe(vid); sf = eval(r); k = int(round(mf / sf))
    print('master do loop', c, f'(quadros {de}–{ate} de {b} + ponte de {pt})', flush=True)
    enc = x264(tmp, w, h, mf)
    got = raw_frames(['ffmpeg', '-v', 'error', '-i', master_path(b)], w, h, set(range(k * de, k * ate)))
    for i in range(k * de, k * ate): enc.stdin.write(got[i])
    src = raw_frames(['ffmpeg', '-v', 'error', '-i', vid, '-map', '0:v:0'], w, h, {ate - 1, ate, de, de + 1})
    td = os.path.join(A.work, f'ponte_{c}'); os.makedirs(td, exist_ok=True)
    for j, i in enumerate([ate - 1, ate, de, de + 1]): Image.frombytes('RGB', (w, h), src[i]).save(f'{td}/{j}.png')
    br = raw_frames(['ffmpeg', '-v', 'error', '-framerate', f'{sf}/{pt}', '-i', f'{td}/%d.png', '-vf', f'minterpolate=fps={mf}:{MI}'],
                    w, h, set(range(k * pt, 2 * k * pt)))
    for i in range(k * pt, 2 * k * pt): enc.stdin.write(br[i])
    enc.stdin.close(); enc.wait(); os.replace(tmp, m)


# ---------- ritmo: tempo "igualado" (sem o tranco de 4 quadros) ↔ tempo real de origem ----------
RIT = {}
for c, v in CLIPS.items():
    rf = v.get('ritmo') or CLIPS[src_of(c)].get('ritmo')
    if not rf: continue
    r = json.load(open(os.path.join(BASE, rf))); w = np.array(r['w'], float)
    if v.get('loop'): lo = v['loop']; w = np.concatenate([w[lo['de']:lo['ate']], np.ones(lo['ponte'])])
    RIT[c] = (r['fps'], np.concatenate([[0], np.cumsum(w)]), bool(v.get('loop')))


def _warp(c, t, inv):
    if c not in RIT: return np.asarray(t, float)
    sf, cum, loop = RIT[c]; n = len(cum) - 1; ar = np.arange(n + 1); x = np.asarray(t, float) * sf
    a, b = (cum, ar) if inv else (ar, cum); per = a[-1]
    if loop:
        k = np.floor(x / per); q = x - k * per
        return (k * b[-1] + np.interp(q, a, b)) / sf
    y = np.interp(x, a, b)
    y = np.where(x < 0, x, np.where(x > per, b[-1] + (x - per), y))
    return y / sf


def E(c, t): return _warp(c, t, False)      # tempo real → tempo igualado
def Einv(c, t): return _warp(c, t, True)    # tempo igualado → tempo real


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
    de sobra nas pontas, para as fusões entre estações). Os cortes entre blocos viram fusões curtas, centradas no corte.
    Com "ritmo", o plano é feito no tempo igualado e convertido de volta para o tempo real no fim."""
    c = st['clip']
    st = dict(st, trechos=[dict(p, de=float(E(c, p['de'])), ate=float(E(c, p['ate']))) for p in st['trechos']])
    out = _station_frames(st, extra_a, extra_b)
    return [[(w, float(Einv(c, t))) for w, t in comps] for comps in out]


def _station_frames(st, extra_a=0, extra_b=0):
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
    ensure_master(c); m = master_path(c); w, h, n, _ = probe(m)
    return m, w, h, n


INFO = {}
def idx_of(c, t):
    i = int(round(t * mfps(c)))
    return i % INFO[c][3] if CLIPS[c].get('loop') else int(np.clip(i, 0, INFO[c][3] - 1))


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
    cv = CLIPS[c] if 'altura0' in CLIPS[c] else CLIPS[src_of(c)]; s = K * HREF / cv['altura0']; rx, ry = cv['ref']          # ref = cabeça no 1º quadro (x do centro, y do topo)
    z, cx, cy = 1.0, 0.0, 0.0
    if c in ZOOM:
        zz, zf, cc = ZOOM[c]; z = float(np.interp(t * zf, np.arange(len(zz)), zz)); cx, cy = cc
    elif CLIPS[c].get('zoom_fixo') and src_of(c) in ZOOM:                   # loop num trecho em que a câmera já parou
        z = float(CLIPS[c]['zoom_fixo']); cx, cy = ZOOM[src_of(c)][2]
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

LOOPS = cfg.get('loops', [])
def loop_frames(lp):
    """Um ciclo do loop com 'batidas' batidas a 'bpm': passo constante no tempo igualado, e o quadro seguinte ao último
    é o primeiro (o master do loop já emenda o fim no começo)."""
    c = lp['clip']; lo = CLIPS[c]['loop']; sf = eval(probe(os.path.join(BASE, CLIPS[src_of(c)]['video']))[3])
    L = (lo['ate'] - lo['de'] + lo['ponte']) / sf; tot = float(E(c, L)); nout = int(round(lp['batidas'] * 60 / lp['bpm'] * FPS))
    e0 = float(E(c, lp.get('inicio', 0)))
    return [[(1.0, float(Einv(c, e0 + k * tot / nout)))] for k in range(nout)], L
lplans = {lp['id']: loop_frames(lp) for lp in LOOPS}

if A.so_masters:
    for c in CLIPS: ensure_master(c)
    sys.exit()
if A.rgba_clipe:
    # o clipe inteiro, quadro a quadro (30 qps no tempo igualado: sem o tranco do gerador), já sem fundo e no enquadramento
    # do terminal: base da biblioteca de animações (biblioteca.py), de onde saem os loops e as emendas entre animações
    c = A.rgba_clipe; INFO[c] = master_info(c)
    _, _, ns, r = probe(os.path.join(BASE, CLIPS[c]['video'])); L = (ns - 1) / eval(r); Le = float(E(c, L))
    ts = [float(Einv(c, k * DT)) for k in range(int(Le * FPS + 1e-6) + 1)]
    extract(c, {idx_of(c, t) for t in ts}); print('quadros', c, len(ts), flush=True)
    os.makedirs(A.out, exist_ok=True)
    for k, t in enumerate(ts):
        figure(c, t).save(os.path.join(A.out, f'{k:04d}.webp'), quality=92)
        if k % 30 == 0: print('rgba', c, k, '/', len(ts), flush=True)
    json.dump({'clip': c, 'video': CLIPS[c]['video'], 'fps': FPS, 'quadros': len(ts), 'tempo_origem': [round(t, 4) for t in ts]},
              open(os.path.join(A.out, 'info.json'), 'w'))
    print('ok rgba-clipe', c, len(ts), 'quadros', flush=True); sys.exit()
if A.plano:
    for sid in order:
        fr, ea, eb = plans[sid]; t = np.array([sum(w * x for w, x in c) for c in fr]); v = np.diff(t) * FPS
        print(f"{sid}: {len(fr) - ea - eb} quadros ({(len(fr) - ea - eb) / FPS:.3f} s) +{ea}/{eb} de sobra | origem {t[ea]:.3f} → {t[len(fr) - eb - 1]:.3f} s"
              f" | velocidade {v.min():.2f}–{v.max():.2f} | fusões {sum(len(c) > 1 for c in fr)}")
        print('   vel a cada 0,5 s:', ' '.join(f'{x:.2f}' for x in v[ea::30]))
    for lp in LOOPS:
        fr, L = lplans[lp['id']]; n = len(fr)
        print(f"{lp['id']}: loop de {n} quadros ({n / FPS:.3f} s = {lp['batidas']} batidas a {lp['bpm']} BPM) | ciclo de origem {L:.3f} s"
              f" | velocidade média {L / (n / FPS):.3f}")
    sys.exit()
for c in CLIPS: INFO[c] = master_info(c)
if only:
    bad = [x for x in only if x not in ST and x not in lplans]
    if bad: sys.exit(f'não existe: {bad}')
need = {c: set() for c in CLIPS}
do_seq = not A.sem_sequencia and not only
for sid, (fr, ea, eb) in plans.items():
    if not do_seq and only and sid not in only: continue
    for comps in fr:
        for w, t in comps: need[ST[sid]['clip']].add(idx_of(ST[sid]['clip'], t))
for lp in LOOPS:
    if only and lp['id'] not in only: continue
    for comps in lplans[lp['id']][0]:
        for w, t in comps: need[lp['clip']].add(idx_of(lp['clip'], t))
for c in CLIPS:
    if need[c]: extract(c, need[c]); print('quadros', c, len(need[c]), flush=True)

def figure_rgba(c, comps):
    """Mandy com transparência (pré-multiplicada, float H×W×4) de um quadro com 1 ou 2 componentes (fusão de corte)."""
    acc = None
    for w, t in comps:
        a = np.asarray(figure(c, t), np.float32); a[..., :3] *= a[..., 3:4] / 255
        acc = a * w if acc is None else acc + a * w
    return acc


def sintonia_rgba(a, b, w, seed):
    """O mesmo glitch de sintonia, na camada com transparência (pré-multiplicada): as faixas e as cores separadas levam
    o alfa junto, as linhas e o chuvisco só mexem na cor."""
    base = a if w < .5 else b; I = (1 - abs(w - .5) * 2) ** 1.5; rng = np.random.default_rng(seed); out = base.copy()
    y = 0
    while y < H:
        hh = int(rng.integers(8, 70)); dx = int(rng.normal(0, 55 * I))
        if rng.random() < .55 * I + .1: out[y:y + hh] = np.roll(base[y:y + hh], dx, axis=1)
        y += hh
    d = int(16 * I)
    if d:
        r0, b0, al = np.roll(out[..., 0], d, axis=1), np.roll(out[..., 2], -d, axis=1), out[..., 3]
        out[..., 3] = np.maximum.reduce([al, np.roll(al, d, axis=1), np.roll(al, -d, axis=1)]); out[..., 0], out[..., 2] = r0, b0
    out[::2, :, :3] *= 1 - .28 * I
    m = out[..., 3:4] / 255
    out[..., :3] += rng.normal(0, 14 * I, out.shape[:2])[..., None] * m
    out[..., :3] *= 1 + .18 * I * (abs(w - .5) < .06)
    out[..., :3] = np.minimum(out[..., :3], out[..., 3:4])
    return np.clip(out, 0, 255)


def save_rgba(arr, path):
    a = arr[..., 3:4]; rgb = np.where(a > .5, arr[..., :3] * 255 / np.maximum(a, 1e-3), 0)
    Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a], 2).astype(np.uint8), 'RGBA').save(path, 'WEBP', quality=90, method=3)


if A.rgba_seq:
    os.makedirs(A.rgba_seq, exist_ok=True); pending = []; k_out = 0; marks = []
    for sid in order:
        fr, ea, eb = plans[sid]; st = ST[sid]; n = len(fr) - ea - eb; tail = []; marks.append((sid, k_out))
        for j, comps in enumerate(fr):
            core = ea <= j < ea + n
            if not core and not (ea and j < ea + h) and not (j >= ea + n): continue
            img = figure_rgba(st['clip'], comps)
            if ea and j < ea + h:
                w = (j + .5) / (2 * h); out = sintonia_rgba(pending[j], img, w, order.index(sid) * 1000 + j)
            elif core and eb and j - ea >= n - h: tail.append(img); continue
            elif core: out = img
            else: tail.append(img); continue
            save_rgba(out, os.path.join(A.rgba_seq, f'{k_out:05d}.webp')); k_out += 1
            if k_out % 120 == 0: print('rgba', k_out, flush=True)
        pending = tail
    json.dump({'fps': FPS, 'quadros': k_out, 'estacoes': marks}, open(os.path.join(A.rgba_seq, 'info.json'), 'w'))
    print('ok rgba-seq', k_out, 'quadros', flush=True); sys.exit()

# estações (e a sequência ao mesmo tempo: só as pontas ficam na memória para a fusão entre estações)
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

# loops: versão do terminal e versão de corpo inteiro (quadro original do master, sem tirar o fundo)
for lp in LOOPS:
    if only and lp['id'] not in only: continue
    fr, L = lplans[lp['id']]; c = lp['clip']; _, w0, h0, _ = INFO[c]
    enc = encoder(os.path.join(A.out, f"{lp['id']}.mp4"))
    body = x264(os.path.join(A.out, f"{lp['id']}_corpo.mp4"), w0, h0, FPS, crf='16', preset='medium')
    if A.rgba: os.makedirs(os.path.join(A.out, 'rgba', lp['id']), exist_ok=True)
    for j, comps in enumerate(fr):
        enc.stdin.write(frame_rgb(lp, comps).astype(np.uint8).tobytes())
        i = idx_of(c, comps[0][1])
        body.stdin.write(Image.open(os.path.join(A.work, 'frames', c, f'{i:05d}.png')).convert('RGB').tobytes())
        if A.rgba: figure(c, comps[0][1]).save(os.path.join(A.out, 'rgba', lp['id'], f'{j:04d}.webp'), quality=92)
        if j % 60 == 0: print(lp['id'], j, '/', len(fr), flush=True)
    enc.stdin.close(); enc.wait(); body.stdin.close(); body.wait(); print('ok', lp['id'], flush=True)
