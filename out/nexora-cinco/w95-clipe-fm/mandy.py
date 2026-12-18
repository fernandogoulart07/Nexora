"""NEXORA FM · videoclipe 1:1 · camada da Mandy.
As danças são os loops do site (assets/fm/*.avc.mp4: cor em cima, transparência embaixo, 576×720, 30 qps, já sem fundo e com
a cor igualada). Cada dança do tl.json toca com a velocidade casada com o BPM da estação; o quadro de cada instante (60 qps)
sai por fluxo óptico (DIS do OpenCV) entre os dois quadros vizinhos do loop, deformando cor e transparência juntos
(nada de fusão simples, que deixa imagem dupla). A mesma dança em compassos seguidos continua de onde parou.
Saída: PASTA/NNNNN.webp (RGBA, ampliada SCALE vezes com Lanczos e um leve realce).
Uso: python3 mandy.py PASTA [--test LOOP]   (--test grava PASTA/test_LOOP.png com quadros reais e do meio lado a lado)"""
import json, os, sys, subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(D, '..', '..', '..'))
SCALE = 1.55
W0, H0 = 576, 720
W1, H1 = round(W0 * SCALE), round(H0 * SCALE)
LOOPS = json.load(open(os.path.join(ROOT, 'data', 'fm_loops.json')))['loops']
_cache, _flow = {}, {}


def frames(loop):
    if loop not in _cache:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, LOOPS[loop]['avc']), '-f', 'rawvideo',
                              '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        v = np.frombuffer(raw, np.uint8).reshape(-1, H0 * 2, W0, 3)
        a = v[:, H0:, :, :].astype(np.float32).mean(3, keepdims=True) / 255
        a = np.clip((a - .02) / .96, 0, 1)
        c = v[:, :H0].astype(np.float32) / 255
        _cache.clear(); _flow.clear()                         # um loop por vez na memória (em 8 bits)
        _cache[loop] = (np.concatenate([c * a, a], 3) * 255 + .5).astype(np.uint8)   # pré-multiplicado
    return _cache[loop]


def fr(loop, i):
    F = frames(loop); return F[i % len(F)].astype(np.float32) / 255


def gray(p):
    g = p[..., :3] + (1 - p[..., 3:]) * .5                     # sobre cinza: cabelo escuro e moletom azul aparecem na borda
    return np.clip(cv2.cvtColor(g, cv2.COLOR_RGB2GRAY) * 255, 0, 255).astype(np.uint8)


DIS = None
def flows(loop, i):
    key = (loop, i)
    if key not in _flow:
        global DIS
        if DIS is None:
            DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
            DIS.setFinestScale(0); DIS.setGradientDescentIterations(25)
        a, b = gray(fr(loop, i)), gray(fr(loop, i + 1))
        if len(_flow) > 12: _flow.pop(next(iter(_flow)))
        _flow[key] = (DIS.calc(a, b, None), DIS.calc(b, a, None))
    return _flow[key]


GX, GY = np.meshgrid(np.arange(W0, dtype=np.float32), np.arange(H0, dtype=np.float32))
def warp(img, fl):
    return cv2.remap(img, GX + fl[..., 0], GY + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def at(loop, p):
    """quadro (pré-multiplicado, 576×720) na posição p (quadros, fracionária) do loop"""
    n = len(frames(loop)); i = int(np.floor(p)); t = p - i; i %= n
    if t < .04: return fr(loop, i)
    if t > .96: return fr(loop, i + 1)
    f01, f10 = flows(loop, i)
    ft0 = -(1 - t) * t * f01 + t * t * f10                     # aproximação do Super SloMo
    ft1 = (1 - t) ** 2 * f01 - t * (1 - t) * f10
    return (1 - t) * warp(fr(loop, i), ft0) + t * warp(fr(loop, i + 1), ft1)


def finish(p):
    big = cv2.resize(p, (W1, H1), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.1)
    big = np.clip(big + .35 * (big - blur), 0, None)
    a = np.clip(big[..., 3:], 0, 1); c = np.where(a > 1e-3, big[..., :3] / np.maximum(a, 1e-3), 0)
    return (np.concatenate([np.clip(c, 0, 1), a], 2) * 255 + .5).astype(np.uint8)


def schedule(tl):
    """lista (t0, t1, loop, speed, fase inicial) cobrindo o vídeo inteiro"""
    ds = [dict(d) for s in tl['segs'] for d in s['dances']]
    ds[0]['t0'] = 0.0; ds[-1]['t1'] = tl['duration'] + 1
    out = []; prev = None
    for d in ds:
        ph = 0.0
        if prev and prev['loop'] == d['loop']:
            ph = prev['ph'] + (prev['t1'] - prev['t0']) * 30 * prev['speed']
        d['ph'] = ph; out.append(d); prev = d
    return out


def job(args):
    out, items = args
    for f, loop, p in items:
        if os.path.exists(os.path.join(out, f'{f:05d}.webp')): continue      # retoma de onde parou
        Image.fromarray(finish(at(loop, p)), 'RGBA').save(os.path.join(out, f'{f:05d}.webp'), quality=94, method=3, alpha_quality=100)
    return len(items)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if '--test' in sys.argv:
        loop = sys.argv[sys.argv.index('--test') + 1]; F = frames(loop); tiles = []
        for i in (8, 9, 20, 21):
            row = [fr(loop, i), at(loop, i + .25), at(loop, i + .5), at(loop, i + .75), fr(loop, i + 1)]
            tiles.append(np.concatenate([np.clip(r[..., :3] + (1 - r[..., 3:]) * np.array([.18, .05, .25]), 0, 1) for r in row], 1))
        Image.fromarray((np.concatenate(tiles, 0) * 255).astype(np.uint8)).save(os.path.join(out, f'test_{loop}.png'))
        print('ok', len(F), 'quadros'); return
    tl = json.load(open(os.path.join(D, 'tl.json'))); FPS = tl['fps']; NF = tl['frames']
    sch = schedule(tl); items = []
    for f in range(NF):
        t = f / FPS; d = next(x for x in sch if x['t0'] <= t < x['t1'])
        items.append((f, d['loop'], d['ph'] + (t - d['t0']) * 30 * d['speed']))
    by = {}
    for it in items: by.setdefault(it[1], []).append(it)          # cada processo fica com um loop (aproveita o cache do fluxo)
    chunks = []
    for loop, its in by.items():
        for k in range(0, len(its), 160): chunks.append((out, its[k:k + 160]))
    done = 0
    with ProcessPoolExecutor(3) as ex:
        for n in ex.map(job, chunks):
            done += n; print(f'\r{done}/{NF}', end='', flush=True)
    print(); json.dump(dict(scale=SCALE, w=W1, h=H1, frames=NF), open(os.path.join(out, 'info.json'), 'w'))


if __name__ == '__main__':
    main()
