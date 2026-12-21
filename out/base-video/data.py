"""Dados reais do vídeo "Base na NEXORA" (out/base-video), gravados em data.json.
- Volume das DEX da Base: DefiLlama (api.llama.fi/overview/dexs/base), guardado em data/llama_base.json na 1ª vez
  (o vídeo usa sempre o mesmo recorte; para atualizar, apagar o arquivo).
- Carteiras, tokens e ligações da Base: o mesmo grafo que o build põe no site (wallets_v3.graph).
Uso: python3 data.py"""
import json, os, sys, urllib.request
from datetime import datetime, timezone
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(D, '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'scripts', 'radar')]
import wallets_v3  # noqa: E402

LL = os.path.join(D, 'data', 'llama_base.json')
if not os.path.exists(LL):
    os.makedirs(os.path.dirname(LL), exist_ok=True)
    req = urllib.request.Request('https://api.llama.fi/overview/dexs/base?excludeTotalDataChartBreakdown=true',
                                 headers={'User-Agent': 'nexora-research/0.1'})
    raw = json.load(urllib.request.urlopen(req, timeout=40))
    keep = {k: raw.get(k) for k in ('chain', 'total24h', 'total7d', 'total14dto7d', 'change_7dover7d', 'change_7d', 'totalDataChart')}
    keep['fetchedAt'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    json.dump(keep, open(LL, 'w'))
ll = json.load(open(LL))
# o último ponto do gráfico é o dia de hoje, ainda incompleto: total24h/total7d são do último dia completo
today = datetime.fromisoformat(ll['fetchedAt']).date()
chart = [x for x in ll['totalDataChart'] if datetime.fromtimestamp(x[0], timezone.utc).date() < today][-14:]
last_day = datetime.fromtimestamp(chart[-1][0], timezone.utc)
assert abs(chart[-1][1] - ll['total24h']) < 1 and abs(sum(v for _, v in chart[-7:]) - ll['total7d']) < 1e3, 'o gráfico não bate com os totais'
vol = {'d7': ll['total7d'], 'd24': ll['total24h'], 'wow': ll['change_7dover7d'], 'bars': [v for _, v in chart],
       'day': last_day.strftime('%Y-%m-%d')}

v3 = wallets_v3.load(os.path.join(ROOT, 'data'))
ring = lambda n, *a, **k: [(0, 0)] * n
ee, tokens, edges, detail, meta = wallets_v3.graph(v3, ring, lambda a: a[:6] + '…' + a[-4:])
bt = [t for t in tokens if t['chain'] == 'base']
bw = [w for w in ee if w['net'] == 'base']
ids = {t['id'] for t in bt}
links = [(e[0], e[1]) for e in edges if e[1] in ids]
nw = {t['id']: len({a for a, b in links if b == t['id']}) for t in bt}
bt.sort(key=lambda t: -nw[t['id']])
scores = v3['base']['scores']
win = {x['token']: x for x in scores['universe']['winners']}
early = {}
for w in wallets_v3.kept_wallets(scores):
    for e in w.get('earlyIn') or []:
        early.setdefault(e['token'], set()).add(w['address'])
runners = sorted(({'sym': '$' + win[k]['sym'], 'x': win[k]['multiple'], 'n': len(v)} for k, v in early.items() if k in win),
                 key=lambda r: -r['x'])
out = {
    'vol': vol,
    'tokens': [{'id': t['id'], 'sym': t['sym'], 'n': nw[t['id']]} for t in bt],
    'wallets': [{'id': w['id'], 'score': w['s']} for w in bw],
    'links': [[a, b] for a, b in links if a in {w['id'] for w in bw}],
    'cross': len({a for a, b in links if a not in {w['id'] for w in bw}}),
    'scanned': meta['base']['gateChecked'], 'passed': meta['base']['passed'], 'checked': meta['base']['checked'],
    'days': round(scores['window']['days']), 'runners': runners, 'winners': meta['base']['winners'],
    'mapWallets': len(ee), 'mapTokens': len(tokens), 'mapLinks': len(edges),
}
json.dump(out, open(os.path.join(D, 'data.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('links', 'wallets')}, indent=1))
print('carteiras', len(out['wallets']), 'ligações carteira da Base → token da Base', len(out['links']))
