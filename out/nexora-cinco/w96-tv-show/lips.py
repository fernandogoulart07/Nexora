"""Linha entre os lábios da Mandy em cada quadro dos loops (para a boca falar), com a pose point (cópia de ../common/lips.py).
Para cada pose e quadro: a curva onde a boca se abre, yl(x), e as pontas da boca, suavizadas no tempo.
- idle / listening (boca fechada): a linha mais escura entre os lábios;
- wave (sorriso com dentes): a borda de baixo dos dentes de cima, onde começa o lábio de baixo (claro em cima, escuro embaixo).
A curva sai de uma programação dinâmica (caminho com custo de luz + penalidade por salto), sem picos.
Uso: python3 lips.py PASTA_MANDY SAIDA.json   (PASTA_MANDY = quadros do mandy_extract.py; usa ../common/mouth.json)"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d, gaussian_filter
D = os.path.dirname(os.path.abspath(__file__)); M = json.load(open(os.path.join(D, '..', 'common', 'mouth.json'))); FR, OUTP = sys.argv[1], sys.argv[2]
HW = {'idle': 30, 'listening': 32, 'wave': 34, 'point': 28}
MODE = {'idle': 'dark', 'listening': 'dark', 'wave': 'edge', 'point': 'dark'}
WIN = {'idle': (-10, 10), 'listening': (-10, 10), 'wave': (0, 5), 'point': (-10, 10)}     # faixa de busca em relação ao centro


def lum(p, i):
    a = np.asarray(Image.open(os.path.join(FR, p, f'{i:03d}.png')).convert('RGB'), np.float32)
    return a @ [.299, .587, .114]


def dp(cost, lam):
    """caminho de menor custo, uma linha por coluna, salto máximo de 1 px entre colunas vizinhas"""
    H, Wd = cost.shape; acc = cost[:, 0].copy(); back = np.zeros((H, Wd), int)
    for x in range(1, Wd):
        cand = np.stack([np.r_[np.inf, acc[:-1]] + lam, acc, np.r_[acc[1:], np.inf] + lam])
        k = np.argmin(cand, 0); back[:, x] = k - 1 + np.arange(H); acc = cand[k, np.arange(H)] + cost[:, x]
    y = np.zeros(Wd, int); y[-1] = int(np.argmin(acc))
    for x in range(Wd - 1, 0, -1): y[x - 1] = back[y[x], x]
    return y


out = {}
for p in HW:
    hw = HW[p]; rows = []
    for i in range(133):
        mx, my = M[p][i]; L = gaussian_filter(lum(p, i), .8)
        reg = L[my - 12:my + 13, mx - hw:mx + hw + 1]
        if MODE[p] == 'dark':
            cost = reg / 255
            strength = lambda y, k: (reg[max(0, y - 4), k] + reg[min(24, y + 4), k]) / 2 - reg[y, k]
        else:
            gy = np.zeros_like(reg); gy[1:-1] = reg[2:] - reg[:-2]      # >0: escurece para cima; <0: claro em cima
            cost = (gy / 255) + .6                                      # borda de baixo dos dentes = gradiente negativo
            strength = lambda y, k: -gy[y, k]
        lo, hi = WIN[p]
        y = dp(cost[12 + lo:12 + hi + 1], .08) + 12 + lo
        c = uniform_filter1d(np.array([strength(int(y[k]), k) for k in range(len(y))], float), 5)
        k0 = hw; thr = .3 * c[hw - 8:hw + 9].max()
        if p == 'wave': rows.append(dict(a=hw - 22, b=hw + 22, rel=(y - 12).astype(float))); continue   # largura fixa dos dentes
        a = k0
        while a > 0 and c[a - 1] > thr: a -= 1
        b = k0
        while b < len(c) - 1 and c[b + 1] > thr: b += 1
        rows.append(dict(a=a, b=b, rel=(y - 12).astype(float)))
    a = uniform_filter1d(np.array([r['a'] for r in rows], float), 9, mode='wrap')
    b = uniform_filter1d(np.array([r['b'] for r in rows], float), 9, mode='wrap')
    def smooth(r):   # curva lisa: polinômio de grau 4 dentro da boca, suavização leve fora, emenda gradual
        y = gaussian_filter(r['rel'], 1.5, mode='nearest'); xs = np.arange(len(y)); a0, b0 = int(r['a']), int(r['b'])
        if b0 - a0 >= 10:
            P = np.polyval(np.polyfit(xs[a0:b0 + 1], y[a0:b0 + 1], 4), xs)
            wgt = np.clip(np.minimum(xs - a0 + 3, b0 + 3 - xs) / 6, 0, 1); y = y * (1 - wgt) + P * wgt
        return y
    rel = uniform_filter1d(np.array([smooth(r) for r in rows]), 5, axis=0, mode='wrap')
    out[p] = []
    for i in range(133):
        mx, my = M[p][i]
        out[p].append(dict(xa=mx - hw, x0=round(mx - hw + float(a[i]), 1), x1=round(mx - hw + float(b[i]), 1),
                           yl=[round(float(v) + my, 2) for v in rel[i]]))
    w = b - a; print(p, 'largura da boca', round(w.min(), 1), round(w.mean(), 1), round(w.max(), 1))
json.dump(out, open(OUTP, 'w'))
