"""MANDY FILES, the three cases of 24/12/2026 (called by case_files.py). Read on the chain, nothing typed in.

  suitcase  BASE. The same ETH opens one token after another: a new wallet launches, puts the money in the pool, takes it out
            minutes later and hands it to the next new wallet. Every pool with no hook opened in ETH since `born` is counted.
  robot     a contract that buys Pons launches in the first seconds: every buy, every sale, what went in and what came out.
  twins     tokens that share one name: how many there are, who launched each, and what is left of them in the market.

Launches of the last 48 h come from red_flags.py (its red_flags.json; pass the folder in NEXORA_FLAGS).
"""
import collections
import concurrent.futures as cf
import json
import os
import time
import urllib.request
from pathlib import Path

import rpc
import token_gate as tg
from pool_lp import INIT, MODIFY, NATIVE, modify

BASE, BASE_PM = 'base', '0x498581ff718922c3f8e6a244956af099b2652b2b'
V4_SWAP = tg.topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)')


def _signed(h):
    v = int(h, 16)
    return v - (1 << 256) if v >> 255 else v


def _all(chain, keys, call, fast=False, workers=4):
    """key -> answer for every key; what the node leaves out is asked again."""
    got, left = {}, list(dict.fromkeys(keys))
    for _ in range(6):
        if not left:
            return got
        for k, r in zip(left, rpc.batch(chain, [call(k) for k in left], workers=workers, fast=fast)):
            if r is not None:
                got[k] = r
        left = [k for k in left if k not in got]
    raise SystemExit(f'{len(left)} answers missing on {chain}: run again')


def _text(r):
    from red_flags import text
    return text(r) if r and r != '0x' else '?'


def suitcase(c, head_, log=print):
    head = rpc.head(BASE) - 20
    windows = [(a, min(a + 44_999, head)) for a in range(c['born'], head + 1, 45_000)]

    def opened(w):
        out = []
        for lg in rpc.logs(BASE, *w, [INIT, None, rpc.pad(NATIVE)], address=BASE_PM, span=45_000, workers=1):
            if int(lg['data'][2:][128:192], 16) == 0:                       # no hook: anybody can take the liquidity out
                out.append({'pool': lg['topics'][1].lower(), 't': rpc.unpad(lg['topics'][3]), 'b': int(lg['blockNumber'], 16), 'tx': lg['transactionHash']})
        return out
    with cf.ThreadPoolExecutor(6) as ex:
        pools = [p for r in ex.map(opened, windows) for p in r]
    tx = _all(BASE, [p['tx'] for p in pools], lambda h: ('eth_getTransactionByHash', [h]), workers=6)
    for p in pools:
        p.update({'dev': tx[p['tx']]['from'].lower(), 'eth': int(tx[p['tx']]['value'], 16) / 1e18})
    bags = []
    for size in c['sizes']:                                                  # the exact amount is the fingerprint of the suitcase
        s = [p for p in pools if abs(p['eth'] - size) < 1e-5]
        bags.append({'eth': size, 'n': len(s), 'devs': len({p['dev'] for p in s}), 'b0': s[0]['b'], 'b1': s[-1]['b'], 'rows': s})
        log(f"  bag {size} ETH: {len(s)} launches, {bags[-1]['devs']} wallets")
    main = bags[0]['rows']
    aside = sum(abs(p['eth'] - c['aside']) < 1e-5 for p in pools)            # an amount that goes through the contract only sometimes: told, not counted
    cut = head - 24 * 18_000                                                 # one day on Base (0.2 s a block)
    run = main[-c['show'] - 1:]
    ev = collections.defaultdict(list)
    day = [p for b in bags for p in b['rows'] if p['b'] >= cut]              # the last day of every bag, to time the suitcase
    ids = list(dict.fromkeys([p['pool'] for p in run + day]))
    lo = min(p['b'] for p in run + day)
    for i in range(0, len(ids), 300):
        for lg in rpc.logs(BASE, lo, head, [MODIFY, ids[i:i + 300]], address=BASE_PM, span=45_000, workers=6):
            e = modify(lg)
            ev[e['pool']].append(e)
    tm = rpc.block_times(BASE, sorted({e['block'] for v in ev.values() for e in v} | {p['b'] for p in run + day} | {head} | {b[k] for b in bags for k in ('b0', 'b1')}))

    def shut(p):
        """The removal that empties the pool, or None while the money is still in it."""
        v = sorted(ev[p['pool']], key=lambda e: e['block'])
        put = sum(e['delta'] for e in v if e['delta'] > 0)
        out = -sum(e['delta'] for e in v if e['delta'] < 0)
        return v[-1] if put and out >= .99 * put else None
    secs = {b['eth']: sorted(tm[shut(p)['block']] - tm[p['b']] for p in b['rows'] if p['b'] >= cut and shut(p)) for b in bags}
    one = [p for p in main if p['b'] >= cut]
    overlap = sum(1 for a, b in zip(one, one[1:]) if shut(a) and b['b'] < shut(a)['block'])
    # the hand-over: all the ETH of the wallet that just emptied the pool goes to the wallet that opens the next one
    nonce = _all(BASE, [p['dev'] for p in run], lambda a: ('eth_getTransactionCount', [a, 'latest']))
    sent = _all(BASE, [(p['dev'], i) for p in run for i in range(min(12, int(nonce[p['dev']], 16)))], lambda k: ('eth_getTransactionBySenderAndNonce', [k[0], hex(k[1])]))
    sym = _all(BASE, [p['t'] for p in run], lambda t: ('eth_call', [{'to': t, 'data': '0x95d89b41'}, 'latest']))
    devs, rows = {p['dev'] for p in main}, []
    for p, nx in zip(run, run[1:]):
        out = shut(p)
        mine = sorted((t for (a, _), t in sent.items() if a == p['dev']), key=lambda t: int(t['nonce'], 16))
        hop = next((t for t in mine if out and int(t['blockNumber'], 16) >= out['block'] and int(t['value'], 16) / 1e18 > p['eth'] * .9), None)
        to = hop and hop['to'].lower()
        rows.append({'t': p['t'], 's': _text(sym[p['t']]), 'dev': p['dev'], 'ts': tm[p['b']], 'tx': p['tx'], 'eth': round(p['eth'], 6), 'sold': 1 if out else 0,
                     'ss': tm[out['block']] - tm[p['b']] if out else None, 'stx': out['tx'] if out else None, 'n': int(nonce[p['dev']], 16),
                     'hop': [to, round(int(hop['value'], 16) / 1e18, 3), hop['hash'], int(to == nx['dev']), int(to in devs)] if hop else None})
    # who trades in the pool while the money is in: wallets that go through the farm's contract, and anybody else
    farm, seen, trades = set(), [], 0

    def swaps(p):
        o = shut(p)
        return rpc.logs(BASE, p['b'], o['block'] if o else head, [V4_SWAP, p['pool']], address=BASE_PM, span=45_000, workers=1)
    with cf.ThreadPoolExecutor(5) as ex:
        lgs = [lg for r in ex.map(swaps, run[:-1]) for lg in r]
    by = _all(BASE, [lg['transactionHash'] for lg in lgs], lambda h: ('eth_getTransactionByHash', [h]), workers=6)
    for lg in lgs:
        t = by[lg['transactionHash']]
        if (t['to'] or '').lower() == c['wallet']:
            farm.add(t['from'].lower())
    out_eth, out_who, vol = 0, set(), 0
    for lg in lgs:
        t, v = by[lg['transactionHash']], _signed(lg['data'][2:66]) / 1e18
        trades += 1
        vol += abs(v)
        if t['from'].lower() not in farm and t['from'].lower() not in devs and v < 0:
            out_who.add(t['from'].lower())
            out_eth -= v
    # every amount, a sample along its whole life: is the token of that wallet made by the same contract
    via = []
    for b in bags:
        some = b['rows'][::max(1, len(b['rows']) // 20)][:20]
        cnt = _all(BASE, [p['dev'] for p in some], lambda a: ('eth_getTransactionCount', [a, 'latest']))
        first = _all(BASE, [(p['dev'], i) for p in some for i in range(min(8, int(cnt[p['dev']], 16)))], lambda k: ('eth_getTransactionBySenderAndNonce', [k[0], hex(k[1])]))
        via.append([sum(any(k[0] == p['dev'] and (t['to'] or '').lower() == c['wallet'] for k, t in first.items()) for p in some), len(some)])
    assert all(a == n for a, n in via), ('an amount that does not go through the contract', via)       # it would be another operation: leave it out
    days = collections.Counter()
    for b in bags:
        for p in b['rows']:
            days[(p['b'] - c['born']) // 432_000] += 1                       # 24 h slices counted from the birth of the contract
    n = sum(b['n'] for b in bags)
    return {'chain': BASE, 'wallet': c['wallet'], 'rows': rows, 'at': tm[head], 'born': c['bornTs'], 'pools': len(pools), 'n': n, 'devs': len({p['dev'] for b in bags for p in b['rows']}),
            'bags': [{'eth': b['eth'], 'n': b['n'], 'devs': b['devs'], 'first': tm[b['b0']], 'last': tm[b['b1']], 'day': len(secs[b['eth']]),
                      'sec': secs[b['eth']][len(secs[b['eth']]) // 2] if secs[b['eth']] else None, 'via': v} for b, v in zip(bags, via)],
            'aside': [c['aside'], aside], 'overlap': overlap, 'oneDay': len(one), 'days': [days[i] for i in range(max(days) + 1)], 'swaps': trades, 'vol': round(vol, 1), 'crew': len(farm),
            'others': len(out_who), 'othersEth': round(out_eth, 3)}


def _flags():
    f = Path(os.environ.get('NEXORA_FLAGS') or '.') / 'red_flags.json'
    d = json.loads(f.read_text())
    return d['head'], d['hours'], sorted(d['tokens'], key=lambda r: r['block'])


STATE = ['https://robinhood.api.pocket.network', 'https://rpc.nodeflare.app/robinhood/public']      # the nodes that keep old balances (api/_scan_sends.cjs)


def _balances(wallet, blocks):
    """ETH of a wallet at each of these blocks. The amounts of the swaps leave out the fees: only the balance tells what a trade cost."""
    def one(b):
        for i in range(8):
            req = urllib.request.Request(STATE[i % 2], data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getBalance', 'params': [wallet, hex(b)]}).encode(), headers=rpc.UA)
            try:
                return int(json.load(urllib.request.urlopen(req, timeout=20))['result'], 16) / 1e18
            except Exception:  # noqa: BLE001
                time.sleep(.4 * i)
        raise SystemExit(f'balance at block {b} missing: run again')
    blocks = sorted(set(blocks))
    with cf.ThreadPoolExecutor(12) as ex:
        return dict(zip(blocks, ex.map(one, blocks)))


def robot(c, head_, log=print):
    import case_files as F
    w, (head, hours, launches) = c['wallet'], _flags()
    L = {r['token']: r for r in launches}
    lo = launches[0]['block']
    with cf.ThreadPoolExecutor(2) as ex:
        inn, out = ex.map(lambda s: rpc.logs(F.C, lo, head, [rpc.TRANSFER, None, rpc.pad(w)] if s == 'in' else [rpc.TRANSFER, rpc.pad(w)], span=30_000, workers=1), ('in', 'out'))
    inn = [lg for lg in inn if lg['address'].lower() in L]
    mine = {lg['address'].lower() for lg in inn}
    out = [lg for lg in out if lg['address'].lower() in mine]
    rc = F.receipts([lg['transactionHash'] for lg in inn + out])
    who = F.txs([lg['transactionHash'] for lg in inn + out])
    tm = F.times([F.block(lg) for lg in inn + out] + [L[t]['block'] for t in mine] + [head])
    bal = _balances(w, [b + d for lg in inn + out for b in [F.block(lg)] for d in (-1, 0)])
    pool, rows = {}, []
    for t in sorted(mine, key=lambda t: L[t]['block']):
        a, b = [lg for lg in inn if lg['address'].lower() == t], [lg for lg in out if lg['address'].lower() == t]
        paid, back = (sum(bal[b] - bal[b - 1] for b in {F.block(lg) for lg in v}) for v in (a, b))
        paid = -paid
        pool[t] = next(lg['topics'][1] for lg in rc[a[0]['transactionHash']]['logs'] if lg['topics'][0] == V4_SWAP)
        b0, b1 = F.block(a[0]), F.block(b[0]) if b else None
        got, sold = sum(map(F.raw, a)), sum(map(F.raw, b))
        rows.append({'t': t, 's': L[t]['symbol'], 'dev': L[t]['dev'], 'ts': tm[L[t]['block']], 'tx': L[t]['launchTx'], 'late': b0 - L[t]['block'], 'hs': tm[b0] - tm[L[t]['block']], 'htx': a[0]['transactionHash'],
                     'pct': F.pct(got), 'paid': round(paid, 4), 'back': round(back, 4), 'net': round(back - paid, 4), 'sold': F.pct(sold),
                     'ss': tm[b1] - tm[b0] if b else None, 'stx': b[0]['transactionHash'] if b else None, 'b': [b0, b1], 'dsold': L[t]['sold']})
    # who bought while the robot held it: these buys are what its sale is paid with
    pos = {pool[r['t']]: r for r in rows if r['stx']}
    others = collections.defaultdict(lambda: [0, 0.0])
    ids = sorted(pos, key=lambda p: pos[p]['b'][0])
    for a in range(lo, head + 1, 100_000):
        z = a + 99_999
        near = [p for p in ids if pos[p]['b'][0] <= z and pos[p]['b'][1] >= a]
        if not near:
            continue
        for lg in rpc.logs(F.C, a, min(z, head), [V4_SWAP, near], address=tg.POOL_MANAGER, span=100_000, workers=1):
            r, b, v = pos[lg['topics'][1]], F.block(lg), _signed(lg['data'][2:66]) / 1e18
            if r['b'][0] < b < r['b'][1] and v < 0:                          # ETH went in: somebody bought after the robot
                others[r['t']][0] += 1
                others[r['t']][1] -= v
    for r in rows:
        r['after'] = [others[r['t']][0], round(others[r['t']][1], 4)]
        del r['b']
    hands = collections.Counter(who[lg['transactionHash']]['from'].lower() for lg in inn)
    sells = collections.Counter(who[lg['transactionHash']]['from'].lower() for lg in out)
    done = [r for r in rows if r['stx']]
    mid = lambda k: sorted(r[k] for r in done)[len(done) // 2]             # noqa: E731
    return {'wallet': w, 'rows': rows[-c['show']:], 'rest': rows[:-c['show']], 'at': tm[head], 'hours': hours, 'launches': len(launches), 'devs': len({r['dev'] for r in rows}), 'late': mid('late'), 'hold': mid('ss'),
            'paid': round(sum(r['paid'] for r in done), 3), 'back': round(sum(r['back'] for r in done), 3), 'net': round(sum(r['net'] for r in done), 3),
            'win': sum(r['net'] > 0 for r in done), 'loss': sum(r['net'] <= 0 for r in done), 'hands': len(hands), 'seller': sells.most_common(1)[0], 'sellers': len(sells),
            'bal': [round(bal[min(bal)], 4), round(bal[max(bal)], 4)], 'after': [sum(r['after'][0] for r in done), round(sum(r['after'][1] for r in done), 2)]}


def _pairs(tokens):
    """The biggest pair of each token on DEX Screener right now (public API, 30 tokens a call)."""
    out = {}
    for i in range(0, len(tokens), 30):
        req = urllib.request.Request('https://api.dexscreener.com/tokens/v1/robinhood/' + ','.join(tokens[i:i + 30]), headers=rpc.UA)
        for p in json.load(urllib.request.urlopen(req, timeout=30)):
            t, liq = p['baseToken']['address'].lower(), (p.get('liquidity') or {}).get('usd') or 0
            if t not in out or liq > out[t]['liq']:
                out[t] = {'liq': round(liq), 'fdv': round(p.get('fdv') or 0), 'v24': round((p.get('volume') or {}).get('h24') or 0), 'x24': sum(((p.get('txns') or {}).get('h24') or {}).values())}
    return out


def twins(c, head_, log=print):
    import case_files as F
    head, hours, launches = _flags()
    rows = [r for r in launches if r['symbol'].upper() in c['names']]
    tm = F.times([r['block'] for r in rows] + [head] + [r['block'] + int(r['first'] * 10) for r in rows if r['first'] is not None])
    now, at = _pairs([r['token'] for r in rows]), int(time.time())
    out = []
    for r in rows:
        s = next((m for m in r['moves'] if m['sold']), None)
        out.append({'g': r['symbol'].upper(), 't': r['token'], 's': r['symbol'], 'dev': r['dev'], 'ts': tm[r['block']], 'tx': r['launchTx'], 'got': round(r['got'], 2), 'sold': round(r['sold'], 2),
                    'ss': s and round(s['sec']), 'stx': s and s['tx'], 'mkt': now.get(r['token'])})
    groups = {}
    for g in c['names']:
        v = [r for r in out if r['g'] == g]
        groups[g] = {'n': len(v), 'devs': len({r['dev'] for r in v}), 'first': v[0]['ts'], 'last': v[-1]['ts'], 'sold': sum(r['sold'] > 0 for r in v), 'live': sum((r['mkt'] or {}).get('v24', 0) >= c['alive'] for r in v)}
        log(' ', g, groups[g])
    assert groups[c['names'][0]]['n'] and c['token'] in {r['t'] for r in out}
    real = next(r for r in out if r['t'] == c['token'])
    return {'token': c['token'], 'dev': real['dev'], 'rows': out, 'at': tm[head], 'mktAt': at, 'hours': hours, 'launches': len(launches), 'groups': groups, 'alive': c['alive']}
