"""Real cases for the dev wallet map (Fase AF, 21/12/2026): tokens that are OUT of the radar, read on the chain.

The owner asked for Mandy to show, with real tokens, why a token never makes the list ("esse token o dev vendeu, esse o
dev vendeu na carteira lateral, este o dev recebeu de uma carteira suspeita que já fez vários lançamentos..."). Each case
below was found on the Robinhood chain on 21/12/2026 (nothing made up; the page shows the transactions):

  NYSE    the dev sold 15% of the supply in 2 sales (token_gate: DEV_SOLD)
  HRGL    the dev funded 3 new wallets with ETH 75 min before the launch; one of them sold (deep_dev: DEV_SIDE_WALLET_SOLD)
  Mike    the dev got 29.39 ETH from a wallet that launched 5 Pons tokens that day, sold twice and passed 1.3% of the
          supply to each of 28 wallets that all sold within seconds
  HARAMBE the dev got ETH from a wallet that launched 5 other Pons tokens, then sold

Each map is the same as the radar's (dev_map.build) plus 'case'. Output: data/nexora_dev_cases.json (not public);
wallets_v3.write_devmaps writes one small file per case next to the radar maps, and the page lists them as REAL CASES.
The gate and deep entries of the cases are kept in data/nexora_dev_cases_cache.json (a dev that sold stays sold).

  NEXORA_CACHE=PASTA python3 scripts/radar/dev_cases.py
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import rpc  # noqa: E402
import token_gate  # noqa: E402

VERSION = 1
CHAIN = token_gate.CHAIN
OUT = token_gate.ROOT / 'data/nexora_dev_cases.json'
CACHE = token_gate.ROOT / 'data/nexora_dev_cases_cache.json'
# (token, symbol, kind): kind = what the case shows first (the page and Mandy read the facts of the map itself)
CASES = [
    ('0x2e3af3c78dde94b51a703108eec05abb31064a52', 'NYSE', 'sold'),
    ('0x4e25fc4ca42f79d59c5076d5c944ef69a111f086', 'HRGL', 'side'),
    ('0x5fe4175522f4826cf873881c69b583a7ce32b863', 'Mike', 'serial'),
    ('0xfecdd53a8078182a4af0634b969f706f4423d935', 'HARAMBE', 'serial'),
]


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def entry_for(token, head, gate, cache):
    """The token_gate entry (mint + token-flow scan) and the deep check, from the caches or read now."""
    e = dict(cache.get(token) or gate.get(token) or {})
    if not e.get('mint'):
        e['mint'] = token_gate.first_mint(token, head)
    if not (e.get('scan') or {}).get('cluster'):
        e['scan'] = token_gate.dev_scan(token, e['mint']['block'], head, {e['mint']['signer']}, skip_tx=e['mint']['tx'])
    d = e.get('deep')
    if not d or d.get('status') not in ('SOLD', 'CLEAN', 'TOO_WIDE'):
        e['deep'] = deep_dev.check(token, e, head, None)
    return e


def run():
    head = rpc.head(CHAIN)
    gate = token_gate.load_cache()['tokens']
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    out = {'version': VERSION, 'chain': CHAIN, 'builtAt': int(time.time()), 'head': head, 'cases': []}
    for token, sym, kind in CASES:
        e = entry_for(token, head, gate, cache)
        cache[token] = e
        CACHE.write_text(json.dumps(cache, separators=(',', ':')) + '\n')
        m = dev_map.build(token, sym, e, head)
        if not m:
            log(f'  case {sym:<8} no dev')
            continue
        m.pop('_rows', None)
        m['case'] = kind
        m['deep']['status'] = (e.get('deep') or {}).get('status')
        out['cases'].append(m)
        lc = {a: n['lc'] for a, n in m['nodes'].items() if n.get('lc')}
        log(f"  case {sym:<8} {len(m['events'])} moves, dev sold {m['sold']}, side sold {m['sideSold']}, funders with launches {lc} ({m['secs']}s)")
    OUT.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    log(f"dev cases: {len(out['cases'])} -> {OUT.relative_to(token_gate.ROOT)}")


if __name__ == '__main__':
    run()
