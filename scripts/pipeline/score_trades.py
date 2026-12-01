"""Pontuação das wallets a partir de trades_ledger.json / trades_raw.json (saída de trades_scan.py).

Regras do projeto (CLAUDE.md, seção 4): PnL %, lucro grande em token recém-lançado,
token barato = mais potencial, peso pelo tamanho da posição, mínimo US$ 20, entrada cedo,
sem robôs, sem cabalas. Foco na rede Elysium: ela preenche a lista primeiro.

Saída em ../../data: nexora_wallets.json/.csv, nexora_cabals.json/.csv, nexora_reserve.json, nexora_tokens.json
"""
import json, math, collections, csv, os, sys

DATA = os.environ.get('NEXORA_DATA', '../../data')
FOCUS = os.environ.get('NEXORA_FOCUS', 'elysium')
TARGET = 50
CAP_PER_TOKEN = int(os.environ.get('NEXORA_CAP', '8'))
clamp = lambda x, a, b: max(a, min(b, x))

raw = json.load(open('trades_raw.json'))
led = json.load(open('trades_ledger.json'))
P = raw['pools']

# ---------- robôs / agregadores
tot_trades = {w: sum(r['nb'] + r['ns'] for r in toks.values()) for w, toks in led.items()}
bots = {w for w, toks in led.items()
        if tot_trades[w] > 60 or len(toks) > 20 or any(r['nb'] + r['ns'] > 40 for r in toks.values())}

# ---------- hits por wallet
hits = collections.defaultdict(list)
for w, toks in led.items():
    if w in bots:
        continue
    for key, r in toks.items():
        if r.get('mult') is None or r['buy_usd'] < 20 or r.get('entry_fdv') in (None, 0):
            continue
        h = max(0.0, r['hours_after_launch'])
        size = clamp(math.log10(r['buy_usd'] / 20 + 1) / 2, 0.1, 1)
        g = clamp(math.log2(max(r['mult'], 1e-3)), -2, 10)
        early = clamp(2 - math.log10(1 + h) / 1.2, 0, 2)
        cheap = 1 + 0.5 * clamp(math.log10(1_000_000 / max(r['entry_fdv'], 1)), 0, 2)
        s = g * size * (0.5 + early) * cheap if g > 0 else g * size * 0.5
        hits[w].append(dict(t=key, s=s, mult=r['mult'], buy=r['buy_usd'], sell=r['sell_usd'], held=r.get('held_usd', 0),
                            fdv=r['entry_fdv'], h=h, nb=r['nb'], ns=r['ns'], first=r['first']))

def points(w):
    H = hits[w]; wins = [x for x in H if x['mult'] > 1.5]
    return sum(x['s'] for x in H) * (1 + 0.5 * max(0, len(wins) - 1)), len(wins)

# ---------- cabalas
groups = collections.defaultdict(set)
by_tok = collections.defaultdict(list)
for w, H in hits.items():
    for x in H:
        by_tok[x['t']].append((w, x))
for t, mem in by_tok.items():
    sym = P[t]['sym']
    # mesmo padrão de compras/vendas e tamanho
    pat = collections.defaultdict(list)
    for w, x in mem:
        if x['nb'] + x['ns'] >= 3:
            pat[(x['nb'], x['ns'], round(math.log10(max(x['buy'], 1)) * 5))].append(w)
    for k, ws in pat.items():
        if len(ws) >= 4:
            groups[f"PATTERN|{t}|{k}"] |= set(ws)
    # entradas sincronizadas: >=4 wallets com 1ª compra no mesmo minuto e tamanho parecido (bundle)
    srt = sorted(mem, key=lambda m: m[1]['first'])
    for i in range(len(srt)):
        win = [srt[i]]
        for j in range(i + 1, len(srt)):
            if srt[j][1]['first'] - srt[i][1]['first'] > 60:
                break
            win.append(srt[j])
        if len(win) >= 4:
            sizes = sorted(m[1]['buy'] for m in win); med = sizes[len(sizes) // 2]
            sim = [m[0] for m in win if 0.7 <= m[1]['buy'] / med <= 1.3]
            if len(sim) >= 4:
                groups[f"SYNC|{t}|{int(srt[i][1]['first'] // 60)}"] |= set(sim)
    # bundle de carteiras de um token só
    # (sniper de lançamento: nenhuma outra atividade, entrada nos primeiros 30 min, >=5 em até 120 s)
    solo = sorted([m for m in mem if len(led[m[0]]) == 1 and m[1]['h'] <= 0.5], key=lambda m: m[1]['first'])
    for i in range(len(solo)):
        win = [solo[i]] + [m for m in solo[i + 1:] if m[1]['first'] - solo[i][1]['first'] <= 120]
        if len(win) >= 5:
            groups[f"FRESH|{t}|{int(solo[i][1]['first'] // 120)}"] |= {m[0] for m in win}
# entre tokens: pares que entram juntos (<=120 s) em >=2 tokens
pair = collections.Counter()
multi = {w for w, H in hits.items() if len(H) >= 2}
for t, mem in by_tok.items():
    L = sorted((x['first'], w) for w, x in mem if w in multi)
    for i in range(len(L)):
        j = i + 1
        while j < len(L) and L[j][0] - L[i][0] <= 120:
            if L[j][1] != L[i][1]:
                pair[tuple(sorted((L[i][1], L[j][1])))] += 1
            j += 1
adj = collections.defaultdict(set)
for (a, b), n in pair.items():
    if n >= 2:
        adj[a].add(b); adj[b].add(a)
seen = set(); mc = 0
for a in list(adj):
    if a in seen:
        continue
    comp = []; st = [a]
    while st:
        x = st.pop()
        if x in seen:
            continue
        seen.add(x); comp.append(x); st += adj[x]
    if len(comp) >= 3:
        mc += 1; groups[f"MULTI|{mc}"] |= set(comp)
# junta grupos sobrepostos (>=30% do menor)
gids = list(groups); par = {g: g for g in gids}
def F(x):
    while par[x] != x:
        par[x] = par[par[x]]; x = par[x]
    return x
owner = collections.defaultdict(list)
for g in gids:
    for w in groups[g]:
        owner[w].append(g)
ov = collections.Counter()
for w, gs in owner.items():
    for i in range(len(gs)):
        for j in range(i + 1, len(gs)):
            ov[tuple(sorted((gs[i], gs[j])))] += 1
for (x, y), n in ov.items():
    if n >= 0.3 * min(len(groups[x]), len(groups[y])):
        par[F(x)] = F(y)
merged = collections.defaultdict(set); kinds = collections.defaultdict(set)
for g in gids:
    merged[F(g)] |= groups[g]; kinds[F(g)].add(g.split('|')[0])
cabal_of = {}
for r, ws in merged.items():
    for w in ws:
        cabal_of[w] = r

# ---------- linhas de saída
def row(w, rank=None):
    p, wins = points(w); best = max(hits[w], key=lambda x: x['s']); bp = P[best['t']]
    return dict(rank=rank, address=w, chain=bp['net'], points=round(p, 2), best_token=bp['sym'],
                best_token_address=bp['token'], best_multiple=round(best['mult'], 2), entry_fdv_usd=round(best['fdv']),
                bought_usd=round(best['buy'], 2), realized_usd=round(best['sell'], 2), holding_usd=round(best['held'], 2),
                hours_after_launch=round(best['h'], 2), tokens_traded=len(hits[w]), winning_tokens=wins,
                tx_count=tot_trades[w],
                positions=[dict(token=P[x['t']]['sym'], token_address=P[x['t']]['token'], chain=P[x['t']]['net'],
                                bought_usd=round(x['buy'], 2), realized_usd=round(x['sell'], 2), holding_usd=round(x['held'], 2),
                                multiple=round(x['mult'], 2), entry_fdv_usd=round(x['fdv']), hours_after_launch=round(x['h'], 2),
                                first_buy_ts=int(x['first'])) for x in sorted(hits[w], key=lambda x: -x['s'])])

clean = [w for w in hits if w not in cabal_of and points(w)[0] > 0]
clean.sort(key=lambda w: (-(P[max(hits[w], key=lambda x: x['s'])['t']]['net'] == FOCUS), -points(w)[0]))
main, per_tok = [], collections.Counter()
for w in clean:
    bt = max(hits[w], key=lambda x: x['s'])['t']
    if points(w)[1] < 2 and per_tok[bt] >= CAP_PER_TOKEN:
        continue
    per_tok[bt] += 1; main.append(w)
    if len(main) == TARGET:
        break
main.sort(key=lambda w: -points(w)[0])
main_rows = [row(w, i + 1) for i, w in enumerate(main)]
mainset = set(main)
reserve_rows = [row(w) for w in clean if w not in mainset][:60]

cab = []
for r, ws in merged.items():
    ws = sorted(ws, key=lambda w: -points(w)[0]); lead = ws[0]
    hs = [max(hits[w], key=lambda x: x['s']) for w in ws]
    toks = sorted({P[x['t']]['sym'] for x in hs})
    cab.append(dict(type=' + '.join(sorted({'PATTERN': 'same-pattern', 'SYNC': 'synchronized-entry', 'MULTI': 'multi-token', 'FRESH': 'single-token-bundle'}[k] for k in kinds[r])),
                    chain=sorted({P[x['t']]['net'] for x in hs}), token=', '.join(toks), size=len(ws),
                    total_bought_usd=round(sum(x['buy'] for x in hs)), total_realized_usd=round(sum(x['sell'] for x in hs)),
                    total_holding_usd=round(sum(x['held'] for x in hs)),
                    median_multiple=round(sorted(x['mult'] for x in hs)[len(hs) // 2], 2), principal=row(lead),
                    members=[dict(address=w, points=round(points(w)[0], 2), principal=(w == lead)) for w in ws]))
cab.sort(key=lambda g: -(g['total_realized_usd'] + g['total_holding_usd'] - g['total_bought_usd']))
for i, g in enumerate(cab, 1):
    g['group_id'] = f"CABALA-{i:03d}"; g['rank'] = i; g['principal']['cabal_id'] = g['group_id']

used = {p['token_address'] for r in main_rows for p in r['positions']}
tokens = [dict(chain=p['net'], address=p['token'], symbol=p['sym'], name=p['name'], pool=p['pool'], dex=p['dex'],
               created_ts=int(p['created']), fdv_usd=round(p['fdv']), liquidity_usd=round(p['liq']), price_usd=p['price'],
               volume_24h_usd=round(p['vol24']), change_24h_pct=p['chg24'])
          for p in P.values() if p['token'] in used]

meta = dict(generated_at=__import__('datetime').date.today().isoformat(), source='GeckoTerminal public trades (last 300 trades per pool, >= US$20)',
            chains=sorted({r['chain'] for r in main_rows}), focus=FOCUS,
            method='Pontos = log2(múltiplo) x tamanho da posição x (0,5 + entrada cedo) x token barato; bônus por acertar vários tokens. '
                   'Sem robôs/agregadores e sem cabalas (mesmo padrão, entrada sincronizada, entre tokens).')
os.makedirs(DATA, exist_ok=True)
json.dump(dict(meta, list='principal', wallets=main_rows), open(f'{DATA}/nexora_wallets.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(meta, list='reserva', wallets=reserve_rows), open(f'{DATA}/nexora_reserve.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(meta, list='cabalas', groups=cab), open(f'{DATA}/nexora_cabals.json', 'w'), indent=1, ensure_ascii=False)
json.dump(dict(meta, list='tokens', tokens=tokens), open(f'{DATA}/nexora_tokens.json', 'w'), indent=1, ensure_ascii=False)
flat = [{k: v for k, v in r.items() if k != 'positions'} for r in main_rows]
with open(f'{DATA}/nexora_wallets.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(flat[0])); wr.writeheader(); wr.writerows(flat)
with open(f'{DATA}/nexora_cabals.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['cabal_id', 'tipo', 'rede', 'token', 'tamanho', 'principal', 'address', 'points', 'mult_mediano'])
    for g in cab:
        for m in g['members']:
            wr.writerow([g['group_id'], g['type'], '/'.join(g['chain']), g['token'], g['size'], 'SIM' if m['principal'] else '', m['address'], m['points'], g['median_multiple']])

print('wallets com trades', len(led), '| robôs/agregadores', len(bots), '| pontuadas', len(hits), '| em cabala', len(cabal_of), '| limpas', len(clean))
print('principal', len(main_rows), collections.Counter(r['chain'] for r in main_rows), '| tokens', len(tokens), '| cabalas', len(cab))
for r in main_rows[:15]:
    print(r['rank'], r['chain'], r['address'], r['points'], r['best_token'], f"x{r['best_multiple']}", f"fdv ${r['entry_fdv_usd']:,}", f"{r['hours_after_launch']}h", f"{r['winning_tokens']}/{r['tokens_traded']}")
