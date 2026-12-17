"""Extra wallet -> token links for the radar lot, from public DEX trades (GeckoTerminal).

Input: trades_raw.json from scripts/pipeline/trades_scan.py (last trades of recent pools,
each trade >= US$ 20, with the wallet that signed the transaction).
Output: data/nexora_radar_wallet_tokens.json with the tokens the 100 lot wallets traded and
one link per wallet/token (first buy, later sale if any, USD values from the trade).

Token filters come from risk-intelligence/policy.json (nothing invented here):
- liquidity >= thresholds.min_liquidity_usd;
- liquidity / valuation >= thresholds.min_liquidity_to_valuation_ratio (valuation = FDV);
- 24h change above -critical_drawdown_pct (a 90% crash is not shown as a live token);
- not a stable / quote asset, not under a honeypot hold of the policy;
- band from market_cap: early (<= early_upper_usd), alpha (<= alpha_upper_usd), above.
Wallet links are kept only for trades by a lot wallet on the same network. Nothing is scored.

Uso: python3 scripts/radar/wallet_tokens.py PASTA_COM_trades_raw.json
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADDRESS = re.compile(r'0x[0-9a-f]{40}$')
TX = re.compile(r'0x[0-9a-f]{64}$')
QUOTES = {'WETH', 'ETH', 'USDC', 'USDT', 'USDG', 'USDE', 'DAI', 'WBTC', 'CBBTC', 'BTC', 'USD₮0', 'USDT0', 'EURC'}


def token_row(pool, policy):
    """(row, None) when the pool's token passes the policy filters, else (None, reason)."""
    th, mc = policy['thresholds'], policy['market_cap']
    holds = {(h['chain_id'], h['token_address'].lower()) for h in policy.get('honeypot_holds', [])}
    chain, contract = pool['net'], pool['token'].lower()
    liq, fdv = pool.get('liq') or 0, pool.get('fdv') or 0
    if pool['sym'].upper() in QUOTES:
        return None, 'QUOTE_ASSET'
    if (chain, contract) in holds:
        return None, 'HONEYPOT_HOLD'
    if liq < th['min_liquidity_usd']:
        return None, 'LOW_LIQUIDITY'
    if fdv <= 0 or liq / fdv < th['min_liquidity_to_valuation_ratio']:
        return None, 'LIQUIDITY_TO_VALUATION_LOW'
    if pool.get('chg24', 0) <= -th['critical_drawdown_pct']:
        return None, 'PRICE_DROP_90_PERCENT'
    band = 'early' if fdv <= mc['early_upper_usd'] else 'alpha' if fdv <= mc['alpha_upper_usd'] else 'above_alpha'
    return dict(network=chain, contract=contract, pool=pool['pool'].lower(), symbol=pool['sym'],
                fdv_usd=round(fdv, 2), liquidity_usd=round(liq, 2), band=band,
                pool_created_at=datetime.fromtimestamp(pool['created'], timezone.utc).isoformat(),
                observed_change24h=pool.get('chg24')), None


def main(folder):
    raw = json.loads((Path(folder) / 'trades_raw.json').read_text())
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    lot = json.loads((ROOT / 'data/nexora_radar_lote.json').read_text())
    th, mc = policy['thresholds'], policy['market_cap']
    holds = {(h['chain_id'], h['token_address'].lower()) for h in policy.get('honeypot_holds', [])}
    wallets = {(w['network'], w['address'].lower()) for w in lot['wallets']}
    lot_tokens = {(t['network'], t['contract'].lower()): t for t in lot['tokens']}

    tokens, links, rejected = {}, {}, {}
    for key, pool in raw['pools'].items():
        chain, contract = pool['net'], pool['token'].lower()
        if chain not in ('robinhood', 'base') or not ADDRESS.match(contract):
            continue
        trades = [t for t in raw['trades'].get(key, []) if (chain, t['w']) in wallets and TX.match(t['tx'])]
        if not trades:
            continue
        in_lot = (chain, contract) in lot_tokens
        if in_lot and lot_tokens[(chain, contract)]['status'] == 'DESCARTADO':
            rejected[key] = 'DISCARDED_IN_LOT'
            continue
        if in_lot and lot_tokens[(chain, contract)]['pool'].lower() != pool['pool'].lower():
            rejected[key] = 'OTHER_POOL_THAN_LOT'   # never mix pools
            continue
        liq, fdv = pool.get('liq') or 0, pool.get('fdv') or 0
        reason = None
        if pool['sym'].upper() in QUOTES:
            reason = 'QUOTE_ASSET'
        elif (chain, contract) in holds:
            reason = 'HONEYPOT_HOLD'
        elif liq < th['min_liquidity_usd']:
            reason = 'LOW_LIQUIDITY'
        elif fdv <= 0 or liq / fdv < th['min_liquidity_to_valuation_ratio']:
            reason = 'LIQUIDITY_TO_VALUATION_LOW'
        elif pool.get('chg24', 0) <= -th['critical_drawdown_pct']:
            reason = 'PRICE_DROP_90_PERCENT'
        if reason and not in_lot:
            rejected[key] = reason
            continue
        band = 'early' if fdv and fdv <= mc['early_upper_usd'] else 'alpha' if fdv and fdv <= mc['alpha_upper_usd'] else 'above_alpha'
        if not in_lot:
            tokens[key] = dict(network=chain, contract=contract, pool=pool['pool'].lower(), symbol=pool['sym'],
                               fdv_usd=round(fdv, 2), liquidity_usd=round(liq, 2), band=band,
                               pool_created_at=datetime.fromtimestamp(pool['created'], timezone.utc).isoformat(),
                               observed_change24h=pool.get('chg24'))
        for wallet in {t['w'] for t in trades}:
            mine = sorted((t for t in trades if t['w'] == wallet), key=lambda t: t['ts'])
            buys = [t for t in mine if t['buy']]
            if not buys:
                continue   # a link needs a recorded buy
            buy = buys[0]
            sale = next((t for t in mine if not t['buy'] and t['ts'] > buy['ts']), None)
            links[(chain, wallet, contract)] = dict(
                chain=chain, wallet=wallet, token=contract, pool=pool['pool'].lower(),
                buyTx=buy['tx'], buyAt=datetime.fromtimestamp(buy['ts'], timezone.utc).isoformat(), buyUsd=round(buy['usd'], 2),
                sellTx=sale['tx'] if sale else None,
                sellAt=datetime.fromtimestamp(sale['ts'], timezone.utc).isoformat() if sale else None,
                sellUsd=round(sale['usd'], 2) if sale else None,
                buys=len(buys), sells=sum(1 for t in mine if not t['buy']))
    out = dict(version=1, observedAt=datetime.now(timezone.utc).isoformat(timespec='seconds'),
               source='GeckoTerminal public trades (last trades per pool, >= US$ 20, tx_from_address); filters from risk-intelligence/policy.json ' + policy['version'],
               note='Trade sender links, not holdings and not signals. Nothing here is approved or scored.',
               tokens=sorted(tokens.values(), key=lambda t: (t['network'], t['fdv_usd'])), links=list(links.values()),
               rejected=rejected)
    (ROOT / 'data/nexora_radar_wallet_tokens.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    per = {}
    for link in links.values():
        per[(link['chain'], link['wallet'])] = per.get((link['chain'], link['wallet']), 0) + 1
    print('tokens extra', len(tokens), 'bands', {b: sum(1 for t in tokens.values() if t['band'] == b) for b in ('early', 'alpha', 'above_alpha')})
    print('links', len(links), 'wallets with links', len(per), 'wallets with 2+ tokens', sum(1 for v in per.values() if v > 1))
    print('rejected', {r: list(rejected.values()).count(r) for r in set(rejected.values())})


if __name__ == '__main__':
    main(sys.argv[1])
