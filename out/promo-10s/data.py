#!/usr/bin/env python3
"""The links and names the three films show → data.json. They are the ones the site uses (scripts/token_bar.py, trade.py, fomo.py): nothing typed here."""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(HERE + '/../..'); sys.path.insert(0, R + '/scripts')
import token_bar, fomo  # noqa: E402
src = open(R + '/scripts/trade.py').read(); alt = re.search(r"'id': 'alt', 'n': 'ALTCOINIST', 'u': '([^']+)'", src).group(1)
one = lambda p: '/' + os.path.relpath(glob.glob(R + '/' + p)[0], R)
tg = token_bar.TOKEN['telegram']; assert re.fullmatch(r'https://t\.me/\w+', tg) and alt.startswith('https://t.me/') and fomo.FOMO_URL.startswith('https://fomo.family/') and fomo.FOMO_HANDLE.startswith('@')
d = {'tg': {'url': tg, 'show': tg.replace('https://', '')}, 'alt': {'url': alt}, 'fomo': {'url': fomo.FOMO_URL, 'handle': fomo.FOMO_HANDLE},
     'img': {'mandy': one('assets/mandy.*.webp'), 'alt': '/scripts/promo/logo/altcoinist.png', 'fomo': '/scripts/brand/fomo_symbol.png', 'fomow': '/scripts/brand/fomo_wordmark.svg'}}
json.dump(d, open(HERE + '/data.json', 'w'), indent=1); print(d)
