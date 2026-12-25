"""Live watch of the scored Robinhood wallets: what they bought and sold since the last run.

Reads the ERC-20 Transfer logs of the watched wallets (data/nexora_watchlist.json) from the block after the
last one recorded in STATE/radar/activity.json up to the chain head, keeps only the movements that are
swaps the wallet signed (same rule as wallet_history.py) and prices them from the swap legs of the receipt.
Observation feed, not signals: tokens bought by two or more watched wallets in the last 6 h are listed as
convergence, still unapproved (no honeypot checks here).

Who is still in (`holds`, 25/12/2026): most of these wallets leave a token within minutes, so "3 wallets bought" says little. For the
tokens of the site, the balance of every watched wallet that bought them is read on the chain at each round.

Live veto (owner, 20/12/2026: "o top 5 deve ser 100% limpo"): the tokens on the radar list were deep-checked by
deep_dev.py, which wrote the wallets linked to each dev to data/nexora_deep_watch.json. Every run reads the transfers
out of those wallets; a sale (same rule as token_gate._sold_in) puts the token in `veto` for good, and the site takes it
off the radar list and the buy button at the next poll. The Base tokens of the TOP TOKENS list are watched the same way
(data/nexora_deep_watch_base.json, written by base_tokens.py).

Uso: python3 scripts/radar/watch.py STATE_DIR [--max-blocks N]
Grava: STATE_DIR/radar/activity.json
"""
import json
import sys
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import rpc  # noqa: E402
import token_gate  # noqa: E402
import pool_lp  # noqa: E402
from wallet_history import (CHAIN, KEEP, NATIVE, POOL_MANAGER, T_INIT_V4, T_SWAP_V4, T_SWAP_V3, T_SWAP_PCS, T_SWAP_V2,  # noqa: E402
                            T_TRANSFER, WETH, Pricer, decode_str, word, sint)

ROOT = Path(__file__).resolve().parents[2]
MAX_EVENTS = 400
MIN_USD = 20                  # the dust line of the project
HORIZON = 48 * 3600
V4_WINDOW = 10_000_000        # the Robinhood RPC accepts 10M blocks per query when the address is fixed
V4_CACHE = 4000
MANAGER = {'robinhood': POOL_MANAGER, 'base': '0x498581ff718922c3f8e6a244956af099b2652b2b'}      # Uniswap V4, for pool_lp


def get_json(url):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1', 'accept': 'application/json'})
            return json.load(urllib.request.urlopen(req, timeout=20))
        except Exception:  # noqa: BLE001
            time.sleep(2 + 3 * i)
    return None


def eth_usd():
    pairs = get_json(f'https://api.dexscreener.com/tokens/v1/{CHAIN}/{WETH}') or []
    best = max((p for p in pairs if p.get('baseToken', {}).get('address', '').lower() == WETH and p.get('priceUsd')),
               key=lambda p: (p.get('liquidity') or {}).get('usd') or 0, default=None)
    return float(best['priceUsd']) if best else None


def resolve_v4(ids, head):
    """pool id -> [currency0, currency1] from its PoolManager Initialize event (newest blocks first)."""
    out = {}
    for pid in ids:
        for k in range(head // V4_WINDOW + 1):
            hi = head - k * V4_WINDOW
            lo = max(0, hi - V4_WINDOW + 1)
            try:
                got = rpc.call(CHAIN, 'eth_getLogs', [{'address': POOL_MANAGER, 'topics': [T_INIT_V4, pid],
                                                       'fromBlock': hex(lo), 'toBlock': hex(hi)}])
            except Exception:  # noqa: BLE001
                break
            if got:
                out[pid] = [rpc.unpad(got[0]['topics'][2]), rpc.unpad(got[0]['topics'][3])]
                break
    return out


class WatchPricer(Pricer):
    """Pricer with the V4 pools resolved for this run; an unresolved pool only counts when both legs are clear."""

    def __init__(self, meta, pairs, v4, eth_now):
        super().__init__(meta, pairs, dict(v4), lambda ts: eth_now)
        self.transfers = []

    def legs(self, rlogs):
        known = super().legs(rlogs)
        moved = defaultdict(set)      # raw amount -> tokens that moved to / from the PoolManager
        for addr, topics, data in rlogs:
            if topics[0] == T_TRANSFER and len(topics) == 3 and POOL_MANAGER in (rpc.unpad(topics[1]), rpc.unpad(topics[2])):
                moved[int(data, 16) if data != '0x' else 0].add(addr)
        for addr, topics, data in rlogs:
            if topics[0] != T_SWAP_V4 or addr != POOL_MANAGER or topics[1] in self.v4:
                continue
            a0, a1 = sint(word(data, 0)), sint(word(data, 1))
            m0, m1 = moved.get(abs(a0), set()), moved.get(abs(a1), set())
            if len(m0) == 1 and len(m1) == 1:
                c0, c1 = next(iter(m0)), next(iter(m1))
            else:
                continue      # never guess a currency (a wrong guess turned 50 tokens into 50 ETH)
            self.v4[topics[1]] = [c0, c1]
            if a0 and a1:
                known.append((c0, self.amount(c0, a0), c1, self.amount(c1, a1)))
        return known


DEEP_SPAN = 100_000           # getLogs with the token fixed and a list of wallets in a topic
BASE_SPAN = 50_000            # the most the public Base node accepts
BASE_QUOTES = ('0x4200000000000000000000000000000000000006', '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913')   # WETH, USDC
T_SWAP_AERO = '0xb3e2773606abfd36b5bd91394b3a54d1398336c65005baf7bf7a05efeffaf75b'      # Aerodrome v2 (base_wallets.py)


def top10_watch(state_dir):
    """The clean tokens of the live top 10 (top10.py, STATE/radar/top10_work.json) with the wallets linked to their dev,
    read from the block its last deep check reached."""
    path = Path(state_dir) / 'radar' / 'top10_work.json' if state_dir else None
    if not path or not path.exists():
        return []
    try:
        work = json.loads(path.read_text())
    except ValueError:
        return []
    out = []
    for tok, w in (work.get('tokens') or {}).items():
        d = (w.get('e') or {}).get('deep') or {}
        # the rejected ones that were on the list too (22/12/2026): a later sale opens their case file
        if (w.get('st') == 'CLEAN' or w.get('was') and not {'DEV_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SIBLING_SOLD', 'DEV_REMOVED_LIQUIDITY', 'LINKED_TO_RUG'} & set(w.get('why') or [])) and d.get('status') == 'CLEAN' and d.get('members') and d.get('checkedTo'):
            out.append({'token': tok, 'symbol': w.get('sym'), 'members': sorted(d['members']), 'from': d['checkedTo'],
                        'mintTx': ((w.get('e') or {}).get('mint') or {}).get('tx'), 'pool': ((w.get('e') or {}).get('lp') or {}).get('pool')})
    return out


def deep_veto(state, head, state_dir=None):
    """Sales by wallets linked to the dev of a deep-checked token since the last block read. Returns (veto, track).
    Tokens: the radar list (data/nexora_deep_watch.json) and the live top 10 (radar/top10_work.json)."""
    veto = [v for v in state.get('veto', []) if isinstance(v, dict) and v.get('token')]
    track = dict(state.get('deepWatch') or {})
    path = ROOT / 'data/nexora_deep_watch.json'
    watch = json.loads(path.read_text()) if path.exists() else {'builtAt': None, 'fromBlock': head, 'tokens': []}
    if track.get('builtAt') != watch.get('builtAt'):
        track = {'builtAt': watch.get('builtAt'), 'to': {}}
    to = dict(track.get('to') or {})
    vetoed = {v['token'] for v in veto}
    tokens = list(watch.get('tokens', []))
    seen = {t['token'] for t in tokens}
    tokens += [t for t in top10_watch(state_dir) if t['token'] not in seen]
    veto += side_sales(CHAIN, tokens, to, vetoed, watch['fromBlock'], head, DEEP_SPAN)
    track['to'] = {k: v for k, v in to.items() if k in {t['token'] for t in tokens}}
    return veto, track


def base_veto(veto, track, state_dir=None):
    """The same veto for the Base tokens of the TOP TOKENS list: the last build (data/nexora_deep_watch_base.json) and the live
    list (radar/base_work.json, base_live.py). Returns (new vetoes, track)."""
    path = ROOT / 'data/nexora_deep_watch_base.json'
    if not path.exists():
        return [], track
    watch = json.loads(path.read_text())
    to = dict(track.get('to') or {}) if track.get('builtAt') == watch['builtAt'] else {}
    try:
        head = rpc.head('base') - 5                  # nodes behind the public URL are a few blocks apart
    except Exception as e:  # noqa: BLE001
        print('base veto failed:', str(e)[:120])
        return [], track
    live = []
    try:
        live = json.loads((Path(state_dir) / 'radar/base_work.json').read_text()).get('watch') or []
    except (OSError, ValueError, TypeError):
        pass
    mine = {t['token'] for t in live}
    tokens = live + [t for t in watch['tokens'] if t['token'] not in mine]
    new = side_sales('base', tokens, to, {v['token'] for v in veto}, watch['fromBlock'], head, BASE_SPAN, BASE_QUOTES)
    return new, {'builtAt': watch['builtAt'], 'to': to}


def side_sales(chain, tokens, to, vetoed, from_block, head, span, quotes=None):
    """First sale by a wallet linked to the dev of each token since the last block read (`to`, updated in place)."""
    veto = []
    for t in tokens:
        tok, members = t['token'], set(t.get('members') or [])
        lo = (to.get(tok) or t.get('from') or from_block) + 1
        if tok in vetoed or not members or lo > head:
            continue
        padded = [rpc.pad(a) for a in sorted(members)]
        try:
            logs = []
            for i in range(0, len(padded), 100):
                logs += rpc.logs(chain, lo, head, [T_TRANSFER, padded[i:i + 100]], address=tok, span=span, workers=4)
            outs = [l for l in logs if len(l['topics']) == 3 and l['transactionHash'] != t.get('mintTx')
                    and rpc.unpad(l['topics'][2]) not in members and rpc.unpad(l['topics'][2]) not in token_gate.BURN]
            hashes = sorted({l['transactionHash'] for l in outs})
            rc = dict(zip(hashes, rpc.batch(chain, [('eth_getTransactionReceipt', [h]) for h in hashes], workers=4)))
            if any(r is None for r in rc.values()):
                raise RuntimeError('receipt missing')
            gone = pool_lp.new_removals(chain, tok, t['pool'], lo, head, MANAGER[chain], members) if t.get('pool') else []
        except Exception as e:  # noqa: BLE001   read again next run (the block stays unread)
            print('deep veto', t.get('symbol'), 'failed:', str(e)[:120])
            continue
        for l in sorted(outs, key=lambda l: int(l['blockNumber'], 16)):
            w = rpc.unpad(l['topics'][1])
            r = rc[l['transactionHash']]
            aero = chain == 'base' and any(g['topics'] and g['topics'][0] == T_SWAP_AERO for g in r.get('logs', []))
            if aero or token_gate._sold_in(r, w, quotes):
                b = int(l['blockNumber'], 16)
                veto.append({'token': tok, 'symbol': t.get('symbol'), 'wallet': w, 'tx': l['transactionHash'], 'block': b,
                             'at': rpc.block_times(chain, [b]).get(b), 'reason': 'DEV_SIDE_WALLET_SOLD',
                             'raw': str(int(l['data'], 16) if l['data'] not in ('0x', '') else 0)})
                print('deep veto', t.get('symbol'), 'side wallet', w, 'sold in', l['transactionHash'])
                break
        if gone and not any(v['token'] == tok for v in veto):
            x = gone[0]
            veto.append({'token': tok, 'symbol': t.get('symbol'), 'wallet': x['wallet'], 'tx': x['tx'], 'block': x['block'],
                         'at': rpc.block_times(chain, [x['block']]).get(x['block']), 'reason': 'DEV_REMOVED_LIQUIDITY', 'raw': '0'})
            print('deep veto', t.get('symbol'), 'liquidity taken out by', x['wallet'], 'in', x['tx'])
        to[tok] = head
    return veto


def keep(events, wallets, now):
    """The feed: the operations of the wallets that are watched now. A new reading of the wallets takes some off the map, and what they did
    before is still in the saved feed: it goes away with them (24/12/2026: it stopped every round with a KeyError)."""
    return sorted([e for e in events if e.get('at') and now - e['at'] <= HORIZON and e['wallet'] in wallets], key=lambda e: -e['at'])[:MAX_EVENTS]


def rounds(events, start=0.0, since=0):
    """The most a wallet had of a token in the round it is in (from its operations, oldest first, after `since`): a round ends when
    it sells down to a tenth. start = what it had at the last reading."""
    have = peak = start
    for e in events:
        if (e.get('at') or 0) <= since:
            continue
        if e['side'] == 'buy':
            if have <= 0.1 * peak:
                peak = have
            have += e['qty']
            peak = max(peak, have)
        else:
            have = max(0.0, have - e['qty'])
    return peak


def is_in(qty, peak, usd):
    """Still in: it kept more than a tenth of what it had. Nothing known of its round: only a balance worth something counts."""
    return qty > 0.1 * peak if peak > 0 else (usd or 0) >= MIN_USD


def still_in(chain, links, events, tokens, wallets, quotes, dec, since):
    """{token: {'i': [[wallet, US$]], 'o': [wallet]}} for every wallet that bought each token: links of the last build + the feed.
    quotes = {token: (price, liquidity)}; dec = decimals already known (filled in here)."""
    pairs, ops = {}, defaultdict(list)
    for e in sorted(events, key=lambda e: e.get('at') or 0):
        if e['token'] in tokens:
            ops[(e['token'], e['wallet'])].append(e)
    for tok, ws in links.items():
        for w, q in ws.items():
            if tok in tokens and w in wallets:
                pairs[(tok, w)] = rounds(ops.get((tok, w), []), q or 0.0, since)
    for k, es in ops.items():
        if k not in pairs and any(e['side'] == 'buy' for e in es):
            pairs[k] = rounds(es)
    if not pairs:
        return {}
    keys = sorted(pairs)
    new = sorted({t for t, _ in keys} - set(dec))
    got = rpc.multicall(chain, [(t, '0x313ce567') for t in new] + [(t, '0x70a08231' + rpc.pad(w)[2:]) for t, w in keys])
    for t, d in zip(new, got, strict=False):
        if d and len(d) == 66:
            dec[t] = int(d, 16)
    out = {}
    for (t, w), raw in zip(keys, got[len(new):], strict=True):
        if raw is None or len(raw) != 66 or t not in dec:
            continue                                   # unread: the page says nothing about it
        qty = int(raw, 16) / 10 ** dec[t]
        px, liq = quotes.get(t) or (None, None)
        usd = round(min(qty * px, liq) if liq is not None else qty * px, 2) if px else None
        row = out.setdefault(t, {'i': [], 'o': []})
        if is_in(qty, pairs[(t, w)], usd):
            row['i'].append([w, usd])
        else:
            row['o'].append(w)
    return out


def site_holds(state_dir, state, watch, wallets, events, conv, market, now):
    """`holds` of the feed, for both chains. A reading that fails keeps the last one, with its own time."""
    def read(name):
        try:
            return json.loads((Path(state_dir) / 'radar' / name).read_text())
        except (OSError, ValueError):
            return {}
    links, dec = watch.get('links') or {}, dict(state.get('dec') or {})
    since = datetime.fromisoformat(watch['scoresAt']).timestamp()
    top, base = read('top10.json'), read('base.json')
    out = dict(state.get('holds') or {})
    try:
        got = {}
        for chain, live, ev in (('robinhood', top, events), ('base', base, [])):
            rows = [x for x in (live.get('list') or []) + (live.get('rejected') or []) if x.get('token')]
            quotes = {x['token']: (x.get('px'), x.get('liq')) for x in rows}
            tokens = set(links.get(chain) or {}) | set(quotes)
            if chain == 'robinhood':
                quotes |= {t: (float(m['price']) if m.get('price') else None, m.get('liq')) for t, m in market.items()}
                tokens |= {c['token'] for c in conv}
            who = wallets if chain == 'robinhood' else {w for ws in (links.get(chain) or {}).values() for w in ws}
            known = {t: dict(ws) for t, ws in (links.get(chain) or {}).items()}
            for x in rows:                              # and the wallets the scan queue found in a token it accepted (FASE 2)
                for l in x.get('lk') or []:
                    if l.get('a') in who:
                        known.setdefault(x['token'], {}).setdefault(l['a'], 0)
            got |= still_in(chain, known, ev, tokens, who, quotes, dec, since)
        out = {'at': int(now), 't': got}
    except Exception as e:  # noqa: BLE001
        print('balances unread:', str(e)[:120])
    for c in conv:                                     # of the ones that bought in the last 6 hours, how many are still in
        row = (out.get('t') or {}).get(c['token'])
        buyers = set(c.pop('who'))
        if row and now - out.get('at', 0) < 900 and buyers <= {w for w, _ in row['i']} | set(row['o']):
            c['still'] = len(buyers & {w for w, _ in row['i']})
    return out, {t: d for t, d in dec.items() if t in (out.get('t') or {})}


def convergence(events, wallets, now):
    """Two or more watched wallets that bought the same token in the last 6 hours."""
    by_tok = defaultdict(lambda: {'buyers': {}, 'sellers': set(), 'usd': 0.0, 'last': 0})
    for e in events:
        if now - e['at'] > 6 * 3600:
            continue
        t = by_tok[e['token']]
        t['symbol'] = e['symbol']
        if e['side'] == 'buy':
            t['buyers'][e['wallet']] = max(t['buyers'].get(e['wallet'], 0), e['at'])
            t['usd'] += e['usd'] or 0
        else:
            t['sellers'].add(e['wallet'])
        t['last'] = max(t['last'], e['at'])
    conv = [{'token': tok, 'symbol': t['symbol'], 'buyers': len(t['buyers']), 'sellers': len(t['sellers']), 'who': sorted(t['buyers']),
             'scoreSum': round(sum((wallets.get(w) or {}).get('score') or 0 for w in t['buyers']), 1), 'usd': round(t['usd'], 2),
             'lastAt': t['last'], 'status': 'QUARANTINE'} for tok, t in by_tok.items() if len(t['buyers']) >= 2]
    return sorted(conv, key=lambda c: (-c['buyers'], -c['scoreSum']))


def main(state_dir, max_blocks=120_000):
    state_file = Path(state_dir) / 'radar' / 'activity.json'
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    watch = json.loads((ROOT / 'data/nexora_watchlist.json').read_text())
    wallets = {w['address']: w for w in watch['wallets']}
    rot = Path(state_dir) / 'radar' / 'wallets.json'          # the rotation of the map (wallet_rotation.py): who entered is watched too
    rot = json.loads(rot.read_text()) if rot.exists() else {}
    if rot.get('scoresAt') == watch['scoresAt'] and rot.get('rule', 1) == watch.get('rule', 1):
        for x in rot.get('swaps', []):
            wallets.setdefault(x['in']['a'], {'address': x['in']['a'], 'score': x['in']['s']})
    head = rpc.head(CHAIN)
    start = max(state.get('lastBlock', head - 36_000) + 1, head - max_blocks)
    if start > head:
        print('nothing new')
        return
    addrs = sorted(wallets)
    rows = []
    for i in range(0, len(addrs), 300):
        padded = [rpc.pad(a) for a in addrs[i:i + 300]]
        for topics in ([T_TRANSFER, None, padded], [T_TRANSFER, padded]):
            rows += [l for l in rpc.logs(CHAIN, start, head, topics, workers=4) if len(l['topics']) == 3]
    hashes = sorted({l['transactionHash'] for l in rows})
    receipts = dict(zip(hashes, rpc.batch(CHAIN, [('eth_getTransactionReceipt', [h]) for h in hashes], size=40, workers=4)))
    tokens, pools, v4_ids = set(), set(), set()
    for r in receipts.values():
        for g in (r or {}).get('logs', []):
            if g['topics'] and g['topics'][0] == T_TRANSFER:
                tokens.add(g['address'].lower())
            elif g['topics'] and g['topics'][0] in (T_SWAP_V3, T_SWAP_PCS, T_SWAP_V2):
                pools.add(g['address'].lower())
            elif g['topics'] and g['topics'][0] == T_SWAP_V4 and g['address'].lower() == POOL_MANAGER and len(g['topics']) > 1:
                v4_ids.add(g['topics'][1])
    v4 = dict(state.get('v4', {}))
    v4.update(resolve_v4(sorted(v4_ids - set(v4)), head))
    tokens |= {c for pid in v4_ids if pid in v4 for c in v4[pid] if c != NATIVE}
    meta = dict(state.get('meta', {}))
    todo = sorted(t for t in tokens if t not in meta)
    res = rpc.batch(CHAIN, [c for t in todo for c in (('eth_call', [{'to': t, 'data': '0x95d89b41'}, 'latest']),
                                                         ('eth_call', [{'to': t, 'data': '0x313ce567'}, 'latest']))])
    for k, t in enumerate(todo):
        meta[t] = {'sym': decode_str(res[2 * k])[:20], 'dec': int(res[2 * k + 1], 16) if res[2 * k + 1] and len(res[2 * k + 1]) > 2 else 18}
    meta[NATIVE] = {'sym': 'ETH', 'dec': 18}
    pair_res = rpc.batch(CHAIN, [c for p in sorted(pools) for c in (('eth_call', [{'to': p, 'data': '0x0dfe1681'}, 'latest']),
                                                                       ('eth_call', [{'to': p, 'data': '0xd21220a7'}, 'latest']))])
    pairs = {p: [rpc.unpad(pair_res[2 * k]), rpc.unpad(pair_res[2 * k + 1])] for k, p in enumerate(sorted(pools))
             if pair_res[2 * k] and pair_res[2 * k + 1] and len(pair_res[2 * k]) >= 66}
    eth_now = eth_usd() or state.get('ethUsd')
    pricer = WatchPricer(meta, pairs, v4, eth_now)
    quote_like = {WETH, NATIVE} | pricer.stables
    blocks = sorted({int(r['blockNumber'], 16) for r in receipts.values() if r})
    times = rpc.block_times(CHAIN, blocks)
    new = []
    for h, r in receipts.items():
        if not r or r.get('status') != '0x1':
            continue
        signer = r['from'].lower()
        if signer not in wallets:
            continue
        rlogs = [[g['address'].lower(), g['topics'], g['data']] for g in r['logs'] if g['topics'] and g['topics'][0] in KEEP]
        legs = pricer.legs(rlogs)
        traded = {c for leg in legs for c in (leg[0], leg[2])}
        delta = defaultdict(int)
        for addr, topics, data in rlogs:
            if topics[0] != T_TRANSFER or len(topics) != 3:
                continue
            amt = int(data, 16) if data != '0x' else 0
            if rpc.unpad(topics[1]) == signer:
                delta[addr] -= amt
            if rpc.unpad(topics[2]) == signer:
                delta[addr] += amt
        ts = times.get(int(r['blockNumber'], 16))
        for tok, d in delta.items():
            if not d or tok in quote_like or tok not in traded:
                continue
            px = pricer.usd_price(tok, legs, ts)
            qty = abs(d) / 10 ** meta.get(tok, {'dec': 18})['dec']
            new.append({'at': ts, 'block': int(r['blockNumber'], 16), 'tx': h, 'wallet': signer, 'score': wallets[signer].get('score'),
                        'side': 'buy' if d > 0 else 'sell', 'token': tok, 'symbol': meta.get(tok, {}).get('sym', '?'),
                        'qty': qty, 'usd': round(qty * px, 2) if px else None})
    seen = {(e['tx'], e['token'], e['wallet']) for e in state.get('events', [])}
    events = [e for e in new if (e['tx'], e['token'], e['wallet']) not in seen] + state.get('events', [])
    now = time.time()
    events = keep(events, wallets, now)
    # First buy of a token by a wallet, as far as this feed and the 30-day history know.
    known_pos = state.get('known', {})
    for e in sorted(new, key=lambda e: e['at'] or 0):
        k = e['wallet'] + ':' + e['token']
        if e['side'] == 'buy' and k not in known_pos and e['token'][:12] not in watch.get('known', {}).get(e['wallet'], []):
            e['firstBuy'] = True
            known_pos[k] = e['at']
    conv = convergence(events, wallets, now)
    market = {}
    want = sorted({e['token'] for e in events[:120]} | {c['token'] for c in conv})
    for i in range(0, len(want), 30):
        for p in get_json(f'https://api.dexscreener.com/tokens/v1/{CHAIN}/' + ','.join(want[i:i + 30])) or []:
            a = p['baseToken']['address'].lower()
            liq = (p.get('liquidity') or {}).get('usd') or 0
            if a not in market or liq > market[a]['liq']:
                market[a] = {'fdv': p.get('fdv'), 'mcap': p.get('marketCap'), 'liq': liq, 'price': p.get('priceUsd'),
                             'pool': p.get('pairAddress', '').lower(), 'url': p.get('url'), 'created': p.get('pairCreatedAt')}
    conv = conv[:30]
    holds, dec = site_holds(state_dir, state, watch, wallets, events, conv, market, now)
    out = {
        'version': 1, 'chain': CHAIN, 'updatedAt': datetime.fromtimestamp(now, timezone.utc).isoformat(timespec='seconds'),
        'fromBlock': start, 'lastBlock': head, 'ethUsd': eth_now, 'watched': len(wallets), 'watchlistAt': watch['builtAt'],
        'note': 'Observation feed of watched wallets. Not approved, not a buy signal.',
        'events': events, 'convergence': conv, 'market': market, 'holds': holds, 'dec': dec,
        'meta': {k: v for k, v in meta.items() if k in {e['token'] for e in events}},
        'known': {k: v for k, v in known_pos.items() if v and now - v <= 30 * 86400},
        'v4': dict(list(v4.items())[-V4_CACHE:]),
    }
    out['veto'], out['deepWatch'] = deep_veto(state, head, state_dir)
    more, out['deepWatchBase'] = base_veto(out['veto'], dict(state.get('deepWatchBase') or {}), state_dir)
    out['veto'] += more
    state_file.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(f"blocks {start}-{head} logs {len(rows)} txs {len(hashes)} new events {len(new)} convergence {len(conv)}")


if __name__ == '__main__':
    mb = int(sys.argv[sys.argv.index('--max-blocks') + 1]) if '--max-blocks' in sys.argv else 120_000
    main(sys.argv[1], mb)
