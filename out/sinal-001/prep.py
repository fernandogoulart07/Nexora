"""Monta data.json (números verificados do VELOUR) e timeline.json (tempo das cenas e palavras) para o vídeo Sinal 001."""
import json, sys, collections, re, subprocess
from pathlib import Path
D = Path(__file__).parent; ROOT = D.parents[1]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'scripts' / 'radar'))
import rpc, wallets_v3 as W
TOK = '0x6ec991f45a2f16b87c98a7388afebe9b1ee66f1a'
PM = '0x8366a39cc670b4001a1121b8f6a443a643e40951'; DEAD = '0x000000000000000000000000000000000000dead'
logs = json.load(open(sys.argv[1]))
bal = collections.Counter()
for l in logs:
    a, b = rpc.unpad(l['topics'][1]), rpc.unpad(l['topics'][2]); v = int(l['data'], 16)
    bal[a] -= v; bal[b] += v
radar = json.load(open(ROOT / 'data/nexora_token_radar.json'))
t = [x for x in radar['tokens'] if x['token'] == TOK][0]
scores = json.load(open(ROOT / 'data/nexora_wallet_scores.json'))
kept = W.kept_wallets(scores); rank = {w['address']: i + 1 for i, w in enumerate(kept)}
mult = {}
for w in kept:
    for p in w['positions']:
        if p['token'] == TOK and p.get('multiple') is not None:
            mult[w['address']] = p['multiple']
wallets = []
for b in sorted(t['buyers'], key=lambda b: b['at']):
    a = b['wallet']
    wallets.append(dict(a=a[:6] + '…' + a[-4:], s=b['score'], r=rank.get(a), dt=b['at'] - t['createdAt'], usd=round(b['usd']),
                        m=round(mult[a], 2) if a in mult else None, hold=bal[a] > 0))
holders = sorted((v / 1e18 for a, v in bal.items() if v > 0 and a not in (PM, DEAD)), reverse=True)
pair = json.load(open(sys.argv[2]))['pairs'][0]
data = dict(
    symbol='VELOUR', name='Velour', ca=TOK, pool='0x325e0f0a…88294e9', launchpad='Pons', chain='Robinhood Chain',
    created='17 DEC 2026 · 13:38 UTC', supply=1_000_000_000,
    burned=bal[DEAD] / 1e18, burnedPct=100 * bal[DEAD] / 1e27, poolPct=100 * bal[PM] / 1e27, heldPct=100 * sum(holders) / 1e9,
    devBuy='13:38:24 UTC', devBurn='13:40:28 UTC', dev='0xa55d…605d',
    wallets=wallets, holders=[round(h) for h in holders], top10=round(100 * sum(holders[:10]) / 1e9, 1),
    liq=pair['liquidity']['usd'], fdv=pair['fdv'], vol24=pair['volume']['h24'], buys24=pair['txns']['h24']['buys'], sells24=pair['txns']['h24']['sells'],
    chg24=pair['priceChange']['h24'], snap='19 DEC 2026 · 01:37 UTC', radarChecked=len(radar['tokens']), radarPassed=sum(1 for x in radar['tokens'] if x.get('gate') and x.get('gateReasons') == []),
)
(D / 'data.json').write_text(json.dumps(data))
print({k: v for k, v in data.items() if k not in ('wallets', 'holders')}, len(wallets), len(holders))

# timeline: scene starts from the voice durations
R = json.loads((D / 'roteiro.json').read_text())
GAP = {'s1': 2.6, 's2': 0.9, 's3': 0.8, 's4': 1.1, 's5': 1.0, 's6': 0.8, 's7': 0.9, 's8': 1.2, 's9': 1.3}
t0 = 0.0; scenes = []
for s in R['scenes']:
    al = json.loads((D / 'audio' / (s['id'] + '.json')).read_text())
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(D / 'audio' / (s['id'] + '.mp3'))]))
    t0 += GAP[s['id']]
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    words, cur = [], None
    for c, a, b in zip(ch, st, en):
        if c.isspace():
            if cur: words.append(cur); cur = None
            continue
        if cur is None: cur = {'w': c, 'a': round(t0 + a, 3), 'b': round(t0 + b, 3)}
        else: cur['w'] += c; cur['b'] = round(t0 + b, 3)
    if cur: words.append(cur)
    scenes.append({'id': s['id'], 'start': round(t0, 3), 'end': round(t0 + dur, 3), 'words': words})
    t0 += dur
total = round(t0 + 4.5, 2)
(D / 'timeline.json').write_text(json.dumps({'total': total, 'scenes': scenes}))
print('total', total, [(s['id'], s['start'], s['end']) for s in scenes])
