"""Cabals · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
FX = json.load(open(os.path.join(D, 'fixture.json')))
CUES = [
    (1, 'Six', 'launches.', 'Six wallets arrived early\nacross three simulated launches.'),
    (1, 'Watch', 'timing.', 'Watch their timing.'),
    (2, 'Imagine', 'Nexora.', 'Imagine a Cabals view in NEXORA.'),
    (2, 'Start', 'networks.', 'Start with twelve wallets\nacross two networks.'),
    (3, 'Launch', 'window.', 'Launch A has seven entries\nin its highlighted window.'),
    (3, 'Follow', 'IDs.', 'Follow the wallet IDs.'),
    (4, 'Launch', 'group.', 'Launch B changes one address\nin that early group.'),
    (4, 'Six', 'match.', 'Six IDs match.'),
    (5, 'Launch', 'again.', 'Launch C changes the extra address again.'),
    (5, 'The', 'up.', 'The same six still line up.'),
    (6, 'The', 'reviewing.', 'The repeated timing flags\na cluster worth reviewing.'),
    (6, "I'd", 'records.', "I'd start by opening the swap records."),
    (7, 'Select', 'flag.', 'Select a wallet to see its entry time\nand the launches that produced the flag.'),
    (8, 'If', 'next?', 'If we build it,\nwhat evidence would you want next?'),
]
cues = tlib.build_cues(V['words'], CUES)
SWEEP = 0.30          # segundos de filme por segundo do fixture na primeira leitura (Launch A)
E = dict(
    # 1 · Mandy em quadro, três linhas pontilhadas à direita, etiqueta de conceito
    mandy1=(0.0, 1.0), label=(0.55, 1.15), lines=(0.9, 3.2), early=(w(1, 'arrived'), w(1, 'early', end=True) + .4),
    sim=w(1, 'simulated'), watch=w(1, 'Watch'), push=(5.0, 5.8), m1out=(4.9, 5.75),
    # 2 · protótipo: menu, Cabals, 12 wallets, 3 lançamentos, Launch A
    ui=(5.75, 6.7), cab=w(2, 'Cabals'), grid=(w(2, 'twelve') - .1, w(2, 'wallets', end=True) + .3), nets=(w(2, 'two') - .1, w(2, 'networks') + .5),
    settle=(6.2, 11.9), selA=12.2, toRows=(12.45, 13.35), axis=(12.6, 13.4),
    # 3 · Launch A: faixa 0–8 s, chegadas nos tempos da tabela, contagem, congela para ler
    band=(w(3, 'Launch') + .1, w(3, 'Launch') + .7), sweep0=w(3, 'Launch') + .25, sweepK=SWEEP,
    hl=w(3, 'highlighted'), follow=(w(3, 'Follow'), w(3, 'IDs', end=True)), zoomA=(17.6, 18.9), unzoomA=(20.6, 21.7),
    # 4 · Launch B: troca de etiqueta + reflexo verde, W-07 sai, W-08 entra, miniatura de A, seis linhas devagar
    toB=(21.75, 22.6), morphB=w(4, 'changes'), outB=w(4, 'one'), inB=w(4, 'address'), miniA=(w(4, 'early'), w(4, 'group', end=True)),
    match=(w(4, 'Six'), w(4, 'match', end=True)), clearB=(28.9, 29.7),
    # 5 · Launch C, depois A, B e C empilhados na mesma escala
    toC=(29.75, 30.6), morphC=w(5, 'changes'), outC=w(5, 'extra'), inC=w(5, 'address'),
    stack=(w(5, 'The') - .05, w(5, 'six') + .3), links=(w(5, 'same'), w(5, 'still') + .2), gold=(w(5, 'still') - .1, w(5, 'up') + .1),
    band6=(w(5, 'line'), w(5, 'up') + .3), spans=(w(5, 'line') + .05, w(5, 'up') + .25),
    # 6 · Mandy com a tabela desfocada; OPEN EVIDENCE na última frase
    mandy6=(37.6, 38.35), card=(w(6, 'flags') - .1, w(6, 'cluster') + .3), cursor6=(w(6, 'start'), w(6, 'opening')),
    open6=w(6, 'opening') + .12, sel6=w(6, 'swap'), desc6=(w(6, 'swap'), w(6, 'records') + .3), m6out=(46.4, 47.2),
    # 7 · W-04: três entradas, linhas no gráfico
    ui7=(47.2, 47.9), sel7=w(7, 'wallet') - .05, open7=(w(7, 'see'), w(7, 'see') + .5), rows7=w(7, 'entry'),
    trails7=w(7, 'launches'), pattern7=(w(7, 'produced'), w(7, 'flag') + .6), m7out=(54.7, 55.4),
    # 8 · pergunta em quadro e lockup
    mandy8=(55.4, 56.1), slow=w(8, 'it', end=True), stripOut=(60.0, 61.8), lockup=(60.6, 61.2),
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
