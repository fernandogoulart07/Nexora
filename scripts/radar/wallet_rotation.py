"""Rotation of the map's wallets (24/12/2026, owner: "Wallets aprovadas entram para a analise para substituir wallets que nao sao
mais interessantes", and CLAUDE.md section 5: the list holds for 24 hours and changes at 00:00 in Brasília).

    python3 scripts/radar/wallet_rotation.py STATE     -> STATE/radar/wallets.json (the site) and wallets_work.json (this job)

Always reviewing: the scan queue reads wallets five by five (api/_scan_auto.cjs), one of the map and one from outside in turns, with
the same 30-day reading and the same score. Here, every ~45 minutes:

  1. Who is no longer interesting: a wallet of the map whose new reading fell below the cut of the map (FAILED_REVIEW), one that
     signed nothing in 7 days (IDLE), one funded by the same wallet as another of the map (SHARED_FUNDER) and, only among the last
     ones of the ranking, one with no token that passes the filter now (NO_TOKENS: its place goes only to one that has a token there).
  2. Who may enter: an approved wallet of the queue goes through one more check, its independence: not in a coordinated group, not
     buying in the same blocks as wallets already studied, not funded by the same wallet as one of the map.
  3. The turn, once a day at 00:00 in Brasília: at most 5 changes; an approved wallet takes the place of one that is no longer
     interesting, and only with a higher score. One that left cannot come back for 7 days.

A wallet here is under observation, never "approved" (METHODOLOGY_V3): what was read is public data, and what could not be read is
written as not read. Base wallets do not rotate (the queue reads the Robinhood Chain only).
"""
import json
import os
import random
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts' / 'radar'))
import rpc  # noqa: E402
import wallets_v3  # noqa: E402

CHAIN = 'robinhood'
SITE = os.environ.get('NEXORA_SITE', 'https://nexorapons.app')
STATE_URLS = ['https://robinhood.api.pocket.network', 'https://rpc.nodeflare.app/robinhood/public']   # public nodes that keep old state
MAX_DAY = 5                     # changes in one turn
BACK_S = 7 * 86400              # a wallet that left waits this long before it can enter again
IDLE_S = 7 * 86400              # nothing signed for this long
IDLE_EVERY_S = 6 * 3600         # how often the activity of the map is read again
CHECK_S = 3 * 86400             # an independence check counts for this long
SYNC_TOKENS, SYNC_S = 3, 1      # entries in the same second in 3 or more tokens = synchronized (as in wallet_history.py)
SERVICE_TXS = 1000              # a funder with this many transactions is a service (bridge, exchange), not a person
BRT = 3 * 3600                  # Brasília is UTC-3 all year
BUDGET_S = float(os.environ.get('NEXORA_ROTATION_S', 240))
WHY = ('FAILED_REVIEW', 'SHARED_FUNDER', 'IDLE', 'NO_TOKENS')      # in this order, who leaves first


def log(*a):
    print(time.strftime('%H:%M:%S'), 'rotation:', *a, flush=True)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def get(path):
    req = urllib.request.Request(SITE + path, headers={'User-Agent': 'nexora-research/0.1', 'Accept': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=20))


# ---------------------------------------------------------------- old state: activity and first funder
class Unread(RuntimeError):
    pass


END = [float('inf')]                # the run's deadline: these nodes can hold a request for minutes on a busy cloud address


def old_state(calls, tries=8):
    """Results of eth_* calls that need old state, in order. These nodes limit the pace: small batches, waits between tries."""
    out = []
    for i in range(0, len(calls), 20):
        part = [{'jsonrpc': '2.0', 'id': k, 'method': m, 'params': p} for k, (m, p) in enumerate(calls[i:i + 20])]
        for t in range(tries):
            try:
                req = urllib.request.Request(STATE_URLS[t % len(STATE_URLS)], data=json.dumps(part).encode(), headers=rpc.UA)
                got = json.load(urllib.request.urlopen(req, timeout=20))
                by = {r.get('id'): r.get('result') for r in got} if isinstance(got, list) else {}
                if any(by.get(k) is None for k in range(len(part))):
                    raise Unread('hole in the answer')
                out += [by[k] for k in range(len(part))]
                break
            except Exception as e:  # noqa: BLE001  (429, timeouts, holes: all the same here)
                wait = 1.5 * (t + 1) + random.random()
                if t == tries - 1 or time.time() + wait > END[0]:
                    raise Unread(str(e)[:80]) from None
                time.sleep(wait)
    return out


def first_funder(address, head, search):
    """Who sent the first ETH: {'f': address, 'svc': bool} or {'f': None, 'why': …}. A wallet once touched (balance or nonce) stays touched.
    `search` keeps how far each wallet got, so a run that is cut goes on from there in the next one."""
    lo, hi = search.get(address) or (0, head)      # not touched at lo, touched at hi
    while hi - lo > 1:
        cuts = sorted({lo + (hi - lo) * i // 8 for i in range(1, 8)} - {lo, hi})
        got = old_state([c for b in cuts for c in (('eth_getTransactionCount', [address, hex(b)]), ('eth_getBalance', [address, hex(b)]))])
        touched = [int(got[2 * k], 16) > 0 or int(got[2 * k + 1], 16) > 0 for k in range(len(cuts))]
        if touched != sorted(touched):
            return {'f': None, 'why': 'STATE_UNCLEAR'}
        n = touched.index(True) if True in touched else len(cuts)
        lo, hi = (cuts[n - 1] if n else lo), (cuts[n] if n < len(cuts) else hi)
        search[address] = (lo, hi)
    block = rpc.call(CHAIN, 'eth_getBlockByNumber', [hex(hi), True])
    tx = next((t for t in block['transactions'] if (t.get('to') or '').lower() == address and int(t['value'], 16) > 0), None)
    if not tx:
        return {'f': None, 'why': 'VIA_CONTRACT', 'at': int(block['timestamp'], 16)}      # a bridge or a contract delivered it
    f = tx['from'].lower()
    nonce, code = rpc.batch(CHAIN, [('eth_getTransactionCount', [f, 'latest']), ('eth_getCode', [f, 'latest'])])
    svc = int(nonce or '0x0', 16) >= SERVICE_TXS or len(code or '0x') > 2 and not (code or '').startswith('0xef0100')
    return {'f': f, 'svc': svc, 'at': int(block['timestamp'], 16), 'tx': tx['hash']}


# ---------------------------------------------------------------- the rules (pure: tested in test_rotation.py)
def turn_day(now):
    """The day in Brasília: the list changes when it changes."""
    return time.strftime('%Y-%m-%d', time.gmtime(now - BRT))


def next_turn(now):
    return int((now - BRT) // 86400 + 1) * 86400 + BRT


def synchronized(entries, others):
    """Wallets that bought 3 or more tokens in the same second as this one. entries = {token: first buy}, others = {address: the same}."""
    return sorted(a for a, e in others.items() if sum(1 for t, at in entries.items() if at and e.get(t) and abs(e[t] - at) <= SYNC_S) >= SYNC_TOKENS)


def weak_list(current, reviews, idle, funders, live_tokens):
    """[{a, s, why}] from the first to leave to the last. current = {address: {'s', 'tokens', 'rank'}}."""
    out, by_funder = [], {}
    for a in current:
        f = funders.get(a) or {}
        if f.get('f') and not f.get('svc'):
            by_funder.setdefault(f['f'], []).append(a)
    shared = set()
    for ws in by_funder.values():
        if len(ws) > 1:                                  # the best of the group stays: the others are the same person or a copy
            shared.update(sorted(ws, key=lambda a: -current[a]['s'])[1:])
    last = sorted(current, key=lambda a: current[a]['s'])[:max(10, len(current) // 3)]
    for a, w in current.items():
        r = reviews.get(a)
        if r and not r['ok']:
            out.append({'a': a, 's': r['s'], 'was': w['s'], 'why': 'FAILED_REVIEW', 'r': r['r'][:3]})
        elif a in shared:
            out.append({'a': a, 's': w['s'], 'why': 'SHARED_FUNDER'})
        elif idle.get(a) == 0:
            out.append({'a': a, 's': w['s'], 'why': 'IDLE'})
        elif a in last and not set(w['tokens']) & live_tokens:
            out.append({'a': a, 's': w['s'], 'why': 'NO_TOKENS'})
    out.sort(key=lambda x: (WHY.index(x['why']), x['s'] or 0))
    return out


def reaches(r):
    """Does a reading of the queue reach the bar of the map? The queue answered with the bar of its day, and the bar can go up
    (25/12/2026): the reading is measured again here, with its result without the best trade when it was kept (or from its positions)."""
    without = r.get('xb')
    if without is None and r.get('ps'):
        made = sorted(((p[5] or 0) - (p[4] or 0) for p in r['ps'] if p[6] is not None), reverse=True)
        without = sum(made[1:])
    return bool(r.get('ok', 1)) and wallets_v3.fits(r.get('s'), r.get('n'), without)


def turn(ready, weak, limit=MAX_DAY):
    """The changes of one turn: the best approved wallet takes the first weak place where its score is higher. The place of a wallet
    without a token that passes the filter goes only to one that has a token there (`live`): else the map would gain nothing."""
    left, out = list(weak), []
    for c in sorted(ready, key=lambda c: -c['s']):
        if len(out) >= limit:
            break
        k = next((i for i, w in enumerate(left) if c['s'] > (w['s'] or 0) and (w['why'] != 'NO_TOKENS' or c.get('live'))), None)
        if k is not None:
            out.append((c, left.pop(k)))
    return out


# ---------------------------------------------------------------- inputs
def feed(work):
    """What the queue read: {'cand': [...], 'rev': [...]}. Before the endpoint exists on the site, the results of the queue's list."""
    try:
        d = get('/api/scan?wallets=1')
    except Exception as e:  # noqa: BLE001
        log('queue unread', str(e)[:80])
        return {'cand': [], 'rev': []}
    if 'cand' in d:
        return d
    seen, cand = work.setdefault('jobs', {}), []
    for j in d.get('recent', []):
        if j.get('kind') != 'wallet' or j.get('status') != 'done' or j['id'] in seen:
            continue
        try:
            x = get('/api/scan?id=' + j['id'])['job']
        except Exception:  # noqa: BLE001
            continue
        r = x.get('result') or {}
        st = r.get('stats') or {}
        seen[j['id']] = {'a': x['address'], 'ok': 1, 's': r['score'], 'st': r['status'], 'r': [], 'n': st['closed'], 'w': st['wins'], 'x2': st['x2'],
                         'pnl': round(st['realizedPnlUsd']), 'open': round(st['openValueUsd']), 'last': st['lastTradeAt'], 't24': st['trades24h'], 't7': st['trades7d'],
                         'paid': st['positionsPaid'], 'np': st['tokens'], 'at': x['doneAt'] // 1000,
                         'ps': [[p['token'], p['sym'], p['buys'], p['sells'], p['buyUsd'], p['sellUsd'], p['multiple'], p['openUsd'], None, p['lastAt'],
                                 1 if p['closed'] else 0] for p in r.get('positions', [])]} if r.get('candidate') else 0
    while len(seen) > 200:
        seen.pop(next(iter(seen)))
    cand = [x for x in seen.values() if x and time.time() - x['at'] < 14 * 86400]
    return {'cand': cand, 'rev': []}


def coordinated():
    """Addresses of the groups already found (never on the main list: rule of the project)."""
    out = set()
    for g in (load(ROOT / 'data/research/cubs-2026-12-18.json', {}) or {}).get('groups', []):
        out.update(m.lower() for m in g.get('members', []))
    for name in ('nexora_cabals.json', 'nexora_cabals_robinhood.json'):
        for g in (load(ROOT / 'data' / name, {}) or {}).get('cabals', []):
            for m in g.get('wallets', []) or g.get('members', []):
                out.add((m if isinstance(m, str) else m.get('address', '')).lower())
    return out


def main(state_dir):
    t0, now = time.time(), int(time.time())
    END[0] = t0 + BUDGET_S
    radar = Path(state_dir) / 'radar'
    scores = load(ROOT / 'data/nexora_wallet_scores.json')
    prev, work = load(radar / 'wallets.json', {}) or {}, load(radar / 'wallets_work.json', {}) or {}
    kept = wallets_v3.kept_wallets(scores)
    entries = {w['address']: {p['token']: p.get('firstBuyAt') for p in w.get('positions', [])} for w in scores['wallets']}
    current = {w['address']: {'s': w['score'], 'tokens': [p['token'] for p in w.get('positions', [])]} for w in kept}
    # the changes since the last build of the map; a new build starts from its own list
    swaps = [x for x in prev.get('swaps', []) if prev.get('scoresAt') == scores['observedAt'] and prev.get('rule', 1) == wallets_v3.RULE]
    for x in swaps:
        current.pop(x['out']['a'], None)
        current[x['in']['a']] = {'s': x['in']['s'], 'tokens': [p[0] for p in x['in'].get('ps', [])]}
        entries[x['in']['a']] = {p[0]: p[8] for p in x['in'].get('ps', [])}
    gone = {a: t for a, t in (work.get('gone') or {}).items() if now - t < BACK_S}
    funders, checks, search = work.setdefault('funders', {}), work.setdefault('checks', {}), work.setdefault('search', {})

    q = feed(work)
    scored_at = time.mktime(time.strptime(scores['observedAt'][:19], '%Y-%m-%dT%H:%M:%S')) - time.timezone
    reviews = {r['a']: {**r, 'ok': 1 if reaches(r) else 0} for r in q['rev'] if r['a'] in current and r['at'] > scored_at}
    for a, r in reviews.items():
        current[a]['s'] = r['s'] if r['ok'] else current[a]['s']

    # activity of the map in the last 7 days (transactions signed)
    if now - (work.get('idleAt') or 0) > IDLE_EVERY_S or set(current) - set(work.get('sent') or {}):
        try:
            head = rpc.head(CHAIN)
            ws = sorted(current)
            old = old_state([('eth_getTransactionCount', [a, hex(head - int(IDLE_S / rpc.BLOCK_S[CHAIN]))]) for a in ws])
            new = rpc.batch(CHAIN, [('eth_getTransactionCount', [a, 'latest']) for a in ws])
            work['sent'] = {a: int(n, 16) - int(o, 16) for a, o, n in zip(ws, old, new, strict=True) if n is not None}
            work['idleAt'] = now
        except Exception as e:  # noqa: BLE001
            log('activity unread', str(e)[:80])

    # tokens that pass the filter now: the last radar and the live list
    live = {t['token'].lower() for t in (load(ROOT / 'data/nexora_token_radar.json', {}) or {}).get('tokens', []) if t.get('gate') and not t.get('gateReasons')}
    live |= {t['token'] for t in (load(radar / 'top10.json', {}) or {}).get('list', [])}

    # the approved ones: independence, best score first
    cabal, line, refused = coordinated(), [], []
    for c in sorted((c for c in q['cand'] if c['a'] not in current and c['a'] not in gone and reaches(c)), key=lambda c: -c['s']):
        a = c['a']
        k = checks.get(a)
        if not k or now - k['at'] > CHECK_S or k.get('wait'):
            k = {'at': now}
            mine = {p[0]: p[8] for p in c.get('ps', [])}
            pals = synchronized(mine, {x: e for x, e in entries.items() if x != a})
            if a in cabal:
                k['why'] = 'COORDINATED_GROUP'
            elif pals:
                k['why'], k['with'] = 'SYNCHRONIZED_ENTRIES', pals[:5]
            elif a not in funders and time.time() - t0 < BUDGET_S:
                try:
                    funders[a] = first_funder(a, rpc.head(CHAIN), search)
                except Exception as e:  # noqa: BLE001
                    log('funder unread', a, str(e)[:80])
            if not k.get('why') and a not in funders:
                k['wait'] = 1
            checks[a] = k
        f = funders.get(a) or {}
        twin = next((x for x in current if f.get('f') and not f.get('svc') and (funders.get(x) or {}).get('f') == f['f']), None)
        why = k.get('why') or ('SHARED_FUNDER' if twin else None)
        if why:
            refused.append({'a': a, 's': c['s'], 'why': why})
        else:
            line.append({**c, 'live': 1 if live & {p[0] for p in c.get('ps', [])} else 0, 'st': 'checking' if k.get('wait') else 'ready', 'fund': 'read' if f.get('f') else 'unread'})
    # the funders of the map's own wallets, a few per run, for the comparison above
    left = [a for a in sorted(current, key=lambda a: -current[a]['s']) if a not in funders]
    for a in left:
        if time.time() - t0 > BUDGET_S:
            break
        try:
            funders[a] = first_funder(a, rpc.head(CHAIN), search)
        except Exception as e:  # noqa: BLE001
            log('funder unread', a, str(e)[:80])

    weak = weak_list(current, reviews, work.get('sent') or {}, funders, live)
    ready = [c for c in line if c['st'] == 'ready']
    day, done = turn_day(now), work.get('turnDay')
    if done != day and (done or ready):                       # the first turn ever waits for somebody to enter
        for c, w in turn(ready, weak):
            swaps.append({'at': now, 'in': {k: c.get(k) for k in ('a', 's', 'n', 'w', 'x2', 'pnl', 'open', 'last', 't24', 't7', 'paid', 'np', 'delay', 'hd', 'ps', 'fund')},
                          'out': {k: w[k] for k in ('a', 's', 'was', 'why', 'r') if k in w}})
            gone[w['a']] = now
            line = [x for x in line if x['a'] != c['a']]
            weak = [x for x in weak if x['a'] != w['a']]
            log('in', c['a'], c['s'], 'out', w['a'], w['s'], w['why'])
        work['turnDay'] = day
    work['gone'] = gone
    for a in list(search):
        if a in funders:
            search.pop(a)
    slim = ('a', 's', 'n', 'w', 'pnl', 'at', 'st', 'live')
    out = {'version': 1, 'at': int(time.time()), 'scoresAt': scores['observedAt'], 'rule': wallets_v3.RULE, 'nextTurn': next_turn(now), 'perDay': MAX_DAY,
           'map': len(current), 'read': len(reviews), 'funders': sum(1 for a in current if a in funders), 'swaps': swaps[-40:],
           'now': [{k: r.get(k) for k in ('a', 's', 'n', 'w', 'x2', 'pnl', 'open', 'last', 't24', 't7', 'np', 'hd', 'at')} for r in reviews.values() if r['ok']],
           'line': [{k: c[k] for k in slim if k in c} for c in line[:20]], 'refused': refused[:20], 'weak': weak[:30]}
    radar.mkdir(parents=True, exist_ok=True)
    (radar / 'wallets.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    (radar / 'wallets_work.json').write_text(json.dumps(work, separators=(',', ':')) + '\n')
    log(f"map {len(current)}, read again {len(reviews)}, in line {len(line)} ({len(ready)} ready), refused {len(refused)}, weak {len(weak)}, "
        f"changes {len(swaps)}, funders {out['funders']}, {time.time() - t0:.0f}s")


if __name__ == '__main__':
    main(sys.argv[1])
