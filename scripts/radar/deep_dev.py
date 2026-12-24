"""Deep dev check for the top of the radar (owner, 20/12/2026).

"Os tokens do top 5 devem ter essa análise mais profunda, para detectar venda lateral, pois o top 5 deve ser 100%
limpo" and "quando um token sair do top 5, analise o que entrou no lugar".

The case that started it: $HRGL (0x4e25…f086). Its dev funded three fresh wallets with ETH 75 minutes before the
launch; the three bought 5.36 % of the supply in the same block, 16 s after the launch; one of them sold 1.19 % 19
minutes later and sent the ETH to a bridge; the dev burned his own 1.34 % only after that. token_gate.py marked the dev
CLEAN, because it follows the token out of the dev wallet, not the ETH the dev sends to other wallets.

What this adds, per token (fail closed: a check that could not finish never counts as clean):
 1. Window: every block from PRE_HOURS before the first mint to POST_HOURS after it, with full transactions (official
    Robinhood RPC, ~300 blocks/s). The value transfers are cached on disk in chunks ($NEXORA_CACHE/deep_blocks), so
    tokens launched close together, and later runs, read each block once.
 2. ETH graph: wallets (EOA or EIP-7702 account) that received ETH from the dev cluster inside the window join it, two
    hops deep (dev -> A -> B). Contracts are not followed (routers, pools, bridges, sniper-bot contracts).
 3. Funder and siblings: the wallets that sent ETH to the dev inside the window, and the other wallets those funded
    inside the window, unless the funder is a service (bridge solver, exchange, relayer: SERVICE_NONCE transactions
    or more, or more than SERVICE_FANOUT different recipients in the window).
 4. WETH and USDG sent by the cluster to wallets, over the whole life of the token (logs), count like ETH (one hop).
 5. Token flow: tokens a new member passes to another wallet follow that wallet (one hop).
 6. Sale: any transfer of the token out of a member in a transaction with a DEX swap, or that pays the member in WETH
    or USDG (token_gate._sold_in), is a sale by the dev through a side wallet. The token is out for good
    (DEV_SIDE_WALLET_SOLD; DEV_SIBLING_SOLD when the seller came from the dev's funder).
 7. Every run reads the token from the last block checked, so a side wallet that sells later is caught; between runs,
    watch.py does the same every 5 minutes for the tokens in data/nexora_deep_watch.json (live veto on the site).

Statuses: CLEAN (checked, nobody linked to the dev sold), SOLD (veto), TOO_WIDE (more than MAX_MEMBERS linked wallets:
cannot be cleared), ERROR (blocks or logs missing). Only CLEAN may reach the radar list and its top 5.

Limits (documented, not hidden): ETH moved inside a contract call (disperse contracts, smart-wallet bundles, bridge
fills to a contract) and wallets funded outside the window are not seen; a dev that funds a wallet days before the
launch, from a service, leaves no trace here.

Uso (diagnóstico de um token): python3 scripts/radar/deep_dev.py 0xTOKEN
"""
import gzip
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
import token_gate  # noqa: E402
import pool_lp  # noqa: E402

CHAIN = token_gate.CHAIN
VERSION = 1
PRE_HOURS = 3.0               # the HRGL side wallets were funded 76 and 37 minutes before the launch
POST_HOURS = 1.0
CHUNK = 2000                  # blocks per cache file
GROUP = 5                     # missing chunks read together
SAFE_BLOCKS = 2000            # chunks this close to the head are not cached (reorg / late blocks)
MAX_MEMBERS = 120
ETH_HOPS = 2
SERVICE_NONCE = 1000
SERVICE_FANOUT = 10
DUST_WEI = 10 ** 13           # 0.00001 ETH: below this a transfer is gas dust, not funding
TARGET_CLEAN = int(os.environ.get('NEXORA_DEEP_TARGET', 10))     # top 5 + 5 in reserve for when one leaves
MAX_TRIES = int(os.environ.get('NEXORA_DEEP_TRIES', 25))
BUDGET_S = float(os.environ.get('NEXORA_DEEP_BUDGET_MIN', 150)) * 60
WATCH_FILE = token_gate.ROOT / 'data/nexora_deep_watch.json'
LIST_SPAN = 100_000           # getLogs with a list of wallets in a topic: the node accepts 100 000 blocks
TOKEN_SPAN = 10_000_000       # with only the token address fixed: 10 million blocks
SUPPLY = '0x18160ddd'         # totalSupply()
# Epoch seconds: a window read that is still missing chunks past this time stops (Incomplete) instead of running into the
# job's time limit; the chunks already read stay in the cache and the next run goes on from there (top10.py, workflow).
DEADLINE = float(os.environ.get('NEXORA_DEADLINE') or 0)


class Incomplete(RuntimeError):
    pass


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def cache_dir():
    base = os.environ.get('NEXORA_CACHE') or os.path.expanduser('~/.cache/nexora')
    d = Path(base) / 'deep_blocks'
    d.mkdir(parents=True, exist_ok=True)
    return d


def _fetch_chunk(start, end):
    """Value transfers of blocks [start, end): [block, from, to, value_hex, hash]."""
    numbers = list(range(start, end))
    blocks = {}
    for attempt in range(3):
        todo = [n for n in numbers if n not in blocks]
        if not todo:
            break
        res = rpc.batch_spread(CHAIN, [('eth_getBlockByNumber', [hex(n), True]) for n in todo], size=50)
        for n, b in zip(todo, res):
            if b is not None:
                blocks[n] = b
        if attempt < 2 and len(blocks) < len(numbers):
            time.sleep(3 + 5 * attempt)
    if len(blocks) < len(numbers):
        raise Incomplete(f'{len(numbers) - len(blocks)} blocks missing in {start}-{end}')
    rows = []
    for n in numbers:
        for tx in blocks[n]['transactions']:
            to = (tx.get('to') or '').lower()
            v = tx.get('value') or '0x0'
            if to and v not in ('0x0', '0x', '0x00') and int(v, 16) >= DUST_WEI:
                rows.append([n, tx['from'].lower(), to, v, tx['hash']])
    return rows


def scan(lo, hi, head, progress=True):
    """Every value transfer in blocks [lo, hi], from the chunk cache or the RPC. Missing chunks are read GROUP at a time
    (the batches of a group are shared by the endpoints, so one slow batch holds back less)."""
    d = cache_dir()
    first = lo - lo % CHUNK
    starts = list(range(first, hi + 1, CHUNK))
    t0, fetched, logged = time.time(), 0, 0
    got = {}

    def cached(s):
        if s not in got:
            f = d / f'{s}.json.gz'
            rows = None
            if f.exists():
                try:
                    rows = json.loads(gzip.decompress(f.read_bytes()))
                except (OSError, ValueError):
                    rows = None
            got[s] = rows
        return got[s]

    i = 0
    while i < len(starts):
        if cached(starts[i]) is not None:
            i += 1
            continue
        grp = [starts[i]]
        while len(grp) < GROUP and i + len(grp) < len(starts) and cached(starts[i + len(grp)]) is None:
            grp.append(starts[i + len(grp)])
        if DEADLINE and time.time() > DEADLINE:
            raise Incomplete(f'time budget: {fetched} of the missing chunks of {lo}-{hi} read, the next run goes on from the cache')
        rows = _fetch_chunk(grp[0], min(grp[-1] + CHUNK, head + 1))
        for s in grp:
            part = [r for r in rows if s <= r[0] < s + CHUNK]
            got[s] = part
            if s + CHUNK <= head - SAFE_BLOCKS:
                (d / f'{s}.json.gz').write_bytes(gzip.compress(json.dumps(part, separators=(',', ':')).encode(), 6))
        fetched += len(grp)
        i += len(grp)
        if progress and fetched // 20 > logged:
            logged = fetched // 20
            per = ' '.join(f"{u.split('//')[1].split('.')[0]} {v['ok']}/{v['fail']}" for u, v in rpc.STATS.items())
            log(f'    blocks {i}/{len(starts)} chunks ({fetched} read from the chain, {time.time() - t0:.0f}s; ok/failed {per})')
    out = []
    for s in starts:
        out += [r for r in got[s] if lo <= r[0] <= hi]
    return out


def block_rate(block, head):
    """Blocks per second around a block (Robinhood: ~10; measured, not assumed)."""
    ref = max(1, block - 200_000)
    times = rpc.block_times(CHAIN, [ref, block])
    if ref not in times or block not in times or times[block] <= times[ref]:
        return 10.0
    return (block - ref) / (times[block] - times[ref])


def window(mint_block, head):
    rate = block_rate(mint_block, head)
    lo = max(0, mint_block - int(PRE_HOURS * 3600 * rate))
    hi = min(head, mint_block + int(POST_HOURS * 3600 * rate))
    return lo, hi


def _kinds(addresses):
    addresses = [a for a in set(addresses) if a not in token_gate.BURN]
    if not addresses:
        return {}
    k = token_gate._code_kind(addresses)
    if any(v is None for v in k.values()):
        raise Incomplete('getCode failed')
    return k


def _nonces(addresses):
    addresses = sorted(set(addresses))
    res = rpc.batch(CHAIN, [('eth_getTransactionCount', [a, 'latest']) for a in addresses], workers=4)
    if any(r is None for r in res):
        raise Incomplete('nonce lookup failed')
    return {a: int(r, 16) for a, r in zip(addresses, res)}


def eth_cluster(seeds, dev, rows, infra):
    """Members reached by ETH inside the window: seeds, then 2 hops of ETH, then the dev's funder and its siblings."""
    out_by, in_by = defaultdict(list), defaultdict(list)
    for b, f, t, v, h in rows:
        out_by[f].append((b, t, int(v, 16), h))
        in_by[t].append((b, f, int(v, 16), h))
    members = {a: {'via': 'seed', 'hop': hop} for a, hop in seeds.items()}
    frontier = list(seeds)
    for hop in range(1, ETH_HOPS + 1):
        cands = {}
        for m in frontier:
            for b, t, v, h in out_by.get(m, []):
                if t not in members and t not in infra and t not in token_gate.BURN:
                    cands.setdefault(t, {'via': 'eth', 'from': m, 'hop': hop, 'tx': h, 'block': b, 'eth': round(v / 1e18, 6)})
        kinds = _kinds(cands)
        eoas = [t for t in cands if kinds.get(t) == 'eoa']
        nonces = _nonces(eoas) if eoas else {}
        frontier = []
        for t in eoas:
            fan = {x for _, x, _, _ in out_by.get(t, [])}
            if nonces.get(t, 0) >= SERVICE_NONCE or len(fan) > SERVICE_FANOUT:
                infra.add(t)                           # exchange deposit / solver / relayer wallet: not the dev's
                continue
            members[t] = cands[t]
            frontier.append(t)
        if len(members) > MAX_MEMBERS:
            return members, []
    # The dev's funder(s) inside the window, and the other wallets they funded there (unless it is a service).
    funders = {f: (b, v, h) for b, f, v, h in in_by.get(dev, []) if f not in members and f not in infra}
    services = []
    if funders:
        kinds = _kinds(funders)
        eoas = [f for f in funders if kinds.get(f) == 'eoa']
        nonces = _nonces(eoas) if eoas else {}
        for f in eoas:
            fan = {t for _, t, _, _ in out_by.get(f, [])}
            if nonces.get(f, 0) >= SERVICE_NONCE or len(fan) > SERVICE_FANOUT:
                services.append(f)
                continue
            b, v, h = funders[f]
            members[f] = {'via': 'funder', 'from': dev, 'hop': 1, 'tx': h, 'block': b, 'eth': round(v / 1e18, 6)}
            sib = {}
            for b2, t, v2, h2 in out_by.get(f, []):
                if t not in members and t not in infra and t not in token_gate.BURN:
                    sib.setdefault(t, {'via': 'sibling', 'from': f, 'hop': 2, 'tx': h2, 'block': b2, 'eth': round(v2 / 1e18, 6)})
            sk = _kinds(sib)
            for t, info in sib.items():
                if sk.get(t) == 'eoa':
                    members[t] = info
    return members, services


def fund_queries(members, start, head, read_to):
    """[(wallets, first block, span)]: what is still to be read of each wallet. A wallet alone takes 10 million blocks per
    query and a list only 100 000, so an old token is read wallet by wallet (OFFROUTER, 23/12/2026: 64 million blocks, 579 s
    with the list, 11 s without it)."""
    by_lo = defaultdict(list)
    for a in members:
        lo = max(start, read_to.get(a, start - 1) + 1)
        if lo <= head:
            by_lo[lo].append(a)
    out = []
    for lo, group in sorted(by_lo.items()):
        n = head - lo + 1
        lists = [group[i:i + 200] for i in range(0, len(group), 200)]
        if len(group) * -(-n // TOKEN_SPAN) <= len(lists) * -(-n // LIST_SPAN):
            out += [([a], lo, TOKEN_SPAN) for a in group]
        else:
            out += [(g, lo, LIST_SPAN) for g in lists]
    return out


def erc20_funding(members, start, head, infra, read_to=None):
    """WETH / USDG the members sent to other wallets over the token's life (one hop). read_to: wallet -> last block already
    read by an earlier check (what was found then is already in members)."""
    found = {}
    todo = fund_queries(members, start, head, read_to or {})
    for asset in (token_gate.WETH, token_gate.USDG):
        for group, lo, span in todo:
            padded = [rpc.pad(a) for a in group]
            got = rpc.logs(CHAIN, lo, head, [rpc.TRANSFER, padded if len(padded) > 1 else padded[0]], address=asset, span=span, workers=4)
            for lg in got:
                if len(lg['topics']) != 3:
                    continue
                f, t = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
                if t in members or t in infra or t in token_gate.BURN or f not in members:
                    continue
                found.setdefault(t, {'via': 'weth' if asset == token_gate.WETH else 'usdg', 'from': f,
                                     'hop': members[f]['hop'] + 1, 'tx': lg['transactionHash'], 'block': int(lg['blockNumber'], 16)})
    kinds = _kinds(found)
    return {t: info for t, info in found.items() if kinds.get(t) == 'eoa'}


def token_logs(token, start, head):
    out = rpc.logs(CHAIN, start, head, [rpc.TRANSFER], address=token, span=TOKEN_SPAN, workers=4)
    out.sort(key=lambda m: (int(m['blockNumber'], 16), int(m['logIndex'], 16)))
    return out


def follow_tokens(members, logs, infra):
    """Wallets that received the token from a member that is not a seed (one hop): they are the same hand."""
    cands = {}
    for lg in logs:
        if len(lg['topics']) != 3:
            continue
        f, t = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
        if f in members and members[f]['via'] != 'seed' and t not in members and t not in infra and t not in token_gate.BURN:
            cands.setdefault(t, {'via': 'token', 'from': f, 'hop': members[f]['hop'] + 1, 'tx': lg['transactionHash'],
                                 'block': int(lg['blockNumber'], 16)})
    kinds = _kinds(cands)
    return {t: info for t, info in cands.items() if kinds.get(t) == 'eoa'}


def sales(members, logs, skip_tx, infra):
    """Transfers out of a member in a transaction with a swap (or paid in WETH / USDG): sales."""
    outs = []
    for lg in logs:
        if len(lg['topics']) != 3 or lg['transactionHash'] == skip_tx:
            continue
        f, t = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
        if f in members and t not in token_gate.BURN and t not in members:
            outs.append((lg, f, t))
    hashes = sorted({lg['transactionHash'] for lg, _, _ in outs})
    rc = dict(zip(hashes, rpc.batch(CHAIN, [('eth_getTransactionReceipt', [h]) for h in hashes], workers=4, fast=True)))
    if any(r is None for r in rc.values()):
        raise Incomplete('receipt missing')
    sold = []
    for lg, f, t in outs:
        if token_gate._sold_in(rc[lg['transactionHash']], f):
            amount = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
            sold.append({'wallet': f, 'via': members[f]['via'], 'from': members[f].get('from'), 'tx': lg['transactionHash'],
                         'block': int(lg['blockNumber'], 16), 'raw': str(amount)})
    return sold


def balances(members, logs):
    bal = defaultdict(int)
    for lg in logs:
        if len(lg['topics']) != 3:
            continue
        a = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
        f, t = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
        if f in members:
            bal[f] -= a
        if t in members:
            bal[t] += a
    return bal


def supply(token):
    try:
        res = rpc.call(CHAIN, 'eth_call', [{'to': token, 'data': SUPPLY}, 'latest'], tries=3)
        return int(res, 16) if res and len(res) > 2 else None
    except Exception:  # noqa: BLE001
        return None


def check(token, entry, head, prev=None):
    """Deep check of one token. entry = its token_gate cache entry (mint and the token-flow cluster)."""
    prev = prev if prev and prev.get('v') == VERSION else None
    if prev and prev.get('status') == 'SOLD':
        return prev                                    # a dev that sold stays sold
    mint = entry.get('mint')
    seeds = dict((entry.get('scan') or {}).get('cluster') or {})
    if not mint or not seeds:
        return {'v': VERSION, 'status': 'ERROR', 'why': 'no dev (mint or cluster unknown)', 'checkedAt': int(time.time())}
    infra = {token, token_gate.POOL_MANAGER, token_gate.WETH, token_gate.USDG, (mint.get('factory') or ''), (mint.get('to') or '')}
    t0 = time.time()
    try:
        if prev and prev.get('status') in ('CLEAN', 'TOO_WIDE'):
            members = prev['members']
            lo_hi, services = prev['window'], prev.get('services', [])
        else:
            lo, hi = window(mint['block'], head)
            log(f'  deep {token[:10]}: blocks {lo}-{hi} ({(hi - lo) / 1e3:.0f}k)')
            rows = scan(lo, hi, head)
            members, services = eth_cluster(seeds, mint['signer'], rows, infra)
            lo_hi = [lo, hi]
        if len(members) > MAX_MEMBERS:
            return {'v': VERSION, 'status': 'TOO_WIDE', 'window': lo_hi, 'members': members, 'services': services,
                    'checkedTo': head, 'checkedAt': int(time.time())}
        read_to = dict((prev or {}).get('fundTo') or {})
        read_now = list(members)
        members.update(erc20_funding(members, mint['block'], head, infra, read_to))
        read_to.update({a: max(head, read_to.get(a, 0)) for a in read_now})     # the ones found now are read by the next check
        logs = token_logs(token, mint['block'], head)
        members.update(follow_tokens(members, logs, infra))
        if len(members) > MAX_MEMBERS:
            return {'v': VERSION, 'status': 'TOO_WIDE', 'window': lo_hi, 'members': members, 'services': services,
                    'checkedTo': head, 'checkedAt': int(time.time())}
        sold = sales(members, logs, mint['tx'], infra)
        if not sold:                                       # the pool: liquidity taken out by the group, or other pools it emptied
            sold = pool_lp.deep_check(CHAIN, token, entry, members, head, token_gate.POOL_MANAGER)
        total = supply(token)
        bal = balances(members, logs)
        linked = {a: m for a, m in members.items() if m['via'] != 'seed'}
        hold = sum(max(0, bal[a]) for a in members)
        out = {
            'v': VERSION, 'status': 'SOLD' if sold else 'CLEAN', 'window': lo_hi, 'members': members, 'services': services,
            'sold': sold[:10], 'linked': len(linked),
            'byVia': {k: sum(1 for m in linked.values() if m['via'] == k) for k in ('eth', 'funder', 'sibling', 'weth', 'usdg', 'token')},
            'holdPct': round(100 * hold / total, 3) if total else None,
            'fundTo': read_to, 'checkedTo': head, 'checkedAt': int(time.time()), 'secs': round(time.time() - t0),
        }
        return out
    except Incomplete as e:
        return {'v': VERSION, 'status': 'ERROR', 'why': str(e)[:160], 'checkedAt': int(time.time())}
    except Exception as e:  # noqa: BLE001
        return {'v': VERSION, 'status': 'ERROR', 'why': f'{type(e).__name__}: {str(e)[:150]}', 'checkedAt': int(time.time())}


def reason(deep):
    if deep.get('status') != 'SOLD':
        return None
    vias = {s['via'] for s in deep.get('sold', [])}
    if 'lp' in vias:
        return 'DEV_REMOVED_LIQUIDITY'
    if 'rug' in vias:
        return 'LINKED_TO_RUG'
    return 'DEV_SIDE_WALLET_SOLD' if vias - {'funder', 'sibling'} else 'DEV_SIBLING_SOLD'


def summary(deep):
    """What the site and the radar file keep (no member list: it stays in the cache)."""
    if not deep:
        return None
    return {'status': deep.get('status'), 'linked': deep.get('linked'), 'byVia': deep.get('byVia'), 'holdPct': deep.get('holdPct'),
            'sold': [s['tx'] for s in deep.get('sold', [])][:3], 'soldVia': sorted({s['via'] for s in deep.get('sold', [])}),
            'hours': [PRE_HOURS, POST_HOURS], 'why': deep.get('why'), 'checkedAt': deep.get('checkedAt')}


def run(rows, head, target=TARGET_CLEAN, max_tries=MAX_TRIES, budget_s=BUDGET_S):
    """Deep-checks the tokens that passed the gate, in radar order, until `target` are CLEAN.

    rows: radar rows sorted by relevance (token_radar.py). A SOLD token gets the veto reason in gateReasons (it leaves
    the site, like a dev that sold); CLEAN, TOO_WIDE and ERROR are kept in r['deep']. Tokens after the target are not
    checked (r['deep'] = None) and never enter the radar list. Writes data/nexora_deep_watch.json for watch.py.
    """
    cache = token_gate.load_cache()
    t0 = time.time()
    clean = tries = 0
    for r in rows:
        if r.get('gateReasons'):
            continue
        r['deep'] = None
        keep = r['token'] in token_gate.KEEP       # the owner's fixed token: always checked, outside the count of ten
        if not keep and (clean >= target or tries >= max_tries or time.time() - t0 > budget_s):
            continue
        entry = cache['tokens'].get(r['token']) or {}
        prev = entry.get('deep')
        fresh = not (prev and prev.get('v') == VERSION and prev.get('window'))
        if fresh:
            tries += 1
        d = check(r['token'], entry, head, prev)
        entry['deep'] = d
        cache['tokens'][r['token']] = entry
        token_gate.save_cache(cache)
        r['deep'] = summary(d)
        why = reason(d)
        if why:
            r['gateReasons'] = sorted(set(r['gateReasons']) | {why})
        elif d['status'] == 'CLEAN' and not keep:
            clean += 1
        log(f"  deep {r['symbol']:<12} {d['status']:<8} linked {d.get('linked', '—')} sold {len(d.get('sold') or [])} "
            f"hold {d.get('holdPct')}% {d.get('why') or ''}")
    watch = {'version': 1, 'chain': CHAIN, 'builtAt': int(time.time()), 'fromBlock': head, 'tokens': []}
    for r in rows:
        d = (cache['tokens'].get(r['token']) or {}).get('deep') or {}
        if not r.get('gateReasons') and (r.get('deep') or {}).get('status') == 'CLEAN' and d.get('members'):
            watch['tokens'].append({'token': r['token'], 'symbol': r['symbol'], 'members': sorted(d['members']),
                                    'mintTx': ((cache['tokens'].get(r['token']) or {}).get('mint') or {}).get('tx'), 'pool': r['pool']})
    WATCH_FILE.write_text(json.dumps(watch, separators=(',', ':')) + '\n')
    log(f'deep: {clean} clean of {tries} new checks; watch list {len(watch["tokens"])} tokens')
    return clean


def main(token):
    token = token.lower()
    head = rpc.head(CHAIN)
    cache = token_gate.load_cache()
    entry = cache['tokens'].get(token) or {}
    if not entry.get('mint'):
        entry['mint'] = token_gate.first_mint(token, head)
    if not (entry.get('scan') or {}).get('cluster'):
        seeds = {entry['mint']['signer']}
        entry['scan'] = token_gate.dev_scan(token, entry['mint']['block'], head, seeds, skip_tx=entry['mint']['tx'])
    d = check(token, entry, head, None)
    print(json.dumps({k: v for k, v in d.items() if k != 'members'}, indent=1))
    for a, m in sorted(d.get('members', {}).items(), key=lambda kv: (kv[1]['hop'], kv[1]['via'])):
        print(f"  {a} {m['via']:<8} hop {m['hop']} from {(m.get('from') or '')[:12]} {m.get('eth', '')}")


if __name__ == '__main__':
    main(sys.argv[1])
