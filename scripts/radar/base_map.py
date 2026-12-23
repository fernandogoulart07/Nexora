"""CARTEIRA DO DEV for the Base tokens: the map of dev_map.py, read on Base.

Same file format and same rules. What changes is how the dev's ETH around the launch is found: Base blocks are full, so
instead of reading every block of the window (3 h before to 1 h after the launch) the balance and the nonce of the dev at
points of the window say where something moved. Splitting the intervals that changed gives the exact blocks, and only those
are read. ETH that came through a contract (a bridge, for example) changes the balance with no direct transfer in the
block: it is not shown, like on the Robinhood map.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import base_tokens as bt  # noqa: E402  (first: it sets the Base constants of the shared engines)
import dev_map  # noqa: E402
import rpc  # noqa: E402

bw = bt.bw
CREATE2 = '0x4e59b44847b379578588920ca78fbf26c0b4956c'      # the public deployer contract: launched with no launchpad
MAX_MOVES = 400                                            # blocks where the dev's ETH moved; more than this = unread
PARTS = 32

dev_map.CHAIN, dev_map.TOKEN_SPAN, dev_map.STABLE = 'base', bw.SPAN, 'USDC'
dev_map.KNOWN = {bw.WETH: 'WETH', bw.USDC: 'USDC', bw.POOL_MANAGER: 'Uniswap v4', CREATE2: 'CREATE2'}


def ask(calls, size=50):
    """rpc.batch, asking again only for what did not come. A gap left is an error (the map is not built)."""
    out = rpc.batch('base', calls, size=size, workers=6)
    for _ in range(3):
        miss = [i for i, r in enumerate(out) if r is None]
        if not miss:
            return out
        for i, r in zip(miss, rpc.batch('base', [calls[i] for i in miss], size=size, workers=3)):
            out[i] = r
    if any(r is None for r in out):
        raise bt.deep_dev.Incomplete('state of the dev wallet missing')
    return out


def moves(dev, lo, hi):
    """The blocks in (lo, hi] where the balance or the nonce of the dev changed."""
    state = {}

    def read(blocks):
        blocks = sorted(b for b in set(blocks) if b not in state)
        res = ask([c for b in blocks for c in (('eth_getBalance', [dev, hex(b)]), ('eth_getTransactionCount', [dev, hex(b)]))])
        for k, b in enumerate(blocks):
            state[b] = (int(res[2 * k], 16), int(res[2 * k + 1], 16))
    edges = sorted({lo + (hi - lo) * i // PARTS for i in range(PARTS + 1)})
    read(edges)
    todo, out = list(zip(edges, edges[1:])), []
    while todo:
        todo = [(a, b) for a, b in todo if state[a] != state[b]]
        out += [b for a, b in todo if b - a == 1]
        todo = [(a, b) for a, b in todo if b - a > 1]
        if len(todo) + len(out) > MAX_MOVES:
            raise bt.deep_dev.Incomplete('too many moves in the launch window')
        mids = [(a + b) // 2 for a, b in todo]
        read(mids)
        todo = [x for (a, b), m in zip(todo, mids) for x in ((a, m), (m, b))]
    return sorted(out)


def window_rows(dev, lo, hi):
    """The dev's direct ETH transfers in the window, as deep_dev.scan gives them: [block, from, to, value_hex, hash]."""
    blocks = moves(dev, lo, hi)
    out = []
    for b, blk in zip(blocks, ask([('eth_getBlockByNumber', [hex(b), True]) for b in blocks], size=4)):
        for t in blk['transactions']:
            f, to, v = t['from'].lower(), (t.get('to') or '').lower(), t.get('value') or '0x0'
            if dev in (f, to) and to and f != to and int(v, 16) >= bt.deep_dev.DUST_WEI:
                out.append([b, f, to, v, t['hash']])
    return out


def pulse(token, entry):
    """What changes when the dev or a wallet linked to him moves: the dev's ETH, nonce, WETH and USDC, and the token balance
    of every wallet of the group. The same pulse = nothing happened, and the map does not need to be built again."""
    dev = entry['mint']['signer']
    group = sorted(set((entry.get('deep') or {}).get('members') or {}) | {dev})
    bal = lambda t, a: ('eth_call', [{'to': t, 'data': dev_map.BALANCE_OF + a[2:].rjust(64, '0')}, 'latest'])   # noqa: E731
    return ask([('eth_getBalance', [dev, 'latest']), ('eth_getTransactionCount', [dev, 'latest']), bal(bw.WETH, dev), bal(bw.USDC, dev)] +
               [bal(token, a) for a in group])


def build(token, symbol, entry, head, rows=None):
    mint, deep = entry.get('mint') or {}, entry.get('deep') or {}
    if not mint.get('signer') or not mint.get('block'):
        return None
    lo, hi = deep.get('window') or [max(bt.clock()['oldest'], mint['block'] - 54_000), min(head, mint['block'] + 18_000)]
    if rows is None:
        # a window that starts before the state the node keeps cannot be read: the map would miss moves without saying so
        rows = window_rows(mint['signer'], lo, hi)
    return dev_map.build(token, symbol, dict(entry, deep=dict(deep, window=[lo, hi])), head, window_rows=rows)


if __name__ == '__main__':
    import json
    cache = bt.token_gate.load_cache()['tokens']
    for tok in sys.argv[1:] or [t['token'] for t in json.loads(bt.WATCH_FILE.read_text())['tokens']]:
        try:
            m = build(tok, tok[:8], cache[tok], bt.clock()['head'])
        except Exception as e:  # noqa: BLE001
            print(tok, type(e).__name__, str(e)[:200])
            continue
        from collections import Counter
        print(tok, m['secs'], 's rows', len(m.pop('_rows')), Counter(e['k'] for e in m['events']), 'side', len(m['side']), 'sold', m['sold'], m['now'], 'bytes', len(json.dumps(m)))
