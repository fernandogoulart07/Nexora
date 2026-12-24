"""Watchlist for the live feed (scripts/radar/watch.py): the wallets that are on the map.

Same cut as the site (scripts/wallets_v3.py: WATCHLIST, NEXORA Score at or above the map cut, no
shared-funding group). `known` holds the token prefixes each wallet already traded in the 30-day
history, so a buy of a token it never touched shows as NEW in the feed.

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


def rotation(prev, scores, kept):
    """What a new full reading changed on the map: {in: [{a, s}], out: [{a, s, was, why}]}."""
    was, now = {w['address']: w['score'] for w in prev['wallets']}, {w['address']: w['score'] for w in kept}
    by = {w['address']: w for w in scores['wallets']}
    return {'version': 1, 'at': scores['observedAt'], 'before': prev['scoresAt'], 'read': sum(1 for w in scores['wallets'] if w['status'] != 'NO_DATA'),
            'in': [{'a': a, 's': s} for a, s in now.items() if a not in was],
            'out': sorted(({'a': a, 'was': s, 's': (by.get(a) or {}).get('score'), 'why': why_out(by.get(a))} for a, s in was.items() if a not in now),
                          key=lambda x: -x['was'])}


def main():
    scores = json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())
    kept = wallets_v3.kept_wallets(scores)
    out = {
        'version': 1, 'chain': scores['chain'], 'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'scoresAt': scores['observedAt'], 'minScore': wallets_v3.MIN_SCORE,
        'wallets': [{'address': w['address'], 'score': w['score']} for w in kept],
        'known': {w['address']: sorted({p['token'][:12] for p in w.get('positions', [])}) for w in kept},
    }
    path = ROOT / 'data/nexora_watchlist.json'
    prev = json.loads(path.read_text()) if path.exists() else None
    if prev and prev['scoresAt'] != scores['observedAt']:
        rot = rotation(prev, scores, kept)
        (ROOT / 'data/nexora_wallet_rotation.json').write_text(json.dumps(rot, separators=(',', ':')) + '\n')
        print(f"rotation: {len(rot['in'])} in, {len(rot['out'])} out")
    path.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(f"watchlist: {len(kept)} wallets (score >= {wallets_v3.MIN_SCORE})")


if __name__ == '__main__':
    main()
