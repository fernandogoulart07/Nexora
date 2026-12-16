"""Historical on-chain evidence used by the opt-in Robinhood/Base preview."""

import json
import math
import re
import subprocess
from datetime import datetime
from pathlib import Path
from statistics import median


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


def performance_score(return_pct):
    if type(return_pct) not in (int, float) or not math.isfinite(return_pct):
        return None
    return round(max(0, min(100, 50 + return_pct / 2)))


def paired_wallet_sample(wallet):
    returns = []
    used_sales = set()
    for buy in wallet['entries']:
        sale = buy.get('subsequent_sell')
        if not sale or sale.get('buy') is not False or sale.get('ts', 0) <= buy['ts']:
            continue
        if any(sale.get(key) != buy.get(key) for key in ('chain', 'address', 'token')):
            continue
        if not all(TRANSACTION.fullmatch(row.get('tx', '')) for row in (buy, sale)) or sale['tx'] in used_sales:
            continue
        bought = buy.get('token_delta_raw', '')
        sold = sale.get('token_delta_raw', '')
        if not isinstance(bought, str) or not bought.isdigit() or int(bought) <= 0 or sold != f'-{bought}':
            continue
        cost, proceeds = buy.get('usd'), sale.get('usd')
        if type(cost) not in (int, float) or type(proceeds) not in (int, float) or not 0 < cost < math.inf or not 0 < proceeds < math.inf:
            continue
        used_sales.add(sale['tx'])
        returns.append(100 * (proceeds / cost - 1))
    return performance_score(median(returns) if returns else None), len(returns)


def graph(snapshot, ring_layout, short):
    wallets, tokens, edges, token_ids = [], [], [], {}
    reviews = json.loads(subprocess.run(
        ['node', str(SCRIPT.with_name('research_risk.mjs'))],
        input=json.dumps({'observed_at': snapshot['observed_at'], 'tokens': snapshot['tokens']}),
        stdout=subprocess.PIPE, text=True, check=True,
    ).stdout)
    token_positions = ring_layout(min(100, sum(review['show'] for review in reviews)))
    observed_ts = datetime.fromisoformat(snapshot['observed_at']).timestamp()
    wallet_ids = set()

    for i, (row, review) in enumerate(zip(snapshot['tokens'], reviews, strict=True)):
        key = row['chain'], address(row['contract'])
        if key in token_ids:
            raise ValueError(f'Duplicate token: {key}')
        chain, contract = key
        token_id = f't{i + 1}'
        token_ids[key] = token_id if review['show'] else None
        if not review['show']:
            print(f"Research map: hidden {chain}/{contract} (risk {review['risk_score']}/100, {review['status']})")
            continue
        x, y = token_positions[len(tokens)] if len(tokens) < len(token_positions) else (500, 280)
        change = row.get('market_review', {}).get('performance_return_pct')
        tokens.append(dict(
            id=token_id, sym=symbol(row['symbol']), full=contract, chain=chain, s=0,
            nw=0, net=0, risk='UNREVIEWED', liq=row.get('liquidity_usd') or 0,
            sig='HISTORICAL', c=0, last='', cl=None, px=row.get('price_usd') or 0,
            x=x, y=y, comp=[0, 0, 0, 0, 0], status=review['status'],
            riskScore=review['risk_score'], riskAt=review['observed_at_ms'],
            performanceScore=performance_score(change), performanceReturn=change,
            performanceBasis=row.get('market_review', {}).get('performance_basis'),
            dex=row['dex_url'] if MARKET_URL.fullmatch(row['dex_url']) else f'https://dexscreener.com/{chain}/{contract}',
        ))

    for i, row in enumerate(snapshot['wallets']):
        chain, full = row['chain'], address(row['address'])
        if full in wallet_ids:
            raise ValueError(f'Duplicate wallet: {full}')
        wallet_ids.add(full)
        wallet_id = f'w{i + 1}'
        if not any(token_ids[(chain, address(buy['token']))] is not None for buy in row['entries']):
            continue
        wallet_index = len(wallets)
        score, sample_count = paired_wallet_sample(row)
        evidence = []
        linked = set()
        for buy in row['entries']:
            token_id = token_ids[(chain, address(buy['token']))]
            if token_id is None:
                continue
            if token_id in linked:
                raise ValueError(f'Duplicate wallet-token evidence: {full}/{token_id}')
            linked.add(token_id)
            days = -round((observed_ts - buy['ts']) / 86400, 2)
            edges.append([wallet_id, token_id, 0, 0.15, days, 0, 0, buy['ts'], wallet_index, 0, buy['usd']])
            multiple = buy.get('market_multiple')
            sale = buy.get('subsequent_sell')
            evidence.append({
                'tokenId': token_id,
                'at': buy['ts'],
                'usd': round(buy['usd'], 2),
                'multiple': round(multiple, 2) if multiple is not None else None,
                'tx': tx_link(chain, buy['tx']),
                'sale': tx_link(chain, sale['tx']) if sale else None,
                'saleAt': sale['ts'] if sale else None,
                'saleUsd': round(sale['usd'], 2) if sale else None,
            })
        wallets.append(dict(
            id=wallet_id, a=short(full), full=full, s=0, c=0, win=0, pnl=0, ae=0,
            risk='UNREVIEWED', early=len(evidence), age='', cat=LABEL[chain], net=chain,
            status='WATCHLIST', evidence=evidence, performanceScore=score, pairedTrades=sample_count,
            explorer=f'{EXPLORER[chain]}/address/{full}',
        ))
    for wallet, (x, y) in zip(wallets, ring_layout(len(wallets)), strict=True):
        wallet.update(x=x, y=y)
    return wallets, tokens, edges


def apply_wallet_terminal(html):
    replacements = (
        ('},17e3);', '},17e3);if(nxResearchSiteRequest(e)||nxResearchWalletCommand(e))return;'),
        ('E.nextCtx=null,E.nextPose=-1,Le', 'E.nextCtx=null,E.lastCtx=n,E.nextPose=-1,Le'),
        ('L=[],Et({k:"network"})', 'L=[],E.lastCtx=null,Et({k:"network"})'),
        ('e.k==="token"||e.k==="wallet"||e.k==="network"',
         'e.k==="token"||e.k==="wallet"||e.k==="wallets"||e.k==="compare_wallets"||e.k==="top_tokens"||e.k==="network"'),
        ('Et(n),nxRender(e,n),nxTMctx(e,n),',
         'Et(n),nxResearchWalletHistory(e,n),n.k==="wallets"||n.k==="compare_wallets"||nxRender(e,n),nxTMctx(e,n),'),
        ('WALLET ${e.w.a} · score:${e.w.s.toFixed(1)}', 'WALLET ${e.w.a} · ${nxResearchPerformance(e.w)}'),
    )
    for old, new in replacements:
        if html.count(old) != 1:
            raise ValueError(f'Ambiguous wallet terminal anchor: {old[:70]}')
        html = html.replace(old, new, 1)
    return html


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

    js = SCRIPT.read_text(encoding='utf-8').replace('__OBSERVED_AT__', json.dumps(snapshot['observed_at']))
    css = SCRIPT.with_suffix('.css').read_text(encoding='utf-8')
    html = html.replace('</style>', css + '</style>', 1)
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
    once('ee.length>12?12+.6*(e.d.s-60):34+1.9*(e.d.s-74)', '14+Math.min(8,2*(e.d.evidence?.length||0))+.18*e.d.s')
    once('te.length>12?10+.45*(e.d.s-60):30+1.6*(e.d.s-65)', '15+Math.min(9,Math.sqrt(e.d.e.length)*1.8)+.18*e.d.s')
    once('SMART WALLETS RANKED BY NEXORA SCORE', 'WALLETS UNDER OBSERVATION')
    once('TOKENS RANKED BY WEIGHTED SMART-WALLET CONVICTION', 'HISTORICAL TOKEN MAP')
    once('<div class="live"><i></i>LIVE</div><nav class="crumb"', '<div class="live">HISTORICAL</div><nav class="crumb"')
    once('<section class="sec ${n}">', '<section class="sec in ${n}">')
    once('aria-label="Live data"', 'aria-label="Historical data"')
    once('NETWORK status · live:', 'NETWORK status · historical:')
    replace_between('const a=je[e];let s="";if("w"===a.k){', 'n.innerHTML=s+',
                    'const s=nxResearchTooltip(je[e]);')
    once('n.innerHTML=s+"<em>CLICK TO OPEN · SNAPSHOT DATA</em>"', 'n.innerHTML=s')
    once('b.textContent="#"+(j+1)+" · "+d.s.toFixed(1)', 'b.textContent=nxResearchMapLabel(d)')
    once('.textContent="#"+(nxk+1)+" · "+t.s.toFixed(1)', '.textContent=nxResearchMapLabel(t)')
    once('["size","SIZE = WEIGHTED SCORE"],["hold","GOLD LINE = HOLDING ≥ $20"],["trd","DASHED = TRADED"]',
         '["elite",nxResearchNetworkLegend()],["trd",nxResearchText("DASHED = VERIFIED BUY","TRACEJADO = COMPRA VERIFICADA")]')
    once('["elite","BLUE = ELITE (≥90) · SILVER = TOP 50"]', '["elite",nxResearchNetworkLegend()]')
    once('<radialGradient id="gWs"',
         '<radialGradient id="gWr" cx="50%" cy="50%" r="50%" fx="32%" fy="30%">'
         '<stop offset="0" stop-color="#e5ffed"/><stop offset=".45" stop-color="#31ce81"/>'
         '<stop offset="1" stop-color="#073f2b"/></radialGradient><radialGradient id="gWs"')
    once('cx="16" cy="7" r="3.4" fill="#9aa3bd"', 'cx="16" cy="7" r="3.4" fill="#31ce81"')
    once('fill:t.s>=90?"url(#gW)":"url(#gWs)"', 'fill:t.net==="base"?"url(#gW)":"url(#gWr)"')
    html = html.replace("fe=e=>30+1.4*(e.s-74),me=e=>21+1.02*(e.s-65)", "fe=e=>Math.max(12,30+1.4*(e.s-74)),me=e=>Math.max(12,21+1.02*(e.s-65))")
    html = html.replace("2*Math.PI*n/t.qual-6+\" 6\"", "Math.max(1,2*Math.PI*n/Math.max(1,t.qual)-6)+\" 6\"")
    html = html.replace("SIZE = NEXORA SCORE", "SIZE = VERIFIED BUYS")
    html = html.replace("SIZE = INTELLIGENCE SCORE", "SIZE = HISTORICAL BUYERS")
    html = html.replace("RING SEGMENTS = QUALIFIED WALLETS", "RING = HISTORICAL TOKEN")
    html = html.replace("GLOW = CONFIDENCE", "GOLD RING = TOKEN")
    html = html.replace("TAMANHO = NEXORA SCORE", "TAMANHO = COMPRAS VERIFICADAS")
    html = html.replace("TAMANHO = SCORE DE INTELIGÊNCIA", "TAMANHO = COMPRADORES HISTÓRICOS")
    html = html.replace("BRILHO = CONFIANÇA", "ARO DOURADO = TOKEN")
    return apply_wallet_terminal(html)
