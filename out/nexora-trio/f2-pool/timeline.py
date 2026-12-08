"""Inside the Pool · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])
CUES = [
    (1, 'I', 'pool.', 'I opened one PONS pool.'),
    (1, 'Here', 'checked.', 'Here are the two numbers I checked.'),
    (2, 'This', 'Chain.', 'This is PONS paired with wrapped ether\non Robinhood Chain.'),
    (3, 'Volume', 'hours.', 'Volume adds up the trades\nin the previous 24 hours.'),
    (4, 'The', 'snapshot.', 'The same pool showed $1.16 million\nin liquidity at the snapshot.'),
    (5, 'Volume', 'window.', 'Volume covers a window.'),
    (5, 'Liquidity', 'time.', 'Liquidity is a reading at one point in time.'),
    (6, 'Open', 'network,', 'Open the source to check the network,'),
    (6, 'the', 'pool.', 'the token contract, and the exact pool.'),
    (7, 'Which', 'first?', 'Which number would you check first?'),
]
cues = tlib.build_cues(V['words'], CUES)
E = dict(
    # 1 · Mandy à esquerda, dois campos acendem nas bordas
    mandy1=(0.1, 1.2), fields=0.75, two=w(1, 'two'), handLight=(w(1, 'numbers'), w(1, 'checked', end=True) + 0.2), m1out=(4.35, 5.35), travel=(4.3, 5.5),
    # 2 · nó PONS, toque, ficha e par; a rede antes do número
    node=5.3, tap=w(2, 'Pons') + 0.12, card=(w(2, 'Pons') + 0.3, w(2, 'paired') + 0.35), pair=w(2, 'wrapped') - 0.1, dex=w(2, 'ether', end=True),
    chain=w(2, 'Robinhood'), rest=(w(2, 'Chain', end=True), 10.7), toRuler=(10.6, 12.1),
    # 3 · régua de 24 horas e volume
    ruler=(11.9, 12.7), band=w(3, 'Volume') + 0.1, pulses=(12.4, w(4, 'same')), count=(w(3, 'trades'), w(3, 'hours', end=True)),
    volLab=w(3, 'hours') + 0.1, focusVol=(14.0, 15.6),
    # 4 · instante da leitura: corta os ticks em "same pool", foco em $1.16M no primeiro "liquidity"
    mandy4=(18.2, 18.95), stop=w(4, 'same'), cursor=w(4, 'same') + 0.1, liq=w(4, 'liquidity'), stamp=w(4, 'snapshot'), m4out=(25.9, 26.85),
    # 5 · dois números lado a lado
    cards=(26.75, 27.55), volHi=w(5, 'Volume'), window=w(5, 'window'), liqHi=w(5, 'Liquidity'), point=w(5, 'point'), pulseBack=(28.0, 34.4), frame5=(30.2, 33.6),
    # 6 · fonte
    mandy6=(34.45, 35.0), tap6=w(6, 'source') + 0.05, sheet=(w(6, 'source') + 0.3, w(6, 'check') + 0.4), m6out=(35.6, 36.4),
    net=w(6, 'network'), ca=w(6, 'token'), pool=w(6, 'exact'), dexBtn=w(6, 'pool', end=True) + 0.15,
    # 7 · pergunta e lockup
    mandy7=(42.5, 43.35), first=w(7, 'first'), sym=48.4, lockup=(48.4, 49.3), m7out=(47.6, 48.6),
)
SFX = [dict(t=E['fields'], k='fields'), dict(t=E['handLight'][0], k='light'), dict(t=E['tap'], k='tap'), dict(t=E['chain'], k='tag'),
       dict(t=E['count'][1], k='settle'), dict(t=E['stop'], k='stop'), dict(t=E['liq'], k='liq'), dict(t=E['cards'][0], k='cards'),
       dict(t=E['tap6'], k='surface'), dict(t=E['net'], k='row'), dict(t=E['ca'], k='row'), dict(t=E['pool'], k='row'), dict(t=E['sym'], k='lockup')]
WHOOSH = [(4.25, 1.3, 400, 2000, .018), (10.6, 1.5, 1600, 500, .012), (18.15, .9, 2000, 600, .012), (26.6, 1.0, 500, 2000, .014),
          (34.35, .8, 1800, 600, .012), (35.55, 1.0, 600, 2200, .012), (42.55, 1.0, 2000, 600, .014), (47.5, 1.4, 1600, 500, .012)]
tlib.save(D, S, V, cues, E, SFX, extra=dict(whoosh=WHOOSH, data=dict(liq=1161964.40, vol=149014.31)))
