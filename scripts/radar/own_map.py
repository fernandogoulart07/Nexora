"""The dev wallet map of the site's own token, $NEXORA (22/12/2026, owner's request).

Same reading and same rules as every other token (token_gate.dev_scan, deep_dev.check, dev_map.build): if the dev or a side
wallet ever sells, the map says so. Token address and ticker come from scripts/token_bar.py. Output (not public):
data/nexora_own_dev_map.json = {map, entry}; wallets_v3.write_devmaps publishes the map next to the radar maps.

  NEXORA_CACHE=PASTA python3 scripts/radar/own_map.py      # ~3 min the first time (launch window), then site build
"""
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1])]
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import rpc  # noqa: E402
import token_bar  # noqa: E402
import token_gate  # noqa: E402

OUT = token_gate.ROOT / 'data/nexora_own_dev_map.json'


def run():
    token, sym = token_bar.TOKEN['ca'].lower(), token_bar.TOKEN['ticker']
    head = rpc.head(token_gate.CHAIN)
    mint = token_gate.first_mint(token, head)
    entry = {'mint': mint, 'scan': token_gate.dev_scan(token, mint['block'], head, {mint['signer']}, skip_tx=mint['tx'])}
    entry['deep'] = deep_dev.check(token, entry, head, None)
    if entry['deep'].get('status') not in ('CLEAN', 'SOLD', 'TOO_WIDE'):
        raise SystemExit(f"own map: the deep check did not finish ({entry['deep'].get('status')}); the old map stays")
    m = dev_map.build(token, sym, entry, head)
    if not m:
        raise SystemExit('own map: no dev found; the old map stays')
    m.pop('_rows', None)
    OUT.write_text(json.dumps({'map': m, 'entry': entry}, separators=(',', ':')) + '\n')
    print(f"own map: {sym} dev {m['dev']}, {len(m['events'])} moves, sold {m['sold']}, side sold {m['sideSold']}, "
          f"holds {m['now']['pct']}% -> {OUT.relative_to(token_gate.ROOT)}")


if __name__ == '__main__':
    run()
