"""MANDY FILES (22/12/2026, owner's idea): closed cases, a dossier with the on-chain proof of who is behind a launch.

A token whose dev has no red flag is an OPEN CASE; when the proof shows up the case is CLOSED with a dossier. The four first
cases came out of red_flags.py (every Pons launch of 36 h). Everything here is read on the Robinhood chain, nothing typed in:

  hub     one wallet that dozens of throwaway devs hand their whole launch bag to, and that sells it seconds later. Its ETH
          is followed too: wallet -> bridge wallet -> dev before the launch, and what the dev sent back.
  clones  one symbol launched again and again by different wallets; the case is the biggest dump among them.
  serial  one wallet that launched many tokens and sold all of each.
  second  a second wallet of the hub's farm: it paid devs whose bag went to the hub, buys the hub's tokens and has devs of its own.
  spread  a dev that never sold, but passed the token to other wallets, and one of them sold.
  wheel   fake volume: a few wallets that buy and sell among themselves, always in the same order.
  burn    a dev that emptied the wallet in one move, and where the tokens went (the case that ends cleared).
  suitcase, robot, twins, bread: case_more.py (24/12/2026).

  NEXORA_CACHE=FOLDER python3 scripts/radar/case_files.py [hub|clones|serial|spread|second|wheel|burn]   (hub: ~5 min the first time)
Output: data/nexora_mandy_files.json (not public); scripts/mandy_files.py puts it on the site (assets/mf.<hash>.json).
Limits, said on the page too: who owns a wallet is unknown; ETH moved inside contracts does not show; the ETH trail covers
PRE_S before the launch and POST_S after the hand-over.
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import case_more  # noqa: E402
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
V4_LIQ = tg.topic('ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)')
DEAD = '0x000000000000000000000000000000000000dead'
# day = the daily file the case came out in; next = the work goes on (each run adds to the log when something changed)
# up = when the case went live on the official site (UTC): for 12 hours it is announced in the strip of the office, then it goes to the
# folders by itself. A closed case (no next) stays on the desk for 3 days and then goes to ARQUIVADOS (owner's rule, 24/12/2026); shut = when
# it was closed (UTC, like up), for a case that came out open; filed = already in the archive
# free = opens for everybody; the others ask for the premium balance (owner's rule, 23/12/2026: some files are free, most are not)
# 26/12/2026, the owner: "fechando 2 casos [por vídeo] (pesquisar o caso, fechar, depois postar no site os casos fechados)": 001 + 005 and 003 + 004 closed with the
# last reading of case_shut.py (days: 11 = the whole life of the farm, so that no launch falls out of the window of the last reading). SHUT = the hour they were closed on the official site
SHUT, END = '2026-12-26T05:12Z', 'cases-close-2026-12-26.json'
CASES = [
    {'id': '001', 'kind': 'hub', 'wallet': '0xe0e22a70c23260421ff87c931fd6258b909eb81b', 'days': 11, 'day': '2026-12-22', 'shut': SHUT, 'end': END},
    {'id': '002', 'kind': 'clones', 'token': '0xe49dd7c4bfbcc0a76290fed98b1dc3ca36997ec4', 'symbol': 'NODAL', 'hours': 4, 'day': '2026-12-22', 'free': 1, 'filed': 1},
    {'id': '003', 'kind': 'serial', 'wallet': '0xdf2237114d595e0bf4d35cbcdebcdf43c55c4669', 'day': '2026-12-22', 'shut': SHUT, 'end': END},
    {'id': '004', 'kind': 'spread', 'token': '0x42e4c3f264f6c75c07df2e0cc816eb4feeb69da1', 'day': '2026-12-22', 'shut': SHUT, 'end': END},
    {'id': '005', 'kind': 'second', 'wallet': '0xfa02d07b17e9e6fea8bf116d27645f76b4a412dd', 'of': '001', 'days': 11, 'day': '2026-12-22', 'shut': SHUT, 'end': END},
    {'id': '006', 'kind': 'wheel', 'token': '0x656532550a4dd078572aa1923147d8b85576bf6b', 'pool': '0x6a339a8e84576f66960fad7cd223d94b74b47aace948fb9831c7a2219697ce5c', 'from': 143861718, 'day': '2026-12-23', 'filed': 1},
    {'id': '007', 'kind': 'burn', 'token': '0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6', 'day': '2026-12-23', 'free': 1, 'filed': 1},
    {'id': '009', 'kind': 'suitcase', 'wallet': '0x015810204645a126c9a928c61d3384d6efe6d22b', 'born': 68896818, 'bornTs': 1796969739, 'sizes': [7.513421, 3.248413, 3.513421, 3.211342], 'aside': 2.511342, 'show': 42, 'day': '2026-12-24', 'up': '2026-12-24T13:07Z', 'next': 1},
    {'id': '010', 'kind': 'robot', 'wallet': '0xd79f7ca93c152381dcfe57edad98e4edf7ab4eda', 'show': 42, 'day': '2026-12-24', 'up': '2026-12-24T13:07Z', 'next': 1},
    {'id': '011', 'kind': 'twins', 'token': '0x42e4c3f264f6c75c07df2e0cc816eb4feeb69da1', 'names': ['SHAREHOLDER', 'TENEV', 'PONTE'], 'alive': 10_000, 'day': '2026-12-24', 'up': '2026-12-24T13:07Z', 'free': 1},
    # post = the public post the names of that night came from, and when it went out (UTC): it names no token
    {'id': '012', 'kind': 'bread', 'wallet': '0xea1a19ed166097b3574a68f363292ef006700c90', 'token': '0x402c2a9d5a97b89381c5159006113735c9b7e9b3', 'post': ['https://x.com/vladtenev/status/2136160980409459071', 1798135440], 'show': 42,
     'day': '2026-12-24', 'up': '2026-12-24T20:58Z', 'shut': '2026-12-26T02:55Z', 'look': 'parichka-holders-2026-12-24.json', 'end': 'parichka-close-2026-12-26.json'},
     # look = the study of the holders (data/research/); end = the reading that closed the case (case_close.py), 26/12/2026, the owner: "feche o caso"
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


def wheel(c, head):
    """Who trades in the pool, in what order, and how much of the volume is the same few wallets. A buy = ETH went into the pool."""
    swaps = sorted(rpc.logs(C, c['from'], head, [V4_SWAP, c['pool']], address=tg.POOL_MANAGER, span=60_000, workers=3), key=lambda lg: (block(lg), int(lg['logIndex'], 16)))
    who = {h: t['from'].lower() for h, t in txs([lg['transactionHash'] for lg in swaps]).items()}
    S = []
    for lg in swaps:
        v = int(lg['data'][2:66], 16)
        S.append((block(lg), who[lg['transactionHash']], (v - (1 << 256) if v >> 255 else v) / 1e18, lg['transactionHash']))
    vol, cnt = {}, {}
    for _, w, v, _ in S:
        vol[w], cnt[w] = vol.get(w, 0) + abs(v), cnt.get(w, 0) + 1
    total = sum(vol.values())
    top = sorted(cnt, key=lambda w: -cnt[w])
    crew = {w for w in top if cnt[w] > .25 * cnt[top[3]]}                      # they all trade about the same number of times
    buys = [x for x in S if x[2] < 0 and x[1] in crew]
    nxt = {}
    for a, b in zip(buys, buys[1:]):
        nxt.setdefault(a[1], {}).setdefault(b[1], 0)
        nxt[a[1]][b[1]] += 1
    ring = [buys[0][1]]
    while True:
        n = max(nxt[ring[-1]], key=nxt[ring[-1]].get)
        if n in ring:
            break
        ring.append(n)
    assert set(ring) == crew, ('the order does not close', len(ring), len(crew))
    same = sum(max(nxt[w].values()) for w in ring) / (len(buys) - 1)
    # a stretch of the real trades with no change of order: the scene plays it
    run = next(i for i in range(len(buys) - 40) if all(ring[(ring.index(buys[i][1]) + k) % len(ring)] == buys[i + k][1] for k in range(40)))
    play = buys[run:run + 40]
    liq = rpc.logs(C, c['from'] - 40_000, head, [V4_LIQ, c['pool']], address=tg.POOL_MANAGER, span=1_000_000, workers=2)
    # who put the liquidity in, and whether that wallet has taken everything out by now
    amount = lambda lg: (lambda v: v - (1 << 256) if v >> 255 else v)(int(lg['data'][2 + 128:2 + 192], 16))      # noqa: E731
    out = [lg for lg in liq if amount(lg) < 0] if liq and sum(map(amount, liq)) == 0 else []
    if out:
        by = {h: t['from'].lower() for h, t in txs([liq[0]['transactionHash'], out[-1]['transactionHash']]).items()}
        assert by[liq[0]['transactionHash']] == by[out[-1]['transactionHash']], 'the liquidity left with another wallet: write it differently'
    tm = times([S[0][0], S[-1][0], head, *(x[0] for x in play), *(block(lg) for lg in out)] + [min(x[0] for x in S if x[1] == w) for w in ring])
    gaps = sorted(b[0] - a[0] for a, b in zip(buys, buys[1:]))
    rows = []
    for w in ring:
        mine = [x for x in S if x[1] == w]
        b0, s1 = next(x for x in mine if x[2] < 0), next((x for x in reversed(mine) if x[2] > 0), None)
        rows.append({'a': w, 'n': cnt[w], 'eth': round(vol[w], 3), 'pct': round(100 * vol[w] / total, 2), 'hs': tm[b0[0]] - tm[S[0][0]], 'htx': b0[3], 'sold': 1 if s1 else 0,
                     'stx': s1[3] if s1 else None})
    rest = [w for w in vol if w not in crew]
    mid = gaps[len(gaps) // 2]
    g0 = next(i for i in range(len(buys) - 1) if buys[i + 1][0] - buys[i][0] == mid)
    return {'token': c['token'], 's': symbols([c['token']])[c['token']], 'wallet': ring[0], 'rows': rows, 'at': tm[head], 'swaps': len(S), 'vol': round(total, 2),
            'crew': round(100 * sum(vol[w] for w in ring) / total, 2), 'same': round(100 * same, 1), 'gap': sec(buys[g0][0], buys[g0 + 1][0]), 'others': len(rest),
            'othersEth': round(sum(vol[w] for w in rest), 3), 'first': tm[S[0][0]], 'last': tm[S[-1][0]], 'play': [[ring.index(x[1]), tm[x[0]], round(-x[2], 4), x[3]] for x in play],
            'pulled': {'ts': tm[block(out[-1])], 'tx': out[-1]['transactionHash'], 'w': by[out[-1]['transactionHash']]} if out else None}


def burn(c, head):
    """Every move of the dev's own token since the launch: what he got, where it went. Only sales, transfers and burns that are on the chain."""
    t = c['token']
    m = tg.first_mint(t, head)
    dev = m['signer']
    inn, out = transfers(dev, m['block'], head, token=t, side='in'), transfers(dev, m['block'], head, token=t)
    rc = receipts([lg['transactionHash'] for lg in out])
    tm = times([block(lg) for lg in inn + out] + [m['block'], head])
    rows = []
    for lg in sorted(inn + out, key=lambda lg: (block(lg), int(lg['logIndex'], 16))):
        a, b = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
        came = b == dev
        k = ('launch' if lg['transactionHash'] == m['tx'] else 'buy') if came else 'burn' if b == DEAD else 'sale' if tg._sold_in(rc[lg['transactionHash']], dev) else 'sent'
        rows.append({'k': k, 'a': a if came else b, 'pct': pct(raw(lg)), 'ts': tm[block(lg)], 'htx': lg['transactionHash'], 'sold': 1 if k == 'sale' else 0, 'stx': lg['transactionHash'] if k == 'sale' else None,
                     'n': round(raw(lg) / 1e18)})
    return {'token': t, 's': symbols([t])[t], 'dev': dev, 'ts': tm[m['block']], 'rows': rows, 'at': tm[head], 'devNow': pct(dev_map._balance(t, dev)), 'burned': pct(dev_map._balance(t, DEAD))}


def keep_log(c, was):
    """The log of a case that goes on: one entry per day, only when the number of launches (or of wallets that sold) changed."""
    n = sum(r['sold'] > 0 for r in c['rows']) if c['kind'] == 'spread' else c['n'] if c['kind'] == 'suitcase' else len(c['rows']) + len(c.get('rest') or [])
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
            v.update({'day': meta[k]['day'], 'next': meta[k].get('next', 0), 'free': meta[k].get('free', 0), 'log': keep_log(v, v)})
            for f in ('up', 'shut', 'filed'):
                v.pop(f, None)
                if meta[k].get(f):
                    v[f] = meta[k][f]
            v.pop('look', None)
            if meta[k].get('look'):
                v['look'] = case_more.look(meta[k]['look'])
            v.pop('end', None)
            if meta[k].get('end'):
                v['end'] = case_more.end(meta[k]['end'], k)
        days = [d for v in old.values() for d in [v['day'], *(x['d'] for x in v['log'])]]
        OUT.write_text(json.dumps({'version': 1, 'chain': C, 'day': max(days), 'cases': [old[k] for k in sorted(old)]}, ensure_ascii=False, separators=(',', ':')) + '\n')

    for c in CASES:
        if only and c['kind'] not in only:
            continue
        if c['kind'] == 'second':
            c = {**c, 'farm': old[c['of']]['rows'], 'hub': old[c['of']]['wallet']}
        log('case', c['id'], c['kind'])
        head = rpc.head(C) - 20
        old[c['id']] = {'log': (old.get(c['id']) or {}).get('log'), 'id': c['id'], 'kind': c['kind'], **{'hub': hub, 'clones': clones, 'serial': serial, 'spread': spread, 'second': second, 'wheel': wheel, 'burn': burn, 'suitcase': case_more.suitcase, 'robot': case_more.robot, 'twins': case_more.twins, 'bread': case_more.bread}[c['kind']](c, head)}
        save()
    save()                                       # "none" as argument: only day / next / free / up / shut / filed / log
    for c in old.values():
        print(c['id'], c['kind'], len(c['rows']), 'rows', c.get('money') or '')


if __name__ == '__main__':
    run(set(sys.argv[1:]))
