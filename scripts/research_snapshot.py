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
    add_radar_lot(wallets, tokens, edges, wallet_ids, token_ids, observed_ts, short)
    # Same symbol on different contracts: suffix from the contract, never merged by symbol.
    seen = {}
    for token in tokens:
        seen.setdefault(token['sym'], []).append(token)
    for same in seen.values():
        if len(same) > 1:
            for token in same:
                token['sym'] = token['sym'] + '·' + token['full'][-4:].upper()
    for wallet, (x, y) in zip(wallets, ring_layout(len(wallets)), strict=True):
        wallet.update(x=x, y=y)
    for token, (x, y) in zip(tokens, ring_layout(min(100, len(tokens))), strict=False):
        token.update(x=x, y=y)
    return wallets, tokens, edges


def load_radar_lot(data_dir=None):
    root = Path(data_dir) if data_dir else Path(__file__).resolve().parent.parent / 'data'
    lot_file, links_file = root / 'nexora_radar_lote.json', root / 'nexora_radar_links.json'
    if not lot_file.exists():
        return None, []
    lot = json.loads(lot_file.read_text())
    links = json.loads(links_file.read_text())['links'] if links_file.exists() else []
    extra_file = root / 'nexora_radar_wallet_tokens.json'
    extra = json.loads(extra_file.read_text()) if extra_file.exists() else {'tokens': [], 'links': []}
    # Lot tokens plus the tokens the lot wallets were seen trading (policy filters applied).
    for token in extra['tokens']:
        lot['tokens'].append({'network': token['network'], 'contract': token['contract'], 'pool': token['pool'],
                              'symbol': token['symbol'], 'status': 'EM_OBSERVACAO', 'band': token['band']})
    return lot, extra['links'] + links   # trades with USD values first


def iso_ts(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp()


def add_radar_lot(wallets, tokens, edges, wallet_ids, token_ids, observed_ts, short):
    """Radar lot (100 wallets / 31 tokens) on the same map, same renderer and data shape.

    Additive and deduplicated only by network + address. Discarded tokens stay out of the
    active set (decision history lives on the state branch). Wallet-token links come only
    from the recorded trades of the lot's source; no link is invented. USD values of those
    trades are not part of the evidence, so they stay empty (never zero).
    """
    lot, links = load_radar_lot()
    if not lot:
        return
    known_tokens = {(t['chain'], t['full']) for t in tokens}
    for row in lot['tokens']:
        chain, contract = row['network'], address(row['contract'].lower())
        if row['status'] == 'DESCARTADO' or (chain, contract) in known_tokens or (chain, contract) in token_ids:
            continue
        token_id = f't{len(token_ids) + 1}'
        while any(t['id'] == token_id for t in tokens):
            token_id = 't' + str(int(token_id[1:]) + 1)
        token_ids[(chain, contract)] = token_id
        known_tokens.add((chain, contract))
        pool = address(row['pool'].lower())
        tokens.append(dict(
            id=token_id, sym=symbol(row['symbol']), full=contract, chain=chain, pool=pool, s=0,
            nw=0, net=0, risk='UNREVIEWED', liq=0, sig='WATCHLIST', c=0, last='', cl=None, px=0,
            x=500, y=280, comp=[0, 0, 0, 0, 0], status='EM_OBSERVACAO', lot=1,
            riskScore=None, riskAt=None, performanceScore=None, performanceReturn=None, performanceBasis=None,
            dex=f'https://dexscreener.com/{chain}/{pool}', band=row.get('band'),
        ))
    by_wallet = {}
    for link in links:
        by_wallet.setdefault((link['chain'], link['wallet']), []).append(link)
    known_wallets = {(w['net'], w['full']) for w in wallets}
    # Wallets the owner took out (bot executors: the token went to a contract, not to them).
    exclusions = Path(__file__).resolve().parent.parent / 'data' / 'nexora_radar_wallet_exclusions.json'
    if exclusions.exists():
        known_wallets |= {(x['network'], x['address'].lower()) for x in json.loads(exclusions.read_text())['wallets']}
    for row in lot['wallets']:
        chain, full = row['network'], address(row['address'].lower())
        if (chain, full) in known_wallets:
            continue
        known_wallets.add((chain, full))
        wallet_id = f'w{len(wallet_ids) + 1}'
        wallet_ids.add(full)
        wallet_index = len(wallets)
        evidence, linked = [], set()
        for link in by_wallet.get((chain, full), []):
            token_id = token_ids.get((chain, link['token']))
            pool_of = next((t.get('pool') for t in tokens if t['id'] == token_id), None)
            if not token_id or token_id in linked or (link.get('pool') and pool_of and link['pool'] != pool_of):
                continue
            linked.add(token_id)
            at = iso_ts(link['buyAt'])
            edges.append([wallet_id, token_id, 0, 0.15, -round((observed_ts - at) / 86400, 2), 0, 0, at, wallet_index, 0, link.get('buyUsd')])
            evidence.append({
                'tokenId': token_id, 'at': at, 'usd': link.get('buyUsd'), 'multiple': None, 'tx': tx_link(chain, link['buyTx']),
                'sale': tx_link(chain, link['sellTx']) if link.get('sellTx') else None,
                'saleAt': iso_ts(link['sellAt']) if link.get('sellAt') else None, 'saleUsd': link.get('sellUsd'),
            })
        lead = row['category'] == 'historical_fomo_lead'
        wallets.append(dict(
            id=wallet_id, a=short(full), full=full, s=0, c=0, win=0, pnl=0, ae=0,
            risk='UNREVIEWED', early=len(evidence), age='', cat=LABEL[chain], net=chain,
            status='EM_OBSERVACAO', lot=1, lead='historical' if lead else None, evidence=evidence,
            performanceScore=None, pairedTrades=0, explorer=f'{EXPLORER[chain]}/address/{full}',
        ))


def apply_wallet_terminal(html):
    replacements = (
        ('},17e3);', '},17e3);if(nxResearchSiteRequest(e)||nxResearchWalletCommand(e))return;'),
        ('E.nextCtx=null,E.nextPose=-1,Le', 'E.nextCtx=null,E.lastCtx=n,E.nextPose=-1,Le'),
        ('L=[],Et({k:"network"})', 'L=[],E.lastCtx=null,Et({k:"network"})'),
        ('e.k==="token"||e.k==="wallet"||e.k==="network"',
         'e.k==="token"||e.k==="wallet"||e.k==="wallets"||e.k==="compare_wallets"||e.k==="top_tokens"||e.k==="network"'),
        ('Et(n),nxRender(e,n),',   # nxTMctx follows only with the terminal map on
         'Et(n),nxResearchWalletHistory(e,n),n.k==="wallets"||n.k==="compare_wallets"||nxRender(e,n),'),
        ('WALLET ${e.w.a} · score:${e.w.s.toFixed(1)}', 'WALLET ${e.w.a} · ${nxResearchPerformance(e.w)}'),
    )
    for old, new in replacements:
        if html.count(old) != 1:
            raise ValueError(f'Ambiguous wallet terminal anchor: {old[:70]}')
        html = html.replace(old, new, 1)
    return html


def apply(html, snapshot, v3=None):
    """v3: carteiras_v3 meta (scored Robinhood wallets + token radar); None keeps the historical preview."""
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise ValueError(f'Ambiguous research snapshot anchor: {old[:70]}')
        html = html.replace(old, new, 1)

    def maybe(old, new):   # a patch for a part that only exists with another key on
        nonlocal html
        if html.count(old) > 1:
            raise ValueError(f'Ambiguous research snapshot anchor: {old[:70]}')
        html = html.replace(old, new, 1)

    def replace_between(start, end, replacement):
        nonlocal html
        left = html.index(start)
        right = html.index(end, left + len(start))
        html = html[:left] + replacement + html[right:]

    observed = v3['scoresAt'] if v3 else snapshot['observed_at']
    js = SCRIPT.read_text(encoding='utf-8').replace('__OBSERVED_AT__', json.dumps(observed)).replace('__V3__', json.dumps(v3))
    css = SCRIPT.with_suffix('.css').read_text(encoding='utf-8')
    if v3:
        v3_file = SCRIPT.with_name('wallets_v3.js')
        js += '\n' + v3_file.read_text(encoding='utf-8')
        css += v3_file.with_suffix('.css').read_text(encoding='utf-8')
        if v3.get('devmap'):   # CARTEIRA DO DEV (key mapa_dev): bubble map of the dev wallet, opened on top of the page
            if v3.get('mf'):   # MANDY FILES (key mandy_files): before dev_wallet.js, its Escape handler has to run first
                mf_file = SCRIPT.with_name('mandy_files.js')
                for part in ('_sound', '_win', '_lips', '_act', '_open', '', '_hi', '_near', '_more', '_new', '_book', '_film'):
                    js += '\n' + SCRIPT.with_name(f'mandy_files{part}.js').read_text(encoding='utf-8')
                import mandy_files
                css += mandy_files.fonts() + mf_file.with_suffix('.css').read_text(encoding='utf-8')
            dv_file = SCRIPT.with_name('dev_wallet.js')
            js += '\n' + dv_file.read_text(encoding='utf-8')
            css += dv_file.with_suffix('.css').read_text(encoding='utf-8')
    html = html.replace('</style>', css + '</style>', 1)
    replace_between('function q(){', 'const it=', js + 'function q(){return nxResearchSidebar()}')
    replace_between('let rt;function G(){', 'function W(){', 'function G(){nxResearchSections()}')
    replace_between('function U(){', 'const dt=', 'function U(){return nxResearchHint()}')
    replace_between('function b(){', 'const Fe=', 'function b(){nxResearchChips()}')
    once('function L(e){Oe.lang="en";', 'function L(e){Oe.lang="en";if(nxResearchAnswer(e))return;')
    anchor = 'switch(e.k){case"token":{const t=e.t,s=t.sig.startsWith'
    once(anchor, 'if(e.k==="token"||e.k==="wallet"||e.k==="network")return nxResearchContext(e,ct,lt,rt);' + anchor)
    if v3:   # Mandy in the terminal: suggestions, buttons and panels for the radar, live activity and the map
        once('if(e.chips)n=e.chips;else if("token"===e.k)', 'if(e.chips)n=e.chips;else if(n=nxV3Chips(e,Ve(1)));else if("token"===e.k)')
        once('case"token":T(n.t);break;', 'case"radar":nxV3Acts(A,"radar");break;case"live":nxV3Acts(A,"live");break;case"token":T(n.t);break;')
        # the BUBBLE MAP button of the wallet list only exists with the terminal map (key mapa_terminal)
        maybe('A.push({k:"w",id:w.id,l:"OPEN "+w.a+" ›"}));A.push({k:"o",id:"",l:"BUBBLE MAP ›"});break;',
              'A.push({k:"w",id:w.id,l:"OPEN "+w.a+" ›"}));A.push({k:"v",id:"",l:"BUBBLE MAP ›"});break;')
        once('if(e.k==="token"||e.k==="wallet"||e.k==="network")return nxResearchContext(e,ct,lt,rt);',
             'if(e.k==="token"||e.k==="wallet"||e.k==="network"||e.k==="radar"||e.k==="live")return nxResearchContext(e,ct,lt,rt);')
    if not v3:   # historical sample: no buy button, only the logo squares (DEX Screener, launchpad)
        once('t.full&&(A.push(c?{tr:t,l:"TRADE ▾"}:{tr:t,l:"BUY TOKEN ▾",buy:1}),A.push({sq:t}))', 't.full&&A.push({sq:t})')
    once('e.e.forEach((t,s)=>t.tw="nxr"===e.id?ie[t.w]:a?n[s]/a*100:100/e.e.length)',
         'e.e.forEach(t=>t.tw=0)')
    if v3:   # token view: each wallet shows its NEXORA Score instead of an empty weight
        once('lab:"WEIGHT "+e.tw.toFixed(1)+"%"', 'lab:"SCORE "+ae[e.w].s.toFixed(1)')
        # TOP TOKENS map (owner, 21/12/2026): only the live radar list, each token on the spot of its live position, so a
        # token that falls out of the filter leaves the map and the next one moves into its place (wallets_v3.js)
        once('("t"!==t||te.indexOf(e.d)<100)){const n=_e[e.id];',
             '("t"!==t||nxV3MapPos(e.d))){const n="t"===t?nxV3MapPos(e.d):_e[e.id];')
        maybe('const n=je[d.id],p=_e[d.id];', 'const n=je[d.id],p=v==="tokens"?n&&nxV3MapPos(d)&&[n.tx,n.ty]:_e[d.id];')
        # every token of the map fits in the opening view, always with its name; the mini map shows this view's bubbles
        maybe('function nxIV(v){if(v!=="wallets"&&v!=="tokens")return[0,0,1000,560];const g=X("#g"),w0=g&&(g.clientWidth||g.getBoundingClientRect().width);w0&&(NXfw=w0);',
              'function nxIV(v){if(v!=="wallets"&&v!=="tokens")return[0,0,1000,560];const g=X("#g"),w0=g&&(g.clientWidth||g.getBoundingClientRect().width);w0&&(NXfw=w0);if(v==="tokens")return nxV3MapView();')
        maybe('nxDet();nxNav(z);', 'nxDet();g.parentElement.classList.toggle("nxall",ut.view==="tokens"&&!NXusr);nxNav(z);')
        maybe('const on=1/U>=.1*nxLbF();', 'const on=ut.view==="tokens"||1/U>=.1*nxLbF();')
        maybe('on=P>=.1*f,', 'on=v==="tokens"||P>=.1*f,')
        maybe('Object.values(je).forEach(o=>{if(o.o>.05&&o.g&&o.g.style.display!=="none")h+=`<circle cx="${o.x.toFixed(0)}" cy="${o.y.toFixed(0)}" r="${Math.max(6,o.r*o.s).toFixed(0)}" class="${o.k}"/>`})',
              'Object.values(je).forEach(o=>{if(o.to>0)h+=`<circle cx="${o.tx.toFixed(0)}" cy="${o.ty.toFixed(0)}" r="${Math.max(o.k==="t"?14:6,o.r*o.ts).toFixed(0)}" class="${o.k}"/>`})')
        maybe('if(key!==NXkey){NXkey=key;cancelAnimationFrame(NXanim);NXvb=nxIV(v);', 'if(key!==NXkey){NXkey=key;NXmmT=-1e9;cancelAnimationFrame(NXanim);NXvb=nxIV(v);')
        maybe('case"tokens":te.slice(0,3).forEach(', 'case"tokens":nxV3RadarList(3).forEach(')
    once('ee.length>12?12+.6*(e.d.s-60):34+1.9*(e.d.s-74)',
         '10+.5*(e.d.s-40)' if v3 else '14+Math.min(8,2*(e.d.evidence?.length||0))+.18*e.d.s')
    once('te.length>12?10+.45*(e.d.s-60):30+1.6*(e.d.s-65)', '15+Math.min(9,Math.sqrt(e.d.e.length)*1.8)+.18*e.d.s')
    once('SMART WALLETS RANKED BY NEXORA SCORE', 'WALLETS RANKED BY NEXORA SCORE' if v3 else 'WALLETS UNDER OBSERVATION')
    once('TOKENS RANKED BY WEIGHTED SMART-WALLET CONVICTION', 'LOW-CAP TOKEN RADAR' if v3 else 'HISTORICAL TOKEN MAP')
    once('<div class="live"><i></i>LIVE</div><nav class="crumb"',
         f'<div class="live">{"ON-CHAIN · 30D" if v3 else "HISTORICAL"}</div><nav class="crumb"')
    once('<section class="sec ${n}">', '<section class="sec in ${n}">')
    once('aria-label="Live data"', 'aria-label="On-chain data"' if v3 else 'aria-label="Historical data"')
    once('NETWORK status · live:', 'NETWORK status · on-chain:' if v3 else 'NETWORK status · historical:')
    replace_between('const a=je[e];let s="";if("w"===a.k){', 'n.innerHTML=s+',
                    'const s=nxResearchTooltip(je[e]);')
    once('n.innerHTML=s+"<em>CLICK TO OPEN · SNAPSHOT DATA</em>"', 'n.innerHTML=s')
    once('b.textContent="#"+(j+1)+" · "+d.s.toFixed(1)', 'b.textContent=nxResearchMapLabel(d)')
    once('.textContent="#"+(nxk+1)+" · "+t.s.toFixed(1)', '.textContent=nxResearchMapLabel(t)')
    once('["size","SIZE = WEIGHTED SCORE"],["hold","GOLD LINE = HOLDING ≥ $20"],["trd","DASHED = TRADED"]',
         '["elite",nxResearchNetworkLegend()],["hold","GOLD LINE = HOLDING ≥ $20"],["trd","DASHED = TRADED"]' if v3 else
         '["elite",nxResearchNetworkLegend()],["trd",nxResearchText("DASHED = VERIFIED BUY","TRACEJADO = COMPRA VERIFICADA")]')
    once('["elite","BLUE = ELITE (≥90) · SILVER = TOP 50"]', '["elite",nxResearchNetworkLegend()]')
    once('<radialGradient id="gWs"',
         '<radialGradient id="gWr" cx="50%" cy="50%" r="50%" fx="32%" fy="30%">'
         '<stop offset="0" stop-color="#e5ffed"/><stop offset=".45" stop-color="#31ce81"/>'
         '<stop offset="1" stop-color="#073f2b"/></radialGradient><radialGradient id="gWs"')
    once('cx="16" cy="7" r="3.4" fill="#9aa3bd"', 'cx="16" cy="7" r="3.4" fill="#31ce81"')
    once('fill:t.s>=90?"url(#gW)":"url(#gWs)"', 'fill:t.net==="base"?"url(#gW)":"url(#gWr)"')
    if v3 and v3.get('rejOn'):   # TOKENS REJEITADOS: a section under TOP TOKENS, no menu item (owner, 21/12/2026)
        # links to the page it had for a few hours open TOP TOKENS
        once('"#top-tokens"===e?B("tokens"):', '"#top-tokens"===e||"#rejected-tokens"===e?B("tokens"):')
        once('"#top-tokens"===location.hash&&(ut.view=ut.list="tokens")',
             '("#top-tokens"===location.hash||"#rejected-tokens"===location.hash)&&(ut.view=ut.list="tokens")')
        once('<radialGradient id="gWs"',
             '<radialGradient id="gRj" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#ffe0e3"/>'
             '<stop offset=".45" stop-color="#d8243a"/><stop offset="1" stop-color="#3a0710"/></radialGradient>'
             '<radialGradient id="gRjG"><stop offset="0" stop-color="#ff3b52" stop-opacity=".5"/><stop offset=".4" stop-color="#ff3b52" stop-opacity=".16"/>'
             '<stop offset="1" stop-color="#ff3b52" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="gAc" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#e6fff1"/>'
             '<stop offset=".45" stop-color="#1f9b5e"/><stop offset="1" stop-color="#042a18"/></radialGradient>'
             '<radialGradient id="gAcG"><stop offset="0" stop-color="#3dff9a" stop-opacity=".45"/><stop offset=".4" stop-color="#3dff9a" stop-opacity=".14"/>'
             '<stop offset="1" stop-color="#3dff9a" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="gOb" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="#fff3d6"/>'
             '<stop offset=".45" stop-color="#b9781a"/><stop offset="1" stop-color="#2e1c04"/></radialGradient>'
             '<radialGradient id="gObG"><stop offset="0" stop-color="#ffb43b" stop-opacity=".45"/><stop offset=".4" stop-color="#ffb43b" stop-opacity=".14"/>'
             '<stop offset="1" stop-color="#ffb43b" stop-opacity="0"/></radialGradient><radialGradient id="gWs"')
    html = html.replace("fe=e=>30+1.4*(e.s-74),me=e=>21+1.02*(e.s-65)", "fe=e=>Math.max(12,30+1.4*(e.s-74)),me=e=>Math.max(12,21+1.02*(e.s-65))")
    html = html.replace("2*Math.PI*n/t.qual-6+\" 6\"", "Math.max(1,2*Math.PI*n/Math.max(1,t.qual)-6)+\" 6\"")
    if not v3:
        html = html.replace("SIZE = NEXORA SCORE", "SIZE = VERIFIED BUYS")
    html = html.replace("SIZE = INTELLIGENCE SCORE", "SIZE = LINKED WALLETS" if v3 else "SIZE = HISTORICAL BUYERS")
    html = html.replace("RING SEGMENTS = QUALIFIED WALLETS", "GREEN = JUST PASSED THE SCAN · AMBER = UNDER OBSERVATION" if v3 else "RING = HISTORICAL TOKEN")
    html = html.replace("GLOW = CONFIDENCE", "GOLD RING = TOKEN")
    if not v3:
        html = html.replace("TAMANHO = NEXORA SCORE", "TAMANHO = COMPRAS VERIFICADAS")
    html = html.replace("TAMANHO = SCORE DE INTELIGÊNCIA", "TAMANHO = CARTEIRAS LIGADAS" if v3 else "TAMANHO = COMPRADORES HISTÓRICOS")
    html = html.replace("BRILHO = CONFIANÇA", "ARO DOURADO = TOKEN")
    return apply_wallet_terminal(html)
