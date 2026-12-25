#!/usr/bin/env python3
"""The bubbles of film 8: the map before the wallet update (index.html of the commit before it) and the map of the site now. → data/v8.json [x, y, score, base?, stays?, x after, y after]"""
import json, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; BEFORE = 'cfac6fa3'
def wallets(H):
    P = [m.start() for m in re.finditer(r'\{id:"w\d+",a:"', H)] + [None]; out = {}
    for a, z in zip(P, P[1:]):
        s = H[a:z or a + 1600]; q = lambda k: re.search(k, s); full = q(r'full:"(0x[0-9a-f]{40})"'); xy = q(r',x:(-?[\d.]+),y:(-?[\d.]+)\}')
        if full and xy: base = int('net:"base"' in s); out.setdefault((full[1], base), (float(xy[1]), float(xy[2]), float(q(r',s:([\d.]+)')[1]), base))      # one address was on the map twice, once in each network
    return out
old = wallets(subprocess.run(['git', '-C', str(R), 'show', BEFORE + ':index.html'], capture_output=True, text=True, check=True).stdout); new = wallets((R / 'index.html').read_text())
print(len(old), '->', len(new), 'new ones:', [a for a in new if a not in old], 'base', sum(w[3] for w in old.values()), sum(w[3] for w in new.values()))
json.dump([[x, y, s, b, int(a in new), *(new[a][:2] if a in new else (0, 0))] for a, (x, y, s, b) in old.items()], open(Path(__file__).parent / 'data/v8.json', 'w'), separators=(',', ':'))
