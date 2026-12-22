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

Limits (same as Robinhood, plus): ETH moved inside a contract call is not seen; the dev's funder is only the first
one; a token launched by a shared deployer (Clanker, Zora, Bankr, Flaunch… the signer launches many tokens) has no
identifiable dev and fails.

Uso: NEXORA_CACHE=PASTA python3 scripts/radar/base_tokens.py [0xTOKEN para diagnóstico]
Saída: data/nexora_token_radar_base.json, data/nexora_token_gate_base.json (cache, não público) e
data/nexora_deep_watch_base.json (carteiras ligadas ao dev que o watch.py vigia)
"""
import json
import math
import sys
import time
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
MAX_CANDIDATES = 260
FUNDER_DAYS = 4
MAX_SENDS = 300                 # a seed that signed more than this in the window is a service, not a dev

# ---------------------------------------------------------------- the Base constants for the shared engines
token_gate.CHAIN, token_gate.CHAIN_ID = CHAIN, 8453
token_gate.CACHE_FILE = ROOT / 'data/nexora_token_gate_base.json'
token_gate.WETH, token_gate.USDG, token_gate.POOL_MANAGER = bw.WETH, bw.USDC, bw.POOL_MANAGER
token_gate.SWAPS = set(token_gate.SWAPS) | {bw.T_SWAP_AERO}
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
    return _logs(chain, start, end, topics, address=address, span=span, workers=workers, progress=progress)


rpc.logs = base_logs
BORN = {}                       # token -> pool creation time (DEX Screener / GeckoTerminal)


def first_mint(token, head):
    """The first mint of the token, searched forward from 3 days before its pool was created."""
    born = BORN.get(token)
    c = clock()
    if not born:
        return None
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


def deep_run(rows, head):
    """Every token that passed the gate gets the deep check (no top-10 limit here: the map shows them all)."""
    cache = token_gate.load_cache()
    for r in rows:
        if r.get('gateReasons'):
            continue
        entry = cache['tokens'].get(r['token']) or {}
        d = deep_check(r['token'], entry, head, entry.get('deep'))
        entry['deep'] = d
        cache['tokens'][r['token']] = entry
        token_gate.save_cache(cache)
        r['deep'] = deep_dev.summary(d)
        why = deep_dev.reason(d)
        if why:
            r['gateReasons'] = sorted(set(r['gateReasons']) | {why})
        elif d['status'] != 'CLEAN':
            r['gateReasons'] = sorted(set(r['gateReasons']) | {'DEEP_CHECK_' + d['status']})
        deep_dev.log(f"  deep {r['symbol']:<12} {d['status']:<8} linked {d.get('linked', '-')} sold {len(d.get('sold') or [])} "
                     f"hold {d.get('holdPct')}% {d.get('why') or ''} {d.get('secs', '')}s")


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
def main():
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
    cands = sorted(set(buyers) | set(holders) | own | listed)
    pairs = token_radar.dex_pairs(cands)
    rows = []
    for tok in cands:
        ps = pairs.get(tok)
        if not ps:
            continue
        p = token_radar.best_pair(ps)
        sym = p['baseToken']['symbol']
        if sym.upper() in token_radar.SKIP_SYMBOLS or sym.upper() in bw.MAJORS or tok.startswith('0xb2000000000000000000'):
            continue
        fdv, mcap = token_radar.num(p.get('fdv')), token_radar.num(p.get('marketCap'))
        liq = token_radar.num((p.get('liquidity') or {}).get('usd')) or 0
        vol, txn, chg = p.get('volume') or {}, p.get('txns') or {}, p.get('priceChange') or {}
        created = min((q.get('pairCreatedAt') or now * 1000) for q in ps) / 1000
        BORN[tok] = created
        value = fdv if fdv else mcap
        cats = []
        if now - created <= 48 * 3600:
            cats.append('NEW')
        if value and (token_radar.num(vol.get('h24')) or 0) >= 0.3 * value and liq >= th['min_liquidity_usd']:
            cats.append('VOLUME')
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
        })

    def relevance(r):
        conv = sum(weight.get(b['wallet'], 50) / 100 for b in r['buyers'] if now - b['at'] <= 72 * 3600)
        early = 1.0 if r['band'] == 'EARLY' else 0.7 if r['band'] == 'ALPHA' else 0.2
        flow = (r['txns']['h1'].get('buys') or 0) - (r['txns']['h1'].get('sells') or 0)
        mine = 1.0 if r['token'] in own else 0.0
        return 3.0 * conv + 1.2 * len(r['holders']) + 2.0 * mine + 2.0 * early + 0.6 * math.log10(1 + (r['volume']['h24'] or 0)) \
            + 0.4 * len(set(r['categories']) & {'NEW', 'VOLUME'}) + 0.05 * max(-20, min(20, flow))

    rows.sort(key=relevance, reverse=True)
    rows = rows[:MAX_CANDIDATES]
    token_gate.mark_slow(rows)
    alive = [r for r in rows if not token_gate.market_reasons(r, policy)]
    deep_dev.log('base: candidates', len(rows), 'market ok', len(alive))
    for r in alive[:80]:
        c = token_radar.candles(r['pool'])
        if len(c) < 6:
            r['drawdownPct'] = None
            continue
        recent = [x for x in c if x[0] >= now - 72 * 3600] or c
        highs = sorted(x[2] for x in recent)
        robust = highs[-2] if len(highs) >= 2 else highs[-1]
        r['drawdownPct'] = round(100 * (1 - c[-1][4] / robust), 1) if robust else None
        r['high72h'] = robust
    head = clock()['head']
    token_gate.gate(rows, policy, now)
    for r in rows:
        if r['token'] in holds and 'HONEYPOT_HOLD_OPEN' not in r['gateReasons']:
            r['gateReasons'].append('HONEYPOT_HOLD_OPEN')
    deep_run(rows, head)
    for r in rows:
        if not r['gateReasons']:
            r['dexPaid'] = token_radar.dex_paid(r['token'])
        r['status'] = 'REJECTED' if r['gateReasons'] else 'QUARANTINE'
        r['reasons'] = r['gateReasons'] + ['HONEYPOT_SIMULATION_MISSING', 'INDEPENDENCE_NOT_VERIFIED']
    out = {
        'version': 1, 'chain': CHAIN, 'observedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'policy': policy['version'], 'note': 'Observation only. Nothing is approved without the three honeypot checks.',
        'walletScoresAt': scores['observedAt'], 'keptWallets': len(kept),
        'gate': {'minVolume24h': token_gate.MIN_VOLUME_24H, 'minVolume6h': token_gate.MIN_VOLUME_6H,
                 'minTxns6h': token_gate.MIN_TXNS_6H, 'minFdv': token_gate.MIN_FDV, 'maxFdv': token_gate.MAX_FDV,
                 'minAvgTrade': token_gate.MIN_AVG_TRADE, 'maxIdleMin': token_gate.MAX_IDLE_MIN, 'minSellers': token_gate.MIN_SELLERS,
                 'minTraders': token_gate.MIN_TRADERS, 'minLiquidity': th['min_liquidity_usd'], 'minLiqToFdv': th['min_liquidity_to_valuation_ratio'],
                 'deepHours': [deep_dev.PRE_HOURS, deep_dev.POST_HOURS], 'deepMethod': 'nonce'},
        'tokens': rows,
    }
    OUT.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    write_watch(rows)
    q = [r for r in rows if r['status'] == 'QUARANTINE']
    from collections import Counter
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
