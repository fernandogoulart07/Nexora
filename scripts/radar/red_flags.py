"""Fresh red-flag tokens to use as examples in the videos (owner's rule, 22/12/2026: from the next videos on, the red-flag
tokens must be other ones; the good tokens may stay).

Reads every Pons launch of the last N hours on the Robinhood chain (factory event: token + creator) and what each creator did
with the token he launched. A sale = the token left the creator in a transaction with a DEX swap or that paid him in WETH /
USDG (token_gate._sold_in, the same rule as the site). Nothing is judged here: it prints the numbers and writes them to a
folder. Pick from it, then confirm the pick with check() (token_gate.dev_scan) before a video uses it.

  python3 scripts/radar/red_flags.py 36 FOLDER          # sweep (about 40 s for 36 h)
  python3 scripts/radar/red_flags.py check 0xTOKEN ...  # the site's own dev scan of the picks
  used in videos and the bank of cases: out/video-red-flags/
"""

import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dev_map  # noqa: E402
import rpc  # noqa: E402
import token_gate as tg  # noqa: E402

C = tg.CHAIN
BLOCKS_H = 36_000          # 0.1 s per block


def read_all(keys, call_for):
    """Batched reads, asked again for what a batch did not bring; stops if something is still missing."""
    got = {}
    for _ in range(5):
        miss = [k for k in keys if k not in got]
        if not miss:
            return got
        for k, r in zip(miss, rpc.batch(C, [call_for(k) for k in miss], workers=4, fast=True)):
            if r:
                got[k] = r
    raise SystemExit(f'{len([k for k in keys if k not in got])} of {len(keys)} reads missing: run again')


def text(raw):
    try:
        b = bytes.fromhex(raw[2:])
        return b[64:64 + int.from_bytes(b[32:64], 'big')].decode('utf8', 'replace')
    except (ValueError, TypeError):
        return '?'


def sweep(hours, folder):
    head = rpc.head(C)
    start = int(head - hours * BLOCKS_H)
    made = {}
    for lg in rpc.logs(C, start, head, [dev_map.PONS_CREATED], address=dev_map.PONS_FACTORY, span=200_000, workers=3):
        made[rpc.unpad(lg['topics'][1])] = {'dev': rpc.unpad(lg['topics'][2]), 'block': int(lg['blockNumber'], 16), 'tx': lg['transactionHash']}
    devs = sorted({m['dev'] for m in made.values()})
    out, got = collections.defaultdict(list), collections.Counter()
    for i in range(0, len(devs), 300):
        pads = [rpc.pad(d) for d in devs[i:i + 300]]
        for side, topics in (('out', [rpc.TRANSFER, pads]), ('in', [rpc.TRANSFER, None, pads])):
            for lg in rpc.logs(C, start, head, topics, workers=3):
                m = made.get(lg['address'].lower())
                if not m or len(lg['topics']) != 3:
                    continue
                a, b = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
                raw = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
                if side == 'in' and b == m['dev']:
                    got[lg['address'].lower()] += raw
                elif side == 'out' and a == m['dev'] and b not in tg.BURN and lg['transactionHash'] != m['tx']:
                    out[lg['address'].lower()].append((b, raw, int(lg['blockNumber'], 16), lg['transactionHash']))
    rec = read_all(sorted({x[3] for v in out.values() for x in v}), lambda h: ('eth_getTransactionReceipt', [h]))
    sym = read_all(sorted(made), lambda t: ('eth_call', [{'to': t, 'data': dev_map.SYMBOL}, 'latest']))
    rows = []
    for t, m in made.items():
        ev = [{'to': b, 'pct': round(raw / 1e25, 4), 'sec': (blk - m['block']) / 10, 'tx': h,
               'sold': tg._sold_in(rec[h], m['dev'])} for b, raw, blk, h in out[t]]     # Pons supply = 1 billion, 18 decimals
        s = [e for e in ev if e['sold']]
        rows.append({'token': t, 'symbol': text(sym[t]), 'dev': m['dev'], 'block': m['block'], 'launchTx': m['tx'], 'got': round(got[t] / 1e25, 4),
                     'sold': round(sum(e['pct'] for e in s), 4), 'first': s[0]['sec'] if s else None, 'last': s[-1]['sec'] if s else None, 'moves': ev})
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'red_flags.json').write_text(json.dumps({'head': head, 'hours': hours, 'tokens': rows}, indent=1, ensure_ascii=False))

    sold = [r for r in rows if r['sold']]
    allout = [r for r in sold if r['sold'] >= .99 * r['got'] and r['last'] <= 180]
    print(f"{hours:g} h to block {head}: {len(rows)} launches, {len(devs)} creators; creator sold {len(sold)}, everything within 3 min {len(allout)}")
    line = lambda r: f"  {r['token']} {r['symbol'][:14]:<14} sold {r['sold']:6.2f}% of {r['got']:6.2f}%  first {r['first'] or 0:7.0f}s last {r['last'] or 0:7.0f}s"
    print('biggest dumps')
    for r in sorted(sold, key=lambda r: -r['sold'])[:15]:
        print(line(r))
    print('same creator, 3 or more launches')
    by = collections.defaultdict(list)
    for r in rows:
        by[r['dev']].append(r)
    for d, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        if len(v) >= 3:
            print(' ', d, '\n'.join(['', *map(line, v)]))
    print('creator sold nothing but sent it to one wallet that other creators also use')
    hub = collections.defaultdict(dict)
    for r in rows:
        for e in r['moves']:
            if not e['sold'] and e['pct'] >= .5:
                hub[e['to']][r['token']] = r['symbol']
    for w, v in sorted(hub.items(), key=lambda kv: -len(kv[1])):
        if len(v) >= 2:
            print(' ', w, tg._code_kind([w])[w], v)
    print('same symbol:', collections.Counter(r['symbol'].upper() for r in rows).most_common(8))


def check(tokens):
    head = rpc.head(C)
    for t in tokens:
        m = tg.first_mint(t, head)
        s = tg.dev_scan(t, m['block'], head, {m['signer']}, skip_tx=m['tx'])
        print(t, 'dev', m['signer'], 'wallets', len(s['cluster']), 'burned', s['burned'], 'SOLD' if s['sold'] else 'no sale')
        for e in s['sold'][:8]:
            who = 'dev ' if e['wallet'] == m['signer'] else 'side'
            print(f"   {who} {e['wallet']} {int(e['raw']) / 1e25:.2f}% +{(e['block'] - m['block']) / 10:.1f}s {e['tx'].split(':')[0]}")


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        check([t.lower() for t in sys.argv[2:]])
    else:
        sweep(float(sys.argv[1]), Path(sys.argv[2]))
