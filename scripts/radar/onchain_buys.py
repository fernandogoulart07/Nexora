"""On-chain buys of the radar lot wallets that receive the tokens themselves.

A wallet counts only when the token of its recorded buy landed in the wallet itself
(receipt of the source's buy transaction). Wallets whose tokens went to another contract
(bot or smart-account executors) are reported, not expanded.

For the counted wallets it reads ERC-20 Transfer logs to them from the official RPC of each
network, for candidate tokens (the lot tokens + the tokens of the recent pools in
trades_raw.json), over the last DAYS days. A log is a buy only when the tokens came out of
the token's own pool (no airdrops, no transfers from others). USD comes from the public trade
when the same transaction is in trades_raw.json; otherwise it stays empty (never zero).

Output: links appended to data/nexora_radar_wallet_tokens.json (key "onchain"), plus the
attribution report (key "attribution").
Uso: python3 scripts/radar/onchain_buys.py PASTA_COM_trades_raw.json [DAYS]
"""
import concurrent.futures as cf
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RPC = {'robinhood': ['https://rpc.mainnet.chain.robinhood.com'], 'base': ['https://base-rpc.publicnode.com']}
SPAN = {'robinhood': 100_000, 'base': 50_000}          # block limits of each RPC for list filters
BLOCK_S = {'robinhood': 0.1, 'base': 0.2}
TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
pad = lambda a: '0x' + '0' * 24 + a[2:].lower()


def call(chain, method, params, tries=4):
    for i in range(tries):
        try:
            url = RPC[chain][i % len(RPC[chain])]   # rotate public endpoints on rate limits
            req = urllib.request.Request(url, data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode(),
                                         headers={'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'})
            out = json.load(urllib.request.urlopen(req, timeout=60))
            if 'error' in out:
                raise RuntimeError(out['error'].get('message'))
            return out['result']
        except Exception as exc:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(3 + 6 * i)   # public endpoints answer 403 when pressed


def attribution(links):
    """Which lot wallets received the token of their recorded buy."""
    def one(link):
        receipt = call(link['chain'], 'eth_getTransactionReceipt', [link['buyTx']])
        receivers = {'0x' + log['topics'][2][26:] for log in receipt['logs']
                     if len(log['topics']) == 3 and log['topics'][0] == TRANSFER and log['address'].lower() == link['token']}
        tx = call(link['chain'], 'eth_getTransactionByHash', [link['buyTx']])
        return (link['chain'], link['wallet']), {'receivesTokens': link['wallet'] in receivers, 'txTo': tx['to'],
                                                 'receivers': sorted(receivers), 'tx': link['buyTx']}
    with cf.ThreadPoolExecutor(6) as pool:
        return dict(pool.map(one, links))


def main(folder, days):
    raw = json.loads((Path(folder) / 'trades_raw.json').read_text())
    lot = json.loads((ROOT / 'data/nexora_radar_lote.json').read_text())
    source_links = json.loads((ROOT / 'data/nexora_radar_links.json').read_text())['links']
    out_file = ROOT / 'data/nexora_radar_wallet_tokens.json'
    out = json.loads(out_file.read_text())
    attrib = attribution(source_links)
    usd_by_tx = {(p['net'], t['tx'], t['w']): t['usd'] for k, p in raw['pools'].items() for t in raw['trades'].get(k, [])}
    pools = {}
    for p in raw['pools'].values():
        pools[(p['net'], p['token'].lower())] = p['pool'].lower()
    for t in lot['tokens']:
        if t['status'] != 'DESCARTADO':
            pools[(t['network'], t['contract'].lower())] = t['pool'].lower()
    links = []
    for chain in ('robinhood', 'base'):
        wallets = sorted(w for (c, w), a in attrib.items() if c == chain and a['receivesTokens'])
        tokens = sorted(t for (c, t) in pools if c == chain)
        if not wallets or not tokens:
            continue
        head = int(call(chain, 'eth_blockNumber', []), 16)
        start = head - int(days * 86400 / BLOCK_S[chain])
        logs = []
        ranges = [(a, min(a + SPAN[chain] - 1, head)) for a in range(start, head + 1, SPAN[chain])]

        size = 5 if chain == 'base' else 20
        chunks = [tokens[i:i + size] for i in range(0, len(tokens), size)]   # public RPCs refuse long address lists
        jobs = [(rng, chunk) for rng in ranges for chunk in chunks]

        def get(job):
            (lo, hi), chunk = job
            return call(chain, 'eth_getLogs', [{'address': chunk, 'fromBlock': hex(lo), 'toBlock': hex(hi),
                                                'topics': [TRANSFER, None, [pad(w) for w in wallets]]}], tries=6)
        with cf.ThreadPoolExecutor(3) as pool:
            for part in pool.map(get, jobs):
                logs += part
        print(chain, 'wallets', len(wallets), 'tokens', len(tokens), 'blocks', head - start, 'logs', len(logs), flush=True)
        # A buy is a transfer that comes out of the token's own pool (the pool pays the
        # buyer). Transfers from anyone else (airdrops, other wallets) do not count.
        first = {}
        for log in logs:
            wallet, token = '0x' + log['topics'][2][26:], log['address'].lower()
            if '0x' + log['topics'][1][26:] != pools[(chain, token)]:
                continue
            key, block = (wallet, token), int(log['blockNumber'], 16)
            if key not in first or block < first[key][0]:
                first[key] = (block, log['transactionHash'])
        blocks = sorted({hex(b) for b, _ in first.values()})
        with cf.ThreadPoolExecutor(6) as pool:
            when = dict(zip(blocks, pool.map(lambda b: int(call(chain, 'eth_getBlockByNumber', [b, False])['timestamp'], 16), blocks)))
        first = {k: (when[hex(b)], tx) for k, (b, tx) in first.items()}
        for (wallet, token), (at, tx) in first.items():
            links.append(dict(chain=chain, wallet=wallet, token=token, pool=pools[(chain, token)], buyTx=tx,
                              buyAt=datetime.fromtimestamp(at, timezone.utc).isoformat(),
                              buyUsd=round(usd_by_tx[(chain, tx, wallet)], 2) if (chain, tx, wallet) in usd_by_tx else None,
                              sellTx=None, sellAt=None, sellUsd=None, source='rpc_transfer_log'))
    known = {(l['chain'], l['wallet'], l['token']) for l in out['links']}
    out['links'] += [l for l in links if (l['chain'], l['wallet'], l['token']) not in known]
    out['onchainWindowDays'] = days
    out['attribution'] = {f'{c}:{w}': a for (c, w), a in attrib.items()}
    # Tokens of on-chain links that are not listed yet: same policy filters as wallet_tokens.py.
    sys.path.insert(0, str(Path(__file__).parent))
    from wallet_tokens import token_row
    policy = json.loads((ROOT / 'risk-intelligence/policy.json').read_text())
    listed = {(t['network'], t['contract']) for t in out['tokens']} | {(t['network'], t['contract'].lower()) for t in lot['tokens']}
    scan = {(p['net'], p['token'].lower()): p for p in raw['pools'].values()}
    for l in links:
        k = (l['chain'], l['token'])
        if k in listed or k not in scan:
            continue
        row, reason = token_row(scan[k], policy)
        if row:
            out['tokens'].append(row)
        else:
            out.setdefault('rejected', {})[f'{k[0]}:{k[1]}'] = reason
        listed.add(k)
    out_file.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    real = sum(1 for a in attrib.values() if a['receivesTokens'])
    print('attribution: wallets that receive tokens', real, 'of', len(attrib), '| new on-chain links', len(links))


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 7)
