"""Dados 100% fictícios para a cópia local do site (vídeo DEMO-01). Nenhum endereço, token ou número real.
Uso: python3 demo_data.py PASTA_DATA  (sobrescreve nexora_wallets/tokens/holdings/cabals nessa pasta)"""
import hashlib, json, math, os, random, sys
OUT = sys.argv[1]
NOW = 1796160659
H = 3600; D = 86400
R = random.Random(20261212)
def addr(tag): return '0x' + hashlib.sha256(('nexora-demo:' + tag).encode()).hexdigest()[:40]
CHAIN = 'robinhood'
# ---- tokens: DEMO-01 (o do vídeo) + DEMO-02..DEMO-24 (enchimento)
toks = {}
def mk_tok(i, created, fdv, liq, price, vol, chg):
    sym = f'DEMO-{i:02d}'; a = addr('token-' + sym)
    toks[a] = dict(chain=CHAIN, address=a, symbol=sym, name=sym + ' (fictional)', pool=addr('pool-' + sym), dex='demo',
                   created_ts=int(created), fdv_usd=int(fdv), liquidity_usd=int(liq), price_usd=price, volume_24h_usd=int(vol), change_24h_pct=chg)
    return a
T1 = mk_tok(1, NOW - 2.8 * D, 1_420_000, 132_000, 0.0142, 9_400, 0.6)
FILL = [mk_tok(i, NOW - R.uniform(4, 60) * D, R.uniform(40e3, 900e3), R.uniform(3e3, 40e3), R.uniform(1e-5, 0.05), R.uniform(500, 40e3), round(R.uniform(-12, 14), 1))
        for i in range(2, 25)]
# ---- 50 carteiras: pontos decrescentes; as três do DEMO-01 são a #1, #2 e #4
pts = sorted([round(5.4 * math.exp(-0.075 * k) * R.uniform(.96, 1.04), 3) for k in range(50)], reverse=True)
pts[0], pts[1], pts[3] = 5.62, 5.21, 4.47
pts = sorted(pts, reverse=True)
DEMO_RANKS = {0: (0.8, 8420, 1.018), 1: (6.2, 6150, 1.009), 3: (11.6, 3980, 0.994)}   # índice: (horas após o lançamento, US$, múltiplo)
wallets, hold, traded = [], {}, {}
for k in range(50):
    a = addr(f'wallet-{k:02d}'); positions = []; H_ = []; TR = []
    if k in DEMO_RANKS:
        hl, val, mult = DEMO_RANKS[k]; ts = toks[T1]['created_ts'] + hl * H
        positions.append(dict(token='DEMO-01', token_address=T1, chain=CHAIN, bought_usd=round(val / mult, 2), realized_usd=0, holding_usd=val,
                              multiple=mult, entry_fdv_usd=int(1_420_000 / mult), hours_after_launch=hl, first_buy_ts=int(ts)))
        H_.append(dict(token=T1, symbol='DEMO-01', amount=val / 0.0142, value_usd=val, first_in_ts=int(ts), hours_after_launch=hl, transfers_in=2, transfers_out=0))
        others = []
        # outras posições fixas (mesmo peso aproximado no sinal: o peso do site usa o PnL estimado de cada carteira)
        for i, val, mult, held in {0: [(4, 1900, 1.30, 1), (7, 1250, 1.12, 1), (12, 3728, 2.4, 0)], 1: [(7, 980, 1.12, 1), (11, 640, 1.2, 1), (17, 2445, 2.4, 0)],
                                    3: [(15, 1300, 1.25, 1), (20, 2196, 2.4, 0)]}[k]:
            t = FILL[i - 2]; T = toks[t]; hl2 = round(R.uniform(0.5, 20), 2); ts2 = T['created_ts'] + hl2 * H
            b = val / mult if held else val
            positions.append(dict(token=T['symbol'], token_address=t, chain=CHAIN, bought_usd=round(b, 2), realized_usd=0 if held else round(b * mult, 2),
                                  holding_usd=val if held else 0, multiple=mult, entry_fdv_usd=int(T['fdv_usd'] / mult), hours_after_launch=hl2, first_buy_ts=int(ts2)))
            if held: H_.append(dict(token=t, symbol=T['symbol'], amount=val / T['price_usd'], value_usd=val, first_in_ts=int(ts2), hours_after_launch=hl2, transfers_in=1, transfers_out=0))
            else: TR.append(dict(token=t, symbol=T['symbol'], last_ts=int(NOW - R.uniform(5, 9) * D), first_in_ts=int(ts2), hours_after_launch=hl2, transfers_in=1, transfers_out=1))
    else:
        others = [(R.randrange(2, 25), R.uniform(60, 2600)) for _ in range(R.choice([1, 2, 2, 3]))]
    for i, val in others:
        t = FILL[i - 2]; T = toks[t]; hl = round(R.uniform(0.3, 40), 2); ts = min(NOW - 3 * H, T['created_ts'] + hl * H); mult = round(R.uniform(.7, 2.6), 2)
        if any(p['token_address'] == t for p in positions): continue
        held = R.random() < .55 or k in DEMO_RANKS
        positions.append(dict(token=T['symbol'], token_address=t, chain=CHAIN, bought_usd=round(val / mult, 2), realized_usd=0 if held else round(val, 2),
                              holding_usd=round(val, 2) if held else 0, multiple=mult, entry_fdv_usd=int(T['fdv_usd'] / mult), hours_after_launch=hl, first_buy_ts=int(ts)))
        if held: H_.append(dict(token=t, symbol=T['symbol'], amount=val / T['price_usd'], value_usd=round(val, 2), first_in_ts=int(ts), hours_after_launch=hl, transfers_in=1, transfers_out=0))
        else: TR.append(dict(token=t, symbol=T['symbol'], last_ts=int(min(NOW - H, ts + R.uniform(1, 30) * H)), first_in_ts=int(ts), hours_after_launch=hl, transfers_in=1, transfers_out=1))
    best = max(positions, key=lambda p: p['multiple'])
    wallets.append(dict(rank=k + 1, address=a, chain=CHAIN, points=pts[k], best_token=best['token'], best_token_address=best['token_address'],
                        best_multiple=round(R.uniform(2.4, 6.8) if k in DEMO_RANKS else best['multiple'], 1), entry_fdv_usd=best['entry_fdv_usd'],
                        bought_usd=round(sum(p['bought_usd'] for p in positions), 2), realized_usd=round(sum(p['realized_usd'] for p in positions), 2),
                        holding_usd=round(sum(p['holding_usd'] for p in positions), 2), hours_after_launch=min(p['hours_after_launch'] for p in positions),
                        tokens_traded=len(positions), winning_tokens=sum(p['multiple'] > 1 for p in positions), tx_count=R.randrange(18, 900), positions=positions))
    if H_: hold[a] = H_
    if TR: traded[a] = TR
meta = dict(generated_at=NOW, source='FICTIONAL DEMO DATA (video DEMO-01)', chains=[CHAIN], focus=CHAIN, method='demo', list='demo')
json.dump(dict(meta, wallets=wallets), open(os.path.join(OUT, 'nexora_wallets.json'), 'w'), indent=1)
json.dump(dict(meta, tokens=list(toks.values())), open(os.path.join(OUT, 'nexora_tokens.json'), 'w'), indent=1)
htoks = {a: dict(sym=t['symbol'], name=t['name'], price=t['price_usd'], fdv=t['fdv_usd'], liq=t['liquidity_usd'], created=t['created_ts'], chg24=t['change_24h_pct'],
                 pair=t['pool'], url='', vol24=t['volume_24h_usd'], address=a, chain=CHAIN) for a, t in toks.items()}
json.dump(dict(generated_at=NOW, source='FICTIONAL DEMO DATA', min_position_usd=20, wallets=hold, traded=traded, tokens=htoks), open(os.path.join(OUT, 'nexora_holdings.json'), 'w'), indent=1)
json.dump(dict(generated_at=NOW, groups=[]), open(os.path.join(OUT, 'nexora_cabals.json'), 'w'))
print('ok', len(wallets), 'wallets', len(toks), 'tokens; DEMO-01 =', T1, '; demo wallets:', [wallets[k]['address'][:8] for k in DEMO_RANKS])
