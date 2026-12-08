"""Follow the Swap · timeline única: eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import tlib

S, V = tlib.load(D)
w = tlib.Words(V['words'])

CUES = [
    (1, 'I', 'Base.', 'I followed one swap on Base.'),
    (1, "Here's", 'led.', "Here's where it led."),
    (2, 'I', 'Virtual.', 'I opened this wallet\nand selected the swap for VIRTUAL.'),
    (3, 'The', 'router,', 'The wallet called a router,'),
    (3, 'and', 'Aerodrome.', 'and the swap went through Aerodrome.'),
    (4, 'The', 'back.', 'The same receipt shows what left the wallet\nand what came back.'),
    (5, 'Wrapped', 'pool.', 'Wrapped ether went to the pool.'),
    (5, 'A', 'back.', 'A little under 133 VIRTUAL came back.'),
    (6, 'Both', 'hash.', 'Both movements share one transaction hash.'),
    (6, 'Open', 'amounts.', 'Open it to check the amounts.'),
    (7, 'Pick', 'swap.', 'Pick a wallet. Follow a swap.'),
    (7, 'Open', 'evidence.', 'Open the evidence.'),
]
cues = tlib.build_cues(V['words'], CUES)

E = dict(
    # 1 · Mandy em quadro; ponto cobalto; em "led" a luz se alinha ao começo da aresta
    light=0.15, mandy1=(0.2, 1.5), label1=0.9, led=w(1, 'led'), toNode=(w(1, 'led') + 0.15, 5.25), m1out=(4.35, 5.35),
    # 2 · ficha da wallet e seleção do registro
    card=5.45, addr=w(2, 'wallet') - 0.2, row=w(2, 'opened') + 0.25, tap=w(2, 'selected') + 0.05, sel=w(2, 'selected') + 0.25,
    grow=(w(2, 'selected') + 0.25, w(2, 'selected') + 1.15), link=(w(2, 'swap') + 0.1, w(2, 'Virtual', end=True) + 0.4),
    collapse=(10.75, 11.7), camOut=(10.75, 12.6),
    # 3 · rota: wallet → router (pontilhado) → pool
    router=w(3, 'called') - 0.35, call=(w(3, 'called'), w(3, 'router', end=True) + 0.1), pulse=(w(3, 'router') + 0.1, w(3, 'swap') + 0.4),
    leg2=(w(3, 'swap') - 0.1, w(3, 'went', end=True) + 0.45), pool=w(3, 'through') - 0.2, dex=w(3, 'Aerodrome'), base=w(3, 'Aerodrome', end=True) + 0.1,
    lanes=(17.2, 18.6),
    # 4 · Mandy em três-quartos; luzes em "left" e "came back"; o cartão vai ao centro
    mandy4=(18.75, 19.55), left=w(4, 'left'), back=w(4, 'came'), cardC=(w(4, 'back', end=True) + 0.35, 26.2), m4out=(26.3, 27.35),
    # 5 · as duas transferências
    weth=(w(5, 'Wrapped'), w(5, 'pool', end=True) + 0.15), wethLab=w(5, 'pool') - 0.1,
    virt=(w(5, 'A'), w(5, 'thirty') + 0.05), virtLab=w(5, 'thirty'), follow=(34.4, 36.7),
    # 6 · recibo
    tap6=36.95, rcpt=(37.1, 37.95), rows=(37.55, 38.35), bracket=(w(6, 'share'), w(6, 'hash', end=True) + 0.15),
    hash=w(6, 'transaction'), third=38.9, btn=w(6, 'Open') - 0.45, tapBtn=w(6, 'Open') + 0.05, amounts=w(6, 'check'),
    # 7 · fechamento
    recede=(44.55, 45.9), mandy7=(44.75, 45.65), stop=w(7, 'evidence', end=True), sym=52.3, lockup=(52.3, 53.2), m7out=(51.9, 52.9),
)
SFX = [dict(t=E['light'], k='tone'), dict(t=E['tap'], k='tap'), dict(t=E['sel'], k='select'),
       dict(t=E['pulse'][0], k='route'), dict(t=E['pool'], k='panel'), dict(t=E['dex'] + 0.05, k='tag'),
       dict(t=E['left'], k='sweepC'), dict(t=E['back'], k='sweepG'),
       dict(t=E['weth'][1] - 0.1, k='weth'), dict(t=E['virt'][1] - 0.1, k='virtual'),
       dict(t=E['tap6'], k='open'), dict(t=E['tapBtn'], k='tap'), dict(t=E['sym'], k='lockup')]
WHOOSH = [(4.2, 1.3, 300, 2000, .02), (10.7, 1.8, 1800, 500, .014), (18.55, .9, 2200, 600, .014), (26.25, 1.3, 400, 1900, .016),
          (36.85, .8, 800, 2600, .012), (44.5, 1.5, 2400, 500, .016), (51.8, 1.2, 1800, 500, .013)]
tlib.save(D, S, V, cues, E, SFX, extra=dict(whoosh=WHOOSH))
