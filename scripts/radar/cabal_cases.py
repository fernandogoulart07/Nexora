"""NEXORA CABALS cases from the wallets the V3 map left out for being coordinated (owner, 20/12/2026: "cruze os dados do
que for cabala e monte um novo arquivo no Cabals com as carteiras descartadas por ser cabalas").

Input: data/nexora_wallet_scores.json (scripts/radar/wallet_history.py) and the 30-day transfer logs of its cache.
Links between candidate wallets (each one is evidence, none alone is proof of fraud):
  sync   first paid buy of the same token in the same block on 3+ tokens (SYNCHRONIZED_ENTRIES)
  fund   same funder group of the owner's CUBS report (SHARED_FUNDING_GROUP)
  link   token transfers between the two wallets (not swaps, not ETH or stables)
Groups = connected parts of that graph with 3+ wallets (or 2 wallets with sync AND link). A group whose members are
mostly in an older case already is skipped (it was investigated there).

Output: new groups in data/nexora_cabals_robinhood.json (CABALA-HOOD-102 onward; listed first, so the newest cases
open first) and their on-chain evidence merged into data/nexora_cabal_evidence_robinhood.json, built from the same
transfer logs by scripts/pipeline/cabal_evidence.py finish(). Each new group carries `v3` (when) and `offMap` (members
that would have been on the map by score and results, left out for the cabal rule).

Uso: NEXORA_CACHE=PASTA python3 scripts/radar/cabal_cases.py [--dry]
"""
import collections
import glob
import json
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / 'scripts'))
import rpc  # noqa: E402
import wallets_v3  # noqa: E402

CACHE = Path(os.environ.get('NEXORA_CACHE', '/tmp/nexora-cache'))
GROUPS_FILE = ROOT / 'data/nexora_cabals_robinhood.json'
EVIDENCE_FILE = ROOT / 'data/nexora_cabal_evidence_robinhood.json'
PREFIX = 'CABALA-HOOD-'
QUOTE = {'0x0bd7d308f8e1639fab988df18a8011f41eacad73', '0x5fc5360d0400a0fd4f2af552add042d716f1d168'}   # WETH, USDG
MIN_SIZE = 3
MAX_LISTED = 4


def old_members():
    out = {}
    for f in ('nexora_cabals_robinhood.json', 'nexora_cabals_base.json', 'nexora_cabals.json'):
        p = ROOT / 'data' / f
        if not p.exists():
            continue
        for g in json.loads(p.read_text())['groups']:
            if g.get('v3'):
                continue          # cases of an earlier run of this script are rebuilt, not counted as old
            gid = g.get('group_id') or g['principal'].get('cabal_id')
            for m in g['members']:
                out.setdefault(m['address'].lower(), gid)
    return out


def graph(scores):
    by = {w['address']: w for w in scores['wallets']}
    edges = collections.defaultdict(lambda: collections.Counter())
    for w in scores['wallets']:
        a = w['address']
        for b in w.get('syncWith') or []:
            if b in by:
                edges[a][b] |= 1
        for b, n in (w.get('linkWith') or {}).items():
            if b in by:
                edges[a][b] |= 2
    fund = collections.defaultdict(list)
    for w in scores['wallets']:
        for r in w.get('reasons') or []:
            if r.startswith('SHARED_FUNDING_GROUP:'):
                fund[r.split(':', 1)[1]].append(w['address'])
    for gid, ms in fund.items():
        for a in ms:
            for b in ms:
                if a != b:
                    edges[a][b] |= 4
    for a in list(edges):                 # a link seen from one side only (syncWith is capped) holds both ways
        for b, k in list(edges[a].items()):
            edges[b][a] |= k
    return by, edges


def components(edges):
    seen, out = set(), []
    for a in list(edges):
        if a in seen:
            continue
        stack, comp = [a], set()
        while stack:
            x = stack.pop()
            if x in comp:
                continue
            comp.add(x)
            stack += [y for y in edges[x] if y not in comp]
        seen |= comp
        out.append(comp)
    return out


def would_map(w, cut):
    st = w.get('stats') or {}
    return (w.get('score') or 0) >= cut and (st.get('closed') or 0) >= wallets_v3.MIN_CLOSED and (st.get('realized_pnl_usd') or 0) > 0


def build_groups(scores, old):
    by, edges = graph(scores)
    groups = []
    for comp in components(edges):
        kinds = collections.Counter()
        for a in comp:
            for b, k in edges[a].items():
                if b in comp:
                    for bit, name in ((1, 'sync'), (2, 'link'), (4, 'fund')):
                        if k & bit:
                            kinds[name] += 1
        if len(comp) < MIN_SIZE and not (len(comp) == 2 and kinds['sync'] and kinds['link']):
            continue
        prior = collections.Counter(old[a] for a in comp if a in old)
        if prior and prior.most_common(1)[0][1] >= 0.5 * len(comp):
            continue
        members = sorted(comp, key=lambda a: -(by[a].get('score') or 0))
        # tokens of the case: bought by the most members, then the tightest entries (same second)
        buys = collections.defaultdict(dict)
        for a in members:
            for p in by[a].get('positions') or []:
                if p['buys'] and p.get('firstBuyAt') and p['token'] not in QUOTE and p['buyUsd'] >= wallets_v3.MIN_POSITION_USD:
                    buys[p['token']][a] = p
        def tight(tok):
            ts = sorted(p['firstBuyAt'] for p in buys[tok].values())
            return sum(1 for x, y in zip(ts, ts[1:]) if y - x <= 2)
        toks = sorted((t for t in buys if len(buys[t]) >= 2), key=lambda t: (-len(buys[t]), -tight(t)))
        if not toks:
            continue
        meta = scores.get('tokenMeta') or {}
        market = scores.get('market') or {}
        sym = lambda t: ((market.get(t) or {}).get('sym') or (meta.get(t) or {}).get('sym') or '?').lstrip('$').strip()[:20] or '?'
        lanes = toks[:6]
        listed = []
        for t in lanes:
            if sym(t) not in listed:
                listed.append(sym(t))
        types = ['synchronized-entry'] if kinds['sync'] else []
        if sum(1 for t in lanes if tight(t) >= 1) >= 2:
            types.append('multi-token')
        if kinds['fund'] or kinds['link']:
            types.append('same-pattern')
        types = types or ['same-pattern']
        out_m, pos_all = [], []
        for a in members:
            w = by[a]
            ps = []
            for t in lanes:
                p = buys[t].get(a)
                if p:
                    ps.append(dict(token=sym(t), token_address=t, bought_usd=round(p['buyUsd'], 2), realized_usd=round(p['sellUsd'] or 0, 2),
                                   multiple=round(p['multiple'], 2) if p.get('multiple') is not None else None,
                                   holding_usd=round(p.get('openUsd') or 0, 2), first_buy_ts=int(p['firstBuyAt'])))
            pos_all += ps
            out_m.append(dict(address=a, points=round(w.get('score') or 0, 2), principal=False,
                              reasons=w.get('reasons') or [], positions=sorted(ps, key=lambda x: x['first_buy_ts'])))
        out_m[0]['principal'] = True
        head = out_m[0]
        best = max(head['positions'], key=lambda x: x['multiple'] or 0) if head['positions'] else {}
        mults = [p['multiple'] for p in pos_all if p['multiple'] is not None]
        cut = wallets_v3.MIN_SCORE
        groups.append(dict(
            type=' + '.join(types), chain=['robinhood'], token=', '.join(listed[:MAX_LISTED]), size=len(members),
            total_bought_usd=round(sum(p['bought_usd'] for p in pos_all)), total_realized_usd=round(sum(p['realized_usd'] for p in pos_all)),
            total_holding_usd=round(sum(p['holding_usd'] for p in pos_all)), median_multiple=round(statistics.median(mults), 2) if mults else None,
            principal=dict(rank=None, address=head['address'], chain='robinhood', points=head['points'], best_token=best.get('token'),
                           best_token_address=best.get('token_address'), best_multiple=best.get('multiple'),
                           bought_usd=round(sum(p['bought_usd'] for p in head['positions']), 2),
                           realized_usd=round(sum(p['realized_usd'] for p in head['positions']), 2),
                           holding_usd=round(sum(p['holding_usd'] for p in head['positions']), 2),
                           tokens_traded=len(head['positions']), positions=head['positions']),
            members=out_m, v3=scores['observedAt'], links={k: v // 2 for k, v in kinds.items()},
            offMap=[a for a in members if would_map(by[a], cut)],
            alreadyIn=sorted({old[a] for a in members if a in old}),
        ))
    groups.sort(key=lambda g: (-len(g['offMap']), -g['size']))
    return groups


def transfer_rows():
    files = sorted(glob.glob(str(CACHE / 'transfers_*.json')), key=os.path.getmtime)
    if not files:
        raise SystemExit('no transfer logs in the cache: run wallet_history.py first (same NEXORA_CACHE)')
    return json.loads(Path(files[-1]).read_text())


def evidence(groups):
    """cabal_evidence.finish() over the members' 30-day transfers (the same logs the scores used)."""
    members = {m['address'] for g in groups for m in g['members']}
    agg, edges = {}, {}
    for b, li, h, tok, fr, to, data in transfer_rows():
        if (fr not in members and to not in members) or tok in QUOTE:
            continue      # WETH / USDG are the money of the swaps, not a case token (and minted in every block)
        v = int(data, 16) if data and data != '0x' else 0
        for w, d, other in ((to, 'in', fr), (fr, 'out', to)):
            if w not in members:
                continue
            r = agg.setdefault(f'{w}|{tok}', dict(fi=None, fo=None, ni=0, no=0, si=0, so=0, lo=0))
            rec = [0, b, li, h, other, str(v)]
            if d == 'in':
                r['ni'] += 1
                r['si'] += v
                if r['fi'] is None or (b, li) < (r['fi'][1], r['fi'][2]):
                    r['fi'] = rec
            else:
                r['no'] += 1
                r['so'] += v
                if r['fo'] is None or (b, li) < (r['fo'][1], r['fo'][2]):
                    r['fo'] = rec
        if fr in members and to in members and fr != to:
            edges[(h, li)] = dict(f=fr, t=to, tok=tok, ts=0, b=b, tx=h, v=str(v))
    # block times the wallet history already read (same logs); cabal_evidence asks the RPC only for the missing ones
    times = {}
    for f in sorted(glob.glob(str(CACHE / 'blocktimes_*.json')), key=os.path.getmtime):
        times.update({int(k): v for k, v in json.loads(Path(f).read_text()).items()})
    for r in agg.values():
        for k in ('fi', 'fo'):
            if r[k]:
                r[k][0] = times.get(r[k][1], 0)
    for e in edges.values():
        e['ts'] = times.get(e['b'], 0)
    tmp = tempfile.mkdtemp(prefix='nexora-cabal-')
    (Path(tmp) / 'nexora_cabals_robinhood.json').write_text(json.dumps({'groups': groups}))
    os.environ['NEXORA_DATA'] = tmp
    sys.argv = [sys.argv[0], '--chain', 'robinhood']
    cwd = os.getcwd()
    os.chdir(tmp)
    sys.path.insert(0, str(ROOT / 'scripts/pipeline'))
    import cabal_evidence  # noqa: E402  (reads --chain and NEXORA_DATA at import)
    cabal_evidence.WORKERS = 5
    def logs(flt, fb, tb, budget=90):
        """cabal_evidence.logs with a time limit: a token minted in nearly every block would split the 10M-block launch
        query for hours; after `budget` seconds the launch stays unknown"""
        t0, res, s, step = time.time(), [], fb, tb - fb + 1
        while s <= tb:
            if time.time() - t0 > budget:
                print('  launch block not found in time for', flt.get('address'), flush=True)
                return res
            e = min(tb, s + step - 1)
            try:
                res += cabal_evidence.rpc('eth_getLogs', [dict(flt, fromBlock=hex(s), toBlock=hex(e))],
                                          **({} if step <= 500 else dict(tries=3, timeout=40)))
                s = e + 1
            except RuntimeError:
                if step <= 500:
                    raise
                step //= 4
        return res
    cabal_evidence.logs = logs
    cabal_evidence.finish(groups, dict(head=rpc.head('robinhood'), agg=agg, edges=list(edges.values())))
    os.chdir(cwd)
    return json.loads((Path(tmp) / 'nexora_cabal_evidence_robinhood.json').read_text())


def merge_evidence(new):
    old = json.loads(EVIDENCE_FILE.read_text())
    for t, v in new['tokens'].items():
        if t in old['tokens']:
            v = dict(v, members=old['tokens'][t].get('members', 0) + v.get('members', 0))
        old['tokens'][t] = v
    for w, toks in new['wallets'].items():
        old['wallets'].setdefault(w, {}).update(toks)
    seen = {(e['tx'], e['f'], e['t'], e['tok']) for e in old['edges']}
    old['edges'] += [e for e in new['edges'] if (e['tx'], e['f'], e['t'], e['tok']) not in seen]
    old['edges'].sort(key=lambda e: (e['b'], e['tx']))
    old['generated_at'] = new['generated_at']
    old['head'] = max(old.get('head') or 0, new.get('head') or 0)
    old['note_v3'] = 'Cases CABALA-HOOD-102+ (20/12/2026): 30-day transfer logs of the V3 wallet history (scripts/radar/cabal_cases.py).'
    EVIDENCE_FILE.write_text(json.dumps(old, separators=(',', ':')))


def main(dry=False):
    scores = json.loads((ROOT / 'data/nexora_wallet_scores.json').read_text())
    old = old_members()
    groups = build_groups(scores, old)
    data = json.loads(GROUPS_FILE.read_text())
    kept = [g for g in data['groups'] if not g.get('v3')]
    first = max(int(g['group_id'].rsplit('-', 1)[1]) for g in kept) + 1
    for i, g in enumerate(groups):
        g['group_id'] = f'{PREFIX}{first + i:03d}'
        g['rank'] = first + i
        g['principal']['cabal_id'] = g['group_id']
    print('new cases', len(groups), 'wallets', sum(g['size'] for g in groups), 'off the map', sum(len(g['offMap']) for g in groups))
    for g in groups[:40]:
        print(f"  {g['group_id']} {g['size']:>3} wallets · off map {len(g['offMap']):>2} · {g['type']} · {g['token']} · links {g['links']}"
              + (f" · also in {','.join(g['alreadyIn'])}" if g['alreadyIn'] else ''))
    if dry:
        return
    ev = evidence(groups)
    merge_evidence(ev)
    data['groups'] = groups + kept
    data['generated_at'] = scores['observedAt'][:10]     # footer of the page: date of the newest cases on this chain
    data['v3_cases'] = dict(at=scores['observedAt'], n=len(groups), ids=[g['group_id'] for g in groups],
                            source='scripts/radar/cabal_cases.py (30-day on-chain history of the V3 candidates)')
    GROUPS_FILE.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
    print('written', GROUPS_FILE.name, len(data['groups']), 'groups;', EVIDENCE_FILE.name, 'wallets', len(ev['wallets']), 'tokens', len(ev['tokens']))


if __name__ == '__main__':
    main('--dry' in sys.argv)
