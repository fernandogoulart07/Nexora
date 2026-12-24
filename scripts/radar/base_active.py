"""What the most active Base wallets are buying (owner, 23/12/2026: "analise somente as wallets da base, as que tiverem mais
movimentacao deverao ser priorizadas, com isso pegue os melhores tokens").

The wallets are the ones base_wallets.py already studied. Activity = transactions signed in the last DAYS days (the nonce
now minus the nonce then: two calls per wallet). Then every one of those transactions is read (sender + nonce, receipt)
and gives the real buys and sells: the wallet signed it, the receipt has a DEX swap and the token went in or out.
Robots are left out, and wallets that enter together (syncWith) count as ONE buyer. Wallets that buy the same tokens as each
other (SAME_SHARE of the longer list, SAME_MIN tokens or more) are one group too, and a group of FARM or more wallets is a
farm (cabal rule): it stays out. On 23/12/2026 a single one had 67 of the 118 wallets, and was most of the "activity".

Uso: NEXORA_CACHE=PASTA python3 scripts/radar/base_active.py     (~2 min)
Saída: $NEXORA_CACHE/base/active.json, lido pelo base_tokens.py (wallets por atividade, tokens por força de compra).
"""
import itertools
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rpc  # noqa: E402
import base_wallets as bw  # noqa: E402
import wallets_v3  # noqa: E402

DAYS = 7
SCORES = bw.ROOT / 'data/nexora_wallet_scores_base.json'
ROBOT = ('BOT_HIGH_FREQUENCY', 'LAUNCH_SNIPER')
SAME_SHARE, SAME_MIN, FARM = 0.6, 8, 4
CHUNK = 1000                    # transactions read (and saved) at a time
SWAPS = bw.KEEP - {bw.T_TRANSFER}
QUOTES = {bw.WETH, bw.USDC}


def groups(wallets, bought):
    """wallet -> one name per group: known to enter together, or buying the same tokens."""
    root = {w['address']: w['address'] for w in wallets}

    def find(a):
        while root[a] != a:
            a = root[a]
        return a
    for w in wallets:
        for o in w.get('syncWith') or []:
            if o in root:
                root[find(o)] = find(w['address'])
    for a, b in itertools.combinations(sorted(bought), 2):
        same = len(bought[a] & bought[b])
        if same >= SAME_MIN and same >= SAME_SHARE * max(len(bought[a]), len(bought[b])):
            root[find(a)] = find(b)
    return {a: find(a) for a in root}


def batch(calls, size=40):
    """rpc.batch, asking again only for what did not come."""
    out = rpc.batch(bw.CHAIN, calls, size=size, workers=6)
    for _ in range(3):
        miss = [i for i, r in enumerate(out) if r is None]
        if not miss:
            break
        for i, r in zip(miss, rpc.batch(bw.CHAIN, [calls[i] for i in miss], size=size, workers=4)):
            out[i] = r
    return out


def trade(t, r):
    """What a swap moved in the wallet that signed it: [block, ETH sent, {token: net amount}]. 0 = not a swap."""
    if r.get('status') != '0x1' or not any(g['topics'] and g['topics'][0] in SWAPS for g in r['logs']):
        return 0
    w, moved = t['from'].lower(), defaultdict(int)
    for g in r['logs']:
        if len(g['topics']) == 3 and g['topics'][0] == bw.T_TRANSFER and g['data'] not in ('0x', ''):
            a, amt = g['address'].lower(), int(g['data'], 16)
            moved[a] += amt * ((rpc.unpad(g['topics'][2]) == w) - (rpc.unpad(g['topics'][1]) == w))
    return [int(r['blockNumber'], 16), int(t.get('value') or '0x0', 16), {a: d for a, d in moved.items() if d}]


def main(deadline=None):
    """True when everything was read. Past `deadline` it stops, keeps what it read (active_tx.json) and goes on next time."""
    clock = bw.Clock()
    scores = json.loads(SCORES.read_text())
    rows = scores['wallets']
    kept = {w['address'] for w in wallets_v3.kept_wallets(scores)}
    then = clock.head - int(DAYS * 86400 / bw.BLOCK_S)
    res = batch([('eth_getTransactionCount', [w['address'], hex(b)]) for w in rows for b in (then, clock.head)], 50)
    known = groups(rows, {})                                # farms the last study already found: not worth reading again
    count = Counter(known.values())
    wallets, want = [], []
    for k, w in enumerate(rows):
        a, b = res[2 * k], res[2 * k + 1]
        if a is None or b is None:
            bw.log('  nonce unread', w['address'])
            continue
        n0, n1 = int(a, 16), int(b, 16)
        robot = any(r in ROBOT for r in w['reasons']) or n1 - n0 > bw.BOT_TXS
        wallets.append({'w': w['address'], 'txs': n1 - n0, 'score': w['score'], 'status': w['status'], 'robot': robot,
                        'kept': w['address'] in kept})
        if not robot and count[known[w['address']]] < FARM:
            want += [(w['address'], n) for n in range(n0, n1)]
    wallets.sort(key=lambda x: -x['txs'])
    txs_of = {x['w']: x['txs'] for x in wallets}
    bw.log('wallets', len(wallets), 'active', sum(x['txs'] > 0 for x in wallets), 'transactions to read', len(want))
    # A transaction never changes: only the new ones are read (base_live.py runs this again and again).
    old = bw.load('active_tx.json') or {}
    seen = {k: old[k] for k in (f'{w}:{n}' for w, n in want) if k in old}
    new = [(w, n) for w, n in want if f'{w}:{n}' not in seen]
    kept_before, unread = len(seen), 0
    for i in range(0, len(new), CHUNK):
        if deadline and time.time() > deadline:
            bw.log('time is up: read', i, 'of', len(new), 'new transactions; the rest goes on next time')
            return False
        part = new[i:i + CHUNK]
        got = batch([('eth_getTransactionBySenderAndNonce', [w, hex(n)]) for w, n in part], 50)
        txs = [(f'{w}:{n}', t) for (w, n), t in zip(part, got) if t and t.get('hash')]
        rcs = batch([('eth_getTransactionReceipt', [t['hash']]) for _, t in txs])
        unread += len(part) - len(txs) + sum(r is None for r in rcs)
        for (k, t), r in zip(txs, rcs):
            if r:
                seen[k] = trade(t, r)
        bw.save('active_tx.json', seen)
    bw.log('new transactions', len(new), 'kept from before', kept_before, 'not read', unread)
    tokens = defaultdict(dict)
    for k, x in seen.items():
        if not x:
            continue
        w, (block, value, moved) = k.split(':')[0], x
        at = clock.ts(block)
        for a, d in moved.items():
            if not d or a in QUOTES:
                continue
            p = tokens[a].setdefault(w, {'buys': 0, 'sells': 0, 'in': 0, 'out': 0, 'eth': 0.0, 'usdc': 0.0, 'last': 0})
            if d > 0:
                p['buys'] += 1
                p['in'] += d
                p['last'] = max(p['last'], round(at))
                p['eth'] += value / 1e18 - min(0, moved.get(bw.WETH, 0)) / 1e18
                p['usdc'] -= min(0, moved.get(bw.USDC, 0)) / 1e6
            else:
                p['sells'] += 1
                p['out'] -= d
    bought = defaultdict(set)
    for a, ws in tokens.items():
        for w, p in ws.items():
            if p['buys']:
                bought[w].add(a)
    group = groups(rows, bought)
    size = Counter(group.values())
    for x in wallets:
        x['group'], x['farm'] = group[x['w']], size[group[x['w']]] >= FARM
    farm = {x['w'] for x in wallets if x['farm']}
    bw.log('farms', sorted((n for n in size.values() if n >= FARM), reverse=True), 'wallets left', sum(not x['farm'] and not x['robot'] for x in wallets))
    now, out = clock.head_ts, []
    for a, ws in tokens.items():
        by = {}
        for w, p in ws.items():
            if not p['buys'] or w in farm:
                continue
            holds = p['out'] < 0.9 * p['in']
            fresh = max(0.0, 1 - (now - p['last']) / (DAYS * 86400))
            pull = math.log10(1 + txs_of[w]) * (1.5 if w in kept else 1) * (0.3 + fresh) * (1 if holds else 0.35)
            by[group[w]] = max(by.get(group[w], 0), pull)          # wallets that enter together = one buyer
        if by:
            out.append({'token': a, 'pull': round(sum(by.values()), 3), 'buyers': len(by),
                        'wallets': {w: {**{k: p[k] for k in ('buys', 'sells', 'last')}, 'eth': round(p['eth'], 5), 'usdc': round(p['usdc'], 2),
                                        'holds': p['out'] < 0.9 * p['in']} for w, p in ws.items() if p['buys'] and w not in farm}})
    out.sort(key=lambda x: -x['pull'])
    bw.save('active.json', {'at': now, 'days': DAYS, 'unread': unread, 'wallets': wallets, 'tokens': out})
    bw.log('tokens bought', len(out), 'by 2+ independent wallets', sum(x['buyers'] > 1 for x in out))
    return True


if __name__ == '__main__':
    t0 = time.time()
    main()
    bw.log('seconds', round(time.time() - t0))
