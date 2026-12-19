"""Launchpad where each token of the map was launched, read from the Robinhood chain.

  - V4 pools: the PoolManager's Initialize event names the pool's hook contract, and each launchpad
    deploys its pools with its own hook (Pons v3, Pons v2, Long/Bankr, Fobo, O1, Clank, EasyA...).
  - V2/V3 pairs: factory() of the pair (old Pons pools, Goo).
Hooks and factories were matched to launchpads with the dex id GeckoTerminal gives their pools
(read on 18/12/2026). Unknown hooks with many pools are listed with --hooks, to be checked by hand.

Only launchpads whose token page link was verified get a link (`token`); the others show the logo
with a link to the launchpad itself, or nothing.

Usage: NEXORA_CACHE=DIR python3 scripts/radar/launchpads.py [--hooks]
Output: data/nexora_launchpads.json  {generated_at, launchpads: {key: {...}}, tokens: {address: {lp, pool}}}
"""
import json
import os
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
from keccak import topic  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache'))
CHAIN = 'robinhood'
POOL_MANAGER = '0x8366a39cc670b4001a1121b8f6a443a643e40951'
T_INIT_V4 = topic('Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)')
ZERO = '0x' + '0' * 40
UA = {'user-agent': 'nexora-research/0.1', 'accept': 'application/json'}

# key -> name, site, token page ('{ca}' = token address; None = not verified, no token link)
LAUNCHPADS = {
    'pons': {'name': 'Pons', 'site': 'https://ponsfamily.com', 'token': 'https://ponsfamily.com/launchpad/{ca}'},
    'long': {'name': 'Long', 'site': 'https://long.xyz', 'token': None},
    'bankr': {'name': 'Bankr', 'site': 'https://bankr.bot', 'token': None},
    'fobo': {'name': 'Fobo', 'site': None, 'token': None},
    'o1': {'name': 'O1', 'site': None, 'token': None},
    'clank': {'name': 'Clank', 'site': None, 'token': None},
    'easya': {'name': 'EasyA Kickstart', 'site': None, 'token': None},
    'goo': {'name': 'Goo', 'site': None, 'token': None},
}
# hook contract -> launchpad (GeckoTerminal dex id of sample pools in the comment)
HOOKS = {
    '0xb496109611aafb4f4b3792fff19f7bc80e5d65cc': 'pons',    # pons-v3
    '0xe5e702641ea86f4ae6cc3cdaed2b886f976be044': 'pons',    # pons-v2-dex
    '0x4e3468951d49f2eea976ed0d6e75ffcb44a9a544': 'doppler',  # long-xyz and bankr-robinhood (same hook)
    '0x0af57f62982d03066ef917acad87f771c06528ec': 'fobo',
    '0x778b0c4eea7d35d66513b587ba87fc9084b0eacc': 'o1',
    '0x0310cfebe1d7a69f2414f6595bbe9d17c5342acc': 'o1',
    '0xd405e0dff2d0cc7eaa48b3aec2e3f2456c072000': 'clank',   # clank-trade
    '0x14bcc18fdb0e7a427122b9c2f1a40ff7d63eaacc': 'easya',   # easya-kickstart-robinhood
}
FACTORIES = {
    '0x1f7d7550b1b028f7571e69a784071f0205fd2efa': 'pons',    # pons-dot-family (Pons V3 factory)
    '0x221a6239e40709792b0d4bdc140fa36158cd41c7': 'goo',     # goo-exchange
}
GECKO_DEX = {   # GeckoTerminal dex id -> launchpad (venues the radar already read)
    'pons-v3': 'pons', 'pons-v2': 'pons', 'pons-v2-dex': 'pons', 'pons-dot-family': 'pons', 'pons': 'pons',
    'long-xyz': 'long', 'bankr-robinhood': 'bankr', 'fobo': 'fobo', 'o1-launchpad-robinhood': 'o1',
    'clank-trade': 'clank', 'easya-kickstart-robinhood': 'easya', 'goo-exchange': 'goo',
}


def log(*a):
    print(datetime.now().strftime('%H:%M:%S'), *a, flush=True)


def scan_hooks(end):
    """pool id -> [hooks, block, currency0, currency1] for V4 pools with a hook (incremental cache)."""
    f = CACHE / 'v4hooks.json'
    have = json.loads(f.read_text()) if f.exists() else {'end': -1, 'pools': {}}
    start = have['end'] + 1
    step = 10_000_000
    for lo in range(start, end + 1, step):
        hi = min(lo + step - 1, end)
        got = rpc.logs(CHAIN, lo, hi, [T_INIT_V4], address=POOL_MANAGER, span=1_000_000, workers=4)
        n = 0
        for l in got:
            d = l['data'][2:]
            hooks = '0x' + d[128 + 24:192]
            if hooks != ZERO:
                have['pools'][l['topics'][1]] = [hooks, int(l['blockNumber'], 16),
                                                 rpc.unpad(l['topics'][2]), rpc.unpad(l['topics'][3])]
                n += 1
        have['end'] = hi
        f.write_text(json.dumps(have))
        log('initialize', lo, hi, len(got), 'with hook', n, 'total', len(have['pools']))
    return have['pools']


def factories(pairs):
    f = CACHE / 'factories.json'
    have = json.loads(f.read_text()) if f.exists() else {}
    todo = [p for p in pairs if p not in have]
    if todo:
        res = rpc.batch(CHAIN, [('eth_call', [{'to': p, 'data': '0xc45a0155'}, 'latest']) for p in todo], workers=4)
        for p, r in zip(todo, res):
            have[p] = rpc.unpad(r) if r and len(r) >= 66 else ''
        f.write_text(json.dumps(have))
    return have


def gecko(path):
    req = urllib.request.Request('https://api.geckoterminal.com/api/v2' + path, headers=UA)
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception:  # noqa: BLE001
            time.sleep(7 * (i + 1))
    return None


def doppler_split(token, venues):
    """Long and Bankr launch through the same hook: GeckoTerminal says which, else the address suffix."""
    for v in venues:
        if v in ('long-xyz', 'bankr-robinhood'):
            return GECKO_DEX[v]
    if token.endswith('1e18'):
        return 'long'
    if token.endswith('ba3'):
        return 'bankr'
    return None


def map_tokens():
    """Tokens the site can show: the radar and every position of the scored wallets."""
    radar = json.loads((ROOT / 'data/nexora_token_radar.json').read_text())
    scores = json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())
    venues = {}
    out = set()
    for t in radar.get('tokens', []):
        out.add(t['token'])
        venues[t['token']] = [v for v in t.get('venues') or [] if isinstance(v, str)]
    for w in scores.get('wallets', []):
        for p in w.get('positions') or []:
            if p.get('token'):
                out.add(p['token'])
    return out, venues


def main():
    end = rpc.head(CHAIN) - 50
    pools = scan_hooks(end)
    if '--hooks' in sys.argv:
        count = Counter(v[0] for v in pools.values())
        for hooks, n in count.most_common(40):
            print(n, hooks, HOOKS.get(hooks, '?'))
        return
    tokens, venues = map_tokens()
    log('map tokens', len(tokens))
    by_token = defaultdict(list)          # token -> [(block, launchpad, pool)]
    for pid, (hooks, block, c0, c1) in pools.items():
        lp = HOOKS.get(hooks)
        if not lp:
            continue
        for tok in (c0, c1):
            if tok in tokens:
                by_token[tok].append((block, lp, pid))
    pairs = json.loads((CACHE / 'pairs.json').read_text()) if (CACHE / 'pairs.json').exists() else {}
    mine = {p: v for p, v in pairs.items() if set(v) & tokens}
    fac = factories(sorted(mine))
    for p, (t0, t1) in mine.items():
        lp = FACTORIES.get(fac.get(p, ''))
        if lp:
            for tok in (t0, t1):
                if tok in tokens:
                    by_token[tok].append((0, lp, p))
    out = {}
    for tok in tokens:
        found = sorted(by_token.get(tok, []))
        lp, pool = (found[0][1], found[0][2]) if found else (None, None)
        if not lp:
            lp = next((GECKO_DEX[v] for v in venues.get(tok, []) if v in GECKO_DEX), None)
        if lp == 'doppler':
            lp = doppler_split(tok, venues.get(tok, []))
        if lp:
            out[tok] = {'lp': lp, 'pool': pool}
    log('classified', len(out), dict(Counter(v['lp'] for v in out.values())))
    doc = {'generated_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'source': 'Robinhood PoolManager Initialize hooks + pair factory()',
           'launchpads': LAUNCHPADS, 'tokens': dict(sorted(out.items()))}
    (ROOT / 'data/nexora_launchpads.json').write_text(json.dumps(doc, indent=1))


if __name__ == '__main__':
    main()
