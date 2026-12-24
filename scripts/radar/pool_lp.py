"""What the DEX Screener liquidity does not show: the money really in the pool now, and who took liquidity out.

Owner, 22/12/2026 ("Corrigir o filtro"), after five Base tokens and one Robinhood token passed every check with an empty
pool: the dev added 7.5 ETH, took everything out 1 to 3 minutes later and moved on to the next token, while the public
quote went on showing US$ 30 to 45 thousand.

  1. Real money: the other side of the pool (ETH, USDG, WETH…), read on chain. V4: every position of the pool is added up
     from the ModifyLiquidity events and priced at the current tick; V2 / V3: the balance of the pool. The token's own side
     never counts. Under MIN_REAL_USD = POOL_MONEY_LOW.
  2. Any liquidity taken out of the pool by the dev or a wallet linked to the dev = DEV_REMOVED_LIQUIDITY, for good (the
     owner's rule for sales: one cent is enough). A migration (the same transaction puts it in another pool) is not one.
  3. The dev group still owns an unlocked position with 20% or more of the pool = DEV_CONTROLS_LIQUIDITY.
  4. A wallet of the group opened another pool and took half or more of its own liquidity out = LINKED_TO_RUG.

What cannot be read is never a pass: Unread is raised and the token waits (POOL_UNREAD).
"""
import math
import time

import rpc
from keccak import keccak256, topic

MIN_REAL_USD = 1000
MIN_SHARE = 0.2
LOOKBACK_DAYS = 7              # other pools opened by the group: this long before the launch
MAX_WALLETS = 24               # wallets of the group read for other pools (the dev and its funder come first)
MAX_POOLS = 12
MAX_TXS = 5000                 # PIPEDOG (23/12/2026): 2 601 withdrawals by its many liquidity providers
MODIFY = topic('ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)')
INIT = topic('Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)')
BURN_V2 = topic('Burn(address,uint256,uint256,address)')
BURN_V3 = topic('Burn(address,int24,int24,uint128,uint256,uint256)')
MINT_V2 = topic('Mint(address,uint256,uint256)')
MINT_V3 = topic('Mint(address,address,int24,int24,uint128,uint256,uint256)')
ADDS = {MINT_V2, MINT_V3}
NATIVE = '0x' + '0' * 40
OWNER_OF, BALANCE_OF, DECIMALS = '0x6352211e', '0x70a08231', '0x313ce567'
TOKEN0, TOKEN1, EXTSLOAD, SLOT0 = '0x0dfe1681', '0xd21220a7', '0x1e2eaeaf', '0x3850c7bd'
VIA_ORDER = {'seed': 0, 'funder': 1, 'eth': 2, 'weth': 3, 'usdg': 3, 'sibling': 4, 'token': 5}


class Unread(Exception):
    """The chain did not answer: not a fault of the token, never a pass."""


def _signed(h, bits=256):
    v = int(h, 16)
    return v - (1 << bits) if v >> (bits - 1) else v


def modify(lg):
    d = lg['data'][2:]
    return {'pool': lg['topics'][1].lower(), 'by': rpc.unpad(lg['topics'][2]), 'lo': _signed(d[:64]), 'hi': _signed(d[64:128]),
            'delta': _signed(d[128:192]), 'salt': d[192:256], 'tx': lg['transactionHash'], 'block': int(lg['blockNumber'], 16)}


def positions(events):
    """(manager, salt, lower, upper) -> liquidity still in the pool."""
    out = {}
    for e in events:
        k = (e['by'], e['salt'], e['lo'], e['hi'])
        out[k] = out.get(k, 0) + e['delta']
    return {k: v for k, v in out.items() if v > 0}


def amounts(sqrt_price, pos):
    """(currency0, currency1) the positions hold at this price (Uniswap concentrated liquidity)."""
    a0 = a1 = 0.0
    p = sqrt_price / 2 ** 96
    for (_, _, lo, hi), liq in pos.items():
        s0, s1 = math.pow(1.0001, lo / 2), math.pow(1.0001, hi / 2)
        x = min(max(p, s0), s1)
        a0 += liq * (1 / x - 1 / s1)
        a1 += liq * (x - s0)
    return a0, a1


def _batch(chain, calls, what, fast=True):
    res = rpc.batch(chain, calls, workers=4, fast=fast) if calls else []
    if any(r is None for r in res):
        res = [r if r is not None else rpc.batch(chain, [c], tries=3)[0] for r, c in zip(res, calls)]
    if any(r is None for r in res):
        raise Unread(what)
    return res


def _view(chain, to, data):
    try:
        r = rpc.call(chain, 'eth_call', [{'to': to, 'data': data}, 'latest'], tries=3)
    except Exception as e:  # noqa: BLE001
        raise Unread(f'call {data[:10]}: {str(e)[:60]}') from e
    if not r or r == '0x':
        raise Unread(f'call {data[:10]} empty')
    return r


def _logs(chain, lo, head, topics, address):
    try:
        return rpc.logs(chain, lo, head, topics, address=address, span=10_000_000, workers=4)
    except Exception as e:  # noqa: BLE001
        raise Unread('logs: ' + str(e)[:80]) from e


def signers(chain, hashes):
    hashes = sorted(set(hashes))
    if len(hashes) > MAX_TXS:
        raise Unread('too many liquidity transactions')
    txs = _batch(chain, [('eth_getTransactionByHash', [h]) for h in hashes], 'liquidity transaction')
    return {h: t['from'].lower() for h, t in zip(hashes, txs)}


def moved_pool(receipt, token, pools):
    """True when the liquidity taken out went into another pool in the same transaction (launchpad graduation, range move)."""
    out = into = 0
    adds = False
    for lg in (receipt or {}).get('logs', []):
        t = lg.get('topics') or []
        if not t:
            continue
        if t[0] in ADDS or (t[0] == MODIFY and _signed(lg['data'][130:194]) > 0):
            adds = True
        if t[0] == rpc.TRANSFER and len(t) == 3 and lg['address'].lower() == token:
            v = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
            if rpc.unpad(t[1]) in pools:
                out += v
            if rpc.unpad(t[2]) in pools or adds:
                into += v
    return adds and into >= 0.9 * out


def read(chain, token, pool, price_usd, start, head, manager, stable):
    """State of the token's pool: {'usd': real money, 'removals': [...], 'adders': {...}, 'pos': {...}}."""
    token, pool = token.lower(), pool.lower()
    if len(pool) == 66:
        init = _logs(chain, start, head, [INIT, pool], manager)
        ev = [modify(x) for x in _logs(chain, start, head, [MODIFY, pool], manager)]
        if not init:
            raise Unread('pool older than the launch or not found')
        c0, c1 = rpc.unpad(init[0]['topics'][2]), rpc.unpad(init[0]['topics'][3])
        if token not in (c0, c1):
            raise Unread('pool of another token')
        base = int.from_bytes(keccak256(bytes.fromhex(pool[2:]) + (6).to_bytes(32, 'big')), 'big')
        slot0 = int(_view(chain, manager, EXTSLOAD + hex(base)[2:].rjust(64, '0')), 16)
        sqrt_p = slot0 & ((1 << 160) - 1)
        pos = positions(ev)
        a = amounts(sqrt_p, pos)
        quote, raw = (c1, a[1]) if token == c0 else (c0, a[0])
        p = (sqrt_p / 2 ** 96) ** 2                        # currency1 per currency0, raw units
        per_token = p if token == c0 else (1 / p if p else 0)
        removals = [{'tx': e['tx'], 'block': e['block']} for e in ev if e['delta'] < 0]
        pools = {manager}
    else:
        c0, c1 = rpc.unpad(_view(chain, pool, TOKEN0)), rpc.unpad(_view(chain, pool, TOKEN1))
        quote = c1 if token == c0 else c0
        raw = int(_view(chain, quote, BALANCE_OF + rpc.pad(pool)[2:]), 16)
        ev, pos, pools = [], {}, {pool}
        try:                                               # V3: price at the current tick; V2 has no slot0: the two balances
            sq = int(rpc.call(chain, 'eth_call', [{'to': pool, 'data': SLOT0}, 'latest'], tries=2)[2:66], 16)
            p = (sq / 2 ** 96) ** 2
            per_token = p if token == c0 else (1 / p if p else 0)
        except Exception:  # noqa: BLE001
            mine = int(_view(chain, token, BALANCE_OF + rpc.pad(pool)[2:]), 16)
            per_token = raw / mine if mine else 0
        burns = _logs(chain, start, head, [BURN_V2], pool) + \
            [x for x in _logs(chain, start, head, [BURN_V3], pool) if int(x['data'][2:66], 16) > 0]
        removals = [{'tx': x['transactionHash'], 'block': int(x['blockNumber'], 16)} for x in burns]
    dec = 18 if quote == NATIVE else int(_view(chain, quote, DECIMALS), 16)
    if quote == stable:
        q_usd = 1.0
    elif per_token:
        tdec = int(_view(chain, token, DECIMALS), 16)
        q_usd = price_usd / (per_token * 10 ** (tdec - dec))
    else:
        q_usd = None
    return {'usd': raw / 10 ** dec * q_usd if q_usd else None, 'quote': quote, 'amount': raw / 10 ** dec, 'events': ev, 'pos': pos,
            'removals': removals, 'pools': pools}


def group_removed(chain, token, st, group):
    """Transactions of the group that took liquidity out of the pool of the token (rule 2)."""
    who = signers(chain, [r['tx'] for r in st['removals']])
    mine = {r['tx']: r['block'] for r in st['removals'] if who[r['tx']] in group}
    if not mine:
        return []
    rcs = _batch(chain, [('eth_getTransactionReceipt', [h]) for h in mine], 'removal receipt')
    return [{'tx': h, 'wallet': who[h], 'block': mine[h]} for h, rc in zip(mine, rcs) if not moved_pool(rc, token, st['pools'])]


def group_holds(chain, st, group):
    """Share of the pool in positions the group can still take out (V4: the owner of the position now, rule 3)."""
    total = sum(st['pos'].values())
    if not total:
        return 0.0
    big = sorted(((v, k) for k, v in st['pos'].items() if v / total >= 0.01), key=lambda x: -x[0])[:40]
    calls = [('eth_call', [{'to': k[0], 'data': OWNER_OF + k[1]}, 'latest']) for _, k in big]
    res = rpc.batch(chain, calls, workers=2, tries=2, fast=True) if calls else []      # a revert (not a position manager) = None
    return sum(v for (v, _), r in zip(big, res) if r and len(r) >= 66 and rpc.unpad(r[:66]) in group) / total


def linked_rugs(chain, token, members, start, head, manager, own_pool):
    """Other pools a wallet of the group opened and emptied (rule 4). members: {wallet: {'via': …}} or {wallet: hop}."""
    order = sorted(members, key=lambda a: VIA_ORDER.get((members[a] or {}).get('via') if isinstance(members[a], dict) else 'seed', 9))
    lo = max(0, start - int(LOOKBACK_DAYS * 86400 / rpc.BLOCK_S[chain]))
    posm = POSM[chain]
    found = {}
    order = order[:MAX_WALLETS]
    # Robinhood reads long ranges only with one wallet per query; Base takes the list (its windows are short)
    for ws in ([order] if chain == 'base' else [[w] for w in order]):
        for lg in _logs(chain, lo, head, [rpc.TRANSFER, rpc.pad(NATIVE), [rpc.pad(w) for w in ws] if len(ws) > 1 else rpc.pad(ws[0])], posm):
            found.setdefault(lg['transactionHash'], rpc.unpad(lg['topics'][2]))
    if not found:
        return []
    hashes = list(found)[:80]
    rcs = _batch(chain, [('eth_getTransactionReceipt', [h]) for h in hashes], 'position receipt')
    pools = {}
    for h, rc in zip(hashes, rcs):
        opened = {lg['topics'][1].lower() for lg in rc['logs'] if lg.get('topics') and lg['topics'][0] == INIT}
        for lg in rc['logs']:
            if lg.get('topics') and lg['topics'][0] == MODIFY:
                e = modify(lg)
                if e['pool'] in opened and e['pool'] != own_pool and e['delta'] > 0:
                    pools.setdefault(e['pool'], (found[h], e['block']))
    out = []
    for pid, (w, block) in list(pools.items())[:MAX_POOLS]:
        ev = [modify(x) for x in _logs(chain, block, head, [MODIFY, pid], manager)]
        who = signers(chain, [e['tx'] for e in ev][:MAX_TXS])
        put = sum(e['delta'] for e in ev if e['delta'] > 0 and who.get(e['tx']) == w)
        took = [e for e in ev if e['delta'] < 0 and who.get(e['tx']) == w]
        if put and -sum(e['delta'] for e in took) >= 0.5 * put:
            out.append({'wallet': w, 'pool': pid, 'tx': took[-1]['tx'], 'block': took[-1]['block']})
    return out


def quote_usd(pair):
    """The other side of a DEX Screener pair in US$ (None when it is not given). It can be old: read() has the last word."""
    try:
        q, usd, native = float(pair['liquidity']['quote']), float(pair['priceUsd']), float(pair['priceNative'])
        return round(q * usd / native, 2) if native > 0 else None
    except (KeyError, TypeError, ValueError):
        return None


def new_removals(chain, token, pool, lo, head, manager, group):
    """Liquidity the group took out of the pool in [lo, head] (the live watch)."""
    if len(pool) == 66:
        rows = [modify(x) for x in _logs(chain, lo, head, [MODIFY, pool], manager)]
        rows, pools = [{'tx': e['tx'], 'block': e['block']} for e in rows if e['delta'] < 0], {manager}
    else:
        lgs = _logs(chain, lo, head, [BURN_V2], pool) + [x for x in _logs(chain, lo, head, [BURN_V3], pool) if int(x['data'][2:66], 16) > 0]
        rows, pools = [{'tx': x['transactionHash'], 'block': int(x['blockNumber'], 16)} for x in lgs], {pool}
    return group_removed(chain, token, {'removals': rows, 'pools': pools}, group) if rows else []


def gate_check(chain, token, pool, price_usd, entry, head, manager, stable):
    """Rules 1 to 3 for the hard gate. Fills entry['lp'] (kept in the cache) and returns the reasons."""
    lp = entry.setdefault('lp', {})
    lp['pool'] = pool.lower()
    if lp.get('out'):                                      # taken out once = out for good
        return ['DEV_REMOVED_LIQUIDITY']
    group = set((entry.get('scan') or {}).get('cluster') or {}) | set((entry.get('deep') or {}).get('members') or {})
    try:
        st = read(chain, token, pool, price_usd or 0, max(0, entry['mint']['block'] - 3000), head, manager, stable)
        out = group_removed(chain, token, st, group) if st['removals'] else []
        holds = group_holds(chain, st, group) if not out else 0
    except Unread as e:
        lp['why'] = str(e)[:100]
        return ['POOL_UNREAD']
    lp.pop('why', None)
    lp.update(usd=round(st['usd'], 2) if st['usd'] is not None else None, at=int(time.time()))
    reasons = []
    if out:
        lp['out'] = out[:5]
        reasons.append('DEV_REMOVED_LIQUIDITY')
    if holds >= MIN_SHARE:
        reasons.append('DEV_CONTROLS_LIQUIDITY')
    if st['usd'] is not None and st['usd'] < MIN_REAL_USD or st['usd'] is None and not st['amount']:
        reasons.append('POOL_MONEY_LOW')
    return reasons


def deep_check(chain, token, entry, members, head, manager):
    """Rules 2 and 4 with the wallets linked to the dev: rows in the shape of deep_dev's `sold` (via 'lp' or 'rug').
    Raises Unread."""
    pool, start = (entry.get('lp') or {}).get('pool'), entry['mint']['block']
    if not pool:
        return []
    out = new_removals(chain, token, pool, max(0, start - 3000), head, manager, set(members))
    if out:
        return [{'wallet': x['wallet'], 'via': 'lp', 'tx': x['tx'], 'block': x['block'], 'raw': '0'} for x in out]
    return [{'wallet': x['wallet'], 'via': 'rug', 'tx': x['tx'], 'block': x['block'], 'raw': '0', 'pool': x['pool']}
            for x in linked_rugs(chain, token, members, start, head, manager, pool)]


POSM = {'robinhood': '0x58daec3116aae6d93017baaea7749052e8a04fa7', 'base': '0x7c5f5a4bbd8fd63184577525326123b519429bdc'}
