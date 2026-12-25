"""30 days of on-chain trades of the candidate wallets (Robinhood) and the experimental V3 wallet score.

Everything comes from the official RPC (no keys):
  1. ERC-20 Transfer logs to / from the wallets (topic lists of up to 300 wallets, 30 000-block windows).
  2. Receipts of those transactions. A wallet's token movement is a TRADE only when the same transaction
     has a swap event that involves the token (Uniswap V4 PoolManager, V3/Pancake V3, V2) and the wallet
     signed it. Everything else is a transfer (airdrop, distribution, send) and never counts as a paid buy.
  3. Execution price: the swap legs of the transaction (token vs ETH/WETH, USDG or another token routed to
     them); ETH in US$ from the hourly USDG/WETH pool (GeckoTerminal OHLCV).
  4. Positions (average cost), closed positions, realized multiple, win rate, 2x count, realized PnL net of gas.

Score V3 (risk-intelligence/METHODOLOGY_V3.md, experimental weights, not calibrated): realized ROI 30%,
consistency 25%, timing 20%, absolute PnL 10%, loss control 10%, exits 5%. Missing essential metrics = no score.
Approval follows wallet-policy.json; independence cannot be verified from public logs, so nothing is APPROVED.

Uso: python3 scripts/radar/wallet_history.py [DIAS=30]      (cache em $NEXORA_CACHE, padrão /tmp/nexora-cache)
Saída: data/nexora_wallet_scores.json
"""
import json
import math
import os
import sys
import time
import urllib.request
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
from keccak import topic  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache'))
CHAIN = 'robinhood'
POOL_MANAGER = '0x8366a39cc670b4001a1121b8f6a443a643e40951'
WETH = '0x0bd7d308f8e1639fab988df18a8011f41eacad73'
NATIVE = '0x0000000000000000000000000000000000000000'
ETH_POOL = '0x52e65b17fb6e5ba00ed806f37afcd2daa50271ca'          # USDG / WETH, Uniswap V3 (Robinhood)
STABLE_SYMBOLS = {'USDG', 'USDC', 'USDT', 'USDC.E', 'USDE', 'DAI', 'PYUSD', 'USD₮0', 'USDT0'}
T_TRANSFER = rpc.TRANSFER
T_SWAP_V4 = topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)')
T_INIT_V4 = topic('Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)')
T_SWAP_V3 = topic('Swap(address,address,int256,int256,uint160,uint128,int24)')
T_SWAP_PCS = topic('Swap(address,address,int256,int256,uint160,uint128,int24,uint128,uint128)')
T_SWAP_V2 = topic('Swap(address,uint256,uint256,uint256,uint256,address)')
KEEP = {T_TRANSFER, T_SWAP_V4, T_SWAP_V3, T_SWAP_PCS, T_SWAP_V2}
BOT_TXS = 3000            # transactions with token movements in the window
BOT_SWAPS_ONE_TOKEN = 100  # CLAUDE.md section 4: more than 100 trades in one token = robot
MIN_PAID_USD = 20          # wallet-policy.json min_paid_entry_usd


def log(*a):
    print(datetime.now().strftime('%H:%M:%S'), *a, flush=True)


def word(data, i):
    return data[2 + 64 * i: 2 + 64 * (i + 1)]


def sint(hexword):
    v = int(hexword, 16)
    return v - (1 << 256) if v >= 1 << 255 else v


def cached(name, build):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / name
    if f.exists():
        return json.loads(f.read_text())
    out = build()
    f.write_text(json.dumps(out))
    return out


# ---------------------------------------------------------------- collection

def transfer_logs(wallets, start, end):
    def build():
        rows = []
        chunks = [wallets[i:i + 300] for i in range(0, len(wallets), 300)]
        for n, chunk in enumerate(chunks):
            padded = [rpc.pad(w) for w in chunk]
            for side, topics in (('in', [T_TRANSFER, None, padded]), ('out', [T_TRANSFER, padded])):
                got = rpc.logs(CHAIN, start, end, topics, workers=6,
                               progress=lambda d, t: log(f'  logs {side} chunk {n + 1}/{len(chunks)}: {d}/{t} windows'))
                for l in got:
                    if len(l['topics']) != 3:
                        continue          # ERC-721 transfers have 4 topics
                    rows.append([int(l['blockNumber'], 16), int(l['logIndex'], 16), l['transactionHash'], l['address'].lower(),
                                 rpc.unpad(l['topics'][1]), rpc.unpad(l['topics'][2]), l['data']])
                log(f'logs {side} chunk {n + 1}/{len(chunks)}: {len(got)}')
        uniq = {(r[2], r[1]): r for r in rows}
        return sorted(uniq.values(), key=lambda r: (r[0], r[1]))
    return cached('transfers.json', build)


def receipts(hashes):
    f = CACHE / 'receipts.json'
    have = json.loads(f.read_text()) if f.exists() else {}
    todo = [h for h in hashes if h not in have]
    log('receipts to fetch', len(todo), 'cached', len(have))
    for i in range(0, len(todo), 5000):
        part = todo[i:i + 5000]
        res = rpc.batch(CHAIN, [('eth_getTransactionReceipt', [h]) for h in part], size=40, workers=6)
        for h, r in zip(part, res):
            if not r:
                continue
            have[h] = {
                'from': r['from'].lower(), 'to': (r.get('to') or '').lower(), 'block': int(r['blockNumber'], 16),
                'gas': int(r['gasUsed'], 16) * int(r.get('effectiveGasPrice') or '0x0', 16), 'ok': r.get('status') == '0x1',
                'logs': [[g['address'].lower(), g['topics'], g['data']] for g in r['logs'] if g['topics'] and g['topics'][0] in KEEP],
            }
        f.write_text(json.dumps(have))
        log(f'  receipts {min(i + 5000, len(todo))}/{len(todo)}')
    return have


def block_times(blocks):
    """block -> unix time, kept in the cache part by part: a run that is cut goes on from there."""
    f = CACHE / 'blocktimes.json'
    have = json.loads(f.read_text()) if f.exists() else {}
    todo = [b for b in blocks if str(b) not in have]
    log('block times to fetch', len(todo), 'cached', len(have))
    for i in range(0, len(todo), 20000):
        part = todo[i:i + 20000]
        res = rpc.batch_spread(CHAIN, [('eth_getBlockByNumber', [hex(b), False]) for b in part], size=100)
        have.update({str(b): int(r['timestamp'], 16) for b, r in zip(part, res) if r})
        f.write_text(json.dumps(have))
        log(f'  block times {min(i + 20000, len(todo))}/{len(todo)}')
    missing = [b for b in blocks if str(b) not in have]
    if missing:
        have.update({str(b): t for b, t in rpc.block_times(CHAIN, missing, workers=2).items()})
        f.write_text(json.dumps(have))
    return have


def token_meta(addresses):
    f = CACHE / 'tokens.json'
    have = json.loads(f.read_text()) if f.exists() else {}
    todo = sorted(a for a in addresses if a not in have and a != NATIVE)
    calls = []
    for a in todo:
        calls += [('eth_call', [{'to': a, 'data': '0x95d89b41'}, 'latest']), ('eth_call', [{'to': a, 'data': '0x313ce567'}, 'latest'])]
    res = rpc.batch(CHAIN, calls, size=50, workers=6)
    for k, a in enumerate(todo):
        have[a] = {'sym': decode_str(res[2 * k]), 'dec': int(res[2 * k + 1], 16) if res[2 * k + 1] and len(res[2 * k + 1]) > 2 else 18}
    have[NATIVE] = {'sym': 'ETH', 'dec': 18}
    f.write_text(json.dumps(have))
    return have


def decode_str(r):
    if not r or len(r) < 4:
        return '?'
    b = bytes.fromhex(r[2:])
    try:
        if len(b) >= 64:
            n = int.from_bytes(b[32:64], 'big')
            if 0 < n <= 64:
                return b[64:64 + n].decode('utf-8', 'ignore').strip() or '?'
        return b.rstrip(b'\0').decode('utf-8', 'ignore').strip() or '?'
    except Exception:  # noqa: BLE001
        return '?'


def pair_tokens(pools):
    f = CACHE / 'pairs.json'
    have = json.loads(f.read_text()) if f.exists() else {}
    todo = sorted(p for p in pools if p not in have)
    calls = []
    for p in todo:
        calls += [('eth_call', [{'to': p, 'data': '0x0dfe1681'}, 'latest']), ('eth_call', [{'to': p, 'data': '0xd21220a7'}, 'latest'])]
    res = rpc.batch(CHAIN, calls, size=50, workers=6)
    for k, p in enumerate(todo):
        a, b = res[2 * k], res[2 * k + 1]
        have[p] = [rpc.unpad(a), rpc.unpad(b)] if a and b and len(a) >= 66 and len(b) >= 66 else None
    f.write_text(json.dumps(have))
    return have


def v4_pools(ids, end):
    """pool id -> [currency0, currency1] from the PoolManager Initialize events."""
    f = CACHE / 'v4pools.json'
    have = json.loads(f.read_text()) if f.exists() else {}
    upto = CACHE / 'v4pools_to.json'       # the registry was already read up to this block: a missing pool stays missing
    if not set(ids) - set(have) or (upto.exists() and json.loads(upto.read_text()) >= end):
        return have
    got = rpc.logs(CHAIN, 0, end, [T_INIT_V4], address=POOL_MANAGER, span=1_000_000, workers=4)
    for l in got:
        have[l['topics'][1]] = [rpc.unpad(l['topics'][2]), rpc.unpad(l['topics'][3])]
    f.write_text(json.dumps(have))
    upto.write_text(json.dumps(end))
    log('v4 pools', len(have))
    return have


def eth_prices():
    def build():
        url = f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/pools/{ETH_POOL}/ohlcv/hour?aggregate=1&limit=1000&currency=usd&token=quote'
        req = urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1', 'accept': 'application/json'})
        for i in range(4):          # GeckoTerminal answers 429 when other calls ran just before
            try:
                rows = json.load(urllib.request.urlopen(req, timeout=30))['data']['attributes']['ohlcv_list']
                break
            except Exception:  # noqa: BLE001
                if i == 3:
                    raise
                time.sleep(15 + 20 * i)
        return {str(int(r[0])): float(r[4]) for r in rows}
    p = cached('eth_hourly.json', build)
    hours = sorted(int(k) for k in p)

    def at(ts):
        h = int(ts // 3600 * 3600)
        if str(h) in p:
            return p[str(h)]
        near = min(hours, key=lambda x: abs(x - h))
        return p[str(near)]
    return at


def dexscreener_tokens(addresses):
    out = {}
    addresses = sorted(set(addresses))
    for i in range(0, len(addresses), 30):
        url = f'https://api.dexscreener.com/tokens/v1/{CHAIN}/' + ','.join(addresses[i:i + 30])
        for k in range(3):
            try:
                req = urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1', 'accept': 'application/json'})
                pairs = json.load(urllib.request.urlopen(req, timeout=30)) or []
                break
            except Exception:  # noqa: BLE001
                pairs = []
                time.sleep(3 + 5 * k)
        for p in pairs:
            a = p['baseToken']['address'].lower()
            liq = (p.get('liquidity') or {}).get('usd') or 0
            if a not in out or liq > out[a]['liq']:
                out[a] = {'pool': p['pairAddress'].lower(), 'dex': p.get('dexId'), 'labels': p.get('labels'), 'price': float(p.get('priceUsd') or 0),
                          'liq': liq, 'fdv': p.get('fdv'), 'mcap': p.get('marketCap'), 'vol24': (p.get('volume') or {}).get('h24'),
                          'vol1': (p.get('volume') or {}).get('h1'), 'chg': p.get('priceChange') or {}, 'txns': p.get('txns') or {},
                          'created': p.get('pairCreatedAt'), 'sym': p['baseToken']['symbol'], 'url': p.get('url')}
        time.sleep(0.25)
    return out


# ---------------------------------------------------------------- valuation

class Pricer:
    def __init__(self, meta, pairs, v4, eth_at):
        self.meta, self.pairs, self.v4, self.eth_at = meta, pairs, v4, eth_at
        self.stables = {a for a, m in meta.items() if m['sym'].upper() in STABLE_SYMBOLS}

    def norm(self, a):
        return 'ETH' if a in (WETH, NATIVE) else ('USD' if a in self.stables else a)

    def amount(self, a, raw):
        return abs(raw) / 10 ** self.meta.get(a, {'dec': 18})['dec']

    def legs(self, rlogs):
        out = []
        for addr, topics, data in rlogs:
            t0 = topics[0]
            try:
                if t0 == T_SWAP_V4 and addr == POOL_MANAGER:
                    cur = self.v4.get(topics[1])
                    if not cur:
                        continue
                    a0, a1 = sint(word(data, 0)), sint(word(data, 1))
                elif t0 in (T_SWAP_V3, T_SWAP_PCS):
                    cur = self.pairs.get(addr)
                    if not cur:
                        continue
                    a0, a1 = sint(word(data, 0)), sint(word(data, 1))
                elif t0 == T_SWAP_V2:
                    cur = self.pairs.get(addr)
                    if not cur:
                        continue
                    a0 = int(word(data, 0), 16) - int(word(data, 2), 16)
                    a1 = int(word(data, 1), 16) - int(word(data, 3), 16)
                else:
                    continue
            except ValueError:
                continue
            if a0 and a1:
                out.append((cur[0], self.amount(cur[0], a0), cur[1], self.amount(cur[1], a1)))
        return out

    def usd_price(self, token, legs, ts):
        """US$ per token from the swap legs of the transaction (routes up to 3 hops)."""
        edges = defaultdict(list)
        for c0, x0, c1, x1 in legs:
            n0, n1 = self.norm(c0), self.norm(c1)
            if n0 == n1 or not x0 or not x1:
                continue
            edges[n0].append((n1, x1 / x0, x0))
            edges[n1].append((n0, x0 / x1, x1))
        start = self.norm(token)
        if start in ('ETH', 'USD'):
            return None
        frontier, seen = [(start, 1.0)], {start}
        for _ in range(3):
            nxt = []
            for node, rate in frontier:
                for to, r, _vol in sorted(edges[node], key=lambda e: -e[2]):
                    if to in seen:
                        continue
                    if to == 'USD':
                        return rate * r
                    if to == 'ETH':
                        return rate * r * self.eth_at(ts)
                    seen.add(to)
                    nxt.append((to, rate * r))
            frontier = nxt
        return None


# ---------------------------------------------------------------- positions and score

def clamp(x, lo=0.0, hi=100.0):
    return max(lo, min(hi, x))


def wallet_score(st):
    if not st['closed']:
        return None, None
    roi = clamp(50 + 25 * math.log2(max(st['closed_multiple'], 1e-6)))
    n = st['closed']
    wr = (st['wins'] + 1) / (n + 2)
    cons = 50 + (wr * 100 - 50) * min(1, n / 5)
    cons = 0.8 * cons + 0.2 * min(100, st['x2'] / 3 * 100)
    timing = clamp(100 - 12 * math.log2(1 + st['entry_delay_min'] / 5)) if st['entry_delay_min'] is not None else 50
    p = st['realized_pnl_usd']
    pnl = clamp(50 + 12.5 * math.copysign(math.log10(1 + abs(p) / 10), p))
    loss = 100 * (1 - st['heavy_losses'] / max(1, st['positions_paid']))
    exits = 100 * st['profit_exits'] / st['positions_sold'] if st['positions_sold'] else 50
    parts = {'roi': round(roi, 1), 'consistency': round(cons, 1), 'timing': round(timing, 1), 'pnl': round(pnl, 1),
             'loss_control': round(loss, 1), 'exits': round(exits, 1)}
    score = 0.30 * roi + 0.25 * cons + 0.20 * timing + 0.10 * pnl + 0.10 * loss + 0.05 * exits
    return round(score, 1), parts


def wallet_positions(evs, market, meta, now):
    """Positions and stats of one wallet from its events (ts, block, tx, token, qty, kind, usd, gas), oldest first
    (shared with scripts/radar/base_wallets.py)."""
    evs = sorted(evs, key=lambda e: (e[1], e[2]))
    pos = {}
    gas_usd = 0.0
    last_trade = None
    trades_24h = trades_7d = 0
    for ts, b, h, tok, qty, kind, usd, gas in evs:
        p = pos.setdefault(tok, {'qty': 0.0, 'cost': 0.0, 'bq': 0.0, 'busd': 0.0, 'sq': 0.0, 'susd': 0.0, 'tin': 0.0, 'tout': 0.0,
                                 'realized': 0.0, 'unknown_sold': 0.0, 'first': None, 'last': None, 'buys': 0, 'sells': 0,
                                 'peak': 0.0, 'first_tx': None, 'last_tx': None, 'last_sell': None, 'sold_before_buy': False})
        if kind in ('buy', 'sell'):
            gas_usd += gas
            last_trade = max(last_trade or 0, ts)
            trades_24h += now - ts <= 86400
            trades_7d += now - ts <= 7 * 86400
        if kind == 'buy':
            p['qty'] += qty
            p['cost'] += usd
            p['bq'] += qty
            p['busd'] += usd
            p['buys'] += 1
            p['first'] = p['first'] or ts
            p['first_tx'] = p['first_tx'] or h
        elif kind == 'tin':
            p['qty'] += qty
            p['tin'] += qty
        elif kind == 'sell':
            q = -qty
            p['sq'] += q
            p['susd'] += usd
            p['sells'] += 1
            p['last_sell'] = ts
            if p['bq'] == 0:
                p['sold_before_buy'] = True
            held = min(q, p['qty']) if p['qty'] > 0 else 0
            if held > 0:
                basis = p['cost'] * held / p['qty']
                p['realized'] += usd * held / q - basis
                p['cost'] -= basis
                p['qty'] -= held
            p['unknown_sold'] += q - held
        else:
            q = -qty
            if p['qty'] > 0:
                held = min(q, p['qty'])
                p['cost'] -= p['cost'] * held / p['qty']
                p['qty'] -= held
            p['tout'] += q
        p['peak'] = max(p['peak'], p['qty'])
        p['last'] = ts
        p['last_tx'] = h
    positions = []
    st = {'closed': 0, 'wins': 0, 'x2': 0, 'closed_cost': 0.0, 'closed_proceeds': 0.0, 'realized_pnl_usd': 0.0,
          'positions_paid': 0, 'positions_sold': 0, 'profit_exits': 0, 'heavy_losses': 0, 'delays': [], 'tokens_2x': [],
          'open_value_usd': 0.0}
    made, took = [], []               # of the closed positions: what each one made (US$) and how long it lasted (minutes)
    for tok, p in pos.items():
        mk = market.get(tok) or {}
        m = meta.get(tok, {'sym': '?'})
        paid = p['bq'] > 0 and p['busd'] >= MIN_PAID_USD
        acquired = p['bq'] + p['tin']
        complete = paid and p['tin'] <= 0.05 * p['bq'] and not p['sold_before_buy'] and p['unknown_sold'] <= 0.02 * max(p['sq'], 1e-18)
        closed = paid and p['sq'] > 0 and p['qty'] <= 0.1 * max(acquired, 1e-18)
        open_value = max(p['qty'], 0) * (mk.get('price') or 0)
        multiple = p['susd'] / p['busd'] if complete and closed and p['busd'] > 0 else None
        if paid:
            st['positions_paid'] += 1
            if mk.get('created') and p['first']:
                st['delays'].append(max(0, (p['first'] - mk['created'] / 1000) / 60))
        if complete:
            st['realized_pnl_usd'] += p['realized']
        if paid and p['sq'] > 0:
            st['positions_sold'] += 1
            if complete and p['realized'] > 0 and p['susd'] >= 1.5 * p['busd'] * min(1, p['sq'] / max(p['bq'], 1e-18)):
                st['profit_exits'] += 1
        if multiple is not None:
            st['closed'] += 1
            made.append(p['realized'])
            took.append((p['last_sell'] - p['first']) / 60)
            st['closed_cost'] += p['busd']
            st['closed_proceeds'] += p['susd']
            st['wins'] += multiple > 1
            if multiple >= 2:
                st['x2'] += 1
                st['tokens_2x'].append(tok)
            if multiple < 0.3:
                st['heavy_losses'] += 1
        elif paid and not closed and p['busd'] >= MIN_PAID_USD and open_value < 0.1 * p['cost'] and (mk.get('liq') or 0) < 1000:
            st['heavy_losses'] += 1        # bag left in a dead token
        sellable = min(open_value, mk.get('liq') or 0)   # never worth more than the pool can pay
        st['open_value_usd'] += sellable if paid or p['tin'] else 0
        positions.append({
            'token': tok, 'sym': (mk.get('sym') or m['sym'])[:20], 'buys': p['buys'], 'sells': p['sells'],
            'buyUsd': round(p['busd'], 2), 'sellUsd': round(p['susd'], 2), 'multiple': round(multiple, 3) if multiple is not None else None,
            'realizedUsd': round(p['realized'], 2) if complete else None, 'openQty': max(p['qty'], 0),
            'openUsd': round(sellable, 2) if mk.get('price') else None, 'transfersIn': p['tin'] > 0, 'transfersOut': p['tout'] > 0,
            'complete': complete, 'closed': closed, 'firstBuyAt': p['first'], 'lastAt': p['last'], 'firstTx': p['first_tx'], 'lastTx': p['last_tx'],
            'pool': mk.get('pool'), 'dex': mk.get('dex'),
        })
    st['realized_pnl_usd'] -= gas_usd
    # for the map (wallets_v3.py, 25/12/2026): the result without the best trade, and how long it usually stays in a token
    st['without_best_usd'] = round(sum(made) - max(made), 2) if made else 0.0
    st['hold_min'] = round(median(took), 1) if took else None
    st['closed_multiple'] = st['closed_proceeds'] / st['closed_cost'] if st['closed_cost'] else None
    st['entry_delay_min'] = round(median(st['delays']), 1) if st['delays'] else None
    st['win_rate'] = round(st['wins'] / st['closed'], 3) if st['closed'] else None
    return positions, st, gas_usd, last_trade, trades_24h, trades_7d


def main(days=30):
    t_start = time.time()
    universe = json.loads((ROOT / 'data/nexora_universe.json').read_text())
    report = json.loads((ROOT / 'data/research/cubs-2026-12-18.json').read_text())
    policy = json.loads((ROOT / 'risk-intelligence/wallet-policy.json').read_text())
    contracts = {w['address'] for w in universe['wallets'] if w.get('contract')}
    wallets = sorted(w['address'] for w in universe['wallets'] if not w.get('contract'))
    sources = {w['address']: w['sources'] for w in universe['wallets']}
    import universe as uni  # noqa: E402  (block_at)

    def window():
        end = rpc.head(CHAIN)
        return [uni.block_at(time.time() - days * 86400, end), end]
    # the window belongs to the cached transfers: a run that is resumed keeps it, so the file never claims blocks it did not read
    start, end = cached('window.json', window)
    log('wallets', len(wallets), 'blocks', start, end)
    rows = transfer_logs(wallets, start, end)
    log('transfer rows', len(rows))
    wset = set(wallets)

    tx_of = defaultdict(set)
    for b, li, h, tok, fr, to, data in rows:
        for w in (fr, to):
            if w in wset:
                tx_of[w].add(h)
    bots = {w for w, hs in tx_of.items() if len(hs) > BOT_TXS}
    log('bots by volume', len(bots))
    hashes = sorted({h for w, hs in tx_of.items() if w not in bots for h in hs})
    rc = receipts(hashes)

    tokens, pools, ids = set(), set(), set()
    for r in rc.values():
        for addr, topics, data in r['logs']:
            if topics[0] == T_TRANSFER:
                tokens.add(addr)
            elif topics[0] == T_SWAP_V4 and addr == POOL_MANAGER:
                ids.add(topics[1])
            elif topics[0] in (T_SWAP_V3, T_SWAP_PCS, T_SWAP_V2):
                pools.add(addr)
    pairs = pair_tokens(pools)
    v4 = v4_pools(ids, end)
    for p in pairs.values():
        if p:
            tokens.update(p)
    v4 = {i: v4[i] for i in ids if i in v4}      # only the pools these swaps used (the registry has 1M+ spam pools)
    for c in v4.values():
        tokens.update(c)
    meta = token_meta(tokens | {WETH})
    eth_at = eth_prices()
    blocks = sorted({r['block'] for r in rc.values()})
    times = block_times(sorted({*blocks, end}))
    pricer = Pricer(meta, pairs, v4, eth_at)
    quote_like = {WETH, NATIVE} | pricer.stables
    log('tokens', len(meta), 'v4 pools', len(v4), 'pairs', len(pairs), 'blocks', len(blocks))

    # Wallet events in order: (ts, block, logIndex, tx, token, qty_signed, kind, usd)
    events = defaultdict(list)
    by_tx = defaultdict(list)
    for r in rows:
        by_tx[r[2]].append(r)
    swaps_per_token = Counter()
    unpriced = 0
    for h, trs in by_tx.items():
        r = rc.get(h)
        if not r or not r['ok']:
            continue
        ts = times.get(str(r['block']))
        if ts is None:
            continue
        legs = pricer.legs(r['logs'])
        legs_tokens = {c for leg in legs for c in (leg[0], leg[2])}
        delta = defaultdict(int)
        for b, li, _h, tok, fr, to, data in trs:
            amt = int(data, 16) if data and data != '0x' else 0
            if fr in wset and fr not in bots:
                delta[(fr, tok)] -= amt
            if to in wset and to not in bots:
                delta[(to, tok)] += amt
        price_cache = {}
        for (w, tok), d in delta.items():
            if d == 0 or tok in quote_like:
                continue
            qty = d / 10 ** meta.get(tok, {'dec': 18})['dec']
            traded = tok in legs_tokens and r['from'] == w
            usd = None
            if traded:
                if tok not in price_cache:
                    price_cache[tok] = pricer.usd_price(tok, legs, ts)
                px = price_cache[tok]
                if px is None:
                    unpriced += 1
                    traded = False
                else:
                    usd = abs(qty) * px
                    swaps_per_token[(w, tok)] += 1
            kind = ('buy' if d > 0 else 'sell') if traded else ('tin' if d > 0 else 'tout')
            gas = r['gas'] / 1e18 * eth_at(ts) if traded else 0
            events[w].append((ts, r['block'], h, tok, qty, kind, usd, gas))
    log('unpriced swaps', unpriced)
    for (w, tok), n in swaps_per_token.items():
        if n > BOT_SWAPS_ONE_TOKEN:
            bots.add(w)

    # Synchronized entries inside the universe: same token, same block, both paid buys.
    first_buy = defaultdict(dict)
    for w, evs in events.items():
        for ts, b, h, tok, qty, kind, usd, gas in evs:
            if kind == 'buy' and tok not in first_buy[w]:
                first_buy[w][tok] = (b, ts, usd)
    same_block = defaultdict(set)
    for w, fb in first_buy.items():
        for tok, (b, ts, usd) in fb.items():
            same_block[(tok, b)].add(w)
    pair_tokens_count = Counter()
    for (tok, b), ws in same_block.items():
        ws = sorted(ws)
        if 2 <= len(ws) <= 12:
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)):
                    pair_tokens_count[(ws[i], ws[j])] += 1
    sync = defaultdict(set)
    for (a, b), n in pair_tokens_count.items():
        if n >= 3:
            sync[a].add(b)
            sync[b].add(a)
    groups = {}
    for g in report['groups']:
        for m in g['members']:
            groups[m] = g['id']

    all_tokens = {e[3] for evs in events.values() for e in evs}
    market = cached(f'dexscreener_{end}.json', lambda: dexscreener_tokens(sorted(all_tokens)))
    now = times[str(end)]                # the numbers are the ones of the last block read

    out_wallets = []
    for w in wallets:
        positions, st, gas_usd, last_trade, trades_24h, trades_7d = wallet_positions(events.get(w, []), market, meta, now)
        score, parts = wallet_score(st)
        reasons = []
        if w in contracts:
            reasons.append('CONTRACT')
        if w in bots:
            reasons.append('BOT_HIGH_FREQUENCY')
        if w in groups:
            reasons.append('SHARED_FUNDING_GROUP:' + groups[w])
        if sync.get(w):
            reasons.append('SYNCHRONIZED_ENTRIES')
        if st['closed'] >= 5 and st['realized_pnl_usd'] < 0 and (st['win_rate'] or 0) < 0.4:
            reasons.append('NET_LOSS_LOW_WIN_RATE')
        if st['positions_paid'] >= 5 and st['heavy_losses'] / st['positions_paid'] >= 0.6:
            reasons.append('HEAVY_LOSSES')
        criteria = {
            'distinct_tokens': st['positions_paid'] >= policy['min_distinct_tokens'],
            'closed_positions': st['closed'] >= policy['min_verified_closed_positions'],
            'realized_2x': len(set(st['tokens_2x'])) >= policy['min_realized_2x_tokens'],
            'win_rate': (st['win_rate'] or 0) >= policy['min_closed_win_rate'],
            'net_pnl_positive': st['realized_pnl_usd'] > policy['min_net_realized_pnl_usd_exclusive'],
            'history_days': days >= policy['min_history_days'],
            'independence_verified': False,
        }
        if reasons and any(r.split(':')[0] in ('CONTRACT', 'BOT_HIGH_FREQUENCY', 'SHARED_FUNDING_GROUP', 'NET_LOSS_LOW_WIN_RATE', 'HEAVY_LOSSES') for r in reasons):
            status = 'REJECTED'
        elif score is None:
            status = 'NO_DATA'
        else:
            status = 'WATCHLIST'
        positions.sort(key=lambda p: (-(p['buyUsd'] + (p['openUsd'] or 0)), -(p['lastAt'] or 0)))
        out_wallets.append({
            'address': w, 'sources': sources.get(w, []), 'status': status, 'reasons': reasons, 'score': score, 'parts': parts,
            'meetsNumericCriteria': all(v for k, v in criteria.items() if k != 'independence_verified'), 'criteria': criteria,
            'stats': {k: (round(v, 2) if isinstance(v, float) else v) for k, v in st.items() if k not in ('delays',)},
            'gasUsd': round(gas_usd, 2), 'lastTradeAt': last_trade, 'trades24h': trades_24h, 'trades7d': trades_7d,
            'syncWith': sorted(sync.get(w, [])), 'positions': positions[:60], 'positionsTotal': len(positions),
        })
    for w in contracts:
        out_wallets.append({'address': w, 'sources': sources.get(w, []), 'status': 'REJECTED', 'reasons': ['CONTRACT'], 'score': None})
    out_wallets.sort(key=lambda x: (x['status'] != 'WATCHLIST', -(x.get('score') or -1)))
    used = {p['token'] for x in out_wallets for p in x.get('positions', [])}
    result = {
        'version': 1, 'chain': CHAIN, 'observedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'window': {'days': days, 'fromBlock': start, 'toBlock': end},
        'policy': {'wallet': policy['version'], 'status': policy['status']},
        'method': 'Score V3 experimental (METHODOLOGY_V3.md section 1), not calibrated; approval requires independence, not verifiable from public logs.',
        'counts': dict(Counter(x['status'] for x in out_wallets)),
        'wallets': out_wallets,
        'market': {k: v for k, v in market.items() if k in used},
        'tokenMeta': {k: v for k, v in meta.items() if k in used},
    }
    (ROOT / 'data/nexora_wallet_scores.json').write_text(json.dumps(result, separators=(',', ':')) + '\n')
    log('done', result['counts'], f'{time.time() - t_start:.0f}s')


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
