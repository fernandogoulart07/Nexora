"""Manifesto do recorte: lê o JSON congelado da Elysium, valida os números do filme e calcula o layout do grafo.
Uso: python3 manifest.py CAMINHO_DO_JSON  -> manifest.json"""
import json, math, os, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(sys.argv[1]))

W = {w['id']: w for w in src['wallets']}
T = {t['id']: t for t in src['tokens']}
L = src['links']
WA = {w['address'].lower(): w for w in src['wallets']}


def short(a):
    return '0x' + a[2:6].upper() + '…' + a[-4:].upper()


def hshort(h):
    return h[:8] + '…' + h[-4:]


# ---------- validação ----------
c = src['counts']
checks = []


def ok(name, cond):
    checks.append((name, bool(cond)))
    if not cond:
        print('FALHOU:', name)


ok('network Elysium / 99901 / bloco 20,345,112', src['network'] == 'Elysium' and src['chain_id'] == 99901 and src['block_number'] == 20345112)
ok('snapshot 2026-12-08 18:03 BRT', src['snapshot_at'].startswith('2026-12-08T18:03'))
ok('mercado 18:07 BRT', src['market_observed_at'].startswith('2026-12-08T18:07'))
ok('coorte 2026-12-01', src['wallet_cohort_date'] == '2026-12-01')
ok('50 wallets', len(W) == 50 == c['wallets'])
ok('260 tokens', len(T) == 260 == c['tokens'])
ok('671 links', len(L) == 671 == c['links'])
ok('44 held', sum(l['kind'] == 'held' for l in L) == 44 == c['held_links'])
ok('627 activity', sum(l['kind'] == 'activity' for l in L) == 627 == c['activity_links'])
ok('links ligam só wallets e tokens do recorte', all(l['wallet_id'] in W and l['token_id'] in T for l in L))
ok('50 wallets com vínculo', len({l['wallet_id'] for l in L}) == 50)
ok('260 tokens com vínculo', len({l['token_id'] for l in L}) == 260)
ok('held >= US$20', all(l['value_usd'] >= 20 for l in L if l['kind'] == 'held'))
ok('mínimo US$20', src['min_position_usd'] == 20)

vd = src['origin_check']['verified_distributions'][0]
cand = {x['symbol']: x for x in src['origin_check']['checked_candidates']}
lxm = cand['$LXM']
ok('$LXM bruto 91.1', vd['symbol'] == '$LXM' and vd['raw_score'] == 91.1 == T[vd['token_id']]['score'])
ok('19 recebimentos', vd['recipients'] == 19 == len(lxm['transfers']) == lxm['recipients'])
ok('remetente único 0xB297…6B9C', set(x['sender'] for x in lxm['transfers']) == {vd['sender']} and short(vd['sender']) == '0xB297…6B9C')
ok('quantias idênticas', lxm['same_amount'] and len({x['raw_amount'] for x in lxm['transfers']}) == 1)
ok('19 destinatários estão na coorte', all(x['wallet'].lower() in WA for x in lxm['transfers']))
ok('19 destinatários = 19 vínculos held de $LXM', {WA[x['wallet'].lower()]['id'] for x in lxm['transfers']} ==
   {l['wallet_id'] for l in L if l['token_id'] == vd['token_id'] and l['kind'] == 'held'})

podium = src['demo_ranking']['token_ids'][:3]
ok('pódio $MANT3L/$BROCCOLI/$MOTION', [T[t]['symbol'] for t in podium] == ['$MANT3L', '$BROCCOLI', '$MOTION'])
ok('scores 81.1/80.7/79.8', [T[t]['score'] for t in podium] == [81.1, 80.7, 79.8])
ok('held 1/1/2', [T[t]['held_connections'] for t in podium] == [1, 1, 2])
m = T[podium[0]]
ml = [l for l in L if l['token_id'] == m['id']]
w12 = W['w12']
ok('$MANT3L: um vínculo held da #12', len(ml) == 1 and ml[0]['kind'] == 'held' and ml[0]['wallet_id'] == 'w12')
ok('#12 = 0x05E0…BC57, score 82.0', w12['rank'] == 12 and short(w12['address']) == '0x05E0…BC57' and w12['score'] == 82.0)
ok('saldo US$115.19', ml[0]['value_usd'] == 115.19)
ok('liq 8,862 / FDV 12,567 / vol 24,720 / risco HIGH', (m['liquidity_usd'], m['fdv_usd'], m['volume_24h_usd'], m['liquidity_risk']) == (8862, 12567, 24720, 'HIGH'))
comp = [m['components'][s['component']] for s in src['scoring']]
ok('componentes 82.0/64.5/96.0/96.0/59.4', comp == [82.0, 64.5, 96.0, 96.0, 59.4])
ok('pesos 35/20/20/15/10', [round(s['weight'] * 100) for s in src['scoring']] == [35, 20, 20, 15, 10])
ok('soma ponderada = 81.1', round(sum(v * s['weight'] for v, s in zip(comp, src['scoring'])), 1) == 81.1)
mt = cand['$MANT3L']['transfers'][0]
ok('hash de entrada 0xaabf46…246d', hshort(mt['hash']) == '0xaabf46…246d' and mt['wallet'].lower() == w12['address'].lower())
ok('top 4 wallets 1..4', [W[f'w{i}']['rank'] for i in range(1, 5)] == [1, 2, 3, 4])

# ---------- layout do grafo (força dirigida, determinístico) ----------
wid = [w['id'] for w in sorted(src['wallets'], key=lambda w: w['rank'])]
tid = [t['id'] for t in sorted(src['tokens'], key=lambda t: t['rank'])]
ids = wid + tid
ix = {k: i for i, k in enumerate(ids)}
nW, n = len(wid), len(ids)
deg = np.zeros(n)
E = np.array([[ix[l['wallet_id']], ix[l['token_id']]] for l in L])
for a, b in E:
    deg[a] += 1; deg[b] += 1
score = np.array([W[k]['score'] for k in wid])
rw = 9 + (score - score.min()) / (score.max() - score.min()) * 15          # raio da wallet (px do mapa)
rt = np.array([2.4 + 1.1 * math.log2(1 + T[k]['connections']) for k in tid])
rad = np.concatenate([rw, rt])
rng = np.random.default_rng(99901)
ang = rng.uniform(0, 2 * np.pi, n)
rr = np.sqrt(rng.uniform(0, 1, n)) * 380
P = np.stack([np.cos(ang) * rr * 1.5, np.sin(ang) * rr], 1)
# wallets começam em espiral pelo ranking (mais fortes perto do centro)
for i in range(nW):
    a = i * 2.39996
    P[i] = [math.cos(a) * (60 + 6.5 * i) * 1.5, math.sin(a) * (60 + 6.5 * i)]
k_ = 34.0
for it in range(900):
    temp = 30 * (1 - it / 900) + 0.6
    d = P[:, None, :] - P[None, :, :]
    dist = np.sqrt((d ** 2).sum(-1)) + 1e-6
    minsep = rad[:, None] + rad[None, :] + 6
    rep = (k_ * k_ / dist) * (1 + 3 * (dist < minsep))
    rep[np.arange(n), np.arange(n)] = 0
    # wallets se repelem mais (espaço para as constelações)
    wm = np.ones((n, n)); wm[:nW, :nW] = 3.2
    F = ((d / dist[..., None]) * (rep * wm)[..., None]).sum(1)
    de = P[E[:, 1]] - P[E[:, 0]]
    dl = np.sqrt((de ** 2).sum(-1)) + 1e-6
    att = (dl ** 2 / k_) * 0.55
    fe = de / dl[:, None] * att[:, None]
    np.add.at(F, E[:, 0], fe)
    np.add.at(F, E[:, 1], -fe)
    # gravidade elíptica (mapa 16:9)
    G = P / np.array([1.62, 1.0])
    F -= G * 0.035 * (1 + (deg == 0))[:, None]
    mag = np.sqrt((F ** 2).sum(-1)) + 1e-9
    P += F / mag[:, None] * np.minimum(mag, temp)[:, None]
# centraliza e escala para caber em 1500 x 820
P -= (P.max(0) + P.min(0)) / 2
s = min(1500 / (P[:, 0].max() - P[:, 0].min()), 820 / (P[:, 1].max() - P[:, 1].min()))
P *= s

# ---------- vista de origem ($LXM): remetente no centro, 19 destinatários em anel, ordem dos blocos ----------
tr = sorted(lxm['transfers'], key=lambda x: (x['block'], x['hash']))
origin = []
for j, x in enumerate(tr):
    a = -math.pi / 2 + j * 2 * math.pi / len(tr)
    w = WA[x['wallet'].lower()]
    origin.append(dict(wallet_id=w['id'], rank=w['rank'], short=short(w['address']), address=w['address'],
                       hash=x['hash'], hash_short=hshort(x['hash']), block=x['block'],
                       amount_tokens=int(x['raw_amount']) // 10 ** 18, ring=[round(math.cos(a), 4), round(math.sin(a), 4)]))

nodes = []
for k in ids:
    i = ix[k]
    if k in W:
        w = W[k]
        nodes.append(dict(id=k, t='w', rank=w['rank'], short=short(w['address']), score=w['score'],
                          x=round(float(P[i, 0]), 1), y=round(float(P[i, 1]), 1), r=round(float(rad[i]), 2)))
    else:
        t = T[k]
        nodes.append(dict(id=k, t='t', rank=t['rank'], sym=t['symbol'], score=t['score'], conn=t['connections'],
                          held=t['held_connections'], x=round(float(P[i, 0]), 1), y=round(float(P[i, 1]), 1),
                          r=round(float(rad[i]), 2)))
links = [dict(w=l['wallet_id'], t=l['token_id'], k='h' if l['kind'] == 'held' else 'a', v=l['value_usd']) for l in L]

out = dict(
    label='ELYSIUM SNAPSHOT · DEC 08, 2026',
    network=src['network'], chain_id=src['chain_id'], block=src['block_number'],
    snapshot_at=src['snapshot_at'], market_observed_at=src['market_observed_at'], cohort=src['wallet_cohort_date'],
    counts=dict(wallets=50, tokens=260, links=671, held=44, activity=627, min_usd=20),
    nodes=nodes, links=links,
    top4=[dict(rank=W[f'w{i}']['rank'], short=short(W[f'w{i}']['address']), score=W[f'w{i}']['score']) for i in range(1, 5)],
    w12=dict(id='w12', rank=12, short=short(w12['address']), address=w12['address'], score=w12['score']),
    raw=dict(token_id=vd['token_id'], sym=vd['symbol'], score=vd['raw_score'], sender=vd['sender'], sender_short=short(vd['sender']),
             recipients=19, amount_tokens=origin[0]['amount_tokens']),
    origin=origin,
    podium=[dict(pos=i + 1, id=t, sym=T[t]['symbol'], score=T[t]['score'], held=T[t]['held_connections']) for i, t in enumerate(podium)],
    mant3l=dict(id=m['id'], sym=m['symbol'], score=m['score'], liq=m['liquidity_usd'], fdv=m['fdv_usd'], vol=m['volume_24h_usd'],
                risk=m['liquidity_risk'], held_usd=ml[0]['value_usd'], entry_hash=mt['hash'], entry_hash_short=hshort(mt['hash']),
                entry_block=mt['block'], entry_value_native=mt['transaction']['value_native']),
    scoring=[dict(name=s['component'], weight=round(s['weight'] * 100), value=v) for s, v in zip(src['scoring'], comp)],
    checks=[dict(name=a, ok=b) for a, b in checks],
)
json.dump(out, open(os.path.join(D, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
print(f"{sum(b for _, b in checks)}/{len(checks)} checagens OK")
print('extensão do mapa x', P[:, 0].min().round(), P[:, 0].max().round(), 'y', P[:, 1].min().round(), P[:, 1].max().round())
print('LXM em', [nd for nd in nodes if nd['id'] == vd['token_id']][0])
