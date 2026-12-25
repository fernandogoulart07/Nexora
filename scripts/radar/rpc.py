"""Small JSON-RPC client for the public endpoints the radar reads (no keys).

Robinhood (official RPC): eth_getLogs without a contract address accepts at most 30 000 blocks,
but takes long topic lists (300 wallets tested). Batches of 50 calls are accepted.
"""
import json
import queue
import threading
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


MULTICALL = '0xca11bde05977b3631167028862be2a173976ca11'       # Multicall3: the same address on both chains (read 25/12/2026)


def multicall(chain, calls, size=300):
    """calls = [(contract, calldata)]: many reads in one eth_call. Returns the answers in order (hex, None where that contract refused)."""
    out = []
    for i in range(0, len(calls), size):
        part = calls[i:i + size]
        w = lambda n: f'{n:064x}'                                     # noqa: E731
        items = []
        for to, data in part:
            data = data[2:]
            items.append(w(int(to, 16)) + w(1) + w(0x60) + w(len(data) // 2) + data.ljust(-(-len(data) // 64) * 64, '0'))
        heads, at = [], 32 * len(part)
        for x in items:
            heads.append(w(at))
            at += len(x) // 2
        res = call(chain, 'eth_call', [{'to': MULTICALL, 'data': '0x82ad56cb' + w(0x20) + w(len(part)) + ''.join(heads) + ''.join(items)}, 'latest'])[2:]
        num = lambda pos: int(res[2 * pos:2 * pos + 64], 16)          # noqa: E731   (a word at a byte position)
        base = num(0) + 32
        if num(base - 32) != len(part):
            raise RuntimeError('multicall: short answer')
        for k in range(len(part)):
            p = base + num(base + 32 * k)
            q = p + num(p + 32)
            out.append('0x' + res[2 * (q + 32):2 * (q + 32 + num(q))] if num(p) else None)
    return out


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


# Bulk block reads from every endpoint at once (deep_dev.py): on the GitHub runner publicnode gave ~90 blocks/s
# (21/12/2026) and the official RPC allows one batch about every 0.55 s per IP; reading from both roughly doubles it.
# (url, workers, seconds between requests of one worker, pause after a failure)
SPREAD = {'robinhood': [('https://robinhood-rpc.publicnode.com', 6, 0.0, 1.0),
                        ('https://rpc.mainnet.chain.robinhood.com', 1, 0.55, 4.0)]}
STATS = {}


def batch_spread(chain, calls, size=50, tries=12):
    """Like batch(), with the batches shared by the endpoints of SPREAD[chain] (each with its own pace). What a batch
    did not bring (a failure, or an entry the node refused, e.g. publicnode's 'response too large' past ~10 MB) goes back
    to the queue as a smaller batch (any endpoint may take it); after `tries` failures those results stay None."""
    plan = SPREAD.get(chain)
    if not plan:
        return batch(chain, calls, size=size)
    out = [None] * len(calls)
    work = queue.Queue()
    pending = [0]
    lock = threading.Lock()
    for i in range(0, len(calls), size):
        work.put((list(range(i, min(i + size, len(calls)))), 0))
        pending[0] += 1

    def worker(url, gap, pause):
        st = STATS.setdefault(url, {'ok': 0, 'fail': 0})
        while True:
            with lock:
                if pending[0] <= 0:
                    return
            try:
                idx, n = work.get(timeout=0.5)
            except queue.Empty:
                continue
            t0 = time.time()
            got = {}
            try:
                req = urllib.request.Request(url, headers=UA, data=json.dumps(
                    [{'jsonrpc': '2.0', 'id': j, 'method': calls[j][0], 'params': calls[j][1]} for j in idx]).encode())
                res = json.load(urllib.request.urlopen(req, timeout=60))
                if not isinstance(res, list):
                    raise RuntimeError(str(res)[:200])
                got = {o.get('id'): o.get('result') for o in res if isinstance(o, dict) and o.get('result') is not None}
            except Exception:  # noqa: BLE001
                got = {}
            rest = [j for j in idx if j not in got]
            with lock:
                for j, r in got.items():
                    if j in idx:
                        out[j] = r
                st['ok' if not rest else 'fail'] += 1
                pending[0] -= 1
                if rest and n + 1 < tries:
                    half = max(1, len(rest) // 2) if len(rest) == len(idx) and len(idx) > 1 and got == {} and n >= 2 else len(rest)
                    for k in range(0, len(rest), half):          # a batch that keeps failing whole is split in two
                        work.put((rest[k:k + half], n + 1))
                        pending[0] += 1
            if rest:      # the GitHub runner gets ~40% of its batches refused, in bursts: wait longer after each failure
                time.sleep(min(20.0, pause * 1.5 ** n))
            elif gap:
                time.sleep(max(0.0, gap - (time.time() - t0)))

    threads = [threading.Thread(target=worker, args=(u, g, ps), daemon=True) for u, w, g, ps in plan for _ in range(w)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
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
