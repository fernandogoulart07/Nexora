"""The Weight of a Wallet · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
# caso didático simulado: notas das wallets ligadas a cada token (valores de demonstração)
FX = dict(A=[96, 91, 83], B=[78, 72, 66, 62, 60], weight=35)
FX['qA'] = round(sum(sorted(FX['A'])[-3:]) / 3, 1)
FX['qB'] = round(sum(sorted(FX['B'])[-3:]) / 3, 1)
assert (FX['qA'], FX['qB']) == (90.0, 72.0), FX
CUES = [
    (1, 'Three', 'here.', 'Three wallet links here.'),
    (1, 'Five', 'there.', 'Five over there.'),
    (1, 'Which', 'quality?', 'Which group has higher wallet quality?'),
    (2, "I'll", 'connections.', "I'll open both groups in NEXORA and inspect\nthe scores behind their connections."),
    (3, 'This', 'token.', 'This component averages the three highest\nwallet scores linked to each token.'),
    (4, 'Ninety-six,', 'ninety.', '96, 91, and 83 average 90.'),
    (4, 'The', 'seventy-two.', 'The second group averages 72.'),
    (5, 'Wallet', 'weight.', 'Wallet quality has a 35% weight.'),
    (5, 'The', 'factors.', 'The token score also uses other factors.'),
    (6, 'Open', 'token.', 'Open the token.'),
    (6, 'See', 'score.', 'See which wallets shaped\nthat part of the score.'),
]
cues = tlib.build_cues(V['words'], CUES)
E = dict(
    # 1 · em quadro: Mandy atrás da bancada, régua em primeiro plano, discos entram em foco
    focusL=(0.35, 1.6), focusR=(1.5, 2.9), lnk3=w(1, 'links'), lnk5=w(1, 'Five'), q=w(1, 'Which'), info=w(1, 'quality?') + .55,
    v1end=w(1, 'quality?', end=True),
    # 2 · mão no controle, bancada desliza, fichas Token A e Token B, notas reveladas, painel abre (bolhas)
    hand=(6.0, 6.35), tap2=6.55, slide=(6.85, 8.3), cards=(7.4, 8.4), cnt2=(8.3, 8.9), discs2=(w(2, 'groups'), w(2, 'Nexora') + .4),
    notes=(w(2, 'scores'), w(2, 'connections.', end=True) + .3), panel2=(12.1, 13.1), bub2=(12.3, 13.4),
    # 3 · em quadro, três-quartos: projeção baixa ao lado; "three" seleciona três discos em cada ficha
    m3in=(13.85, 14.6), proj3=(14.2, 15.2), sel3=w(3, 'three'), selB3=w(3, 'three') + .42, v3end=w(3, 'token.', end=True),
    rack3=(20.55, 22.4), m3out=(21.0, 22.2),
    # 4 · a conta: as três notas vão para a linha de cálculo na ordem falada
    calc=(22.9, 23.5), nA=[w(4, 'Ninety-six,'), w(4, 'ninety-one,'), w(4, 'eighty-three')], avgA=w(4, 'ninety', 2),
    nB=[w(4, 'second') + .05 * 0, w(4, 'second') + .28, w(4, 'second') + .56], avgB=w(4, 'seventy-two.'), hold=(30.3, 34.0),
    # 5 · de volta ao score: contas recolhem para o cartão de qualidade; peso de 35%; outros fatores
    fold=(34.0, 35.2), weight=w(5, 'thirty-five'), wlab=(w(5, 'Wallet'), w(5, 'weight.', end=True)), other=w(5, 'other'),
    read5=(40.6, 43.6), out5=(43.5, 44.0),
    # 6 · em quadro: toca no disco mais próximo, volta a olhar para a lente; reflexo vira a linha do logo
    m6in=(44.0, 44.5), tap6=w(6, 'Open') + .18, open6=(w(6, 'token.'), w(6, 'token.') + .7), cut6=w(6, 'See') - .32,
    wal6=(w(6, 'wallets'), w(6, 'shaped') + .4), v6end=w(6, 'score.', end=True), reveal6=(w(6, 'score.', end=True) + .35, w(6, 'score.', end=True) + 1.5),
    refl=(51.2, 52.5), lockup=(52.45, 53.1),
)
SFX = [dict(t=E['focusL'][0] + .5, k='group', n=3, pan=-.45), dict(t=E['focusR'][0] + .5, k='group', n=5, pan=.45),
       dict(t=E['lnk3'], k='tag', pan=-.4), dict(t=E['lnk5'], k='tag', pan=.4), dict(t=E['info'], k='info'),
       dict(t=E['tap2'], k='tap'), dict(t=E['cards'][0] + .25, k='plate', pan=-.3), dict(t=E['cards'][0] + .45, k='plate', pan=.3),
       dict(t=E['notes'][0], k='notes'), dict(t=E['panel2'][0], k='panel'),
       dict(t=E['sel3'], k='group', n=3, pan=-.1, sel=1), dict(t=E['selB3'], k='group', n=3, pan=.35, sel=1)]
SFX += [dict(t=x, k='num', i=i, g='A') for i, x in enumerate(E['nA'])] + [dict(t=E['avgA'] + .2, k='snap', g='A')]
SFX += [dict(t=x, k='num', i=i, g='B') for i, x in enumerate(E['nB'])] + [dict(t=E['avgB'] + .25, k='snap', g='B')]
SFX += [dict(t=E['fold'][0] + .1, k='fold'), dict(t=E['weight'], k='weight'), dict(t=E['other'], k='other'),
        dict(t=E['tap6'], k='tap'), dict(t=E['open6'][0] + .1, k='open'), dict(t=E['wal6'][0], k='group', n=3, pan=.25, sel=1),
        dict(t=E['refl'][0], k='refl'), dict(t=E['lockup'][0], k='lockup')]
SFX.sort(key=lambda d: d['t'])
WHOOSH = [(6.8, 1.3, 500, 2000, .012), (13.75, .9, 1800, 700, .010), (22.6, 1.0, 700, 1900, .010), (33.9, .9, 1600, 600, .010),
          (43.8, .9, 600, 1800, .010)]
tlib.save(D, S, V, cues, E, SFX, extra=dict(whoosh=WHOOSH, fx=FX))
