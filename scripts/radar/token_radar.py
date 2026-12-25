"""Low-cap token radar of the Robinhood map (observation only; nothing here is approved or a buy signal).

Candidates: tokens the scored wallets bought in the last days, tokens they still hold, the owner's report
seeds and GeckoTerminal new / trending pools. For each token, current market data from DEX Screener
(all pairs: launchpad and migrated pools), the hourly candles of GeckoTerminal for the top candidates,
and the policy filters of risk-intelligence/policy.json.

Categories (descriptive, several can apply):
  NEW         pool younger than 48 h
  CURVE       trades only on a launchpad venue (Pons, Clanker, Bankr, Virtuals, Hoodit...)
  GRADUATED   has a launchpad pool and a younger AMM pool (migrated in the last 72 h)
  SUPPORT     15–45 % below the robust 72 h high (V3.1 timing hypothesis), liquidity kept, buys in the last hour
  VOLUME      high volume: only the busiest fifth of the live tokens trades as much (token_gate.market_standard)

Gate (scripts/radar/token_gate.py, owner's rule of 19/12/2026): liquidity, volume, a buy in the last 24 h,
GoPlus contract checks, real sellers and "the dev never sold". A token that fails any check, or whose check could
not run, is REJECTED and never reaches the site. The ones that pass are QUARANTINE: still observation, because
APPROVED needs the three honeypot checks of METHODOLOGY_V3 section 3 (no on-chain sale simulation here).

Candidates also include the top tokens of each kept wallet, so every token the map could show is gated.

Deep dev check (scripts/radar/deep_dev.py, owner, 20/12/2026: "o top 5 deve ser 100% limpo"): after the gate, the
tokens that passed are checked in radar order until 10 are clean (top 5 + 5 in reserve): wallets the dev funded with
ETH, WETH or USDG around the launch, and where they passed the token, must never have sold. A sale rejects the token
(DEV_SIDE_WALLET_SOLD / DEV_SIBLING_SOLD). Only deep-clean tokens may be on the site's radar list.
Paid DEX Screener profile (orders endpoint): the site shows the project's website and X only then.

Uso: python3 scripts/radar/token_radar.py
Saída: data/nexora_token_radar.json
"""
import json
import math
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import rpc  # noqa: E402
import token_gate  # noqa: E402
import pool_lp  # noqa: E402
import wallets_v3  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CHAIN = 'robinhood'
LAUNCHPADS = {'pons-dot-family', 'pons-v2', 'pons-v2-dex', 'pons-v3', 'clanker-robinhood', 'clank-trade', 'bankr-robinhood',
              'virtuals-robinhood', 'hoodit', 'mint-club-robinhood', 'o1-launchpad-robinhood', 'frontier-fun', 'long-xyz',
              'easya-kickstart-robinhood', 'goo-exchange', 'fobo', 'pons'}
SKIP_SYMBOLS = {'WETH', 'ETH', 'USDG', 'USDC', 'USDT', 'PONS'}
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
                return None
            time.sleep(6 + 8 * i)


def dex_pairs(tokens):
    out = {}
    tokens = sorted(set(tokens))
    for i in range(0, len(tokens), 30):
        pairs = get(f'https://api.dexscreener.com/tokens/v1/{CHAIN}/' + ','.join(tokens[i:i + 30]), spacing=0.3) or []
        for p in pairs:
            out.setdefault(p['baseToken']['address'].lower(), []).append(p)
    return out


def gecko_candidates():
    found = {}
    for path in ('trending_pools?page=1', 'trending_pools?page=2', 'new_pools?page=1', 'new_pools?page=2',
                 'pools?page=1&sort=h24_volume_usd_desc', 'pools?page=1&sort=h24_tx_count_desc'):
        data = get(f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/{path}', spacing=2.3) or {}
        for p in data.get('data', []):
            a = p['attributes']
            base = p['relationships']['base_token']['data']['id'].split('_', 1)[1].lower()
            found.setdefault(base, set()).add(path.split('?')[0])
    return found


def gecko_pools(token):
    """Every pool GeckoTerminal knows for a token, with its venue (dex id), age and reserve."""
    data = get(f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/tokens/{token}/pools?page=1', spacing=2.3) or {}
    out = []
    for p in data.get('data', []):
        a = p['attributes']
        try:
            born = datetime.fromisoformat(a['pool_created_at'].replace('Z', '+00:00')).timestamp()
        except (TypeError, ValueError, AttributeError):
            born = None
        out.append({'dex': p['relationships']['dex']['data']['id'], 'pool': a['address'].lower(), 'born': born,
                    'reserve': num(a.get('reserve_in_usd')) or 0})
    return out


def venue_categories(pools, now, min_liq):
    """CURVE = trades only on a launchpad venue; GRADUATED = launchpad pool plus a younger regular pool with real liquidity."""
    launch = [q for q in pools if q['dex'] in LAUNCHPADS]
    amm = [q for q in pools if q['dex'] not in LAUNCHPADS and q['reserve'] >= min_liq]
    cats = []
    if launch and not amm:
        cats.append('CURVE')
    if launch and amm:
        first_amm = min((q['born'] for q in amm if q['born']), default=None)
        first_launch = min((q['born'] for q in launch if q['born']), default=None)
        if first_amm and first_launch and first_amm > first_launch and now - first_amm <= 72 * 3600:
            cats.append('GRADUATED')
    return cats


def candles(pool):
    url = f'https://api.geckoterminal.com/api/v2/networks/{CHAIN}/pools/{pool}/ohlcv/hour?aggregate=1&limit=168&currency=usd'
    data = get(url, spacing=2.3) or {}
    rows = ((data.get('data') or {}).get('attributes') or {}).get('ohlcv_list') or []
    return sorted(rows, key=lambda r: r[0])


def project_links(pairs):
    """Website and X of the project as DEX Screener lists them (the project fills its own profile)."""
    web, x, site = None, None, None                        # site: also http, read by project_check.py, never a link on the page
    for q in pairs:
        info = q.get('info') or {}
        for w in info.get('websites') or []:
            u = (w.get('url') or '').strip()
            if not web and u.startswith('https://') and len(u) <= 200:
                web = u
            if not site and u.startswith(('https://', 'http://')) and len(u) <= 200:
                site = u
        for so in info.get('socials') or []:
            u = (so.get('url') or '').strip()
            if not x and (so.get('type') == 'twitter' or 'x.com/' in u or 'twitter.com/' in u):
                x = u[:200]
    return {'web': web, 'x': x, **({'site': site} if site and not web else {})}


def dex_paid(token):
    """True when the project paid DEX Screener for its token profile (orders endpoint, approved tokenProfile)."""
    data = get(f'https://api.dexscreener.com/orders/v1/{CHAIN}/{token}', spacing=1.1)
    if data is None:
        return None
    orders = data.get('orders') if isinstance(data, dict) else data
    return any(o.get('type') == 'tokenProfile' and o.get('status') == 'approved' for o in (orders or []))


def best_pair(pairs):
    return max(pairs, key=lambda p: ((p.get('liquidity') or {}).get('usd') or 0, (p.get('volume') or {}).get('h24') or 0))


def num(v):
    try:
        v = float(v)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def main():
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    th = policy['thresholds']
    scores = json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())
    report = json.loads((ROOT / 'data/research/cubs-2026-12-18.json').read_text())
    holds = {h['token_address'].lower() for h in policy.get('honeypot_holds', [])}
    now = time.time()
    kept = wallets_v3.kept_wallets(scores)      # the same wallets the map shows (no coordinated or losing ones)
    weight = {w['address']: w['score'] for w in kept}

    buyers, holders = {}, {}
    for w in kept:
        for p in w.get('positions', []):
            if p['buys'] and p.get('firstBuyAt') and now - p['firstBuyAt'] <= 7 * 86400:
                buyers.setdefault(p['token'], []).append({'wallet': w['address'], 'score': w['score'], 'at': p['firstBuyAt'],
                                                         'usd': p['buyUsd'], 'tx': p['firstTx'], 'sold': p['sells'] > 0})
            if p['openQty'] > 0 and (p.get('openUsd') or 0) >= 20:
                holders.setdefault(p['token'], []).append({'wallet': w['address'], 'qty': p['openQty']})
    seeds = {t['token']: t['symbol'] for t in report['tokens']}
    gk = gecko_candidates()
    own = set()           # the tokens each wallet brings (wallets_v3.PER_WALLET per wallet)
    # Tokens are looked for with more wallets than the map shows (the bar of the map went up on 25/12/2026): finding a token there says
    # nothing in its favour, it goes through the same filter, and only the wallets of the map count in its place on the list.
    for w in wallets_v3.kept_wallets(scores, wide=True):
        own |= {p['token'] for p in w.get('positions', []) if p['buys'] and p.get('firstBuyAt') and now - p['firstBuyAt'] <= 7 * 86400}
        ps = [p for p in w.get('positions', []) if wallets_v3.ADDRESS.fullmatch(p['token'])
              and (p['buyUsd'] >= wallets_v3.MIN_POSITION_USD or (p.get('openUsd') or 0) >= wallets_v3.MIN_POSITION_USD)]
        ps.sort(key=lambda p: -wallets_v3.position_weight(p, now))
        own |= {p['token'] for p in ps[:wallets_v3.PER_WALLET]}
    cands = set(buyers) | set(holders) | set(seeds) | set(gk) | own
    pairs = dex_pairs(cands)
    rows = []
    for tok in cands:
        ps = pairs.get(tok)
        if not ps:
            continue
        p = best_pair(ps)
        sym = p['baseToken']['symbol']
        if sym.upper() in SKIP_SYMBOLS:
            continue
        fdv, mcap = num(p.get('fdv')), num(p.get('marketCap'))
        liq = num((p.get('liquidity') or {}).get('usd')) or 0
        vol = p.get('volume') or {}
        txn = p.get('txns') or {}
        chg = p.get('priceChange') or {}
        created = min((q.get('pairCreatedAt') or now * 1000) for q in ps) / 1000
        dexes = {q.get('dexId') for q in ps}
        launch = [q for q in ps if q.get('dexId') in LAUNCHPADS]
        amm = [q for q in ps if q.get('dexId') not in LAUNCHPADS]
        value = fdv if fdv else mcap
        cats = []
        if now - created <= 48 * 3600:
            cats.append('NEW')
        if launch and not amm:
            cats.append('CURVE')
        if launch and amm and now - min(q.get('pairCreatedAt') or 0 for q in amm) / 1000 <= 72 * 3600:
            cats.append('GRADUATED')
        bw = buyers.get(tok, [])
        rows.append({
            'token': tok, 'symbol': sym[:20], 'name': (p['baseToken'].get('name') or '')[:40], 'pool': p['pairAddress'].lower(),
            'dex': p.get('dexId'), 'labels': p.get('labels') or [], 'dexes': sorted(d for d in dexes if d), 'url': p.get('url'),
            'priceUsd': num(p.get('priceUsd')), 'fdv': fdv, 'marketCap': mcap, 'liquidity': liq, 'quoteUsd': pool_lp.quote_usd(p),
            'volume': {k: num(vol.get(k)) for k in ('m5', 'h1', 'h6', 'h24')}, 'change': {k: num(chg.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'txns': {k: (txn.get(k) or {}) for k in ('m5', 'h1', 'h6', 'h24')}, 'createdAt': int(created), 'categories': cats,
            'band': 'EARLY' if value and value <= policy['market_cap']['early_upper_usd'] else 'ALPHA' if value and value <= policy['market_cap']['alpha_upper_usd'] else 'ABOVE_ALPHA' if value else 'UNKNOWN',
            'buyers': sorted(bw, key=lambda b: b['at']), 'seed': seeds.get(tok), 'gecko': sorted(gk.get(tok, [])),
            # what the wallet holds, valued at the current price (the score file values it at its own time)
            'holders': [{'wallet': h['wallet'], 'usd': round(h['qty'] * num(p.get('priceUsd')), 2) if num(p.get('priceUsd')) else None}
                        for h in holders.get(tok, [])],
            'info': project_links(ps),
        })

    # Relevance (ranking only, never published as a score): wallet convergence first.
    def relevance(r):
        conv = sum(weight.get(b['wallet'], 50) / 100 for b in r['buyers'] if now - b['at'] <= 72 * 3600)
        held = sum(1 for _ in r['holders'])
        early = 1.0 if r['band'] == 'EARLY' else 0.7 if r['band'] == 'ALPHA' else 0.2
        flow = (r['txns']['h1'].get('buys') or 0) - (r['txns']['h1'].get('sells') or 0)
        vol = math.log10(1 + (r['volume']['h24'] or 0))
        cats = len(set(r['categories']) & {'NEW', 'GRADUATED', 'SUPPORT', 'VOLUME'})
        return 3.0 * conv + 1.2 * held + 2.0 * early + 0.6 * vol + 0.4 * cats + 0.05 * max(-20, min(20, flow))

    token_gate.mark_market(rows, policy)
    rows.sort(key=relevance, reverse=True)
    # GeckoTerminal calls only for the tokens that pass the market part of the gate (the others are out anyway).
    alive = [r for r in rows if not token_gate.market_reasons(r, policy)]
    print('market gate', len(alive), 'of', len(rows), flush=True)
    # Launchpad venue from GeckoTerminal (DexScreener calls almost every Robinhood pair "uniswap").
    for r in alive[:90]:
        pools = gecko_pools(r['token'])
        if not pools:
            continue
        r['venues'] = sorted({q['dex'] for q in pools})
        r['categories'] = [c for c in r['categories'] if c not in ('CURVE', 'GRADUATED')] + venue_categories(pools, now, th['min_liquidity_usd'])
    # Hourly candles for the top candidates: support zone and drawdown since the robust high.
    for r in alive[:60]:
        c = candles(r['pool'])
        if len(c) < 6:
            r['drawdownPct'] = None
            continue
        recent = [x for x in c if x[0] >= now - 72 * 3600] or c
        highs = sorted(x[2] for x in recent)
        robust_high = highs[-2] if len(highs) >= 2 else highs[-1]     # second highest hour, not a single wick
        close = c[-1][4]
        dd = 100 * (1 - close / robust_high) if robust_high else None
        lows = [x[3] for x in c[-6:]]
        r['drawdownPct'] = round(dd, 1) if dd is not None else None
        r['high72h'] = robust_high
        r['candles'] = [[int(x[0]), x[4]] for x in c[-72:]]
        buys1h = (r['txns']['h1'].get('buys') or 0)
        if dd is not None and 15 <= dd <= 45 and min(lows) >= 0.85 * close and buys1h > 0 and r['liquidity'] >= th['min_liquidity_usd']:
            r['categories'].append('SUPPORT')

    token_gate.gate(rows, policy, now)
    for r in rows:
        if r['token'] in holds and 'HONEYPOT_HOLD_OPEN' not in r['gateReasons']:
            r['gateReasons'].append('HONEYPOT_HOLD_OPEN')
    # Deep dev check (deep_dev.py): ETH-funded side wallets of the dev must never have sold. Runs in radar order until
    # the top 5 and 5 in reserve are clean, so the token that replaces one leaving the top is already checked.
    deep_dev.run(rows, rpc.head(CHAIN))
    # Dev wallet map of the radar list (dev_map.py): ETH in and out around the launch, every move of the token since.
    try:
        dev_map.run()
    except Exception as e:  # noqa: BLE001  (the map is extra: the radar is saved without it)
        print('dev map failed:', type(e).__name__, str(e)[:200], flush=True)
    # Paid DEX Screener profile: only then the site shows the project's website and X.
    for r in rows:
        if not r['gateReasons']:
            r['dexPaid'] = dex_paid(r['token'])
    for r in rows:
        failed = r['gateReasons']
        r['status'] = 'REJECTED' if failed else 'QUARANTINE'
        r['reasons'] = failed + ['HONEYPOT_SIMULATION_MISSING', 'INDEPENDENCE_NOT_VERIFIED']
    out = {
        'version': 1, 'chain': CHAIN, 'observedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'policy': policy['version'], 'note': 'Observation only. Nothing is approved without the three honeypot checks.',
        'walletScoresAt': scores['observedAt'], 'keptWallets': len(kept),
        'gate': {'std': token_gate.use_standard(),
                 'minTxns6h': token_gate.MIN_TXNS_24H, 'minFdv': token_gate.MIN_FDV, 'maxFdv': token_gate.MAX_FDV, 'minAvgTrade': token_gate.MIN_AVG_TRADE,
                 'maxIdleMin': token_gate.MAX_IDLE_MIN, 'minSellers': token_gate.MIN_SELLERS, 'minTraders': token_gate.MIN_TRADERS,
                 'minLiquidity': th['min_liquidity_usd'], 'minLiqToFdv': th['min_liquidity_to_valuation_ratio'],
                 'deepHours': [deep_dev.PRE_HOURS, deep_dev.POST_HOURS], 'deepTarget': deep_dev.TARGET_CLEAN},
        'tokens': rows,
    }
    (ROOT / 'data/nexora_token_radar.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    q = [r for r in rows if r['status'] == 'QUARANTINE']
    print('tokens', len(rows), 'passed the gate', len(q), 'rejected', len(rows) - len(q))
    for r in q[:15]:
        print(f"  {r['symbol']:<12} fdv {r['fdv'] or 0:>10,.0f} liq {r['liquidity']:>9,.0f} vol24 {r['volume']['h24'] or 0:>10,.0f} "
              f"buyers {len(r['buyers'])} holders {len(r['holders'])} deep {(r.get('deep') or {}).get('status', '-')} "
              f"paid {r.get('dexPaid')} {','.join(r['categories'])}")


if __name__ == '__main__':
    main()
