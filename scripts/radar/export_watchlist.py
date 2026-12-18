"""Watchlist for the live feed (scripts/radar/watch.py): the wallets that are on the map.

Same cut as the site (scripts/wallets_v3.py: WATCHLIST, NEXORA Score at or above the map cut, no
shared-funding group). `known` holds the token prefixes each wallet already traded in the 30-day
history, so a buy of a token it never touched shows as NEW in the feed.

Uso: python3 scripts/radar/export_watchlist.py
Grava: data/nexora_watchlist.json
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import wallets_v3  # noqa: E402


def main():
    scores = json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())
    kept = wallets_v3.kept_wallets(scores)
    out = {
        'version': 1, 'chain': scores['chain'], 'builtAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'scoresAt': scores['observedAt'], 'minScore': wallets_v3.MIN_SCORE,
        'wallets': [{'address': w['address'], 'score': w['score']} for w in kept],
        'known': {w['address']: sorted({p['token'][:12] for p in w.get('positions', [])}) for w in kept},
    }
    (ROOT / 'data/nexora_watchlist.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(f"watchlist: {len(kept)} wallets (score >= {wallets_v3.MIN_SCORE})")


if __name__ == '__main__':
    main()
