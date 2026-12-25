"""The numbers of the film → data/tour.json. python3 data.py read (reads the chain and the pool again; about 5 s) or python3 data.py (only checks and writes from data/chain.json).
Everything about the dev comes from one public wallet, the one that launched $NEXORA. ETH = what went into the pool in each buy (fees are not counted); dollars = the price of ETH on Coinbase in those five minutes."""
import json, os, subprocess, sys, time, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../..'); sys.path.insert(0, R + '/scripts/radar')
T, DEV, DEAD = '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6', '0xc7cc7abbc68fd39b1a467de661f748b8279e20c5', '0x000000000000000000000000000000000000dead'
POOL = '0x8623e14a9d86672d15deaf246cde7b35c43bb5db395f926c6d363935213d6e43'; SWAP = '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f'
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'user-agent': 'nexora-research/0.1'}), timeout=25))
sg = lambda h: (lambda v: v - (1 << 256) if v >> 255 else v)(int(h, 16))
def read():
    import rpc, token_gate as tg, dev_map
    C = 'robinhood'; head = rpc.head(C) - 20; m = tg.first_mint(T, head); q = lambda tp: rpc.logs(C, m['block'], head, tp, address=T, span=dev_map.TOKEN_SPAN, workers=2)
    L = [('in', l) for l in q([rpc.TRANSFER, None, rpc.pad(DEV)])] + [('out', l) for l in q([rpc.TRANSFER, rpc.pad(DEV)])]; hs = sorted({l['transactionHash'] for _, l in L}); rc = dict(zip(hs, rpc.batch(C, [('eth_getTransactionReceipt', [h]) for h in hs], fast=True)))
    bl = sorted({l['blockNumber'] for _, l in L}); ts = {b: int(x['timestamp'], 16) for b, x in zip(bl, rpc.batch(C, [('eth_getBlockByNumber', [b, False]) for b in bl], fast=True))}; rows = []
    for k, l in sorted(L, key=lambda x: int(x[1]['blockNumber'], 16)):
        h = l['transactionHash']; t = ts[l['blockNumber']]; sw = [x for x in rc[h]['logs'] if x['topics'] and x['topics'][0] == SWAP]; s = t - t % 300; iso = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(s))
        rows.append({'k': k, 't': t, 'n': int(l['data'], 16) / 1e18, 'to': rpc.unpad(l['topics'][2]), 'eth': sum(-sg(x['data'][2:66]) for x in sw) / 1e18, 'usd': get(f'https://api.exchange.coinbase.com/products/ETH-USD/candles?granularity=300&start={iso}&end={iso}')[0][4], 'tx': h, 'launch': h == m['tx']})
    o = get(f'https://api.geckoterminal.com/api/v2/networks/robinhood/pools/{POOL}/ohlcv/hour?limit=1000&currency=usd')['data']['attributes']['ohlcv_list']; p = get(f'https://api.dexscreener.com/latest/dex/tokens/{T}')['pairs'][0]
    bal = lambda a: int(rpc.call(C, 'eth_call', [{'to': T, 'data': '0x70a08231' + rpc.pad(a)[2:]}, 'latest']), 16) / 1e18
    json.dump({'at': int(time.time()), 'rows': rows, 'ohlcv': sorted(o), 'px': float(p['priceUsd']), 'mcap': p['marketCap'], 'dead': bal(DEAD), 'dev': bal(DEV)}, open(H + '/data/chain.json', 'w'), indent=0)
if 'read' in sys.argv: read()
c = json.load(open(H + '/data/chain.json')); buys = [r for r in c['rows'] if r['k'] == 'in']; out = [r for r in c['rows'] if r['k'] == 'out']; burn = out[0]
assert len(out) == 1 and burn['to'] == DEAD and burn['eth'] == 0, 'the dev moved tokens some other way'                   # no sale: the only thing that ever left is the burn
before = [r for r in buys if r['t'] < burn['t']]; after = [r for r in buys if r['t'] > burn['t']]; assert before[0]['launch'] and abs(sum(r['n'] for r in before) - burn['n']) < 1 and abs(c['dead'] - burn['n']) < 1
usd = lambda rs: sum(r['eth'] * r['usd'] for r in rs); eth = lambda rs: sum(r['eth'] for r in rs); back = before[1:]
days = {}                                                       # commits that reached the site (branch main), by day in New York: git log --no-merges --format=%ct, without the merges, kept in data/commits.txt
for l in open(H + '/data/commits.txt'): d = time.strftime('%Y-%m-%d', time.gmtime(int(l) - 5 * 3600)); days[d] = days.get(d, 0) + 1
D0 = '2026-12-17'; work = [[d, days.get(d, 0)] for d in (time.strftime('%Y-%m-%d', time.gmtime(1797508800 + 86400 * i)) for i in range(9))]; t0 = before[0]['t']
SUP = 1e9; mc = [[o[0], round(o[4] * (SUP if o[0] < burn['t'] else SUP - burn['n']))] for o in c['ohlcv']]; top = max(o[2] for o in c['ohlcv']) * SUP
J = {'at': c['at'], 'buys': [[r['t'], round(r['n']), round(r['eth'], 6), round(r['eth'] * r['usd'], 2), 1 if r['launch'] else 0] for r in buys], 'burn': {'t': burn['t'], 'n': round(burn['n']), 'pct': round(burn['n'] / SUP * 100, 2), 'tx': burn['tx']},
     'spent': {'eth': round(eth(before), 4), 'usd': round(usd(before)), 'back': len(back), 'backEth': round(eth(back), 4), 'backUsd': round(usd(back)), 'again': [round(after[0]['n']), round(eth(after), 4), after[0]['t']], 'nafter': len(after)},
     'mc': mc, 'top': round(top), 'now': c['mcap'], 'down': round((1 - c['mcap'] / top) * 100), 'work': work, 'n': sum(v for _, v in work), 'since': t0}
json.dump(J, open(H + '/data/tour.json', 'w'), separators=(',', ':')); print({k: v for k, v in J.items() if k != 'mc'})
