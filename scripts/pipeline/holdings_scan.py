"""Saldo atual de tokens das wallets da lista principal (Elysium), direto da blockchain.

1. Transferências (entrada e saída) de todas as wallets desde o início da rede, via eth_getLogs no RPC oficial
2. Saldo atual de cada token (balanceOf) e casas decimais
3. Preço, FDV, liquidez e data do par pelo DexScreener
4. Mantém só posições >= US$ 20 em tokens com liquidez real (sem poeira/airdrop/spam), sem stablecoins e WHYPE

Saída: ../../data/nexora_holdings.json
Uso (dentro de scripts/pipeline): python3 holdings_scan.py
"""
import json, os, time, urllib.request, urllib.error, collections

DATA = os.environ.get('NEXORA_DATA', '../../data')
RPC = os.environ.get('ELYSIUM_RPC', 'https://rpc.elysium.kinetiq.xyz')
UA = {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}
T = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
MIN_USD = 20
MIN_LIQ = 1000
SKIP_SYMBOLS = {'USDC', 'USDT', 'USDT0', 'USD₮0', 'USDE', 'USDH', 'DAI', 'USDG', 'FEUSD', 'USDHL'}  # stablecoins: nunca
MAJORS = {'WHYPE', 'HYPE', 'KNTQ'}  # ativos grandes da rede: só posições grandes
MAJOR_MIN_USD = 1000
ROUTE = {'WHYPE', 'HYPE', 'KNTQ', 'MONTRA'}  # usados como ponte nas trocas: não contam como 'negociado'
is_stable = lambda sym: 'USD' in sym.upper() or sym.upper() in SKIP_SYMBOLS
CHUNK = 1_000_000


def post(payload, tries=6):
    for i in range(tries):
        try:
            r = urllib.request.Request(RPC, data=json.dumps(payload).encode(), headers=UA)
            return json.load(urllib.request.urlopen(r, timeout=90))
        except Exception as e:
            err = e
            time.sleep(2 + 2 * i)
    raise RuntimeError(f'RPC falhou: {err}')


def rpc(m, p):
    r = post({'jsonrpc': '2.0', 'id': 1, 'method': m, 'params': p})
    if 'error' in r:
        raise RuntimeError(str(r['error']))
    return r['result']


def batch(calls, size=8, pause=0.6, rounds=8):
    """lote pequeno com novas tentativas para itens que voltarem com limite de ritmo"""
    res = [None] * len(calls)
    todo = list(range(len(calls)))
    for rnd in range(rounds):
        nxt = []
        for i in range(0, len(todo), size):
            idx = todo[i:i + size]
            r = post([{'jsonrpc': '2.0', 'id': j, 'method': calls[j][0], 'params': calls[j][1]} for j in idx])
            r = r if isinstance(r, list) else [r]
            got = {x.get('id'): x for x in r}
            for j in idx:
                x = got.get(j, {})
                if 'result' in x:
                    res[j] = x['result']
                else:
                    nxt.append(j)
            time.sleep(pause)
        if not nxt:
            break
        todo = nxt
        time.sleep(3 + 3 * rnd)
    return res


def logs(topics, fb, tb):
    res, s, step = [], fb, tb - fb + 1
    while s <= tb:
        e = min(tb, s + step - 1)
        try:
            res += rpc('eth_getLogs', [{'fromBlock': hex(s), 'toBlock': hex(e), 'topics': topics}])
            s = e + 1
        except RuntimeError:
            if step <= 1000:
                raise
            step //= 4
    return res


def main():
    wallets = [w['address'].lower() for w in json.load(open(f'{DATA}/nexora_wallets.json'))['wallets']]
    pad = ['0x' + '0' * 24 + a[2:] for a in wallets]
    head = int(rpc('eth_blockNumber', []), 16)
    anchors = {}
    for b in list(range(0, head, CHUNK)) + [head]:
        anchors[b] = int(rpc('eth_getBlockByNumber', [hex(b), False])['timestamp'], 16)
    ab = sorted(anchors)
    def bts(b):
        for i in range(len(ab) - 1):
            if ab[i] <= b <= ab[i + 1]:
                b0, b1 = ab[i], ab[i + 1]
                return anchors[b0] + (b - b0) * (anchors[b1] - anchors[b0]) / max(1, b1 - b0)
        return anchors[ab[-1]]

    agg = collections.defaultdict(lambda: dict(inn=0, out=0, first_in=None, n_in=0, n_out=0, last=0))
    for s in range(0, head + 1, CHUNK):
        e = min(head, s + CHUNK - 1)
        for direction, topics in (('in', [T, None, pad]), ('out', [T, pad])):
            for x in logs(topics, s, e):
                if len(x['topics']) < 3 or x['data'] in ('0x', ''):
                    continue
                v = int(x['data'][:66], 16)
                tok = x['address'].lower()
                w = ('0x' + x['topics'][2 if direction == 'in' else 1][-40:]).lower()
                r = agg[(w, tok)]
                r['last'] = max(r['last'], int(x['blockNumber'], 16))
                if direction == 'in':
                    r['inn'] += v; r['n_in'] += 1
                    b = int(x['blockNumber'], 16)
                    if r['first_in'] is None or b < r['first_in']:
                        r['first_in'] = b
                else:
                    r['out'] += v; r['n_out'] += 1
        print(f'blocos {s:,}-{e:,}: pares wallet/token {len(agg):,}', flush=True)

    # saldo pelas transferências (entradas - saídas); confirmado no contrato só para as posições finais
    pairs = [k for k, r in agg.items() if r['inn'] - r['out'] > 0]
    held_toks = sorted({t for (_, t), r in agg.items() if r['inn'] > 0})  # todos os tokens tocados (preço p/ saldo e p/ negociados)
    print('pares com saldo pelas transferências', len(pairs), '| tokens', len(held_toks), flush=True)

    # preços pelo DexScreener (até 30 tokens por chamada)
    PX = {}
    for i in range(0, len(held_toks), 30):
        url = 'https://api.dexscreener.com/tokens/v1/elysium/' + ','.join(held_toks[i:i + 30])
        pairs_ds = []
        for k in range(4):
            try:
                pairs_ds = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1'}), timeout=40))
                break
            except Exception:
                time.sleep(3 + 3 * k)
        for p in pairs_ds or []:
            t = p['baseToken']['address'].lower()
            liq = float((p.get('liquidity') or {}).get('usd') or 0)
            if t not in PX or liq > PX[t]['liq']:
                PX[t] = dict(sym=p['baseToken']['symbol'], name=p['baseToken']['name'], price=float(p.get('priceUsd') or 0),
                             fdv=float(p.get('fdv') or 0), liq=liq, created=(p.get('pairCreatedAt') or 0) / 1000,
                             chg24=float((p.get('priceChange') or {}).get('h24') or 0), pair=p['pairAddress'], url=p.get('url'),
                             vol24=float((p.get('volume') or {}).get('h24') or 0))
        time.sleep(0.4)
    # tokens de launchpad (curva de bonding) não informam liquidez: valem se tiverem volume ou estiverem nos pools conhecidos
    known = set()
    if os.path.exists('trades_raw.json'):
        known = {k.split(':', 1)[1] for k, v in json.load(open('trades_raw.json'))['pools'].items() if v['net'] == 'elysium'}
    real = lambda t: PX[t]['liq'] >= MIN_LIQ or (PX[t]['liq'] == 0 and (PX[t]['vol24'] >= 1000 or t in known))
    good = [t for t in held_toks if t in PX and not is_stable(PX[t]['sym']) and PX[t]['price'] > 0 and real(t)]
    print('tokens com preço e liquidez real', len(good), flush=True)
    dec = batch([('eth_call', [{'to': t, 'data': '0x313ce567'}, 'latest']) for t in good])
    DEC = {t: int(d, 16) for t, d in zip(good, dec) if d and d != '0x' and len(d) <= 66}
    cand = [(w, t) for (w, t) in pairs if t in DEC and (agg[(w, t)]['inn'] - agg[(w, t)]['out']) / 10 ** DEC[t] * PX[t]['price'] >= MIN_USD]
    # HYPE nativo (gás) entra somado ao WHYPE
    whype = next((t for t in PX if PX[t]['sym'].upper() == 'WHYPE'), None)
    native = {}
    if whype:
        nb = batch([('eth_getBalance', [w, 'latest']) for w in wallets])
        native = {w: int(b, 16) / 1e18 for w, b in zip(wallets, nb) if b}
        if whype in DEC:
            for w in wallets:  # wallet só com HYPE nativo (sem WHYPE) também entra se a posição for grande
                if native.get(w, 0) * PX[whype]['price'] >= MAJOR_MIN_USD and (w, whype) not in cand:
                    cand.append((w, whype))
    bal = batch([('eth_call', [{'to': t, 'data': '0x70a08231' + '0' * 24 + w[2:]}, 'latest']) for w, t in cand])
    BAL = {}
    for p_, b in zip(cand, bal):
        if b and b != '0x':
            BAL[p_] = int(b, 16)                       # saldo confirmado no contrato
        else:
            BAL[p_] = agg[p_]['inn'] - agg[p_]['out']  # contrato não respondeu: usa o das transferências
    print('posições candidatas', len(cand), '| confirmadas no contrato', sum(1 for b in bal if b and b != '0x'), flush=True)

    out = collections.defaultdict(list)
    for (w, t), b in BAL.items():
        if b <= 0 or t not in PX:
            continue
        P = PX[t]
        if t not in DEC:
            continue
        amt = b / 10 ** DEC[t]
        if t == whype:
            amt += native.get(w, 0)
        usd = amt * P['price']
        if usd < (MAJOR_MIN_USD if P['sym'].upper() in MAJORS else MIN_USD):
            continue
        r = agg[(w, t)]
        ts = bts(r['first_in']) if r['first_in'] is not None else None
        out[w].append(dict(token=t, symbol=P['sym'], amount=amt, value_usd=round(usd, 2), first_in_ts=int(ts) if ts else None,
                           hours_after_launch=round((ts - P['created']) / 3600, 2) if ts and P['created'] else None,
                           transfers_in=r['n_in'], transfers_out=r['n_out']))
    for w in out:
        out[w].sort(key=lambda x: -x['value_usd'])
    # tokens negociados recentemente (já vendidos ou < US$20), reais, mais recentes primeiro — até completar 12 por wallet
    traded = collections.defaultdict(list)
    held_set = {(w, h['token']) for w, L in out.items() for h in L}
    for (w, t), r in agg.items():
        if r['inn'] <= 0 or (w, t) in held_set or t not in PX:
            continue
        P = PX[t]
        if is_stable(P['sym']) or P['sym'].upper() in ROUTE or P['price'] <= 0 or not real(t):
            continue
        ts = bts(r['first_in']) if r['first_in'] is not None else None
        traded[w].append(dict(token=t, symbol=P['sym'], last_ts=int(bts(r['last'])), first_in_ts=int(ts) if ts else None,
                              hours_after_launch=round((ts - P['created']) / 3600, 2) if ts and P['created'] else None,
                              transfers_in=r['n_in'], transfers_out=r['n_out']))
    for w in list(traded):
        traded[w] = sorted(traded[w], key=lambda x: -x['last_ts'])[:40]
    used = {h['token'] for L in out.values() for h in L} | {h['token'] for L in traded.values() for h in L}
    tokens = {t: dict(PX[t], address=t, chain='elysium') for t in used}
    json.dump(dict(generated_at=int(time.time()), source='Elysium RPC (eth_getLogs + balanceOf) + DexScreener',
                   min_position_usd=MIN_USD, wallets=out, traded=traded, tokens=tokens), open(f'{DATA}/nexora_holdings.json', 'w'), indent=1, ensure_ascii=False)
    dist = collections.Counter(len(out.get(w, [])) for w in wallets)
    print('tokens por wallet (>= US$20):', dict(sorted(dist.items())), '| tokens únicos:', len(used), flush=True)
    dist2 = collections.Counter(len(out.get(w, [])) + len(traded.get(w, [])) for w in wallets)
    print('conexões por wallet (saldo + negociados):', dict(sorted(dist2.items())), flush=True)


if __name__ == '__main__':
    main()
