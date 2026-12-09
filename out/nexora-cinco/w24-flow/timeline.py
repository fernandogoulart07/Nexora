"""Tempos e dados do filme de 24 s (fonte única para imagem e som). Todos os números são simulados."""
import json, os, random
D = os.path.dirname(os.path.abspath(__file__))
TOK = dict(name='TOKEN A', chain='BASE', score=86, smart=12, price=0.00042, supply=1_000_000_000, liq=138_000, vol=96_000)
TOK['fdv'] = TOK['price'] * TOK['supply']
BUY, FEE = 50.0, 0.01
GOT = int(BUY * (1 - FEE) / TOK['price'])
assert TOK['fdv'] == 420_000 and GOT == 117_857
Q = 'What are smart wallets buying on Base?'
rng = random.Random(2404); keys = []; t = 1.0
for i, ch in enumerate(Q):
    keys.append(round(t, 3))
    dt = .026 + rng.random() * .016
    if ch == ' ': dt += .015 + rng.random() * .025
    t += dt
te = keys[-1]; send = te + .28; ans = send + .7
E = dict(intro=(0.0, 1.0), keys=keys, type_end=te, send=send, fly=(send, send + .45), ans=ans,
         det=ans + .6, panel=(ans + .05, ans + .7), rows=[ans + .3, ans + .45, ans + .6], chips=ans + .95,
         tap1=6.35, trans1=(6.5, 7.35),
         page=(7.0, 7.8), wave=[7.55 + .07 * i for i in range(12)], stats=[7.9 + .1 * i for i in range(5)], tops=8.9,
         cur2=(10.15, 10.8), tap2=10.9, menu=(11.0, 11.3), hover3=11.75, tap3=12.25,
         trans2=(12.4, 13.35), phone=(12.65, 13.5), steps=13.2,
         msg1=13.75, typing=(14.15, 14.85), card=14.9, kb=15.1, finger=(15.9, 16.35), tap4=16.45,
         buying=16.7, bought=18.0, done3=18.35,
         out=(20.2, 20.8), mandy=(20.45, 21.3), logos=(20.9, 21.6), tag=21.75, foot=22.2)
json.dump(dict(fps=30, duration=24.0, frames=720, q=Q, tok=TOK, buy=BUY, fee=FEE, got=GOT, E=E),
          open(os.path.join(D, 'tl.json'), 'w'), indent=1)
print('digitação', keys[0], '→', te, '· resposta', round(ans, 2), '· compra', BUY, '→', GOT)
