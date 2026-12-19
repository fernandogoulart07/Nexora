"""Estúdio de animação da Mandy: ferramentas de movimento usadas pelo scripts/mandy_loops.py (Fase M).

Tudo trabalha com quadros RGBA com cor pré-multiplicada (uint8), então cor e transparência andam juntas.

- rhythm(): mede o "tranco" de 4 quadros que os geradores de vídeo (Grok) às vezes deixam: a cada 4 quadros um
  intervalo anda bem mais que os outros. Devolve o peso de cada intervalo (quanto tempo ele deve ocupar), para a
  velocidade na tela ficar constante. Mesma conta do out/nexora-cinco/w90-radio-fm/clips/ritmo.py, mas sobre o
  movimento medido por fluxo óptico no quadro sem fundo (motion), não sobre a diferença de imagem.
- Flow: interpolação por fluxo óptico (DIS, OpenCV) entre dois quadros; o fluxo é medido na imagem sobre fundo verde
  (o cabelo preto some sobre preto) e o mesmo deslocamento move cor e transparência.
- retime(): refaz o tempo do clipe com os pesos do rhythm() e muda a taxa de quadros (24 → 30 qps), criando os
  quadros intermediários por fluxo óptico, não por fusão (fusão deixa imagem dupla).
- pose_distance(): diferença de silhueta entre dois quadros (0 = iguais), usada para saber quais animações ligam.
"""
import numpy as np

try:
    import cv2
except ImportError:  # pip install opencv-python-headless
    cv2 = None

GREEN = np.array([0, 177, 64], np.float32)


def gray_on_green(pm):
    """Quadro pré-multiplicado sobre o verde do kit, em tons de cinza (para medir movimento)."""
    a = pm[..., 3:4].astype(np.float32) / 255
    c = pm[..., :3].astype(np.float32) + (1 - a) * GREEN
    return (c @ np.array([.299, .587, .114], np.float32)).clip(0, 255).astype(np.uint8)


def motion(frames, scale=0.5):
    """Movimento do corpo em cada intervalo: média do fluxo óptico (px) onde algo se mexe. Medido no quadro sem
    fundo: a diferença de imagem do vídeo original pega o ruído de compressão do fundo verde, que segue o padrão de
    quadros do codificador e parece tranco sem ser (achado de 19/12/2026)."""
    if cv2 is None:
        raise SystemExit('falta o OpenCV: pip install opencv-python-headless')
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    g = [cv2.resize(gray_on_green(f), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) for f in frames]
    out = []
    for i in range(len(g) - 1):
        fl = dis.calc(g[i], g[i + 1], None)
        m = np.hypot(fl[..., 0], fl[..., 1])
        sel = m > .15
        out.append(float(m[sel].mean()) / scale if sel.sum() > 50 else 0.0)
    return np.array(out)


def rhythm(frames, sigma=10.0, forca=1.0):
    """Pesos por intervalo (len = quadros - 1) que tiram o tranco de 4 quadros, pelo movimento real do corpo
    (motion). Também devolve a força do tranco (band_peak: ~1 = nenhum; a partir de ~4 se vê)."""
    d = motion(frames)
    n = len(d)
    k9 = np.array([.5, 1, 1, 1, 1, 1, 1, 1, .5]) / 8          # média exata de 2 ciclos de 4
    loc = np.convolve(np.pad(d, 4, mode='edge'), k9, 'valid')
    r = d / np.maximum(loc, 1e-3)
    idx = np.arange(n)
    T = np.ones((n, 4))
    live = loc > .25 * max(float(np.median(loc)), 1e-3)        # parte quase parada não conta
    for i in range(n):
        wgt = np.exp(-.5 * ((idx - i) / sigma) ** 2) * live
        for k in range(4):
            m = (idx % 4) == k
            s = wgt[m].sum()
            if s > 1e-3:
                T[i, k] = (wgt[m] * r[m]).sum() / s
    T /= T.mean(axis=1, keepdims=True)
    w = np.clip(T[idx, idx % 4] ** forca, .55, 1.8)
    w *= n / w.sum()                                           # mesma duração total
    return w, band_peak(d)


def band_peak(d):
    """Força do tranco: pico do espectro do movimento entre 2 e 5 quadros de período, em vezes a média.
    O padrão muda de fase no meio do clipe, então uma média por fase esconde; o espectro não.
    Pelo fluxo óptico (motion), em 19/12/2026: wave antigo 14×, present 4,6×, point antigo 4,1× (tranco visível);
    count 1,8×, invite 0,8×, finger_up 0,7×, idle 0,6×, thinking 0,2×."""
    d = np.asarray(d, float)
    loc = np.convolve(np.pad(d, 10, mode='edge'), np.ones(21) / 21, 'valid')
    r = d / np.maximum(loc, 1e-3) - 1
    r = r[loc > np.percentile(loc, 30)]
    if len(r) < 24:
        return 0.0
    r = r - r.mean()
    P = np.abs(np.fft.rfft(r)) ** 2
    fq = np.fft.rfftfreq(len(r))
    sel = (fq >= .2) & (fq <= .5)
    return float(P[sel].max() / max(P[1:].mean(), 1e-9))


class Flow:
    """Fluxo óptico entre quadros vizinhos, com cache (cada intervalo é usado por mais de um quadro de saída)."""

    def __init__(self, frames, scale=1.0):
        if cv2 is None:
            raise SystemExit('falta o OpenCV: pip install opencv-python-headless')
        self.f, self.s, self.cache = frames, scale, {}
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        # mais fino que o MEDIUM (o OpenCV 5 não tem o preset FINE): resolução cheia, mais iterações
        self.dis.setFinestScale(0)
        self.dis.setPatchSize(8)
        self.dis.setPatchStride(3)
        self.dis.setGradientDescentIterations(25)
        self.dis.setVariationalRefinementIterations(10)
        self.dis.setUseSpatialPropagation(True)
        self.g = {}
        h, w = frames[0].shape[:2]
        self.gx, self.gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))

    def _gray(self, i):
        if i not in self.g:
            g = gray_on_green(self.f[i])
            if self.s != 1:
                g = cv2.resize(g, None, fx=self.s, fy=self.s, interpolation=cv2.INTER_AREA)
            self.g[i] = g
        return self.g[i]

    def flow(self, i, j):
        k = (i, j)
        if k not in self.cache:
            fl = self.dis.calc(self._gray(i), self._gray(j), None)
            if self.s != 1:
                h, w = self.f[i].shape[:2]
                fl = cv2.resize(fl, (w, h), interpolation=cv2.INTER_LINEAR) / self.s
            self.cache[k] = fl
            if len(self.cache) > 8:
                self.cache.pop(next(iter(self.cache)))
        return self.cache[k]

    def between(self, i, j, t):
        """Quadro entre i (t=0) e j (t=1)."""
        if t <= 1e-3:
            return self.f[i]
        if t >= 1 - 1e-3:
            return self.f[j]
        gx, gy = self.gx, self.gy
        fij, fji = self.flow(i, j), self.flow(j, i)
        a = cv2.remap(self.f[i], gx - t * fij[..., 0], gy - t * fij[..., 1], cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        b = cv2.remap(self.f[j], gx - (1 - t) * fji[..., 0], gy - (1 - t) * fji[..., 1], cv2.INTER_LINEAR,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        a, b = a.astype(np.float32), b.astype(np.float32)
        mix = a * (1 - t) + b * t
        # onde os dois lados discordam (mão rápida, parte que aparece/some), a mistura daria imagem dupla:
        # ali fica só o quadro mais perto no tempo
        dif = np.abs(a - b).max(axis=2)
        dif = cv2.GaussianBlur(dif, (0, 0), 2.0)
        m = np.clip((dif - 14) / 22, 0, 1)[..., None]
        near = a if t < .5 else b
        return (mix * (1 - m) + near * m + .5).astype(np.uint8)


def retime(frames, src_fps, out_fps, weights=None):
    """Clipe refeito em out_fps, com o tempo de cada intervalo ajustado pelos pesos (velocidade constante).
    Usa os quadros 0..N-1; o último quadro da saída fica antes do quadro N-1 (o loop emenda depois)."""
    n = len(frames) - 1
    w = np.ones(n) if weights is None else np.asarray(weights, float)
    cum = np.concatenate([[0], np.cumsum(w)])
    cum *= n / cum[-1]
    dur = n / src_fps
    m = int(round(dur * out_fps))
    fl = Flow(frames)
    out = []
    for j in range(m):
        u = j / out_fps * src_fps                              # tempo igualado, em quadros de origem
        x = float(np.interp(u, cum, np.arange(n + 1)))
        i = min(int(np.floor(x)), n - 1)
        out.append(fl.between(i, i + 1, x - i))
    return out


def pose_distance(a, b, size=(92, 138)):
    """Diferença de silhueta (XOR / união) entre dois quadros RGBA; 0 = mesma pose."""
    from PIL import Image
    A = np.asarray(Image.fromarray(np.ascontiguousarray(a[..., 3])).resize(size, Image.BILINEAR)) > 127
    B = np.asarray(Image.fromarray(np.ascontiguousarray(b[..., 3])).resize(size, Image.BILINEAR)) > 127
    return float((A ^ B).sum() / max(1, (A | B).sum()))


def _close(a, b):
    """Diferença de cor média dentro da silhueta (0-255) e de silhueta entre dois quadros."""
    m = (a[..., 3] > 16) | (b[..., 3] > 16)
    if not m.any():
        return 0.0, 0.0
    c = float(np.abs(a.astype(np.int16) - b.astype(np.int16))[m].mean())
    return c, pose_distance(a, b)


def close_loop(frames, fps, max_s=0.5, col_max=9.0, sil_max=0.03):
    """Fecha o ciclo sem fusão de tempos diferentes: o fim do clipe (quase parado e quase igual ao começo) converge
    para o 1º quadro. Se o fim não estiver perto do começo, cria uma ponte por fluxo óptico do último ao 1º quadro.
    (A fusão antiga misturava o começo do gesto com o fim e deixava uma "mão fantasma".)"""
    f0, n = frames[0], len(frames)
    step = [_close(frames[i], frames[i + 1])[0] for i in range(0, n - 1, max(1, n // 24))]
    seam = _close(frames[-1], f0)[0]
    if seam <= 1.5 * float(np.median(step)):                     # o ciclo já é contínuo: nada a fazer
        return list(frames), f'contínua (salto {seam:.1f} ≈ passo {np.median(step):.1f})'
    kmax = max(2, int(round(max_s * fps)))
    k = 0
    for j in range(min(kmax, n // 3)):
        c, s = _close(frames[n - 1 - j], f0)
        if c > col_max or s > sil_max:
            break
        k = j + 1
    if k >= 2:
        out = list(frames)
        for j in range(k):
            i = n - k + j
            t = (j + 1) / (k + 1)
            t = t * t * (3 - 2 * t)                              # entra e sai devagar
            out[i] = (out[i].astype(np.float32) * (1 - t) + f0.astype(np.float32) * t + .5).astype(np.uint8)
        return out, f'fim converge em {k} quadros'
    m = max(3, int(round(.2 * fps)))                             # ponte de 0,2 s
    fl = Flow([frames[-1], f0])
    return list(frames) + [fl.between(0, 1, (j + 1) / (m + 1)) for j in range(m)], f'ponte de {m} quadros'
