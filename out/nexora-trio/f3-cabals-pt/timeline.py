"""Cabals (PT-BR) · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
FX = json.load(open(os.path.join(D, 'fixture.json')))
CUES = [
    (1, 'Seis', 'simulados.', 'Seis carteiras entraram cedo\nem três lançamentos simulados.'),
    (1, 'Repare', 'delas.', 'Repare no tempo delas.'),
    (2, 'Imagine', 'Nexora.', 'Imagine uma tela de cabalas na NEXORA.'),
    (2, 'Comece', 'redes.', 'Comece com doze carteiras\nem duas redes.'),
    (3, 'O', 'destacada.', 'O lançamento A tem sete entradas\nna janela destacada.'),
    (3, 'Siga', 'carteira.', 'Siga cada carteira.'),
    (4, 'O', 'inicial.', 'O lançamento B troca um endereço\ndesse grupo inicial.'),
    (4, 'Seis', 'repetem.', 'Seis códigos se repetem.'),
    (5, 'O', 'extra.', 'O lançamento C troca de novo\no endereço extra.'),
    (5, 'As', 'alinhadas.', 'As mesmas seis continuam alinhadas.'),
    (6, 'Esse', 'revisar.', 'Esse tempo repetido marca\num grupo que vale revisar.'),
    (6, 'Eu', 'swap.', 'Eu começaria abrindo\nos registros de swap.'),
    (7, 'Selecione', 'entrada', 'Selecione uma carteira\npara ver o tempo de entrada'),
    (7, 'e', 'alerta.', 'e os lançamentos que geraram o alerta.'),
    (8, 'Se', 'depois?', 'Se a gente construir isso,\nque evidência você ia querer ver depois?'),
]
cues = tlib.build_cues(V['words'], CUES)
SWEEP = 0.30          # segundos de filme por segundo do fixture na primeira leitura (lançamento A)
E = dict(
    # 1 · Mandy em quadro, três linhas pontilhadas à direita, etiqueta de conceito
    mandy1=(0.0, 1.0), label=(0.55, 1.15), lines=(0.9, 3.2), early=(w(1, 'entraram'), w(1, 'cedo', end=True) + .4),
    sim=w(1, 'simulados'), watch=w(1, 'Repare'), push=(5.0, 5.8), m1out=(4.9, 5.75),
    # 2 · protótipo: menu, Cabalas, 12 carteiras, 3 lançamentos, lançamento A
    ui=(5.75, 6.7), cab=w(2, 'cabalas'), grid=(w(2, 'doze') - .1, w(2, 'carteiras', end=True) + .3), nets=(w(2, 'duas') - .1, w(2, 'redes') + .5),
    settle=(6.2, 11.9), selA=12.2, toRows=(12.45, 13.35), axis=(12.6, 13.4),
    # 3 · lançamento A: faixa 0–8 s, chegadas nos tempos da tabela, contagem, congela para ler
    band=(w(3, 'O') + .1, w(3, 'O') + .7), sweep0=w(3, 'O') + .25, sweepK=SWEEP,
    hl=w(3, 'destacada'), follow=(w(3, 'Siga'), w(3, 'carteira', end=True)), zoomA=(17.6, 18.9), unzoomA=(20.6, 21.7),
    # 4 · lançamento B
    toB=(21.75, 22.6), morphB=w(4, 'troca'), outB=w(4, 'um'), inB=w(4, 'endereço'), miniA=(w(4, 'grupo'), w(4, 'inicial', end=True)),
    match=(w(4, 'Seis'), w(4, 'repetem', end=True)), clearB=(28.9, 29.7),
    # 5 · lançamento C, depois A, B e C empilhados na mesma escala
    toC=(29.75, 30.6), morphC=w(5, 'troca'), outC=w(5, 'endereço'), inC=w(5, 'extra'),
    stack=(w(5, 'As') - .05, w(5, 'seis') + .3), links=(w(5, 'mesmas'), w(5, 'continuam') + .2), gold=(w(5, 'continuam') - .1, w(5, 'alinhadas') + .1),
    band6=(w(5, 'alinhadas'), w(5, 'alinhadas', end=True) + .3), spans=(w(5, 'alinhadas') + .05, w(5, 'alinhadas') + .6),
    # 6 · Mandy com a tabela desfocada; ABRIR EVIDÊNCIAS na última frase
    mandy6=(37.6, 38.35), card=(w(6, 'marca') - .1, w(6, 'grupo') + .3), cursor6=(w(6, 'começaria'), w(6, 'abrindo')),
    open6=w(6, 'abrindo') + .12, sel6=w(6, 'registros'), desc6=(w(6, 'registros'), w(6, 'swap', end=True) + .3), m6out=(46.4, 47.2),
    # 7 · W-04: três entradas, linhas no gráfico
    ui7=(47.2, 47.9), sel7=w(7, 'carteira') - .05, open7=(w(7, 'ver'), w(7, 'ver') + .5), rows7=w(7, 'entrada'),
    trails7=w(7, 'lançamentos'), pattern7=(w(7, 'geraram'), w(7, 'alerta') + .6), m7out=(54.7, 55.4),
    # 8 · pergunta em quadro e lockup
    mandy8=(55.4, 56.1), slow=w(8, 'isso', end=True), stripOut=(60.0, 61.8), lockup=(60.6, 61.2),
)
# ordem das chegadas em A (para o som): tempo de filme = sweep0 + t × SWEEP
T = FX['times']
arrA = sorted(((E['sweep0'] + v[0] * SWEEP, k) for k, v in T.items() if v[0] <= 8), key=lambda x: x[0])
REC = FX['intersection']
SFX = [dict(t=E['label'][0], k='label'), dict(t=E['sim'], k='sim'), dict(t=E['cab'], k='tap'), dict(t=E['grid'][0], k='grid'),
       dict(t=E['nets'][0], k='tag'), dict(t=E['selA'], k='tap')]
SFX += [dict(t=round(t, 3), k='id', id=k) if k in REC else dict(t=round(t, 3), k='extra', id=k) for t, k in arrA]
# B e C: os seis voltam a soar na mesma nota quando se acomodam; a entrada extra tem som próprio
for L, m0, tin, newx in (('B', E['morphB'], E['inB'], 'W-08'), ('C', E['morphC'], E['inC'], 'W-09')):
    i = 1 if L == 'B' else 2
    order = sorted(REC, key=lambda k: T[k][i])
    SFX += [dict(t=round(m0 + .12 * j + .45, 3), k='id', id=k, soft=1) for j, k in enumerate(order)]
    SFX += [dict(t=round(tin + .6, 3), k='extra', id=newx), dict(t=E['toB' if L == 'B' else 'toC'][0] + .1, k='net', net=L)]
SFX += [dict(t=E['links'][0], k='stack'), dict(t=E['gold'][0], k='chord'), dict(t=E['card'][0], k='card'), dict(t=E['open6'], k='tap'),
        dict(t=E['sel6'], k='select'), dict(t=E['sel7'], k='tap'), dict(t=E['rows7'], k='rows'), dict(t=E['trails7'], k='trails'),
        dict(t=E['lockup'][0], k='lockup')]
SFX.sort(key=lambda d: d['t'])
WHOOSH = [(5.0, 1.1, 500, 2200, .016), (12.35, 1.0, 1800, 600, .012), (21.7, .9, 600, 2000, .012), (29.7, .9, 600, 2000, .012),
          (33.3, 1.2, 1600, 500, .012), (37.45, 1.0, 2000, 600, .014), (47.1, 1.0, 600, 2000, .012), (55.3, 1.0, 2000, 600, .014)]
tlib.save(D, S, V, cues, E, SFX, extra=dict(whoosh=WHOOSH, fx=FX, arrA=arrA))
