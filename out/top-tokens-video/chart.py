"""The price line of the hero token → data/chart.json: 15-minute candles of its pool (GeckoTerminal), when it entered the NEXORA list (live list, field `in`) and what it did since.   python3 chart.py '$WETO'"""
import json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); SYM = sys.argv[1] if len(sys.argv) > 1 else '$WETO'
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1', 'accept': 'application/json'}), timeout=30))
a = get('https://nexorapons.app/api/activity'); x = next(t for t in a['top']['list'] + a['base']['list'] if t['sym'] == SYM); net = 'base' if '/base/' in x['url'] else 'robinhood'
c = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{x['pool']}/ohlcv/minute?aggregate=15&limit=400&currency=usd")['data']['attributes']['ohlcv_list']; c.sort()
ts = [r[0] for r in c]; cl = [r[4] for r in c]; hi = [r[2] for r in c]; lo = [r[3] for r in c]
i_in = max(i for i, t in enumerate(ts) if t <= x['in']) if ts[0] <= x['in'] else None
d = {'sym': SYM, 'token': x['token'], 'in': x['in'], 'scan': x.get('sc'), 'px': x['px'], 'chg24': x['chg24'], 'vol24': x['vol24'], 'fdv': x['fdv'], 'liq': x['liq'], 't': ts, 'c': cl,
     'pxIn': cl[i_in] if i_in is not None else None, 'iIn': i_in, 'peakAfter': max(hi[i_in:]) if i_in is not None else None, 'low': min(lo), 'high': max(hi)}
json.dump(d, open(HERE + '/data/chart.json', 'w'))
print({k: v for k, v in d.items() if k not in 't c'.split()}, len(ts), ts[0], ts[-1])
if i_in is not None: print('since list: now x%.2f, peak x%.2f' % (cl[-1] / d['pxIn'], d['peakAfter'] / d['pxIn']), 'low→high x%.1f' % (d['high'] / d['low']))
