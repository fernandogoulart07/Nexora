"""Legenda da fala em SRT (uma frase por legenda) a partir de tl.json → words.  Uso: python3 common/short_srt.py PASTA"""
import json, os, sys
F = sys.argv[1]; W = json.load(open(os.path.join(F, 'tl.json'))).get('words') or []
cues, cur = [], []
for w in W:
    cur.append(w)
    if w['w'].rstrip('"').endswith(('.', '!', '?')): cues.append(cur); cur = []
if cur: cues.append(cur)
ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)):03d}'
out = []
for i, c in enumerate(cues):
    a = c[0]['s'] - .1; b = (cues[i + 1][0]['s'] - .12) if i + 1 < len(cues) else c[-1]['e'] + .4
    out.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{' '.join(w['w'] for w in c)}\n")
open(os.path.join(F, 'audio', 'subs.srt'), 'w').write('\n'.join(out)); print('\n'.join(out))
