"""Small JSON-RPC client for the public endpoints the radar reads (no keys).

Robinhood (official RPC): eth_getLogs without a contract address accepts at most 30 000 blocks,
but takes long topic lists (300 wallets tested). Batches of 50 calls are accepted.
"""
import json
import time
import urllib.request
import concurrent.futures as cf

RPC = {'robinhood': ['https://rpc.mainnet.chain.robinhood.com'], 'base': ['https://base-rpc.publicnode.com']}
# Blocks and receipts in bulk (batch(..., fast=True)): publicnode serves them fast (2,000 full blocks in 1.4 s, measured
# 21/12/2026); the official RPC allows ~2 requests a second per cloud IP, and on the GitHub runner the launch window of one
# token (144k blocks) did not finish in 46 min. eth_getLogs and the head stay on the official RPC (publicnode refuses old
# log ranges and runs a little ahead of it). Same split as api/_scan_lib.cjs.
FAST = {'robinhood': ['https://robinhood-rpc.publicnode.com', 'https://rpc.mainnet.chain.robinhood.com']}
UA = {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}
TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
LOG_SPAN = {'robinhood': 30_000, 'base': 10_000}     # blocks per getLogs without a contract address
BLOCK_S = {'robinhood': 0.1, 'base': 0.2}


def pad(address):
    return '0x' + '0' * 24 + address[2:].lower()


def unpad(topic):
    return '0x' + topic[26:].lower()


def _post(chain, payload, timeout=90, attempt=0, urls=None):
    if urls:   # fast endpoint twice (it answers a burst with a short 429), then alternate with the official one
        url = urls[0] if attempt < 2 else urls[attempt % len(urls)]
    else:
        url = RPC[chain][attempt % len(RPC[chain])]
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=timeout))


class RangeTooLarge(RuntimeError):
    pass


_RANGE_WORDS = ('range', 'results', 'too many', 'limit exceeded', 'exceeds limit', 'narrow', 'response size')


def call(chain, method, params, tries=5):
    for i in range(tries):
        try:
            out = _post(chain, {'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}, attempt=i)
            if 'error' in out:
                msg = str(out['error'].get('message', 'rpc error'))
                if method == 'eth_getLogs' and any(w in msg.lower() for w in _RANGE_WORDS):
                    raise RangeTooLarge(msg)       # split the window at once, no point retrying
                raise RuntimeError(msg)
            return out['result']
        except RangeTooLarge:
            raise
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(2 + 4 * i)


def batch(chain, calls, size=50, workers=4, tries=5, fast=False):
    """calls = [(method, params)]; returns the results in order (None where the node failed).
    fast=True: blocks, receipts, code and calls from FAST[chain] first (never eth_getLogs)."""
    chunks = [calls[i:i + size] for i in range(0, len(calls), size)]
    urls = FAST.get(chain) if fast else None

    def run(chunk):
        for i in range(tries):
            try:
                out = _post(chain, [{'jsonrpc': '2.0', 'id': k, 'method': m, 'params': p} for k, (m, p) in enumerate(chunk)], attempt=i,
                            urls=urls)
                if not isinstance(out, list):
                    raise RuntimeError(str(out)[:200])
                by_id = {o.get('id'): o for o in out}
                res = [by_id.get(k, {}).get('result') for k in range(len(chunk))]
                missing = [k for k, r in enumerate(res) if r is None and 'error' in by_id.get(k, {'error': 1})]
                if missing and i < tries - 1 and len(missing) > len(chunk) // 4:
                    raise RuntimeError(f'{len(missing)} failed in batch')
                return res
            except Exception:  # noqa: BLE001
                if i == tries - 1:
                    return [None] * len(chunk)
                time.sleep((1 + 2 * i) if urls else (2 + 4 * i))

    out = []
    with cf.ThreadPoolExecutor(workers) as pool:
        for part in pool.map(run, chunks):
            out += part
    return out


def head(chain):
    return int(call(chain, 'eth_blockNumber', []), 16)


def logs(chain, start, end, topics, address=None, span=None, workers=4, progress=None):
    """getLogs over [start, end] in windows the node accepts; splits a window that fails."""
    span = span or LOG_SPAN[chain]
    windows = [(a, min(a + span - 1, end)) for a in range(start, end + 1, span)]
    done = [0]

    def one(win):
        lo, hi = win
        query = {'fromBlock': hex(lo), 'toBlock': hex(hi), 'topics': topics}
        if address:
            query['address'] = address
        try:
            res = call(chain, 'eth_getLogs', [query], tries=4)
        except Exception:  # noqa: BLE001
            if hi - lo < 50:
                raise
            mid = (lo + hi) // 2
            res = one((lo, mid)) + one((mid + 1, hi))
        done[0] += 1
        if progress and done[0] % 100 == 0:
            progress(done[0], len(windows))
        return res

    out = []
    with cf.ThreadPoolExecutor(workers) as pool:
        for part in pool.map(one, windows):
            out += part
    return out


def block_times(chain, numbers, workers=4):
    numbers = sorted(set(numbers))
    res = batch(chain, [('eth_getBlockByNumber', [hex(n), False]) for n in numbers], workers=workers)
    return {n: int(r['timestamp'], 16) for n, r in zip(numbers, res) if r}
