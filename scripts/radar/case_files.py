"""MANDY FILES (22/12/2026, owner's idea): closed cases, a dossier with the on-chain proof of who is behind a launch.

A token whose dev has no red flag is an OPEN CASE; when the proof shows up the case is CLOSED with a dossier. The four first
cases came out of red_flags.py (every Pons launch of 36 h). Everything here is read on the Robinhood chain, nothing typed in:

  hub     one wallet that dozens of throwaway devs hand their whole launch bag to, and that sells it seconds later. Its ETH
          is followed too: wallet -> bridge wallet -> dev before the launch, and what the dev sent back.
  clones  one symbol launched again and again by different wallets; the case is the biggest dump among them.
  serial  one wallet that launched many tokens and sold all of each.
  second  a second wallet of the hub's farm: it paid devs whose bag went to the hub, buys the hub's tokens and has devs of its own.
  spread  a dev that never sold, but passed the token to other wallets, and one of them sold.

  NEXORA_CACHE=FOLDER python3 scripts/radar/case_files.py [hub|clones|serial|spread|second]   (hub: ~5 min the first time)
Output: data/nexora_mandy_files.json (not public); scripts/mandy_files.py puts it on the site (assets/mf.<hash>.json).
Limits, said on the page too: who owns a wallet is unknown; ETH moved inside contracts does not show; the ETH trail covers
PRE_S before the launch and POST_S after the hand-over.
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import rpc  # noqa: E402
import token_gate as tg  # noqa: E402
from red_flags import read_all, text  # noqa: E402

C = tg.CHAIN
OUT = tg.ROOT / 'data/nexora_mandy_files.json'
DAY = 864_000                       # blocks (0.1 s)
PRE_S, POST_S = 900, 180
MIN_LEG = .25                       # an ETH leg counts as funding from 25% of the launch cost
V4_INIT = tg.topic('Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)')
V4_SWAP = tg.topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)')
# day = the daily file the case came out in; next = the work goes on (each run adds to the log when something changed)
CASES = [
    {'id': '001', 'kind': 'hub', 'wallet': '0xe0e22a70c23260421ff87c931fd6258b909eb81b', 'days': 8, 'day': '2026-12-22', 'next': 1},
    {'id': '002', 'kind': 'clones', 'token': '0xe49dd7c4bfbcc0a76290fed98b1dc3ca36997ec4', 'symbol': 'NODAL', 'hours': 4, 'day': '2026-12-22'},
    {'id': '003', 'kind': 'serial', 'wallet': '0xdf2237114d595e0bf4d35cbcdebcdf43c55c4669', 'day': '2026-12-22', 'next': 1},
    {'id': '004', 'kind': 'spread', 'token': '0x42e4c3f264f6c75c07df2e0cc816eb4feeb69da1', 'day': '2026-12-22', 'next': 1},
    {'id': '005', 'kind': 'second', 'wallet': '0xfa02d07b17e9e6fea8bf116d27645f76b4a412dd', 'of': '001', 'days': 8, 'day': '2026-12-22', 'next': 1},
]


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def raw(lg):
    return int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0


def pct(v):
    return round(v / 1e25, 4)       # Pons supply: 1 billion, 18 decimals


def block(lg):
    return int(lg['blockNumber'], 16)


def transfers(wallet, start, head, token=None, side='out'):
    topics = [rpc.TRANSFER, rpc.pad(wallet)] if side == 'out' else [rpc.TRANSFER, None, rpc.pad(wallet)]
    out = rpc.logs(C, start, head, topics, address=token, span=dev_map.TOKEN_SPAN if token else None, workers=3)
    return sorted((lg for lg in out if len(lg['topics']) == 3 and raw(lg)), key=lambda lg: (block(lg), int(lg['logIndex'], 16)))


def receipts(hashes):
    return read_all(sorted(set(hashes)), lambda h: ('eth_getTransactionReceipt', [h]))


def txs(hashes):
    return read_all(sorted(set(hashes)), lambda h: ('eth_getTransactionByHash', [h]))


def symbols(tokens):
    return {t: text(r) for t, r in read_all(sorted(set(tokens)), lambda t: ('eth_call', [{'to': t, 'data': dev_map.SYMBOL}, 'latest'])).items()}


def launches(start, head, creators=None):
    topics = [dev_map.PONS_CREATED] + ([None, [rpc.pad(a) for a in creators]] if creators else [])
    out = rpc.logs(C, start, head, topics, address=dev_map.PONS_FACTORY, span=200_000 if not creators else 5_000_000, workers=3)
    return sorted(({'token': rpc.unpad(lg['topics'][1]), 'dev': rpc.unpad(lg['topics'][2]), 'b': block(lg), 'tx': lg['transactionHash']} for lg in out),
                  key=lambda r: r['b'])


_ETH = {}


def eth_pools(receipts_):
    """Which Uniswap v4 pools of these receipts have ETH as the first currency. Some tokens trade against another token: their
    amounts are not ETH. The Initialize event of each pool is looked for from the newest blocks back (one pool per question: the
    node only takes 10 million blocks at a time that way)."""
    for pid in {lg['topics'][1] for r in receipts_ for lg in r['logs'] if lg['topics'] and lg['topics'][0] == V4_SWAP} - set(_ETH):
        hi, made = rpc.head(C) - 5, []
        while hi > 0 and not made:
            lo = max(1, hi - 9_999_999)
            made, hi = rpc.call(C, 'eth_getLogs', [{'address': tg.POOL_MANAGER, 'topics': [V4_INIT, pid], 'fromBlock': hex(lo), 'toBlock': hex(hi)}]), lo - 1
        _ETH[pid] = bool(made) and int(made[0]['topics'][2], 16) == 0


def swap_eth(receipt):
    """ETH the seller got in Uniswap v4 pools paired with ETH (currency0): amount0 of the Swap events, + = received."""
    eth_pools([receipt])
    total = 0
    for lg in receipt['logs']:
        if lg['topics'] and lg['topics'][0] == V4_SWAP and _ETH[lg['topics'][1]]:
            v = int(lg['data'][2:66], 16)
            total += v - (1 << 256) if v >> 255 else v
    return total / 1e18


def times(blocks):
    blocks = sorted(set(blocks))
    got = {}
    for _ in range(4):
        got.update(rpc.block_times(C, [b for b in blocks if b not in got]))
        if len(got) == len(blocks):
            return got
    raise SystemExit('block times missing: run again')


_TM = {}


def sec(a, b):
    """Seconds between two blocks on the chain's own clock. Never blocks / 10: a block takes 0.1 s only when the network is quiet."""
    need = [x for x in (a, b) if x not in _TM]
    if need:
        _TM.update(times(need))
    return _TM[b] - _TM[a]


def eth_path(moves, w, dev, cost, b0):
    """The ETH from the wallet to the dev before the launch, at most 3 legs, in time order. Every leg has to carry a real part
    of the launch cost (MIN_LEG): a few cents between two wallets is not funding."""
    def walk(node, until, left):
        for x in sorted((x for x in moves if x[2] == node and x[0] <= until and int(x[3], 16) >= MIN_LEG * cost), key=lambda x: -int(x[3], 16)):
            if x[1] == w:
                return [x]
            up = walk(x[1], x[0], left - 1) if left > 1 and x[1] != dev else None
            if up:
                return up + [x]
        return None
    return [[x[1], x[2], round(int(x[3], 16) / 1e18, 5), x[4], sec(b0, x[0])] for x in walk(dev, b0, 3) or []]


def hub(c, head):
    w = c['wallet']
    inn, out = transfers(w, head - c['days'] * DAY, head, side='in'), transfers(w, head - c['days'] * DAY, head)
    senders = {rpc.unpad(lg['topics'][1]) for lg in inn}
    kinds = tg._code_kind(senders)
    made = {}
    for r in launches(head - (c['days'] + 2) * DAY, head, sorted(a for a in senders if kinds.get(a) == 'eoa')):
        made.setdefault(r['token'], r)
    farm = {}
    for lg in inn:                                   # a creator handing the token he launched to the wallet
        t, dev = lg['address'].lower(), rpc.unpad(lg['topics'][1])
        if t in made and made[t]['dev'] == dev:
            farm.setdefault(t, {**made[t], 'hand': []})['hand'].append(lg)
    sales = [lg for lg in out if lg['address'].lower() in farm]
    buys = [lg for lg in inn if lg['address'].lower() in farm and rpc.unpad(lg['topics'][1]) == tg.POOL_MANAGER]
    rc = receipts([lg['transactionHash'] for lg in sales + buys])
    eth_pools(rc.values())
    ltx = txs([r['tx'] for r in farm.values()])
    sym = symbols(farm)
    devs = [r['dev'] for r in farm.values()]
    nonce = read_all(devs, lambda a: ('eth_getTransactionCount', [a, 'latest']))
    got = {t: sum(raw(lg) for lg in transfers(r['dev'], r['b'], head, token=t, side='in')) for t, r in farm.items()}
    tm = times([b for r in farm.values() for b in [r['b'], *map(block, r['hand'])]] + [head])
    rows = []
    for t, r in sorted(farm.items(), key=lambda kv: -kv[1]['b']):
        first = r['hand'][0]
        hb = block(first)
        after = [lg for lg in sales if lg['address'].lower() == t and block(lg) >= hb and tg._sold_in(rc[lg['transactionHash']], w)]
        pre = deep_dev.scan(r['b'] - PRE_S * 10, r['b'], head, progress=False)
        post = deep_dev.scan(hb, min(head - 5, hb + POST_S * 10), head, progress=False)
        path = eth_path(pre, w, r['dev'], int(ltx[r['tx']]['value'], 16), r['b'])
        back = [x for x in post if x[1] == r['dev'] and x[2] == w]
        rows.append({'t': t, 's': sym[t], 'dev': r['dev'], 'ts': tm[r['b']], 'tx': r['tx'], 'eth': round(int(ltx[r['tx']]['value'], 16) / 1e18, 4),
                     'got': pct(got[t]), 'pct': pct(sum(map(raw, r['hand']))), 'hs': sec(r['b'], hb), 'htx': first['transactionHash'],
                     'ss': sec(hb, block(after[0])) if after else None, 'stx': after[0]['transactionHash'] if after else None,
                     'path': path, 'back': [round(sum(int(x[3], 16) for x in back) / 1e18, 5), back[0][4]] if back else None, 'n': int(nonce[r['dev']], 16)})
        log(f"  {sym[t]:<11} {rows[-1]['pct']}% of {rows[-1]['got']}% sold +{rows[-1]['ss']}s path {len(path)} back {bool(back)}")
    rows.reverse()
    hashes = lambda ls: {lg['transactionHash'] for lg in ls}     # noqa: E731
    return {'wallet': w, 'rows': rows, 'at': tm[head],
            'money': {'launch': round(sum(r['eth'] for r in rows), 3), 'buys': len(hashes(buys)), 'buyEth': round(-sum(swap_eth(rc[h]) for h in hashes(buys)), 3),
                      'sales': len(hashes(sales)), 'saleEth': round(sum(swap_eth(rc[h]) for h in hashes(sales)), 3)}}


def second(c, head):
    w, farm = c['wallet'], c['farm']
    start = head - c['days'] * DAY
    inn, out = transfers(w, start, head, side='in'), transfers(w, start, head)
    senders = {rpc.unpad(lg['topics'][1]) for lg in inn} - {tg.POOL_MANAGER}
    kinds = tg._code_kind(senders)
    made = {r['token']: r for r in launches(start - 2 * DAY, head, sorted(a for a in senders if kinds.get(a) == 'eoa'))}
    first = lambda t, frm: next((lg for lg in inn if lg['address'].lower() == t and rpc.unpad(lg['topics'][1]) == frm), None)      # noqa: E731
    rows = []
    for r in farm:                                   # the hub's launches: did this wallet pay for it, did it buy the token
        b0 = block({'blockNumber': txs([r['tx']])[r['tx']]['blockNumber']})
        pre = deep_dev.scan(b0 - PRE_S * 10, b0, head, progress=False)
        path, buy = eth_path(pre, w, r['dev'], int(r['eth'] * 1e18), b0), first(r['t'], tg.POOL_MANAGER)
        if path or buy:
            own = eth_path(pre, c['hub'], r['dev'], int(r['eth'] * 1e18), b0) if path else []
            rows.append({k: r[k] for k in ('t', 's', 'dev', 'ts', 'tx', 'eth', 'got', 'pct', 'hs', 'htx', 'ss', 'stx')} |
                        {'role': 'paid' if path else 'buy', 'path': path, 'own': own, 'n': r['n'],
                         'buy': [pct(raw(buy)), sec(b0, block(buy)), buy['transactionHash']] if buy else None})
    own = [(t, r, first(t, r['dev'])) for t, r in made.items() if t not in {x['t'] for x in farm}]
    own = [x for x in own if x[2] and pct(raw(x[2])) >= .5]       # a launch bag, not a few tokens sent to everybody
    sym, ltx, tm = symbols([t for t, *_ in own]), txs([r['tx'] for _, r, _ in own]), times([r['b'] for _, r, _ in own] + [head])
    nonce = read_all([r['dev'] for _, r, _ in own], lambda a: ('eth_getTransactionCount', [a, 'latest']))
    for t, r, lg in own:
        s = next((x for x in out if x['address'].lower() == t and block(x) >= block(lg)), None)
        assert s and tg._sold_in(receipts([s['transactionHash']])[s['transactionHash']], w), t
        got = sum(raw(x) for x in transfers(r['dev'], r['b'], head, token=t, side='in'))
        rows.append({'t': t, 's': sym[t], 'dev': r['dev'], 'ts': tm[r['b']], 'tx': r['tx'], 'eth': round(int(ltx[r['tx']]['value'], 16) / 1e18, 4), 'got': pct(got),
                     'pct': pct(raw(lg)), 'hs': sec(r['b'], block(lg)), 'htx': lg['transactionHash'], 'ss': sec(block(lg), block(s)),
                     'stx': s['transactionHash'], 'role': 'bag', 'path': [], 'own': [], 'n': int(nonce[r['dev']], 16), 'buy': None})
    return {'wallet': w, 'hub': c['hub'], 'rows': sorted(rows, key=lambda r: r['ts']), 'at': tm[head]}


def dumps(rows, head):
    """What each creator did with the token he launched: got, sold, seconds to the first and last sale."""
    moves = {r['token']: transfers(r['dev'], r['b'], head, token=r['token']) for r in rows}
    got = {r['token']: sum(map(raw, transfers(r['dev'], r['b'], head, token=r['token'], side='in'))) for r in rows}
    rc = receipts([lg['transactionHash'] for v in moves.values() for lg in v])
    ltx, sym, tm = txs([r['tx'] for r in rows]), symbols([r['token'] for r in rows]), times([r['b'] for r in rows] + [head])
    out = []
    for r in rows:
        s = [lg for lg in moves[r['token']] if lg['transactionHash'] != r['tx'] and tg._sold_in(rc[lg['transactionHash']], r['dev'])]
        out.append({'t': r['token'], 's': sym[r['token']], 'dev': r['dev'], 'ts': tm[r['b']], 'tx': r['tx'],
                    'eth': round(int(ltx[r['tx']]['value'], 16) / 1e18, 4), 'got': pct(got[r['token']]), 'sold': pct(sum(map(raw, s))),
                    'ss': sec(r['b'], block(s[0])) if s else None, 'se': sec(r['b'], block(s[-1])) if s else None,
                    'stx': s[0]['transactionHash'] if s else None, 'n': len(s)})
    return out, tm[head], rc


def clones(c, head):
    b0 = tg.first_mint(c['token'], head)['block']
    near = [r for r in launches(b0 - c['hours'] * 36_000, b0 + c['hours'] * 36_000)]
    sym = symbols([r['token'] for r in near])
    rows, at, rc = dumps([r for r in near if sym[r['token']].upper() == c['symbol']], head)
    main = next(r for r in rows if r['t'] == c['token'])
    return {'token': c['token'], 'dev': main['dev'], 'rows': rows, 'at': at, 'saleEth': round(swap_eth(rc[main['stx']]), 4)}


def serial(c, head):
    rows, at, _ = dumps(launches(dev_map.PONS_START, head, [c['wallet']]), head)
    return {'wallet': c['wallet'], 'rows': rows, 'at': at}


def spread(c, head):
    t = c['token']
    m = tg.first_mint(t, head)
    ltx = txs([m['tx']])[m['tx']]
    moves = [lg for lg in transfers(m['signer'], m['block'], head, token=t) if lg['transactionHash'] != m['tx']]
    to = [rpc.unpad(lg['topics'][2]) for lg in moves]
    kinds = tg._code_kind(to)
    nonce = read_all(to, lambda a: ('eth_getTransactionCount', [a, 'latest']))
    rows = []
    for lg, a in zip(moves, to):
        o = transfers(a, m['block'], head, token=t)
        rc = receipts([x['transactionHash'] for x in o])
        s = [x for x in o if tg._sold_in(rc[x['transactionHash']], a)]
        r = {'a': a, 'k': kinds[a], 'n': int(nonce[a], 16), 'pct': pct(raw(lg)), 'hs': sec(m['block'], block(lg)), 'htx': lg['transactionHash'],
             'now': pct(dev_map._balance(t, a)), 'sold': pct(sum(map(raw, s)))}
        if s:
            r.update({'ss': sec(m['block'], block(s[0])), 'stx': s[0]['transactionHash'], 'eth': round(swap_eth(rc[s[0]['transactionHash']]), 3),
                      'bridge': 'solana' if any('solana:solana'.encode().hex() in x['data'] for x in rc[s[0]['transactionHash']]['logs']) else None})
        rows.append(r)
    dev_sold = [lg for lg in moves if tg._sold_in(receipts([lg['transactionHash']])[lg['transactionHash']], m['signer'])]
    tm = times([m['block'], head])
    return {'token': t, 's': symbols([t])[t], 'dev': m['signer'], 'ts': tm[m['block']], 'tx': m['tx'], 'eth': round(int(ltx['value'], 16) / 1e18, 4),
            'got': pct(sum(map(raw, transfers(m['signer'], m['block'], head, token=t, side='in')))), 'devSold': len(dev_sold),
            'devNow': pct(dev_map._balance(t, m['signer'])), 'rows': rows, 'at': tm[head]}


def keep_log(c, was):
    """The log of a case that goes on: one entry per day, only when the number of launches (or of wallets that sold) changed."""
    n = sum(r['sold'] > 0 for r in c['rows']) if c['kind'] == 'spread' else len(c['rows'])
    d = time.strftime('%Y-%m-%d', time.gmtime(c['at'] - 3 * 3600))          # Brasília
    out = list((was or {}).get('log') or [])
    if not out or n != out[-1]['n']:
        out = [x for x in out if x['d'] != d] + [{'d': d, 'n': n}]
    return out


def run(only):
    old = {c['id']: c for c in json.loads(OUT.read_text())['cases']} if OUT.exists() else {}

    def save():
        meta = {c['id']: c for c in CASES}
        for k, v in old.items():
            v.update({'day': meta[k]['day'], 'next': meta[k].get('next', 0), 'log': keep_log(v, v)})
        days = [d for v in old.values() for d in [v['day'], *(x['d'] for x in v['log'])]]
        OUT.write_text(json.dumps({'version': 1, 'chain': C, 'day': max(days), 'cases': [old[k] for k in sorted(old)]}, ensure_ascii=False, separators=(',', ':')) + '\n')

    for c in CASES:
        if only and c['kind'] not in only:
            continue
        if c['kind'] == 'second':
            c = {**c, 'farm': old[c['of']]['rows'], 'hub': old[c['of']]['wallet']}
        log('case', c['id'], c['kind'])
        head = rpc.head(C) - 20
        old[c['id']] = {'log': (old.get(c['id']) or {}).get('log'), 'id': c['id'], 'kind': c['kind'], **{'hub': hub, 'clones': clones, 'serial': serial, 'spread': spread, 'second': second}[c['kind']](c, head)}
        save()
    save()                                       # "none" as argument: only day / next / log
    for c in old.values():
        print(c['id'], c['kind'], len(c['rows']), 'rows', c.get('money') or '')


if __name__ == '__main__':
    run(set(sys.argv[1:]))
