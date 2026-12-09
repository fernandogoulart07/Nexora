"""Separa por rede os grupos de cabala detectados pelo score_trades.py (NEXORA CABALS multirrede, 09/12/2026).

O score_trades.py é rodado numa pasta à parte, só com as redes novas, para não mexer na lista principal do site:
    cd PASTA && python3 .../trades_scan.py robinhood,base 30 robinhood=70,base=60
    NEXORA_DATA=PASTA/data NEXORA_FOCUS=robinhood python3 .../score_trades.py
    python3 .../cabal_chains.py PASTA            (grava data/nexora_cabals_<rede>.json)
Depois: cabal_evidence.py --chain robinhood|base e o build do site.

- Cada grupo fica na rede da maioria das compras dos membros (as redes EVM usam os mesmos endereços).
- Números por rede: CABALA-HOOD-001, CABALA-BASE-001 (a Elysium continua CABALA-001).
- Cada membro leva as compras registradas nos trades públicos (positions), usadas pela página quando a blockchain
  não traz a carteira.
"""
import collections, json, os, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else '.'
DATA = os.environ.get('NEXORA_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data'))
PREFIX = {'robinhood': 'CABALA-HOOD-', 'base': 'CABALA-BASE-'}

G = json.load(open(os.path.join(SRC, 'data', 'nexora_cabals.json')))
led = json.load(open(os.path.join(SRC, 'trades_ledger.json')))
P = json.load(open(os.path.join(SRC, 'trades_raw.json')))['pools']

out = collections.defaultdict(list)
for g in G['groups']:
    votes = collections.Counter()
    for m in g['members']:
        for key, r in led.get(m['address'], {}).items():
            if r.get('buy_usd', 0) >= 20:
                votes[key.split(':', 1)[0]] += 1
    chain = votes.most_common(1)[0][0] if votes else g['chain'][0]
    if chain not in PREFIX:
        continue
    for m in g['members']:
        pos = []
        for key, r in led.get(m['address'], {}).items():
            net, tok = key.split(':', 1)
            if net != chain or not r.get('first') or r.get('buy_usd', 0) < 20:
                continue
            pos.append(dict(token=P[key]['sym'], token_address=tok, bought_usd=round(r['buy_usd'], 2),
                            realized_usd=round(r['sell_usd'], 2), multiple=round(r['mult'], 2) if r.get('mult') else None,
                            first_buy_ts=int(r['first'])))
        m['positions'] = sorted(pos, key=lambda x: x['first_buy_ts'])
    g['chain'] = [chain]
    out[chain].append(g)

for chain, gs in out.items():
    for i, g in enumerate(gs, 1):
        g['group_id'] = f'{PREFIX[chain]}{i:03d}'
        g['rank'] = i
        g['principal']['cabal_id'] = g['group_id']
    meta = {k: G[k] for k in ('generated_at', 'source', 'method') if k in G}
    json.dump(dict(meta, chains=[chain], focus=chain, list='cabalas', groups=gs),
              open(os.path.join(DATA, f'nexora_cabals_{chain}.json'), 'w'), indent=1, ensure_ascii=False)
    print(chain, len(gs), 'grupos ·', sum(g['size'] for g in gs), 'carteiras')
