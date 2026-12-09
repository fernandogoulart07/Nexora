"""Minutes After Launch · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
# caso simulado: horários em UTC, conversão para tempo desde a abertura e distância entre as entradas
def secs(hms): h, m, s = map(int, hms.split(':')); return h * 3600 + m * 60 + s
def mmss(x): return f'{x // 60:02d}:{x % 60:02d}'
OPEN, A, B = '14:00:00', '14:02:14', '14:17:40'
oA, oB = secs(A) - secs(OPEN), secs(B) - secs(OPEN)
FX = dict(open=OPEN, A=A, B=B, oA=oA, oB=oB, offA='+' + mmss(oA), offB='+' + mmss(oB), gap=mmss(oB - oA), axis=20)
assert FX['offA'] == '+02:14' and FX['offB'] == '+17:40' and FX['gap'] == '15:26' and oB < 20 * 60
CUES = [
    (1, 'How', 'enter?', 'How soon after launch\ndid each wallet enter?'),
    (2, 'Start', 'open.', 'Start at pool open.'),
    (2, 'Then', 'wallet.', 'Then select the first observed swap\nfor each wallet.'),
    (3, 'Set', 'point.', 'Set the same starting point.'),
    (3, 'Now', 'open.', 'Now we can measure both entries\nin minutes after open.'),
    (4, 'Wallet', 'opened.', 'Wallet A appears 2 minutes and 14 seconds\nafter the pool opened.'),
    (5, 'Wallet', 'seconds.', 'Wallet B entered at\n17 minutes and 40 seconds.'),
    (5, 'The', 'seconds.', 'The gap is 15 minutes\nand 26 seconds.'),
    (6, 'Open', 'happened.', 'Open the timeline to see\nwhen the activity happened.'),
]
cues = tlib.build_cues(V['words'], CUES)
E = dict(
    # 1 · em quadro: a pergunta; depois a câmera desce do rosto para o marcador, que para no zero
    v1end=w(1, 'enter', end=True), tilt=(w(1, 'enter', end=True) + .05, 5.95), drag1=(4.75, 5.55), open1=5.35,
    # 2 · abrir o registro: zero da pool; seleção das primeiras trocas de cada wallet; mesmo TOKEN A
    crop2=(6.0, 8.3), zero2=w(2, 'pool') - .05, sheet2=(w(2, 'Then') - .1, w(2, 'select') + .3), sel2=(w(2, 'select'), w(2, 'swap', end=True)),
    rowA=w(2, 'swap') - .1, rowB=w(2, 'each') - .05, same2=(w(2, 'wallet', end=True) - .45, w(2, 'wallet', end=True) + .25),
    flip=(13.25, 14.35),
    # 3 · em quadro: o mesmo ponto de partida; UTC → tempo desde a abertura (câmera parada)
    m3=(13.9, 14.6), ctl3=(w(3, 'same') - .1, w(3, 'point', end=True)), zero3=w(3, 'starting'),
    sw3=w(3, 'Now') - .05, rel3=(w(3, 'measure'), w(3, 'entries', end=True)), axis3=(w(3, 'minutes') - .1, w(3, 'open', end=True) - .3),
    out3=(22.55, 23.05),
    # 4 · primeiro marcador: zoom nos três primeiros minutos; Wallet A em +02:14 e o caminho até o registro
    zoom4=(23.05, 24.45), selA=w(4, 'Wallet') + .1, offA=w(4, 'two') + .05, path4=(w(4, 'after'), w(4, 'opened', end=True) - .2),
    # 5 · recuperar a escala: vista de 20 minutos, Wallet B, seta dupla e a distância
    unzoom5=(32.0, 33.4), selB=w(5, 'seventeen') - .05, offB=w(5, 'forty'), arrow5=(w(5, 'gap'), w(5, 'gap') + .9), gap5=w(5, 'fifteen') + .05,
    out5=(42.5, 43.05),
    # 6 · em quadro: o cursor volta ao repouso; a linha do tempo sai da direita para a esquerda; logo no zero, fundo azul
    m6=(42.9, 43.6), v6end=w(6, 'happened', end=True), strip6=(w(6, 'happened', end=True) + .1, w(6, 'happened', end=True) + 1.3),
    rest6=(47.35, 48.25), wipe6=(48.45, 49.75), blue6=(49.3, 50.3), lockup=(49.7, 50.4),
)
SFX = [dict(t=.2, k='room'), dict(t=E['tilt'][0], k='tilt'), dict(t=E['drag1'][0], k='drag'), dict(t=E['drag1'][1], k='stop'), dict(t=E['open1'], k='label'),
       dict(t=E['zero2'], k='zero'), dict(t=E['sheet2'][0], k='sheet'), dict(t=E['sel2'][0], k='drag'), dict(t=E['rowA'], k='row', g='A'),
       dict(t=E['rowB'], k='row', g='B'), dict(t=E['same2'][0], k='bracket'), dict(t=E['flip'][0], k='flip'),
       dict(t=E['ctl3'][0], k='label'), dict(t=E['sw3'], k='switch'), dict(t=E['axis3'][0], k='axis'), dict(t=E['out3'][0], k='move'),
       dict(t=E['zoom4'][0], k='zoom'), dict(t=E['selA'], k='mark', g='A'), dict(t=E['offA'], k='tc', g='A'), dict(t=E['path4'][0], k='path'),
       dict(t=E['unzoom5'][0], k='unzoom'), dict(t=E['selB'], k='mark', g='B'), dict(t=E['offB'], k='tc', g='B'), dict(t=E['arrow5'][0], k='arrow'),
       dict(t=E['gap5'], k='gap'), dict(t=E['out5'][0], k='move'), dict(t=E['rest6'][0], k='drag'), dict(t=E['rest6'][1], k='stop'),
       dict(t=E['wipe6'][0], k='wipe'), dict(t=E['lockup'][0], k='lockup')]
SFX.sort(key=lambda d: d['t'])
tlib.save(D, S, V, cues, E, SFX, extra=dict(fx=FX))
