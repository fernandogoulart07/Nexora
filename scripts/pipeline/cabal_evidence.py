"""Evidências das cabalas (Fase F): quando cada carteira de cada grupo entrou e saiu de cada token, direto da blockchain.

1. Transferências de entrada e de saída de todos os membros dos grupos (data/nexora_cabals.json), desde o início
   da rede, via eth_getLogs no RPC oficial da Elysium (o RPC devolve a hora exata do bloco: blockTimestamp).
2. Por carteira e token: primeira entrada (hora, bloco, transação, de quem veio, quantidade), primeira saída,
   número de entradas e saídas. Transferências entre membros do mesmo grupo ficam guardadas uma a uma.
3. Tokens: símbolo, casas decimais e oferta total (eth_call), criação do token (primeiro mint = T0 do lançamento)
   e preço/FDV/liquidez pelo DexScreener.

Saída: ../../data/nexora_cabal_evidence.json (o build_site.py gera a versão compacta do site).
Uso (dentro de scripts/pipeline): python3 cabal_evidence.py [--chain elysium|robinhood|base] [--finish]

Multirrede (09/12/2026): Robinhood Chain (RPC oficial, até 10 milhões de blocos por consulta) e Base (publicnode, até
50 mil blocos e 20 mil resultados por consulta) usam os grupos de data/nexora_cabals_<rede>.json e gravam
data/nexora_cabal_evidence_<rede>.json. A Elysium continua com os nomes antigos.
"""
import collections, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

DATA = os.environ.get('NEXORA_DATA', '../../data')
CHAIN = sys.argv[sys.argv.index('--chain') + 1] if '--chain' in sys.argv else 'elysium'
CFG = dict(
    elysium=dict(rpc=os.environ.get('ELYSIUM_RPC', 'https://rpc.elysium.kinetiq.xyz'), chunk=1_000_000, dex='elysium',
                 groups='nexora_cabals.json', out='nexora_cabal_evidence.json', raw='cabal_raw.json', back_days=0,
                 src='Elysium RPC (eth_getLogs com blockTimestamp, eth_call) + DexScreener'),
    robinhood=dict(rpc=os.environ.get('ROBINHOOD_RPC', 'https://rpc.mainnet.chain.robinhood.com'), chunk=10_000_000, dex='robinhood',
                   groups='nexora_cabals_robinhood.json', out='nexora_cabal_evidence_robinhood.json', raw='cabal_raw_robinhood.json',
                   back_days=0, mode='token',
                   src='Robinhood Chain RPC (eth_getLogs por token com blockTimestamp, eth_call) + DexScreener'),
    base=dict(rpc=os.environ.get('BASE_RPC', 'https://base-rpc.publicnode.com'), chunk=50_000, dex='base',
              groups='nexora_cabals_base.json', out='nexora_cabal_evidence_base.json', raw='cabal_raw_base.json',
              back_days=14, mode='addr', batch=200,
              src='Base RPC publicnode (eth_getLogs com lista de tokens e blockTimestamp, eth_call) + DexScreener'),
)[CHAIN]
RPC = CFG['rpc']
UA = {'content-type': 'application/json', 'user-agent': 'nexora-research/0.1'}
T = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
ZERO = '0x' + '0' * 64
CHUNK = CFG['chunk']
BATCH = CFG.get('batch', 60)   # endereços por consulta (filtro de tópico com lista)
WORKERS = 3


def post(payload, tries=7, timeout=120):
    err = None
    for i in range(tries):
        try:
            r = urllib.request.Request(RPC, data=json.dumps(payload).encode(), headers=UA)
            return json.load(urllib.request.urlopen(r, timeout=timeout))
        except Exception as e:
            err = e
            time.sleep(2 + 3 * i)
    raise RuntimeError(f'RPC falhou: {err}')


def rpc(m, p, **kw):
    r = post({'jsonrpc': '2.0', 'id': 1, 'method': m, 'params': p}, **kw)
    if 'error' in r:
        raise RuntimeError(str(r['error']))
    return r['result']


def logs(flt, fb, tb):
    """eth_getLogs em [fb, tb], dividindo o intervalo se o RPC recusar"""
    res, s, step = [], fb, tb - fb + 1
    while s <= tb:
        e = min(tb, s + step - 1)
        try:
            # consulta pesada: poucas tentativas curtas e o intervalo é dividido (o mínimo tenta mais)
            res += rpc('eth_getLogs', [dict(flt, fromBlock=hex(s), toBlock=hex(e))],
                       **({} if step <= 500 else dict(tries=3, timeout=40)))
            s = e + 1
        except RuntimeError:
            if step <= 500:
                raise
            step //= 4
    return res


def calls(cs, size=10, pause=.4, rounds=6):
    """eth_call em lotes, com novas tentativas"""
    out = [None] * len(cs)
    todo = list(range(len(cs)))
    for rnd in range(rounds):
        nxt = []
        for i in range(0, len(todo), size):
            idx = todo[i:i + size]
            try:
                r = post([{'jsonrpc': '2.0', 'id': j, 'method': 'eth_call', 'params': [{'to': cs[j][0], 'data': cs[j][1]}, 'latest']} for j in idx])
            except RuntimeError:
                nxt += idx
                continue
            got = {x.get('id'): x for x in (r if isinstance(r, list) else [r])}
            for j in idx:
                if 'result' in got.get(j, {}):
                    out[j] = got[j]['result']
                elif 'error' in got.get(j, {}) and 'revert' in str(got[j]['error']).lower():
                    out[j] = '0x'
                else:
                    nxt.append(j)
            time.sleep(pause)
        if not nxt:
            break
        todo = nxt
        time.sleep(2 + 2 * rnd)
    return out


def block_ts(blocks, size=25, rounds=6):
    """hora de cada bloco, em lotes (a Robinhood devolve blockTimestamp = 0x0 nos logs)"""
    out, todo = {}, sorted(set(blocks))
    for rnd in range(rounds):
        nxt = []
        for i in range(0, len(todo), size):
            idx = todo[i:i + size]
            try:
                r = post([{'jsonrpc': '2.0', 'id': b, 'method': 'eth_getBlockByNumber', 'params': [hex(b), False]} for b in idx])
            except RuntimeError:
                nxt += idx
                continue
            got = {x.get('id'): x for x in (r if isinstance(r, list) else [r])}
            for b in idx:
                res = (got.get(b) or {}).get('result')
                if res and res.get('timestamp'):
                    out[b] = int(res['timestamp'], 16)
                else:
                    nxt.append(b)
            time.sleep(.2)
        if not nxt:
            break
        todo = nxt
        time.sleep(2 + 2 * rnd)
    return out


def fill_ts(raw):
    """completa as horas zeradas a partir do número do bloco"""
    recs = [r[k] for r in raw['agg'].values() for k in ('fi', 'fo') if r.get(k) and not r[k][0]]
    eds = [e for e in raw['edges'] if not e.get('ts')]
    if not recs and not eds:
        return
    need = {x[1] for x in recs} | {e['b'] for e in eds}
    print('buscando a hora de', len(need), 'blocos', flush=True)
    bt = block_ts(need)
    for x in recs:
        x[0] = bt.get(x[1], 0)
    for e in eds:
        e['ts'] = bt.get(e['b'], 0)
    for r in raw['agg'].values():
        if r.get('fo') and not r.get('lo'):
            r['lo'] = r['fo'][0]   # sem a hora da última saída: fica a da primeira


def abi_str(h):
    """decodifica string ABI (ou bytes32) de um eth_call"""
    if not h or h == '0x':
        return None
    b = bytes.fromhex(h[2:])
    try:
        if len(b) >= 96:
            n = int.from_bytes(b[32:64], 'big')
            return b[64:64 + n].decode('utf-8', 'replace').strip('\x00').strip() or None
        return b.rstrip(b'\x00').decode('utf-8', 'replace').strip() or None
    except Exception:
        return None


def block_at(ts, head):
    """primeiro bloco com hora >= ts (busca binária perto da estimativa; nós sem arquivo recusam blocos antigos)"""
    bt = lambda b: int(rpc('eth_getBlockByNumber', [hex(b), False])['timestamp'], 16)
    th = bt(head)
    if th < ts:
        return head
    step = 2000
    per = max(1e-3, (th - bt(head - step)) / step)
    guess = max(0, int(head - (th - ts) / per))
    try:
        lo, hi = max(0, guess - 20000), min(head, guess + 20000)
        while lo > 0 and bt(lo) >= ts:
            lo = max(0, lo - 20000)
        while hi < head and bt(hi) < ts:
            hi = min(head, hi + 20000)
        while lo < hi:
            mid = (lo + hi) // 2
            if bt(mid) < ts:
                lo = mid + 1
            else:
                hi = mid
        return lo
    except RuntimeError:
        return guess   # nó sem histórico de blocos (publicnode da Base): fica a estimativa pelo tempo de bloco


def main():
    G = json.load(open(f'{DATA}/{CFG["groups"]}'))['groups']
    members = sorted({m['address'].lower() for g in G for m in g['members']})
    mset = set(members)
    pad = lambda a: '0x' + '0' * 24 + a[2:]
    head = int(rpc('eth_blockNumber', []), 16)
    start = block_at(time.time() - CFG['back_days'] * 86400, head) if CFG['back_days'] else 0
    print(CHAIN, '| membros', len(members), '| bloco atual', f'{head:,}', '| a partir do bloco', f'{start:,}', flush=True)

    jobs = []
    toks = sorted({p['token_address'].lower() for g in G for m in g['members'] for p in m.get('positions', []) if p.get('token_address')})
    base = {'address': toks} if CFG.get('mode') == 'addr' else {}   # o publicnode da Base exige endereço de contrato
    if CFG.get('mode') == 'token':
        # o RPC da Robinhood só aceita intervalos grandes com UM valor por posição do filtro:
        # então lê todas as transferências de cada token dos grupos e separa as dos membros aqui
        print(CHAIN, '| tokens dos grupos', len(toks), flush=True)
        for t in toks:
            for s in range(start, head + 1, CHUNK):
                jobs.append(('tok', {'address': t, 'topics': [T]}, s, min(head, s + CHUNK - 1)))
    else:
        for s in range(start, head + 1, CHUNK):
            e = min(head, s + CHUNK - 1)
            for i in range(0, len(members), BATCH):
                p = [pad(a) for a in members[i:i + BATCH]]
                jobs.append(('in', dict(base, topics=[T, None, p]), s, e))
                jobs.append(('out', dict(base, topics=[T, p]), s, e))

    agg = collections.defaultdict(lambda: dict(fi=None, fo=None, ni=0, no=0, si=0, so=0, lo=0))
    edges = {}
    done = [0]

    def run(job):
        d, flt, s, e = job
        return d, logs(flt, s, e)

    with ThreadPoolExecutor(WORKERS) as ex:
        for d, L in ex.map(run, jobs):
            done[0] += 1
            for x in L:
                if len(x['topics']) < 3 or len(x['data']) < 66:
                    continue
                tok = x['address'].lower()
                frm = '0x' + x['topics'][1][-40:]
                to = '0x' + x['topics'][2][-40:]
                b = int(x['blockNumber'], 16)
                ts = int(x.get('blockTimestamp') or '0x0', 16)
                li = int(x.get('logIndex') or '0x0', 16)
                v = int(x['data'][2:66], 16)
                if frm not in mset and to not in mset:
                    continue
                for dd in ((d,) if d != 'tok' else ('in', 'out')):
                    rec = (ts, b, li, x['transactionHash'], frm if dd == 'in' else to, str(v))
                    w = to if dd == 'in' else frm
                    if w not in mset:
                        continue
                    r = agg[(w, tok)]
                    if dd == 'in':
                        r['ni'] += 1; r['si'] += v
                        if r['fi'] is None or (b, li) < (r['fi'][1], r['fi'][2]):
                            r['fi'] = rec
                    else:
                        r['no'] += 1; r['so'] += v; r['lo'] = max(r['lo'], ts)
                        if r['fo'] is None or (b, li) < (r['fo'][1], r['fo'][2]):
                            r['fo'] = rec
                if frm in mset and to in mset and frm != to:
                    edges[(x['transactionHash'], li)] = dict(f=frm, t=to, tok=tok, ts=ts, b=b, tx=x['transactionHash'], v=str(v))
            if done[0] % 40 == 0 or done[0] == len(jobs):
                print(f'consultas {done[0]}/{len(jobs)} · pares carteira/token {len(agg):,} · transferências entre membros {len(edges)}', flush=True)

    raw = dict(head=head, agg={f'{w}|{t}': r for (w, t), r in agg.items()}, edges=list(edges.values()))
    json.dump(raw, open(CFG['raw'], 'w'), separators=(',', ':'))
    return finish(G, raw)


def finish(G, raw):
    """detalhes só dos tokens que importam: os listados no grupo e os que muitos membros do mesmo grupo tocaram"""
    head = raw['head']
    fill_ts(raw)
    agg = {tuple(k.split('|')): r for k, r in raw['agg'].items()}
    edges = {(e['tx'], e['b'], e['f'], e['t'], e['tok']): e for e in raw['edges']}
    byw = collections.defaultdict(dict)
    for (w, t), r in agg.items():
        if r['fi']:
            byw[w][t] = r
    per_tok = collections.Counter(t for (w, t), r in agg.items() if r['fi'])
    rel = set()
    gid = {}
    for gi, g in enumerate(G):
        mem = [m['address'].lower() for m in g['members']]
        for w in mem:
            gid.setdefault(w, set()).add(gi)
        c = collections.Counter(t for w in mem for t in byw.get(w, {}))
        need_n = max(2, -(-len(mem) // 5))
        rel |= {t for t, n in c.most_common(12) if n >= need_n}   # o quadro usa no máximo 6 trilhas por grupo
    # transferências entre membros do mesmo grupo também precisam do símbolo
    same = [e for e in edges.values() if gid.get(e['f'], set()) & gid.get(e['t'], set())]
    rel |= {e['tok'] for e in same}
    print('transferências dentro do mesmo grupo', len(same), flush=True)
    toks = sorted(rel)
    print('tokens relevantes para os grupos', len(toks), 'de', len(per_tok), flush=True)
    sy = calls([(t, '0x95d89b41') for t in toks])
    nm = calls([(t, '0x06fdde03') for t in toks])
    dc = calls([(t, '0x313ce567') for t in toks])
    ts_ = calls([(t, '0x18160ddd') for t in toks])
    TK = {}
    for t, a, n, d, s in zip(toks, sy, nm, dc, ts_):
        TK[t] = dict(sym=abi_str(a) or '?', name=abi_str(n) or '', dec=int(d, 16) if d and d != '0x' and len(d) <= 66 else 18,
                     supply=str(int(s, 16)) if s and s != '0x' else '0', members=per_tok[t])
    # mercado (DexScreener, até 30 por chamada)
    for i in range(0, len(toks), 30):
        url = f'https://api.dexscreener.com/tokens/v1/{CFG["dex"]}/' + ','.join(toks[i:i + 30])
        ps = []
        for k in range(4):
            try:
                ps = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'user-agent': 'nexora-research/0.1'}), timeout=40))
                break
            except Exception:
                time.sleep(3 + 3 * k)
        for p in ps or []:
            t = p['baseToken']['address'].lower()
            if t not in TK:
                continue
            liq = float((p.get('liquidity') or {}).get('usd') or 0)
            if 'liq' not in TK[t] or liq > TK[t]['liq']:
                TK[t].update(liq=liq, fdv=float(p.get('fdv') or 0), price=float(p.get('priceUsd') or 0),
                             pair_created=int((p.get('pairCreatedAt') or 0) / 1000), url=p.get('url'), dex=p.get('dexId'),
                             vol24=float((p.get('volume') or {}).get('h24') or 0))
        time.sleep(.4)
    # criação do token = primeiro mint (Transfer vindo do endereço zero), procurado a partir da entrada mais antiga
    first_seen = {}
    for (w, t), r in agg.items():
        if r['fi'] and t in TK:
            first_seen[t] = min(first_seen.get(t, 10**12), r['fi'][1])
    need = list(TK)
    print('procurando a criação de', len(need), 'tokens', flush=True)

    def first_mint(t):
        best, e = None, first_seen[t]
        for k in range(4):
            s = max(0, e - CHUNK + 1)
            L = logs({'address': t, 'topics': [T, ZERO]}, s, e)
            if L:
                x = min(L, key=lambda x: (int(x['blockNumber'], 16), int(x.get('logIndex') or '0x0', 16)))
                best = (int(x['blockNumber'], 16), int(x.get('blockTimestamp') or '0x0', 16))
            elif best:
                break
            if s == 0:
                break
            e = s - 1
        return best

    with ThreadPoolExecutor(WORKERS) as ex:
        for t, m in zip(need, ex.map(first_mint, need)):
            if m:
                TK[t]['created_block'], TK[t]['created_ts'] = m
    zb = block_ts([TK[t]['created_block'] for t in TK if TK[t].get('created_block') is not None and not TK[t].get('created_ts')])
    for t in TK:
        if TK[t].get('created_block') in zb and not TK[t].get('created_ts'):
            TK[t]['created_ts'] = zb[TK[t]['created_block']]

    W = collections.defaultdict(dict)
    for (w, t), r in agg.items():
        if not r['fi'] or t not in TK:
            continue
        o = dict(fi=r['fi'], ni=r['ni'], no=r['no'], si=str(r['si']), so=str(r['so']))
        if r['fo']:
            o['fo'] = r['fo']; o['lo'] = r['lo']
        W[w][t] = o
    json.dump(dict(generated_at=int(time.time()), head=head, chain=CHAIN, source=CFG['src'],
                   note='fi/fo = [hora, bloco, logIndex, tx, contraparte, quantidade bruta]; si/so = soma bruta de entradas/saídas',
                   tokens=TK, wallets=W, edges=sorted(edges.values(), key=lambda e: (e['b'], e['tx']))),
              open(f'{DATA}/{CFG["out"]}', 'w'), separators=(',', ':'))
    print('ok · carteiras', len(W), '· tokens', len(TK), '· transferências entre membros', len(edges), flush=True)


if __name__ == '__main__':
    if '--finish' in sys.argv:   # refaz só a 2ª etapa a partir de cabal_raw.json
        sys.exit(finish(json.load(open(f'{DATA}/{CFG["groups"]}'))['groups'], json.load(open(CFG['raw']))))
    sys.exit(main())
