"""Live top 10 of the radar (owner, 21/12/2026): "Eu preciso que o site atualize em tempo real esses dados apenas do
top 10, e caso algum token saia do top 10 para a entrada de outro faça o scan no token que entrou."

Runs on GitHub Actions (.github/workflows/radar-top10.yml, every 10 minutes) against the state branch, the same way as
watch.py. The radar itself (token_radar.py) is still run by hand; this keeps its list alive between runs:

  1. Market, every step: DEX Screener quotes of the tokens of the last radar (up to CANDIDATES, relevance order, the
     order the site uses) and of every token already scanned clean. A token fails the market part of the gate when the
     rule of token_gate.market_reasons breaks now (liquidity, value from US$ 5 thousand to US$ 1 million, volume, buys in
     the last hour, activity, price collapse).
  2. Who should be in the top 10: walking the candidates in relevance order, every token that passes the market now
     and was not rejected for good. The first TOP + RESERVE of them must have a complete scan.
  3. The scan of a token that enters (or of one that comes back after a pause): the whole radar pipeline for that
     token, nothing new and nothing skipped: the hard gate of token_gate.py (market, contract on GoPlus, real sellers,
     the dev never sold), the deep dev check of deep_dev.py (wallets the dev funded around the launch never sold), the
     paid DEX Screener profile (site and X) and the dev wallet map of dev_map.py. Only CLEAN tokens are published.
  4. The tokens of the top 10 (and the RESERVE right below) are scanned again every REFRESH_S: the numbers of the
     filter (sellers, traders, last trade, holders, burns), the dev group and what it holds, a sale by the dev or by a
     side wallet (out for good) and the dev map (new buys, burns, moves of the dev).

  5. TOKENS REJEITADOS (owner, 21/12/2026): a token that was on the list (clean, shown on the site) and fails later does
     not vanish: it goes to `rejected` in top10.json with the reason. Two kinds (owner: "mercado fraco volta pro top"):
     `perm` = out for good (the dev or a wallet linked to the dev sold, honeypot, a contract problem), kept REJ_PERM_S;
     `mkt` = a weak market now (no buy in the last hour, volume, liquidity…) or a check that can change: it goes back to
     the top by itself when the market passes again, and leaves the rejected list after REJ_MKT_S. A token that was
     never clean is never shown, rejected or not. Every rejected token keeps its dev map (rebuilt after a sale, so the
     sale shows in red).

State branch files (commit_state.sh adds the folder radar/):
  radar/top10.json        public: the clean list in relevance order, the rejected list, what is being scanned, entries
                          and exits
  radar/dv/<token>.json   public: the dev map of each token of the list (the site loads it through /api/activity?dv=)
  radar/top10_work.json   not shown: what the next run needs (gate cache entries, deep members, the dev's ETH in the
                          launch window, Pons launches already looked up, rejections)

Steps (the workflow calls them in a loop until the time budget or `--done-file` says nothing is left):
  python3 scripts/radar/top10.py plan STATE   # market + what will be scanned (fast: the site shows it right away)
  python3 scripts/radar/top10.py step STATE   # one unit of work: the refresh of the top 10, or one new token

Fail closed: a check that could not finish never makes a token clean; a token whose scan failed stays out until a later
step finishes it. Observation only: nothing here is approved or a buy signal.
"""
import json
import os
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import brand_links  # noqa: E402
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import rpc  # noqa: E402
import token_gate  # noqa: E402
import token_radar  # noqa: E402
import wallets_v3  # noqa: E402

ROOT = token_gate.ROOT
CHAIN = token_gate.CHAIN
VERSION = 1
TOP = 10
RESERVE = 2                    # scanned right below the top 10, so a token that leaves is replaced at once
CANDIDATES = 400               # tokens of the last radar (relevance order) quoted on every step: all of them today
REFRESH_S = 8 * 60             # the top 10 is scanned again when its last scan is older than this
RETRY_S = 60 * 60              # a token that failed for a reason that can change is scanned again after this
DROP_S = 6 * 3600              # a clean token out of the top for this long leaves the list (a new scan brings it back)
PAID_S = 12 * 3600             # the paid DEX Screener profile is read again after this
MAX_LIST = 25
EVENTS = 30
REJ_MKT_S = 72 * 3600          # a token rejected for a weak market stays in TOKENS REJEITADOS this long
REJ_PERM_S = 14 * 86400        # a token out for good stays there this long
MAX_REJ = 30
# Reasons that never go away: the token is out for good (the same as the radar and the live veto). Owner (21/12/2026):
# the dev or a side wallet sold, honeypot, a problem in the contract.
SALE = {'DEV_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SIBLING_SOLD'}
CONTRACT = {c for c in token_gate.GOPLUS_VETO.values() if c} | {'MINTABLE_BY_OWNER', 'DEV_CONTROLS_LIQUIDITY',
                                                                'BUY_TAX_HIGH', 'SELL_TAX_HIGH', 'TRANSFER_TAX_HIGH'}
PERMANENT = SALE | CONTRACT | {'DEV_SHARED_DEPLOYER', 'DEV_CLUSTER_TOO_WIDE', 'DEEP_TOO_WIDE', 'HONEYPOT_HOLD_OPEN'}
STAGES = {'gate': 'filter', 'deep': 'deep', 'map': 'map'}


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec='seconds')


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    tmp.replace(path)


# ------------------------------------------------------------------ inputs
def base_radar():
    """The last radar run (token_radar.py): relevance order, the order the site shows."""
    radar = json.loads((ROOT / 'data/nexora_token_radar.json').read_text())
    rows = [r for r in radar['tokens'] if wallets_v3.ADDRESS.fullmatch(r.get('token') or '')]
    return radar, rows


def seed_work(rows):
    """First run: the tokens the last radar left clean, with what the repository already has (gate cache entries and
    the dev maps). The window rows of the dev map come from the map itself (the window is in the past)."""
    cache = token_gate.load_cache()
    maps = load_json(ROOT / 'data/nexora_dev_maps.json', {}).get('tokens', {})
    work = {'version': VERSION, 'tokens': {}, 'events': []}
    for i, r in enumerate(rows):
        if (r.get('deep') or {}).get('status') != 'CLEAN' or r.get('gateReasons'):
            continue
        entry = cache['tokens'].get(r['token'])
        if not entry or not entry.get('deep'):
            continue
        w = {'e': entry, 'sym': r['symbol'], 'o': i, 'st': 'CLEAN', 'why': [], 'sc': (entry.get('deep') or {}).get('checkedAt'),
             'rf': 0, 'info': r.get('info') or {}, 'g': r.get('gate') or {}}
        if r.get('dexPaid') is not None:
            w['paid'] = [int(time.time()) - PAID_S // 2, bool(r.get('dexPaid'))]
        m = maps.get(r['token'])
        if m and m.get('win') and m.get('dev'):
            w['rows'] = rows_from_map(m)
            w['map'] = m
        work['tokens'][r['token']] = w
    log('seed:', len(work['tokens']), 'clean tokens from the last radar')
    return work


def rows_from_map(m):
    """The dev's ETH transfers in the launch window, rebuilt from a dev map (each ETH event is one transfer)."""
    dev, lo, hi = m['dev'], m['win']['lo'], m['win']['hi']
    out = []
    for e in m.get('events', []):
        if e['k'] not in ('eth_in', 'launch', 'buy', 'wrap', 'buy_other', 'fund', 'eth_out'):
            continue
        eth = e.get('eth') or 0
        if not (lo <= e['b'] <= hi) or eth < deep_dev.DUST_WEI / 1e18:
            continue                                        # a launch paid with no ETH is not a transfer
        v = hex(int(round(eth * 1e18)))
        out.append([e['b'], e['a'], dev, v, e['tx']] if e['k'] == 'eth_in' else [e['b'], dev, e['a'], v, e['tx']])
    return out


def vetoed(state_dir):
    """Tokens whose dev side wallet sold, from the live watch (radar/activity.json, watch.py)."""
    act = load_json(Path(state_dir) / 'radar/activity.json', {})
    return {v['token']: v for v in act.get('veto') or [] if isinstance(v, dict) and v.get('token')}


# ------------------------------------------------------------------ market
def market_rows(tokens, base):
    """Radar-like rows (the fields token_gate reads) from the DEX Screener quote of now."""
    pairs = token_radar.dex_pairs(tokens)
    now = time.time()
    out = {}
    for tok in tokens:
        ps = pairs.get(tok)
        if not ps:
            continue
        p = token_radar.best_pair(ps)
        num = token_radar.num
        vol, txn, chg = p.get('volume') or {}, p.get('txns') or {}, p.get('priceChange') or {}
        b = base.get(tok) or {}
        created = min((q.get('pairCreatedAt') or now * 1000) for q in ps) / 1000
        cats = [c for c in (b.get('categories') or []) if c in ('CURVE', 'GRADUATED', 'SUPPORT')]
        fdv, mcap = num(p.get('fdv')), num(p.get('marketCap'))
        value = fdv or mcap
        liq = num((p.get('liquidity') or {}).get('usd')) or 0
        if now - created <= 48 * 3600:
            cats.insert(0, 'NEW')
        if value and (num(vol.get('h24')) or 0) >= 0.3 * value and liq >= 2000:
            cats.append('VOLUME')
        out[tok] = {
            'token': tok, 'symbol': (p['baseToken'].get('symbol') or b.get('symbol') or tok[:8])[:20], 'pool': p['pairAddress'].lower(),
            'dex': p.get('dexId'), 'url': p.get('url'), 'priceUsd': num(p.get('priceUsd')), 'fdv': fdv, 'marketCap': mcap,
            'liquidity': liq, 'volume': {k: num(vol.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'change': {k: num(chg.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'txns': {k: (txn.get(k) or {}) for k in ('m5', 'h1', 'h6', 'h24')}, 'createdAt': int(created),
            'categories': list(dict.fromkeys(cats)), 'band': b.get('band'), 'info': token_radar.project_links(ps),
            'drawdownPct': b.get('drawdownPct'),
        }
    return out


# ------------------------------------------------------------------ plan
def plan(rows, work, market, veto, policy, now):
    """What the list should be now, and the work left: [(kind, token, slot)], kind = 'scan' (enters) or 'refresh'."""
    order = {r['token']: i for i, r in enumerate(rows)}
    base_reasons = {r['token']: r.get('gateReasons') for r in rows}
    cands = [r['token'] for r in rows[:CANDIDATES]]
    cands += sorted((t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN' and t not in cands), key=lambda t: order.get(t, 1e9))
    cands.sort(key=lambda t: order.get(t, work['tokens'].get(t, {}).get('o', 1e9)))
    live, todo, top = [], [], []
    for tok in cands:
        w = work['tokens'].get(tok) or {}
        if tok in veto:
            continue
        m = market.get(tok)
        if not m or token_gate.market_reasons(m, policy):
            continue
        if w.get('st') == 'REJECTED':
            why = set(w.get('why') or [])
            if why & PERMANENT or now - (w.get('sc') or 0) < RETRY_S:
                continue
        elif not w and set(base_reasons.get(tok) or []) & PERMANENT:
            continue                                        # the last radar already rejected it for good
        live.append(tok)
        slot = len(top)
        if w.get('st') == 'CLEAN':
            top.append(tok)
            if now - (w.get('rf') or w.get('sc') or 0) >= REFRESH_S:
                todo.append(('refresh', tok, slot))
        elif w.get('st') == 'ERROR' and now - (w.get('sc') or 0) < 5 * 60:
            continue                                        # failed a moment ago: next step, not in a loop
        else:
            todo.append(('scan', tok, slot))
            top.append(tok)                                 # counts as taken while it is scanned (it may fail)
        if len(top) >= TOP + RESERVE:
            break
    # A token that was on the list and was rejected for a sale: its dev map is built again once, so the sale shows.
    for tok, w in work['tokens'].items():
        if w.get('was') and w.get('st') == 'REJECTED' and set(w.get('why') or []) & SALE and w.get('e', {}).get('mint') \
                and (w.get('map') or {}).get('builtAt', 0) < (w.get('rj') or 0) and (w.get('rmF') or 0) < 3:
            todo.append(('remap', tok, TOP - 1))
    # Order of the work: the refresh of the top 10 first (a few seconds each, so the tokens on show never wait for the
    # ~13 minutes of the deep check of a token that enters), the dev maps of the rejected, then the tokens entering the
    # top 10, then the reserve.
    todo.sort(key=lambda x: (x[2] >= TOP, {'refresh': 0, 'remap': 1}.get(x[0], 2), x[2]))
    return todo, live


def rej_kind(why):
    return 'perm' if set(why or []) & PERMANENT else 'mkt'


def remap_token(tok, w, head, veto):
    """The dev map of a token rejected for a sale, built again (the sale by a side wallet comes from the deep check, the
    token-flow scan or the live veto)."""
    entry = w.get('e') or {}
    v = (veto or {}).get(tok)
    if v and v.get('tx'):
        deep = entry.setdefault('deep', {})
        sold = deep.setdefault('sold', [])
        if not any((s_.get('tx') or '').split(':')[0] == v['tx'] for s_ in sold):
            sold.append({'wallet': v.get('wallet'), 'via': 'eth', 'tx': v['tx'], 'block': v.get('block') or 0, 'raw': str(v.get('raw') or 0)})
        deep['status'] = 'SOLD'
    m = dev_map.build(tok, w.get('sym'), entry, head, window_rows=w.get('rows'), launches_known=w.setdefault('ln', {}))
    if not m:
        raise RuntimeError('no map')
    w['rows'] = m.pop('_rows')
    w['map'] = m


# ------------------------------------------------------------------ one scan
def scan_token(tok, row, work, policy, now, head, cache):
    """The whole radar pipeline for one token. Returns (status, reasons)."""
    w = work['tokens'].setdefault(tok, {'o': row.get('_o', 1e9), 'sym': row['symbol']})
    w['sym'], w['info'] = row['symbol'], row.get('info') or {}
    if w.get('e'):
        cache['tokens'][tok] = w['e']
    token_gate.save_cache(cache)
    # 1. the hard gate (drawdown from the hourly candles, like the radar)
    c = token_radar.candles(row['pool'])
    if len(c) >= 6:
        recent = [x for x in c if x[0] >= now - 72 * 3600] or c
        highs = sorted(x[2] for x in recent)
        hi = highs[-2] if len(highs) >= 2 else highs[-1]
        row['drawdownPct'] = round(100 * (1 - c[-1][4] / hi), 1) if hi else None
    token_gate.gate([row], policy, now, progress=False)
    cache.clear()
    cache.update(token_gate.load_cache())
    entry = cache['tokens'].get(tok) or {}
    reasons = list(row.get('gateReasons') or [])
    w['g'] = row.get('gate') or w.get('g') or {}
    w['e'] = entry
    if reasons:
        return 'REJECTED', reasons
    # 2. the deep dev check (side wallets funded around the launch)
    d = deep_dev.check(tok, entry, head, entry.get('deep'))
    entry['deep'] = d
    w['e'] = entry
    if d['status'] == 'SOLD':
        return 'REJECTED', [deep_dev.reason(d)]
    if d['status'] == 'TOO_WIDE':
        return 'REJECTED', ['DEEP_TOO_WIDE']
    if d['status'] != 'CLEAN':
        return 'ERROR', ['DEEP_' + (d.get('why') or 'ERROR')[:80]]
    # 3. paid DEX Screener profile (site and X)
    if not w.get('paid') or now - w['paid'][0] > PAID_S:
        paid = token_radar.dex_paid(tok)
        if paid is not None:
            w['paid'] = [int(now), bool(paid)]
    # 4. the dev wallet map (the launch window is read once and kept)
    try:
        if not w.get('ln'):
            w['ln'] = {}
        m = dev_map.build(tok, row['symbol'], entry, head, window_rows=w.get('rows'), launches_known=w['ln'])
        if m:
            w['rows'] = m.pop('_rows')
            w['map'] = m
    except deep_dev.Incomplete as e:                       # the map is extra: the token stays clean without a new one
        log('  map failed', row['symbol'], str(e)[:120])
    except Exception as e:  # noqa: BLE001
        log('  map failed', row['symbol'], type(e).__name__, str(e)[:120])
    return 'CLEAN', []


# ------------------------------------------------------------------ outputs
def public_token(tok, w, m, launchpads):
    g, e = w.get('g') or {}, w.get('e') or {}
    deep = e.get('deep') or {}
    vol, chg, tx1 = m.get('volume') or {}, m.get('change') or {}, (m.get('txns') or {}).get('h1') or {}
    out = {
        'token': tok, 'sym': wallets_v3.symbol(w.get('sym') or m.get('symbol')), 'o': w.get('o'), 'pool': m.get('pool'),
        'dexId': m.get('dex'), 'url': m.get('url') if (m.get('url') or '').startswith('https://dexscreener.com/') else None,
        'px': m.get('priceUsd'), 'fdv': m.get('fdv'), 'mcap': m.get('marketCap'), 'liq': m.get('liquidity'),
        'vol1': vol.get('h1'), 'vol24': vol.get('h24'), 'chg1': chg.get('h1'), 'chg24': chg.get('h24'),
        'buys1': tx1.get('buys'), 'sells1': tx1.get('sells'), 'born': m.get('createdAt'), 'cats': m.get('categories') or [],
        'band': m.get('band'), 'mk': 1 if m.get('_ok') else 0,
        'g': {'dev': g.get('devStatus') or e.get('devStatus'), 'sl': g.get('sellers24h'), 'tr': g.get('traders24h'),
              'lt': g.get('lastTradeAt'), 'hc': g.get('holders'), 'bn': g.get('burns'), 'ck': g.get('checkedAt'),
              'dl': deep.get('linked'), 'dh': deep.get('holdPct')},
        'sc': w.get('sc'), 'rf': w.get('rf') or w.get('sc'), 'in': w.get('in'),
    }
    if tok in launchpads:
        out['lp'] = launchpads[tok]
    if (w.get('paid') or [0, False])[1]:
        web, xu = wallets_v3.project_web((w.get('info') or {}).get('web')), wallets_v3.project_x((w.get('info') or {}).get('x'))
        if web:
            out['web'] = web
        if xu:
            out['xu'] = xu
    if w.get('map') and wallets_v3.ADDRESS.fullmatch(w['map'].get('dev') or ''):
        out['dv'] = w['map']['dev']
        out['dvAt'] = w['map'].get('builtAt')
    return out


def write_outputs(state_dir, radar, rows, work, market, live, todo, now, head, scanning=None, policy=None, veto=None):
    state = Path(state_dir) / 'radar'
    launchpads = brand_links.load_tokens()
    order = {r['token']: i for i, r in enumerate(rows)}
    for tok, w in work['tokens'].items():
        if tok in order:
            w['o'] = order[tok]
    clean = sorted((t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN'), key=lambda t: work['tokens'][t].get('o', 1e9))
    for t in clean:
        if t in market:
            market[t]['_ok'] = t in live
    # A clean token away from the top for DROP_S leaves the list (it comes back through a new scan).
    keep = []
    for t in clean:
        w = work['tokens'][t]
        if t in market and (t in live or now - (w.get('rf') or w.get('sc') or 0) < DROP_S):
            keep.append(t)
    keep = keep[:MAX_LIST]
    top_now = [t for t in keep if t in live][:TOP]
    for t in keep:
        work['tokens'][t]['was'] = 1                       # shown on the site: may go to TOKENS REJEITADOS later
    # TOKENS REJEITADOS: tokens that were on the list and fail now (never one that was always rejected).
    rejected = []
    for t, w in work['tokens'].items():
        if not w.get('was') or t in top_now:
            continue
        if w.get('st') == 'REJECTED':
            why = list(w.get('why') or ['REJECTED'])
        elif w.get('st') == 'CLEAN':
            m = market.get(t)
            why = token_gate.market_reasons(m, policy) if m and policy else (['NO_QUOTE'] if not m else [])
        else:
            why = []
        if not why:
            w.pop('rj', None)
            continue
        kind = rej_kind(why)
        if not w.get('rj') or w.get('rk') != kind:
            w['rj'], w['rk'] = int(now), kind
        if now - w['rj'] > (REJ_PERM_S if kind == 'perm' else REJ_MKT_S):
            continue
        rejected.append((t, why, kind))
    rejected.sort(key=lambda x: -work['tokens'][x[0]]['rj'])
    rejected = rejected[:MAX_REJ]
    prev = load_json(state / 'top10.json', {})
    prev_top = [x['token'] for x in prev.get('list', []) if x.get('mk')][:TOP] if prev.get('list') else None
    events = list(work.get('events') or [])
    if prev_top is not None:
        for t in top_now:
            if t not in prev_top:
                w = work['tokens'][t]
                events.insert(0, {'at': int(now), 'k': 'in', 'token': t, 'sym': wallets_v3.symbol(w.get('sym')),
                                  'sc': w.get('rf') or w.get('sc')})          # its last full scan
        for t in prev_top:
            if t not in top_now:
                w = work['tokens'].get(t) or {}
                if t in (veto or {}):
                    why = ['DEV_SIDE_WALLET_SOLD']
                elif w.get('st') != 'CLEAN':
                    why = (w.get('why') or [])[:3]
                elif t in market:
                    why = token_gate.market_reasons(market[t], policy)[:3] or ['BELOW_THE_TOP']   # a better token came in
                else:
                    why = ['NO_QUOTE']
                events.insert(0, {'at': int(now), 'k': 'out', 'token': t, 'sym': wallets_v3.symbol(w.get('sym') or t[:8]),
                                  'why': why or ['OUT']})
    work['events'] = events[:EVENTS]
    for t in top_now:
        if not work['tokens'][t].get('in'):
            work['tokens'][t]['in'] = int(now)
    queue = [{'token': t, 'sym': wallets_v3.symbol((market.get(t) or {}).get('symbol') or (work['tokens'].get(t) or {}).get('sym')),
              'o': order.get(t), 'k': k} for k, t, slot in todo if k == 'scan'][:4]
    out = {
        'version': VERSION, 'chain': CHAIN, 'updatedAt': iso(now), 'at': int(now), 'head': head, 'radarAt': radar.get('observedAt'),
        'top': TOP, 'reserve': RESERVE, 'refreshS': REFRESH_S,
        'list': [public_token(t, work['tokens'][t], market[t], launchpads) for t in keep if t not in {r[0] for r in rejected}],
        'rejected': [dict(public_token(t, work['tokens'][t], market.get(t) or {}, launchpads), rk=kind, why=why[:4],
                          rj=work['tokens'][t]['rj']) for t, why, kind in rejected],
        'slow': any(m.get('slow') for m in market.values()),   # the whole market is slow: 24 h without a buy, not 1 h
        'scanning': scanning, 'queue': queue, 'events': work['events'],
        'stats': {'candidates': min(CANDIDATES, len(rows)), 'live': len(live), 'clean': len(clean),
                  'rejected': sum(1 for w in work['tokens'].values() if w.get('st') == 'REJECTED')},
        'note': 'Observation only. Not approved, not a buy signal.',
    }
    write_json(state / 'top10.json', out)
    # Dev maps of the list (one small file per token), the others are removed.
    dv = state / 'dv'
    dv.mkdir(parents=True, exist_ok=True)
    want = {t for t in keep + [r[0] for r in rejected] if work['tokens'][t].get('map')}
    for f in dv.glob('*.json'):
        if f.stem not in want:
            f.unlink()
    for t in want:
        new = work['tokens'][t]['map']
        old = load_json(dv / f'{t}.json', None)
        if old != new:
            write_json(dv / f'{t}.json', new)
    # What the next run needs. Rejected tokens keep only the verdict (no member lists).
    slim = {'version': VERSION, 'updatedAt': iso(now), 'head': head, 'events': work['events'], 'tokens': {}}
    for t, w in work['tokens'].items():
        if w.get('st') == 'CLEAN' or (w.get('e') or {}).get('deep', {}).get('status') == 'CLEAN' or w.get('was'):
            slim['tokens'][t] = w                          # the rejected that were on the list keep their dev map
        else:
            slim['tokens'][t] = {k: w[k] for k in ('sym', 'o', 'st', 'why', 'sc') if k in w}
    write_json(state / 'top10_work.json', slim)
    return out


# ------------------------------------------------------------------ main
def main(mode, state_dir, done_file=None):
    now = time.time()
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    radar, rows = base_radar()
    base = {r['token']: r for r in rows}
    work = load_json(Path(state_dir) / 'radar/top10_work.json', None)
    if not work or work.get('version') != VERSION:
        work = seed_work(rows)
    veto = vetoed(state_dir)
    for t, v in veto.items():                             # the live watch saw a side wallet sell: out for good
        w = work['tokens'].get(t)
        if w and w.get('st') != 'REJECTED':
            w.update(st='REJECTED', why=[v.get('reason') or 'DEV_SIDE_WALLET_SOLD'], sc=int(now))
            if w.get('was'):
                w['rj'], w['rk'] = int(now), 'perm'
    want = [r['token'] for r in rows[:CANDIDATES]] + [t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN' or w.get('was')]
    market = market_rows(list(dict.fromkeys(want)), base)
    token_gate.mark_slow(market.values())
    head = rpc.head(CHAIN)
    todo, live = plan(rows, work, market, veto, policy, now)
    log(f'plan: {len(market)} quoted, {len(live)} pass the market now, work {[(k, (market.get(t) or {}).get("symbol"), s) for k, t, s in todo]}')
    if mode == 'plan' or not todo:
        first = todo[0] if todo else None
        scanning = {'token': first[1], 'sym': wallets_v3.symbol(market[first[1]]['symbol']), 'k': first[0], 'at': int(now)} \
            if first and first[0] == 'scan' else None
        write_outputs(state_dir, radar, rows, work, market, live, todo, now, head, scanning, policy, veto)
        if not todo and done_file:
            Path(done_file).write_text('done\n')
        return
    # One unit of work: every refresh of the top 10 due now (quick), or else one token that enters.
    tmp = Path(tempfile.mkdtemp(prefix='nx-top10-'))
    shutil.copy(token_gate.CACHE_FILE, tmp / 'gate.json')
    token_gate.CACHE_FILE = tmp / 'gate.json'                  # never write the repository's cache from here
    cache = token_gate.load_cache()
    refresh = [x for x in todo if x[0] == 'refresh' and x[2] < TOP]
    batch = refresh if refresh else [todo[0]]
    order = {r['token']: i for i, r in enumerate(rows)}
    for kind, tok, slot in [x for x in batch if x[0] == 'remap']:
        w = work['tokens'][tok]
        t0 = time.time()
        try:
            remap_token(tok, w, head, veto)
            log(f'  remap   {w.get("sym")} dev map rebuilt after the sale ({time.time() - t0:.0f}s)')
        except Exception as e:  # noqa: BLE001   the map is extra: tried again (3 times at most)
            w['rmF'] = (w.get('rmF') or 0) + 1
            log('  remap failed', w.get('sym'), type(e).__name__, str(e)[:120])
    batch = [x for x in batch if x[0] != 'remap']
    for kind, tok, slot in batch:
        row = dict(market[tok])
        row['_o'] = order.get(tok, (work['tokens'].get(tok) or {}).get('o', 1e9))
        t0 = time.time()
        try:
            st, why = scan_token(tok, row, work, policy, time.time(), head, cache)
        except Exception as e:  # noqa: BLE001   fail closed: an unfinished scan never makes a token clean
            st, why = 'ERROR', [f'{type(e).__name__}: {str(e)[:100]}']
        w = work['tokens'][tok]
        prev_st = w.get('st')
        w['st'], w['why'] = st, why
        if st == 'CLEAN':
            w['rf'] = int(time.time())
            if kind == 'scan' or not w.get('sc'):
                w['sc'] = int(time.time())
        elif not (st == 'ERROR' and prev_st == 'CLEAN' and kind == 'refresh'):
            w['sc'] = int(time.time())
        else:
            w['st'] = 'CLEAN'                                   # a refresh that failed keeps the last complete scan
        if st == 'REJECTED' and kind == 'scan':               # an ERROR is tried again later, not shown as a rejection
            work.setdefault('events', []).insert(0, {'at': int(time.time()), 'k': 'rej', 'token': tok,
                                                     'sym': wallets_v3.symbol(row['symbol']), 'why': why[:3]})
        if st == 'REJECTED' and w.get('was'):                  # was on the site: falls to TOKENS REJEITADOS
            w['rj'], w['rk'] = int(time.time()), rej_kind(why)
            if set(why) & SALE and w.get('map'):
                try:                                           # the map shows the sale right away
                    remap_token(tok, w, head, veto)
                except Exception as e:  # noqa: BLE001
                    w['rmF'] = (w.get('rmF') or 0) + 1
                    log('  remap failed', row['symbol'], type(e).__name__, str(e)[:120])
        log(f'  {kind:<7} {row["symbol"]:<12} {st:<8} {",".join(why)[:90]} ({time.time() - t0:.0f}s)')
    shutil.rmtree(tmp, ignore_errors=True)
    now = time.time()
    market = market_rows(list(dict.fromkeys(want + [t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN'])), base)
    todo, live = plan(rows, work, market, veto, policy, now)
    nxt = next((x for x in todo if x[0] == 'scan'), None)
    scanning = {'token': nxt[1], 'sym': wallets_v3.symbol(market[nxt[1]]['symbol']), 'k': 'scan', 'at': int(now)} if nxt else None
    write_outputs(state_dir, radar, rows, work, market, live, todo, now, head, scanning, policy, veto)
    if not todo and done_file:
        Path(done_file).write_text('done\n')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    done = sys.argv[sys.argv.index('--done-file') + 1] if '--done-file' in sys.argv else None
    if done in args:
        args.remove(done)
    if len(args) != 2 or args[0] not in ('plan', 'step'):
        sys.exit('usage: top10.py plan|step STATE_DIR [--done-file FILE]')
    main(args[0], args[1], done)
