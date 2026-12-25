#!/usr/bin/env python3
"""Server data for the real scan (api/scan.js): the radar's rules and what the radar already knows.

    python3 scripts/scan_data.py            -> api/_scan_data.json

The scan runs the same checks as scripts/radar/token_gate.py and deep_dev.py (tokens) and wallet_history.py (wallets).
The numbers come from those modules, so the scan and the radar never drift apart. What the radar already proved is
reused: a dev that sold stays sold, the launch transaction of each token it saw, the side wallets of the clean ones,
and the wallets already scored (status, flags and position on the map). Stays on the server: api/_*.json is not served.
"""
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts' / 'radar'))
sys.path.insert(0, str(ROOT / 'scripts'))

import pool_lp  # noqa: E402
import features  # noqa: E402
import token_gate  # noqa: E402
import deep_dev  # noqa: E402
import wallet_history  # noqa: E402
import wallets_v3  # noqa: E402

OUT = ROOT / 'api' / '_scan_data.json'


def load(path, default=None):
    try:
        return json.loads((ROOT / path).read_text())
    except (OSError, ValueError):
        return default


def known_tokens(cache):
    out = {}
    for tok, e in (cache.get('tokens') or {}).items():
        mint = e.get('mint')
        if not mint:
            continue
        scan = e.get('scan') or {}
        row = {'mint': mint, 'devStatus': e.get('devStatus')}
        if scan.get('cluster'):
            row['cluster'] = scan['cluster']
        if e.get('devStatus') == 'SOLD':
            row['sold'] = [s['tx'].split(':')[0] for s in scan.get('sold', [])][:3]
        deep = e.get('deep') or {}
        if deep.get('status') == 'CLEAN' and deep.get('members') and deep.get('window'):
            row['deep'] = {'status': 'CLEAN', 'members': deep['members'], 'window': deep['window']}
        elif deep.get('status') == 'SOLD':
            row['deep'] = {'status': 'SOLD', 'linked': deep.get('linked'), 'byVia': deep.get('byVia'), 'holdPct': deep.get('holdPct'),
                           'sold': [{'wallet': s['wallet'], 'via': s['via'], 'tx': s['tx']} for s in deep.get('sold', [])][:10]}
        out[tok] = row
    return out


def known_wallets(scores, universe):
    kept = {w['address']: i + 1 for i, w in enumerate(wallets_v3.kept_wallets(scores))}
    out = {}
    for w in scores.get('wallets', []):
        st = w.get('stats') or {}
        out[w['address']] = {
            's': w.get('status'), 'r': sorted({r.split(':')[0] for r in w.get('reasons', [])}), 'sync': bool(w.get('syncWith')),
            'rank': kept.get(w['address']),
        }
    for w in universe.get('wallets', []):
        if w.get('contract') and w['address'] not in out:
            out[w['address']] = {'s': 'REJECTED', 'r': ['CONTRACT'], 'sync': False, 'rank': None}
    return out


def auto_pool(cache, scores):
    """What the server may put in the queue by itself (api/_scan_auto.cjs): tokens with how many scored wallets traded them,
    wallets in turns (best first), and the addresses it never picks (on the site already, dev sold, shared deployer)."""
    radar = load('data/nexora_token_radar.json', {'tokens': []})
    wallets = scores.get('wallets', [])
    kept = {w['address'] for w in wallets_v3.kept_wallets(scores)}
    smart = Counter(t for w in wallets if w.get('status') == 'WATCHLIST' and (w.get('score') or 0) >= wallets_v3.WIDE_SCORE
                    for t in {(p.get('token') or '').lower() for p in w.get('positions') or []} if t)
    tokens = {t['token'].lower() for t in radar['tokens']} | {t for t, n in smart.items() if n >= 3}
    skip = {t['token'].lower() for t in radar['tokens'] if t.get('gate') and not t.get('gateReasons')}
    skip |= set(token_gate.FLAGGED)
    side = set()
    for tok, e in (cache.get('tokens') or {}).items():
        deep = e.get('deep') or {}
        if e.get('devStatus') in ('SOLD', 'SHARED_DEPLOYER') or deep.get('status') == 'SOLD':
            skip.add(tok)
        side |= {s['wallet'] for s in deep.get('sold', [])}
    # launchers whose tokens never pass: transfers can be paused (Long / Bankr contracts, see launchpads.py)
    tokens = sorted((t for t in tokens - skip if not t.endswith(('1e18', 'ba3'))), key=lambda t: (-smart[t], t))
    line = [w for w in wallets if w.get('status') == 'WATCHLIST' and not w.get('reasons') and not w.get('syncWith')
            and w['address'] not in kept | side and (w.get('stats') or {}).get('x2')]
    line.sort(key=lambda w: (-(w.get('score') or 0), w['address']))
    # the wallets of the map, read again in turns, the last of the ranking first (the rotation: scripts/radar/wallet_rotation.py)
    review = [w['address'] for w in reversed(wallets_v3.kept_wallets(scores))]
    return {'tokens': [[t, smart[t]] for t in tokens[:1400]], 'wallets': [w['address'] for w in line], 'review': review, 'skip': sorted(skip)}


def site_wallets():
    """The wallets of the site's map, [address, score] (both chains: the same address works on Robinhood)."""
    v3 = wallets_v3.load(ROOT / 'data') or {}
    out = {w['address']: w['score'] for w in wallets_v3.kept_wallets(v3.get('scores') or {'wallets': []})}
    for w in wallets_v3.kept_wallets((v3.get('base') or {}).get('scores') or {'wallets': []})[:wallets_v3.MAX_BASE_WALLETS]:
        out.setdefault(w['address'], w['score'])
    return [[a, round(s, 1)] for a, s in out.items()]


def radar_scale():
    """Relevance of every token of the last radar, best first: where a new token falls on the TOP TOKENS list (the same
    scale as wallets_v3.base_places). Stays on the server."""
    radar = load('data/nexora_token_radar.json')
    if not radar:
        return []
    now = datetime.fromisoformat(radar['observedAt']).timestamp()
    return sorted((round(wallets_v3.relevance(r, now), 4) for r in radar['tokens']), reverse=True)


def main():
    policy = load('risk-intelligence/policy.json', {})
    wpolicy = load('risk-intelligence/wallet-policy.json', {})
    cache = load('data/nexora_token_gate.json', {'tokens': {}})
    scores = load('data/nexora_wallet_scores.json', {'wallets': []})
    universe = load('data/nexora_universe.json', {'wallets': []})
    report = load('data/research/cubs-2026-12-18.json', {'groups': []})
    deployers = Counter(e['mint']['signer'] for e in cache.get('tokens', {}).values() if e.get('mint'))
    th = policy.get('thresholds') or {}
    data = {
        'version': 1,
        'policyVersion': policy.get('version'),
        'gate': {k: getattr(token_gate, k) for k in ('MIN_FDV', 'MAX_FDV', 'MIN_VOLUME_24H', 'MAX_VOLUME_24H', 'HIGH_VOLUME_24H', 'MIN_TXNS_24H',
                                                      'MIN_AVG_TRADE', 'MIN_BUYS_24H', 'MAX_IDLE_MIN', 'MIN_SELLERS', 'MIN_TRADERS',
                                                      'MAX_TAX', 'MAX_CLUSTER', 'MAX_HOPS', 'SHARED_DEPLOYER')} | {'MIN_REAL_USD': pool_lp.MIN_REAL_USD},
        'policy': {k: th[k] for k in ('min_liquidity_usd', 'min_liquidity_to_valuation_ratio', 'rapid_drop_15m_pct', 'max_drawdown_pct')},
        'deep': {k: getattr(deep_dev, k) for k in ('PRE_HOURS', 'POST_HOURS', 'CHUNK', 'SAFE_BLOCKS', 'MAX_MEMBERS', 'ETH_HOPS',
                                                    'SERVICE_NONCE', 'SERVICE_FANOUT', 'DUST_WEI', 'LIST_SPAN', 'TOKEN_SPAN')},
        'wallet': {
            'BOT_TXS': wallet_history.BOT_TXS, 'BOT_SWAPS_ONE_TOKEN': wallet_history.BOT_SWAPS_ONE_TOKEN,
            'MIN_PAID_USD': wallet_history.MIN_PAID_USD, 'STABLE_SYMBOLS': sorted(wallet_history.STABLE_SYMBOLS),
            'MAP_MIN_SCORE': wallets_v3.MIN_SCORE, 'MAP_MIN_CLOSED': wallets_v3.MIN_CLOSED,
            'MAP_WITHOUT_BEST': 1 if wallets_v3.STRICT else 0, 'DAYS': 30,
            'policy': {k: wpolicy.get(k) for k in ('version', 'min_distinct_tokens', 'min_verified_closed_positions',
                                                    'min_realized_2x_tokens', 'min_closed_win_rate',
                                                    'min_net_realized_pnl_usd_exclusive', 'min_history_days')},
        },
        'sharedDeployers': sorted({s for s, n in deployers.items() if n >= token_gate.SHARED_DEPLOYER} |
                                  {s for s, (_, n) in cache.get('launches', {}).items() if n >= token_gate.SHARED_DEPLOYER}),
        'flagged': {t: list(f['why']) for t, f in token_gate.FLAGGED.items()},       # taken out by hand: never passes
        'honeypotHolds': sorted({h['token_address'].lower() for h in policy.get('honeypot_holds', [])}),
        'groups': {m.lower(): g['id'] for g in report.get('groups', []) for m in g.get('members', [])},
        'knownTokens': known_tokens(cache),
        'knownWallets': known_wallets(scores, universe),
        'auto': auto_pool(cache, scores),
        # FASE 2 (24/12/2026): what a token that passes needs (api/_scan_links.cjs)
        'phase2': features.on('fase2'),
        'site': site_wallets(),
        'rel': radar_scale(),
        'bands': [policy['market_cap'][k] for k in ('early_upper_usd', 'alpha_upper_usd')] if policy.get('market_cap') else [],
        'scoresAt': scores.get('observedAt'),
    }
    OUT.write_text(json.dumps(data, separators=(',', ':')) + '\n')
    print('api/_scan_data.json', f'{OUT.stat().st_size / 1024:.0f} KB', 'tokens', len(data['knownTokens']),
          'wallets', len(data['knownWallets']), 'shared deployers', len(data['sharedDeployers']))


if __name__ == '__main__':
    main()
