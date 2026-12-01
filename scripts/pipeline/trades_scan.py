"""Scanner de wallets por trades públicos do GeckoTerminal (Elysium, Robinhood, Base, Ethereum).

Para cada rede: lista pools de tokens recentes, baixa os últimos trades de cada pool
(com valor mínimo em US$), e monta um livro por wallet e por token:
compras, vendas, tokens restantes, FDV na entrada e horas após o lançamento.
Saída: trades_raw.json (bruto) e trades_ledger.json (por wallet/token).

Uso: python3 trades_scan.py [redes separadas por vírgula] [dias de idade máx] [pools por rede]
"""
import json, sys, time, datetime, os
from gk import get

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
NETS = (ARGS[0] if len(ARGS) > 0 else 'elysium,robinhood,base').split(',')
MAX_AGE_DAYS = float(ARGS[1]) if len(ARGS) > 1 else 30
POOLS_PER_NET = {k: int(v) for k, v in (x.split('=') for x in (ARGS[2] if len(ARGS) > 2 else 'elysium=80,robinhood=30,base=30').split(','))}
MIN_TRADE_USD = 20  # regra do projeto: ignorar poeira/airdrop abaixo de US$ 20
NOW = time.time()
API = 'https://api.geckoterminal.com/api/v2/networks'

# tokens "grandes"/estáveis que não são alvo (cotação)
QUOTE_SYMBOLS = {'WETH', 'ETH', 'WHYPE', 'HYPE', 'USDC', 'USDT', 'USDG', 'USDE', 'DAI', 'WBTC', 'CBBTC', 'BTC', 'KNTQ', 'USD₮0', 'USDT0'}


def iso(t):
    return datetime.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()


def collect_pools(net):
    pg = int(os.environ.get('GK_PAGES', '5'))
    urls = [f"{API}/{net}/pools?sort=h24_volume_usd_desc&page={p}" for p in range(1, pg + 1)]
    urls += [f"{API}/{net}/pools?sort=h24_tx_count_desc&page={p}" for p in range(1, 3)]
    urls += [f"{API}/{net}/trending_pools?duration=24h&page=1"]
    urls += [f"{API}/{net}/new_pools?page={p}" for p in range(1, 4)]
    best = {}
    for u in urls:
        d = get(u)
        if not d:
            continue
        inc = {x['id']: x['attributes'] for x in d.get('included', [])} if d.get('included') else {}
        for p in d.get('data', []):
            a = p['attributes']; r = p['relationships']
            name = a['name']
            base_sym = name.split(' / ')[0].strip().upper()
            if base_sym in QUOTE_SYMBOLS:
                continue
            created = iso(a['pool_created_at'])
            if (NOW - created) / 86400 > MAX_AGE_DAYS:
                continue
            vol = float(a['volume_usd']['h24'] or 0)
            if vol < 5000:
                continue
            tok = r['base_token']['data']['id'].split('_', 1)[1]
            k = tok
            liq = float(a.get('reserve_in_usd') or 0)
            if k not in best or vol > best[k]['vol24']:
                best[k] = dict(net=net, token=tok, pool=a['address'], name=name, sym=base_sym, created=created,
                               fdv=float(a.get('fdv_usd') or 0), liq=liq, vol24=vol,
                               price=float(a.get('base_token_price_usd') or 0), dex=r['dex']['data']['id'],
                               chg24=float((a.get('price_change_percentage') or {}).get('h24') or 0))
    pools = sorted(best.values(), key=lambda x: -x['vol24'])[:POOLS_PER_NET.get(net, 30)]
    print(net, 'pools candidatos', len(best), 'usados', len(pools), flush=True)
    return pools


def fetch_trades(p):
    d = get(f"{API}/{p['net']}/pools/{p['pool']}/trades?trade_volume_in_usd_greater_than={MIN_TRADE_USD}")
    if not d:
        return []
    out = []
    for t in d.get('data', []):
        a = t['attributes']
        if a.get('is_anomalous'):
            continue
        buy = a['kind'] == 'buy'
        tok_amt = float(a['to_token_amount'] if buy else a['from_token_amount'])
        price = float(a['price_to_in_usd'] if buy else a['price_from_in_usd'])
        out.append(dict(w=a['tx_from_address'].lower(), ts=iso(a['block_timestamp']), blk=a['block_number'], buy=buy,
                        usd=float(a['volume_in_usd'] or 0), amt=tok_amt, price=price, tx=a['tx_hash']))
    return out


def main():
    raw = json.load(open('trades_raw.json')) if os.path.exists('trades_raw.json') else {'pools': {}, 'trades': {}}
    for net in NETS:
        for p in collect_pools(net):
            key = f"{net}:{p['token']}"
            raw['pools'][key] = p
            tr = fetch_trades(p)
            old = {t['tx'] + t['w'] for t in raw['trades'].get(key, [])}
            raw['trades'][key] = raw['trades'].get(key, []) + [t for t in tr if t['tx'] + t['w'] not in old]
            json.dump(raw, open('trades_raw.json', 'w'))
        print(net, 'ok', flush=True)
    build_ledger(raw)


def build_ledger(raw):
    led = {}
    for key, trs in raw['trades'].items():
        p = raw['pools'][key]
        for t in trs:
            r = led.setdefault(t['w'], {}).setdefault(key, dict(buy_usd=0, buy_amt=0, sell_usd=0, sell_amt=0, nb=0, ns=0, first=None, entry_price=None, last=0))
            if t['buy']:
                r['buy_usd'] += t['usd']; r['buy_amt'] += t['amt']; r['nb'] += 1
                if r['first'] is None or t['ts'] < r['first']:
                    r['first'] = t['ts']; r['entry_price'] = t['price']
            else:
                r['sell_usd'] += t['usd']; r['sell_amt'] += t['amt']; r['ns'] += 1
            r['last'] = max(r['last'], t['ts'])
    for w, toks in led.items():
        for key, r in toks.items():
            p = raw['pools'][key]
            if r['buy_amt'] > 0:
                matched = min(1.0, r['buy_amt'] / r['sell_amt']) if r['sell_amt'] > 0 else 1.0
                sold_matched = r['sell_usd'] * matched
                remaining = max(0.0, r['buy_amt'] - r['sell_amt'])
                r['held_usd'] = remaining * p['price']
                r['mult'] = (sold_matched + r['held_usd']) / r['buy_usd'] if r['buy_usd'] > 0 else 0
                r['entry_fdv'] = p['fdv'] * (r['entry_price'] / p['price']) if p['price'] > 0 and r['entry_price'] else None
                r['hours_after_launch'] = (r['first'] - p['created']) / 3600
            else:
                r['mult'] = None
    json.dump(led, open('trades_ledger.json', 'w'))
    n_tr = sum(len(v) for v in raw['trades'].values())
    print('tokens', len(raw['pools']), 'trades', n_tr, 'wallets', len(led), flush=True)


if __name__ == '__main__':
    if '--ledger-only' in sys.argv:
        build_ledger(json.load(open('trades_raw.json')))
    else:
        main()
