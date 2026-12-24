#!/usr/bin/env python3
"""The numbers of the video, taken from the case (data/nexora_mandy_files.json, case 012) → data.json. Nothing is typed by hand in film.js."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); c = [x for x in json.load(open(HERE + '/../../data/nexora_mandy_files.json'))['cases'] if x['id'] == '012'][0]
A = c['rest'] + c['rows']; m = [r for r in A if r['t'] == c['token']][0]; seen = {}; S = []
for s, pct, eth, usd, tx in c['sales']: k = seen[s] = seen.get(s, -1) + 1; S.append([round(s + k * .45, 2), pct, usd])      # two sales in the same second: one after the other
PK = min((t for t, _ in c['px']), key=lambda t: abs(t - c['peak'][0])); assert abs(PK - c['peak'][0]) <= 60                 # the line touches the highest trade in its own minute
d = {'token': c['token'], 'got': m['got'], 'spent': c['spent'], 'made': c['made'], 'out': m['se'], 'born': m['ts'], 'sales': S, 'days': round((A[-1]['ts'] - A[0]['ts']) / 86400), 'n': len(A), 'me': A.index(m), 'names': [[r['s'], r['se']] for r in A],
     'fast': sum(r['se'] <= 20 for r in A), 'px': [[t, c['peak'][1] if t == PK else v] for t, v in c['px']], 'peak': c['peak'], 'holders': c['holders'], 'read': c['mkt']['at']}
assert abs(sum(s[1] for s in S) - m['got']) < .02 and abs(sum(s[2] for s in S) - c['made']) < 1 and all(r.get('sold') for r in A)
json.dump(d, open(HERE + '/data.json', 'w'), ensure_ascii=False, separators=(',', ':')); print({k: v for k, v in d.items() if k not in ('names', 'px', 'sales')})
