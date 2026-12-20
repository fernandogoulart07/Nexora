#!/usr/bin/env python3
"""Dados reais do caso para o vídeo: lê o grupo novo da NEXORA CABALS e as notas das carteiras → work/data.json.
uso: python3 case_data.py CABALA-HOOD-1XX [ESCANEADAS]"""
import json, math, random, sys, urllib.request
from collections import Counter
ROOT = '/home/user/Nexora/data/'
gid = sys.argv[1]
import os
G = next(g for g in json.load(open(os.environ.get('CASE_GROUPS', ROOT + 'nexora_cabals_robinhood.json')))['groups'] if g['group_id'] == gid)
S = json.load(open(ROOT + 'nexora_wallet_scores.json'))
by = {w['address']: w for w in S['wallets']}
mem = [m['address'] for m in G['members']]
# trilhas = tokens comprados pelo maior número de membros (ordem do grupo)
cnt = Counter(p['token_address'] for m in G['members'] for p in m['positions'])
lanes = [t for t, _ in cnt.most_common(6)]
sym = {p['token_address']: p['token'] for m in G['members'] for p in m['positions']}
ts = {(m['address'], p['token_address']): p['first_buy_ts'] for m in G['members'] for p in m['positions']}
rows = mem[:26]


def rpc_batch(calls, size=8):
    """eth_getTransactionReceipt em lotes pequenos, esperando quando o RPC pede (429)"""
    import time
    out = {}
    for i in range(0, len(calls), size):
        part = calls[i:i + size]
        for k in range(8):
            try:
                q = urllib.request.Request('https://rpc.mainnet.chain.robinhood.com', data=json.dumps(
                    [{'jsonrpc': '2.0', 'id': j, 'method': 'eth_getTransactionReceipt', 'params': [tx]} for j, tx in part]).encode(),
                    headers={'Content-Type': 'application/json', 'User-Agent': 'nexora-research/0.1'})
                for x in json.load(urllib.request.urlopen(q, timeout=60)):
                    if x.get('result'):
                        out[x['id']] = int(x['result']['blockNumber'], 16)
                break
            except Exception:
                time.sleep(2 + 2 * k)
        time.sleep(.4)
    return out


tx_of = {}
for a in rows:
    for p in by[a].get('positions') or []:
        if p['token'] in lanes and p.get('firstTx'):
            tx_of[(a, p['token'])] = p['firstTx']
keys = [k for k in tx_of if k[0] in rows]
got = rpc_batch([(i, tx_of[k]) for i, k in enumerate(keys)])
blk = {k: got[i] for i, k in enumerate(keys) if i in got}


def lane(t):
    """'same' = as carteiras que compraram no MESMO BLOCO (o maior grupo dessa trilha), lido do recibo de cada compra"""
    xs = {a: ts[(a, t)] for a in rows if (a, t) in ts}
    lo = min(xs.values()); hi = max(xs.values())
    span = max(1, hi - lo)
    fx = lambda v: .08 + .84 * math.log1p(v - lo) / math.log1p(span)
    groups = Counter(blk[(a, t)] for a in rows if (a, t) in blk)
    b0, nb = groups.most_common(1)[0]
    same = [r for r, a in enumerate(rows) if blk.get((a, t)) == b0]
    t0 = min(xs[rows[r]] for r in same); t1 = max(xs[rows[r]] for r in same)
    band = [fx(t0) - .035, fx(t1 + 1) + .035]
    return dict(sym=sym[t][:10], pts=[[r, round(fx(xs[a]), 4)] for r, a in enumerate(rows) if a in xs], same=same,
                band=[round(b, 4) for b in band], block=b0, nb=nb, n=len(xs))


ALL = [lane(t) for t in lanes]
SKIP = set(os.environ.get("SKIP_LANES", "").lower().split(","))   # símbolos que não ficam bem num vídeo (ex.: hacked)
L = sorted((l for l in ALL if l["sym"].lower() not in SKIP), key=lambda l: -l["nb"])[:3]
print("mesmo bloco por trilha:", [(l["sym"], l["nb"]) for l in ALL])
# quantas carteiras entraram no mesmo segundo em 3 ou mais tokens
hits = Counter()
for t in lanes:
    xs = {a: ts[(a, t)] for a in mem if (a, t) in ts}
    if not xs:
        continue
    for v, n in Counter(xs.values()).items():
        if n >= 2:
            for a, x in xs.items():
                if abs(x - v) <= 1:
                    hits[a] += 1
sync_n = sum(1 for a in mem if hits[a] >= 3)


def rpc(method, params):
    q = urllib.request.Request('https://rpc.mainnet.chain.robinhood.com', data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode(),
                               headers={'Content-Type': 'application/json', 'User-Agent': 'nexora-research/0.1'})
    return json.load(urllib.request.urlopen(q, timeout=30))['result']


block = L[0]['block']          # o bloco das três fichas: as melhores notas do maior grupo no mesmo bloco
br = lambda v: f'{v:,.1f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
usd = lambda v: ('+' if v >= 0 else '−') + 'US$ ' + (f'{abs(v) / 1000:.1f}'.replace('.', ',') + ' mil' if abs(v) >= 1000 else f'{abs(v):.0f}')
sus = []
for a in sorted((rows[r] for r in L[0]['same']), key=lambda a: -(by[a].get('score') or 0))[:3]:
    w = by[a]; st = w.get('stats') or {}
    tok = L[0]['sym']
    sus.append(dict(addr=a[:6] + '…' + a[-4:], score=br(w.get('score') or 0), pnl=usd(st.get('realized_pnl_usd') or 0),
                    win=f"{round(100 * (st.get('win_rate') or 0))}%", early=f"+{round(st.get('entry_delay_min') or 0)} MIN", tok='$' + tok[:10]))
random.seed(4663)
bub = []
while len(bub) < 46:
    x, y, r = random.uniform(110, 970), random.uniform(330, 1150), random.uniform(32, 60)
    if all((x - q['x']) ** 2 + (y - q['y']) ** 2 > (r + q['r'] + 12) ** 2 for q in bub):
        bub.append(dict(x=round(x), y=round(y), r=round(r), c=0, e=int(random.random() < .2), d=0))
for q in random.sample(bub, min(16, max(6, len(G['offMap'])))):
    q['c'] = 1; q['d'] = round(random.random(), 3)
scanned = int(sys.argv[2]) if len(sys.argv) > 2 else sum(1 for w in S['wallets'] if 'contract' not in ' '.join(w.get('reasons') or []).lower())
data = dict(caseId=gid, caseWallets=G['size'], caseTokens=len(lanes), offMap=len(G['offMap']), syncN=sync_n, block=block, gapText='< 1 s',
            rows=len(rows), lanes=L, map=bub, suspects=sus, scanned=scanned, type=G['type'], tokens=G['token'],
            newCases=int(os.environ.get('NEW_CASES', 61)), firstCase=int(os.environ.get('FIRST_CASE', 102)))
json.dump(data, open('work/data.json', 'w'), ensure_ascii=False)
print(json.dumps({k: v for k, v in data.items() if k not in ('map', 'lanes')}, ensure_ascii=False))
print('trilhas:', [(l['sym'], l['n'], len(l['same'])) for l in L])
