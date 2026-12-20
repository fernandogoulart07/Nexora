"""NEXORA V3 map: scored Robinhood wallets and the low-cap token radar.

Same renderer and data shape as the historical preview (research_snapshot.py): wallets in `ee`,
tokens in `te`, links in `ne`. Only the data changes. Inputs (not public, under data/):
  nexora_wallet_scores.json  scripts/radar/wallet_history.py (30 days of on-chain trades, Score V3)
  nexora_token_radar.json    scripts/radar/token_radar.py (new, curve, graduated, volume, support)
The positions of each wallet go to a small file of its own (assets/wv3-<hash>/<id>.json), loaded only
when a wallet is opened, so the page stays small.

Rules (risk-intelligence/METHODOLOGY_V3.md): nothing here is APPROVED. Wallets on the map are a
watchlist (independence cannot be verified from public logs). Tokens: only the ones that passed the hard
gate of scripts/radar/token_gate.py (liquidity, volume, a buy in the last hour, GoPlus contract checks, real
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
from datetime import datetime
from pathlib import Path

import brand_links

ROOT = Path(__file__).resolve().parent.parent
ADDRESS = re.compile(r'0x[0-9a-f]{40}')
TX = re.compile(r'0x[0-9a-f]{64}')
POOL = re.compile(r'0x(?:[0-9a-f]{40}|[0-9a-f]{64})')     # v2/v3 pair address or v4 pool id
EXPLORER = 'https://robinhoodchain.blockscout.com'

MIN_SCORE = float(os.environ.get('NEXORA_V3_MIN_SCORE', 55))  # map cut, set after looking at the distribution
MAX_WALLETS = 200  # 20/12/2026: owner asked to expand; lowest kept score went from 55 to ~62
MIN_CLOSED = 3                # closed positions in the 30 days
EDGES_PER_WALLET = 30         # the wallet galaxy shows 12, then up to 30
RADAR_TOKENS = 150            # radar tokens nobody on the map traded yet (the linked ones always enter)
PER_WALLET = 16               # each wallet brings its own top tokens, even outside the radar
MARKET_TOKENS = 120          # tokens quoted live by /api/market (DEX Screener batches of 30)
MIN_POSITION_USD = 20        # dust and airdrops stay out (project rule)
MAX_IDLE_DAYS = 10           # no trade in this many days = off the map
LEAVE_LINKED = True          # token transfers with another candidate wallet = off the map (cabal clue)


def load(data_dir):
    root = Path(data_dir)
    scores, radar = root / 'nexora_wallet_scores.json', root / 'nexora_token_radar.json'
    if not scores.exists() or not radar.exists():
        return None
    return {'scores': json.loads(scores.read_text()), 'radar': json.loads(radar.read_text())}


def num(v):
    return v if type(v) in (int, float) and math.isfinite(v) else None


def symbol(value):
    clean = re.sub(r'[^A-Za-z0-9_ .#-]', '', value or '').strip()[:20]
    return '$' + (clean or 'TOKEN').upper()


_CABAL = []


def cabal_members():
    """Every wallet of a NEXORA CABALS case, all chains (EVM addresses are the same on every chain)."""
    if not _CABAL:
        found = set()
        for f in ('nexora_cabals_robinhood.json', 'nexora_cabals_base.json', 'nexora_cabals.json'):
            path = ROOT / 'data' / f
            if path.exists():
                found |= {m['address'].lower() for g in json.loads(path.read_text())['groups'] for m in g['members']}
        _CABAL.append(found)
    return _CABAL[0]


def eligible_wallets(scores):
    """Every wallet that may be on the map, best score first (no cap). The radar looks for tokens in all of them.

    Cut of 20/12/2026 (owner: "as carteiras que não forem muito boas, com a pontuação baixa, pode tirar"): besides the
    score, 3+ closed positions and a positive realized result, a wallet leaves the map when it is in a NEXORA CABALS case,
    passed tokens to / from another candidate wallet (same owner or a group), or made no trade in MAX_IDLE_DAYS (a wallet
    that stopped trading gives no signal, METHODOLOGY_V3 section 1).
    """
    cabal = cabal_members()
    try:
        observed = datetime.fromisoformat(scores['observedAt']).timestamp()
    except (KeyError, TypeError, ValueError):
        observed = None
    out = []
    for w in scores['wallets']:
        if w['status'] != 'WATCHLIST' or (w.get('score') or 0) < MIN_SCORE or not ADDRESS.fullmatch(w['address']):
            continue
        if any(r.startswith('SHARED_FUNDING_GROUP') for r in w.get('reasons', [])) or w.get('syncWith'):
            continue      # cabal rule: coordinated wallets never go on the main map
        if w['address'] in cabal or (LEAVE_LINKED and w.get('linkWith')):
            continue      # member of a cabal case, or token transfers with another candidate wallet
        st = w.get('stats') or {}
        if (st.get('closed') or 0) < MIN_CLOSED or (st.get('realized_pnl_usd') or 0) <= 0:
            continue      # losing or untested wallets stay out
        if observed and MAX_IDLE_DAYS and (w.get('lastTradeAt') or 0) < observed - MAX_IDLE_DAYS * 86400:
            continue      # stopped trading
        out.append(w)
    out.sort(key=lambda w: -w['score'])
    return out


def passed_tokens(radar):
    """Tokens that passed the hard gate (scripts/radar/token_gate.py)."""
    return {r['token'] for r in (radar or {}).get('tokens', [])
            if r['status'] == 'QUARANTINE' and r.get('gate') and r.get('gateReasons') == [] and ADDRESS.fullmatch(r['token'])}


def gated_links(w, ok):
    return {p['token'] for p in w.get('positions', []) if p['token'] in ok
            and (p['buyUsd'] >= MIN_POSITION_USD or (p.get('openUsd') or 0) >= MIN_POSITION_USD)}


def kept_wallets(scores, radar=None):
    """The wallets of the map (and of the live watchlist), best score first.

    20/12/2026 (owner: "pegue as carteiras que estão no canto, tente colocar tokens nelas e passá-las para o meio; as que
    estiverem sem tokens continuem na lateral; fique à vontade para adicionar novas carteiras"): every eligible wallet that
    traded or holds a token that passed the gate enters, then the best-scored wallets with no such token fill the map up
    to MAX_WALLETS. Without the radar file, the best MAX_WALLETS by score.
    """
    elig = eligible_wallets(scores)
    if radar is None:
        path = ROOT / 'data/nexora_token_radar.json'
        radar = json.loads(path.read_text()) if path.exists() else None
    ok = passed_tokens(radar)
    if not ok:
        return elig[:MAX_WALLETS]
    linked = [w for w in elig if gated_links(w, ok)][:MAX_WALLETS]
    ids = {w['address'] for w in linked}
    empty = [w for w in elig if w['address'] not in ids][:MAX_WALLETS - len(linked)]
    return sorted(linked + empty, key=lambda w: -w['score'])


def position_weight(p, now):
    """Order of a wallet's tokens: what it holds now, then recent trades, then size."""
    open_usd = p.get('openUsd') or 0
    recent = max(0.0, 1 - (now - (p.get('lastAt') or 0)) / (30 * 86400))
    return (2 * open_usd if open_usd >= MIN_POSITION_USD else 0) + p['buyUsd'] * (0.4 + recent)


def graph(v3, ring_layout, short):
    scores, radar = v3['scores'], v3['radar']
    now = datetime.fromisoformat(radar['observedAt']).timestamp()
    wallets = kept_wallets(scores, radar)
    # Only the tokens that passed the gate (token_gate.py). Everything else stays off the site.
    passed = [r for r in radar['tokens'] if r['status'] == 'QUARANTINE' and r.get('gate') and r.get('gateReasons') == [] and ADDRESS.fullmatch(r['token'])]
    radar_rows = {r['token']: r for r in passed}

    # Tokens: the radar first (relevance order), then what the kept wallets traded or hold.
    order, seen = [], set()
    for i, r in enumerate(passed):
        if r['token'] not in seen and (r.get('buyers') or r.get('holders') or i < RADAR_TOKENS):
            order.append(r['token']); seen.add(r['token'])
    per_wallet = {}
    for w in wallets:
        ps = [p for p in w.get('positions', []) if ADDRESS.fullmatch(p['token'])
              and (p['buyUsd'] >= MIN_POSITION_USD or (p.get('openUsd') or 0) >= MIN_POSITION_USD)]
        ps.sort(key=lambda p: -position_weight(p, now))
        per_wallet[w['address']] = ps
    for rank in range(PER_WALLET):
        for w in wallets:
            ps = per_wallet[w['address']]
            if rank < len(ps) and ps[rank]['token'] in radar_rows and ps[rank]['token'] not in seen:
                order.append(ps[rank]['token']); seen.add(ps[rank]['token'])

    launchpads = brand_links.load_tokens()     # token -> launchpad id (scripts/radar/launchpads.py)
    tokens, token_ids = [], {}
    for i, tok in enumerate(order):
        r = radar_rows[tok]
        tid = f't{i + 1}'
        token_ids[tok] = tid
        pool, dex_id, sym = r['pool'], r.get('dex'), r['symbol']
        fdv, mcap, liq, price = num(r.get('fdv')), num(r.get('marketCap')), num(r.get('liquidity')), num(r.get('priceUsd'))
        vol = {k: num(v) for k, v in (r.get('volume') or {}).items()}
        chg = {k: num(v) for k, v in (r.get('change') or {}).items()}
        tx1 = r.get('txns', {}).get('h1') or {}
        created, cats, band = r.get('createdAt'), list(r.get('categories') or []), r.get('band')
        status, reasons, dd = r['status'], list(r.get('reasons') or []), num(r.get('drawdownPct'))
        url = r.get('url')
        g = r.get('gate') or {}
        pool = pool.lower() if isinstance(pool, str) and POOL.fullmatch(pool.lower()) else None
        tokens.append(dict(
            id=tid, sym=symbol(sym), full=tok, chain='robinhood', pool=pool, s=0, nw=0, net=0,
            risk='UNREVIEWED', liq=liq or 0, sig='WATCHLIST', c=0, last='', cl=None, px=price or 0,
            x=500, y=280, comp=[0, 0, 0, 0, 0], status=status, v3=1,
            fdv=fdv, mcap=mcap, vol1=vol.get('h1'), vol24=vol.get('h24'), chg1=chg.get('h1'), chg24=chg.get('h24'),
            buys1=num(tx1.get('buys')), sells1=num(tx1.get('sells')), born=created, cats=cats, band=band,
            reasons=reasons, dd=dd, dexId=dex_id, rel=i + 1,
            # gate evidence: dev status, independent sellers 24 h, last trade, holders, burns by the dev
            gate=dict(dev=g.get('devStatus'), sl=g.get('sellers24h'), tr=g.get('traders24h'), lt=g.get('lastTradeAt'), hc=g.get('holders'),
                      bn=g.get('burns'), ck=g.get('checkedAt')),
            dex=url if url and url.startswith('https://dexscreener.com/') else f'https://dexscreener.com/robinhood/{pool or tok}',
        ))
        if tok in launchpads:
            tokens[-1]['lp'] = launchpads[tok]

    ee, edges, detail = [], [], {}
    for i, w in enumerate(wallets):
        wid = f'w{i + 1}'
        st = w['stats']
        ps = per_wallet[w['address']]
        total_open = sum(p.get('openUsd') or 0 for p in ps if (p.get('openUsd') or 0) >= MIN_POSITION_USD) or 0
        on_map, evidence = [], []
        for p in ps:
            tid = token_ids.get(p['token'])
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
        detail[wid] = [[token_ids.get(p['token'], ''), p['token'], symbol(p['sym']), p['buys'], p['sells'], p['buyUsd'], p['sellUsd'],
                        p.get('multiple'), p.get('realizedUsd'), p.get('openUsd'), p.get('firstBuyAt'), p.get('lastAt'),
                        p.get('firstTx') if TX.fullmatch(p.get('firstTx') or '') else None,
                        p.get('lastTx') if p['sells'] and TX.fullmatch(p.get('lastTx') or '') else None,
                        1 if p.get('closed') else 0, 1 if p.get('complete') else 0] for p in ps]
        best = max((p['multiple'] for p in ps if p.get('multiple') is not None), default=None)
        ee.append(dict(
            id=wid, a=short(w['address']), full=w['address'], s=round(w['score'], 1), c=0,
            win=round(best, 1) if best else 0, pnl=round(st.get('realized_pnl_usd') or 0), ae=0, risk='UNREVIEWED',
            early=len(on_map), age=f"{w.get('trades7d') or 0} TRADES 7D", cat='Robinhood Chain', net='robinhood',
            status='WATCHLIST', v3=1, rank=i + 1, evidence=evidence, performanceScore=round(w['score']), pairedTrades=st.get('closed') or 0,
            closed=st.get('closed') or 0, wr=st.get('win_rate'), x2=st.get('x2') or 0, rpnl=round(st.get('realized_pnl_usd') or 0),
            openUsd=round(total_open), paid=st.get('positions_paid') or 0, delay=st.get('entry_delay_min'),
            lastAt=w.get('lastTradeAt'), t24=w.get('trades24h') or 0, t7=w.get('trades7d') or 0,
            sync=1 if w.get('syncWith') else 0, meets=1 if w.get('meetsNumericCriteria') else 0,
            src=sorted({s.split(':')[0] for s in w.get('sources', [])}), npos=w.get('positionsTotal') or len(ps),
            explorer=f"{EXPLORER}/address/{w['address']}",
        ))

    # Token links in wallet-score order (the token view lists the first wallets first).
    used = {e[1] for e in edges}
    tokens = [t for t in tokens if t['id'] in used or t['rel'] <= RADAR_TOKENS]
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
    gate_cfg = radar.get('gate') or {}
    meta_out = {'gate': dict(gate_cfg, passed=len(passed), checked=len(radar['tokens'])),
                'lp': brand_links.js_config(), 'scoresAt': scores['observedAt'], 'radarAt': radar['observedAt'], 'days': scores['window']['days'],
                'universe': len(scores['wallets']), 'kept': len(ee),
                'rejected': sum(1 for w in scores['wallets'] if w['status'] == 'REJECTED'),
                'noData': sum(1 for w in scores['wallets'] if w['status'] == 'NO_DATA'),
                'watch': sum(1 for w in scores['wallets'] if w['status'] == 'WATCHLIST')}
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


def market_tokens(tokens):
    """Live quote allowlist for /api/market: radar first, then the most linked tokens."""
    ranked = sorted((t for t in tokens if t.get('pool')), key=lambda t: (t['rel'] is None, t['rel'] or 0, -t['nw']))
    return [{'chain': t['chain'], 'address': t['full'], 'pool': t['pool']} for t in ranked[:MARKET_TOKENS]]
