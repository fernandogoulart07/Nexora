#!/usr/bin/env python3
"""The last reading of a case before it is closed (case 012, 26/12/2026): what the token is worth now, and whether the things the file said
are still true. On-chain facts and the public quote only: an address is not a person.
   python3 scripts/radar/case_close.py → data/research/parichka-close-2026-12-26.json (read once; the page and the video take their numbers from it)"""
import json, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rpc
ROOT = Path(__file__).resolve().parents[2]; C = 'robinhood'; TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
J = json.loads((ROOT / 'data/research/parichka-holders-2026-12-24.json').read_text()); F = next(c for c in json.loads((ROOT / 'data/nexora_mandy_files.json').read_text())['cases'] if c['id'] == '012')
T, POSM = J['token'], '0x58daec3116aae6d93017baaea7749052e8a04fa7'; L = J['withoutThePool']['ponsLocker']; H = J['crossCheck']['topHolder']
get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'nexora-research/0.1'}), timeout=30).read())
head = rpc.head(C) - 5; when = int(rpc.call(C, 'eth_getBlockByNumber', [hex(head), False])['timestamp'], 16)
bal = lambda a: int(rpc.call(C, 'eth_call', [{'to': T, 'data': '0x70a08231' + a[2:].rjust(64, '0')}, hex(head)]), 16)
supply = int(rpc.call(C, 'eth_call', [{'to': T, 'data': '0x18160ddd'}, hex(head)]), 16); pct = lambda a: round(bal(a) / supply * 100, 4)
crew = [J['launcher']] + [r['a'] for r in J['group']]; assert len(set(crew)) == 30
pairs = sorted((p for p in get('https://api.dexscreener.com/latest/dex/tokens/' + T)['pairs'] if p['chainId'] == C), key=lambda p: -((p.get('liquidity') or {}).get('usd') or 0)); p = pairs[0]
assert p['pairAddress'] == F['mkt']['pool'], 'the main pool is the one of the file'
owner = '0x' + rpc.call(C, 'eth_call', [{'to': POSM, 'data': '0x6352211e' + hex(L['nft'])[2:].rjust(64, '0')}, hex(head)])[-40:]
left = rpc.logs(C, J['read_until_block'], head, [TRANSFER, rpc.pad(L['address'])], address=T)                # tokens that left the contract of Pons since the second look
out = {'note': 'PARICHKA: the reading that closes case 012. On-chain facts and the public quote only: an address is not a person.', 'token': T, 'at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(when)), 'block': head,
       'market': {'source': 'DEX Screener, main pool ' + p['pairAddress'], 'capUsd': round(p['fdv']), 'poolLiquidityUsd': round(p['liquidity']['usd']), 'volume24hUsd': round(p['volume']['h24']), 'change24hPct': p['priceChange'].get('h24'), 'buys24h': p['txns']['h24']['buys'], 'sells24h': p['txns']['h24']['sells']},
       'before': {'peakUsd': F['peak'][1], 'peakAt': F['peak'][0], 'secondLookUsd': J['sharesNow']['marketCapUsd'], 'secondLookAt': J['sharesNow']['at']},
       'launchWallets': {'wallets': len(crew), 'pctNow': round(sum(bal(a) for a in crew) / supply * 100, 4)},
       'ponsLocker': {'address': L['address'], 'nft': L['nft'], 'nftOwnerNow': owner, 'stillThere': owner == L['address'], 'pctThen': L['pct'], 'pctNow': pct(L['address']), 'tokenTransfersOutSince': len(left)},
       'topHolder': {'wallet': H['wallet'], 'second': H['sentTo'], 'pctThen': H['pct'], 'pctNow': [pct(H['wallet']), pct(H['sentTo'])]}}
m = out['market']; b = out['before']; out['fall'] = {'fromPeakPct': round((1 - m['capUsd'] / b['peakUsd']) * 100, 1), 'fromSecondLookPct': round((1 - m['capUsd'] / b['secondLookUsd']) * 100, 1)}
(ROOT / 'data/research/parichka-close-2026-12-26.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))
