"""Live top 10 of the radar (owner, 21/12/2026): "Eu preciso que o site atualize em tempo real esses dados apenas do
top 10, e caso algum token saia do top 10 para a entrada de outro faça o scan no token que entrou."

Runs on GitHub Actions (.github/workflows/radar-top10.yml, every 10 minutes) against the state branch, the same way as
watch.py. The radar itself (token_radar.py) is still run by hand; this keeps its list alive between runs:

  1. Market, every step: DEX Screener quotes of the tokens of the last radar (up to CANDIDATES, relevance order, the
     order the site uses) and of every token already scanned clean. A token fails the market part of the gate when the
     rule of token_gate.market_reasons breaks now (liquidity, value from US$ 5 thousand to US$ 1 million, volume, a buy in
     the last 24 h, activity, price collapse).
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
     `mkt` = a weak market now (liquidity, value…) or a check that can change: it goes back to
     the top by itself when the market passes again, and leaves the rejected list after REJ_MKT_S. A token that was
     never clean is never shown, rejected or not. Every rejected token keeps its dev map (rebuilt after a sale, so the
     sale shows in red).

  6. EM OBSERVACAO (owner, 23/12/2026: "tokens sem volume nao podem ser rejeitados de uma vez... checagem por 48 horas, a
     cada 12 horas mais ou menos, se ele estiver bom pode voltar para o top, caso nao de volume pode ser descartado"): a
     token of the site that goes a whole day without a buy (owner, 24/12/2026: "somente tokens com mais de 24 horas sem
     compras entram pra observacao"; token_gate.excused) is kind `obs` for OBS_S since then (`ob`), with a check
     of the contract, the dev and the side wallets every OBS_EVERY_S. The market is read on every step, so it goes back to the
     list as soon as somebody buys. After OBS_S without it: discarded (off the site; only a new full scan, as for a token
     never seen, brings it back). With buys but little trading (token_gate.thin) a token of the site stays on the list, after
     the ones that have it. One that passes and has no seat in the top 10 stays below it, like the ones of FASE 2.

  8. RED FLAG (owner, 24/12/2026: "faca analises a cada 24 horas em todos os tokens, se o x ou site sumir rejeite o
     imediatamente"): the project's X account and website are read once a day (project_check.py); a token whose project
     vanished is out for good. The ones taken out by hand are in token_gate.FLAGGED.

  7. FASE 2 (owner, 24/12/2026: "se o token passar no filtro, de uma atencao a ele, veja se ele esta ligado a wallets do site,
     e acrescente o na lista, fazendo todo o processo de antes colocar ele fora do top 10, analisar e etc, nesse processo gere
     o dev wallet e depois veja se o cabe no top 10, isso para todos os tokens que forem aceitos"): every token the scan queue
     accepted (GET SITE/api/scan?passed=1, api/_scan_links.cjs) is a candidate here, wherever it stands: the same full scan and
     dev map as any other, its place on the same scale (the wallets of the site that traded it count), and it stays on the
     list below the top 10 while it passes. Nothing the queue said is taken as proof: only this scan makes a token clean.

State branch files (commit_state.sh adds the folder radar/):
  radar/top10.json        public: the clean list in relevance order, the rejected list, what is being scanned, entries
                          and exits
  radar/dv/<token>.json   public: the dev map of each token of the list (the site loads it through /api/activity?dv=)
  radar/top10_work.json   not shown: what the next run needs (gate cache entries, deep members, the dev's ETH in the
                          launch window, Pons launches already looked up, rejections)

Steps (the workflow calls them in a loop until the time budget or `--done-file` says nothing is left):
  python3 scripts/radar/top10.py plan STATE   # market + what will be scanned (fast: the site shows it right away)
  python3 scripts/radar/top10.py step STATE   # one unit of work: as many tokens of the round (round_of) as fit in STEP_S

Fail closed: a check that could not finish never makes a token clean; a token whose scan failed stays out until a later
step finishes it. Observation only: nothing here is approved or a buy signal.
"""
import json
import os
import shutil
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import brand_links  # noqa: E402
import deep_dev  # noqa: E402
import dev_map  # noqa: E402
import pool_lp  # noqa: E402
import project_check  # noqa: E402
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
# Order of the work (owner, 23/12/2026: "tokens muito rapido podem entrar na lista sem o limite de 5, limite de 5 para tokens
# mais lentos"): the quick tokens all go, with no limit; the slow ones at most SLOW_MAX per round, after them.
SLOW_S = 120                   # a token whose last scan took longer than this is slow
SLOW_MAX = 5
TURN_S = 5 * 60                # a launch window still being read stops after this and goes on in the next turn (blocks are kept)
STEP_S = 90                    # a step takes no new token after this: what was read is saved and shown
LATE_S = 20 * 60               # a token of the list not read for this long goes first, slow or not
FAIL_S = 2 * 60                # a refresh that failed waits this long, so it never holds back the others
RETRY_S = 60 * 60              # a token that failed for a reason that can change is scanned again after this
DROP_S = 6 * 3600              # a clean token out of the top for this long leaves the list (a new scan brings it back)
PAID_S = 12 * 3600             # the paid DEX Screener profile is read again after this
MAX_LIST = 60                  # every clean token of the site that still has buys
# FASE 2: the tokens the scan queue accepted
SITE = os.environ.get('NEXORA_SITE', 'https://nexorapons.app')
ACC_KEEP_S = 7 * 86400         # an accepted token is followed as one for this long; after that, as any other of the list
ACC_SHOW_S = 72 * 3600         # its line on the FASE 2 board of the page
ACC_MAX = 30
ACC_REFRESH_S = 50 * 60        # below the top 10 + reserve: the page asks for a full scan of the last 2 h
ACC_PLACE_S = 6 * 3600         # its place is measured again after this (not on every step: the list would jump)
EVENTS = 30
REJ_MKT_S = 72 * 3600          # a token rejected for a weak market stays in TOKENS REJEITADOS this long
REJ_PERM_S = 14 * 86400        # a token out for good stays there this long
MAX_REJ = 30
# Follow-up of a token that left (owner, 22/12/2026: "faz um scan a cada 6 horas por poucas vezes, para que assim consiga
# fazer ligacoes e abrir arquivos"): contract, dev and side wallets again every FOLLOW_S, FOLLOW_N times after it fell.
FOLLOW_S = 6 * 3600
FOLLOW_N = 4
FOLLOW_RETRY_S = 30 * 60       # a follow-up that could not finish (RPC) is tried again after this, at most 3 times
OBS_S = 48 * 3600              # a quiet token is observed this long, then discarded
OBS_EVERY_S = 12 * 3600
MAX_CASES = 40
# Reasons that never go away: the token is out for good (the same as the radar and the live veto). Owner (21/12/2026):
# the dev or a side wallet sold, honeypot, a problem in the contract.
SALE = {'DEV_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SIBLING_SOLD', 'DEV_REMOVED_LIQUIDITY', 'LINKED_TO_RUG'}
CONTRACT = {c for c in token_gate.GOPLUS_VETO.values() if c} | {'MINTABLE_BY_OWNER', 'DEV_CONTROLS_LIQUIDITY',
                                                                'BUY_TAX_HIGH', 'SELL_TAX_HIGH', 'TRANSFER_TAX_HIGH'}
GONE = set(project_check.CODES.values())      # the project vanished: read every day (project_check.py) or by hand (token_gate.FLAGGED)
PERMANENT = SALE | CONTRACT | {'DEV_SHARED_DEPLOYER', 'DEV_CLUSTER_TOO_WIDE', 'DEEP_TOO_WIDE', 'HONEYPOT_HOLD_OPEN'} | GONE
# The source did not answer: says nothing about the token. Alone, the last complete scan stands and the token is tried again.
UNREAD = {'TRADES_UNAVAILABLE', 'DRAWDOWN_UNREAD', 'DEV_CHECK_FAILED', 'POOL_UNREAD'}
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
        liq = num((p.get('liquidity') or {}).get('usd')) or 0
        if now - created <= 48 * 3600:
            cats.insert(0, 'NEW')
        out[tok] = {
            'token': tok, 'symbol': (p['baseToken'].get('symbol') or b.get('symbol') or tok[:8])[:20], 'pool': p['pairAddress'].lower(),
            'dex': p.get('dexId'), 'url': p.get('url'), 'priceUsd': num(p.get('priceUsd')), 'fdv': fdv, 'marketCap': mcap,
            'liquidity': liq, 'quoteUsd': pool_lp.quote_usd(p), 'volume': {k: num(vol.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'change': {k: num(chg.get(k)) for k in ('m5', 'h1', 'h6', 'h24')},
            'txns': {k: (txn.get(k) or {}) for k in ('m5', 'h1', 'h6', 'h24')}, 'createdAt': int(created),
            'categories': list(dict.fromkeys(cats)), 'band': b.get('band'), 'info': token_radar.project_links(ps),
            'drawdownPct': b.get('drawdownPct'),
        }
    return out


def mark_on(market, work):
    """The tokens already shown on the site (`on`): lack of trades alone never takes them out while somebody buys."""
    for t, m in market.items():
        m['on'] = 1 if (work['tokens'].get(t) or {}).get('was') else 0


# ------------------------------------------------------------------ FASE 2: tokens accepted by the scan queue
def site_wallets():
    """The wallets of the site's map (address -> score), the same list the queue uses (scripts/scan_data.py)."""
    return dict(load_json(ROOT / 'api/_scan_data.json', {}).get('site') or [])


def fetch_accepted():
    """What the queue accepted, or None when the site does not answer (what is already known stands)."""
    try:
        req = urllib.request.Request(SITE + '/api/scan?passed=1', headers={'User-Agent': 'nexora-research/0.1', 'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.loads(r.read(600_000))
        return d['tokens'] if isinstance(d.get('tokens'), list) else None
    except Exception as e:  # noqa: BLE001   the top 10 goes on without it
        log('accepted tokens unavailable:', type(e).__name__, str(e)[:80])
        return None


def _num(v, hi=1e12):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= hi else None


def clean_links(links, site):
    """Only wallets of the map, with a buy or a position of at least MIN_POSITION_USD (never a wallet that did not trade it)."""
    out = {}
    for x in links if isinstance(links, list) else []:
        if not isinstance(x, dict) or x.get('a') not in site:
            continue
        u, sold, held, at = _num(x.get('u')), _num(x.get('s')), _num(x.get('h')), _num(x.get('at'), 1e11)
        if u is None or at is None or max(u, held or 0) < 20:
            continue
        row = {'a': x['a'], 'u': u, 's': sold or 0, 'h': held or 0, 'at': int(at), 'n': int(_num(x.get('n')) or 0)}
        if isinstance(x.get('tx'), str) and len(x['tx']) == 66 and x['tx'].startswith('0x') and all(c in '0123456789abcdef' for c in x['tx'][2:]):
            row['tx'] = x['tx']
        out[x['a']] = row
    return sorted(out.values(), key=lambda x: (-(x['h'] > 0), -x['u']))[:20]


def merge_accepted(work, got, site, now):
    """The accepted tokens go into work (`cm`), newest first; the wallets of the site in them stay in `lk`."""
    rows = [x for x in got or [] if isinstance(x, dict) and wallets_v3.ADDRESS.fullmatch(str(x.get('token') or '')) and _num(x.get('at'), 1e11)]
    for x in sorted(rows, key=lambda x: -x['at'])[:ACC_MAX]:
        if not now - ACC_KEEP_S < x['at'] <= now + 600:
            continue
        w = work['tokens'].setdefault(x['token'], {})
        cm = w.get('cm')
        links = clean_links(x.get('links'), site)
        if not cm or cm['at'] < x['at']:
            jid = x.get('id') if isinstance(x.get('id'), str) and x['id'].isalnum() and len(x['id']) <= 24 else None
            w.setdefault('sym', str(x.get('sym') or x['token'][:8])[:20])
            new = {'at': int(x['at']), 'id': jid}
            if cm and cm.get('first'):
                new['first'] = cm['first']
            elif w.get('st') != 'CLEAN':                     # a token already on the list is no news
                work.setdefault('events', []).insert(0, {'at': int(x['at']), 'k': 'acc', 'token': x['token'],
                                                         'sym': wallets_v3.symbol(w['sym']), 'why': []})
            new.setdefault('first', int(x['at']))
            w['cm'] = new
        if links and links != w.get('lk'):
            w['lk'] = links
            w['cm'].pop('oAt', None)                          # measured again with them
    for w in work['tokens'].values():
        if w.get('cm') and now - w['cm']['at'] > ACC_KEEP_S:
            w.pop('cm')


def accepted(work):
    return [t for t, w in work['tokens'].items() if w.get('cm')]


def place_accepted(work, market, radar, site, policy, now):
    """Place of an accepted token on the scale of the radar list (as wallets_v3.base_places and api/_scan_links.cjs): the
    wallets of the site that bought it in the last 72 h and those that hold it, then its own market."""
    scale = None
    cap = policy.get('market_cap') or {}
    for t in accepted(work):
        w, m = work['tokens'][t], market.get(t)
        if not m:
            continue
        value = m.get('fdv') or m.get('marketCap')
        if not m.get('band'):
            m['band'] = 'UNKNOWN' if not value else 'EARLY' if value <= cap['early_upper_usd'] else 'ALPHA' if value <= cap['alpha_upper_usd'] else 'ABOVE_ALPHA'
        if w['cm'].get('oAt') and now - w['cm']['oAt'] < ACC_PLACE_S:
            continue
        if scale is None:
            at = datetime.fromisoformat(radar['observedAt']).timestamp()
            scale = [wallets_v3.relevance(r, at) for r in radar['tokens']]
        lk = w.get('lk') or []
        v = wallets_v3.relevance({**m, 'buyers': [{'at': x['at'], 'score': site.get(x['a'])} for x in lk], 'holders': [x for x in lk if x['h']],
                                  'categories': (m.get('categories') or []) + (['VOLUME'] if m.get('vl') == 2 else [])}, now)
        w['cm']['o'] = round(sum(1 for x in scale if x > v) - 1 + 0.9 - min(v, 100) / 200, 4)
        w['cm']['oAt'] = int(now)


def place_of(tok, order, work):
    """The place of a token on the list: the last radar's, or the one measured when the queue accepted it, the better one."""
    w = work['tokens'].get(tok) or {}
    cm = (w.get('cm') or {}).get('o')
    if tok in order:
        return order[tok] if cm is None else min(order[tok], cm)
    return cm if cm is not None else w.get('o', 1e9)


def phase2_board(work, market, live, listed, top_now, scanning, policy, veto, now):
    """One line per accepted token for the page: where it is in the process and why.
    st: wait (its turn did not come), scan (being read), in (top 10), below (clean, outside the top 10), weak (the market
    is weak now: it goes on being read), out (failed the full scan)."""
    out = []
    on = [t for t in listed if t in live]
    for t in accepted(work):
        w = work['tokens'][t]
        if now - w['cm']['at'] > ACC_SHOW_S:
            continue
        m, st, why = market.get(t), w.get('st'), []
        weak = token_gate.market_reasons(m, policy) if m else ['NO_QUOTE']
        if t in veto or st == 'REJECTED':
            why = [veto[t].get('reason') or 'DEV_SIDE_WALLET_SOLD'] if t in veto else list(w.get('why') or ['REJECTED'])
            k = 'out' if rej_kind(why) == 'perm' or not weak else 'weak'
        elif st == 'CLEAN':
            k = 'in' if t in top_now else 'below' if t in on else 'weak'
            why = weak if k == 'weak' else []
        elif weak and not w.get('go'):
            k, why = 'weak', weak
        else:
            k = 'scan' if w.get('go') or (scanning or {}).get('token') == t else 'wait'
        row = {'token': t, 'sym': wallets_v3.symbol(w.get('sym') or t[:8]), 'at': w['cm']['at'], 'id': w['cm'].get('id'), 'st': k, 'why': why[:4],
               'sc': w.get('rf') or (w.get('sc') if st in ('CLEAN', 'REJECTED') else None), 'lk': (w.get('lk') or [])[:12],
               'fdv': (m or {}).get('fdv'), 'liq': (m or {}).get('liquidity')}
        if t in on:
            row['p'], row['n'] = on.index(t) + 1, len(on)
        if w.get('map') and wallets_v3.ADDRESS.fullmatch(w['map'].get('dev') or ''):
            row['dv'] = w['map']['dev']
        out.append(row)
    return sorted(out, key=lambda x: -x['at'])[:ACC_MAX]


def thin(tok, work, market):
    """On the site with too little trading today: after the tokens that have it (token_gate.thin)."""
    m = market.get(tok) or {}
    return bool(m.get('on')) and token_gate.thin(m, (work['tokens'].get(tok) or {}).get('g'))


# ------------------------------------------------------------------ plan
def plan(rows, work, market, veto, policy, now):
    """What the list should be now, and the work left: [(kind, token, slot)], kind = 'scan' (enters) or 'refresh'."""
    order = {r['token']: i for i, r in enumerate(rows)}
    base_reasons = {r['token']: r.get('gateReasons') for r in rows}
    cands = [r['token'] for r in rows[:CANDIDATES]]
    seen = set(cands)
    cands += [t for t, w in work['tokens'].items() if (w.get('st') == 'CLEAN' or w.get('cm')) and t not in seen]
    cands.sort(key=lambda t: (thin(t, work, market), place_of(t, order, work)))
    live, todo, top = [], [], []
    for tok in cands:
        w = work['tokens'].get(tok) or {}
        full = len(top) >= TOP + RESERVE
        if tok in veto or project_check.suspect(w):
            continue
        if full and not (w.get('cm') or w.get('was')):                     # below the reserve: the accepted ones (FASE 2) and the
            continue                                                       # ones already shown on the site, never a new one
        m = market.get(tok)
        if not m or token_gate.market_reasons(m, policy):
            continue
        if w.get('st') == 'REJECTED':
            why = set(w.get('why') or [])
            if why & PERMANENT or now - (w.get('sc') or 0) < RETRY_S and not (w.get('cm') or {}).get('at', 0) > (w.get('sc') or 0):
                continue
        elif not w.get('st') and not w.get('cm') and set(base_reasons.get(tok) or []) & PERMANENT:
            continue                                        # the last radar already rejected it for good
        live.append(tok)
        slot = len(top)
        if full:
            if w.get('st') == 'CLEAN':
                if now - (w.get('rf') or w.get('sc') or 0) >= ACC_REFRESH_S and now - (w.get('ff') or 0) >= FAIL_S:
                    todo.append(('refresh', tok, TOP + RESERVE))
            elif w.get('st') != 'ERROR' or w.get('go') or now - (w.get('sc') or 0) >= error_wait(w):
                todo.append(('scan', tok, TOP))             # with the reserve: a visitor is waiting to see where it stands
        elif w.get('st') == 'CLEAN':
            top.append(tok)
            if now - (w.get('rf') or w.get('sc') or 0) >= REFRESH_S and now - (w.get('ff') or 0) >= FAIL_S:
                todo.append(('refresh', tok, slot))
        elif w.get('st') == 'ERROR' and not w.get('go') and now - (w.get('sc') or 0) < error_wait(w):
            continue                                        # failed a moment ago: next step, not in a loop
        else:
            todo.append(('scan', tok, slot))
            top.append(tok)                                 # counts as taken while it is scanned (it may fail)
    # A token that was on the list and was rejected for a sale: its dev map is built again once, so the sale shows.
    for tok, w in work['tokens'].items():
        if w.get('was') and w.get('st') == 'REJECTED' and set(w.get('why') or []) & SALE and w.get('e', {}).get('mint') \
                and (w.get('map') or {}).get('builtAt', 0) < (w.get('rj') or 0) and (w.get('rmF') or 0) < 3:
            todo.append(('remap', tok, TOP - 1))
    # Tokens that left the top: a few slow scans more, after everything else.
    for tok, w in work['tokens'].items():
        if w.get('was') and tok not in top and w.get('st') in ('CLEAN', 'REJECTED') and w.get('rj') and (w.get('e') or {}).get('mint') \
                and (w.get('fn') or 0) < FOLLOW_N and now >= follow_due(w):
            todo.append(('follow', tok, TOP + RESERVE))
    # Order of the work: the refresh of the top 10 first (a few seconds each, so the tokens on show never wait for the
    # ~13 minutes of the deep check of a token that enters), the dev maps of the rejected, then the tokens entering the
    # top 10, then the reserve.
    todo.sort(key=lambda x: (x[2] >= TOP, {'refresh': 0, 'remap': 1}.get(x[0], 2), x[2]))
    return todo, live


def error_wait(w):
    """5 minutes after the first scan that could not finish, then twice as long each time, up to an hour."""
    return min(5 * 60 * 2 ** (max(1, w.get('er') or 1) - 1), 3600)


def is_slow(w):
    return bool(w.get('go')) or (w.get('tm') or 0) > SLOW_S


def round_of(todo, work, now):
    """The work of one round, in order: tokens of the list that are late, every quick token (no limit), then at most
    SLOW_MAX slow ones, then the follow-ups. The step saves after STEP_S and the next one plans again."""
    def w(x):
        return work['tokens'].get(x[1]) or {}

    def last(x):
        return w(x).get('rf') or w(x).get('sc') or 0
    top = [x for x in todo if x[0] == 'refresh' and x[2] < TOP]
    late = sorted((x for x in top if now - last(x) >= LATE_S), key=last)
    rest = [x for x in todo if x not in late and x[0] != 'follow']
    quick = sorted((x for x in rest if x in top and not is_slow(w(x))), key=last)
    quick += [x for x in rest if x not in top and not is_slow(w(x))]
    slow = sorted((x for x in rest if is_slow(w(x))), key=lambda x: (x not in top, last(x)))
    return late + quick + slow[:max(0, SLOW_MAX - sum(1 for x in late if is_slow(w(x))))] + [x for x in todo if x[0] == 'follow']


def follow_due(w):
    """When the next follow-up of a token that left is due: FOLLOW_S after its last look (scan or follow-up)."""
    if w.get('fe'):
        return (w.get('ft') or 0) + FOLLOW_RETRY_S
    return max(w.get('rf') or 0, w.get('sc') or 0, w.get('fa') or 0) + (OBS_EVERY_S if w.get('ob') else FOLLOW_S)


def follow_token(tok, w, head, cache):
    """Contract, dev and side wallets of a token that left, without the market part (it failed that already). Returns the
    reasons that put it out for good; the token's dev map is built again with what was found."""
    entry = dict(w['e'])
    deployers = {}
    for e in cache['tokens'].values():
        if e.get('mint'):
            deployers[e['mint']['signer']] = deployers.get(e['mint']['signer'], 0) + 1
    if entry.get('devStatus') == 'SOLD' and (entry.get('scan') or {}).get('cluster'):
        entry['devStatus'] = None                          # go on reading: new sales belong in the case file (old ones stay)
    cache['tokens'][tok] = entry
    gp = token_gate.goplus(tok)
    reasons = [c for c in token_gate.goplus_reasons(gp) if c in PERMANENT]
    dev, entry = token_gate.dev_check(tok, gp, head, cache, deployers)
    reasons += [c for c in dev if c in PERMANENT]
    d = deep_dev.check(tok, entry, head, entry.get('deep'))
    if d['status'] == 'ERROR':
        raise RuntimeError('deep ' + str(d.get('why'))[:80])
    entry['deep'] = d
    if d['status'] == 'SOLD':
        reasons.append(deep_dev.reason(d))
    elif d['status'] == 'TOO_WIDE':
        reasons.append('DEEP_TOO_WIDE')
    w['e'] = entry
    m = dev_map.build(tok, w.get('sym'), entry, head, window_rows=w.get('rows'), launches_known=w.setdefault('ln', {}))
    if m:
        w['rows'] = m.pop('_rows')
        w['map'] = m
    return list(dict.fromkeys(reasons))


# ------------------------------------------------------------------ case files
def people(m):
    """The wallets of people in a dev map: the dev, his side wallets and who sent him ETH before the launch. Services
    (exchanges, bridges), contracts and burn addresses are never a link between two tokens."""
    nodes = m.get('nodes') or {}
    bad = {a for a, n in nodes.items() if n.get('k') in ('service', 'contract', 'burn')}
    out = {e['a']: 'funder' for e in m.get('events') or [] if e.get('k') == 'eth_in' and e.get('a') and e['a'] not in bad}
    for s in m.get('side') or []:
        if s.get('a') and s['a'] not in bad:
            out[s['a']] = 'funder' if s.get('via') in ('funder', 'sibling') else 'side'
    if m.get('dev'):
        out[m['dev']] = 'dev'
    return out


def case_kind(why):
    s = set(why or [])
    return 'sold' if 'DEV_SOLD' in s else 'side' if s & SALE else 'gone' if s & GONE else 'contract'


def case_files(work, now, old_cases=()):
    """One file per token that was on the list and went out for good, with the wallets it shares with other tokens the
    radar read (work: the live tokens; old_cases: the dev maps of the first real cases)."""
    maps = {t: (w.get('sym'), w['map']) for t, w in work['tokens'].items() if (w.get('map') or {}).get('dev')}
    for m in old_cases:
        maps.setdefault(m['token'], (m.get('sym'), m))
    who = {}                                               # wallet -> {token: role}
    for t, (_, m) in maps.items():
        for a, role in people(m).items():
            who.setdefault(a, {})[t] = role
    out = []
    for t, w in work['tokens'].items():
        if not w.get('was') or w.get('st') != 'REJECTED' or rej_kind(w.get('why')) != 'perm' or t not in maps:
            continue
        w.setdefault('case', w.get('rj') or int(now))       # when the file was opened
        links = []
        for a, role in people(w['map']).items():
            others = [{'token': o, 'sym': wallets_v3.symbol(maps[o][0] or o[:8]), 'r': r} for o, r in who[a].items() if o != t]
            if others:
                links.append({'a': a, 'r': role, 'with': others[:6]})
        links.sort(key=lambda x: ({'dev': 0, 'side': 1}.get(x['r'], 2), x['a']))
        out.append({'token': t, 'sym': wallets_v3.symbol(w.get('sym') or t[:8]), 'dev': w['map']['dev'], 'k': case_kind(w.get('why')),
                    'why': list(w.get('why') or [])[:4], 'at': w['case'], 'fn': w.get('fn') or 0, 'mapAt': w['map'].get('builtAt'), 'links': links[:8]})
    out.sort(key=lambda c: -c['at'])
    return out[:MAX_CASES]


def rej_kind(why):
    s = set(why or [])
    return 'perm' if s & PERMANENT else 'obs' if s & token_gate.NO_BUYS and s <= token_gate.QUIET else 'mkt'


def flag_tokens(work, flags, now, prev_top=()):
    """RED FLAG: the project vanished (flags = {token: codes}). Out for good, with that reason first; a sale found before or
    after stays next to it."""
    for t, why in flags.items():
        w = work['tokens'].get(t)
        if not w or w.get('st') == 'REJECTED' and set(why) & set(w.get('why') or []):
            continue
        old = [c for c in w.get('why') or [] if w.get('st') == 'REJECTED' and c in PERMANENT]
        w.update(st='REJECTED', why=list(why) + old, sc=int(now))
        w.pop('ob', None)
        if w.get('was'):
            w['rj'], w['rk'] = int(now), 'perm'
            if t not in prev_top:                          # an exit of the top 10 is written by write_outputs
                work.setdefault('events', []).insert(0, {'at': int(now), 'k': 'out', 'token': t, 'sym': wallets_v3.symbol(w.get('sym') or t[:8]), 'why': list(why)})


def check_projects(work, market, rows, now, prev_top=()):
    """The X and the website of every token of the site, once a day (project_check.py): the ones of the lists and the ones that
    only show in the galaxies of the wallets (rows that passed the filter; their readings are kept in work['pjx'])."""
    ts, site = work['tokens'], {r['token']: r for r in rows if r.get('gateReasons') == []}
    out = lambda w: w.get('st') == 'REJECTED' and rej_kind(w.get('why')) == 'perm'
    items = {t: (w, (market.get(t) or {}).get('info') or w.get('info')) for t, w in ts.items()
             if (w.get('st') == 'CLEAN' or w.get('was') or t in site) and not out(w)}
    pjx = work['pjx'] = {t: (work.get('pjx') or {}).get(t) or {} for t in site if t not in ts}
    items.update({t: (pjx[t], (market.get(t) or {}).get('info') or site[t].get('info')) for t in pjx})
    gone = project_check.run(items, now, log=log)
    for t in gone:
        if t not in ts:                                    # never on the list: red in the galaxies, never scanned to come in
            ts[t] = dict(pjx.pop(t), sym=site[t].get('symbol') or t[:8])
    flag_tokens(work, gone, now, prev_top)


def remap_token(tok, w, head, veto):
    """The dev map of a token rejected for a sale, built again (the sale by a side wallet comes from the deep check, the
    token-flow scan or the live veto)."""
    entry = w.get('e') or {}
    v = (veto or {}).get(tok)
    if v and v.get('tx') and v.get('reason') != 'DEV_REMOVED_LIQUIDITY':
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
    w['e'] = entry
    if not c:                                              # the price history did not load: the drop from the high is unknown
        reasons.append('DRAWDOWN_UNREAD')
    if reasons and set(reasons) <= UNREAD:
        return 'ERROR', reasons
    w['g'] = row.get('gate') or w.get('g') or {}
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
        'band': m.get('band'), 'mk': 1 if m.get('_ok') else 0, 'vl': m.get('vl'), 'th': 1 if m.get('on') and token_gate.thin(m, g) else 0,
        'g': {'dev': g.get('devStatus') or e.get('devStatus'), 'sl': g.get('sellers24h'), 'tr': g.get('traders24h'),
              'lt': g.get('lastTradeAt'), 'hc': g.get('holders'), 'bn': g.get('burns'), 'ck': g.get('checkedAt'),
              'dl': deep.get('linked'), 'dh': deep.get('holdPct')},
        'sc': w.get('sc'), 'rf': w.get('rf') or w.get('sc'), 'in': w.get('in'),
    }
    pj = w.get('pj') or {}
    if pj.get('at') and not pj.get('n'):                   # the X and the website were there at the last daily reading
        out['pj'] = {'at': pj['at'], 'x': 1 if pj.get('x') else 0, 'w': 1 if pj.get('web') else 0}
    if w.get('lk'):                                        # FASE 2: the wallets of the site that traded it
        out['lk'] = w['lk'][:12]
    if tok in launchpads:
        out['lp'] = launchpads[tok]
    if (w.get('paid') or [0, False])[1] and not set(w.get('why') or []) & GONE:      # a dead account may come back in other hands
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
        if tok in order or w.get('cm'):
            w['o'] = place_of(tok, order, work)
    clean = sorted((t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN'), key=lambda t: (thin(t, work, market), work['tokens'][t].get('o', 1e9)))
    for t in clean:
        if t in market:
            market[t]['_ok'] = t in live
    # A clean token away from the top for DROP_S leaves the list (it comes back through a new scan).
    keep = []
    for t in clean:
        w = work['tokens'][t]
        if t in market and not project_check.suspect(w) and (t in live or now - (w.get('rf') or w.get('sc') or 0) < DROP_S):
            keep.append(t)
    keep = keep[:MAX_LIST]
    top_now = [t for t in keep if t in live][:TOP]
    for t in top_now:                                      # back in the top: the follow-up starts over if it falls again
        for k in ('fn', 'fa', 'fe', 'ft', 'ob', 'rj', 'rk'):
            work['tokens'][t].pop(k, None)
    for t in keep:
        work['tokens'][t]['was'] = 1                       # shown on the site: may go to TOKENS REJEITADOS later
    # TOKENS REJEITADOS: tokens that were on the list and fail now (never one that was always rejected).
    rejected, dropped = [], []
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
            w.pop('ob', None)
            continue
        kind = rej_kind(why)
        if not w.get('rj') or (w.get('rk') == 'perm') != (kind == 'perm'):
            w['rj'] = int(now)
        w['rk'] = kind
        if kind == 'obs':
            if not w.get('ob'):                            # the 48 h start now, with their own checks
                w['ob'] = int(now)
                for k in ('fn', 'fa', 'fe', 'ft'):
                    w.pop(k, None)
            if now - w['ob'] > OBS_S:                      # the volume did not come back: discarded
                dropped.append(t)
                w.update(st='REJECTED', why=['NO_VOLUME_48H'], sc=int(now))
                for k in ('was', 'rj', 'rk', 'ob', 'in', 'fn', 'fa', 'fe', 'ft'):
                    w.pop(k, None)
                continue
        elif kind == 'perm':
            w.pop('ob', None)
        if kind != 'obs' and now - w['rj'] > (REJ_PERM_S if kind == 'perm' else REJ_MKT_S):
            continue
        rejected.append((t, why, kind))
    rejected.sort(key=lambda x: -work['tokens'][x[0]]['rj'])
    rejected = rejected[:MAX_REJ]
    keep = [t for t in keep if t not in dropped]
    prev = load_json(state / 'top10.json', {})
    prev_top = [x['token'] for x in prev.get('list', []) if x.get('mk')][:TOP] if prev.get('list') else None
    # an exit for lack of buys is no longer true for a token that somebody bought in the last 24 h
    bought = {t for t, m in market.items() if m.get('on') and ((m.get('txns') or {}).get('h24') or {}).get('buys')}
    events = [e for e in work.get('events') or [] if not (e['k'] == 'out' and e['token'] in bought and token_gate.NO_BUYS & set(e.get('why') or []))]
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
                    why = [veto[t].get('reason') or 'DEV_SIDE_WALLET_SOLD']
                elif w.get('st') != 'CLEAN':
                    why = (w.get('why') or [])[:3]
                elif project_check.suspect(w):             # read again in minutes: gone for good, or back on the list
                    why = project_check.missing(w['pj'])
                elif t in market:
                    why = token_gate.market_reasons(market[t], policy)[:3] or ['BELOW_THE_TOP']   # a better token came in
                else:
                    why = ['NO_QUOTE']
                events.insert(0, {'at': int(now), 'k': 'out', 'token': t, 'sym': wallets_v3.symbol(w.get('sym') or t[:8]),
                                  'why': why or ['OUT']})
    for t in dropped:
        events.insert(0, {'at': int(now), 'k': 'out', 'token': t, 'sym': wallets_v3.symbol(work['tokens'][t].get('sym') or t[:8]), 'why': ['NO_VOLUME_48H']})
    listed = [t for t in keep if t not in {r[0] for r in rejected}]
    on = [t for t in listed if t in live]
    for t in on:                                           # an accepted token whose full scan is clean but has no seat in the top 10
        w = work['tokens'][t]
        if w.get('cm') and not w['cm'].get('told'):
            w['cm']['told'] = 1
            if t not in top_now and not (prev_top and t in prev_top):
                events.insert(0, {'at': int(now), 'k': 'below', 'token': t, 'sym': wallets_v3.symbol(w.get('sym')), 'why': [], 'p': on.index(t) + 1})
    work['events'] = events[:EVENTS]
    for t in top_now:
        if not work['tokens'][t].get('in'):
            work['tokens'][t]['in'] = int(now)
    queue = [{'token': t, 'sym': wallets_v3.symbol((market.get(t) or {}).get('symbol') or (work['tokens'].get(t) or {}).get('sym')),
              'o': order.get(t), 'k': k} for k, t, slot in todo if k == 'scan'][:4]
    cases = case_files(work, now, load_json(ROOT / 'data/nexora_dev_cases.json', {}).get('cases', []))
    out = {
        'version': VERSION, 'chain': CHAIN, 'updatedAt': iso(now), 'at': int(now), 'head': head, 'radarAt': radar.get('observedAt'),
        'top': TOP, 'reserve': RESERVE, 'refreshS': REFRESH_S,
        'list': [public_token(t, work['tokens'][t], market[t], launchpads) for t in listed],
        'phase2': phase2_board(work, market, live, listed, top_now, scanning, policy or {}, veto or {}, now),
        'rejected': [dict(public_token(t, work['tokens'][t], market.get(t) or {}, launchpads), rk=kind, why=why[:4],
                          rj=work['tokens'][t]['rj'],
                          **({'ob': work['tokens'][t]['ob'], 'fn': work['tokens'][t].get('fn') or 0,
                              'nx': int(follow_due(work['tokens'][t]))} if kind == 'obs' else {})) for t, why, kind in rejected],
        # RED FLAG on a token that was never on the list: it shows in the galaxies of the wallets, red from now on
        'gone': [{'token': t, 'why': w['why'][:4], 'at': w['sc']} for t, w in work['tokens'].items()
                 if w.get('st') == 'REJECTED' and set(w.get('why') or []) & GONE and not w.get('was')],
        'cases': cases,
        'slow': True,                                          # pages opened before 24/12/2026: a day without a buy, not an hour
        'std': token_gate.use_standard(),                      # volume asked today: read by the servers, never sent to the page
        'scanning': scanning, 'queue': queue, 'events': work['events'],
        'stats': {'candidates': min(CANDIDATES, len(rows)), 'live': len(live), 'clean': len(clean),
                  'rejected': sum(1 for w in work['tokens'].values() if w.get('st') == 'REJECTED')},
        'note': 'Observation only. Not approved, not a buy signal.',
    }
    write_json(state / 'top10.json', out)
    # Dev maps of the list (one small file per token), the others are removed.
    dv = state / 'dv'
    dv.mkdir(parents=True, exist_ok=True)
    want = {t for t in keep + [r[0] for r in rejected] + [c['token'] for c in cases] if work['tokens'][t].get('map')}
    for f in dv.glob('*.json'):
        if f.stem not in want:
            f.unlink()
    for t in want:
        new = work['tokens'][t]['map']
        old = load_json(dv / f'{t}.json', None)
        if old != new:
            write_json(dv / f'{t}.json', new)
    # What the next run needs. Rejected tokens keep only the verdict (no member lists).
    slim = {'version': VERSION, 'updatedAt': iso(now), 'head': head, 'events': work['events'], 'pjx': work.get('pjx') or {}, 'tokens': {}}
    for t, w in work['tokens'].items():
        if w.get('st') == 'CLEAN' or (w.get('e') or {}).get('deep', {}).get('status') == 'CLEAN' or w.get('was'):
            slim['tokens'][t] = w                          # the rejected that were on the list keep their dev map
        else:
            slim['tokens'][t] = {k: w[k] for k in ('sym', 'o', 'st', 'why', 'sc', 'tm', 'go', 'er', 'cm', 'lk', 'pj') if k in w}
    write_json(state / 'top10_work.json', slim)
    return out


# ------------------------------------------------------------------ one token of the round
def run_item(item, work, market, order, policy, head, cache, veto):
    """Scans one token of the round and writes down what came of it in work."""
    kind, tok, _ = item
    if kind == 'remap':
        w = work['tokens'][tok]
        t0 = time.time()
        try:
            remap_token(tok, w, head, veto)
            log(f'  remap   {w.get("sym")} dev map rebuilt after the sale ({time.time() - t0:.0f}s)')
        except Exception as e:  # noqa: BLE001   the map is extra: tried again (3 times at most)
            w['rmF'] = (w.get('rmF') or 0) + 1
            log('  remap failed', w.get('sym'), type(e).__name__, str(e)[:120])
    elif kind == 'follow':
        w = work['tokens'][tok]
        t0 = time.time()
        try:
            why = follow_token(tok, w, head, cache)
            if why:
                if rej_kind(w.get('why')) != 'perm' or w.get('st') != 'REJECTED':
                    w['rj'], w['rk'] = int(time.time()), 'perm'
                    work.setdefault('events', []).insert(0, {'at': int(time.time()), 'k': 'rej', 'token': tok,
                                                             'sym': wallets_v3.symbol(w.get('sym')), 'why': why[:3]})
                    w['why'] = []
                w['st'], w['why'] = 'REJECTED', list(dict.fromkeys((w.get('why') or []) + why))
            w['fn'], w['fa'] = (w.get('fn') or 0) + 1, int(time.time())
            w.pop('fe', None)
            log(f'  follow  {w.get("sym")} {w["fn"]}/{FOLLOW_N} {",".join(why) or "nothing new"} ({time.time() - t0:.0f}s)')
        except Exception as e:  # noqa: BLE001   not finished: again soon; after 3 failures it waits for the next turn
            w['fe'], w['ft'] = (w.get('fe') or 0) + 1, int(time.time())
            if w['fe'] >= 3:
                w['fn'], w['fa'] = (w.get('fn') or 0) + 1, int(time.time())
                w.pop('fe')
            log('  follow failed', w.get('sym'), type(e).__name__, str(e)[:120])
    else:
        row = dict(market[tok])
        row['_o'] = place_of(tok, order, work)
        t0 = time.time()
        try:
            st, why = scan_token(tok, row, work, policy, time.time(), head, cache)
        except Exception as e:  # noqa: BLE001   fail closed: an unfinished scan never makes a token clean
            st, why = 'ERROR', [f'{type(e).__name__}: {str(e)[:100]}']
        w = work['tokens'][tok]
        prev_st = w.get('st')
        w['tm'] = round(time.time() - t0)
        w.pop('go', None)
        if st == 'ERROR':
            if any('time budget' in x for x in why):            # not a failure: its turn ended, the next one goes on
                w['go'] = 1
            else:
                w['er'], w['ff'] = (w.get('er') or 0) + 1, int(time.time())
        else:
            for k in ('er', 'ff'):
                w.pop(k, None)
        again = st == prev_st == 'REJECTED' and (rej_kind(why) == 'perm') == (rej_kind(w.get('why')) == 'perm')   # nothing new
        w['st'], w['why'] = st, why
        if st == 'CLEAN':
            w['rf'] = int(time.time())
            if kind == 'scan' or not w.get('sc'):
                w['sc'] = int(time.time())
        elif not (st == 'ERROR' and prev_st == 'CLEAN' and kind == 'refresh'):
            w['sc'] = int(time.time())
        else:
            w['st'] = 'CLEAN'                                   # a refresh that failed keeps the last complete scan
        if st == 'REJECTED' and kind == 'scan' and not again:               # an ERROR is tried again later, not shown as a rejection
            work.setdefault('events', []).insert(0, {'at': int(time.time()), 'k': 'rej', 'token': tok,
                                                     'sym': wallets_v3.symbol(row['symbol']), 'why': why[:3]})
        if st == 'REJECTED' and w.get('was'):                  # was on the site: falls to TOKENS REJEITADOS
            if not again or not w.get('rj'):
                w['rj'], w['rk'] = int(time.time()), rej_kind(why)
            if set(why) & SALE and w.get('map'):
                try:                                           # the map shows the sale right away
                    remap_token(tok, w, head, veto)
                except Exception as e:  # noqa: BLE001
                    w['rmF'] = (w.get('rmF') or 0) + 1
                    log('  remap failed', row['symbol'], type(e).__name__, str(e)[:120])
        log(f'  {kind:<7} {row["symbol"]:<12} {st:<8} {",".join(why)[:90]} ({time.time() - t0:.0f}s)')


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
        if w and not (w.get('st') == 'REJECTED' and rej_kind(w.get('why')) == 'perm'):
            w.update(st='REJECTED', why=[v.get('reason') or 'DEV_SIDE_WALLET_SOLD'], sc=int(now))
            if w.get('was'):
                w['rj'], w['rk'] = int(now), 'perm'
    before = load_json(Path(state_dir) / 'radar/top10.json', None) or {}
    prev_top = [x['token'] for x in before.get('list', []) if x.get('mk')][:TOP]
    flag_tokens(work, {t: f['why'] for t, f in token_gate.FLAGGED.items()}, now, prev_top)
    site = site_wallets()
    merge_accepted(work, fetch_accepted(), site, now)
    want = [r['token'] for r in rows[:CANDIDATES]] + [t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN' or w.get('was') or w.get('cm')]
    market = market_rows(list(dict.fromkeys(want)), base)
    mark_on(market, work)
    token_gate.use_standard(before.get('std'))
    token_gate.mark_market(market.values(), policy)
    place_accepted(work, market, radar, site, policy, now)
    if mode == 'step':
        check_projects(work, market, rows, now, prev_top)
    head = rpc.head(CHAIN)
    todo, live = plan(rows, work, market, veto, policy, now)
    log(f'plan: {len(market)} quoted, {len(live)} pass the market now, standard {token_gate.use_standard()}, work {[(k, (market.get(t) or {}).get("symbol"), s) for k, t, s in todo]}')
    if mode == 'plan' or not todo:
        first = todo[0] if todo else None
        scanning = {'token': first[1], 'sym': wallets_v3.symbol(market[first[1]]['symbol']), 'k': first[0], 'at': int(now)} \
            if first and first[0] == 'scan' else None
        write_outputs(state_dir, radar, rows, work, market, live, todo, now, head, scanning, policy, veto)
        if not todo and done_file:
            Path(done_file).write_text('done\n')
        return
    # One unit of work: as many tokens of the round as fit in STEP_S.
    tmp = Path(tempfile.mkdtemp(prefix='nx-top10-'))
    shutil.copy(token_gate.CACHE_FILE, tmp / 'gate.json')
    token_gate.CACHE_FILE = tmp / 'gate.json'                  # never write the repository's cache from here
    cache = token_gate.load_cache()
    order = {r['token']: i for i, r in enumerate(rows)}
    hard_stop, t_step = deep_dev.DEADLINE, time.time()
    for item in round_of(todo, work, now):
        if time.time() - t_step > STEP_S:
            break
        stop = time.time() + TURN_S
        deep_dev.DEADLINE = min(hard_stop, stop) if hard_stop else stop
        run_item(item, work, market, order, policy, head, cache, veto)
    deep_dev.DEADLINE = hard_stop
    shutil.rmtree(tmp, ignore_errors=True)
    now = time.time()
    market = market_rows(list(dict.fromkeys(want + [t for t, w in work['tokens'].items() if w.get('st') == 'CLEAN'])), base)
    mark_on(market, work)
    token_gate.mark_market(market.values(), policy)
    place_accepted(work, market, radar, site, policy, now)
    check_projects(work, market, rows, now, prev_top)          # the tokens that just passed, before they are shown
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
