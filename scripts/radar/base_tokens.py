"""Base tokens for the map (owner, 21/12/2026): the same hard gate and deep dev check as Robinhood, on Base.

The engines are the Robinhood ones (token_gate.py, deep_dev.py, token_radar.py), run with the Base constants:
WETH / USDC / Uniswap V4 PoolManager of Base, GoPlus chain 8453, GeckoTerminal and DEX Screener network `base`,
Aerodrome swaps counted as swaps, and the limits of the public Base node (publicnode: eth_getLogs only with a contract
address, 50 000 blocks per query, ~28 days of logs). What changes:

  * First mint: searched from 3 days before the pool was created (the node keeps ~28 days of logs). A token older than
    the log history has no verifiable dev and fails (DEV_UNKNOWN), like any check that cannot run (fail closed).
  * Deep dev check without reading every block (Base blocks are full): the transactions the dev cluster signed in the
    window (3 h before to 1 h after the first mint) come from the nonce (eth_getTransactionCount at the window edges,
    then eth_getTransactionBySenderAndNonce). ETH sent by a member to a wallet = a side wallet, two hops, services out
    (1 000+ transactions or more than 10 recipients in the window). The dev's funder is the wallet that sent the dev its
    first ETH (binary search on the archive balance) when that was at most 4 days before the launch; then its
    siblings in the window. WETH / USDC sent by members to wallets over the token's life, the token passed on by a
    member (one hop), and any sale by a member (swap in the transaction, or paid in WETH / USDC) = the token is out.
  * Candidates: the tokens the Base wallets of the map traded (base_wallets.py) plus the Base discovery list, with a
    value up to US$ 1 million (owner's asymmetry rule).

  * Order (owner, 23/12/2026): the tokens the most active wallets are buying come first (base_active.py), and each one is
    read starting from the dev. Dev, side wallets and pool clean -> contract, real traders and price history. A dev with
    something wrong stops the analysis there (the reasons say what). Every check of the hard gate still has to pass.

Limits (same as Robinhood, plus): ETH moved inside a contract call is not seen; the dev's funder is only the first
one; a token launched by a shared deployer (Clanker, Zora, Bankr, Flaunch… the signer launches many tokens) has no
identifiable dev and fails.

Uso: NEXORA_CACHE=PASTA python3 scripts/radar/base_tokens.py [0xTOKEN para diagnóstico]
Saída: data/nexora_token_radar_base.json, data/nexora_token_gate_base.json (cache, não público) e
data/nexora_deep_watch_base.json (carteiras ligadas ao dev que o watch.py vigia)
"""
import concurrent.futures as cf
import hashlib
import json
import math
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rpc  # noqa: E402
import token_gate  # noqa: E402
import deep_dev  # noqa: E402
import pool_lp  # noqa: E402
import token_radar  # noqa: E402
import base_wallets as bw  # noqa: E402
import wallets_v3  # noqa: E402

ROOT = token_gate.ROOT
CHAIN = 'base'
OUT = ROOT / 'data/nexora_token_radar_base.json'
WATCH_FILE = ROOT / 'data/nexora_deep_watch_base.json'
SCORES = ROOT / 'data/nexora_wallet_scores_base.json'
MAX_CANDIDATES = 400
PARALLEL = 3
FUNDER_DAYS = 4
NOT_READ = 'NOT_READ_YET'
MAX_SENDS = 300                 # a seed that signed more than this in the window is a service, not a dev

# ---------------------------------------------------------------- the Base constants for the shared engines
token_gate.CHAIN, token_gate.CHAIN_ID = CHAIN, 8453
token_gate.CACHE_FILE = ROOT / 'data/nexora_token_gate_base.json'
token_gate.WETH, token_gate.USDG, token_gate.POOL_MANAGER = bw.WETH, bw.USDC, bw.POOL_MANAGER
token_gate.SWAPS = set(token_gate.SWAPS) | {bw.T_SWAP_AERO}
# Owner, 23/12/2026 ("Aceitar 24 horas"): on Base up to a day without a buy never rejects a token, slow market or not (the
# last hour took out $AIGO with US$ 61 thousand of volume in the day). The page has the same rule (nxV3Slow).
token_gate.market_slow = lambda: True
deep_dev.CHAIN = CHAIN
deep_dev.TOKEN_SPAN = deep_dev.LIST_SPAN = bw.SPAN
token_radar.CHAIN = CHAIN
_CLOCK = {}
_logs = rpc.logs


def clock():
    if not _CLOCK:
        c = bw.Clock()
        _CLOCK.update(head=c.head, ts=c.head_ts, oldest=c.oldest)
    return _CLOCK


def block_of(ts):
    c = clock()
    return max(0, c['head'] - int(round((c['ts'] - ts) / bw.BLOCK_S)))


def base_logs(chain, start, end, topics, address=None, span=None, workers=4, progress=None):
    """rpc.logs within what the public Base node serves: 50 000 blocks per query, the last ~28 days."""
    if chain == CHAIN:
        span = min(span or bw.SPAN, bw.SPAN)
        start = max(start, clock()['oldest'])
        if start > end:
            return []
        if address and end - start > KEEP_FROM:
            return kept_logs(start, end, topics, address, span, workers)
    return _logs(chain, start, end, topics, address=address, span=span, workers=workers, progress=progress)


# Logs of old blocks never change, and base_live.py asks for the same ones again and again (the life of the token, for the
# dev, his side wallets, the pool and the map). On the GitHub runner the public node is so slow that one dev took up to
# 13 minutes per reading (23/12/2026). Each query is kept on disk up to KEEP_BACK blocks from the head: only what came later
# is read again. The answer is the same as reading everything.
KEEP_FROM = 200_000             # shorter queries are not kept
KEEP_BACK = 600                 # ~2 minutes: the newest blocks could still change
LOGS_DIR = bw.CACHE / 'logs'


def kept_logs(start, end, topics, address, span, workers=4):
    name = hashlib.sha256(json.dumps([address, topics]).encode()).hexdigest()[:32]
    path, old = LOGS_DIR / f'{name}.json', None
    try:
        old = json.loads(path.read_text())
    except (OSError, ValueError):
        pass
    if old and not (old['lo'] <= start <= old['hi']):
        old = None
    lo = old['hi'] + 1 if old else start
    new = _logs(CHAIN, lo, end, topics, address=address, span=span, workers=workers) if lo <= end else []
    rows = (old['logs'] if old else []) + new
    upto = max(end - KEEP_BACK, old['hi'] if old else 0)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f'.{threading.get_ident()}.tmp')
    tmp.write_text(json.dumps({'lo': old['lo'] if old else start, 'hi': upto,
                               'logs': [x for x in rows if int(x['blockNumber'], 16) <= upto]}, separators=(',', ':')))
    tmp.replace(path)                                 # also marks it as used today
    return [x for x in rows if start <= int(x['blockNumber'], 16) <= end]


def drop_old_logs(days=2):
    for f in LOGS_DIR.glob('*') if LOGS_DIR.exists() else []:
        if time.time() - f.stat().st_mtime > days * 86400:
            f.unlink(missing_ok=True)


rpc.logs = base_logs
BORN = {}                       # token -> pool creation time (DEX Screener / GeckoTerminal)


def first_mint(token, head):
    """The first mint of the token, searched forward from 3 days before its pool was created."""
    born = BORN.get(token)
    c = clock()
    if not born:
        # DEX Screener gives no age for some pools (YB, 23/12/2026). Searched from the start of the history, and only when the
        # token did not exist there yet: otherwise a later mint would pass as the first one, with the wrong dev.
        if rpc.call(CHAIN, 'eth_getCode', [token, hex(c['oldest'] + 432_000)]) not in ('0x', '0x0'):
            return None
        born = c['ts'] - (head - c['oldest']) * bw.BLOCK_S + 4 * 86400
    if block_of(born) <= c['oldest']:
        return None                                   # the pool is older than the history the node keeps: so is the mint
    lo = max(c['oldest'], block_of(born - 3 * 86400))
    zero = rpc.pad('0x' + '0' * 40)
    step = bw.SPAN * 8
    for a in range(lo, head + 1, step):
        ms = _logs(CHAIN, a, min(head, a + step - 1), [rpc.TRANSFER, zero], address=token, span=bw.SPAN, workers=8)
        if ms:
            ms.sort(key=lambda m: (int(m['blockNumber'], 16), int(m['logIndex'], 16)))
            m = ms[0]
            if int(m['blockNumber'], 16) <= c['oldest'] + 10:
                return None                           # the mint may be older than the history the node keeps
            tx = rpc.call(CHAIN, 'eth_getTransactionByHash', [m['transactionHash']])
            return {'block': int(m['blockNumber'], 16), 'tx': m['transactionHash'], 'signer': tx['from'].lower(),
                    'to': rpc.unpad(m['topics'][2]), 'factory': (tx.get('to') or '').lower() or None}
    return None


token_gate.first_mint = first_mint


# ---------------------------------------------------------------- deep dev check by nonce
class Incomplete(Exception):
    pass


def used_by_authorization(a, n, lo, hi):
    """True when nonce n of this wallet was spent by an EIP-7702 authorization (it made the wallet a smart account) and not
    by a transaction: the block where the nonce went up holds no transaction of the wallet with it, and does hold an
    authorization with that nonce. Read on chain; anything else stays unread (the token does not pass)."""
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if int(rpc.call(CHAIN, 'eth_getTransactionCount', [a, hex(mid)]), 16) > n:
            hi = mid
        else:
            lo = mid
    txs = (rpc.call(CHAIN, 'eth_getBlockByNumber', [hex(hi), True]) or {}).get('transactions') or []
    if any(t['from'].lower() == a and int(t['nonce'], 16) == n for t in txs):
        return False
    return any(int(x['nonce'], 16) == n for t in txs for x in t.get('authorizationList') or [])


def sends(addresses, lo, hi):
    """Transactions each address signed in [lo, hi]: {address: [(block, from, to, value_hex, hash)]} (None = too many)."""
    addresses = sorted(set(addresses))
    calls = [c for a in addresses for c in (('eth_getTransactionCount', [a, hex(lo)]), ('eth_getTransactionCount', [a, hex(hi)]))]
    res = rpc.batch(CHAIN, calls, size=50, workers=6)
    if any(r is None for r in res):
        raise Incomplete('nonce at the window edges failed')
    want, out = [], {}
    for k, a in enumerate(addresses):
        n0, n1 = int(res[2 * k], 16), int(res[2 * k + 1], 16)
        if n1 - n0 > MAX_SENDS:
            out[a] = None
            continue
        out[a] = []
        want += [(a, n) for n in range(n0, n1)]
    got = rpc.batch(CHAIN, [('eth_getTransactionBySenderAndNonce', [a, hex(n)]) for a, n in want], size=50, workers=6)
    for (a, n), t in zip(want, got):
        if t is None:
            if used_by_authorization(a, n, lo, hi):
                continue
            raise Incomplete('transaction by nonce missing')
        out[a].append((int(t['blockNumber'], 16), a, (t.get('to') or '').lower(), t.get('value') or '0x0', t['hash']))
    return out


def base_cluster(seeds, dev, lo, hi, mint_block, infra):
    members = {a: {'via': 'seed', 'hop': hop} for a, hop in seeds.items()}
    frontier = list(seeds)
    sent = {}
    for hop in range(1, deep_dev.ETH_HOPS + 1):
        todo = [m for m in frontier if m not in sent]
        sent.update(sends(todo, lo, hi) if todo else {})
        cands = {}
        for m in frontier:
            for b, f, t, v, h in sent.get(m) or []:
                if int(v, 16) >= deep_dev.DUST_WEI and t and t not in members and t not in infra and t not in token_gate.BURN:
                    cands.setdefault(t, {'via': 'eth', 'from': m, 'hop': hop, 'tx': h, 'block': b, 'eth': round(int(v, 16) / 1e18, 6)})
        kinds = deep_dev._kinds(cands)
        eoas = [t for t in cands if kinds.get(t) == 'eoa']
        nonces = deep_dev._nonces(eoas) if eoas else {}
        theirs = sends(eoas, lo, hi) if eoas else {}
        sent.update(theirs)
        frontier = []
        for t in eoas:
            s = theirs.get(t)
            fan = {x[2] for x in s or []}
            if nonces.get(t, 0) >= deep_dev.SERVICE_NONCE or s is None or len(fan) > deep_dev.SERVICE_FANOUT:
                infra.add(t)
                continue
            members[t] = cands[t]
            frontier.append(t)
        if len(members) > deep_dev.MAX_MEMBERS:
            return members, []
    services = []
    f = bw.first_funders([dev], clock()['head']).get(dev) or {}
    fr = f.get('from')
    if fr and fr not in members and fr not in infra and f.get('block') and f['block'] >= mint_block - FUNDER_DAYS * 86400 * 5:
        s = sends([fr], lo, hi).get(fr)
        fan = {x[2] for x in s or []}
        if f.get('funderKind') != 'eoa' or (f.get('funderNonce') or 0) >= deep_dev.SERVICE_NONCE or s is None or len(fan) > deep_dev.SERVICE_FANOUT:
            services.append(fr)
        else:
            members[fr] = {'via': 'funder', 'from': dev, 'hop': 1, 'block': f['block']}
            sib = {}
            for b, _f, t, v, h in s:
                if int(v, 16) >= deep_dev.DUST_WEI and t and t not in members and t not in infra and t not in token_gate.BURN:
                    sib.setdefault(t, {'via': 'sibling', 'from': fr, 'hop': 2, 'tx': h, 'block': b, 'eth': round(int(v, 16) / 1e18, 6)})
            sk = deep_dev._kinds(sib)
            for t, info in sib.items():
                if sk.get(t) == 'eoa':
                    members[t] = info
    return members, services


def member_logs(token, members, start, head):
    """Transfers of the token from or to the members (topic lists), oldest first."""
    padded = [rpc.pad(a) for a in members]
    out = []
    for i in range(0, len(padded), 200):
        part = padded[i:i + 200]
        out += base_logs(CHAIN, start, head, [rpc.TRANSFER, part], address=token, workers=6)
        out += base_logs(CHAIN, start, head, [rpc.TRANSFER, None, part], address=token, workers=6)
    uniq = {(lg['transactionHash'], lg['logIndex']): lg for lg in out}
    return sorted(uniq.values(), key=lambda m: (int(m['blockNumber'], 16), int(m['logIndex'], 16)))


def deep_check(token, entry, head, prev=None):
    prev = prev if prev and prev.get('v') == deep_dev.VERSION else None
    if prev and prev.get('status') == 'SOLD':
        return prev
    mint = entry.get('mint')
    seeds = dict((entry.get('scan') or {}).get('cluster') or {})
    if not mint or not seeds:
        return {'v': deep_dev.VERSION, 'status': 'ERROR', 'why': 'no dev (mint or cluster unknown)', 'checkedAt': int(time.time())}
    infra = {token, bw.POOL_MANAGER, bw.WETH, bw.USDC, (mint.get('factory') or ''), (mint.get('to') or '')}
    t0 = time.time()
    try:
        if prev and prev.get('status') in ('CLEAN', 'TOO_WIDE'):
            members, lo_hi, services = prev['members'], prev['window'], prev.get('services', [])
        else:
            lo = max(clock()['oldest'], mint['block'] - int(deep_dev.PRE_HOURS * 3600 / bw.BLOCK_S))
            hi = min(head, mint['block'] + int(deep_dev.POST_HOURS * 3600 / bw.BLOCK_S))
            members, services = base_cluster(seeds, mint['signer'], lo, hi, mint['block'], infra)
            lo_hi = [lo, hi]
        if len(members) > deep_dev.MAX_MEMBERS:
            return {'v': deep_dev.VERSION, 'status': 'TOO_WIDE', 'window': lo_hi, 'members': members, 'services': services,
                    'checkedTo': head, 'checkedAt': int(time.time())}
        members.update(deep_dev.erc20_funding(members, mint['block'], head, infra))
        logs = member_logs(token, members, mint['block'], head)
        more = deep_dev.follow_tokens(members, logs, infra)
        if more:
            members.update(more)
            logs = member_logs(token, members, mint['block'], head)
        if len(members) > deep_dev.MAX_MEMBERS:
            return {'v': deep_dev.VERSION, 'status': 'TOO_WIDE', 'window': lo_hi, 'members': members, 'services': services,
                    'checkedTo': head, 'checkedAt': int(time.time())}
        sold = deep_dev.sales(members, logs, mint['tx'], infra)
        if not sold:
            sold = pool_lp.deep_check(CHAIN, token, entry, members, head, bw.POOL_MANAGER)
        total = deep_dev.supply(token)
        bal = deep_dev.balances(members, logs)
        linked = {a: m for a, m in members.items() if m['via'] != 'seed'}
        hold = sum(max(0, bal[a]) for a in members)
        return {
            'v': deep_dev.VERSION, 'status': 'SOLD' if sold else 'CLEAN', 'window': lo_hi, 'members': members, 'services': services,
            'sold': sold[:10], 'linked': len(linked),
            'byVia': {k: sum(1 for m in linked.values() if m['via'] == k) for k in ('eth', 'funder', 'sibling', 'weth', 'usdg', 'token')},
            'holdPct': round(100 * hold / total, 3) if total else None,
            'checkedTo': head, 'checkedAt': int(time.time()), 'secs': round(time.time() - t0), 'method': 'nonce',
        }
    except (Incomplete, deep_dev.Incomplete) as e:
        return {'v': deep_dev.VERSION, 'status': 'ERROR', 'why': str(e)[:160], 'checkedAt': int(time.time())}
    except Exception as e:  # noqa: BLE001
        return {'v': deep_dev.VERSION, 'status': 'ERROR', 'why': f'{type(e).__name__}: {str(e)[:150]}', 'checkedAt': int(time.time())}


def each(fn, rows):
    """A few tokens at a time (each one already reads with 4 to 8 connections of its own)."""
    with cf.ThreadPoolExecutor(PARALLEL) as pool:
        return list(pool.map(fn, rows))


def dev_first(rows, policy, now, head, deadline=None):
    """The hard gate and the deep dev check, starting from the dev: the rest is only read for a token whose dev is clean.
    Past `deadline` no other token is started: the ones left get NOT_READ_YET (base_live.py reads them next time)."""
    late = lambda: bool(deadline) and time.time() > deadline
    cache = token_gate.load_cache()
    token_gate.mark_slow(rows)
    for r in rows:
        r['gateReasons'] = token_gate.market_reasons(r, policy)
    live = [r for r in rows if not r['gateReasons']]
    deep_dev.log('gate: market ok', len(live), 'of', len(rows))
    for r in live:
        cache['tokens'].setdefault(r['token'], {})

    def mint(r):
        e = cache['tokens'][r['token']]
        if not e.get('mint') and not late():
            try:
                e['mint'] = first_mint(r['token'], head)
            except Exception as err:  # noqa: BLE001
                deep_dev.log('  mint lookup failed', r['symbol'], str(err)[:120])
    each(mint, live)
    deployers = Counter(e['mint']['signer'] for e in cache['tokens'].values() if e.get('mint'))
    gps = {r['token']: None if late() else token_gate.goplus(r['token']) for r in live}          # also names the creator and the owner

    def dev(r):
        """1. The dev, the wallets linked to him and the pool."""
        tok, t0 = r['token'], time.time()
        if late():
            return [NOT_READ]
        try:
            why, entry = token_gate.dev_check(tok, gps[tok], head, cache, deployers)
            if entry.get('mint') and not why:
                why = pool_lp.gate_check(CHAIN, tok, r['pool'], r.get('priceUsd'), entry, head, token_gate.POOL_MANAGER, token_gate.USDG)
            if entry.get('mint') and not why:
                d = entry['deep'] = deep_check(tok, entry, head, entry.get('deep'))
                r['deep'] = deep_dev.summary(d)
                bad = deep_dev.reason(d) or ('DEEP_CHECK_' + d['status'] if d['status'] != 'CLEAN' else None)
                why = [bad] if bad else []
        except Exception as e:  # noqa: BLE001
            why, entry = ['DEV_CHECK_FAILED'], cache['tokens'][tok]
            deep_dev.log('  dev check failed', r['symbol'], str(e)[:120])
        cache['tokens'][tok]['tried'] = int(time.time())
        deep_dev.log(f"  dev {r['symbol']:<12} {'CLEAN' if not why else ' '.join(why)} ({time.time() - t0:.0f}s)")
        return list(why)
    devs = each(dev, live)
    token_gate.save_cache(cache)
    for r, why in zip(live, devs):
        tok = r['token']
        entry, gp = cache['tokens'][tok], gps[tok]
        cluster, tr = set((entry.get('scan') or {}).get('cluster') or {}), None
        reasons = why if NOT_READ in why else why + token_gate.goplus_reasons(gp)
        if not reasons:                                            # 2. dev and contract fine: traders and price history
            tr = token_gate.trades(r['pool'], now)
            if tr is None:
                reasons.append('TRADES_UNAVAILABLE')
            else:
                idle = token_gate.SLOW_IDLE_MIN if r.get('slow') else token_gate.MAX_IDLE_MIN
                if not tr['last'] or now - tr['last'] > idle * 60:
                    reasons.append('NO_TRADES_LAST_60_MIN')
                others = [t for t in tr['rows'] if t['from'] not in cluster]
                if len({t['from'] for t in others if t['kind'] == 'sell'}) < token_gate.MIN_SELLERS:
                    reasons.append('FEW_INDEPENDENT_SELLERS')
                if len({t['from'] for t in others}) < token_gate.MIN_TRADERS:
                    reasons.append('FEW_TRADERS')
                if any(t['kind'] == 'sell' and t['from'] in cluster for t in tr['rows']):
                    reasons.append('DEV_SOLD')
                    entry['devStatus'] = 'SOLD'
            c = token_radar.candles(r['pool'])
            recent = [x for x in c if x[0] >= now - 72 * 3600] or c
            highs = sorted(x[2] for x in recent)
            top = highs[-2] if len(highs) >= 2 else highs[-1] if highs else None
            if top:
                r['high72h'], r['drawdownPct'] = top, round(100 * (1 - c[-1][4] / top), 1)
                if r['drawdownPct'] >= policy['thresholds']['max_drawdown_pct']:
                    reasons.append('DRAWDOWN_ABOVE_MAX')
            else:
                reasons.append('DRAWDOWN_UNREAD')
        r['gateReasons'] = sorted(set(reasons))
        r['gate'] = token_gate.summary(entry, gp, tr, cluster)
    token_gate.save_cache(cache)


def age_from_mint(rows, now):
    """A pool with no age on DEX Screener takes the age of its token, from the first mint."""
    cache, c = token_gate.load_cache()['tokens'], clock()
    for r in rows:
        mint = (cache.get(r['token']) or {}).get('mint')
        if not r['createdAt'] and mint:
            r['createdAt'] = int(c['ts'] - (c['head'] - mint['block']) * bw.BLOCK_S)
            if now - r['createdAt'] <= 48 * 3600:
                r['categories'] = ['NEW'] + r['categories']


def write_watch(rows):
    """Clean tokens and the wallets linked to their dev, for the live veto (watch.py base_veto)."""
    cache, out = token_gate.load_cache()['tokens'], []
    for r in rows:
        e = cache.get(r['token']) or {}
        d = e.get('deep') or {}
        if r['status'] == 'QUARANTINE' and d.get('status') == 'CLEAN':
            out.append({'token': r['token'], 'symbol': r['symbol'], 'members': sorted(d['members']), 'from': d['checkedTo'],
                        'mintTx': (e.get('mint') or {}).get('tx'), 'pool': r['pool']})
    WATCH_FILE.write_text(json.dumps({'version': 1, 'chain': CHAIN, 'builtAt': int(time.time()),
                                      'fromBlock': min((t['from'] for t in out), default=0), 'tokens': out}, separators=(',', ':')) + '\n')
    return len(out)


# ---------------------------------------------------------------- radar rows
def main(only=None, also=(), skip=(), since=0, deadline=None):
    """only: read just these tokens, in this order (the dev check of the list, base_live.py). also: tokens always read again.
    skip: tokens read apart. since: leave out what was already read after this time (a search that goes on where it stopped)."""
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    th = policy['thresholds']
    holds = {h['token_address'].lower() for h in policy.get('honeypot_holds', [])}
    now = time.time()
    scores = json.loads(SCORES.read_text())
    kept = wallets_v3.kept_wallets(scores)
    weight = {w['address']: w['score'] for w in kept}
    buyers, holders, own = {}, {}, set()
    for w in kept:
        ps = [p for p in w.get('positions', []) if wallets_v3.ADDRESS.fullmatch(p['token'])]
        for p in ps:
            if p['buys'] and p.get('firstBuyAt') and now - p['firstBuyAt'] <= 7 * 86400:
                buyers.setdefault(p['token'], []).append({'wallet': w['address'], 'score': w['score'], 'at': p['firstBuyAt'],
                                                         'usd': p['buyUsd'], 'tx': p['firstTx'], 'sold': p['sells'] > 0})
            if p['openQty'] > 0 and (p.get('openUsd') or 0) >= 20:
                holders.setdefault(p['token'], []).append({'wallet': w['address'], 'qty': p['openQty']})
        ps = [p for p in ps if p['buyUsd'] >= wallets_v3.MIN_POSITION_USD or (p.get('openUsd') or 0) >= wallets_v3.MIN_POSITION_USD]
        ps.sort(key=lambda p: -wallets_v3.position_weight(p, now))
        own |= {p['token'] for p in ps[:wallets_v3.PER_WALLET]}
    # Robinhood wallets of the map that also traded these Base tokens (the same address works on every EVM chain)
    cross = scores.get('crossChain') or {}
    for w, ps in cross.items():
        for p in ps:
            if p['buyUsd'] >= wallets_v3.MIN_POSITION_USD or (p.get('openUsd') or 0) >= wallets_v3.MIN_POSITION_USD:
                own.add(p['token'])
    disc = bw.load('discover.json') or {'tokens': []}
    listed = {r['token'] for r in disc['tokens'] if (r.get('fdv') or 0) <= token_gate.MAX_FDV * 1.5}
    act = {t['token']: t for t in (bw.load('active.json') or {'tokens': []})['tokens']}      # base_active.py
    try:                                             # what is on the site now is always read again
        before = {r['token'] for r in json.loads(OUT.read_text())['tokens'] if r['status'] == 'QUARANTINE'}
    except (OSError, ValueError):
        before = set()
    cands = sorted(set(buyers) | set(holders) | own | listed | set(act) | before | set(also)) if only is None else sorted(only)
    pairs = token_radar.dex_pairs(cands)
    rows = []
    for tok in cands:
        ps = pairs.get(tok)
        if not ps:
            continue
        p = token_radar.best_pair(ps)
        sym = p['baseToken']['symbol']
        if sym.upper() in token_radar.SKIP_SYMBOLS or sym.upper() in bw.MAJORS or (tok.startswith('0xb2000000000000000000') and tok not in act):
            continue
        fdv, mcap = token_radar.num(p.get('fdv')), token_radar.num(p.get('marketCap'))
        liq = token_radar.num((p.get('liquidity') or {}).get('usd')) or 0
        vol, txn, chg = p.get('volume') or {}, p.get('txns') or {}, p.get('priceChange') or {}
        created = min((q['pairCreatedAt'] for q in ps if q.get('pairCreatedAt')), default=0) / 1000
        BORN[tok] = created
        value = fdv if fdv else mcap
        cats = []
        if now - created <= 48 * 3600:
            cats.append('NEW')
        rows.append({
            'token': tok, 'symbol': sym[:20], 'name': (p['baseToken'].get('name') or '')[:40], 'pool': p['pairAddress'].lower(),
            'dex': p.get('dexId'), 'labels': p.get('labels') or [], 'dexes': sorted({q.get('dexId') for q in ps if q.get('dexId')}),
            'url': p.get('url'), 'priceUsd': token_radar.num(p.get('priceUsd')), 'fdv': fdv, 'marketCap': mcap, 'liquidity': liq,
            'quoteUsd': pool_lp.quote_usd(p), 'volume': {k: token_radar.num(vol.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'change': {k: token_radar.num(chg.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'txns': {k: (txn.get(k) or {}) for k in ('m5', 'h1', 'h6', 'h24')}, 'createdAt': int(created), 'categories': cats,
            'band': 'EARLY' if value and value <= policy['market_cap']['early_upper_usd'] else 'ALPHA' if value and value <= policy['market_cap']['alpha_upper_usd'] else 'ABOVE_ALPHA' if value else 'UNKNOWN',
            'buyers': sorted(buyers.get(tok, []), key=lambda b: b['at']), 'seed': None, 'gecko': [],
            'holders': [{'wallet': h['wallet'], 'usd': round(h['qty'] * token_radar.num(p.get('priceUsd')), 2) if token_radar.num(p.get('priceUsd')) else None}
                        for h in holders.get(tok, [])],
            'info': token_radar.project_links(ps), 'chain': CHAIN,
            'active': {k: act[tok][k] for k in ('buyers', 'pull')} if tok in act else None,
        })

    def relevance(r):
        conv = sum(weight.get(b['wallet'], 50) / 100 for b in r['buyers'] if now - b['at'] <= 72 * 3600)
        early = 1.0 if r['band'] == 'EARLY' else 0.7 if r['band'] == 'ALPHA' else 0.2
        flow = (r['txns']['h1'].get('buys') or 0) - (r['txns']['h1'].get('sells') or 0)
        mine = 1.0 if r['token'] in own else 0.0
        return 3.0 * conv + 1.5 * (act.get(r['token']) or {}).get('pull', 0) + 1.2 * len(r['holders']) + 2.0 * mine + 2.0 * early + 0.6 * math.log10(1 + (r['volume']['h24'] or 0)) \
            + 0.4 * len(set(r['categories']) & {'NEW', 'VOLUME'}) + 0.05 * max(-20, min(20, flow))

    token_gate.mark_market(rows, policy, measure=only is None)      # the few tokens of the list say nothing about the market
    rows.sort(key=relevance, reverse=True)
    rows = rows[:MAX_CANDIDATES]
    if skip or since:
        done = token_gate.load_cache()['tokens']
        rows = [r for r in rows if r['token'] not in skip and (not since or (done.get(r['token']) or {}).get('tried', 0) < since)]
    if only is not None:
        place = {t: k for k, t in enumerate(only)}
        rows.sort(key=lambda r: place[r['token']])
    head = clock()['head']
    dev_first(rows, policy, now, head, deadline)
    age_from_mint(rows, now)
    for r in rows:
        if r['token'] in holds and 'HONEYPOT_HOLD_OPEN' not in r['gateReasons']:
            r['gateReasons'].append('HONEYPOT_HOLD_OPEN')
    for r in rows:
        if not r['gateReasons']:
            r['dexPaid'] = token_radar.dex_paid(r['token'])
        r['status'] = 'REJECTED' if r['gateReasons'] else 'QUARANTINE'
        r['reasons'] = r['gateReasons'] + ['HONEYPOT_SIMULATION_MISSING', 'INDEPENDENCE_NOT_VERIFIED']
    out = {
        'version': 1, 'chain': CHAIN, 'observedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'policy': policy['version'], 'note': 'Observation only. Nothing is approved without the three honeypot checks.',
        'walletScoresAt': scores['observedAt'], 'keptWallets': len(kept),
        'gate': {'std': token_gate.use_standard(),
                 'minTxns6h': token_gate.MIN_TXNS_6H, 'minFdv': token_gate.MIN_FDV, 'maxFdv': token_gate.MAX_FDV,
                 'minAvgTrade': token_gate.MIN_AVG_TRADE, 'maxIdleMin': token_gate.MAX_IDLE_MIN, 'minSellers': token_gate.MIN_SELLERS,
                 'minTraders': token_gate.MIN_TRADERS, 'minLiquidity': th['min_liquidity_usd'], 'minLiqToFdv': th['min_liquidity_to_valuation_ratio'],
                 'deepHours': [deep_dev.PRE_HOURS, deep_dev.POST_HOURS], 'deepMethod': 'nonce'},
        'tokens': rows,
    }
    OUT.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    write_watch(rows)
    q = [r for r in rows if r['status'] == 'QUARANTINE']
    deep_dev.log('base tokens', len(rows), 'passed', len(q), 'reasons', Counter(x for r in rows for x in r['gateReasons']).most_common(14))
    for r in q[:20]:
        deep_dev.log(f"  {r['symbol']:<12} fdv {r['fdv'] or 0:>10,.0f} liq {r['liquidity']:>9,.0f} vol24 {r['volume']['h24'] or 0:>10,.0f} "
                     f"buyers {len(r['buyers'])} holders {len(r['holders'])} deep {(r.get('deep') or {}).get('status', '-')}")


def diag(token):
    token = token.lower()
    pairs = token_radar.dex_pairs([token]).get(token) or []
    if pairs:
        BORN[token] = min((q.get('pairCreatedAt') or 0) for q in pairs) / 1000
    head = clock()['head']
    mint = first_mint(token, head)
    print('mint', mint)
    if not mint:
        return
    entry = {'mint': mint}
    entry['scan'] = token_gate.dev_scan(token, mint['block'], head, {mint['signer']}, skip_tx=mint['tx'])
    print('dev scan: cluster', len(entry['scan']['cluster']), 'sold', len(entry['scan']['sold']), 'burned', entry['scan']['burned'])
    d = deep_check(token, entry, head)
    print(json.dumps({k: v for k, v in d.items() if k != 'members'}, indent=1))
    for a, m in sorted(d.get('members', {}).items(), key=lambda kv: (kv[1]['hop'], kv[1]['via'])):
        print(f"  {a} {m['via']:<8} hop {m['hop']} from {(m.get('from') or '')[:12]} {m.get('eth', '')}")


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].startswith('0x'):
        diag(sys.argv[1])
    else:
        main()
