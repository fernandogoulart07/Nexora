"""Candidate wallets of the Robinhood radar (research input, nothing here is approved).

Sources, each one recorded per wallet:
  report      the owner's CUBS research report of 18/12/2026 (data/research/cubs-2026-12-18.json)
  lot         radar lot wallets that receive their own tokens (bot executors already excluded)
  retro       historical retrospective wallets (data/nexora_retrospectiva.json)
  early:SYM   first buyers of a seed token (first hours of its pool), signer of the transaction
              and receiver of the tokens (executors that deliver to a contract are left out)
  gecko:SYM   senders of recent public trades >= US$ 50 in trending / new / high-volume pools

Uso: python3 scripts/radar/universe.py [HORAS_INICIAIS=3] [POR_TOKEN=60]
     python3 scripts/radar/universe.py fresh PASTA   (24/12/2026: keeps the wallets already studied and adds new candidates:
       first buyers of the tokens that pass the filter now, recent public trades and the wallets the scan queue left in
       observation; PASTA has the state branch's top10.json and, when saved, scan.json = GET /api/scan of the site)
Saída: data/nexora_universe.json
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CHAIN = 'robinhood'
POOL_MANAGER = '0x8366a39cc670b4001a1121b8f6a443a643e40951'   # Uniswap V4 PoolManager (Robinhood)
GECKO = 'https://api.geckoterminal.com/api/v2'
DEX = 'https://api.dexscreener.com'
_last = [0.0]


def get(url, spacing=0.0):
    wait = _last[0] + spacing - time.time()
    if wait > 0:
        time.sleep(wait)
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1', 'accept': 'application/json'})
            out = json.load(urllib.request.urlopen(req, timeout=30))
            _last[0] = time.time()
            return out
        except Exception:  # noqa: BLE001
            if i == 3:
                raise
            time.sleep(8 + 10 * i)


def gecko(path):
    return get(GECKO + path, spacing=2.3)


def block_at(ts, top=None):
    """First block with timestamp >= ts (binary search on the official RPC)."""
    hi = top or rpc.head(CHAIN)
    lo = max(0, hi - int((time.time() - ts) / rpc.BLOCK_S[CHAIN] * 1.6) - 1000)
    tlo = int(rpc.call(CHAIN, 'eth_getBlockByNumber', [hex(lo), False])['timestamp'], 16)
    if tlo > ts:
        lo = 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        t = int(rpc.call(CHAIN, 'eth_getBlockByNumber', [hex(mid), False])['timestamp'], 16)
        lo, hi = (mid, hi) if t < ts else (lo, mid)
    return hi


def early_buyers(token, created_ms, hours, limit):
    """Signers that received the token straight from the pool in its first hours."""
    top = rpc.head(CHAIN)
    start = block_at(created_ms / 1000 - 60, top)
    end = min(top, start + int(hours * 3600 / rpc.BLOCK_S[CHAIN]))
    rows = rpc.logs(CHAIN, start, end, [rpc.TRANSFER], address=token, span=2_000_000)
    by_tx = {}
    for log in rows:
        by_tx.setdefault(log['transactionHash'], []).append(log)
    # Buys: the token left the pool (V4 PoolManager or the pair itself) in the transaction.
    buys = [h for h, ls in by_tx.items() if any(rpc.unpad(l['topics'][1]) == POOL_MANAGER for l in ls if len(l['topics']) == 3)]
    if not buys:
        senders = {}
        for ls in by_tx.values():
            for l in ls:
                if len(l['topics']) == 3:
                    senders[rpc.unpad(l['topics'][1])] = senders.get(rpc.unpad(l['topics'][1]), 0) + 1
        pool = max(senders, key=senders.get) if senders else None
        buys = [h for h, ls in by_tx.items() if any(len(l['topics']) == 3 and rpc.unpad(l['topics'][1]) == pool for l in ls)]
    buys.sort(key=lambda h: (int(by_tx[h][0]['blockNumber'], 16), int(by_tx[h][0]['logIndex'], 16)))
    txs = rpc.batch(CHAIN, [('eth_getTransactionByHash', [h]) for h in buys[:limit * 3]])
    out = []
    for h, tx in zip(buys, txs):
        if not tx:
            continue
        signer = tx['from'].lower()
        receivers = {rpc.unpad(l['topics'][2]) for l in by_tx[h] if len(l['topics']) == 3}
        if signer in receivers and signer not in {w for w, _ in out}:
            out.append((signer, int(by_tx[h][0]['blockNumber'], 16)))
        if len(out) >= limit:
            break
    return [w for w, _ in out]


def trending_pools():
    seen, pools = set(), []
    for path in ('/networks/robinhood/trending_pools?page=1', '/networks/robinhood/new_pools?page=1',
                 '/networks/robinhood/pools?page=1&sort=h24_volume_usd_desc'):
        for p in gecko(path).get('data', []):
            a = p['attributes']
            fdv = float(a.get('fdv_usd') or 0)
            vol = float((a.get('volume_usd') or {}).get('h24') or 0)
            base = p['relationships']['base_token']['data']['id'].split('_', 1)[1].lower()
            if base in seen or not (0 < fdv <= 1_000_000) or vol < 5_000:
                continue
            seen.add(base)
            pools.append({'pool': a['address'].lower(), 'token': base, 'sym': a['name'].split(' / ')[0], 'fdv': fdv, 'vol24': vol,
                          'dex': p['relationships']['dex']['data']['id']})
    return pools[:24]


def main(hours=3.0, per_token=60):
    wallets = {}

    def add(address, source):
        address = address.lower()
        if len(address) == 42:
            wallets.setdefault(address, {'address': address, 'sources': []})
            if source not in wallets[address]['sources']:
                wallets[address]['sources'].append(source)

    report = json.loads((ROOT / 'data/research/cubs-2026-12-18.json').read_text())
    for w in report['wallets']:
        add(w['address'], 'report')
    lot = json.loads((ROOT / 'data/nexora_radar_lote.json').read_text())
    excluded = {w['address'].lower() for w in json.loads((ROOT / 'data/nexora_radar_wallet_exclusions.json').read_text())['wallets']}
    for w in lot['wallets']:
        if w['network'] == CHAIN and w['address'].lower() not in excluded:
            add(w['address'], 'lot')
    retro = json.loads((ROOT / 'data/nexora_retrospectiva.json').read_text())
    for w in retro['wallets']:
        if w['chain'] == CHAIN:
            add(w['address'], 'retro')

    seeds = report['tokens']
    pairs = get(f"{DEX}/latest/dex/pairs/{CHAIN}/" + ','.join(s['pool'] for s in seeds))['pairs'] or []
    created = {p['pairAddress'].lower(): p.get('pairCreatedAt') for p in pairs}
    for s in seeds:
        if not created.get(s['pool']):
            continue
        try:
            found = early_buyers(s['token'], created[s['pool']], hours, per_token)
        except Exception as exc:  # noqa: BLE001
            print('early buyers failed', s['symbol'], exc)
            continue
        for w in found:
            add(w, 'early:' + s['symbol'])
        print('early', s['symbol'], len(found), flush=True)

    pools = trending_pools()
    for p in pools:
        try:
            data = gecko(f"/networks/robinhood/pools/{p['pool']}/trades?trade_volume_in_usd_greater_than=50")
        except Exception as exc:  # noqa: BLE001
            print('trades failed', p['sym'], exc)
            continue
        senders = {t['attributes']['tx_from_address'].lower() for t in data.get('data', [])}
        for w in senders:
            add(w, 'gecko:' + p['sym'])
        print('gecko', p['sym'], p['dex'], len(senders), flush=True)

    # Contracts are not wallets (routers, executors, pools).
    addrs = sorted(wallets)
    codes = rpc.batch(CHAIN, [('eth_getCode', [a, 'latest']) for a in addrs])
    contracts = [a for a, c in zip(addrs, codes) if c and c not in ('0x', '0x0')]
    for a in contracts:
        wallets[a]['contract'] = True
    out = {
        'version': 1, 'chain': CHAIN, 'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'note': 'Candidates only. Sources are leads, not approval.',
        'seedPools': pools, 'wallets': sorted(wallets.values(), key=lambda w: w['address']),
        'counts': {'wallets': len(wallets), 'contracts': len(contracts)},
    }
    (ROOT / 'data/nexora_universe.json').write_text(json.dumps(out, indent=1) + '\n')
    print('universe', len(wallets), 'contracts', len(contracts))


def fresh(folder, hours=3.0, per_token=40):
    """More candidates on top of the ones already studied: what is good now shows who is good now."""
    out = json.loads((ROOT / 'data/nexora_universe.json').read_text())
    wallets = {w['address']: w for w in out['wallets']}
    before = len(wallets)

    def add(address, source):
        w = wallets.setdefault(address.lower(), {'address': address.lower(), 'sources': []})
        if source not in w['sources']:
            w['sources'].append(source)

    folder = Path(folder)
    top = json.loads((folder / 'top10.json').read_text())
    seeds = {t['token']: t for t in top['list'] + [x for x in top.get('phase2') or [] if x['st'] != 'rej']}
    born = {}
    todo = sorted(seeds)
    for i in range(0, len(todo), 30):
        for p in get(f"{DEX}/tokens/v1/{CHAIN}/" + ','.join(todo[i:i + 30])) or []:
            a = p['baseToken']['address'].lower()
            if p.get('pairCreatedAt'):
                born[a] = min(born.get(a, 1 << 60), p['pairCreatedAt'])
    for t in todo:
        sym = seeds[t]['sym'].lstrip('$')
        if t not in born:
            print('no launch time', sym)
            continue
        try:
            found = early_buyers(t, born[t], hours, per_token)
        except Exception as exc:  # noqa: BLE001
            print('early buyers failed', sym, exc)
            continue
        for w in found:
            add(w, 'early:' + sym)
        print('early', sym, len(found), flush=True)
    try:
        pools = trending_pools()
    except Exception as exc:  # noqa: BLE001
        print('pools failed', exc)
        pools = []
    for p in pools:
        try:
            data = gecko(f"/networks/robinhood/pools/{p['pool']}/trades?trade_volume_in_usd_greater_than=50")
        except Exception as exc:  # noqa: BLE001
            print('trades failed', p['sym'], exc)
            continue
        senders = {t['attributes']['tx_from_address'].lower() for t in data.get('data', [])}
        for w in senders:
            add(w, 'gecko:' + p['sym'])
        print('gecko', p['sym'], len(senders), flush=True)
    scan = folder / 'scan.json'
    if scan.exists():
        for r in json.loads(scan.read_text()).get('recent') or []:
            if r['kind'] == 'wallet':
                add(r['address'], 'scan')
    new = sorted(a for a, w in wallets.items() if 'contract' not in w)
    for a, c in zip(new, rpc.batch(CHAIN, [('eth_getCode', [a, 'latest']) for a in new], fast=True)):
        # an EIP-7702 account (0xef0100...) is a normal wallet
        if c and c not in ('0x', '0x0') and not c.startswith('0xef0100'):
            wallets[a]['contract'] = True
    out.update({'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'seedPools': pools or out.get('seedPools'),
                'wallets': sorted(wallets.values(), key=lambda w: w['address']),
                'counts': {'wallets': len(wallets), 'contracts': sum(bool(w.get('contract')) for w in wallets.values())}})
    (ROOT / 'data/nexora_universe.json').write_text(json.dumps(out, indent=1) + '\n')
    print('universe', before, '->', len(wallets), 'contracts', out['counts']['contracts'])


if __name__ == '__main__' and sys.argv[1:2] == ['fresh']:
    fresh(sys.argv[2])
elif __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 3.0, int(sys.argv[2]) if len(sys.argv) > 2 else 60)
