"""BASE AO VIVO: the Base part of the TOP TOKENS kept up to date by the server (owner, 23/12/2026: "deixe a analise da base
rodando sozinha pois o volume esta alto, as do top 10 devem ter dev wallet sendo analisadas, as que forem ruins caem para
rejeitadas direto […] dando lugar a outras, tokens do top 10 terao sempre analise periodica da wallet do dev").

One call = one short turn (.github/workflows/radar-base.yml calls it again and again), of one of two kinds:
  * the list: its tokens are read again (the one read longest ago first), starting from the dev (base_tokens.dev_first: dev, side wallets and
    pool, contract, traders and price), and the CARTEIRA DO DEV map is built again when the dev or his group moved;
  * the search, every FULL_S: what the active Base wallets bought (base_active.py) goes through the same analysis, so new
    tokens enter. On the GitHub runner this does not fit in one turn (23/12/2026: a whole round was cut at 25 min and lost
    everything): each turn stops after TURN_S, keeps what it read, and the next search goes on from there.
A token of the list that fails goes to TOKENS REJEITADOS at once: for good when it is the
dev, his side wallets, the pool or the contract; `mkt` when only the market failed (it comes back when it passes again);
`obs` = under observation, only after a day without a single buy (owner, 24/12/2026), up to 48 h, then it is dropped. A
source that did not answer is not a defect: the last full reading stays, and after STALE_S without one the page hides it.

  NEXORA_CACHE=PASTA python3 scripts/radar/base_live.py STATE_DIR OUT_DIR
Reads STATE_DIR/radar/base_work.json and activity.json (vetoes of watch.py). Writes in OUT_DIR (copied to the state branch):
  base.json (public, /api/activity `base`), base_work.json (what the next round needs, and the wallets watch.py watches)
  and dvb/<token>.json (public: the dev maps, /api/activity?dv=).
"""
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import base_map  # noqa: E402  (first: it sets the Base constants of the shared engines)
import base_active  # noqa: E402
import project_check  # noqa: E402
import top10  # noqa: E402

bt, bw, wallets_v3 = base_map.bt, base_map.bw, base_map.bt.wallets_v3
FULL_S = 25 * 60
ACTIVE_S = 45 * 60
LIST_S = 5 * 60                 # a list read less than this ago leaves the turn to the search
TURN_S = 8 * 60                 # no new token (or map) is started after this
STALE_S = 2 * 3600
MAX_LIST, MAX_REJ, EVENTS = 25, 20, 20
UNREAD = top10.UNREAD | {'DEEP_CHECK_ERROR', 'GOPLUS_NO_DATA', 'DEV_UNKNOWN', bt.NOT_READ}      # for a token that was already read whole once
PERMANENT = top10.PERMANENT | {'DEEP_CHECK_TOO_WIDE'}
GATE = bw.CACHE / 'gate.json'
ROW = ('token', 'symbol', 'pool', 'dex', 'url', 'priceUsd', 'fdv', 'marketCap', 'liquidity', 'volume', 'change', 'txns', 'createdAt',
       'categories', 'band', 'info', 'dexPaid', 'vl')
log = bt.deep_dev.log


def kind(why):
    return 'perm' if set(why) & PERMANENT else top10.rej_kind(why)


def event(work, k, tok, w, now, why=()):
    work['events'].insert(0, {'at': int(now), 'k': k, 'token': tok, 'sym': w['row']['symbol'], 'why': list(why)[:4], 'sc': w.get('ok')})
    del work['events'][EVENTS:]


def reject(work, tok, w, why, now):
    if w['st'] == 'CLEAN':
        w['rj'] = int(now)
        event(work, 'out', tok, w, now, why)
    if w['st'] == 'CLEAN' or kind(w['why']) != 'perm':       # out for good never becomes a weak market again
        w['why'] = sorted(why, key=lambda c: (c not in PERMANENT, c))
    w['st'] = 'REJECTED'


def absorb(work, rows, entries, places, now):
    """The result of a reading goes into the list. Pure (tested in test_base.py)."""
    for r in rows:
        tok, why, w = r['token'], r['gateReasons'], work['tokens'].get(r['token'])
        if w and w['st'] == 'REJECTED' and kind(w['why']) == 'perm':
            continue
        if why and not w:
            continue                                        # never approved: it never shows on the site
        if not w:
            w = work['tokens'][tok] = {'st': 'NEW', 'why': []}
        if why and set(why) <= UNREAD:
            w['un'] = why                                   # not read this time: the last full reading stays
            continue
        w.pop('un', None)
        w['row'] = {k: r[k] for k in ROW if r.get(k) is not None}
        w['e'] = entries.get(tok) or w.get('e') or {}
        if why:
            reject(work, tok, w, why, now)
            continue
        if w['st'] != 'CLEAN':
            w['in'] = int(now)
            event(work, 'in', tok, w, now)
        w.update(st='CLEAN', why=[], ok=int(now), g=r.get('gate') or {}, o=places.get(tok))
        w.pop('rj', None)


def veto(work, vetoes, now):
    """Sales and liquidity taken out that watch.py saw between two readings."""
    for v in vetoes:
        w = work['tokens'].get(v.get('token'))
        if not w or (w['st'] == 'REJECTED' and kind(w['why']) == 'perm'):
            continue
        why = v.get('reason') or 'DEV_SIDE_WALLET_SOLD'
        if why != 'DEV_REMOVED_LIQUIDITY' and v.get('tx'):
            deep = w['e'].setdefault('deep', {})
            deep['status'] = 'SOLD'
            deep.setdefault('sold', []).append({'wallet': v['wallet'], 'via': 'eth', 'tx': v['tx'], 'block': v.get('block') or 0, 'raw': str(v.get('raw') or 0)})
        reject(work, v['token'], w, [why], now)
        w.pop('pulse', None)


def check_projects(work, now):
    """The X and the website of every token, once a day (project_check.py): a project that vanished is out for good."""
    items = {t: (w, w['row'].get('info')) for t, w in work['tokens'].items() if w.get('row') and kind(w['why']) != 'perm'}
    for tok, why in project_check.run(items, now, log=log).items():
        reject(work, tok, work['tokens'][tok], why, now)


def prune(work, now):
    for tok, w in list(work['tokens'].items()):
        if w['st'] == 'REJECTED' and now - w['rj'] > {'perm': top10.REJ_PERM_S, 'obs': top10.OBS_S}.get(kind(w['why']), top10.REJ_MKT_S):
            del work['tokens'][tok]
    out = sorted((t for t, w in work['tokens'].items() if w['st'] == 'REJECTED'), key=lambda t: -work['tokens'][t]['rj'])
    for tok in out[MAX_REJ:]:
        del work['tokens'][tok]


def update_maps(work, head):
    def one(item):
        tok, w = item
        if not (w.get('e') or {}).get('mint') or time.time() > bt_start + TURN_S + 120:
            return
        try:
            p = base_map.pulse(tok, w['e'])
            if w.get('map') and p == w.get('pulse'):
                w['mc'] = int(time.time())                  # looked again, nothing moved
                return
            if w.get('map') and w['map']['win']['lo'] < bt.clock()['oldest']:
                w['pulse'] = p                              # the node no longer keeps the launch: a new map would lose it
                return                                      # (the sale check of the dev goes on in dev_first)
            m = base_map.build(tok, w['row']['symbol'], w['e'], head, rows=w.get('rows'))
            if not m:
                return
            w['rows'], w['map'], w['pulse'], w['mc'] = m.pop('_rows'), m, p, int(time.time())
            log(f"  devmap {w['row']['symbol']:<12} {len(m['events'])} moves side {len(m['side'])} sold {m['sold']}+{m['sideSold']} ({m['secs']}s)")
            if w['st'] == 'CLEAN' and (m['sold'] or m['sideSold']):
                # the map reads every move of the dev: a sale in it always takes the token out
                reject(work, tok, w, ['DEV_SOLD' if m['sold'] else 'DEV_SIDE_WALLET_SOLD'], time.time())
        except Exception as e:  # noqa: BLE001   the old map stays; tried again next round
            log(f"  devmap {w['row']['symbol']:<12} not read: {type(e).__name__} {str(e)[:120]}")
    bt.each(one, list(work['tokens'].items()))


def public(tok, w):
    x = dict(w, rf=w.get('ok'), sc=w.get('ok'), paid=[0, bool(w['row'].get('dexPaid'))], info=w['row'].get('info') or {})
    out = top10.public_token(tok, x, dict(w['row'], _ok=w['st'] == 'CLEAN', on=1), {})
    out['mc'] = w.get('mc')
    return out


def write(work, out_dir, now, head):
    out = Path(out_dir)
    if (out / 'dvb').exists():
        shutil.rmtree(out / 'dvb')
    (out / 'dvb').mkdir(parents=True)
    ts = work['tokens']
    clean = sorted((t for t, w in ts.items() if w['st'] == 'CLEAN' and not project_check.suspect(w)),
                   key=lambda t: (bt.token_gate.thin(ts[t]['row'], ts[t].get('g')), ts[t].get('o') if ts[t].get('o') is not None else 1e9))[:MAX_LIST]
    rej = sorted((t for t, w in ts.items() if w['st'] == 'REJECTED'), key=lambda t: -ts[t]['rj'])
    top10.write_json(out / 'base.json', {
        'version': 1, 'chain': 'base', 'at': int(now), 'updatedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'slow': True, 'fullAt': work.get('full'), 'read': work.get('read'),
        'std': bt.token_gate.use_standard(),                # volume asked today (servers only)
        'list': [public(t, ts[t]) for t in clean], 'rejected': [dict(public(t, ts[t]), rk=kind(ts[t]['why']), why=ts[t]['why'][:4], rj=ts[t]['rj'],
                                                           **({'ob': ts[t]['rj']} if kind(ts[t]['why']) == 'obs' else {})) for t in rej],
        'events': work['events'], 'note': 'Observation only. Not approved, not a buy signal.'})
    for t, w in ts.items():
        if w.get('map'):
            top10.write_json(out / 'dvb' / f'{t}.json', w['map'])
    work['watch'] = [{'token': t, 'symbol': w['row']['symbol'], 'members': sorted(w['e']['deep']['members']), 'from': w['e']['deep'].get('checkedTo') or head,
                      'mintTx': w['e']['mint']['tx'], 'pool': w['row']['pool']} for t, w in ts.items()
                     if kind(w['why']) != 'perm' and (w['e'].get('deep') or {}).get('status') == 'CLEAN' and w['e'].get('mint')]
    top10.write_json(out / 'base_work.json', work)


def main(state_dir, out_dir):
    state, now, deadline = Path(state_dir) / 'radar', time.time(), bt_start + TURN_S
    work = top10.load_json(state / 'base_work.json', None) or {'version': 1, 'tokens': {}, 'events': []}
    if GATE.exists():                                      # what the last rounds already read (GitHub cache)
        shutil.copy(GATE, bt.token_gate.CACHE_FILE)
    cache = bt.token_gate.load_cache()
    if not work['tokens']:                                  # first time: the tokens of the last build are already on the site
        last = json.loads(bt.OUT.read_text())
        absorb(work, [r for r in last['tokens'] if not r['gateReasons'] and (r.get('deep') or {}).get('status') == 'CLEAN'],
               cache['tokens'], {}, datetime.fromisoformat(last['observedAt']).timestamp())
        work['events'] = []
    for tok, w in work['tokens'].items():
        if w.get('e'):
            cache['tokens'][tok] = w['e']
    bt.token_gate.save_cache(cache)
    veto(work, (top10.load_json(state / 'activity.json', None) or {}).get('veto') or [], now)
    bt.token_gate.use_standard(work.get('std'))            # the last search measured the market; the list turns use it
    mine = sorted((t for t, w in work['tokens'].items() if kind(w['why']) != 'perm'), key=lambda t: work['tokens'][t].get('try') or 0)
    search = not mine or (now - (work.get('listAt') or 0) < LIST_S and now - (work.get('full') or 0) >= FULL_S)
    rows = []
    if not search:
        bt.main(only=mine, deadline=deadline)
        rows = json.loads(bt.OUT.read_text())['tokens']
        for r in rows:
            if bt.NOT_READ not in r['gateReasons']:
                work['tokens'][r['token']]['try'] = int(time.time())
        work['listAt'] = int(time.time())
    elif now - (bw.load('active.json') or {'at': 0})['at'] < ACTIVE_S or base_active.main(deadline):
        since = work.setdefault('since', int(now))          # when this search began
        bt.main(skip=set(mine), since=since, deadline=deadline)
        rows = json.loads(bt.OUT.read_text())['tokens']
        left = sum(bt.NOT_READ in r['gateReasons'] for r in rows)
        log('search:', len(rows), 'tokens,', left, 'left for the next turn')
        if not left:
            work['full'], work['read'] = int(time.time()), len(rows)
            work.pop('since')
    work['std'] = bt.token_gate.use_standard()
    now = time.time()
    radar = json.loads((bt.ROOT / 'data/nexora_token_radar.json').read_text())
    places = {t: round(p[0], 4) for t, p in wallets_v3.base_places(radar, [r for r in rows if not r['gateReasons']], now).items()}
    absorb(work, rows, bt.token_gate.load_cache()['tokens'], places, now)
    check_projects(work, now)                              # before the list is written: a new token too
    prune(work, now)
    head = bt.clock()['head']
    bw.CACHE.mkdir(parents=True, exist_ok=True)
    shutil.copy(bt.token_gate.CACHE_FILE, GATE)
    write(work, out_dir, now, head)                        # the readings are already worth keeping if the maps take too long
    log('list written, maps next')
    update_maps(work, head)
    write(work, out_dir, time.time(), head)
    bt.drop_old_logs()
    log('base live:', 'search' if search else 'list', 'turn', round(time.time() - bt_start), 's |', ' '.join(
        f"{w['row']['symbol']}:{w['st'] if not w['why'] else w['why'][0]}" for w in work['tokens'].values()))


bt_start = time.time()
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
