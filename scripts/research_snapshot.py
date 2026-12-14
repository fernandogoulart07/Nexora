"""Historical on-chain evidence used by the opt-in Robinhood/Base preview."""

import json
import re
from datetime import datetime
from pathlib import Path


SCRIPT = Path(__file__).with_suffix('.js')
ADDRESS = re.compile(r'0x[0-9a-f]{40}')
TRANSACTION = re.compile(r'0x[0-9a-f]{64}')
MARKET_URL = re.compile(r'https://(?:dexscreener\.com|www\.geckoterminal\.com)/[a-z0-9/_-]+', re.I)
EXPLORER = {
    'robinhood': 'https://robinhoodchain.blockscout.com',
    'base': 'https://basescan.org',
}
LABEL = {'robinhood': 'Robinhood Chain', 'base': 'Base'}


def load(data_dir):
    with (Path(data_dir) / 'nexora_retrospectiva.json').open() as f:
        snapshot = json.load(f)
    if snapshot['kind'] != 'historical_research':
        raise ValueError('Expected a historical research snapshot')
    return snapshot


def symbol(value):
    clean = re.sub(r'[^A-Za-z0-9_ .#-]', '', value).strip()[:20]
    return '$' + (clean or 'TOKEN').upper()


def address(value):
    if not ADDRESS.fullmatch(value):
        raise ValueError(f'Invalid address: {value}')
    return value


def tx_link(chain, tx):
    if not TRANSACTION.fullmatch(tx):
        raise ValueError(f'Invalid transaction hash: {tx}')
    return f'{EXPLORER[chain]}/tx/{tx}'


def graph(snapshot, ring_layout, short):
    wallets, tokens, edges, token_ids = [], [], [], {}
    wallet_positions = ring_layout(len(snapshot['wallets']))
    token_positions = ring_layout(min(100, len(snapshot['tokens'])))
    observed_ts = datetime.fromisoformat(snapshot['observed_at']).timestamp()
    wallet_ids = set()

    for i, row in enumerate(snapshot['tokens']):
        key = row['chain'], address(row['contract'])
        if key in token_ids:
            raise ValueError(f'Duplicate token: {key}')
        chain, contract = key
        token_id = f't{i + 1}'
        token_ids[key] = token_id
        x, y = token_positions[i] if i < len(token_positions) else (500, 280)
        tokens.append(dict(
            id=token_id, sym=symbol(row['symbol']), full=contract, chain=chain, s=0,
            nw=0, net=0, risk='UNREVIEWED', liq=row.get('liquidity_usd') or 0,
            sig='HISTORICAL', c=0, last='', cl=None, px=row.get('price_usd') or 0,
            x=x, y=y, comp=[0, 0, 0, 0, 0], status=row['status'],
            dex=row['dex_url'] if MARKET_URL.fullmatch(row['dex_url']) else f'https://dexscreener.com/{chain}/{contract}',
        ))

    for i, row in enumerate(snapshot['wallets']):
        chain, full = row['chain'], address(row['address'])
        if full in wallet_ids:
            raise ValueError(f'Duplicate wallet: {full}')
        wallet_ids.add(full)
        wallet_id = f'w{i + 1}'
        x, y = wallet_positions[i]
        evidence = []
        linked = set()
        for buy in row['entries']:
            token_id = token_ids[(chain, address(buy['token']))]
            if token_id in linked:
                raise ValueError(f'Duplicate wallet-token evidence: {full}/{token_id}')
            linked.add(token_id)
            days = -round((observed_ts - buy['ts']) / 86400, 2)
            edges.append([wallet_id, token_id, 0, 0.15, days, 0, 0, buy['ts'], i, 0, buy['usd']])
            multiple = buy.get('market_multiple')
            evidence.append({
                'tokenId': token_id,
                'at': buy['ts'],
                'usd': round(buy['usd'], 2),
                'multiple': round(multiple, 2) if multiple is not None else None,
                'tx': tx_link(chain, buy['tx']),
                'sale': tx_link(chain, buy['subsequent_sell']['tx']) if buy.get('subsequent_sell') else None,
            })
        wallets.append(dict(
            id=wallet_id, a=short(full), full=full, s=0, c=0, win=0, pnl=0, ae=0,
            risk='UNREVIEWED', early=len(evidence), age='', cat=LABEL[chain], net=chain,
            x=x, y=y, status='WATCHLIST', evidence=evidence,
            explorer=f'{EXPLORER[chain]}/address/{full}',
        ))
    return wallets, tokens, edges


def apply(html, snapshot):
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise ValueError(f'Ambiguous research snapshot anchor: {old[:70]}')
        html = html.replace(old, new, 1)

    def replace_between(start, end, replacement):
        nonlocal html
        left = html.index(start)
        right = html.index(end, left + len(start))
        html = html[:left] + replacement + html[right:]

    js = SCRIPT.read_text().replace('__OBSERVED_AT__', json.dumps(snapshot['observed_at']))
    replace_between('function q(){', 'const it=', js + 'function q(){return nxResearchSidebar()}')
    replace_between('let rt;function G(){', 'function W(){', 'function G(){nxResearchSections()}')
    replace_between('function U(){', 'const dt=', 'function U(){return nxResearchHint()}')
    replace_between('function b(){', 'const Fe=', 'function b(){nxResearchChips()}')
    once('function L(e){Oe.lang="en";', 'function L(e){Oe.lang="en";if(nxResearchAnswer(e))return;')
    anchor = 'switch(e.k){case"token":{const t=e.t,s=t.sig.startsWith'
    once(anchor, 'if(e.k==="token"||e.k==="wallet"||e.k==="network")return nxResearchContext(e,ct,lt,rt);' + anchor)
    once('t.full&&(c?A.push({tr:t,l:"TRADE ▾"}):A.push({bot:t}),A.push({href:',
         't.full&&(A.push({href:')
    once('e.e.forEach((t,s)=>t.tw="nxr"===e.id?ie[t.w]:a?n[s]/a*100:100/e.e.length)',
         'e.e.forEach(t=>t.tw=0)')
    once('ee.length>12?12+.6*(e.d.s-60):34+1.9*(e.d.s-74)', '12+.32*e.d.s')
    once('te.length>12?10+.45*(e.d.s-60):30+1.6*(e.d.s-65)', '15+.31*e.d.s')
    once('SMART WALLETS RANKED BY NEXORA SCORE', 'WALLETS UNDER OBSERVATION')
    once('TOKENS RANKED BY WEIGHTED SMART-WALLET CONVICTION', 'HISTORICAL TOKEN MAP')
    once('<div class="live"><i></i>LIVE</div><nav class="crumb"', '<div class="live">HISTORICAL</div><nav class="crumb"')
    once('<section class="sec ${n}">', '<section class="sec in ${n}">')
    once('aria-label="Live data"', 'aria-label="Historical data"')
    once('NETWORK status · live:', 'NETWORK status · historical:')
    return html
