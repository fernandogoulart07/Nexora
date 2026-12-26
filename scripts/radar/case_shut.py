#!/usr/bin/env python3
"""The last reading of the cases closed on 26/12/2026 (the owner: "pesquisar o caso, fechar, depois postar no site os casos fechados"):
001 The Boss, 005 The Partner, 003 The Repeat Offender, 004 Clean Hands. On-chain facts and the public quote only: an address is not a person.

Run it right after `case_files.py hub second serial spread` (the rows of the file are then the ones of this reading):
   python3 scripts/radar/case_shut.py → data/research/cases-close-2026-12-26.json (read once; the page and the videos take their numbers from it)

For each case: how many rows the file has, when the last one happened and how long ago that is, what the wallet of the case did in the last
24 hours (transactions it signed: its nonce now and a day before, from the nodes that keep old state), the ETH it holds, and what the tokens
of the file are today on DEX Screener: how many are still listed, how many traded US$ 1,000 or more in 24 hours, and what the one worth most is
worth (whole supply). The "liquidity" DEX Screener shows for a token at the floor of the launchpad is the token itself, so it is not used. Case 004 is one token: its quote and who still holds."""
import json, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rpc
from case_more import STATE
ROOT = Path(__file__).resolve().parents[2]; C = 'robinhood'; OUT = ROOT / 'data/research/cases-close-2026-12-26.json'; TRADE_MIN = 1000; DAY = 864_000
F = {c['id']: c for c in json.loads((ROOT / 'data/nexora_mandy_files.json').read_text())['cases']}
get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1'}), timeout=30).read())


def state(method, params):
    """The same question to the two nodes that keep old state: they must agree."""
    out = []
    for u in STATE:
        for i in range(6):
            try:
                out.append(json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode(), headers=rpc.UA), timeout=20))['result']); break
            except Exception:  # noqa: BLE001
                time.sleep(.5 * (i + 1))
        else:
            raise SystemExit(f'{u} did not answer {method}: run again')
    assert out[0] == out[1], (method, params, out)
    return int(out[0], 16)


def market(tokens):
    """token → [biggest pool in US$, value of the whole supply in US$] (DEX Screener, 30 addresses a call). A token with no pair listed is not in it."""
    out = {}
    for i in range(0, len(tokens), 30):
        for p in get('https://api.dexscreener.com/latest/dex/tokens/' + ','.join(tokens[i:i + 30])).get('pairs') or []:
            t = p['baseToken']['address'].lower()
            if p['chainId'] == C and t in tokens:
                liq = (p.get('liquidity') or {}).get('usd') or 0
                if t not in out or liq > out[t][0]:
                    out[t] = [round(liq), round(p.get('fdv') or 0), p['pairAddress'], round((p.get('volume') or {}).get('h24') or 0)]
        time.sleep(.4)
    return out


head = rpc.head(C) - 20; when = int(rpc.call(C, 'eth_getBlockByNumber', [hex(head), False])['timestamp'], 16)
out = {'note': 'The reading that closes cases 001, 003, 004 and 005. On-chain facts and the public quote only: an address is not a person.', 'at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(when)), 'ts': when, 'block': head,
       'tradedMinUsd24h': TRADE_MIN, 'cases': {}}
for k in ('001', '005', '003'):
    c = F[k]; R = c['rows']; w = c['wallet']; assert when - c['at'] < 3 * 3600, f'case {k} was read {(when - c["at"]) // 60} min ago: run case_files.py first'
    toks = sorted({r['t'] for r in R}); mk = market(toks); alive = [t for t in toks if mk.get(t, [0, 0, 0, 0])[3] >= TRADE_MIN]; top = sorted(mk, key=lambda t: -mk[t][1]); last = max(r['ts'] for r in R)
    n1, n0 = state('eth_getTransactionCount', [w, hex(head)]), state('eth_getTransactionCount', [w, hex(head - DAY)])
    sym = {r['t']: r['s'] for r in R}
    d = {'kind': c['kind'], 'wallet': w, 'rows': len(R), 'devs': len({r['dev'] for r in R}), 'first': min(r['ts'] for r in R), 'last': last, 'quietHours': round((when - last) / 3600, 1),
         'walletEth': round(state('eth_getBalance', [w, hex(head)]) / 1e18, 4), 'walletNonce': n1, 'walletTx24h': n1 - n0,
         'tokens': len(toks), 'listed': len(mk), 'traded': len(alive), 'topCapUsd': mk[top[0]][1] if top else 0, 'volume24hUsd': sum(v[3] for v in mk.values()), 'best': [[sym[t], t, mk[t][1], mk[t][3]] for t in top[:3]]}
    if k == '001':
        d['money'] = c['money']; d['soldWithin60s'] = sum(1 for r in R if r['ss'] is not None and r['ss'] <= 60); d['sold'] = sum(1 for r in R if r['ss'] is not None); d['maxSeconds'] = max(r['ss'] for r in R if r['ss'] is not None)
        d['paidByIt'] = sum(1 for r in R if r['path']); d['changeBack'] = sum(1 for r in R if r['back'])
    if k == '005':
        d['roles'] = {'paid': sum(1 for r in R if r['role'] == 'paid'), 'buy': sum(1 for r in R if r['buy']), 'bag': sum(1 for r in R if r['role'] == 'bag')}      # buy: every token of the Boss it bought, the ones it paid for too
    if k == '003':
        d['soldAll'] = sum(1 for r in R if r['got'] > 0 and r['sold'] >= .99 * r['got']); d['within60s'] = sum(1 for r in R if r['se'] is not None and r['se'] <= 60); d['ethSpent'] = round(sum(r['eth'] for r in R), 4)
        assert d['soldAll'] == len(R), 'the page says: he kept none'
    out['cases'][k] = d; print(k, json.dumps(d))
c = F['004']; R = c['rows']; t = c['token']; assert when - c['at'] < 3 * 3600; mk = market([t])[t]; S = [r for r in R if r['sold'] > 0]; left = [r for r in R if not r['sold'] > 0]
p = next(p for p in get('https://api.dexscreener.com/latest/dex/tokens/' + t)['pairs'] if p['pairAddress'] == mk[2])
out['cases']['004'] = d = {'kind': 'spread', 'token': t, 'symbol': c['s'], 'dev': c['dev'], 'launch': c['ts'], 'devSales': c['devSold'], 'devPctNow': c['devNow'], 'devGotPct': c['got'], 'addresses': len(R), 'passedPct': round(sum(r['pct'] for r in R), 4),
                           'sold': len(S), 'soldToZero': sum(1 for r in S if r['now'] < .01), 'soldEth': round(sum(r.get('eth') or 0 for r in S), 3), 'throughBridge': sum(1 for r in S if r.get('bridge')), 'lastSale': c['ts'] + max(r['ss'] for r in S),
                           'quietHours': round((when - c['ts'] - max(r['ss'] for r in S)) / 3600, 1), 'neverSold': len(left), 'neverSoldPct': round(sum(r['now'] for r in left), 4), 'stillHeldPct': round(sum(r['now'] for r in R), 4),
                           'market': {'source': 'DEX Screener, main pool ' + mk[2], 'capUsd': mk[1], 'poolLiquidityUsd': mk[0], 'volume24hUsd': mk[3], 'change24hPct': (p.get('priceChange') or {}).get('h24'), 'buys24h': p['txns']['h24']['buys'], 'sells24h': p['txns']['h24']['sells']}}
assert d['devSales'] == 0 and d['devPctNow'] == 0, 'the page says: the dev never sold and holds nothing'
print('004', json.dumps(d)); OUT.write_text(json.dumps(out, indent=1) + '\n')
