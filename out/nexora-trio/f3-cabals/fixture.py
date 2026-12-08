"""Cabals · fixture simulado (tabela do roteiro) e validação: janelas de 0–8 s, interseção, amplitudes e seleção de W-04."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
L = ['A', 'B', 'C']
NET = {'A': 'BASE', 'B': 'ROBINHOOD CHAIN', 'C': 'BASE'}
T = {  # segundos após a abertura de cada mercado (ilustrativo)
    'W-01': (2.4, 3.0, 1.9), 'W-02': (2.9, 3.3, 2.2), 'W-03': (3.1, 3.8, 2.8), 'W-04': (3.7, 4.1, 3.0),
    'W-05': (4.2, 4.7, 3.6), 'W-06': (4.8, 5.3, 4.4), 'W-07': (3.2, 42.0, 65.0), 'W-08': (17.1, 5.1, 79.5),
    'W-09': (42.3, 28.4, 3.9), 'W-10': (84.2, 62.8, 31.5), 'W-11': (21.5, 41.1, 96.3), 'W-12': (60.0, 88.2, 18.6)}
WIN = 8.0
win = {l: sorted([w for w in T if T[w][i] <= WIN], key=lambda w: T[w][i]) for i, l in enumerate(L)}
inter = sorted(set(win['A']) & set(win['B']) & set(win['C']))
span = {l: round(max(T[w][i] for w in inter) - min(T[w][i] for w in inter), 1) for i, l in enumerate(L)}
only = {l: sorted(set(win[l]) - set(inter)) for l in L}
checks = [
    ('universo', len(T) == 12 and len(L) == 3, '12 wallets · 3 lançamentos'),
    ('7 na janela de A', len(win['A']) == 7, ' '.join(win['A'])),
    ('7 na janela de B', len(win['B']) == 7, ' '.join(win['B'])),
    ('7 na janela de C', len(win['C']) == 7, ' '.join(win['C'])),
    ('interseção W-01…W-06', inter == [f'W-0{i}' for i in range(1, 7)], ' '.join(inter)),
    ('só em A = W-07', only['A'] == ['W-07'], only['A']), ('só em B = W-08', only['B'] == ['W-08'], only['B']),
    ('só em C = W-09', only['C'] == ['W-09'], only['C']),
    ('amplitudes 2.4 / 2.3 / 2.5 s', (span['A'], span['B'], span['C']) == (2.4, 2.3, 2.5), span),
    ('W-04 = +3.7 / +4.1 / +3.0 s', T['W-04'] == (3.7, 4.1, 3.0), T['W-04']),
]
ok = all(c[1] for c in checks)
for n, g, v in checks: print('OK ' if g else 'ERRO', f'{n:30s}', v)
json.dump(dict(launches=L, net=NET, times=T, window=WIN, in_window=win, intersection=inter, span=span, only=only,
               state='POTENTIAL CLUSTER · REVIEW', selected='W-04', checks=[(n, bool(g)) for n, g, v in checks], ok=ok),
          open(os.path.join(D, 'fixture.json'), 'w'), indent=1)
assert ok
