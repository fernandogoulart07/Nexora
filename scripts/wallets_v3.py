"""NEXORA V3 map: scored Robinhood wallets and the low-cap token radar.

Same renderer and data shape as the historical preview (research_snapshot.py): wallets in `ee`,
tokens in `te`, links in `ne`. Only the data changes. Inputs (not public, under data/):
  nexora_wallet_scores.json  scripts/radar/wallet_history.py (30 days of on-chain trades, Score V3)
  nexora_token_radar.json    scripts/radar/token_radar.py (new, curve, graduated, volume, support)
The positions of each wallet go to a small file of its own (assets/wv3-<hash>/<id>.json), loaded only
when a wallet is opened, so the page stays small.

Rules (risk-intelligence/METHODOLOGY_V3.md): nothing here is APPROVED. Wallets on the map are a
watchlist (independence cannot be verified from public logs). Tokens: only the ones that passed the hard
gate of scripts/radar/token_gate.py (liquidity, volume, a buy in the last 24 h, GoPlus contract checks, real
sellers, the dev never sold) reach the site, as QUARANTINE (the on-chain sale simulation is not run). A
rejected token never appears: not on the map, not in the radar, not in a wallet galaxy, not as a link.
The wallet's own trade history (positions file) still lists every trade, without a map link.
"""

import glob
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import sys
from datetime import datetime
from pathlib import Path

import brand_links
import features

ROOT = Path(__file__).resolve().parent.parent
ADDRESS = re.compile(r'0x[0-9a-f]{40}')
TX = re.compile(r'0x[0-9a-f]{64}')
POOL = re.compile(r'0x(?:[0-9a-f]{40}|[0-9a-f]{64})')     # v2/v3 pair address or v4 pool id
EXPLORER = 'https://robinhoodchain.blockscout.com'
EXPLORERS = {'robinhood': EXPLORER, 'base': 'https://basescan.org'}
MAX_BASE_WALLETS = 60         # Base wallets on the map (scripts/radar/base_wallets.py), next to the Robinhood ones

# The bar of the map. Raised on 25/12/2026 ("O mapa pode cair") after a test of the list of 19/12 against what the same wallets did
# until 24/12: a short record and a profit made by a single trade were luck. Stays on the server: the page never says the numbers.
STRICT = features.on('regua_carteiras')
RULE = 2 if STRICT else 1     # which bar made the map: the live rotation counts only for the map it was made for
WIDE_SCORE, WIDE_CLOSED = 55, 3                     # the bar before, still used to look for tokens (token_radar.py)
MIN_SCORE = float(os.environ.get('NEXORA_V3_MIN_SCORE', 65 if STRICT else WIDE_SCORE))
MIN_CLOSED = 5 if STRICT else WIDE_CLOSED           # closed positions in the 30 days
MAX_WALLETS = 150
STYLES = (5, 60)              # minutes: up to 5 = in and out in moments, up to 60 = within the hour, more = patient
EDGES_PER_WALLET = 30         # the wallet galaxy shows 12, then up to 30
RADAR_TOKENS = 150            # radar tokens nobody on the map traded yet (the linked ones always enter)
PER_WALLET = 16               # each wallet brings its own top tokens, even outside the radar
MARKET_TOKENS = 120          # tokens quoted live by /api/market (DEX Screener batches of 30)
MIN_POSITION_USD = 20        # dust and airdrops stay out (project rule)


def load(data_dir):
    root = Path(data_dir)
    scores, radar = root / 'nexora_wallet_scores.json', root / 'nexora_token_radar.json'
    if not scores.exists() or not radar.exists():
        return None
    out = {'scores': json.loads(scores.read_text()), 'radar': json.loads(radar.read_text())}
    # Base (owner, 21/12/2026: "foco especial na base"): early buyers of the Base tokens that rose the most, crossed over
    # several tokens (scripts/radar/base_wallets.py), and the Base tokens through the same hard gate (base_tokens.py).
    bs, br = root / 'nexora_wallet_scores_base.json', root / 'nexora_token_radar_base.json'
    if bs.exists() and br.exists():
        out['base'] = {'scores': json.loads(bs.read_text()), 'radar': json.loads(br.read_text())}
    for part in [out] + ([out['base']] if 'base' in out else []):
        cap_open(part['scores'])
    return out


def cap_open(scores):
    """A holding is never worth more than the liquidity of its pool (21/12/2026). Quantity x price of tokens dropped into the
    wallets gave 178 of them a fake balance (up to US$ 391 million of $GIPSY, a pool with US$ 77 in it). No pool = worth 0."""
    market = scores.get('market') or {}
    for w in scores['wallets']:
        for p in w.get('positions') or []:
            if p.get('openUsd'):
                p['openUsd'] = round(min(p['openUsd'], (market.get(p['token']) or {}).get('liq') or 0), 2)


def num(v):
    return v if type(v) in (int, float) and math.isfinite(v) else None


def symbol(value):
    clean = re.sub(r'[^A-Za-z0-9_ .#-]', '', value or '').strip()[:20]
    return '$' + (clean or 'TOKEN').upper()


def closed_trades(w):
    """The positions that opened and closed, with everything read. The file keeps the 60 biggest of each wallet."""
    return [p for p in w.get('positions') or [] if p.get('closed') and p.get('complete') and p['buyUsd'] >= MIN_POSITION_USD]


def without_best(w):
    """What the wallet made without its best trade, in US$: one lucky hit is not a record."""
    st = w.get('stats') or {}
    if num(st.get('without_best_usd')) is not None:
        return st['without_best_usd']
    made = sorted((p.get('realizedUsd') or 0 for p in closed_trades(w)), reverse=True)
    return round(sum(made[1:]), 2)


def hold_minutes(w):
    """How long it usually stays in a token: the middle one of its closed positions, from the first buy to the last sale."""
    st = w.get('stats') or {}
    if num(st.get('hold_min')) is not None:
        return st['hold_min']
    took = [(p['lastAt'] - p['firstBuyAt']) / 60 for p in closed_trades(w) if p.get('firstBuyAt') and p.get('lastAt')]
    return round(statistics.median(took), 1) if took else None


def fits(score, closed, without, wide=False):
    """Does the record reach the bar of the map? The other rules (coordinated groups, losses) are in kept_wallets."""
    if wide:
        return (score or 0) >= WIDE_SCORE and (closed or 0) >= WIDE_CLOSED
    return (score or 0) >= MIN_SCORE and (closed or 0) >= MIN_CLOSED and (not STRICT or without is None or without > 0)


def kept_wallets(scores, wide=False):
    """The wallets of the map, best score first. wide = the bar before 25/12/2026, only to look for tokens."""
    out = []
    for w in scores['wallets']:
        if w['status'] != 'WATCHLIST' or not ADDRESS.fullmatch(w['address']):
            continue
        if any(r.startswith('SHARED_FUNDING_GROUP') for r in w.get('reasons', [])) or w.get('syncWith'):
            continue      # cabal rule: coordinated wallets never go on the main map
        st = w.get('stats') or {}
        if not fits(w.get('score'), st.get('closed'), None if wide else without_best(w), wide) or (st.get('realized_pnl_usd') or 0) <= 0:
            continue      # losing or untested wallets stay out
        out.append(w)
    out.sort(key=lambda w: -w['score'])
    return out[:MAX_WALLETS]


def last_rotation(data_dir):
    """What the last full reading of the wallets changed on the map (scripts/radar/export_watchlist.py), for the page's rotation
    board. Always an object: the board also follows the live rotation (scripts/radar/wallet_rotation.py)."""
    src = Path(data_dir) / 'nexora_wallet_rotation.json'
    d = json.loads(src.read_text()) if src.exists() else {}
    return {'at': d.get('at'), 'in': d.get('in', [])[:200], 'out': d.get('out', [])[:200], 'read': d.get('read'), 'bar': d.get('bar', 0)}


def position_weight(p, now):
    """Order of a wallet's tokens: what it holds now, then recent trades, then size."""
    open_usd = p.get('openUsd') or 0
    recent = max(0.0, 1 - (now - (p.get('lastAt') or 0)) / (30 * 86400))
    return (2 * open_usd if open_usd >= MIN_POSITION_USD else 0) + p['buyUsd'] * (0.4 + recent)


WEB = re.compile(r"https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:[/?#][^\s\"'<>`]*)?")
X_URL = re.compile(r"https://(?:www\.|mobile\.)?(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})(?:[/?#].*)?")
X_RESERVED = {'home', 'i', 'intent', 'search', 'share', 'hashtag', 'explore', 'messages', 'settings', 'login', 'signup'}


def project_web(url):
    """The project's website from its paid DEX Screener profile: https only, nothing that could break out of an attribute."""
    url = (url or '').strip()
    if len(url) > 200 or not WEB.fullmatch(url):
        return None
    host = url[8:].split('/')[0].split('?')[0].split('#')[0].lower()
    if host.endswith(('x.com', 'twitter.com', 't.me', 'telegram.me', 'dexscreener.com')):
        return None                                  # social links and DEX Screener already have their own place
    return url


def project_x(url):
    """https://x.com/<handle> from the profile's X link (a post or a community link keeps only the handle)."""
    m = X_URL.fullmatch((url or '').strip())
    if not m or m.group(1).lower() in X_RESERVED:
        return None
    return 'https://x.com/' + m.group(1)


def relevance(r, now):
    """token_radar.py's order of the radar list, on a saved row: it puts Base and Robinhood tokens on one scale."""
    conv = sum((b.get('score') or 50) / 100 for b in r.get('buyers') or [] if now - b['at'] <= 72 * 3600)
    early = 1.0 if r.get('band') == 'EARLY' else 0.7 if r.get('band') == 'ALPHA' else 0.2
    h1 = (r.get('txns') or {}).get('h1') or {}
    flow = (h1.get('buys') or 0) - (h1.get('sells') or 0)
    cats = len(set(r.get('categories') or []) & {'NEW', 'GRADUATED', 'SUPPORT', 'VOLUME'})
    return 3.0 * conv + 1.2 * len(r.get('holders') or []) + 2.0 * early + 0.6 * math.log10(1 + ((r.get('volume') or {}).get('h24') or 0)) \
        + 0.4 * cats + 0.05 * max(-20, min(20, flow))


def gate_passed(radar):
    """The radar tokens that passed the gate (token_gate.py). Everything else stays off the site."""
    return [r for r in radar['tokens'] if r['status'] == 'QUARANTINE' and r.get('gate') and r.get('gateReasons') == [] and ADDRESS.fullmatch(r['token'])]


def base_places(radar, rows, base_now):
    """Place of Base tokens on the TOP TOKENS list (owner, 21/12/2026: they go there too): how many Robinhood tokens rank
    above each one, in the whole radar (bo, the scale of the live list's `o`) and in the build's own list (br, of `rel`)."""
    now = datetime.fromisoformat(radar['observedAt']).timestamp()
    all_rel = [relevance(r, now) for r in radar['tokens']]
    clean_rel = [relevance(r, now) for r in gate_passed(radar) if (r.get('deep') or {}).get('status') == 'CLEAN']
    out = {}
    for r in rows:
        v = relevance(r, base_now)
        tie = round(0.9 - min(v, 100) / 200, 4)                # between two Robinhood places, the more relevant first
        out[r['token']] = (sum(1 for x in all_rel if x > v) - 1 + tie, sum(1 for x in clean_rel if x > v) + tie)
    return out


def volume_tags(rows_by_chain):
    """(chain, token) of the tokens with high volume when the radar ran, by the standard of the market then; the live quote
    decides again on the page."""
    sys.path.insert(0, str(Path(__file__).parent / 'radar'))
    import token_gate
    policy = json.loads((Path(__file__).resolve().parents[1] / 'risk-intelligence/policy.json').read_text())
    out = set()
    for chain, rows in rows_by_chain.items():
        need = (token_gate.market_standard(rows, policy) or {'high': token_gate.HIGH_VOLUME_24H})['high']
        out |= {(chain, r['token']) for r in rows if (num((r.get('volume') or {}).get('h24')) or 0) >= need}
    return out


def graph(v3, ring_layout, short):
    sys.path.insert(0, str(Path(__file__).parent / 'radar'))
    from token_gate import FLAGGED, KEEP                   # taken out by hand (RED FLAG) / kept in the ranking through quiet spells
    scores, radar = v3['scores'], v3['radar']
    now = datetime.fromisoformat(radar['observedAt']).timestamp()
    wallets = kept_wallets(scores)
    passed = gate_passed(radar)
    # Deep-clean tokens first (deep_dev.py): they take radar #1, #2… so the radar list and its top 5 count without gaps.
    passed.sort(key=lambda r: 0 if (r.get('deep') or {}).get('status') == 'CLEAN' and r['token'] not in FLAGGED else 1)
    for r in passed:
        r['_chain'] = 'robinhood'
    radar_rows = {'robinhood:' + r['token']: r for r in passed}
    for w in wallets:
        w['_chain'] = 'robinhood'
    base = v3.get('base')
    base_passed, cross, base_place = [], {}, {}
    if base:
        # Base: only tokens that passed the hard gate AND the deep dev check (by the dev's nonce: no wallet he funded sold)
        base_passed = [r for r in base['radar']['tokens'] if r['status'] == 'QUARANTINE' and r.get('gate') and r.get('gateReasons') == []
                       and (r.get('deep') or {}).get('status') == 'CLEAN' and ADDRESS.fullmatch(r['token'])]
        for r in base_passed:
            r['_chain'] = 'base'
            radar_rows['base:' + r['token']] = r
        base_place = base_places(radar, base_passed, datetime.fromisoformat(base['radar']['observedAt']).timestamp())
        bw = kept_wallets(base['scores'])[:MAX_BASE_WALLETS]
        for w in bw:
            w['_chain'] = 'base'
        wallets = sorted(wallets + bw, key=lambda w: -w['score'])
        # Robinhood map wallets that also bought on Base: their real Base buys link them to approved Base tokens
        cross = {a: ps for a, ps in (base['scores'].get('crossChain') or {}).items() if ADDRESS.fullmatch(a)}

    # Tokens: the radar first (relevance order), then what the kept wallets traded or hold.
    order, seen = [], set()
    for i, r in enumerate(passed):
        k = 'robinhood:' + r['token']
        if k not in seen and (r.get('buyers') or r.get('holders') or i < RADAR_TOKENS):
            order.append(k); seen.add(k)
    per_wallet = {}
    ok_pos = lambda p: ADDRESS.fullmatch(p['token']) and (p['buyUsd'] >= MIN_POSITION_USD or (p.get('openUsd') or 0) >= MIN_POSITION_USD)
    for w in wallets:
        ps = [dict(p, _k=w['_chain'] + ':' + p['token']) for p in w.get('positions', []) if ok_pos(p)]
        if w['_chain'] == 'robinhood':
            ps += [dict(p, _k='base:' + p['token']) for p in cross.get(w['address'], []) if ok_pos(p) and 'base:' + p['token'] in radar_rows]
        ps.sort(key=lambda p: -position_weight(p, now))
        per_wallet[w['address']] = ps
    for rank in range(PER_WALLET):
        for w in wallets:
            ps = per_wallet[w['address']]
            if rank < len(ps) and ps[rank]['_k'] in radar_rows and ps[rank]['_k'] not in seen:
                order.append(ps[rank]['_k']); seen.add(ps[rank]['_k'])

    for r in base_passed:                      # on TOP TOKENS even when no wallet of the map traded it
        if 'base:' + r['token'] not in seen:
            order.append('base:' + r['token']); seen.add('base:' + r['token'])

    launchpads = brand_links.load_tokens()     # token -> launchpad id (scripts/radar/launchpads.py)
    tokens, token_ids = [], {}
    high_volume = volume_tags({'robinhood': radar['tokens'], 'base': base['radar']['tokens'] if base else []})
    for i, key in enumerate(order):
        r = radar_rows[key]
        chain, tok = r['_chain'], r['token']
        tid = f't{i + 1}'
        token_ids[key] = tid
        pool, dex_id, sym = r['pool'], r.get('dex'), r['symbol']
        fdv, mcap, liq, price = num(r.get('fdv')), num(r.get('marketCap')), num(r.get('liquidity')), num(r.get('priceUsd'))
        vol = {k: num(v) for k, v in (r.get('volume') or {}).items()}
        chg = {k: num(v) for k, v in (r.get('change') or {}).items()}
        tx1 = r.get('txns', {}).get('h1') or {}
        created, band = r.get('createdAt'), r.get('band')
        cats = [c for c in r.get('categories') or [] if c != 'VOLUME'] + (['VOLUME'] if (chain, tok) in high_volume else [])
        status, reasons, dd = r['status'], list(r.get('reasons') or []), num(r.get('drawdownPct'))
        url = r.get('url')
        g = r.get('gate') or {}
        pool = pool.lower() if isinstance(pool, str) and POOL.fullmatch(pool.lower()) else None
        tokens.append(dict(
            id=tid, sym=symbol(sym), full=tok, chain=chain, pool=pool, s=0, nw=0, net=0,
            risk='UNREVIEWED', liq=liq or 0, sig='WATCHLIST', c=0, last='', cl=None, px=price or 0,
            x=500, y=280, comp=[0, 0, 0, 0, 0], status=status, v3=1,
            fdv=fdv, mcap=mcap, vol1=vol.get('h1'), vol24=vol.get('h24'), chg1=chg.get('h1'), chg24=chg.get('h24'),
            buys1=num(tx1.get('buys')), sells1=num(tx1.get('sells')), born=created, cats=cats, band=band,
            reasons=reasons, dd=dd, dexId=dex_id, rel=i + 1 if chain == 'robinhood' else None,
            # gate evidence: dev status, independent sellers 24 h, last trade, holders, burns by the dev
            gate=dict(dev=g.get('devStatus'), sl=g.get('sellers24h'), tr=g.get('traders24h'), lt=g.get('lastTradeAt'), hc=g.get('holders'),
                      bn=g.get('burns'), ck=g.get('checkedAt')),
            dex=url if url and url.startswith('https://dexscreener.com/') else f'https://dexscreener.com/{chain}/{pool or tok}',
        ))
        deep = r.get('deep') or {}
        if deep.get('status') == 'CLEAN':
            # deep dev check passed (deep_dev.py): only these may be on the radar list and its top 5. Base tokens
            # (dpb, checked by the dev's nonce) join the list with their place (bo / br); the live keeper is Robinhood only
            tokens[-1]['dp' if chain == 'robinhood' else 'dpb'] = 1
            if chain == 'base':
                tokens[-1]['bo'], tokens[-1]['br'] = (round(x, 4) for x in base_place[tok])
            tokens[-1]['gate'].update(dl=deep.get('linked'), dh=deep.get('holdPct'))
        flag = FLAGGED.get(tok)
        if flag:                               # RED FLAG by hand: rejected from the first draw, no link to its site or X
            tokens[-1]['fl'] = {'why': list(flag['why']), 'at': flag['at']}
        elif r.get('dexPaid'):
            # paid DEX Screener profile: the project's own website and X (owner, 20/12/2026)
            web, xu = project_web((r.get('info') or {}).get('web')), project_x((r.get('info') or {}).get('x'))
            if web:
                tokens[-1]['web'] = web
            if xu:
                tokens[-1]['xu'] = xu
        if chain == 'robinhood' and tok in launchpads:
            tokens[-1]['lp'] = launchpads[tok]

    ee, edges, detail = [], [], {}
    for i, w in enumerate(wallets):
        wid = f'w{i + 1}'
        st = w['stats']
        ps = per_wallet[w['address']]
        total_open = sum(p.get('openUsd') or 0 for p in ps if (p.get('openUsd') or 0) >= MIN_POSITION_USD) or 0
        on_map, evidence = [], []
        for p in ps:
            tid = token_ids.get(p['_k'])
            if not tid or len(on_map) >= EDGES_PER_WALLET:
                continue
            open_usd = p.get('openUsd') or 0
            held = open_usd >= MIN_POSITION_USD
            al = round(100 * open_usd / total_open, 1) if held and total_open else 0.0
            days = -round((now - (p.get('firstBuyAt') or p.get('lastAt') or now)) / 86400, 1)
            change = round((p['multiple'] - 1) * 100, 1) if p.get('multiple') is not None else 0
            born = tokens[int(tid[1:]) - 1].get('born')
            hl = round(max(0, ((p.get('firstBuyAt') or 0) - born) / 3600), 2) if born and p.get('firstBuyAt') else 99
            edges.append([wid, tid, al, 1.0 if held else 0.15, days, change, hl, p.get('firstBuyAt') or 0, i, 0,
                          round(position_weight(p, now), 2)])
            on_map.append(tid)
            # Compact: the transaction links live in the positions file, loaded when the wallet opens.
            ev = {'tokenId': tid, 'at': p.get('firstBuyAt'), 'usd': round(p['buyUsd'], 2) if p['buyUsd'] else None}
            if p.get('multiple') is not None:
                ev['multiple'] = round(p['multiple'], 3)
            if p['sells']:
                ev['saleUsd'] = round(p['sellUsd'] or 0, 2)
            if held:
                ev['open'] = round(open_usd, 2)
            evidence.append(ev)
        # the 17th field: 'b' = a Base trade (the explorer of its transactions is Basescan)
        detail[wid] = [[token_ids.get(p['_k'], ''), p['token'], symbol(p['sym']), p['buys'], p['sells'], p['buyUsd'], p['sellUsd'],
                        p.get('multiple'), p.get('realizedUsd'), p.get('openUsd'), p.get('firstBuyAt'), p.get('lastAt'),
                        p.get('firstTx') if TX.fullmatch(p.get('firstTx') or '') else None,
                        p.get('lastTx') if p['sells'] and TX.fullmatch(p.get('lastTx') or '') else None,
                        1 if p.get('closed') else 0, 1 if p.get('complete') else 0, 'b' if p['_k'].startswith('base:') else ''] for p in ps]
        best = max((p['multiple'] for p in ps if p.get('multiple') is not None), default=None)
        ee.append(dict(
            id=wid, a=short(w['address']), full=w['address'], s=round(w['score'], 1), c=0,
            win=round(best, 1) if best else 0, pnl=round(st.get('realized_pnl_usd') or 0), ae=0, risk='UNREVIEWED',
            early=len(on_map), age=f"{w.get('trades7d') or 0} TRADES 7D", cat='Base' if w['_chain'] == 'base' else 'Robinhood Chain', net=w['_chain'],
            status='WATCHLIST', v3=1, rank=i + 1, evidence=evidence, performanceScore=round(w['score']), pairedTrades=st.get('closed') or 0,
            closed=st.get('closed') or 0, wr=st.get('win_rate'), x2=st.get('x2') or 0, rpnl=round(st.get('realized_pnl_usd') or 0),
            openUsd=round(total_open), paid=st.get('positions_paid') or 0, delay=st.get('entry_delay_min'),
            hd=hold_minutes(w), lastAt=w.get('lastTradeAt'), t24=w.get('trades24h') or 0, t7=w.get('trades7d') or 0,
            sync=1 if w.get('syncWith') else 0, meets=1 if w.get('meetsNumericCriteria') else 0,
            src=sorted({s.split(':')[0] for s in w.get('sources', [])}), npos=w.get('positionsTotal') or len(ps),
            explorer=f"{EXPLORERS[w['_chain']]}/address/{w['address']}",
        ))
        if w['_chain'] == 'base' and w.get('earlyIn'):
            # the Base tokens that rose the most where this wallet bought early (scripts/radar/base_wallets.py)
            ee[-1]['ein'] = [symbol(x.get('sym')) for x in w['earlyIn'][:6]]
        if w['_chain'] == 'robinhood' and w['address'] in cross:
            ee[-1]['xb'] = 1          # also trades on Base

    # Token links in wallet-score order (the token view lists the first wallets first).
    used = {e[1] for e in edges}
    tokens = [t for t in tokens if t['id'] in used or t.get('dpb') or (t['rel'] or 10 ** 9) <= RADAR_TOKENS]
    buyers = {}
    for e in edges:
        buyers.setdefault(e[1], []).append(e)
    for t in tokens:
        t['nw'] = len(buyers.get(t['id'], []))
        t['last'] = ''
    # Positions: the radar order, then the most linked tokens; the first 100 sit on the ring.
    tokens.sort(key=lambda t: (t['rel'] is None, t['rel'] or 0, -t['nw']))
    for t, (x, y) in zip(tokens, ring_layout(min(100, len(tokens))), strict=False):
        t.update(x=x, y=y)
    wallet_layout(ee, ring_layout)
    same = {}
    for t in tokens:
        same.setdefault(t['sym'], []).append(t)
    for group in same.values():
        if len(group) > 1:
            # Some launchpads mint vanity addresses (many end in ...1e18): use the start when the ends collide.
            ends = [t['full'][-4:] for t in group]
            for t in group:
                tag = t['full'][-4:] if ends.count(t['full'][-4:]) == 1 else t['full'][2:6]
                t['sym'] = t['sym'] + '·' + tag.upper()
    sym = {t['id']: t['sym'] for t in tokens}
    for rows in detail.values():
        for row in rows:
            if row[0] in sym:
                row[2] = sym[row[0]]
            elif row[0]:
                row[0] = ''
    gate_cfg = dict(radar.get('gate') or {}, keep=sorted(KEEP))
    for k in ('minVolume24h', 'minVolume6h', 'std'):    # the standard follows the market and never goes to the page
        gate_cfg.pop(k, None)
    meta_out = {'gate': dict(gate_cfg, passed=len(passed), checked=len(radar['tokens']),
                             deep=sum(1 for t in tokens if t.get('dp') and not t.get('fl'))),
                'lp': brand_links.js_config(), 'scoresAt': scores['observedAt'], 'radarAt': radar['observedAt'], 'days': scores['window']['days'],
                'universe': len(scores['wallets']), 'kept': len(ee), 'rule': RULE, 'styles': STYLES,
                'rejected': sum(1 for w in scores['wallets'] if w['status'] == 'REJECTED'),
                'noData': sum(1 for w in scores['wallets'] if w['status'] == 'NO_DATA'),
                'watch': sum(1 for w in scores['wallets'] if w['status'] == 'WATCHLIST')}
    if base:
        bsc = base['scores']
        meta_out['base'] = {'at': bsc['observedAt'], 'radarAt': base['radar']['observedAt'], 'checked': len(bsc['wallets']),
                            'kept': sum(1 for w in ee if w['net'] == 'base'), 'tokens': sum(1 for t in tokens if t['chain'] == 'base'),
                            'passed': len(base_passed), 'gateChecked': len(base['radar']['tokens']),
                            'cross': sum(1 for w in ee if w.get('xb') and any(e[0] == w['id'] and e[1] in {t['id'] for t in tokens if t['chain'] == 'base'} for e in edges)),
                            'winners': len((bsc.get('universe') or {}).get('winners') or [])}
    return ee, tokens, edges, detail, meta_out


def wallet_layout(ee, ring_layout):
    """Overview places (owner, 19/12/2026): "as carteiras que ficaram sem tokens, deixa mais na lateral; as que tiverem
    mais tokens, deixa no meio".

    Wallets with tokens on the map sit on the rings of the middle, the one with the most tokens at the centre (ties by
    score). Wallets with no token that passed the filter go to arcs on the left and right edges, the best scores
    nearest the middle. Only the place changes: size, colour, labels and the table order stay as they were.
    """
    linked = sorted((w for w in ee if w['early'] > 0), key=lambda w: (-w['early'], -w['s']))
    empty = sorted((w for w in ee if w['early'] == 0), key=lambda w: -w['s'])
    rx, ry = (270, 236) if empty else (430, 236)
    for w, (x, y) in zip(linked, ring_layout(len(linked), rx, ry), strict=True):
        w.update(x=x, y=y)
    for w, (x, y) in zip(empty, side_layout(len(empty)), strict=True):
        w.update(x=x, y=y)


def side_layout(n, ry=250, spread=60):
    """n places on arcs at the left and right edges of the 1000 x 560 frame, like brackets around the middle rings.

    Inner arc and middle angles first (they get the best scores); the arcs follow the shape of the rings.
    """
    if n <= 0:
        return []
    per_side = math.ceil(n / 2)
    arcs = 1 if per_side <= 9 else 2 if per_side <= 18 else 3
    per_arc = math.ceil(per_side / arcs)
    slots = []
    for k in range(arcs):                       # k = 0 is the arc nearest the middle
        rx = 345 + 60 * k
        for j in range(per_arc):
            t = (j + (0.5 if k % 2 else 0)) / max(1, per_arc - (0 if k % 2 else 1))
            a = math.radians(-spread + 2 * spread * min(1.0, t)) if per_arc > 1 else 0.0
            slots.append((k, abs(a), rx, a))
    slots.sort(key=lambda q: (q[0], q[1]))
    out = []
    for k, _, rx, a in slots:
        for side in (-1, 1):
            if len(out) < n:
                out.append((round(500 + side * rx * math.cos(a)), round(280 + ry * math.sin(a))))
    return out


def write_detail(detail):
    """One small file per wallet (assets/wv3-<hash>/<id>.json): opening a wallet downloads only its own trades.

    The folder name changes with the content, so the year-long cache of /assets/ stays correct; old folders are removed.
    """
    out = ROOT / 'assets'
    files = {wid: json.dumps(rows, ensure_ascii=False, separators=(',', ':')).encode() for wid, rows in detail.items()}
    digest = hashlib.sha1(b''.join(wid.encode() + b'\0' + raw for wid, raw in sorted(files.items()))).hexdigest()[:8]
    folder = out / f'wv3-{digest}'
    for old in glob.glob(str(out / 'wv3-*')) + glob.glob(str(out / 'wallets-v3.*.json')):
        if Path(old) != folder:
            shutil.rmtree(old) if os.path.isdir(old) else os.remove(old)
    folder.mkdir(exist_ok=True)
    for wid, raw in files.items():
        (folder / f'{wid}.json').write_bytes(raw)
    return f'assets/wv3-{digest}/', sum(len(raw) for raw in files.values())


def write_devmaps(tokens, data_dir, enabled=True):
    """Dev wallet maps (scripts/radar/dev_map.py), one small file per token: assets/dv-<hash>/<address>.json.

    Only tokens on the radar list (deep check clean) that have a map get `dv` (the dev address) and a file; the page
    downloads the file when the map opens. Off (key mapa_dev) or without data: no folder and no button.
    The real cases (scripts/radar/dev_cases.py: tokens out of the radar, read on the chain) go in the same folder and
    come back as a list [{t, s, dv, k}] (the page shows them as REAL CASES inside the map). Returns (folder, n, cases).
    """
    out = ROOT / 'assets'
    src = Path(data_dir) / 'nexora_dev_maps.json'
    maps = json.loads(src.read_text()).get('tokens', {}) if enabled and src.exists() else {}
    bsrc = Path(data_dir) / 'nexora_dev_maps_base.json'      # Base (scripts/radar/base_live.py)
    if maps and bsrc.exists():
        maps.update(json.loads(bsrc.read_text()).get('tokens', {}))
    files, cases = {}, []
    for t in tokens:
        m = maps.get(t['full'])
        if not (t.get('dp') or t.get('dpb')) or not m or not ADDRESS.fullmatch(m.get('dev') or ''):
            continue
        t['dv'] = m['dev']
        files[t['full']] = json.dumps(m, ensure_ascii=False, separators=(',', ':')).encode()
    csrc = Path(data_dir) / 'nexora_dev_cases.json'
    if files and csrc.exists():
        for m in json.loads(csrc.read_text()).get('cases', []):
            a = m.get('token') or ''
            if not ADDRESS.fullmatch(a) or not ADDRESS.fullmatch(m.get('dev') or '') or a in files:
                continue
            files[a] = json.dumps(m, ensure_ascii=False, separators=(',', ':')).encode()
            cases.append({'t': a, 's': m.get('sym') or a[:8], 'dv': m['dev'], 'k': m.get('case') or ''})
    digest = hashlib.sha1(b''.join(a.encode() + b'\0' + raw for a, raw in sorted(files.items()))).hexdigest()[:8]
    folder = out / f'dv-{digest}'
    for old in glob.glob(str(out / 'dv-*')):
        if Path(old) != folder or not files:
            shutil.rmtree(old)
    if not files:
        return None, 0, []
    folder.mkdir(exist_ok=True)
    for a, raw in files.items():
        (folder / f'{a}.json').write_bytes(raw)
    return f'assets/dv-{digest}/', len(files) - len(cases), cases


def devmap_mandy():
    """Mandy in the dev map (Fase AF): bust images by pose and the recorded lines of scripts/dev_lines.py (key 'dv' of
    data/voice_lines.json). A line without a recording is kept (text only, timed by its length)."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    import dev_lines
    from mandy_tts import vk
    busts = {}
    for f in sorted(glob.glob(str(ROOT / 'assets/mt/b[0-9][0-9].*'))):
        m = re.fullmatch(r'b(\d\d)\.[0-9a-f]+\.(webp|avif)', Path(f).name)
        if m:
            busts.setdefault(m.group(2), {})[int(m.group(1))] = 'assets/mt/' + Path(f).name
    if len(busts.get('webp', {})) != 18:
        raise SystemExit('mapa_dev: imagens do busto da Mandy (assets/mt/bNN) não encontradas')
    B = {k: [v.get(j, '') for j in range(18)] for k, v in busts.items()}
    B.setdefault('avif', [''] * 18)
    man = json.loads((ROOT / 'data/voice_lines.json').read_text())
    L, miss = {}, 0
    for lang in dev_lines.LANGS:
        files = man.get(lang, {}).get('dv', {})
        L[lang] = {}
        for key, group in dev_lines.LINES.items():
            items = []
            for ln in group:
                f = files.get(vk(ln[lang]), '')
                if not (f and (ROOT / f).exists()):
                    f, miss = '', miss + 1
                items.append([ln[lang], f, ln['p']])
            L[lang][key] = items
    if miss:
        print(f'mapa_dev: {miss} falas da Mandy sem gravação (rode scripts/mandy_tts.py en|pt)')
    return {'B': B, 'L': L, 'U': dev_lines.UI}


def market_tokens(tokens):
    """Live quote allowlist for /api/market: radar first, then the most linked tokens."""
    ranked = sorted((t for t in tokens if t.get('pool')), key=lambda t: (t['rel'] is None, t['rel'] or 0, -t['nw']))
    return [{'chain': t['chain'], 'address': t['full'], 'pool': t['pool']} for t in ranked[:MARKET_TOKENS]]
