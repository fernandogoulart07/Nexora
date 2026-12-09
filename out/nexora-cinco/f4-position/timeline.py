"""Inside a Position · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
# composição simulada: quatro posições rastreadas de Wallet A (o denominador é só o recorte rastreado)
POS = [('A', 240), ('B', 120), ('C', 90), ('D', 50)]
TOTAL = sum(v for _, v in POS)
PCT = [round(100 * v / TOTAL) for _, v in POS]
assert TOTAL == 500 and PCT == [48, 24, 18, 10] and sum(PCT) == 100
assert all(100 * v % TOTAL == 0 for _, v in POS)        # frações exatas, sem arredondamento
FX = dict(pos=[dict(k=k, v=v, p=p) for (k, v), p in zip(POS, PCT)], total=TOTAL, eq='240 / 500 = 48%')
CUES = [
    (1, 'This', 'dollars.', 'This position is worth $240.'),
    (1, 'How', 'that?', 'How much of the tracked wallet is that?'),
    (2, 'Open', 'A.', 'Open Asset A, then follow\nthe holding link to Wallet A.'),
    (3, 'The', 'dollars.', 'The four positions shown here\nadd up to $500.'),
    (4, 'The', 'value.', 'The first position makes up 48%\nof that tracked value.'),
    (5, 'Select', 'view.', 'Select the coral slice to open the position\nthat contributes most to this view.'),
    (6, 'Open', 'portfolio.', 'Open a wallet to see how each\nposition fits into the portfolio.'),
]
cues = tlib.build_cues(V['words'], CUES)
v1end, v3end, v6end = tlib.Words.last(w, 1), tlib.Words.last(w, 3), tlib.Words.last(w, 6)
E = dict(
    # 1 · em quadro: a peça coral nas mãos; o gesto termina sobre a mesa, ao lado de $240; só então a câmera se aproxima
    place1=(w(1, 'dollars', end=True) + .08, w(1, 'dollars', end=True) + .78), v1end=v1end, tilt=(v1end + .12, 8.2),
    # 2 · mapa de discos: abrir Asset A, o cartão dobra e revela o vínculo; Wallet A no centro; origem vira miniatura
    selA2=w(2, 'Asset') - .05, card2=(w(2, 'Asset') + .05, w(2, 'A', 1, end=True)), fold2=(w(2, 'holding') - .15, w(2, 'link', end=True) + .1),
    link2=(w(2, 'link') - .1, w(2, 'Wallet') + .1), selW2=w(2, 'Wallet') + .05, center2=(w(2, 'A', 2, end=True) - .3, 13.2),
    roll2=(13.2, 14.5), ficha2=(13.7, 15.0),
    # 3 · em quadro, três-quartos: três peças entram e abrem espaço; a soma chega a $500 TRACKED
    m3=(14.05, 14.75), rowA3=14.9, pc3=[w(3, 'four') - .05, w(3, 'positions') + .05, w(3, 'shown') - .05],
    sum3=(w(3, 'add') - .05, w(3, 'hundred', end=True)), v3end=v3end,
    # 4 · distribuição: os retângulos se encaixam na barra de 100%; 48% e a conta 240 / 500 = 48% (2 s no denominador)
    shot4=(24.0, 25.0), fit4=[25.05, 25.45, 25.85, 26.25], pctA=w(4, 'forty-eight') - .02,
    pcts=[w(4, 'percent') + .25, w(4, 'percent') + .5, w(4, 'percent') + .75], eq4=w(4, 'tracked') - .1,
    den4=(w(4, 'value') - .1, w(4, 'value') + 2.6),
    # 5 · voltar ao ativo: selecionar a fatia coral, abrir ASSET A ($240 HELD · 48%), fechar pelo mesmo caminho e voltar ao mapa
    cur5=(w(5, 'Select') - .25, w(5, 'coral') + .05), sel5=w(5, 'coral') + .05, open5=(w(5, 'open') - .05, w(5, 'position') + .2),
    close5=(42.0, 43.0), map5=(43.0, 44.6),
    # 6 · em quadro, de frente: as quatro peças se alinham ao fundo e perdem o foco; marca NEXORA em creme e índigo
    m6=(44.6, 45.6), line6=[45.6, 45.95, 46.3, 46.65], blur6=(47.2, 48.8), v6end=v6end,
    sheet6=(53.0, 53.9), lockup=(53.9, 54.6),
)
SFX = [dict(t=.15, k='room'), dict(t=E['place1'][1] - .05, k='place'), dict(t=E['tilt'][0], k='tilt'),
       dict(t=E['selA2'], k='select'), dict(t=E['card2'][0], k='card'), dict(t=E['fold2'][0], k='fold'), dict(t=E['link2'][0], k='link'),
       dict(t=E['selW2'], k='select'), dict(t=E['center2'][0], k='slide'), dict(t=E['roll2'][0], k='roll'), dict(t=E['ficha2'][0], k='unfold'),
       dict(t=E['rowA3'], k='row', i=0)]
SFX += [dict(t=x, k='piece', i=i + 1) for i, x in enumerate(E['pc3'])]
SFX += [dict(t=x + .12, k='row', i=i + 1) for i, x in enumerate(E['pc3'])]
SFX += [dict(t=E['sum3'][0], k='sum'), dict(t=E['sum3'][1], k='total'), dict(t=E['shot4'][0], k='shift')]
SFX += [dict(t=x, k='fit', i=i) for i, x in enumerate(E['fit4'])]
SFX += [dict(t=E['pctA'], k='pct', i=0)] + [dict(t=x, k='pct', i=i + 1) for i, x in enumerate(E['pcts'])]
SFX += [dict(t=E['eq4'], k='eq'), dict(t=E['cur5'][0], k='cursor'), dict(t=E['sel5'], k='click'), dict(t=E['open5'][0], k='unfold'),
        dict(t=E['close5'][0], k='paper'), dict(t=E['map5'][0], k='slide'), dict(t=E['m6'][0], k='shift')]
SFX += [dict(t=x, k='line', i=i) for i, x in enumerate(E['line6'])]
SFX += [dict(t=E['sheet6'][0], k='sheet'), dict(t=E['lockup'][0], k='lockup')]
SFX.sort(key=lambda d: d['t'])
tlib.save(D, S, V, cues, E, SFX, extra=dict(fx=FX))
