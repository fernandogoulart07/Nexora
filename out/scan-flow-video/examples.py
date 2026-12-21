"""Exemplos reais da fila animada do vídeo "copie o CA" → data/examples.json (o rec.js lê daqui).
Tokens: o estado do TOP 10 AO VIVO (radar/top10.json e radar/top10_work.json do branch nexora-radar-state) para os aprovados e
para os reprovados com motivo; data/nexora_dev_cases.json para o $NYSE (o dev vendeu). Carteiras: data/nexora_wallet_scores.json.
Os motivos são os mesmos textos que o site mostra (REASON em scripts/scan_queue.js); nenhum peso, fórmula ou corte do método.
Uso: python3 examples.py TOP10.json TOP10_WORK.json
     (o vídeo de 21/12/2026 usou data/top10_snapshot.json e data/top10_work_snapshot.json: o estado de 21/12 14:44 UTC, enxuto)"""
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(D, '..', '..'))
top = json.load(open(sys.argv[1])); work = json.load(open(sys.argv[2]))
src = open(os.path.join(ROOT, 'scripts', 'scan_queue.js'), encoding='utf-8').read()
REASON = {k: en for k, en in re.findall(r'(\w+): \["[^"]*", "([^"]*)"\]', src)}
short = lambda a: a[:6] + '…' + a[-4:]
TOK_CHECKS = ['MARKET', 'CONTRACT', 'REAL SELLERS', 'DEV', 'SIDE WALLETS']
FAIL = {'DEV_SIDE_WALLET_SOLD': 4, 'DEV_SIBLING_SOLD': 4, 'DEV_CONTROLS_LIQUIDITY': 3, 'DEV_SOLD': 3, 'MINTABLE_BY_OWNER': 1,
        'TRANSFER_PAUSABLE': 1, 'DRAWDOWN_ABOVE_MAX': 0}
WAL_CHECKS = ['TRADE HISTORY', 'BOT CHECK', 'PROFIT', 'INDEPENDENCE']
WFAIL = {'BOT_HIGH_FREQUENCY': 1, 'NET_LOSS_LOW_WIN_RATE': 2, 'HEAVY_LOSSES': 2, 'SHARED_FUNDING_GROUP': 3, 'SYNCHRONIZED_ENTRIES': 3}

live = {x['sym'].lstrip('$'): x for x in top['list']}
rej = {v['sym']: (ca, v) for ca, v in work['tokens'].items() if v.get('st') == 'REJECTED'}
cases = {c['sym']: c for c in json.load(open(os.path.join(ROOT, 'data', 'nexora_dev_cases.json')))['cases']}


def bad_token(sym, code, ca=None):
    if ca is None: ca, v = rej[sym]; assert code in v['why'], (sym, v['why'])
    r = REASON[code].upper()
    return {'kind': 'TOKEN', 'lab': '$' + sym, 'ad': short(ca), 'ok': False, 'fail': FAIL[code], 'why': r, 'vd': r, 'code': code, 'ca': ca}


def good_token(sym, what):
    x = live[sym]; g = x['g']; assert g['dev'] == 'CLEAN', sym
    n = {'sellers': f"{g['sl']} REAL SELLERS IN 24H", 'buys': f"{x['buys1']} BUYS IN THE LAST HOUR", 'holders': f"{g['hc']} HOLDERS",
         'burns': f"DEV BURNED TOKENS ({g['bn']}×)"}[what]
    return {'kind': 'TOKEN', 'lab': '$' + sym, 'ad': short(x['token']), 'ok': True, 'why': 'DEV NEVER SOLD · ' + n, 'vd': 'DEV NEVER SOLD', 'ca': x['token']}


hr = cases['HRGL']; ny = cases['NYSE']
tokens = [bad_token('HRGL', 'DEV_SIDE_WALLET_SOLD', hr['token']), good_token('GRNT', 'sellers'), bad_token('GATE', 'DEV_CONTROLS_LIQUIDITY'),
          good_token('CUBS', 'buys'), bad_token('NYSE', 'DEV_SOLD', ny['token']), good_token('OMEGA', 'holders'),
          bad_token('LAPTOP', 'MINTABLE_BY_OWNER'), good_token('MOBYLAH', 'burns')]

S = {w['address'].lower(): w for w in json.load(open(os.path.join(ROOT, 'data', 'nexora_wallet_scores.json')))['wallets']}


def wallet(addr):
    w = S[addr]; st = w['stats']; codes = [r.split(':')[0] for r in (w.get('reasons') or [])]
    if w['status'] == 'WATCHLIST' and not codes:
        why = f"{st['wins']} OF {st['closed']} CLOSED IN PROFIT · +${st['realized_pnl_usd']:,.0f} REALIZED"
        return {'kind': 'WALLET', 'lab': short(addr), 'ad': 'ROBINHOOD CHAIN', 'ok': True, 'why': why, 'vd': f"NEXORA SCORE {w['score']:.1f}", 'addr': addr}
    assert w['status'] == 'REJECTED', addr
    c = codes[0]; r = REASON[c].upper()
    extra = {'BOT_HIGH_FREQUENCY': f"{w['trades7d']} TRADES IN 7 DAYS", 'NET_LOSS_LOW_WIN_RATE': f"{st['wins']} OF {st['closed']} WINS",
             'SHARED_FUNDING_GROUP': 'ENTRIES SYNCED' if 'SYNCHRONIZED_ENTRIES' in codes else ''}.get(c, '')
    return {'kind': 'WALLET', 'lab': short(addr), 'ad': 'ROBINHOOD CHAIN', 'ok': False, 'fail': WFAIL[c], 'why': r + (' · ' + extra if extra else ''),
            'vd': r, 'codes': codes, 'addr': addr}


wallets = [wallet(a) for a in ['0xee190b5beb2703a8087a02fab90bc9ce17b4ca76', '0xe6d48a2da6107f3e0ed72191072a25236f575994',
                                '0x0f10c8d1f648fea73aea2768b4f1672f721108a3', '0x7b94cbc3a2d6eb1f32ca261156b1fbdc287aedd7',
                                '0x987a2098ca0e2fb767a252a339fae2af4b680956', '0xdba430f09eaad803bfd365446c1e6ba0f75d4a16']]
on = live['OVRD']
out = {'source': {'top10At': top.get('updatedAt'), 'walletsAt': json.load(open(os.path.join(ROOT, 'data', 'nexora_wallet_scores.json'))).get('observedAt')},
       'onSite': {'sym': '$OVRD', 'address': on['token']}, 'tokChecks': TOK_CHECKS, 'walChecks': WAL_CHECKS, 'tokens': tokens, 'wallets': wallets,
       'good': ['DEV NEVER SOLD', 'REAL SELLERS, NOT BOTS', 'FRESH BUYS IN THE LAST HOUR', 'WALLET CLOSES IN PROFIT', '30 DAYS OF REAL TRADES'],
       'bad': ['DEV SOLD, EVEN VIA A SIDE WALLET', 'DEV CAN PULL THE LIQUIDITY', 'OWNER CAN MINT OR PAUSE', 'BOT-SPEED TRADING', 'SAME FUNDER, SYNCED ENTRIES']}
json.dump(out, open(os.path.join(D, 'data', 'examples.json'), 'w'), indent=1, ensure_ascii=False)
for x in tokens + wallets: print(('✓' if x['ok'] else '✕'), x['lab'], '|', x['why'], '|', x['vd'])
print(out['source'])
