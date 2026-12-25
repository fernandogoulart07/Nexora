"""Hard gate for every token the site shows (owner's rule, 19/12/2026).

"Olha a liquidez, olha se é honeypot, olha se o dev vendeu. Token tem que ter volume." A token reaches the
map, the radar, the Mandy answers or a BUY button only if it passes ALL of these checks. A check that could not
run counts as a failure (fail_closed, policy.json): the token stays off the site until the data exists.

1. Market (DEX Screener, best pair): FDV >= MIN_FDV (below that a launchpad token is at its floor or rugged),
   FDV <= MAX_FDV (owner's asymmetry rule, 19/12/2026: cheap tokens only, never 10 / 20 / 50 million), liquidity >= policy min_liquidity_usd, liquidity / FDV >= policy ratio, 24 h volume above the "no
   volume" line of the market now (market_standard, US$ 1 to 5 thousand), at least one buy in the last 24 h (policy require_recent_real_buys), at least
   MIN_TXNS_24H transactions in 24 h with an average trade >= MIN_AVG_TRADE (tiny trades in bulk = volume bot),
   and no price collapse (the 5 min rapid drop of the policy, -40 % in 1 h, -50 % in 6 h or -70 % in 24 h).
   The hourly-candle drawdown of the policy is applied by token_radar.py where candles exist.
2. Contract (GoPlus token security, chain 4663): honeypot, cannot buy / sell all, taxes >= MAX_TAX, owner can
   change balances, hidden owner, take back ownership, self destruct, pausable transfers, blacklist or whitelist,
   modifiable slippage, trading cooldown, upgradeable proxy, mintable with a live owner, creator with past
   honeypots. No GoPlus record = failure.
3. Real traders (GeckoTerminal trades of the pool): at least MIN_SELLERS distinct wallets outside the dev
   cluster sold in the last 24 h (evidence that selling works), at least MIN_TRADERS distinct wallets traded
   (a handful of wallets making all the trades = volume bot), and a trade in the last MAX_IDLE_MIN minutes.
   For a token already on the site (`on`) the only one of these that takes it out is a day without a buy (excused).
4. Dev never sold (Robinhood RPC): the dev is the wallet that signed the transaction of the first mint (the
   launchpad factory call or the contract creation), plus the GoPlus creator / owner when they are a wallet used
   for this token only. The cluster follows the token from the dev to other wallets (EOA or EIP-7702 accounts),
   two hops deep. ANY transfer out of the cluster in a transaction with a DEX swap (Uniswap V2/V3/V4,
   PancakeSwap V3) or that pays the wallet in WETH / USDG = sold, and the token is out, even for 1 cent.
   Burns (to 0x0 / 0x…dead) and transfers to contracts without a swap (staking, lockers, adding liquidity) are
   fine. A deployer that created many of the candidate tokens (relayer or serial deployer), a cluster wider than
   MAX_CLUSTER wallets or a dev that controls the pool's liquidity position (can pull it) are failures too.
   Limits: tokens moved through a contract the dev controls, or wallets the dev funded only with ETH, are not
   followed (they are neither cleared nor flagged here).

Cache: data/nexora_token_gate.json (not public). A dev that sold is sold forever; a clean dev is rescanned from
the last block read.
"""
import calendar
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
import pool_lp  # noqa: E402
from keccak import topic  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CHAIN = 'robinhood'
CHAIN_ID = 4663
CACHE_FILE = ROOT / 'data/nexora_token_gate.json'

MIN_FDV = 5000                 # US$
MAX_FDV = 1_000_000            # US$, owner's rule: "token barato", never a 10 / 20 / 50 million one
# The daily volume follows the strength of the market (owner, 23/12/2026: "o volume minimo diario esta muito baixo para os
# padroes atuais, padronize de acordo com a forca do mercado" and then "o valor tem que abaixar, nao aumentar"): the volume
# of the market is low now, so the old fixed US$ 5 thousand asked too much. Measured on the live tokens of the size the
# site looks for, one standard for each chain: the quietest third has "no volume", the busiest fifth has "high volume".
MIN_VOLUME_24H = 1000          # US$, the lowest "no volume" goes (and the rule while the market was not measured)
MAX_VOLUME_24H = 5000          # US$, the highest: a strong market never asks for more than the old fixed rule
NO_VOLUME_SHARE = 1 / 3        # part of the live tokens that trade less than "no volume"
HIGH_VOLUME_SHARE = 4 / 5      # part of the live tokens that trade less than "high volume" (the VOLUME tag)
HIGH_VOLUME_24H = 20_000       # US$, high volume while the market was not measured
VOLUME_SAMPLE = 30             # fewer live tokens than this say nothing about the market: the last standard stays
# Every check of the trading looks at the last 24 h, on both networks and in any market (owner, 24/12/2026: "o veriq foi
# removido por nao ter compras, mas ele teve varias movimentacoes... somente tokens com mais de 24 horas sem compras entram
# pra observacao"). Until then Robinhood asked for a buy in the last hour and for volume in the last 6 h. The codes keep
# their old names (LAST_60_MIN, 6H): saved results and open pages know them.
MIN_TXNS_24H = 10
MIN_AVG_TRADE = 5              # US$ per transaction in 24 h
MIN_BUYS_24H = 1
MAX_IDLE_MIN = 1440            # last trade seen by GeckoTerminal
# Lack of trades alone, nothing wrong with the token. A new token does not enter with one of these; a token already on the
# site (`on`) only leaves for a day without a buy (NO_BUYS), and then it goes under observation, not out (top10.py).
NO_BUYS = {'NO_BUYS_LAST_60_MIN', 'NO_TRADES_LAST_60_MIN'}
QUIET = {'VOLUME_24H_LOW', 'VOLUME_6H_LOW', 'NO_BUYS_LAST_60_MIN', 'LOW_ACTIVITY_6H', 'NO_TRADES_LAST_60_MIN',
         'FEW_INDEPENDENT_SELLERS', 'FEW_TRADERS'}
# Tokens the owner asked to keep in the ranking: being quiet, and the marks a quiet spell leaves (small trades, far below
# the recent high), do not take them out. Everything else does (liquidity, pool money, price collapse, contract, dev).
# Empty since 24/12/2026: $OVRD, the only one, is in FLAGGED now.
KEEP = set()
KEEP_OK = QUIET | {'WASH_TRADING', 'DRAWDOWN_ABOVE_MAX'}
# RED FLAG by hand: what the chain does not show. Out for good, whatever the market says, with the reason on the site.
# (project_check.py reads the X and the website of every token once a day and rejects by itself with the same codes.)
# $OVRD (owner, 24/12/2026: "overdrive desativou o x e sumiu, remova o agora e coloque em red flag"). Checked that day at
# 22:30 UTC: X answers that @UseOverdrive does not exist and get-overdrive.com is offline. The dev did not sell (dev map).
FLAGGED = {'0x0f49c62d6b594323f7e61a8578c48d41b5e889e2': {'why': ['X_GONE', 'SITE_GONE'], 'at': 1798151449}}
MIN_SELLERS = 8                # distinct sellers outside the dev cluster in 24 h
MIN_TRADERS = 15               # distinct wallets in the trades of the last 24 h
MAX_TAX = 0.10
MAX_CLUSTER = 30
MANY_RECIPS = 200              # more wallets than this got the token from one wallet of the group: see dev_scan
MAX_HOPS = 2
SHARED_DEPLOYER = 4            # same signer created this many candidate tokens = relayer / serial deployer

WETH = '0x0bd7d308f8e1639fab988df18a8011f41eacad73'
USDG = '0x5fc5360d0400a0fd4f2af552add042d716f1d168'          # token1 of the USDG / WETH pool
POOL_MANAGER = '0x8366a39cc670b4001a1121b8f6a443a643e40951'
BURN = {'0x' + '0' * 40, '0x000000000000000000000000000000000000dead', '0xdead000000000000000042069420694206942069'}
SWAPS = {topic('Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)'),
         topic('Swap(address,address,int256,int256,uint160,uint128,int24)'),
         topic('Swap(address,address,int256,int256,uint160,uint128,int24,uint128,uint128)'),
         topic('Swap(address,uint256,uint256,uint256,uint256,address)')}
OWNER_OF = '0x6352211e'        # ownerOf(uint256)
GOPLUS_VETO = {
    'is_honeypot': 'HONEYPOT', 'cannot_buy': 'CANNOT_BUY', 'cannot_sell_all': 'CANNOT_SELL_ALL',
    'owner_change_balance': 'OWNER_CAN_CHANGE_BALANCE', 'hidden_owner': 'HIDDEN_OWNER',
    'can_take_back_ownership': 'CAN_TAKE_BACK_OWNERSHIP', 'selfdestruct': 'SELF_DESTRUCT',
    'transfer_pausable': 'TRANSFER_PAUSABLE', 'is_blacklisted': 'BLACKLIST', 'is_whitelisted': 'WHITELIST',
    'slippage_modifiable': 'TAX_MODIFIABLE', 'personal_slippage_modifiable': 'PERSONAL_TAX_MODIFIABLE',
    'trading_cooldown': 'TRADING_COOLDOWN', 'is_proxy': 'UPGRADEABLE_PROXY',
    'honeypot_with_same_creator': 'CREATOR_MADE_HONEYPOTS', 'is_anti_whale': None,
}
UA = {'user-agent': 'nexora-research/0.1', 'accept': 'application/json'}
_last = {'gp': 0.0, 'gk': 0.0}


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def _get(url, key, spacing):
    for i in range(4):
        wait = _last[key] + spacing - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            out = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
            _last[key] = time.time()
            return out
        except Exception:  # noqa: BLE001
            _last[key] = time.time()
            if i == 3:
                return None
            time.sleep(5 + 8 * i)


def num(v):
    try:
        v = float(v)
        return v if v == v and v not in (float('inf'), float('-inf')) else None
    except (TypeError, ValueError):
        return None


_standard = {'low': MIN_VOLUME_24H, 'high': HIGH_VOLUME_24H}


def market_standard(rows, policy):
    """{low: no volume below, high: high volume from} in US$ a day, from the live tokens of the size the site looks for.
    None = too few."""
    th, vols = policy['thresholds'], []
    for r in rows:
        value, liq, day = r.get('fdv') or r.get('marketCap') or 0, r.get('liquidity') or 0, (r.get('txns') or {}).get('h24') or {}
        v = num((r.get('volume') or {}).get('h24')) or 0
        if MIN_FDV <= value <= MAX_FDV and liq >= th['min_liquidity_usd'] and liq / value >= th['min_liquidity_to_valuation_ratio'] \
                and v > 0 and (day.get('buys') or 0) + (day.get('sells') or 0) >= MIN_TXNS_24H:
            vols.append(v)
    if len(vols) < VOLUME_SAMPLE:
        return None
    vols.sort()
    return clamp_standard({'low': vols[int(len(vols) * NO_VOLUME_SHARE)], 'high': vols[int(len(vols) * HIGH_VOLUME_SHARE)]})


def clamp_standard(s):
    return {'low': int(round(min(MAX_VOLUME_24H, max(MIN_VOLUME_24H, s['low'])), -2)), 'high': int(round(max(MAX_VOLUME_24H, s['high']), -2))}


def use_standard(s=None):
    """The standard in use; with one, sets it (the last one measured, from the state file)."""
    if isinstance(s, dict) and all(num(s.get(k)) for k in ('low', 'high')):
        _standard.update(clamp_standard({k: num(s[k]) for k in ('low', 'high')}))
    return dict(_standard)


def volume_level(v24):
    """0 = no volume for the market of now, 1 = fine, 2 = high volume. The site shows only this, never the numbers."""
    v = num(v24) or 0
    return 0 if v < _standard['low'] else 2 if v >= _standard['high'] else 1


def mark_market(rows, policy, measure=True):
    """Measures the market with these rows (all the candidates of the chain) and gives each one its level and tag."""
    rows = list(rows)
    if measure:
        use_standard(market_standard(rows, policy))
    for r in rows:
        r['vl'] = volume_level((r.get('volume') or {}).get('h24'))
        r['categories'] = [c for c in r.get('categories') or [] if c != 'VOLUME'] + (['VOLUME'] if r['vl'] == 2 else [])
    return use_standard()


# 1. Market -----------------------------------------------------------------------------------------------
def excused(r, reasons):
    if r.get('token') in KEEP:
        return [c for c in reasons if c not in KEEP_OK]
    if r.get('on') and (((r.get('txns') or {}).get('h24') or {}).get('buys') or 0) >= MIN_BUYS_24H:
        return [c for c in reasons if c not in QUIET]        # already on the site and somebody bought it today: it stays
    return list(reasons)


def thin(r, g=None):
    """A token of the site that stays only because it still has buys: too little trading today to take a place of the top 10
    from one that has it. g = the summary of its last full scan (sellers and traders)."""
    if r.get('token') in KEEP:
        return False
    tx, g = (r.get('txns') or {}).get('h24') or {}, g or {}
    return not volume_level((r.get('volume') or {}).get('h24')) or (tx.get('buys') or 0) + (tx.get('sells') or 0) < MIN_TXNS_24H \
        or g.get('sellers24h') is not None and g['sellers24h'] < MIN_SELLERS or g.get('traders24h') is not None and g['traders24h'] < MIN_TRADERS


def market_reasons(r, policy):
    th = policy['thresholds']
    out = []
    value = r.get('fdv') or r.get('marketCap')
    liq = r.get('liquidity') or 0
    vol = r.get('volume') or {}
    tx = r.get('txns') or {}
    chg = r.get('change') or {}
    if not r.get('priceUsd'):
        out.append('NO_PRICE')
    if liq < th['min_liquidity_usd']:
        out.append('LIQUIDITY_BELOW_MIN')
    if r.get('quoteUsd') is not None and r['quoteUsd'] < pool_lp.MIN_REAL_USD:
        out.append('POOL_MONEY_LOW')         # almost all of the liquidity is the token itself: nothing to pay sellers with
    if not value:
        out.append('NO_VALUATION')
    else:
        if value < MIN_FDV:
            out.append('VALUATION_BELOW_MIN')
        if value > MAX_FDV:
            out.append('VALUATION_ABOVE_MAX')
        if liq / value < th['min_liquidity_to_valuation_ratio']:
            out.append('LIQUIDITY_TO_VALUATION_LOW')
    if not volume_level(vol.get('h24')):
        out.append('VOLUME_24H_LOW')
    day = tx.get('h24') or {}
    if (day.get('buys') or 0) < MIN_BUYS_24H:
        out.append('NO_BUYS_LAST_60_MIN')
    n = (day.get('buys') or 0) + (day.get('sells') or 0)
    if n < MIN_TXNS_24H:
        out.append('LOW_ACTIVITY_6H')
    elif (num(vol.get('h24')) or 0) / n < MIN_AVG_TRADE:
        out.append('WASH_TRADING')
    if (num(chg.get('m5')) or 0) <= -th['rapid_drop_15m_pct'] or (num(chg.get('h1')) or 0) <= -40 \
            or (num(chg.get('h6')) or 0) <= -50 or (num(chg.get('h24')) or 0) <= -70:
        out.append('PRICE_COLLAPSE')
    flag = FLAGGED.get(r.get('token'))
    return (list(flag['why']) if flag else []) + excused(r, out)


# 2. Contract (GoPlus) --------------------------------------------------------------------------------------
def goplus(token):
    data = _get(f'https://api.gopluslabs.io/api/v1/token_security/{CHAIN_ID}?contract_addresses={token}', 'gp', 0.7)
    if not data or data.get('code') != 1:
        return None
    res = (data.get('result') or {}).get(token) or (data.get('result') or {}).get(token.lower())
    return res or None


def goplus_reasons(gp):
    if not gp:
        return ['GOPLUS_NO_DATA']
    out = [code for k, code in GOPLUS_VETO.items() if code and str(gp.get(k)) == '1']
    for k in ('buy_tax', 'sell_tax', 'transfer_tax'):
        t = num(gp.get(k))
        if t is not None and t >= MAX_TAX:
            out.append(k.upper() + '_HIGH')
    owner = (gp.get('owner_address') or '').lower()
    if str(gp.get('is_mintable')) == '1' and owner and owner not in BURN:
        out.append('MINTABLE_BY_OWNER')
    return out


# 3. Real sellers (GeckoTerminal trades) --------------------------------------------------------------------
def trades(pool, now):
    data = _get(f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/pools/{pool}/trades', 'gk', 2.3)
    if data is None:
        return None
    rows = []
    for t in data.get('data', []):
        a = t.get('attributes') or {}
        try:
            at = calendar.timegm(time.strptime(a['block_timestamp'], '%Y-%m-%dT%H:%M:%SZ'))
        except (KeyError, ValueError, TypeError):
            continue
        rows.append({'at': at, 'kind': a.get('kind'), 'from': (a.get('tx_from_address') or '').lower(),
                     'usd': num(a.get('volume_in_usd')) or 0, 'tx': a.get('tx_hash')})
    return {'last': max((r['at'] for r in rows), default=None), 'rows': [r for r in rows if now - r['at'] <= 86400]}


# 4. Dev never sold -----------------------------------------------------------------------------------------
def _code_kind(addresses):
    """'eoa' (no code or an EIP-7702 delegation) or 'contract' for each address."""
    addresses = sorted(set(addresses))
    res = rpc.batch(CHAIN, [('eth_getCode', [a, 'latest']) for a in addresses], workers=4)
    out = {}
    for a, code in zip(addresses, res):
        if code is None:
            out[a] = None
        else:
            out[a] = 'eoa' if code in ('0x', '0x0') or code.startswith('0xef0100') else 'contract'
    return out


def first_mint(token, head):
    zero = rpc.pad('0x' + '0' * 40)
    ms = rpc.logs(CHAIN, 0, head, [rpc.TRANSFER, zero], address=token, span=10_000_000, workers=4)
    if not ms:
        return None
    ms.sort(key=lambda m: (int(m['blockNumber'], 16), int(m['logIndex'], 16)))
    m = ms[0]
    tx = rpc.call(CHAIN, 'eth_getTransactionByHash', [m['transactionHash']])
    return {'block': int(m['blockNumber'], 16), 'tx': m['transactionHash'], 'signer': tx['from'].lower(),
            'to': rpc.unpad(m['topics'][2]), 'factory': (tx.get('to') or '').lower() or None}


def _sold_in(receipt, wallet, quotes=None):
    """A transfer in this transaction is a sale if the receipt has a DEX swap or pays the wallet in WETH / USDG."""
    for lg in (receipt or {}).get('logs', []):
        t = lg.get('topics') or []
        if not t:
            continue
        if t[0] in SWAPS:
            return True
        if t[0] == rpc.TRANSFER and len(t) == 3 and lg['address'].lower() in (quotes or (WETH, USDG)) and rpc.unpad(t[2]) == wallet:
            return True
    return False


def dev_scan(token, start_block, head, seeds, prev=None, skip_tx=None):
    """Follows the token out of the seed wallets; returns the cluster, the sales and where tokens went."""
    prev = prev or {}
    cluster = dict(prev.get('cluster') or {})          # wallet -> hop
    for s in seeds:
        cluster.setdefault(s, 0)
    scanned_to = prev.get('scannedTo') or {}           # wallet -> last block read
    sold = list(prev.get('sold') or [])
    moved = list(prev.get('moved') or [])
    burned = prev.get('burned') or 0
    queue = list(cluster)
    seen_tx = {s['tx'] for s in sold} | {m['tx'] for m in moved}
    spread = False
    while queue:
        w = queue.pop(0)
        lo = max(start_block, (scanned_to.get(w) or 0) + 1)
        if lo > head:
            continue
        out = rpc.logs(CHAIN, lo, head, [rpc.TRANSFER, rpc.pad(w)], address=token, span=10_000_000, workers=4)
        scanned_to[w] = head
        if not out:
            continue
        recips = [rpc.unpad(lg['topics'][2]) for lg in out]
        many = [r for r in dict.fromkeys(recips) if r not in BURN and r not in cluster]
        if len(many) > MANY_RECIPS:
            # Thousands of transfers (TA, 23/12/2026: over 10 000, 18 minutes per try and never finished). Every wallet that
            # got the token is either a sale or one more wallet of the group, so more than MAX_CLUSTER of them is already out.
            kinds = _code_kind(many[:MANY_RECIPS])
            if sum(1 for k in kinds.values() if k == 'eoa') > MAX_CLUSTER:
                spread = True
                scanned_to.pop(w)                          # not read: a later check must find the same
                break
        receipts = rpc.batch(CHAIN, [('eth_getTransactionReceipt', [lg['transactionHash']]) for lg in out], workers=4)
        if any(r is None for r in receipts):
            raise RuntimeError('receipt missing')
        kinds = _code_kind([r for r in recips if r not in BURN and r not in cluster])
        for lg, rc, to in zip(out, receipts, recips):
            key = lg['transactionHash'] + ':' + lg['logIndex']
            if key in seen_tx:
                continue
            seen_tx.add(key)
            if lg['transactionHash'] == skip_tx:
                continue          # the creation transaction itself (deploy, pool and first liquidity)
            amount = int(lg['data'], 16) if lg['data'] not in ('0x', '') else 0
            ev = {'wallet': w, 'to': to, 'tx': key, 'block': int(lg['blockNumber'], 16), 'raw': str(amount)}
            if to in BURN:
                burned += 1
                continue
            if _sold_in(rc, w):
                sold.append(ev)
                continue
            if to in cluster:
                continue
            kind = kinds.get(to)
            if kind == 'eoa':
                if cluster[w] + 1 > MAX_HOPS:
                    ev['note'] = 'beyond hops'
                    moved.append(ev)
                    continue
                if len(cluster) >= MAX_CLUSTER:
                    spread = True
                    continue
                cluster[to] = cluster[w] + 1
                queue.append(to)
                ev['note'] = 'wallet'
                moved.append(ev)
            else:
                ev['note'] = 'contract' if kind == 'contract' else 'unknown'
                moved.append(ev)
    return {'cluster': cluster, 'scannedTo': scanned_to, 'sold': sold, 'moved': moved[-40:], 'burned': burned,
            'spread': spread}


def lp_controlled_by(gp, cluster):
    """True when a wallet of the dev cluster owns an unlocked LP token or the V4 position NFT of the pool."""
    for h in (gp or {}).get('lp_holders') or []:
        addr = (h.get('address') or '').lower()
        if addr in cluster and not int(h.get('is_locked') or 0):
            return True
        for nft in h.get('NFT_list') or []:
            try:
                nid = int(nft.get('NFT_id'))
            except (TypeError, ValueError):
                continue
            if num(nft.get('NFT_percentage')) and num(nft.get('NFT_percentage')) < 0.2:
                continue
            try:
                res = rpc.call(CHAIN, 'eth_call', [{'to': addr, 'data': OWNER_OF + hex(nid)[2:].rjust(64, '0')}, 'latest'], tries=2)
            except Exception:  # noqa: BLE001   no such position (burned) or not an NFT manager
                continue
            if res and len(res) >= 66 and rpc.unpad(res) in cluster:
                return True
    return False


def load_cache():
    try:
        return json.loads(CACHE_FILE.read_text())
    except (OSError, ValueError):
        return {'version': 1, 'tokens': {}}


def save_cache(cache):
    CACHE_FILE.write_text(json.dumps(cache, separators=(',', ':')) + '\n')


PONS_FACTORY = '0x134216de473810945cd63d6c874e7a5c42e64ced'      # its "token created" event has the creator in topic 2
PONS_CREATED = '0x842c5bda411a0e2bd89d5c6ff6127908991b5ace838b8ffea29341800846f331'
PONS_START = 120_000_000


def launches(signer, head, cache):
    """How many tokens a wallet already launched on Pons. The candidates of one run show only a part of them: on 24/12/2026
    the signer of $CURL had launched 266 tokens and a single one was a candidate."""
    if CHAIN != 'robinhood':
        return 0
    to, n = cache.setdefault('launches', {}).get(signer) or (PONS_START - 1, 0)
    if to < head:
        n += len(rpc.logs(CHAIN, to + 1, head, [PONS_CREATED, None, rpc.pad(signer)], address=PONS_FACTORY, span=10_000_000, workers=3))
        cache['launches'][signer] = [head, n]
    return n


def dev_check(token, gp, head, cache, deployers):
    """Returns (reasons, summary). Fills the cache entry of the token."""
    entry = cache['tokens'].get(token) or {}
    if entry.get('devStatus') == 'SOLD':
        return ['DEV_SOLD'], entry
    mint = entry.get('mint')
    if not mint:
        mint = first_mint(token, head)
        if not mint:
            return ['DEV_UNKNOWN'], entry
        entry['mint'] = mint
    signer = mint['signer']
    if max(deployers.get(signer, 0), launches(signer, head, cache)) >= SHARED_DEPLOYER:
        entry['devStatus'] = 'SHARED_DEPLOYER'
        cache['tokens'][token] = entry
        return ['DEV_SHARED_DEPLOYER'], entry
    seeds = {signer}
    extra = [a for a in ((gp or {}).get('creator_address'), (gp or {}).get('owner_address'), mint.get('to'))
             if a and a.lower() not in BURN]
    kinds = _code_kind([a.lower() for a in extra]) if extra else {}
    for a in extra:
        a = a.lower()
        if kinds.get(a) == 'eoa' and deployers.get(a, 0) < SHARED_DEPLOYER:
            seeds.add(a)
    scan = dev_scan(token, mint['block'], head, seeds, entry.get('scan'), skip_tx=mint['tx'])
    entry['scan'] = scan
    entry['dev'] = signer
    reasons = []
    if scan['sold']:
        reasons.append('DEV_SOLD')
        entry['devStatus'] = 'SOLD'
    elif scan['spread']:
        reasons.append('DEV_CLUSTER_TOO_WIDE')
        entry['devStatus'] = 'SPREAD'
    else:
        entry['devStatus'] = 'CLEAN'
    if gp and lp_controlled_by(gp, scan['cluster']):
        reasons.append('DEV_CONTROLS_LIQUIDITY')
    entry['checkedAt'] = int(time.time())
    cache['tokens'][token] = entry
    return reasons, entry


def summary(entry, gp, tr, cluster):
    """Small public summary for the site (no raw amounts)."""
    scan = entry.get('scan') or {}
    sellers = {r['from'] for r in (tr or {}).get('rows', []) if r['kind'] == 'sell' and r['from'] not in cluster}
    return {
        'dev': entry.get('dev'), 'devStatus': entry.get('devStatus'), 'cluster': len(scan.get('cluster') or {}),
        'devSold': [s['tx'].split(':')[0] for s in scan.get('sold', [])][:3],
        'burns': scan.get('burned') or 0, 'toContracts': sum(1 for m in scan.get('moved', []) if m.get('note') == 'contract'),
        'sellers24h': len(sellers), 'traders24h': len({r['from'] for r in (tr or {}).get('rows', []) if r['from'] not in cluster}),
        'lastTradeAt': int(tr['last']) if tr and tr.get('last') else None,
        'holders': int(num(gp.get('holder_count')) or 0) if gp else None,
        'tax': [num(gp.get('buy_tax')), num(gp.get('sell_tax'))] if gp else None,
        'checkedAt': int(time.time()),
    }


def gate(rows, policy, now, progress=True):
    """Applies the four checks to radar rows (in place): r['gate'] = summary, r['gateReasons'] = failures."""
    cache = load_cache()
    head = rpc.head(CHAIN)
    th_drawdown = policy['thresholds']['max_drawdown_pct']
    for r in rows:
        r['gateReasons'] = market_reasons(r, policy)
        if r.get('drawdownPct') is not None and r['drawdownPct'] >= th_drawdown:
            r['gateReasons'] += excused(r, ['DRAWDOWN_ABOVE_MAX'])
    live = [r for r in rows if not r['gateReasons']]
    if progress:
        log('gate: market ok', len(live), 'of', len(rows))
    # Pass 1: who signed the creation of each candidate (a relayer or serial deployer signs many of them).
    for r in live:
        e = cache['tokens'].setdefault(r['token'], {})
        if not e.get('mint'):
            try:
                e['mint'] = first_mint(r['token'], head)
            except Exception as err:  # noqa: BLE001
                log('  mint lookup failed', r['symbol'], str(err)[:120])
    save_cache(cache)
    deployers = {}
    for e in cache['tokens'].values():
        if e.get('mint'):
            deployers[e['mint']['signer']] = deployers.get(e['mint']['signer'], 0) + 1
    for i, r in enumerate(live):
        tok = r['token']
        gp = goplus(tok)
        reasons = goplus_reasons(gp)
        try:
            dev_reasons, entry = dev_check(tok, gp, head, cache, deployers)
        except Exception as e:  # noqa: BLE001
            dev_reasons, entry = ['DEV_CHECK_FAILED'], {}
            log('  dev check failed', r['symbol'], str(e)[:120])
        reasons += dev_reasons
        if entry.get('mint') and not dev_reasons:          # the pool itself, read on chain (pool_lp.py)
            try:
                reasons += pool_lp.gate_check(CHAIN, tok, r['pool'], r.get('priceUsd'), entry, head, POOL_MANAGER, USDG)
            except Exception as e:  # noqa: BLE001
                reasons.append('POOL_UNREAD')
                log('  pool check failed', r['symbol'], str(e)[:120])
        cluster = set((entry.get('scan') or {}).get('cluster') or {})
        tr = trades(r['pool'], now)
        if tr is None:
            reasons.append('TRADES_UNAVAILABLE')
        else:
            if not tr['last'] or now - tr['last'] > MAX_IDLE_MIN * 60:
                reasons.append('NO_TRADES_LAST_60_MIN')
            sellers = {t['from'] for t in tr['rows'] if t['kind'] == 'sell' and t['from'] not in cluster}
            if len(sellers) < MIN_SELLERS:
                reasons.append('FEW_INDEPENDENT_SELLERS')
            if len({t['from'] for t in tr['rows'] if t['from'] not in cluster}) < MIN_TRADERS:
                reasons.append('FEW_TRADERS')
            if any(t['kind'] == 'sell' and t['from'] in cluster for t in tr['rows']):
                reasons.append('DEV_SOLD')
                entry['devStatus'] = 'SOLD'
        r['gateReasons'] = sorted(set(excused(r, reasons)))
        r['gate'] = summary(entry, gp, tr, cluster)
        if progress and (i + 1) % 10 == 0:
            log(f'gate: {i + 1}/{len(live)}', r['symbol'], r['gateReasons'] or 'PASS')
            save_cache(cache)
    save_cache(cache)
    passed = [r for r in rows if not r['gateReasons']]
    if progress:
        log('gate: passed', len(passed), 'of', len(rows))
    return passed
