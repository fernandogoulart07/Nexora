"""The numbers of the film → data/top.json. The ten tokens are the ones shots.js read on the site (data/site.json); prices, 24-hour change and volume from DEX Screener now;
the X account and the website of each one read by scripts/radar/project_check.py; the holders of $OVRD from GoPlus.   python3 data.py"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../scripts/radar', HERE + '/../../scripts']
import project_check as pc
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1'}), timeout=25))
OVRD = '0x0f49c62d6b594323f7e61a8578c48d41b5e889e2'
a = get('https://nexorapons.app/api/activity'); by = {x['sym']: x['token'] for x in a['top']['list'] + a['base']['list']}
rows = [(r[0].split()[1], r[1]) for r in json.load(open(HERE + '/data/site.json'))['rows']]
def one(q):
    s, net = q; ps = get('https://api.dexscreener.com/latest/dex/tokens/' + by[s])['pairs']; p = max(ps, key=lambda z: (z.get('liquidity') or {}).get('usd') or 0); i = p.get('info') or {}
    x, web = pc.links({'x': next((z['url'] for z in i.get('socials', []) if z.get('type') == 'twitter'), None), 'web': next((z['url'] for z in i.get('websites', [])), None)})
    return {'s': s, 'net': net, 'fdv': p['fdv'], 'chg': p['priceChange'].get('h24'), 'vol': p['volume']['h24'], 'trades': sum(p['txns']['h24'].values()), 'x': x, 'xs': pc.x_state(x) if x else None, 'web': web, 'ws': pc.site_state(web, True) if web else None}
with ThreadPoolExecutor(5) as ex: top = list(ex.map(one, rows))
o = {'x': 'UseOverdrive', 'web': 'get-overdrive.com', 'xs': pc.x_state('UseOverdrive'), 'ws': pc.site_state('https://get-overdrive.com/', True),
     'holders': int(get(f'https://api.gopluslabs.io/api/v1/token_security/4663?contract_addresses={OVRD}')['result'][OVRD]['holder_count'])}
now = datetime.now(ZoneInfo('America/New_York')); d = {'at': now.strftime('%-I:%M %p ET'), 'day': now.strftime('%B %-d, %Y'), 'top': top, 'nodes': [json.load(open(HERE + '/data/site.json'))['nodes'].get(t['s']) for t in top], 'ovrd': o, 'control': pc.x_answers()}
json.dump(d, open(HERE + '/data/top.json', 'w'), indent=1)
for t in sorted(top, key=lambda t: -t['chg']): print(t)
print(o, d['at'], 'control', d['control'])
