"""Base wallets for the map (owner, 21/12/2026): the tokens of Base that rose the most and traded the most, the
wallets that bought several of them early (while the volume was still low), crossed with the security rules.

Why token by token: the public Base RPC (publicnode) answers eth_getLogs only with a contract address (at most 10 per
query), 50 000 blocks (2.8 h) per query, 20 000 results and ~28 days of history. There is no free way to list every
token a wallet bought, so the work starts from the tokens:

  discover  GeckoTerminal (trending, top volume, top transactions, new pools) -> tokens of Base, majors and tokenized
            stocks out. Hourly candles of the main pool: launch price, robust peak, multiple, peak FDV.
  early     For each winner (launched inside the log history, peak >= WIN_MULTIPLE x the launch price): every Transfer
            of the token from the launch until the price first reached 1/4 of its peak. A buy = the token sent by a
            contract (pool, PoolManager, router) to a wallet. Priced with the 5-minute candles of the pool.
            EARLY = a buy >= US$ 20 at <= 1/4 of the peak (the volume was still low: the wallet took >= 4x room).
  cross     Wallets that bought EARLY in >= MIN_EARLY_TOKENS winners -> candidates.
  history   Every Transfer of the candidates in every token of the universe (the 28 days the node keeps), the
            receipts of those transactions and the swap legs (Uniswap V2/V3/V4, Aerodrome, PancakeSwap V3) for the
            execution price, exactly like scripts/radar/wallet_history.py does on Robinhood. A trade = the token is
            in the swap legs AND the wallet signed the transaction; anything else is a transfer.
  score     Positions, closed positions, win rate, 2x, realized PnL net of gas, Score V3 (wallet_history.wallet_score),
            and the same vetoes: contracts, robots (> 3 000 transactions or > 100 swaps in one token), synchronized
            entries (same block in >= 2 winners with another candidate), launch snipers (bought in the launch block
            of >= 2 winners), shared funder (first ETH from the same wallet), net loss with low win rate, heavy losses.

Nothing is APPROVED (METHODOLOGY_V3): independence cannot be fully proven with public data. The wallets that pass go
to the map as WATCHLIST, blue (Base), next to the green Robinhood ones.

Uso: NEXORA_CACHE=PASTA python3 scripts/radar/base_wallets.py [discover|early|history|score|all]
Saída: data/nexora_wallet_scores_base.json (+ data/nexora_base_universe.json)
"""
import bisect
import json
import math
import os
import re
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
CACHE = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache')) / 'base'
CHAIN = 'base'
BLOCK_S = 0.2
HISTORY_DAYS = 27.5            # publicnode keeps ~28 days of logs
SPAN = 50_000
MAX_ADDR = 10
WETH = '0x4200000000000000000000000000000000000006'
USDC = '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913'
NATIVE = '0x0000000000000000000000000000000000000000'
POOL_MANAGER = '0x498581ff718922c3f8e6a244956af099b2652b2b'
ETH_POOL = '0xd0b53d9277642d899df5c87a3966a349a798f224'          # WETH / USDC, Uniswap V3 (Base)
MAJORS = {'WETH', 'ETH', 'USDC', 'USDT', 'USDBC', 'CBBTC', 'CBETH', 'WSTETH', 'DAI', 'EURC', 'AERO', 'VIRTUAL', 'WBTC',
          'RETH', 'EZETH', 'WEETH', 'LBTC', 'TBTC', 'USDE', 'SUSDE', 'USDS', 'GHO', 'USD+', 'USDZ', 'MORPHO', 'WELL', 'ZRO',
          'SOL', 'XRP', 'DOGE', 'LINK', 'UNI', 'COMP', 'PYUSD', 'USDT0', 'FDUSD', 'CBXRP', 'CBDOGE', 'CBADA', 'CBLTC'}
T_TRANSFER = rpc.TRANSFER
T_SWAP_V4 = topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)')
T_SWAP_V3 = topic('Swap(address,address,int256,int256,uint160,uint128,int24)')
T_SWAP_PCS = topic('Swap(address,address,int256,int256,uint160,uint128,int24,uint128,uint128)')
T_SWAP_V2 = topic('Swap(address,uint256,uint256,uint256,uint256,address)')
T_SWAP_AERO = topic('Swap(address,address,uint256,uint256,uint256,uint256)')     # Aerodrome / Velodrome V2 pools
KEEP = {T_TRANSFER, T_SWAP_V4, T_SWAP_V3, T_SWAP_PCS, T_SWAP_V2, T_SWAP_AERO}

WIN_MULTIPLE = 4               # peak / launch price for a winner
WIN_PEAK_FDV = 100_000         # US$, a winner reached at least this
CLONE_FARM = 3                 # the same symbol launched 3+ times in the lists = a clone farm (NOF, QRL, BEARS…: out)
MAX_MULTIPLE = 100_000         # above: a one-candle spike from a near-zero first price, not a real rise
MAX_PEAK_FDV = 1_000_000_000   # US$, above: a broken candle (a new token does not reach a billion)
EARLY_FRACTION = 0.25          # early buy = at most 1/4 of the peak price
MIN_EARLY_USD = 20             # wallet-policy.json min_paid_entry_usd
MIN_EARLY_TOKENS = 2
MAX_WINNERS = 70
MAX_CANDIDATES = 400
BOT_TXS = 3000
BOT_SWAPS_ONE_TOKEN = 100
GK = 'https://api.geckoterminal.com/api/v2'
_last = {'gk': 0.0, 'dx': 0.0}


def log(*a):
    print(datetime.now().strftime('%H:%M:%S'), *a, flush=True)


def get(url, key='gk', spacing=2.2, tries=5):
    for i in range(tries):
        wait = _last[key] + spacing - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1', 'accept': 'application/json'})
            out = json.load(urllib.request.urlopen(req, timeout=30))
            _last[key] = time.time()
            return out
        except Exception as e:  # noqa: BLE001
            _last[key] = time.time()
            if i == tries - 1:
                log('  get failed', url[:120], str(e)[:80])
                return None
            time.sleep(8 + 12 * i if '429' in str(e) else 3 + 4 * i)


def num(v):
    try:
        v = float(v)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def save(name, data):
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / name).write_text(json.dumps(data, separators=(',', ':')))


def load(name, default=None):
    f = CACHE / name
    return json.loads(f.read_text()) if f.exists() else default


def iso_ts(s):
    try:
        return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
    except (TypeError, ValueError, AttributeError):
        return None


class Clock:
    """Base has a block every 0.2 s: block <-> time from the head (checked against a real header)."""

    def __init__(self):
        self.head = rpc.head(CHAIN)
        self.head_ts = int(rpc.call(CHAIN, 'eth_getBlockByNumber', [hex(self.head), False])['timestamp'], 16)

    def block(self, ts):
        return max(0, self.head - int(round((self.head_ts - ts) / BLOCK_S)))

    def ts(self, block):
        return self.head_ts - (self.head - block) * BLOCK_S

    @property
    def oldest(self):
        return self.head - int(HISTORY_DAYS * 86400 / BLOCK_S)


# ---------------------------------------------------------------- discover
def discover():
    now = time.time()
    lists = [f'trending_pools?page={p}' for p in range(1, 11)] + [f'trending_pools?page={p}&duration=6h' for p in range(1, 6)] \
        + [f'pools?page={p}&sort=h24_volume_usd_desc' for p in range(1, 11)] \
        + [f'pools?page={p}&sort=h24_tx_count_desc' for p in range(1, 6)] + [f'new_pools?page={p}' for p in range(1, 11)]
    pools = {}
    for path in lists:
        data = get(f'{GK}/networks/base/{path}') or {}
        for p in data.get('data', []):
            a = p['attributes']
            base = p['relationships']['base_token']['data']['id'].split('_', 1)[1].lower()
            quote = p['relationships']['quote_token']['data']['id'].split('_', 1)[1].lower()
            sym = (a.get('name') or '').split(' / ')[0].strip()
            if sym.upper() in MAJORS or base.startswith('0xb2000000000000000000') or base in (WETH, USDC):
                continue                                    # majors and the tokenized stocks (…c, 0xb2000…)
            row = {'token': base, 'sym': sym[:20], 'pool': a['address'].lower(), 'quote': quote,
                   'dex': p['relationships']['dex']['data']['id'], 'born': iso_ts(a.get('pool_created_at')),
                   'fdv': num(a.get('fdv_usd')), 'reserve': num(a.get('reserve_in_usd')) or 0,
                   'vol24': num((a.get('volume_usd') or {}).get('h24')) or 0,
                   'chg24': num((a.get('price_change_percentage') or {}).get('h24')), 'price': num(a.get('base_token_price_usd')),
                   'lists': [path.split('?')[0] + ('6h' if '6h' in path else '')]}
            old = pools.get(base)
            if old:
                old['lists'] = sorted(set(old['lists'] + row['lists']))
                old['vol24'] = max(old['vol24'], row['vol24'])
                if row['reserve'] > old['reserve']:
                    row['lists'], row['vol24'] = old['lists'], old['vol24']
                    pools[base] = row
            else:
                pools[base] = row
        log('list', path, len(pools))
    clock = Clock()
    oldest_ts = clock.ts(clock.oldest)
    for i, (tok, r) in enumerate(sorted(pools.items(), key=lambda kv: -kv[1]['vol24'])):
        url = f"{GK}/networks/base/pools/{r['pool']}/ohlcv/hour?aggregate=1&limit=720&currency=usd&token=base"
        rows = sorted(((get(url) or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or [], key=lambda c: c[0])
        if not rows:
            continue
        p0 = rows[0][1] or rows[0][3] or rows[0][4]
        closes = sorted(c[4] for c in rows)
        peak = closes[-2] if len(closes) >= 2 else closes[-1]          # second highest close, not one wick
        peak_at = next((c[0] for c in rows if c[4] >= peak), rows[-1][0])
        last = rows[-1][4]
        first = rows[0][0]
        r.update(launchPrice=p0, peak=peak, peakAt=peak_at, last=last, firstCandle=first,
                 multiple=round(peak / p0, 2) if p0 else None,
                 peakFdv=round(r['fdv'] * peak / r['price']) if r['fdv'] and r['price'] else None,
                 inHistory=bool(r['born'] and r['born'] >= oldest_ts + 3600 and first >= oldest_ts),
                 volTotal=round(sum(c[5] for c in rows)), hours=len(rows))
        if (i + 1) % 25 == 0:
            log(f'candles {i + 1}/{len(pools)}')
    out = {'observedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'), 'head': clock.head,
           'headTs': clock.head_ts, 'tokens': sorted(pools.values(), key=lambda r: -r['vol24'])}
    save('discover.json', out)
    winners = pick_winners(out['tokens'])
    log('tokens', len(pools), 'in history', sum(1 for r in pools.values() if r.get('inHistory')), 'winners', len(winners))
    for r in winners[:25]:
        log(f"  {r['sym']:<12} x{r['multiple']:<8} peakFdv {r.get('peakFdv') or 0:>12,} vol24 {r['vol24']:>12,.0f} {r['dex']}")
    return out


def _norm_sym(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def clone_farms(tokens):
    """Symbols launched 3+ times in the lists: series of clones with the same volume and the same value, a bot farm."""
    n = Counter(_norm_sym(r.get('sym')) for r in tokens)
    return {k for k, v in n.items() if k and v >= CLONE_FARM}


def pick_winners(tokens):
    farms = clone_farms(tokens)
    w = [r for r in tokens if r.get('inHistory') and (r.get('multiple') or 0) >= WIN_MULTIPLE and (r.get('peakFdv') or 0) >= WIN_PEAK_FDV
         and _norm_sym(r.get('sym')) not in farms and r['multiple'] < MAX_MULTIPLE and r['peakFdv'] < MAX_PEAK_FDV]
    # biggest rises first, volume breaks ties (log scale so one huge pool does not crowd out the rest)
    w.sort(key=lambda r: -(math.log10(r['multiple']) + 0.5 * math.log10(1 + r.get('volTotal', 0))))
    return w[:MAX_WINNERS]


# ---------------------------------------------------------------- early buyers
def code_kind(addresses):
    have = load('code.json', {})
    todo = sorted(a for a in set(addresses) if a not in have)
    for i in range(0, len(todo), 2000):
        part = todo[i:i + 2000]
        res = rpc.batch(CHAIN, [('eth_getCode', [a, 'latest']) for a in part], size=50, workers=6)
        for a, c in zip(part, res):
            if c is not None:
                have[a] = 'eoa' if c in ('0x', '0x0') or c.startswith('0xef0100') else 'contract'
    save('code.json', have)
    return have


def token_logs(tokens, lo, hi, topics=None, workers=6):
    """Transfer logs of up to 10 tokens over [lo, hi] (windows of 50 000 blocks; a window over 20 000 results is split)."""
    topics = topics or [T_TRANSFER]

    def one(a, b):
        try:
            return rpc.call(CHAIN, 'eth_getLogs', [{'fromBlock': hex(a), 'toBlock': hex(b), 'address': tokens, 'topics': topics}], tries=4)
        except Exception:  # noqa: BLE001
            if b - a < 20:
                raise
            m = (a + b) // 2
            return one(a, m) + one(m + 1, b)

    import concurrent.futures as cf
    wins = [(a, min(a + SPAN - 1, hi)) for a in range(lo, hi + 1, SPAN)]
    out = []
    with cf.ThreadPoolExecutor(workers) as pool:
        for part in pool.map(lambda w: one(*w), wins):
            out += part
    return out


def candles5(pool, start, end):
    """5-minute closes from start to end (several pages of 1000 when needed)."""
    out, before = {}, int(end) + 300
    while before > start:
        url = f'{GK}/networks/base/pools/{pool}/ohlcv/minute?aggregate=5&limit=1000&currency=usd&token=base&before_timestamp={before}'
        rows = ((get(url) or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or []
        if not rows:
            break
        for c in rows:
            out[int(c[0])] = c[4]
        before = min(int(c[0]) for c in rows)
        if len(rows) < 1000:
            break
    return sorted(out.items())


def early():
    disc = load('discover.json')
    clock_head, head_ts = disc['head'], disc['headTs']

    def block_of(ts):
        return max(0, clock_head - int(round((head_ts - ts) / BLOCK_S)))

    def ts_of(b):
        return head_ts - (clock_head - b) * BLOCK_S

    winners = pick_winners(disc['tokens'])
    done = load('early.json', {})
    for n, r in enumerate(winners):
        tok = r['token']
        if tok in done:
            continue
        t0 = r['born'] - 1800
        # the end of the early window: the first hour whose close reached 1/4 of the peak (then the buys are not early)
        url = f"{GK}/networks/base/pools/{r['pool']}/ohlcv/hour?aggregate=1&limit=720&currency=usd&token=base"
        hours = sorted(((get(url) or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or [], key=lambda c: c[0])
        limit = r['peak'] * EARLY_FRACTION
        t1 = next((c[0] + 3600 for c in hours if c[4] >= limit), None) or min(r['peakAt'], t0 + 7 * 86400)
        t1 = min(t1, r['born'] + 7 * 86400)
        c5 = candles5(r['pool'], t0, t1)
        if not c5:
            done[tok] = {'error': 'no candles'}
            continue
        times = [c[0] for c in c5]
        lo, hi = block_of(t0), block_of(t1)
        try:
            logs = token_logs([tok], lo, hi)
        except Exception as e:  # noqa: BLE001
            log('  logs failed', r['sym'], str(e)[:100])
            continue
        dec = 18
        try:
            dec = int(rpc.call(CHAIN, 'eth_call', [{'to': tok, 'data': '0x313ce567'}, 'latest']), 16)
        except Exception:  # noqa: BLE001
            pass
        rows = []
        fanout = defaultdict(set)
        for lg in logs:
            if len(lg['topics']) != 3:
                continue
            fr, to = rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2])
            amt = int(lg['data'], 16) / 10 ** dec if lg['data'] not in ('0x', '') else 0
            rows.append((int(lg['blockNumber'], 16), int(lg['logIndex'], 16), lg['transactionHash'], fr, to, amt))
            fanout[fr].add(to)
        senders = [a for a, rs in fanout.items() if len(rs) >= 3 and a != NATIVE]
        kinds = code_kind(senders + [POOL_MANAGER])
        sources = {a for a in senders if kinds.get(a) == 'contract'} | {POOL_MANAGER, r['pool'][:42] if len(r['pool']) == 42 else POOL_MANAGER}
        launch_block = min((b for b, _li, _h, fr, _to, _a in rows if fr == NATIVE), default=lo)
        buys = defaultdict(list)
        for b, li, h, fr, to, amt in rows:
            if fr not in sources or to in sources or to == NATIVE or not amt:
                continue
            ts = ts_of(b)
            k = bisect.bisect_right(times, ts) - 1
            px = c5[max(0, k)][1]
            buys[to].append([b, h, round(amt, 6), round(px * amt, 2), px])
        early_w = {}
        for w, bs in buys.items():
            ok = [x for x in bs if x[4] <= limit and x[3] >= MIN_EARLY_USD]
            if ok:
                early_w[w] = {'first': ok[0][0], 'tx': ok[0][1], 'usd': round(sum(x[3] for x in ok), 2), 'px': ok[0][4],
                              'n': len(ok), 'room': round(r['peak'] / ok[0][4], 1) if ok[0][4] else None}
        done[tok] = {'sym': r['sym'], 'launchBlock': launch_block, 'windowEnd': hi, 'logs': len(rows), 'buyers': len(buys),
                     'early': early_w, 'peak': r['peak'], 'limit': limit, 'dec': dec}
        save('early.json', done)
        log(f"early {n + 1}/{len(winners)} {r['sym']:<12} x{r['multiple']} logs {len(rows)} buyers {len(buys)} early {len(early_w)}")
    return done


def cross():
    done = load('early.json', {})
    count = defaultdict(list)
    for tok, d in done.items():
        for w, e in (d.get('early') or {}).items():
            count[w].append(tok)
    cands = {w: ts for w, ts in count.items() if len(ts) >= MIN_EARLY_TOKENS}
    kinds = code_kind(list(cands))
    cands = {w: ts for w, ts in cands.items() if kinds.get(w) == 'eoa'}
    ranked = sorted(cands, key=lambda w: -len(cands[w]))[:MAX_CANDIDATES]
    log('wallets with early buys', len(count), 'in >=', MIN_EARLY_TOKENS, 'winners (EOA):', len(cands), 'kept', len(ranked))
    hist = Counter(len(v) for v in cands.values())
    log('  tokens per wallet', dict(sorted(hist.items())))
    save('candidates.json', {w: cands[w] for w in ranked})
    return {w: cands[w] for w in ranked}



# ---------------------------------------------------------------- history (receipts and swap legs, like wallet_history.py)
import wallet_history as wh  # noqa: E402

wh.WETH, wh.POOL_MANAGER, wh.CHAIN = WETH, POOL_MANAGER, CHAIN      # Pricer.norm / legs read these module globals
T_INIT_V4 = topic('Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)')
UNIVERSE_MAX = 170


def robinhood_map_wallets():
    """The Robinhood wallets of the map: the same address works on every EVM chain, so their Base trades in the
    universe tokens are read too (only to link them to Base tokens they really traded; their score stays Robinhood's)."""
    f = ROOT / 'data/nexora_wallet_scores.json'
    if not f.exists():
        return []
    sys.path.insert(0, str(ROOT / 'scripts'))
    import wallets_v3
    return [w['address'] for w in wallets_v3.kept_wallets(json.loads(f.read_text()))]


def universe(disc):
    """Tokens whose transfers are read for the candidates: every winner, then the tokens that could reach the site
    (value up to ~US$ 1.5 million with volume now), newest first."""
    winners = {r['token'] for r in pick_winners(disc['tokens'])}
    rows = [r for r in disc['tokens'] if r['token'] in winners]
    farms = clone_farms(disc['tokens'])
    more = [r for r in disc['tokens'] if r['token'] not in winners and (r.get('fdv') or 0) <= 1_500_000 and r['vol24'] >= 5000
            and _norm_sym(r.get('sym')) not in farms]
    more.sort(key=lambda r: -r['vol24'])
    rows += more[:max(0, UNIVERSE_MAX - len(rows))]
    return rows


class BasePricer(wh.Pricer):
    """wallet_history.Pricer with the Base venues: Aerodrome V2 swaps (same amounts as Uniswap V2) and V4 pools whose
    currencies come from their Initialize event; when that is not known, the side of the token is the one whose amount
    matches a transfer of the token in the same receipt."""

    def __init__(self, meta, pairs, v4, eth_at, v4_guess):
        super().__init__(meta, pairs, v4, eth_at)
        self.v4_guess = v4_guess

    def legs(self, rlogs):
        out = []
        moved = defaultdict(set)
        for addr, topics, data in rlogs:
            if topics[0] == T_TRANSFER and data not in ('0x', ''):
                moved[addr].add(int(data, 16))
        for addr, topics, data in rlogs:
            t0 = topics[0]
            try:
                if t0 == T_SWAP_V4 and addr == POOL_MANAGER:
                    a0, a1 = wh.sint(wh.word(data, 0)), wh.sint(wh.word(data, 1))
                    cur = self.v4.get(topics[1])
                    if not cur:
                        g = self.v4_guess.get(topics[1])
                        if not g:
                            continue
                        tok, quote = g
                        if abs(a0) in moved.get(tok, ()):
                            cur = (tok, NATIVE if quote == WETH else quote)
                        elif abs(a1) in moved.get(tok, ()):
                            cur = (NATIVE if quote == WETH else quote, tok)
                        else:
                            continue
                elif t0 in (T_SWAP_V3, T_SWAP_PCS):
                    cur = self.pairs.get(addr)
                    if not cur:
                        continue
                    a0, a1 = wh.sint(wh.word(data, 0)), wh.sint(wh.word(data, 1))
                elif t0 in (T_SWAP_V2, T_SWAP_AERO):
                    cur = self.pairs.get(addr)
                    if not cur:
                        continue
                    a0 = int(wh.word(data, 0), 16) - int(wh.word(data, 2), 16)
                    a1 = int(wh.word(data, 1), 16) - int(wh.word(data, 3), 16)
                else:
                    continue
            except ValueError:
                continue
            if a0 and a1:
                out.append((cur[0], self.amount(cur[0], a0), cur[1], self.amount(cur[1], a1)))
        return out


def dex_pairs(tokens):
    out = {}
    tokens = sorted(set(tokens))
    for i in range(0, len(tokens), 30):
        pairs = get('https://api.dexscreener.com/tokens/v1/base/' + ','.join(tokens[i:i + 30]), key='dx', spacing=0.35) or []
        for p in pairs:
            out.setdefault(p['baseToken']['address'].lower(), []).append(p)
    return out


def eth_hourly():
    url = f'{GK}/networks/base/pools/{ETH_POOL}/ohlcv/hour?aggregate=1&limit=720&currency=usd&token=base'
    rows = ((get(url) or {}).get('data') or {}).get('attributes', {}).get('ohlcv_list') or []
    p = {int(r[0]): float(r[4]) for r in rows}
    hours = sorted(p)

    def at(ts):
        h = int(ts // 3600 * 3600)
        if h in p:
            return p[h]
        return p[min(hours, key=lambda x: abs(x - h))]
    return at


def signed_rows(cands, clock, rows, rc):
    """Transfer rows from the receipts of every transaction the candidates signed in the window (sender + nonce).
    The receipts kept here hold only the swaps and the transfers of the signer or of the swap venues (smaller cache)."""
    for r in rc.values():          # (older cache: the log index inside each log entry)
        if r['logs'] and len(r['logs'][0]) > 3:
            r['li'] = [g[3] for g in r['logs']]
            r['logs'] = [g[:3] for g in r['logs']]
    state = load('signed.json', {})
    if not state.get('head') or clock.head - state['head'] > 3 * 3600 / BLOCK_S:     # a list up to 3 h old is reused
        old = clock.oldest
        res = rpc.batch(CHAIN, [c for w in cands for c in (('eth_getTransactionCount', [w, hex(old)]), ('eth_getTransactionCount', [w, hex(clock.head)]))],
                        size=50, workers=6)
        want = []
        for k, w in enumerate(cands):
            a, b = res[2 * k], res[2 * k + 1]
            if a is None or b is None:
                continue
            n0, n1 = int(a, 16), int(b, 16)
            if n1 - n0 > BOT_TXS:
                continue                    # a robot: its transfers come only from the universe logs
            want += [(w, n) for n in range(n0, n1)]
        log('signed: transactions', len(want), 'wallets', len(cands))
        hashes = {}
        for i in range(0, len(want), 5000):
            part = want[i:i + 5000]
            got = rpc.batch(CHAIN, [('eth_getTransactionBySenderAndNonce', [w, hex(n)]) for w, n in part], size=50, workers=6)
            for (w, _n), t in zip(part, got):
                if t and t.get('hash') and t.get('blockNumber'):
                    hashes[t['hash']] = w
            log(f'  signed {min(i + 5000, len(want))}/{len(want)}')
        state = {'head': clock.head, 'hashes': hashes}
        save('signed.json', state)
    hashes = state['hashes']
    todo = [h for h in hashes if h not in rc]
    log('signed receipts to fetch', len(todo))
    for i in range(0, len(todo), 4000):
        part = todo[i:i + 4000]
        res = rpc.batch(CHAIN, [('eth_getTransactionReceipt', [h]) for h in part], size=40, workers=6)
        for h, r in zip(part, res):
            if not r:
                continue
            signer = r['from'].lower()
            venues = {POOL_MANAGER, signer} | {g['address'].lower() for g in r['logs'] if g['topics'] and g['topics'][0] in KEEP - {T_TRANSFER}}
            keep, idx = [], []
            for g in r['logs']:
                t = g['topics']
                if not t or t[0] not in KEEP:
                    continue
                if t[0] == T_TRANSFER and (len(t) != 3 or not ({rpc.unpad(t[1]), rpc.unpad(t[2])} & venues)):
                    continue
                keep.append([g['address'].lower(), t, g['data']])
                idx.append(int(g['logIndex'], 16))
            rc[h] = {'from': signer, 'to': (r.get('to') or '').lower(), 'block': int(r['blockNumber'], 16),
                     'gas': int(r['gasUsed'], 16) * int(r.get('effectiveGasPrice') or '0x0', 16) + int(r.get('l1Fee') or '0x0', 16),
                     'ok': r.get('status') == '0x1', 'logs': keep, 'li': idx}
        log(f'  signed receipts {min(i + 4000, len(todo))}/{len(todo)}')
    if todo:
        save('receipts.json', rc)
    wset = set(cands)
    have = {(r[2], r[3], r[4], r[5], r[6]) for r in rows}     # the same transfer from the universe logs
    extra = 0
    for h in hashes:
        r = rc.get(h)
        if not r:
            continue
        for k, g in enumerate(r['logs']):
            addr, t, data = g[0], g[1], g[2]
            if t[0] != T_TRANSFER or len(t) != 3:
                continue
            fr, to = rpc.unpad(t[1]), rpc.unpad(t[2])
            if fr not in wset and to not in wset:
                continue
            li = r['li'][k] if r.get('li') else 100000 + k
            if (h, addr, fr, to, data) in have:
                continue
            have.add((h, addr, fr, to, data))
            rows.append([r['block'], li, h, addr, fr, to, data])
            extra += 1
    log('signed: transfer rows added', extra)
    return sorted(rows, key=lambda r: (r[0], r[1]))


def history():
    disc = load('discover.json')
    cands = sorted(set(load('candidates.json', {})) | set(robinhood_map_wallets()))
    if not cands:
        raise SystemExit('no candidates: run early and cross first')
    clock = Clock()
    U = universe(disc)
    U.sort(key=lambda r: r.get('born') or 0)
    toks = [r['token'] for r in U]
    log('history: candidates', len(cands), 'tokens', len(toks))
    padded = [rpc.pad(w) for w in cands]
    rows = load('hist_logs.json')
    if rows is None:
        rows = []
        for gi in range(0, len(U), MAX_ADDR):
            group = U[gi:gi + MAX_ADDR]
            born = min((r.get('born') or 0) for r in group)
            lo = max(clock.oldest, clock.block(born - 3600) if born else clock.oldest)
            for side, topics in (('in', [T_TRANSFER, None, padded]), ('out', [T_TRANSFER, padded])):
                got = token_logs([r['token'] for r in group], lo, clock.head, topics)
                for lg in got:
                    if len(lg['topics']) == 3:
                        rows.append([int(lg['blockNumber'], 16), int(lg['logIndex'], 16), lg['transactionHash'], lg['address'].lower(),
                                     rpc.unpad(lg['topics'][1]), rpc.unpad(lg['topics'][2]), lg['data']])
            log(f'  logs group {gi // MAX_ADDR + 1}/{math.ceil(len(U) / MAX_ADDR)}: {len(rows)} rows')
        uniq = {(r[2], r[1]): r for r in rows}
        rows = sorted(uniq.values(), key=lambda r: (r[0], r[1]))
        save('hist_logs.json', rows)
    log('transfer rows', len(rows))
    wset = set(cands)
    rc = load('receipts.json', {})
    # Every transaction each candidate signed in the ~28 days (by sender and nonce), so each wallet's trades come in
    # whole, in any token, and not only in the tokens of the universe (the Base node needs a contract address for logs)
    rows = signed_rows(cands, clock, rows, rc)
    tx_of = defaultdict(set)
    for b, li, h, tok, fr, to, data in rows:
        for w in (fr, to):
            if w in wset:
                tx_of[w].add(h)
    bots = {w for w, hs in tx_of.items() if len(hs) > BOT_TXS}
    hashes = sorted({h for w, hs in tx_of.items() if w not in bots for h in hs})
    todo = [h for h in hashes if h not in rc]
    log('receipts to fetch', len(todo), 'cached', len(rc))
    for i in range(0, len(todo), 4000):
        part = todo[i:i + 4000]
        res = rpc.batch(CHAIN, [('eth_getTransactionReceipt', [h]) for h in part], size=40, workers=6)
        for h, r in zip(part, res):
            if not r:
                continue
            rc[h] = {'from': r['from'].lower(), 'to': (r.get('to') or '').lower(), 'block': int(r['blockNumber'], 16),
                     'gas': int(r['gasUsed'], 16) * int(r.get('effectiveGasPrice') or '0x0', 16) + int(r.get('l1Fee') or '0x0', 16),
                     'ok': r.get('status') == '0x1',
                     'logs': [[g['address'].lower(), g['topics'], g['data']] for g in r['logs'] if g['topics'] and g['topics'][0] in KEEP]}
        save('receipts.json', rc)
        log(f'  receipts {min(i + 4000, len(todo))}/{len(todo)}')
    # venues of the swaps
    pools, ids, tokens = set(), set(), set(toks)
    for r in rc.values():
        for addr, topics, data in r['logs']:
            if topics[0] == T_TRANSFER:
                tokens.add(addr)
            elif topics[0] == T_SWAP_V4 and addr == POOL_MANAGER:
                ids.add(topics[1])
            elif topics[0] in (T_SWAP_V3, T_SWAP_PCS, T_SWAP_V2, T_SWAP_AERO):
                pools.add(addr)
    pairs = load('pairs.json', {})
    todo = sorted(p for p in pools if p not in pairs)
    res = rpc.batch(CHAIN, [c for p in todo for c in (('eth_call', [{'to': p, 'data': '0x0dfe1681'}, 'latest']),
                                                     ('eth_call', [{'to': p, 'data': '0xd21220a7'}, 'latest']))], size=50, workers=6)
    for k, p in enumerate(todo):
        a, b = res[2 * k], res[2 * k + 1]
        pairs[p] = [rpc.unpad(a), rpc.unpad(b)] if a and b and len(a) >= 66 and len(b) >= 66 else None
    save('pairs.json', pairs)
    for p in pairs.values():
        if p:
            tokens.update(p)
    dx = load('hist_dex.json', {})
    traded = sorted({r[3] for r in rows} - set(dx) - {WETH, USDC, NATIVE})
    if traded:
        # the pairs of every token a candidate moved (V4 pool currencies, creation time): DexScreener, 30 per call
        got = dex_pairs(traded)
        for t in traded:
            dx[t] = got.get(t, [])
        save('hist_dex.json', dx)
    v4, guess = load('v4.json', {}), {}
    for tok, ps in dx.items():
        for p in ps:
            pid = (p.get('pairAddress') or '').lower()
            if len(pid) == 66:
                guess[pid] = (tok, (p.get('quoteToken') or {}).get('address', '').lower())
                if pid in ids and pid not in v4 and p.get('pairCreatedAt'):
                    b = clock.block(p['pairCreatedAt'] / 1000)
                    if b >= clock.oldest:
                        try:
                            got = rpc.call(CHAIN, 'eth_getLogs', [{'fromBlock': hex(max(clock.oldest, b - 6000)), 'toBlock': hex(min(clock.head, b + 6000)),
                                                                    'address': POOL_MANAGER, 'topics': [T_INIT_V4, pid]}], tries=3)
                            if got:
                                v4[pid] = [rpc.unpad(got[0]['topics'][2]), rpc.unpad(got[0]['topics'][3])]
                        except Exception:  # noqa: BLE001
                            pass
    save('v4.json', v4)
    for c in v4.values():
        tokens.update(c)
    meta = load('tokens.json', {})
    todo = sorted(a for a in tokens if a not in meta and a != NATIVE)
    res = rpc.batch(CHAIN, [c for a in todo for c in (('eth_call', [{'to': a, 'data': '0x95d89b41'}, 'latest']),
                                                     ('eth_call', [{'to': a, 'data': '0x313ce567'}, 'latest']))], size=50, workers=6)
    for k, a in enumerate(todo):
        meta[a] = {'sym': wh.decode_str(res[2 * k]), 'dec': int(res[2 * k + 1], 16) if res[2 * k + 1] and len(res[2 * k + 1]) > 2 else 18}
    meta[NATIVE] = {'sym': 'ETH', 'dec': 18}
    save('tokens.json', meta)
    eth_at = eth_hourly()
    pricer = BasePricer(meta, pairs, v4, eth_at, guess)
    quote_like = {WETH, NATIVE} | pricer.stables
    log('venues: pairs', len(pairs), 'v4 known', len(v4), 'v4 guessed', len(guess), 'tokens', len(meta))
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
        ts = clock.ts(r['block'])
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
    log('unpriced swaps', unpriced, 'wallets with events', len(events))
    for (w, tok), n in swaps_per_token.items():
        if n > BOT_SWAPS_ONE_TOKEN:
            bots.add(w)
    save('events.json', {'events': {w: evs for w, evs in events.items()}, 'bots': sorted(bots), 'tokens': toks,
                         'head': clock.head, 'headTs': clock.head_ts})
    return events, bots


# ---------------------------------------------------------------- score
BOT_NONCE = 30_000             # CLAUDE.md section 4: more than 30 000 transactions = robot
SNIPE_BLOCKS = 10              # bought within 2 s of the launch
SERVICE_NONCE = 1_000          # a funder with this many transactions is a service (exchange, bridge): not a group


def first_funders(wallets, head):
    """Who sent the first ETH to each wallet: the block where the balance first became positive (binary search on the
    archive state), then the transaction in that block that paid the wallet. ETH that arrived through a contract
    (internal transfer) stays unknown."""
    have = load('funders.json', {})
    todo = [w for w in wallets if w not in have]
    if not todo:
        return have
    # publicnode serves the state of about the same ~28 days as the logs (older: 'Archive requests require a personal
    # token'): a wallet that already existed at the oldest block keeps an unknown funder ('old')
    oldest = head - int((HISTORY_DAYS - 1) * 86400 / BLOCK_S)
    lo = {w: oldest for w in todo}
    hi = {w: head for w in todo}
    bal = rpc.batch(CHAIN, [('eth_getBalance', [w, hex(head)]) for w in todo], size=50, workers=6)
    nonce_now = rpc.batch(CHAIN, [('eth_getTransactionCount', [w, hex(head)]) for w in todo], size=50, workers=6)
    then = rpc.batch(CHAIN, [c for w in todo for c in (('eth_getBalance', [w, hex(oldest)]), ('eth_getTransactionCount', [w, hex(oldest)]))],
                     size=50, workers=6)
    live = []
    for k, (w, b, n) in enumerate(zip(todo, bal, nonce_now)):
        if b is None:
            continue
        b0, n0 = then[2 * k], then[2 * k + 1]
        if int(b, 16) == 0 and int(n or '0x0', 16) == 0:
            have[w] = None
        elif b0 is None or n0 is None or int(b0, 16) > 0 or int(n0, 16) > 0:
            have[w] = {'block': None, 'from': None, 'old': 1}     # funded before the state the node keeps
        else:
            live.append(w)
    # first block where the wallet had a balance or had sent a transaction
    for _ in range(30):
        act = [w for w in live if hi[w] - lo[w] > 1]
        if not act:
            break
        mids = {w: (lo[w] + hi[w]) // 2 for w in act}
        calls = [c for w in act for c in (('eth_getBalance', [w, hex(mids[w])]), ('eth_getTransactionCount', [w, hex(mids[w])]))]
        res = rpc.batch(CHAIN, calls, size=50, workers=6)
        for k, w in enumerate(act):
            b, n = res[2 * k], res[2 * k + 1]
            if b is None or n is None:
                continue
            if int(b, 16) > 0 or int(n, 16) > 0:
                hi[w] = mids[w]
            else:
                lo[w] = mids[w]
    blocks = sorted({hi[w] for w in live})
    log('funders: blocks to read', len(blocks))
    full = {}
    for i in range(0, len(blocks), 40):
        part = blocks[i:i + 40]
        res = rpc.batch(CHAIN, [('eth_getBlockByNumber', [hex(b), True]) for b in part], size=5, workers=6)
        for b, blk in zip(part, res):
            if blk:
                full[b] = [(t['from'].lower(), (t.get('to') or '').lower(), int(t.get('value') or '0x0', 16)) for t in blk['transactions']]
    for w in live:
        txs = full.get(hi[w])
        if txs is None:
            continue
        paid = [(fr, v) for fr, to, v in txs if to == w and v > 0]
        have[w] = {'block': hi[w], 'from': max(paid, key=lambda x: x[1])[0] if paid else None}
    fr = sorted({v['from'] for v in have.values() if v and v.get('from')})
    nn = rpc.batch(CHAIN, [('eth_getTransactionCount', [a, 'latest']) for a in fr], size=50, workers=6)
    kinds = code_kind(fr)
    for a, n in zip(fr, nn):
        for w, v in have.items():
            if v and v.get('from') == a:
                v['funderNonce'] = int(n, 16) if n else None
                v['funderKind'] = kinds.get(a)
    save('funders.json', have)
    return have


def score():
    disc = load('discover.json')
    ev = load('events.json')
    if not ev:
        raise SystemExit('no events: run history first')
    cands = load('candidates.json', {})
    early_d = load('early.json', {})
    policy = json.loads((ROOT / 'risk-intelligence/wallet-policy.json').read_text())
    events = {w: [tuple(e) for e in evs] for w, evs in ev['events'].items()}
    bots = set(ev['bots'])
    wallets = sorted(cands)
    now = time.time()
    nonce = dict(zip(wallets, rpc.batch(CHAIN, [('eth_getTransactionCount', [w, 'latest']) for w in wallets], size=50, workers=6)))
    for w, n in nonce.items():
        if n and int(n, 16) > BOT_NONCE:
            bots.add(w)
    # synchronized entries: the same block as another candidate in >= 2 winners (Base has a block every 0.2 s)
    same_block = defaultdict(set)
    snipes = Counter()
    for tok, d in early_d.items():
        lb = d.get('launchBlock')
        for w, e in (d.get('early') or {}).items():
            if w in cands:
                same_block[(tok, e['first'])].add(w)
                if lb and e['first'] - lb <= SNIPE_BLOCKS:
                    snipes[w] += 1
    # and in the 28 days of history: the same first paid buy block in >= 3 tokens (wallet_history.py)
    for w, evs in events.items():
        seen = set()
        for ts, b, h, tok, qty, kind, usd, gas in sorted(evs, key=lambda e: e[1]):
            if kind == 'buy' and tok not in seen and tok not in early_d:
                seen.add(tok)
                same_block[(tok, b)].add(w)
    pair = Counter()
    for (tok, b), ws in same_block.items():
        ws = sorted(ws)
        if 2 <= len(ws) <= 12:
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)):
                    pair[(ws[i], ws[j], tok in early_d)] += 1
    pair_n = Counter()
    pair_w = Counter()
    for (a, b, win), n in pair.items():
        (pair_w if win else pair_n)[(a, b)] += n
    sync = defaultdict(set)
    for (a, b) in set(pair_w) | set(pair_n):
        if pair_w[(a, b)] >= 2 or pair_w[(a, b)] + pair_n[(a, b)] >= 3:
            sync[a].add(b)
            sync[b].add(a)
    all_tokens = {e[3] for evs in events.values() for e in evs}
    market = load('market.json')
    if market is None or market.get('_head') != ev['head']:
        market = wh.dexscreener_tokens(sorted(all_tokens))
        market['_head'] = ev['head']
        save('market.json', market)
    market = {k: v for k, v in market.items() if not k.startswith('_')}
    meta = load('tokens.json', {})
    days = HISTORY_DAYS
    rows = []
    for w in wallets:
        positions, st, gas_usd, last_trade, t24, t7 = wh.wallet_positions(events.get(w, []), market, meta, now)
        sc, parts = wh.wallet_score(st)
        reasons = []
        if w in bots:
            reasons.append('BOT_HIGH_FREQUENCY')
        if snipes[w] >= 2:
            reasons.append('LAUNCH_SNIPER')
        if sync.get(w):
            reasons.append('SYNCHRONIZED_ENTRIES')
        if st['closed'] >= 5 and st['realized_pnl_usd'] < 0 and (st['win_rate'] or 0) < 0.4:
            reasons.append('NET_LOSS_LOW_WIN_RATE')
        if st['positions_paid'] >= 5 and st['heavy_losses'] / st['positions_paid'] >= 0.6:
            reasons.append('HEAVY_LOSSES')
        rows.append({'w': w, 'positions': positions, 'st': st, 'gas': gas_usd, 'last': last_trade, 't24': t24, 't7': t7,
                     'score': sc, 'parts': parts, 'reasons': reasons})
    # shared funder only for the wallets that could still reach the map (the search reads archive state)
    hopeful = [r['w'] for r in rows if r['score'] is not None and not r['reasons']]
    funders = first_funders(hopeful, ev['head'])
    by_funder = defaultdict(list)
    for w in hopeful:
        f = funders.get(w)
        if f and f.get('from') and f.get('funderKind') == 'eoa' and (f.get('funderNonce') or 0) < SERVICE_NONCE:
            by_funder[f['from']].append(w)
    group_of = {}
    for f, ws in by_funder.items():
        if len(ws) >= 2:
            for w in ws:
                group_of[w] = 'FUND-' + f[2:6].upper()
    out_wallets = []
    for r in rows:
        w, st = r['w'], r['st']
        if w in group_of:
            r['reasons'].append('SHARED_FUNDING_GROUP:' + group_of[w])
        criteria = {
            'distinct_tokens': st['positions_paid'] >= policy['min_distinct_tokens'],
            'closed_positions': st['closed'] >= policy['min_verified_closed_positions'],
            'realized_2x': len(set(st['tokens_2x'])) >= policy['min_realized_2x_tokens'],
            'win_rate': (st['win_rate'] or 0) >= policy['min_closed_win_rate'],
            'net_pnl_positive': st['realized_pnl_usd'] > policy['min_net_realized_pnl_usd_exclusive'],
            'history_days': days >= policy['min_history_days'],
            'independence_verified': False,
        }
        hard = ('CONTRACT', 'BOT_HIGH_FREQUENCY', 'LAUNCH_SNIPER', 'SHARED_FUNDING_GROUP', 'NET_LOSS_LOW_WIN_RATE', 'HEAVY_LOSSES')
        if any(x.split(':')[0] in hard for x in r['reasons']):
            status = 'REJECTED'
        elif r['score'] is None:
            status = 'NO_DATA'
        else:
            status = 'WATCHLIST'
        r['positions'].sort(key=lambda p: (-(p['buyUsd'] + (p['openUsd'] or 0)), -(p['lastAt'] or 0)))
        early_in = [{'token': t, 'sym': (early_d.get(t) or {}).get('sym'), 'room': ((early_d.get(t) or {}).get('early') or {}).get(w, {}).get('room')}
                    for t in cands.get(w, [])]
        out_wallets.append({
            'address': w, 'chain': CHAIN, 'sources': ['base_early'], 'status': status, 'reasons': r['reasons'], 'score': r['score'],
            'parts': r['parts'], 'meetsNumericCriteria': all(v for k, v in criteria.items() if k != 'independence_verified'),
            'criteria': criteria, 'stats': {k: (round(v, 2) if isinstance(v, float) else v) for k, v in st.items() if k != 'delays'},
            'gasUsd': round(r['gas'], 2), 'lastTradeAt': r['last'], 'trades24h': r['t24'], 'trades7d': r['t7'],
            'syncWith': sorted(sync.get(w, [])), 'earlyIn': early_in, 'funder': (funders.get(w) or {}).get('from'),
            'positions': r['positions'][:60], 'positionsTotal': len(r['positions']),
        })
    out_wallets.sort(key=lambda x: (x['status'] != 'WATCHLIST', -(x.get('score') or -1)))
    cross_chain = {}
    for w in robinhood_map_wallets():
        if w in cands or not events.get(w):
            continue
        ps = wh.wallet_positions(events[w], market, meta, now)[0]
        ps = [p for p in ps if p['buys'] and p['buyUsd'] >= wh.MIN_PAID_USD]
        if ps:
            cross_chain[w] = sorted(ps, key=lambda p: -p['buyUsd'])[:20]
    used = {p['token'] for x in out_wallets for p in x.get('positions', [])} | {p['token'] for ps in cross_chain.values() for p in ps}
    winners = pick_winners(disc['tokens'])
    result = {
        'version': 1, 'chain': CHAIN, 'observedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'window': {'days': days, 'toBlock': ev['head']},
        'policy': {'wallet': policy['version'], 'status': policy['status']},
        'method': 'Base: early buyers of the tokens that rose the most, crossed over several winners; Score V3 experimental '
                  '(METHODOLOGY_V3.md section 1) on the universe tokens only; independence not verifiable from public logs.',
        'universe': {'winners': [{'token': r['token'], 'sym': r['sym'], 'multiple': r['multiple'], 'peakFdv': r.get('peakFdv'),
                                  'early': len((early_d.get(r['token']) or {}).get('early') or {})} for r in winners],
                     'tokens': len(ev['tokens']), 'candidates': len(cands)},
        'counts': dict(Counter(x['status'] for x in out_wallets)),
        'reasons': dict(Counter(x.split(':')[0] for w in out_wallets for x in w['reasons'])),
        'wallets': out_wallets,
        'crossChain': cross_chain,
        'market': {k: v for k, v in market.items() if k in used},
        'tokenMeta': {k: v for k, v in meta.items() if k in used},
    }
    (ROOT / 'data/nexora_wallet_scores_base.json').write_text(json.dumps(result, separators=(',', ':')) + '\n')
    log('score done', result['counts'], result['reasons'])
    return result


def refresh():
    """The wallets already studied, read again up to now (scores, positions, links to tokens) without looking for new ones.
    Run base_active.py first: its farms (4+ wallets buying the same tokens) count as synchronized and stay off the map.
    What was found when the winners were read block by block (snipers, synchronized entries) stays with the wallet."""
    f = ROOT / 'data/nexora_wallet_scores_base.json'
    old = json.loads(f.read_text())
    active = load('active.json')
    if not active:
        raise SystemExit('run base_active.py first')
    save('candidates.json', {w['address']: [e['token'] for e in w.get('earlyIn') or []] for w in old['wallets']})
    save('discover.json', {'tokens': []})
    early_d = {}
    for w in old['wallets']:
        for e in w.get('earlyIn') or []:
            early_d.setdefault(e['token'], {'sym': e['sym'], 'early': {}})['early'][w['address']] = {'room': e['room'], 'first': w['address']}
    save('early.json', early_d)
    history()
    new = score()
    was, farm = {w['address']: w for w in old['wallets']}, defaultdict(set)
    for x in active['wallets']:
        if x.get('farm'):
            farm[x['group']].add(x['w'])
    group = {w: ws for ws in farm.values() for w in ws}
    for w in new['wallets']:
        a = w['address']
        together = set(w['syncWith']) | set(was[a].get('syncWith') or []) | (group.get(a, set()) - {a})
        w['syncWith'] = sorted(together)
        keep = {'LAUNCH_SNIPER'} & set(was[a]['reasons']) | ({'SYNCHRONIZED_ENTRIES'} if together else set())
        w['reasons'] += sorted(keep - set(w['reasons']))
        if 'LAUNCH_SNIPER' in w['reasons']:
            w['status'] = 'REJECTED'
    new['wallets'].sort(key=lambda x: (x['status'] != 'WATCHLIST', -(x.get('score') or -1)))
    new['universe'] = dict(old['universe'], refreshed=True)
    new['counts'] = dict(Counter(x['status'] for x in new['wallets']))
    new['reasons'] = dict(Counter(x.split(':')[0] for w in new['wallets'] for x in w['reasons']))
    f.write_text(json.dumps(new, separators=(',', ':')) + '\n')
    log('refresh done', new['counts'], new['reasons'])


if __name__ == '__main__':
    if sys.argv[1:] == ['refresh']:
        refresh()
        sys.exit()
    step = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for name, fn in (('discover', discover), ('early', early), ('cross', cross), ('history', history), ('score', score)):
        if step in (name, 'all'):
            fn()
