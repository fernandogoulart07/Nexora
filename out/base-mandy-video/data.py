"""Dados reais do vídeo "a Mandy na Base", gravados em data.json: volume das DEX (DefiLlama), cotação dos tokens da Base que
estavam na lista do site na hora (DEX Screener) e as carteiras da Base do mapa (wallets_v3.graph, o mesmo do build).
Os recortes ficam em data/ e são reaproveitados; para atualizar, apagar data/llama.json e data/dex.json. Uso: python3 data.py
LIVE = os tokens da Base que o site no ar mostrava no TOP TOKENS em 22/12/2026, ~18 h UTC (o $ERA estava fora do filtro).
BURN = lido na blockchain: o dev do $YB (0x3d8d…5222) recebeu 7.906.294 $YB no lançamento e mandou tudo para 0x…dead
(tx 0x40aeadc2…bd744a); oferta de 1 bilhão."""
import json, os, sys, urllib.request
from datetime import datetime, timezone
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(D, '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), os.path.join(ROOT, 'scripts', 'radar')]
import wallets_v3  # noqa: E402
LIVE = ['RATTLE', 'YB', 'BASEMONKE', 'BLACKROCK']
BURN = {'sym': '$YB', 'amount': 7906294.055865418, 'supply': 1e9}


def snap(name, url):
    p = os.path.join(D, 'data', name)
    if not os.path.exists(p):
        raw = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'nexora-research/0.1'}), timeout=40))
        json.dump({'fetchedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'raw': raw}, open(p, 'w'))
    return json.load(open(p))


ll = snap('llama.json', 'https://api.llama.fi/overview/dexs/base?excludeTotalDataChartBreakdown=true'); L = ll['raw']
today = datetime.fromisoformat(ll['fetchedAt']).date()
chart = [x for x in L['totalDataChart'] if datetime.fromtimestamp(x[0], timezone.utc).date() < today][-14:]
assert abs(chart[-1][1] - L['total24h']) < 1 and abs(sum(v for _, v in chart[-7:]) - L['total7d']) < 1e3
prev = sum(v for _, v in chart[:7]); assert abs((L['total7d'] / prev - 1) * 100 - L['change_7dover7d']) < .5
v3 = wallets_v3.load(os.path.join(ROOT, 'data'))
ee, tokens, edges, detail, meta = wallets_v3.graph(v3, lambda n, *a, **k: [(0, 0)] * n, lambda a: a[:6] + '…' + a[-4:])
bt = {t['sym'].lstrip('$').upper(): t for t in tokens if t['chain'] == 'base'}
bw = [w for w in ee if w['net'] == 'base']; mine = {w['id'] for w in bw}
radar = {t['symbol'].upper(): t for t in v3['base']['radar']['tokens'] if t.get('gate') and not t.get('gateReasons')} if 'radar' in v3['base'] else \
        {t['symbol'].upper(): t for t in json.load(open(os.path.join(ROOT, 'data', 'nexora_token_radar_base.json')))['tokens'] if t.get('gate') and not t.get('gateReasons')}
dx = snap('dex.json', 'https://api.dexscreener.com/tokens/v1/base/' + ','.join(radar[s]['token'] for s in LIVE))
toks = []
for s in LIVE:
    ps = [p for p in dx['raw'] if p['baseToken']['address'].lower() == radar[s]['token'].lower()]
    p = max(ps, key=lambda p: (p.get('liquidity') or {}).get('usd') or 0); t = bt.get(s)
    n = len({e[0] for e in edges if t and e[1] == t['id']})
    toks.append({'id': t['id'] if t else 'x' + s, 'sym': '$' + s, 'fdv': p['fdv'], 'liq': p['liquidity']['usd'], 'vol': p['volume']['h24'], 'n': n})
ids = {t['id'] for t in toks}
kept = sorted(wallets_v3.kept_wallets(v3['base']['scores']), key=lambda w: -w['score'])
top = [{'a': w['address'][:6] + '…' + w['address'][-4:], 's': w['score'], 'closed': w['stats']['closed'], 'wins': w['stats']['wins'],
        'pnl': w['stats']['realized_pnl_usd']} for w in kept[:3]]
out = {'vol': {'d7': L['total7d'], 'd24': L['total24h'], 'wow': L['change_7dover7d'], 'bars': [v for _, v in chart],
               'day': datetime.fromtimestamp(chart[-1][0], timezone.utc).strftime('%Y-%m-%d')},
       'at': dx['fetchedAt'], 'tokens': toks, 'burn': BURN, 'top': top, 'wallets': [{'id': w['id'], 'score': w['s']} for w in bw],
       'links': [[e[0], e[1]] for e in edges if e[1] in ids and e[0] in mine],
       'scanned': meta['base']['gateChecked'], 'days': round(v3['base']['scores']['window']['days'])}
json.dump(out, open(os.path.join(D, 'data.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ('wallets', 'links')}, ensure_ascii=False)); print(len(bw), 'carteiras', len(out['links']), 'ligações')
