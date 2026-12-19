#!/usr/bin/env python3
"""Mandy em vídeo: converte loops curtos (~6 s) para o site (Fase M do CLAUDE.md).

Uso:
  python3 scripts/mandy_loops.py PASTA_COM_VIDEOS              converte todos (nome do arquivo = pose)
  python3 scripts/mandy_loops.py PASTA --only idle,wave         só algumas poses
  python3 scripts/mandy_loops.py --kit PASTA_SAIDA              imagens das poses em fundo verde, para animar
  python3 scripts/mandy_loops.py --remove wave                  tira uma pose do site (volta a imagem parada)
  python3 scripts/mandy_loops.py --list                         mostra o que está no site
  python3 scripts/mandy_loops.py --refazer idle,wave            refaz loops que já estão no site (sem o vídeo original):
                                                                emenda, tranco de 4 quadros, 30 qps e um quadro-chave só
Depois: python3 scripts/build_site.py scripts/base_index.html index.html

Nome do arquivo = pose (idle.mp4, wave.mov...). Poses: ver POSES abaixo. A única obrigatória é "idle".
Entrada aceita: vídeo com transparência (ProRes 4444 .mov, WebM com alfa, pasta de PNGs) ou com fundo
verde liso (chroma key, detectado sozinho). Corpo inteiro, câmera parada.

O que o script faz, por vídeo:
 1. tira o fundo verde (se houver) e o reflexo verde nas bordas;
 2. encaixa a Mandy no mesmo lugar das imagens atuais (cabeça, pés e altura iguais), para que todas as
    poses fiquem alinhadas e as sombras do site continuem no lugar;
 3. tira o "tranco" de 4 quadros dos geradores de vídeo e passa para 30 qps, criando os quadros novos por fluxo
    óptico (scripts/mandy_studio.py; cor e transparência juntas, sem imagem dupla);
 4. fecha o loop: o fim (quase parado) converge para o 1º quadro, ou uma ponte por fluxo óptico liga o último
    quadro ao 1º; nada de fusão do começo com o fim (deixava uma "mão fantasma");
 5. gera 3 recortes: corpo inteiro (computador), busto (terminal) e rosto (painel do celular);
 6. grava em "alfa empilhado" (cor em cima, transparência embaixo) em AV1 e H.264, que todos os navegadores
    tocam com transparência via WebGL (ref.: Jake Archibald, "Video with alpha transparency on the web").
Saída: assets/mandy/*.mp4 (nomes com hash, cache imutável) + data/mandy_loops.json (lido pelo build_site.py).
"""
import argparse, glob, hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mandy_studio as ST  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'mandy')
MANIFEST = os.path.join(ROOT, 'data', 'mandy_loops.json')

# mesma ordem/índices do site (poses 0-7 = figura principal; 0-17 = terminal)
POSES = ['wave', 'present', 'count', 'point', 'arms_crossed', 'finger_up', 'invite', 'idle', 'thinking',
         'listening', 'explaining', 'point_left', 'present_left', 'excited', 'thumbs_up', 'shrug', 'caution', 'thanks']

# Molde = imagens atuais (731x1100): topo da cabeça y=5, sola dos pés y=1083; centro dos pés por pose.
TOP, SOLE = 5, 1083
FEET_X = {'wave': 327.2, 'present': 313.6, 'count': 311.2, 'point': 348.5, 'arms_crossed': 333.1,
          'finger_up': 331.3, 'invite': 310.8, 'idle': 329.8,
          # thinking: o busto do terminal (b08) fica 32 px à direita da pose parada; o frame de corpo inteiro
          # do scripts/mandy_anim_pack.py usa as pernas da idle deslocadas igual
          'thinking': 361.8}
# Recortes em coordenadas do molde (x, y, largura, altura) -> tamanho de saída. Medidos por comparação de
# imagens: o busto do terminal e o rosto do celular são recortes da figura inteira.
PLACES = {
    'full': ((0, 0, 732, 1100), (732, 1100)),
    'bust': ((-132, 0, 922, 643), (1152, 804)),   # 1152x1608 empilhado: cabe no nível 4.0 do H.264
    'face': ((106, -7, 441, 565), (240, 308)),
}
# Kit para animar: 1080x1920 (9:16), fundo verde de chroma, imagem atual x1.6
KIT = dict(W=1080, H=1920, k=1.6, x0=-114, y0=72, green=(0, 177, 64))
MAX_FPS = 30
OUT_FPS = 30      # saída: os clipes de 24 qps do gerador viram 30 qps (quadros novos por fluxo óptico)
BLEND_S = 0.5      # até quanto do fim do clipe pode convergir para o 1º quadro
RHYTHM_MIN = 4.0   # força do tranco (mandy_studio.band_peak do movimento) a partir da qual ele é corrigido


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(src):
    if os.path.isdir(src):
        files = sorted(f for f in os.listdir(src) if f.lower().endswith(('.png', '.webp', '.tif', '.tiff')))
        if not files:
            raise SystemExit(f'{src}: pasta sem imagens')
        im = Image.open(os.path.join(src, files[0]))
        return dict(seq=[os.path.join(src, f) for f in files], w=im.width, h=im.height, fps=30.0,
                    alpha=im.mode in ('RGBA', 'LA'), vpx=None)
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,pix_fmt,r_frame_rate,codec_name:stream_tags=alpha_mode',
                                   '-of', 'json', src], check=True, capture_output=True, text=True).stdout)
    st = j['streams'][0]
    n, d = st.get('r_frame_rate', '30/1').split('/')
    fps = float(n) / float(d or 1)
    pf = st.get('pix_fmt', '')
    vpx = st['codec_name'] if st['codec_name'] in ('vp8', 'vp9') and (st.get('tags') or {}).get('alpha_mode') == '1' else None
    alpha = bool(vpx) or any(t in pf for t in ('yuva', 'rgba', 'argb', 'bgra', 'abgr', 'gbrap', 'ya'))
    return dict(seq=None, w=st['width'], h=st['height'], fps=fps, alpha=alpha, vpx=vpx)


def decode_cmd(src, info, fps, vf):
    if info['seq']:  # pasta de imagens: lista com a duração de cada quadro
        lst = os.path.join(OUT, '.seq.txt')
        os.makedirs(OUT, exist_ok=True)
        with open(lst, 'w') as f:
            for p in info['seq']:
                f.write(f"file '{os.path.abspath(p)}'\nduration {1 / fps}\n")
        cmd = ['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
    else:
        cmd = ['ffmpeg', '-v', 'error']
        if info['vpx']:  # WebM com alfa: o decodificador nativo ignora a transparência
            cmd += ['-c:v', 'libvpx-vp9' if info['vpx'] == 'vp9' else 'libvpx']
        cmd += ['-i', src]
    return cmd + ['-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-']


def read_frames(src, info, fps, vf):
    w, h = info['w'], info['h']
    p = subprocess.Popen(decode_cmd(src, info, fps, vf), stdout=subprocess.PIPE)
    size = w * h * 4
    frames = []
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        frames.append(np.frombuffer(b, np.uint8).reshape(h, w, 4))
    p.wait()
    if not frames:
        raise SystemExit(f'{src}: não consegui ler os quadros')
    return frames


def detect_key(frame):
    """Cor do fundo pelos 4 cantos do 1º quadro. Devolve (r,g,b) se for verde de chroma, senão None."""
    h, w = frame.shape[:2]
    s = max(8, min(w, h) // 24)
    pts = np.concatenate([frame[:s, :s, :3].reshape(-1, 3), frame[:s, -s:, :3].reshape(-1, 3),
                          frame[-s:, :s, :3].reshape(-1, 3), frame[-s:, -s:, :3].reshape(-1, 3)])
    r, g, b = np.median(pts, axis=0)
    if g > 90 and g > 1.35 * r and g > 1.35 * b:
        return int(r), int(g), int(b)
    return None


def anchors(alpha):
    """Topo da cabeça, sola e centro dos pés (ignora pontinhos soltos)."""
    m = alpha > 127
    rows = m.sum(1)
    need = max(3, int(0.004 * m.shape[1]))
    ys = np.nonzero(rows >= need)[0]
    if len(ys) < 10:
        return None
    top, sole = int(ys[0]), int(ys[-1])
    hh = sole - top
    fy, fx = np.nonzero(m[sole - max(2, int(0.06 * hh)):sole + 1])
    return top, sole, float(fx.mean()), m.shape[0]


def fit(frames, name):
    """Escala/deslocamento fonte -> molde, pela mediana dos primeiros quadros."""
    got = [a for a in (anchors(f[..., 3]) for f in frames[:12]) if a]
    if not got:
        raise SystemExit(f'{name}: não achei a Mandy no vídeo (fundo não foi removido?)')
    top, sole, fx, h = (float(np.median([g[i] for g in got])) for i in range(4))
    if sole >= h - 2:
        print(f'  ! {name}: os pés parecem cortados na borda de baixo; o encaixe pode ficar errado')
    s = (SOLE - TOP) / max(1.0, sole - top)          # px do molde por px da fonte
    ox = FEET_X.get(name, 330.0) - fx * s
    oy = SOLE - sole * s
    return s, ox, oy


def place(frame_pm, s, ox, oy, rect, out):
    """Recorta o retângulo do molde na fonte (pré-multiplicada) e redimensiona com antisserrilhado."""
    rx, ry, rw, rh = rect
    x0, y0 = (rx - ox) / s, (ry - oy) / s
    x1, y1 = (rx + rw - ox) / s, (ry + rh - oy) / s
    h, w = frame_pm.shape[:2]
    pl, pt = max(0, int(np.ceil(-x0)) + 2), max(0, int(np.ceil(-y0)) + 2)
    pr, pb = max(0, int(np.ceil(x1 - w)) + 2), max(0, int(np.ceil(y1 - h)) + 2)
    src = frame_pm
    if pl or pt or pr or pb:
        src = np.pad(frame_pm, ((pt, pb), (pl, pr), (0, 0)))
    im = Image.fromarray(src, 'RGBa')
    im = im.resize(out, Image.LANCZOS, box=(x0 + pl, y0 + pt, x1 + pl, y1 + pt))
    return np.asarray(im)


def refine_edge(f, erode=1, feather=0.7):
    """Borda limpa: encolhe a transparência ~1 px (tira o fio verde/escuro que o chromakey deixa) e esfuma de leve."""
    im = Image.fromarray(np.ascontiguousarray(f[..., 3]), 'L')
    if erode:
        im = im.filter(ImageFilter.MinFilter(2 * erode + 1))
    if feather:
        im = im.filter(ImageFilter.GaussianBlur(feather))
    a = np.minimum(np.asarray(im), f[..., 3])
    return np.concatenate([f[..., :3], a[..., None]], axis=2)


def premultiply(f):
    a = f[..., 3:4].astype(np.uint16)
    rgb = (f[..., :3].astype(np.uint16) * a + 127) // 255
    return np.concatenate([rgb.astype(np.uint8), f[..., 3:4]], axis=2)


def encoders(path_base, ow, oh, fps, nframes):
    # um quadro-chave só (o 1º): com quadro-chave no meio, a qualidade "pisca" ali a cada volta do loop
    g = max(1, int(nframes))
    vf = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    tags = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    base = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh * 2}',
            '-framerate', f'{fps:g}', '-i', '-', '-vf', vf]
    tail = tags + ['-movflags', '+faststart', '-an']
    return {
        'av1': base + ['-c:v', 'libsvtav1', '-preset', '5', '-crf', '40', '-g', str(g),
                       '-svtav1-params', 'tune=0:scd=0'] + tail + [path_base + '.av1.mp4'],
        'avc': base + ['-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-profile:v', 'high', '-g', str(g),
                       '-keyint_min', str(g), '-sc_threshold', '0', '-tag:v', 'avc1'] + tail + [path_base + '.avc.mp4'],
    }


def stacked(fr):
    """Cor pré-multiplicada em cima, transparência (cinza) embaixo."""
    a = fr[..., 3:4]
    return np.ascontiguousarray(np.concatenate([fr[..., :3], np.repeat(a, 3, axis=2)], axis=0))


def short_hash(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()[:8]


def load_manifest():
    try:
        with open(MANIFEST) as f:
            return json.load(f)
    except FileNotFoundError:
        return {'v': 1, 'loops': {}}


def save_manifest(m):
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    m['loops'] = {k: m['loops'][k] for k in POSES if k in m['loops']}
    if 'dist' in m:
        m['dist'] = dict(sorted(m['dist'].items()))
    with open(MANIFEST, 'w') as f:
        json.dump(m, f, indent=1, ensure_ascii=False)
        f.write('\n')


def drop_files(entry, keep=None):
    """Apaga os arquivos de uma entrada antiga, menos os que a entrada nova usa (mesmo conteúdo = mesmo nome)."""
    used = {pl.get(k) for pl in (keep or {}).values() if isinstance(pl, dict) for k in ('av1', 'avc')}
    for pl in (entry or {}).values():
        if isinstance(pl, dict):
            for k in ('av1', 'avc'):
                p = os.path.join(ROOT, pl.get(k, ''))
                if pl.get(k) and pl.get(k) not in used and os.path.isfile(p):
                    os.remove(p)


def encode_place(name, pl, seq, fps):
    """Grava um recorte (AV1 + H.264, alfa empilhado) e devolve a entrada do manifesto."""
    oh, ow = seq[0].shape[:2]
    tmp = os.path.join(OUT, f'.tmp-{name}-{pl}')
    cmds = encoders(tmp, ow, oh, fps, len(seq))
    env = dict(os.environ, SVT_LOG='1')  # SVT-AV1: só avisos
    procs = {k: subprocess.Popen(c, stdin=subprocess.PIPE, env=env) for k, c in cmds.items()}
    for fr in seq:
        b = stacked(fr).tobytes()
        for p in procs.values():
            p.stdin.write(b)
    for p in procs.values():
        p.stdin.close()
        if p.wait():
            raise SystemExit(f'{name}/{pl}: falha no ffmpeg')
    e = {'w': ow, 'h': oh}
    for k in cmds:
        t = f'{tmp}.{k}.mp4'
        final = os.path.join(OUT, f'{name}-{pl}.{short_hash(t)}.{k}.mp4')
        os.replace(t, final)
        e[k] = os.path.relpath(final, ROOT)
        e[k + '_kb'] = round(os.path.getsize(final) / 1024)
    print(f'  {pl:4s} {ow}x{oh}: AV1 {e["av1_kb"]} KB, H.264 {e["avc_kb"]} KB')
    return e


def smooth_time(frames, fps, name, keep_fps=False):
    """Tira o tranco de 4 quadros (se houver) e passa para OUT_FPS por fluxo óptico."""
    w, tr = ST.rhythm(frames)
    fix = tr >= RHYTHM_MIN
    if keep_fps or (fps >= OUT_FPS and not fix):
        print(f'  ritmo: tranco {tr:.1f}× (sem correção), {fps:g} qps')
        return frames, fps
    out = ST.retime(frames, fps, OUT_FPS, w if fix else None)
    print(f'  ritmo: tranco {tr:.1f}×{" corrigido" if fix else ""}; {fps:g} → {OUT_FPS} qps por fluxo óptico')
    return out, OUT_FPS


def convert(src, name, blend_s, keep_fps=False):
    t0 = time.time()
    info = probe(src)
    fps = min(MAX_FPS, info['fps'] or 30)
    vf = f'fps={fps:g}'
    if not info['alpha']:
        first = read_frames(src, info, fps, vf + ',trim=end_frame=1,format=rgba')[0]
        key = detect_key(first)
        if not key:
            raise SystemExit(f'{name}: o vídeo não tem transparência nem fundo verde liso. '
                             'Refaça com fundo verde (use o --kit) ou exporte com transparência.')
        hexk = '0x%02X%02X%02X' % key
        vf += f',chromakey={hexk}:0.13:0.07,despill=type=green:mix=0.6:expand=0.1'
        print(f'  fundo verde {hexk} removido')
    vf += ',format=rgba'
    frames = read_frames(src, info, fps, vf)
    s, ox, oy = fit(frames, name)
    print(f'  {len(frames)} quadros {info["w"]}x{info["h"]} @ {fps:g} qps; escala {s:.3f} (busto com '
          f'{"boa" if 1 / s >= 0.9 * 1152 / 922 else "pouca"} resolução)')
    for i in range(len(frames)):  # borda limpa + pré-multiplica no lugar (libera o original)
        frames[i] = premultiply(refine_edge(frames[i]))
    # o 1º quadro do gerador costuma ser a imagem de entrada (mais nítida): sem ele, o loop não dá um "estalo"
    st = [np.abs(frames[i + 1][..., :3].astype(np.int16) - frames[i][..., :3]).mean() for i in range(min(12, len(frames) - 1))]
    if len(st) > 3 and st[0] > 2.5 * max(1e-3, float(np.median(st[1:]))):
        frames = frames[1:]
        print('  1º quadro (imagem de entrada) tirado')
    frames, fps = smooth_time(frames, fps, name, keep_fps)
    if blend_s > 0:
        frames, how = ST.close_loop(frames, fps, blend_s)
        print(f'  emenda: {how}')
    entry = {}
    os.makedirs(OUT, exist_ok=True)
    for pl, (rect, out) in PLACES.items():
        seq = [place(f, s, ox, oy, rect, out) for f in frames]
        entry[pl] = encode_place(name, pl, seq, fps)
    entry['fps'] = fps
    entry['dur'] = round(len(seq) / fps, 2)
    print(f'  ok em {time.time() - t0:.0f} s')
    return entry


def read_site_loop(path, w, h):
    """Quadros pré-multiplicados de um loop que já está no site (alfa empilhado, H.264 limitado BT.709)."""
    cmd = ['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, path), '-vf',
           'scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    st = np.frombuffer(raw, np.uint8).reshape(-1, 2 * h, w, 3)
    a = st[:, h:, :, :1]
    c = np.minimum(st[:, :h], a)  # cor pré-multiplicada nunca passa da transparência
    return [np.ascontiguousarray(np.concatenate([c[i], a[i]], axis=2)) for i in range(len(st))]


def redo(name, entry, seam_s=0.33):
    """Refaz um loop do site sem o vídeo original: emenda, tranco de 4 quadros, 30 qps, um quadro-chave só.
    Parte do H.264 (CRF 24), que tem mais detalhe que o AV1."""
    t0 = time.time()
    fps0 = entry.get('fps', 24)
    new = {}
    for pl in PLACES:
        e = entry[pl]
        fr = read_site_loop(e['avc'], e['w'], e['h'])
        before = np.abs(fr[0][..., :3].astype(np.int16) - fr[-1][..., :3]).mean()
        fr, how = ST.close_loop(fr, fps0, seam_s)                # amacia a emenda sem misturar tempos diferentes
        print(f'  {pl}: emenda {how}')
        fr, fps = smooth_time(fr + [fr[0]], fps0, name)          # + 1º quadro: o ciclo fecha por fluxo óptico
        new[pl] = encode_place(name, pl, fr, fps)
        print(f'  {pl}: emenda antes {before:.2f}')
    new['fps'] = fps
    new['dur'] = round(len(fr) / fps, 2)
    print(f'  ok em {time.time() - t0:.0f} s')
    return new


def first_frame(path, w, h):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, path), '-frames:v', '1', '-vf',
                          'scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         check=True, capture_output=True).stdout
    st = np.frombuffer(raw, np.uint8).reshape(2 * h, w, 3)
    return np.concatenate([st[:h], st[h:, :, :1]], axis=2)


def update_dist(m):
    """Distância de silhueta entre as poses (1º quadro do loop, ou a imagem parada da figura), para o site escolher
    trocas mais suaves e o tempo da transição. Gravada no manifesto ("dist": {"a>b": 0..1})."""
    ref = {}
    stills = sorted(f for f in glob.glob(os.path.join(ROOT, 'assets', 'p[0-9].*.webp')) if '-s.' not in f)
    for i, f in enumerate(stills[:8]):
        im = np.asarray(Image.open(f).convert('RGBA'))
        ref[POSES[i]] = np.pad(im, ((0, 0), (0, max(0, 732 - im.shape[1])), (0, 0)))
    for n, e in m['loops'].items():
        if 'full' in e:
            ref[n] = first_frame(e['full']['avc'], e['full']['w'], e['full']['h'])
    names = [n for n in POSES if n in ref]
    m['dist'] = {f'{a}>{b}' if a < b else f'{b}>{a}': round(ST.pose_distance(ref[a], ref[b]), 4)
                 for i, a in enumerate(names) for b in names[i + 1:]}


def make_kit(dest):
    """Imagens atuais das 8 poses em fundo verde 1080x1920, para animar num gerador de vídeo."""
    os.makedirs(dest, exist_ok=True)
    stills = sorted(f for f in glob.glob(os.path.join(ROOT, 'assets', 'p[0-9].*.webp')) if '-s.' not in f)
    k = KIT['k']
    for i, f in enumerate(stills[:8]):
        im = Image.open(f).convert('RGBA')
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        bg = Image.new('RGB', (KIT['W'], KIT['H']), KIT['green'])
        bg.paste(im, (KIT['x0'], KIT['y0']), im)
        out = os.path.join(dest, f'{POSES[i]}.png')
        bg.save(out)
        print('kit:', out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src', nargs='?')
    ap.add_argument('--only', default='')
    ap.add_argument('--blend', type=float, default=BLEND_S, help='segundos de emenda do loop (0 = sem)')
    ap.add_argument('--kit')
    ap.add_argument('--remove', default='')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--refazer', default='', help='refaz loops do site sem o vídeo original (ex.: idle,wave)')
    ap.add_argument('--manter-qps', action='store_true', help='não muda a taxa de quadros nem tira o tranco')
    a = ap.parse_args()
    m = load_manifest()
    if a.kit:
        return make_kit(a.kit)
    if a.list:
        for k, v in m['loops'].items():
            print(k, {p: f"{v[p]['av1_kb']}+{v[p]['avc_kb']} KB" for p in PLACES if p in v})
        return
    if a.refazer:
        for n in [x.strip() for x in a.refazer.split(',') if x.strip()]:
            if n not in m['loops']:
                raise SystemExit(f'{n}: não está no site')
            print(f'{n}: refazendo a partir do site')
            old = m['loops'][n]
            m['loops'][n] = redo(n, old)
            drop_files(old, m['loops'][n])
            save_manifest(m)
        update_dist(m)
        save_manifest(m)
        print('pronto; agora rode: python3 scripts/build_site.py scripts/base_index.html index.html')
        return
    if a.remove:
        for n in a.remove.split(','):
            drop_files(m['loops'].pop(n.strip(), None))
        update_dist(m)
        save_manifest(m)
        print('ok; agora rode o build_site.py')
        return
    if not a.src:
        ap.error('informe a pasta com os vídeos')
    only = {x.strip() for x in a.only.split(',') if x.strip()}
    items = []
    for p in sorted(glob.glob(os.path.join(a.src, '*'))):
        n = os.path.splitext(os.path.basename(p))[0].lower().replace('-', '_').replace(' ', '_')
        if n not in POSES:
            print(f'(ignorado: {os.path.basename(p)}; nomes válidos: {", ".join(POSES)})')
            continue
        if only and n not in only:
            continue
        items.append((n, p))
    if not items:
        raise SystemExit('nenhum vídeo com nome de pose encontrado')
    for n, p in items:
        print(f'{n}: {os.path.basename(p)}')
        entry = convert(p, n, a.blend, a.manter_qps)
        drop_files(m['loops'].get(n), entry)
        m['loops'][n] = entry
        save_manifest(m)
    update_dist(m)
    save_manifest(m)
    if 'idle' not in m['loops']:
        print('! falta a pose "idle" (parada): sem ela o site continua com as imagens paradas')
    print('pronto; agora rode: python3 scripts/build_site.py scripts/base_index.html index.html')


if __name__ == '__main__':
    main()
