"""Watchlist for the live feed (scripts/radar/watch.py): the wallets that are on the map.

Same cut as the site (scripts/wallets_v3.py: WATCHLIST, NEXORA Score at or above the map cut, no
shared-funding group). `known` holds the token prefixes each wallet already traded in the 30-day
history, so a buy of a token it never touched shows as NEW in the feed.

`links`: the tokens of the site each wallet bought, with what it still had at the reading (0 = it had left). watch.py reads those
balances on the chain, so the page can say who is still in and who already left.

Uso: python3 scripts/radar/export_watchlist.py
Grava: data/nexora_watchlist.json e, quando a leitura é nova, data/nexora_wallet_rotation.json (quem entrou e quem saiu do mapa)
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import wallets_v3  # noqa: E402


def why_out(w):
    """Why a wallet of the map is no longer on it, as a code the page turns into words (never the cut itself)."""
    if not w or w['status'] == 'NO_DATA':
        return 'NO_DATA'
    codes = [r.split(':')[0] for r in w.get('reasons', [])]
    if w.get('syncWith') or 'SYNCHRONIZED_ENTRIES' in codes:
        return 'SYNCHRONIZED_ENTRIES'
    return codes[0] if codes else 'FAILED_REVIEW'


def links(v3):
    """{chain: {token: {wallet: quantity it still had}}} for the tokens that passed the filter and the wallets of the map."""
    out = {}
    base = v3.get('base') or {}
    kept = {'robinhood': wallets_v3.kept_wallets(v3['scores']), 'base': wallets_v3.kept_wallets(base['scores'])[:wallets_v3.MAX_BASE_WALLETS] if base else []}
    sides = [('robinhood', v3['radar'], [(w['address'], w.get('positions') or []) for w in kept['robinhood']])]
    if base:       # the wallets of the Robinhood Chain that also buy on Base count there too
        mine = {w['address'] for w in kept['robinhood']}
        sides.append(('base', base['radar'], [(w['address'], w.get('positions') or []) for w in kept['base']]
                      + [(a, ps) for a, ps in (base['scores'].get('crossChain') or {}).items() if a in mine]))
    for chain, radar, rows in sides:
        ok = {r['token'] for r in wallets_v3.gate_passed(radar)}
        by = {}
        for a, ps in rows:
            for p in ps:
                if p['token'] in ok and p.get('buys') and p['buyUsd'] >= wallets_v3.MIN_POSITION_USD:
                    by.setdefault(p['token'], {})[a] = 0 if p.get('closed') else p.get('openQty') or 0
        out[chain] = by
    return out


def rotation(prev, scores, kept, why=None):
    """What a new full reading changed on the map: {in: [{a, s}], out: [{a, s, was, why}]}. why = the same reason for all (a new bar)."""
    was, now = {w['address']: w['score'] for w in prev['wallets']}, {w['address']: w['score'] for w in kept}
    by = {w['address']: w for w in scores['wallets']}
    return {'version': 1, 'at': scores['observedAt'], 'before': prev['scoresAt'], 'read': sum(1 for w in scores['wallets'] if w['status'] != 'NO_DATA'),
            'in': [{'a': a, 's': s} for a, s in now.items() if a not in was],
            'out': sorted(({'a': a, 'was': s, 's': (by.get(a) or {}).get('score'), 'why': why or why_out(by.get(a))} for a, s in was.items() if a not in now),
                          key=lambda x: -x['was'])}


def main():
    scores = json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())
    kept = wallets_v3.kept_wallets(scores)
    v3 = wallets_v3.load(ROOT / 'data')
    out = {
        'version': 1, 'chain': scores['chain'], 'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'scoresAt': scores['observedAt'], 'minScore': wallets_v3.MIN_SCORE, 'rule': wallets_v3.RULE,
        'wallets': [{'address': w['address'], 'score': w['score']} for w in kept],
        'known': {w['address']: sorted({p['token'][:12] for p in w.get('positions', [])}) for w in kept},
        'links': links(v3) if v3 else {},
    }
    path = ROOT / 'data/nexora_watchlist.json'
    prev = json.loads(path.read_text()) if path.exists() else None
    if prev and prev['scoresAt'] != scores['observedAt']:
        rot = rotation(prev, scores, kept)
        (ROOT / 'data/nexora_wallet_rotation.json').write_text(json.dumps(rot, separators=(',', ':')) + '\n')
        print(f"rotation: {len(rot['in'])} in, {len(rot['out'])} out")
    elif prev and prev.get('rule', 1) != wallets_v3.RULE:
        # the same readings with another bar for the map: said on the page as what it is, not as a new reading
        rot = {**rotation(prev, scores, kept, 'RAISED_BAR'), 'at': out['builtAt'], 'bar': 1}
        (ROOT / 'data/nexora_wallet_rotation.json').write_text(json.dumps(rot, separators=(',', ':')) + '\n')
        print(f"new bar: {len(rot['in'])} in, {len(rot['out'])} out")
    path.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(f"watchlist: {len(kept)} wallets (score >= {wallets_v3.MIN_SCORE})")


if __name__ == '__main__':
    main()
