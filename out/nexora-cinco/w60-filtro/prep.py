"""Dados da camada do filtro (filtro.js) a partir da rodada real do radar (data/nexora_token_radar.json) → filtro_data.json.
Etapas na ordem do vídeo: 1 = mercado, 2 = contrato e robôs, 3 = dev; 0 = passou. Cada token reprovado leva o 1º motivo
da etapa em que caiu (os códigos do token_gate.py; o texto curto de cada um fica no filtro.js, em PT e EN)."""
import json, os, random
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, '..', '..', '..')
d = json.load(open(os.path.join(R, 'data', 'nexora_token_radar.json')))
ST = {1: 'NO_BUYS_LAST_60_MIN VOLUME_6H_LOW VOLUME_24H_LOW LOW_ACTIVITY_6H VALUATION_BELOW_MIN LIQUIDITY_TO_VALUATION_LOW '
         'LIQUIDITY_BELOW_MIN PRICE_COLLAPSE NO_VALUATION DRAWDOWN_ABOVE_MAX'.split(),
      2: 'TRANSFER_PAUSABLE UPGRADEABLE_PROXY CREATOR_MADE_HONEYPOTS BLACKLIST MINTABLE_BY_OWNER TAX_MODIFIABLE '
         'WASH_TRADING FEW_TRADERS FEW_INDEPENDENT_SELLERS'.split(),
      3: 'DEV_SOLD DEV_SHARED_DEPLOYER DEV_CONTROLS_LIQUIDITY'.split()}
toks, rank = [], 0
for t in d['tokens']:
    rs = [r.split(':')[0] for r in t['gateReasons']]
    st = next((s for s in (1, 2, 3) if any(r in ST[s] for r in rs)), 0)
    assert st or not rs, rs
    why = next((r for r in rs if r in ST[st]), '') if st else ''
    if not st: rank += 1
    toks.append(dict(s=t['symbol'].lstrip('$')[:10], st=st, why=why, rk=rank if not st else 0))
random.Random(19122026).shuffle(toks)
cnt = {s: sum(1 for t in toks if t['st'] == s) for s in (0, 1, 2, 3)}
left = [len(toks)]
for s in (1, 2, 3): left.append(left[-1] - cnt[s])
out = dict(at=d['observedAt'], n=len(toks), pass_=cnt[0], left=left, wallets=1122, kept=d['keptWallets'], toks=toks)
json.dump(out, open(os.path.join(D, 'filtro_data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(out['at'], 'tokens', len(toks), 'por etapa', cnt, 'sobram', left, 'carteiras', out['wallets'], '→', out['kept'])
print('top 12:', [t['s'] for t in sorted([t for t in toks if t['rk']], key=lambda t: t['rk'])[:12]])
