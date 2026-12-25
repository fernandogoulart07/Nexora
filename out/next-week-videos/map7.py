#!/usr/bin/env python3
"""The bubbles of film 7: the 164 wallets that are on the map of the site today (index.html) and where the ones with a longer record go. → data/v7.json [x, y, score, base?, stays?, x after, y after]"""
import json, math, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'scripts')); import wallets_v3 as v
H = (R / 'index.html').read_text(); L = {}
def ring(n, rx_max=430, ry_max=236):                                                # the rings of build_site.py
    caps = [1]; out = []
    while sum(caps) < n: caps.append(6 * len(caps) + (len(caps) > 2) * len(caps) * 2)
    for ri, cap in enumerate(caps):
        m = min(cap, n - len(out)); f = ri / max(1, len(caps) - 1)
        out += [(round(500 + rx_max * f * math.cos(a)), round(280 + ry_max * f * math.sin(a))) for a in (-math.pi / 2 + ri * .45 + 2 * math.pi * j / max(1, m) for j in range(m))]
    return out
S = {}
for f in ('', '_base'):
    for w in v.kept_wallets(json.loads((R / f'data/nexora_wallet_scores{f}.json').read_text())):
        c = [p for p in w['positions'] if p['closed'] and p['complete'] and p['buyUsd'] >= 20]; r = sorted((p['realizedUsd'] or 0 for p in c), reverse=True); S[w['address']] = w['stats']['closed'] >= 5 and sum(r[1:]) > 0 and w['score'] >= 65, bool(f)
P = [m.start() for m in re.finditer(r'\{id:"w\d+",a:"', H)] + [None]; ee = []
for a, z in zip(P, P[1:]):
    s = H[a:z or a + 1600]; q = lambda k: re.search(k, s); full = q(r'full:"(0x[0-9a-f]{40})"'); xy = q(r',x:(-?[\d.]+),y:(-?[\d.]+)\}')
    if full and xy and full[1] not in L: L[full[1]] = 1; ee.append(dict(a=full[1], s=float(q(r',s:([\d.]+)')[1]), early=int(q(r'early:(\d+)')[1]), x=float(xy[1]), y=float(xy[2])))
print(len(ee), len(S), sum(k for k, _ in S.values()))
new = [dict(w) for w in ee if S[w['a']][0]]; v.wallet_layout(new, ring); at = {w['a']: (w['x'], w['y']) for w in new}
json.dump([[w['x'], w['y'], w['s'], int(S[w['a']][1]), int(S[w['a']][0]), *at.get(w['a'], (0, 0))] for w in ee], open(Path(__file__).parent / 'data/v7.json', 'w'), separators=(',', ':')); print(sum(at[a][0] is not None for a in at), 'stay')
