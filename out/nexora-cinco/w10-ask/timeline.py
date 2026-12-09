"""Tempos do filme de 10 s (fonte única para imagem e som)."""
import json, os, random
D = os.path.dirname(os.path.abspath(__file__))
CUT = 20
HOLD = [('A', 120), ('B', 60), ('C', 35)]
ACT = ['D', 'E', 'F', 'G', 'H']
TOTAL = sum(v for _, v in HOLD)
assert TOTAL == 215 and all(v >= CUT for _, v in HOLD) and len(HOLD) + len(ACT) == 8
Q = 'How many tracked wallets hold at least $20 of Token A?'
rng = random.Random(1005); keys = []; t = 1.05
for i, ch in enumerate(Q):
    keys.append(round(t, 3))
    dt = .025 + rng.random() * .014
    if ch == ' ': dt += .012 + rng.random() * .022
    if Q[i + 1:i + 2] == '$' or Q[i + 1:i + 6] == 'Token': dt += .05
    t += dt
te = keys[-1]
send = te + .28; ans = send + .72
E = dict(intro=(0.0, 1.0), keys=keys, type_end=te, send=send, fly=(send, send + .45), ans=ans,
         det=ans + .62, panel=(ans + .05, ans + .7), rows=[ans + .3, ans + .45, ans + .6], btn=ans + .95,
         tap=5.95, trans=(6.0, 6.65), tok=6.42, hold=[6.72, 6.92, 7.12], act=7.42, legend=7.7,
         out=(8.35, 8.75), lockup=(8.62, 9.3))
json.dump(dict(fps=30, duration=10.0, frames=300, q=Q, hold=[dict(k=k, v=v) for k, v in HOLD], act=ACT, total=TOTAL,
               ans=f'{len(HOLD)} qualifying wallets · ${TOTAL} tracked', det=' · '.join(f'Wallet {k} ${v}' for k, v in HOLD),
               links=f'{len(HOLD)} HOLDINGS · {len(ACT)} ACTIVITY LINKS', E=E), open(os.path.join(D, 'tl.json'), 'w'), indent=1)
print('digitação', keys[0], '→', te, '· envio', round(send, 2), '· resposta', round(ans, 2))
