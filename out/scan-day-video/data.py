"""Every number of the video, read from the repository's own files and from the site's public answers kept in data/live_*.json: python3 data.py → data/day.json"""
import json, os, sys, time, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, '..', '..'); rd = lambda p: json.load(open(p)); repo = lambda n: rd(f'{ROOT}/data/{n}')
sys.path[:0] = [ROOT + '/scripts', ROOT + '/scripts/radar']
import wallets_v3
W = repo('nexora_wallet_scores.json'); kept = {w['address'].lower(): w for w in wallets_v3.kept_wallets(W)} if hasattr(wallets_v3, 'kept_wallets') else None
rot = repo('nexora_wallet_rotation.json'); new = {x['a'] for x in rot['in']}
read = sorted((w for w in W['wallets'] if 'CONTRACT' not in (w.get('reasons') or [])), key=lambda w: w['address'].lower())      # the dots stand in the order of the addresses
wal = [[0, 0] if w['address'].lower() not in kept else [2 if w['address'].lower() in new else 1, round(kept[w['address'].lower()]['score'])] for w in read]
# tokens: where each one stopped (the order of the filter itself), 9 = passed everything
STEP = [('market', {'VOLUME_24H_LOW', 'VOLUME_6H_LOW', 'LOW_ACTIVITY_6H', 'NO_BUYS_LAST_60_MIN', 'VALUATION_BELOW_MIN', 'VALUATION_ABOVE_MAX', 'VALUATION_UNKNOWN', 'LIQUIDITY_TO_VALUATION_LOW', 'LIQUIDITY_BELOW_MIN', 'LIQUIDITY_UNKNOWN', 'POOL_MONEY_LOW', 'PRICE_COLLAPSE', 'DRAWDOWN_ABOVE_MAX', 'WASH_TRADING', 'DRAWDOWN_UNREAD', 'POOL_UNREAD', 'VOLUME_UNKNOWN', 'NO_MARKET', 'NO_PAIR', 'NO_VALUATION', 'NO_PRICE'})]
DEV = lambda r: r.startswith(('DEV_', 'DEEP_')) or r in ('LINKED_TO_RUG',); SELL = lambda r: r in ('FEW_INDEPENDENT_SELLERS', 'FEW_TRADERS', 'NO_TRADES_LAST_60_MIN', 'TRADES_UNAVAILABLE')
def step(x):
    r = x.get('gateReasons')
    if not x.get('gate') or r is None: return 0
    if not r: return 9
    if any(q in STEP[0][1] for q in r): return 0
    if any(SELL(q) for q in r) and not any(DEV(q) for q in r): return 2
    if any(DEV(q) for q in r): return 3
    return 1
tok = [[c, step(x)] for c, n in ((0, 'nexora_token_radar.json'), (1, 'nexora_token_radar_base.json')) for x in sorted(repo(n)['tokens'], key=lambda x: (x.get('token') or x.get('address')).lower())]
top = rd(D + '/data/live_top10.json'); day0 = 1798088400                                       # 24/12/2026 00:00 in New York (05:00 UTC)
L = top['list'][:10]
o = {'wallets': len(read), 'blocks': W['window']['toBlock'] - W['window']['fromBlock'], 'days': W['window']['days'], 'kept': len(kept), 'in': len(rot['in']), 'out': len(rot['out']), 'wal': wal,
     'tokens': len(tok), 'rh': sum(c == 0 for c, _ in tok), 'base': sum(c for c, _ in tok), 'passed': sum(s == 9 for _, s in tok), 'tok': tok,
     'top': [[x['sym'], int(x['in'] >= day0)] for x in L], 'topAt': top['at'], 'live': rd(D + '/data/live_round.json')}
json.dump(o, open(D + '/data/day.json', 'w'), separators=(',', ':'))
print({k: v for k, v in o.items() if k not in ('wal', 'tok')}); print(collections.Counter(a for a, _ in wal), collections.Counter(map(tuple, tok)))
print(collections.Counter(q for n in ('nexora_token_radar.json', 'nexora_token_radar_base.json') for x in repo(n)['tokens'] for q in (x.get('gateReasons') or ['-'])))
