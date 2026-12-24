"""The project behind a token is still there: its X account and its website, read every 24 h (owner, 24/12/2026: "faca analises
a cada 24 horas em todos os tokens, se o x ou site sumir rejeite o imediatamente", after $OVRD deleted its X and vanished).

Used by top10.py (Robinhood) and base_live.py (Base) for every token of the site: on the list, below it, under observation or
in a weak market. The links are the ones of the DEX Screener profile (filled in by the project); the last ones seen are kept,
so taking a dead link off the profile hides nothing.

  X_GONE     X itself says the account does not exist (404 of its public embed endpoint).
  SITE_GONE  the page answers 404 / 410, or the domain does not exist anymore, or the server has not answered for a whole day.

What is never proof: a source that did not answer, a limit (429), a page that refuses robots (403), a server error of a few
hours. And because a rejection is for good, a missing link is read twice, CONFIRM_S apart: at the first reading the token
leaves the list, at the second it goes to TOKENS REJEITADOS. In each pass X must recognize accounts that surely exist, and
many tokens failing at once ask for two readings more (24/12/2026: an unofficial mirror of X said that nearly every account,
@jack included, did not exist).

State of a token, in w['pj']: {x, web: the links; at: last complete reading; nx: next one; xs / ws: 1 = there, 0 = missing;
n: readings in a row with something missing; dn: since when the server does not answer}.
"""
import concurrent.futures as cf
import ipaddress
import json
import random
import socket
import urllib.error
import urllib.parse
import urllib.request

import wallets_v3

EVERY_S = 24 * 3600
AGAIN_S = 3600                 # a source that did not answer is asked again after this
CONFIRM_S = 4 * 60
DOWN_S = 24 * 3600             # a server that answers nothing for this long is gone
MAX_RUN = 24                   # tokens read in one pass (the others go in the next one, minutes later)
READS, READS_MANY = 2, 4       # readings in a row that reject; READS_MANY when more than MANY tokens fail in the same pass
MANY = 3
CONTROLS = ('X', 'jack', 'base', 'RobinhoodApp', 'ethereum', 'Uniswap')
SOCIAL = ('x.com', 'twitter.com', 't.me', 'telegram.me', 'dexscreener.com')
CODES = {'xs': 'X_GONE', 'ws': 'SITE_GONE'}
UA = {'User-Agent': 'nexora-research/0.1', 'Accept': '*/*'}


# ------------------------------------------------------------------ reading
def _public(url):
    """Only public web addresses: these links are written by strangers."""
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ('http', 'https') or not u.hostname:
        return False
    try:
        ips = [ipaddress.ip_address(u.hostname)]
    except ValueError:
        try:
            ips = [ipaddress.ip_address(a[4][0]) for a in socket.getaddrinfo(u.hostname, None)]
        except (OSError, ValueError):
            return True                                    # no such name (or resolved by a proxy): the request itself tells
    return all(ip.is_global for ip in ips)


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, newurl) if _public(newurl) else None


_open = urllib.request.build_opener(_Redirect).open


def status(url):
    """HTTP status, or None when nothing answered."""
    if not _public(url):
        return None
    try:
        with _open(urllib.request.Request(url, headers=UA), timeout=12) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:  # noqa: BLE001   timeout, refused, TLS, no such name
        return None


def no_domain(host):
    """True when the DNS says that the name does not exist (NXDOMAIN)."""
    try:
        with _open(urllib.request.Request('https://dns.google/resolve?name=' + urllib.parse.quote(host), headers=UA), timeout=10) as r:
            return json.loads(r.read(20000)).get('Status') == 3
    except Exception:  # noqa: BLE001
        return False


def x_state(handle):
    """1 = the account exists, 0 = X says it does not, None = X did not say."""
    return {200: 1, 404: 0}.get(status('https://publish.twitter.com/oembed?omit_script=1&url=https://twitter.com/' + handle))


def site_state(url, seen=False):
    """1 = there, 0 = gone, None = no answer now. A missing inner page counts only if it was there before (some sites answer
    404 for pages they do show) or if the home page is missing too."""
    code = status(url)
    u = urllib.parse.urlsplit(url)
    if code in (404, 410):
        if not (u.path.strip('/') or u.query) or seen:
            return 0
        home = status(f'{u.scheme}://{u.netloc}/')
        return 0 if home in (404, 410) else 1 if home else None
    if code is None:
        return 0 if no_domain(u.hostname) else None
    return None if code >= 500 else 1                      # 401, 403, 429: somebody is home


def x_answers():
    """X recognizes accounts that surely exist."""
    return all(x_state(h) == 1 for h in random.sample(CONTROLS, 2))


# ------------------------------------------------------------------ one token
def links(info):
    """(X handle, website) of a DEX Screener profile, None for the one it does not have."""
    x = wallets_v3.project_x((info or {}).get('x'))
    web = (info or {}).get('web') or (info or {}).get('site')
    host = (urllib.parse.urlsplit(web).hostname or '').lower() if web else ''
    if not host or any(host == s or host.endswith('.' + s) for s in SOCIAL):
        web = None
    return x and x.rsplit('/', 1)[1], web


def follow(w, info):
    """The links to read, in w['pj']: the ones of the profile now, or the last ones seen."""
    x, web = links(info)
    p = w.setdefault('pj', {})
    for k, v, st in (('x', x, 'xs'), ('web', web, 'ws')):
        if v and v != p.get(k):                            # a new link starts from zero
            p[k] = v
            for old in (st, 'n', 'nx') + (('dn',) if k == 'web' else ()):
                p.pop(old, None)
    return p


def suspect(w):
    """Something was missing at the last reading: off the list until it is read again."""
    return bool((w.get('pj') or {}).get('n'))


def missing(p):
    return [code for k, code in CODES.items() if p.get(k) == 0]


def record(p, xs, ws, now):
    """Writes down one reading (None = not read). True when it was complete."""
    if ws is None and p.get('web'):
        p.setdefault('dn', int(now))
        if now - p['dn'] >= DOWN_S:
            ws = 0
    else:
        p.pop('dn', None)
    for k, v in (('xs', xs), ('ws', ws)):
        if v is not None:
            p[k] = v
    done = (xs is not None or not p.get('x')) and (ws is not None or not p.get('web'))
    if 0 in (xs, ws):
        p['n'] = p.get('n', 0) + 1
    elif done:
        p.pop('n', None)
    if done:
        p['at'] = int(now)
    p['nx'] = int(now) + (CONFIRM_S if 0 in (xs, ws) else EVERY_S if done else AGAIN_S)
    return done


# ------------------------------------------------------------------ all the tokens
def run(items, now, limit=MAX_RUN, log=print):
    """items: {token: (its state in the work file, its DEX Screener profile now)}. Reads the ones that are due and returns
    {token: [codes]} for the ones that are gone."""
    due = []
    for tok, (w, info) in items.items():
        p = follow(w, info)
        if (p.get('x') or p.get('web')) and now >= p.get('nx', 0):
            due.append((p.get('nx', 0), tok, p))
    due = sorted(due, key=lambda d: d[:2])[:limit]
    if not due:
        return {}
    with cf.ThreadPoolExecutor(6) as ex:
        xs = list(ex.map(lambda d: x_state(d[2]['x']) if d[2].get('x') else None, due))
        ws = list(ex.map(lambda d: site_state(d[2]['web'], d[2].get('ws') == 1 or bool(d[2].get('n'))) if d[2].get('web') else None, due))
    if 0 in xs and not x_answers():                        # X does not recognize real accounts now: it said nothing about ours
        log('project check: X is not answering properly, its answers are not used')
        xs = [None] * len(xs)
    for (_, _, p), x, s in zip(due, xs, ws, strict=True):
        record(p, x, s, now)
    bad = [(tok, p) for _, tok, p in due if p.get('n')]
    need = READS_MANY if len(bad) > MANY else READS
    gone = {tok: missing(p) for tok, p in bad if p['n'] >= need}
    log(f'project check: {len(due)} read, {len(bad)} with something missing, {len(gone)} gone', {t[:10]: c for t, c in gone.items()} or '')
    return gone
