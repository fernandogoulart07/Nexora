"""Dev wallet map: what the wallet that launched a token did, read from the Robinhood chain (nothing guessed).

For each token of the radar list (the deep-checked tokens in data/nexora_deep_watch.json) it records:
  - who sent ETH to the dev before the launch, and where the dev sent ETH (direct transfers, from 3 h before to 1 h
    after the launch: the block cache of deep_dev.py). Each ETH transfer the dev sent is read in its receipt: the launch
    itself, a buy of the token (the token came back to the dev), ETH wrapped into WETH, a buy of another token, ETH to a
    side wallet, or ETH to a contract with nothing back in that transaction (bridge, fee or another service);
  - every transfer of the token to or from the dev since the launch: the launch buy, buys, sales (a swap in the
    transaction or WETH / USDG paid to the dev, the rule of token_gate._sold_in), burns, tokens sent to contracts
    (staking, lock, liquidity), tokens sent to or received from wallets;
  - WETH and USDG the dev sent or received since the window start (outside a token buy or sale);
  - the side wallets of the deep check (funded with ETH, the dev's funder and its other wallets, token passed on), with
    what each one holds now;
  - the dev now: ETH balance, transactions sent (nonce) and the share of the supply it holds.

Output: data/nexora_dev_maps.json {version, chain, builtAt, head, tokens: {address: map}} (not public). wallets_v3.py
writes one small file per token for the site (assets/dv-<hash>/<address>.json), loaded only when the map opens.

Limits (also written on the page): ETH moved inside a contract, and ETH before the 3 h window, are not seen; the full
history of the wallet is on DeBank and Blockscout (linked on the page).

  NEXORA_CACHE=PASTA python3 scripts/radar/dev_map.py            # the radar list
  NEXORA_CACHE=PASTA python3 scripts/radar/dev_map.py 0xTOKEN    # one token (printed, not saved)
"""

import json
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import deep_dev  # noqa: E402
import rpc  # noqa: E402
import token_gate  # noqa: E402
from keccak import topic  # noqa: E402

VERSION = 1
CHAIN = token_gate.CHAIN
OUT = token_gate.ROOT / 'data/nexora_dev_maps.json'
TOKEN_SPAN = deep_dev.TOKEN_SPAN
BALANCE_OF = '0x70a08231'
SYMBOL = '0x95d89b41'
DECIMALS = '0x313ce567'
MAX_EVENTS = 400              # a busy dev: the newest token moves are kept, the page says how many were left out
LAUNCHPAD_CONTRACTS = {'0x134216de473810945cd63d6c874e7a5c42e64ced': 'Pons'}
KNOWN = {token_gate.WETH: 'WETH', token_gate.USDG: 'USDG', token_gate.POOL_MANAGER: 'Uniswap v4'}
# Pons launches: the factory logs every new token with its creator in topic 2 (read on the chain on 21/12/2026: 6 532
# launches by 5 551 creators, the first one after block 120 000 000). Only Pons is counted (the other launchpads do not
# say who created the token).
PONS_FACTORY = '0x134216de473810945cd63d6c874e7a5c42e64ced'
PONS_CREATED = '0x842c5bda411a0e2bd89d5c6ff6127908991b5ace838b8ffea29341800846f331'
PONS_START = 120_000_000
MAX_LAUNCH_LOOKUPS = 40       # the dev + who sent him money + his funder's wallets (not the wallets he only passed token to)


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def _call(to, data):
    try:
        res = rpc.call(CHAIN, 'eth_call', [{'to': to, 'data': data}, 'latest'], tries=3)
        return res if res and len(res) > 2 else None
    except Exception:  # noqa: BLE001
        return None


def _symbol(address):
    raw = _call(address, SYMBOL)
    if not raw:
        return None
    try:
        b = bytes.fromhex(raw[2:])
        if len(b) >= 96:
            n = int.from_bytes(b[32:64], 'big')
            s = b[64:64 + n].decode('utf-8', 'ignore')
        else:
            s = b.rstrip(b'\0').decode('utf-8', 'ignore')
        s = ''.join(ch for ch in s if ch.isprintable()).strip()
        return s[:16] or None
    except (ValueError, UnicodeDecodeError):
        return None


def _balance(token, wallet):
    raw = _call(token, BALANCE_OF + wallet[2:].rjust(64, '0'))
    return int(raw, 16) if raw else None


def _receipts(hashes):
    hashes = sorted(set(hashes))
    res = rpc.batch(CHAIN, [('eth_getTransactionReceipt', [h]) for h in hashes], workers=4)
    if any(r is None for r in res):
        raise deep_dev.Incomplete('receipt missing')
    return dict(zip(hashes, res))


def _transfers_to(receipt, wallet):
    """ERC-20 transfers to `wallet` in a receipt: [(token, raw)]."""
    out = []
    for lg in receipt.get('logs', []):
        t = lg.get('topics') or []
        if len(t) == 3 and t[0] == rpc.TRANSFER and rpc.unpad(t[2]) == wallet:
            out.append((lg['address'].lower(), int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0))
    return out


def _has_swap(receipt):
    return any((lg.get('topics') or [None])[0] in token_gate.SWAPS for lg in receipt.get('logs', []))


def pons_launches(addresses, head, known=None):
    """{address: [(block, token)]}: the tokens each address created on Pons (the factory event, creator in topic 2).

    known: optional {address: [checked_to, [[block, token], ...]]} kept between runs (scripts/radar/top10.py); only the
    blocks after checked_to are read again, and the dict is updated in place.
    """
    out = {}
    for a in list(dict.fromkeys(addresses))[:MAX_LAUNCH_LOOKUPS]:     # in the order given (most important first)
        prev = (known or {}).get(a)
        start, found = (prev[0] + 1, [tuple(x) for x in prev[1]]) if prev else (PONS_START, [])
        if start <= head:
            logs = rpc.logs(CHAIN, start, head, [PONS_CREATED, None, rpc.pad(a)], address=PONS_FACTORY, span=TOKEN_SPAN, workers=3)
            found += [(int(lg['blockNumber'], 16), rpc.unpad(lg['topics'][1])) for lg in logs]
        out[a] = sorted(set(found))
        if known is not None:
            known[a] = [head, [list(x) for x in out[a]]]
    return out


def _pct(raw, total):
    if not total or raw is None:
        return None
    v = round(100 * raw / total, 4)
    return 0.0001 if raw > 0 and v == 0 else v      # a tiny move is never shown as 0%


def build(token, symbol, entry, head, window_rows=None, launches_known=None):
    """The map of one token. window_rows: the dev's ETH transfers in the window ([block, from, to, value_hex, hash]),
    when already known (scripts/radar/top10.py keeps them: the window is in the past and never changes); without them
    the window is read from the block cache of deep_dev.py. launches_known: see pons_launches."""
    mint = entry.get('mint') or {}
    deep = entry.get('deep') or {}
    dev = mint.get('signer')
    if not dev or not mint.get('block'):
        return None
    members = deep.get('members') or {dev: {'via': 'seed', 'hop': 0}}
    services = set(deep.get('services') or [])
    lo, hi = deep.get('window') or deep_dev.window(mint['block'], head)
    t0 = time.time()

    # 1. ETH around the launch (direct transfers only).
    if window_rows is None:
        window_rows = [r for r in deep_dev.scan(lo, hi, head, progress=False) if dev in (r[1], r[2])]
    rows = [list(r) for r in window_rows]
    # 2. The token, WETH and USDG to or from the dev.
    pdev = rpc.pad(dev)
    tok = rpc.logs(CHAIN, mint['block'], head, [rpc.TRANSFER, pdev], address=token, span=TOKEN_SPAN) + \
        rpc.logs(CHAIN, mint['block'], head, [rpc.TRANSFER, None, pdev], address=token, span=TOKEN_SPAN)
    erc = []
    for asset in (token_gate.WETH, token_gate.USDG):
        erc += rpc.logs(CHAIN, lo, head, [rpc.TRANSFER, pdev], address=asset, span=TOKEN_SPAN)
        erc += rpc.logs(CHAIN, lo, head, [rpc.TRANSFER, None, pdev], address=asset, span=TOKEN_SPAN)
    tok = [lg for lg in tok if len(lg['topics']) == 3]
    erc = [lg for lg in erc if len(lg['topics']) == 3]
    key = lambda lg: (int(lg['blockNumber'], 16), int(lg['logIndex'], 16))   # noqa: E731
    tok.sort(key=key)
    erc.sort(key=key)
    dropped = max(0, len(tok) - MAX_EVENTS)
    tok = tok[-MAX_EVENTS:] if dropped else tok

    rc = _receipts([r[4] for r in rows if r[1] == dev] + [lg['transactionHash'] for lg in tok + erc])
    total = deep_dev.supply(token)
    usdg_dec = int(_call(token_gate.USDG, DECIMALS) or '0x6', 16)
    events, other_tokens = [], {}
    tok_txs = {lg['transactionHash'] for lg in tok}

    for b, f, t, v, h in rows:
        eth = round(int(v, 16) / 1e18, 6)
        if t == dev:
            events.append({'k': 'eth_in', 'b': b, 'tx': h, 'a': f, 'eth': eth})
            continue
        r = rc[h]
        back = _transfers_to(r, dev)
        mine = sum(raw for a, raw in back if a == token)
        if h == mint['tx']:
            events.append({'k': 'launch', 'b': b, 'tx': h, 'a': t, 'eth': eth, 'pct': _pct(mine, total) if mine else None})
        elif mine:
            events.append({'k': 'buy', 'b': b, 'tx': h, 'a': t, 'eth': eth, 'pct': _pct(mine, total)})
        elif t == token_gate.WETH:
            events.append({'k': 'wrap', 'b': b, 'tx': h, 'a': t, 'eth': eth})
        elif back and back[0][0] not in (token_gate.WETH, token_gate.USDG):
            other_tokens.setdefault(back[0][0], None)
            events.append({'k': 'buy_other', 'b': b, 'tx': h, 'a': t, 'eth': eth, 'tk': back[0][0]})
        elif t in members:
            events.append({'k': 'fund', 'b': b, 'tx': h, 'a': t, 'eth': eth})
        else:
            events.append({'k': 'eth_out', 'b': b, 'tx': h, 'a': t, 'eth': eth})

    if not any(e['k'] == 'launch' for e in events):     # a launch paid with no ETH (or below dust): still the launch
        tx = rpc.call(CHAIN, 'eth_getTransactionByHash', [mint['tx']], tries=3) or {}
        r = rc.get(mint['tx']) or _receipts([mint['tx']])[mint['tx']]
        rc[mint['tx']] = r
        mine = sum(raw for a, raw in _transfers_to(r, dev) if a == token)
        events.append({'k': 'launch', 'b': mint['block'], 'tx': mint['tx'], 'a': (tx.get('to') or mint.get('factory') or '').lower(),
                       'eth': round(int(tx.get('value') or '0x0', 16) / 1e18, 6), 'pct': _pct(mine, total) if mine else None})
    launch_tok = {e['tx'] for e in events if e['k'] in ('launch', 'buy')}
    for lg in tok:
        f, t = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
        raw = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
        h, b = lg['transactionHash'], int(lg['blockNumber'], 16)
        r = rc[h]
        if t == dev and f == dev:
            continue
        if t == dev:
            if h in launch_tok:
                continue                                   # already counted with the ETH it cost
            if h == mint['tx']:
                k = 'launch_tok'
            elif _has_swap(r):
                k = 'tok_buy'
            elif f == '0x' + '0' * 40:
                k = 'tok_mint'
            else:
                k = 'tok_in'
            events.append({'k': k, 'b': b, 'tx': h, 'a': f, 'pct': _pct(raw, total)})
        else:
            if t in token_gate.BURN:
                k = 'burn'
            elif token_gate._sold_in(r, dev):
                k = 'sell'
            elif t in members:
                k = 'tok_side'
            else:
                k = 'tok_out'                               # contract or wallet: decided with the node kinds below
            events.append({'k': k, 'b': b, 'tx': h, 'a': t, 'pct': _pct(raw, total)})

    wraps = {e['tx'] for e in events if e['k'] == 'wrap'}
    grouped = {}
    for lg in erc:
        h = lg['transactionHash']
        if h in tok_txs or h in launch_tok or h in wraps:
            continue                                       # part of a token buy or sale, or the WETH of a wrap
        f, t = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
        raw = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
        weth = lg['address'].lower() == token_gate.WETH
        amount = raw / 1e18 if weth else raw / 10 ** usdg_dec
        side = 'in' if t == dev else 'out'
        swap = _has_swap(rc[h])
        if weth and side == 'in' and not swap and f == '0x' + '0' * 40:
            # WETH minted to the dev: ETH wrapped from a smart wallet (no direct ETH transfer to see). Not a burn address.
            events.append({'k': 'wrap', 'b': int(lg['blockNumber'], 16), 'tx': h, 'a': token_gate.WETH, 'eth': round(amount, 6)})
            continue
        # A swap moves WETH / USDG through several contracts in one transaction: one event per transaction and side.
        g = (h, side, weth) if swap else (h, side, weth, f, t)
        if g not in grouped:
            grouped[g] = {'k': ('swap_' if swap else ('weth_' if weth else 'usdg_')) + side, 'b': int(lg['blockNumber'], 16), 'tx': h,
                          'a': f if side == 'in' else t, 'asset': 'WETH' if weth else 'USDG', 'amt': 0.0}
            events.append(grouped[g])
        grouped[g]['amt'] += amount
        if swap and token_gate.POOL_MANAGER in (f, t):
            grouped[g]['a'] = token_gate.POOL_MANAGER
    for g in grouped.values():
        g['amt'] = round(g['amt'], 6 if g['asset'] == 'WETH' else 2)

    # Sales by wallets of the dev's group (deep check + token-flow scan of token_gate): a side wallet that sold.
    seen = {e['tx'] for e in events if e['k'] == 'sell'}
    for s_ in list(deep.get('sold') or []) + list((entry.get('scan') or {}).get('sold') or []):
        w, h = s_.get('wallet'), (s_.get('tx') or '').split(':')[0]
        if not w or w == dev or not h or h in seen or s_.get('via') in ('lp', 'rug'):      # liquidity taken out is not a sale
            continue
        seen.add(h)
        m_ = members.get(w) or {}
        events.append({'k': 'side_sell', 'b': s_['block'], 'tx': h, 'a': w, 'pct': _pct(int(s_['raw']), total),
                       'via': (m_.get('via') if m_.get('via') != 'seed' else 'token') or 'token'})
        if w not in members:                               # sold, seen by the token-flow scan only: it is in the group
            members[w] = {'via': 'token', 'hop': 1}

    # Side wallets of the deep check, with what they hold now.
    side = []
    for a, m in members.items():
        if a == dev:
            continue
        via = m.get('via')
        if via == 'seed':                                  # reached by the token flow of token_gate (the dev passed it on)
            via = 'token'
        side.append({'a': a, 'via': via, 'from': m.get('from') or (dev if m.get('hop') == 1 else None), 'eth': m.get('eth'),
                     'b': m.get('block'), 'tx': m.get('tx'), 'pct': _pct(_balance(token, a), total)})

    # Node kinds (contract / wallet / service), labels and nonces.
    addrs = {e['a'] for e in events} | {s['a'] for s in side} | {s['from'] for s in side if s.get('from')}
    addrs -= token_gate.BURN
    addrs.discard(dev)
    kinds = token_gate._code_kind(addrs) if addrs else {}
    eoas = sorted(a for a in addrs if kinds.get(a) == 'eoa')
    nonces = dict(zip(eoas, rpc.batch(CHAIN, [('eth_getTransactionCount', [a, 'latest']) for a in eoas], workers=4))) if eoas else {}
    nodes = {}
    for a in addrs:
        n = nonces.get(a)
        n = int(n, 16) if n else None
        if a in members:
            k = 'side'
        elif a in services or (n is not None and n >= deep_dev.SERVICE_NONCE):
            k = 'service'
        elif kinds.get(a) == 'contract':
            k = 'contract'
        else:
            k = 'wallet'
        nodes[a] = {'k': k}
        if n is not None:
            nodes[a]['n'] = n
        label = KNOWN.get(a) or LAUNCHPAD_CONTRACTS.get(a) or (a == token and symbol)
        if a == mint.get('factory') and not label:
            label = 'launchpad'
        if label:
            nodes[a]['l'] = label
    # Who already launched tokens on Pons: the dev, who sent him money, his funder and its other wallets.
    # Order: the dev, who sent him money before the launch (biggest first), his funder's wallets, then the later senders.
    ins = sorted((e for e in events if e['k'] in ('eth_in', 'usdg_in', 'weth_in') and e['a'] not in token_gate.BURN),
                 key=lambda e: (e['b'] >= mint['block'], -(e.get('eth') or e.get('amt') or 0)))
    look = [dev] + [e['a'] for e in ins if e['b'] < mint['block']] + [s_['a'] for s_ in side if s_['via'] in ('funder', 'sibling')] + \
        [e['a'] for e in ins if e['b'] >= mint['block']]
    look = [a for a in dict.fromkeys(look) if a == dev or kinds.get(a) == 'eoa']
    launches = pons_launches(look, head, launches_known) if look else {}
    for a, lst in launches.items():
        others = [t for b, t in lst if t != token]
        if a != dev and others and a in nodes:
            nodes[a]['lc'] = len(others)
            nodes[a]['lt'] = [t for t in others[-6:]]
    dev_launches = [t for b, t in launches.get(dev, []) if t != token]
    for e in events:
        if e['k'] == 'tok_out':
            e['k'] = 'tok_contract' if nodes.get(e['a'], {}).get('k') == 'contract' else 'tok_wallet'
        if e['a'] in token_gate.BURN:
            nodes.setdefault(e['a'], {'k': 'burn'})
    for a in other_tokens:
        other_tokens[a] = _symbol(a)
    lsym = {t: _symbol(t) for t in {t for n in nodes.values() for t in n.get('lt', [])} | set(dev_launches[-6:])}
    for n in nodes.values():
        if n.get('lt'):
            n['lt'] = [lsym.get(t) or t[:8] for t in n['lt']]
    # ETH paid in the buys outside the window (the transaction value; a buy paid in WETH shows no ETH).
    late = sorted({e['tx'] for e in events if e['k'] == 'tok_buy'})
    if late:
        txs = dict(zip(late, rpc.batch(CHAIN, [('eth_getTransactionByHash', [h]) for h in late], workers=4)))
        for e in events:
            tx = txs.get(e['tx']) if e['k'] == 'tok_buy' else None
            if tx and (tx.get('from') or '').lower() == dev and int(tx.get('value') or '0x0', 16):
                e['eth'] = round(int(tx['value'], 16) / 1e18, 6)

    blocks = {e['b'] for e in events} | {s['b'] for s in side if s.get('b')} | {mint['block'], lo, hi}
    times = rpc.block_times(CHAIN, sorted(blocks))
    for e in events:
        e['ts'] = times.get(e['b'])
        if e.get('tk'):
            e['sym'] = other_tokens.get(e['tk'])
    for s in side:
        s['ts'] = times.get(s['b']) if s.get('b') else None
    events.sort(key=lambda e: (e['b'], e['tx']))

    bal = rpc.call(CHAIN, 'eth_getBalance', [dev, 'latest'], tries=3)
    nonce = rpc.call(CHAIN, 'eth_getTransactionCount', [dev, 'latest'], tries=3)
    held = _balance(token, dev)
    sold = [e for e in events if e['k'] == 'sell']
    out = {
        'v': VERSION, 'token': token, 'sym': symbol, 'dev': dev, 'builtAt': int(time.time()), 'head': head,
        'launch': {'b': mint['block'], 'ts': times.get(mint['block']), 'tx': mint['tx'], 'factory': mint.get('factory')},
        'win': {'lo': lo, 'hi': hi, 'loTs': times.get(lo), 'hiTs': times.get(hi), 'pre': deep_dev.PRE_HOURS, 'post': deep_dev.POST_HOURS},
        'now': {'eth': round(int(bal, 16) / 1e18, 6) if bal else None, 'nonce': int(nonce, 16) if nonce else None, 'pct': _pct(held, total)},
        'deep': {'status': deep.get('status'), 'holdPct': deep.get('holdPct'), 'linked': deep.get('linked')},
        'sold': len(sold), 'sideSold': sum(1 for e in events if e['k'] == 'side_sell'), 'dropped': dropped, 'events': events,
        'side': side, 'nodes': nodes, 'devLaunches': {'n': len(dev_launches), 'sym': [lsym.get(t) or t[:8] for t in dev_launches[-6:]]},
        'secs': round(time.time() - t0, 1),
    }
    out['_rows'] = rows        # the window rows, for the caller to keep (removed before the map is written)
    return out


def run(head=None, tokens=None):
    """Maps for the radar list (deep watch file); keeps the others' old maps out (only the list is shown)."""
    head = head or rpc.head(CHAIN)
    cache = token_gate.load_cache()
    watch = json.loads(deep_dev.WATCH_FILE.read_text())
    tokens = tokens or [(t['token'], t['symbol']) for t in watch['tokens']]
    out = {'version': VERSION, 'chain': CHAIN, 'builtAt': int(time.time()), 'head': head, 'tokens': {}}
    for token, sym in tokens:
        entry = cache['tokens'].get(token) or {}
        try:
            m = build(token, sym, entry, head)
        except deep_dev.Incomplete as e:
            log(f'  devmap {sym:<10} ERROR {e}')
            continue
        if not m:
            log(f'  devmap {sym:<10} no dev')
            continue
        m.pop('_rows', None)
        out['tokens'][token] = m
        kinds = defaultdict(int)
        for e in m['events']:
            kinds[e['k']] += 1
        log(f"  devmap {sym:<10} {len(m['events'])} moves {dict(kinds)} side {len(m['side'])} sold {m['sold']} ({m['secs']}s)")
    OUT.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    log(f"devmap: {len(out['tokens'])} tokens -> {OUT.relative_to(token_gate.ROOT)}")
    return out


def main(argv):
    if len(argv) > 1:
        token = argv[1].lower()
        entry = token_gate.load_cache()['tokens'].get(token) or {}
        m = build(token, argv[2] if len(argv) > 2 else token[:8], entry, rpc.head(CHAIN))
        m and m.pop('_rows', None)
        print(json.dumps(m, indent=1))
    else:
        run()


if __name__ == '__main__':
    main(sys.argv)
