"""Timeline única do filme: cenas, eventos ancorados nas palavras da voz final, legendas (SRT) e eventos de som.
Saída: tl.json e NEXORA-Mandy-Elysium-EN.srt"""
import json, os
from script import SCENES, DURATION, FPS

D = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(D, 'audio', 'vo_words.json')))
WORDS = V['words']


def w(scene, word, k=0, end=False):
    """tempo de início (ou fim) da k-ésima ocorrência de `word` na cena"""
    hits = [x for x in WORDS if x['scene'] == scene and x['w'].lower().strip('.,?!').startswith(word.lower())]
    return hits[k]['e' if end else 's']


def last(scene):
    return max(x['e'] for x in WORDS if x['scene'] == scene)


# ---------- legendas: entrada e saída por frase ----------
CUES = [
    (1, 'Fifty', 'question.', 'Fifty wallets. One question.'),
    (1, 'Who', 'bought?', 'Who actually bought?'),
    (2, 'Nexora', 'touched.', 'Nexora maps scored Elysium wallets\nand links them to the tokens they touched.'),
    (3, 'Gold', 'dollars.', 'Gold marks positions\nworth at least $20.'),
    (3, 'Blue', 'activity.', 'Blue traces recorded activity.'),
    (4, 'Nineteen', 'it.', 'Nineteen wallets held it.'),
    (4, 'I', 'from.', 'I checked where the tokens came from.'),
    (5, 'One', 'transfers.', 'One sender. Identical transfers.'),
    (5, 'A', 'spot.', 'A distribution had taken the top spot.'),
    (6, 'Five', 'ranking.', 'Five factors shaped the ranking.'),
    (6, 'Wallet', 'weight.', 'Wallet quality carried the most weight.'),
    (7, 'After', 'one.', 'After the check, $MANT3L ranked first\nwith a Nexora Score of 81.1.'),
    (8, 'Wallet', 'position.', 'Wallet #12 held the qualifying position.'),
    (8, 'Liquidity', 'high.', 'Liquidity risk was high.'),
    (9, 'Open', 'link.', 'Open the link.'),
    (9, 'See', 'score.', 'See the wallet behind the score.'),
]
cues = []
for i, (sc, a, b, text) in enumerate(CUES):
    sw = [x for x in WORDS if x['scene'] == sc]
    ia = next(k for k, x in enumerate(sw) if x['w'] == a)
    ib = next(k for k, x in enumerate(sw) if x['w'] == b and k >= ia)
    s, e = sw[ia]['s'] - 0.08, sw[ib]['e'] + 0.30
    cues.append(dict(scene=sc, s=round(s, 3), e=round(e, 3), text=text))
# sem sobreposição: cada legenda sai antes da próxima entrar
for a, b in zip(cues, cues[1:]):
    if a['e'] > b['s'] - 0.06:
        a['e'] = round(b['s'] - 0.06, 3)
# duração mínima de leitura
for c in cues:
    assert c['e'] - c['s'] >= 0.9, c


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


with open(os.path.join(D, 'NEXORA-Mandy-Elysium-EN.srt'), 'w') as f:
    for i, c in enumerate(cues, 1):
        f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}\n\n")

# ---------- eventos (segundos absolutos) ----------
E = dict(
    # cena 1
    light=0.12, mandy1=(0.25, 1.7), tilt=w(1, 'Who'), toBubble=(4.2, 5.35),
    # cena 2: wallets em grupos, contador, painel
    groups=[5.35, 5.95, 6.55, 7.15, 7.75, 8.35], groupRanks=[1, 5, 12, 22, 35, 50],
    camOut=(5.2, 9.6), panel=9.0,
    # cena 3: tokens, links dourados e azuis, aproximação na legenda
    tokens=(11.75, 13.0), gold=(w(3, 'Gold') + 0.15, w(3, 'dollars', end=True)), goldFirst=w(3, 'Gold') + 0.2,
    blue=(w(3, 'Blue'), w(3, 'activity', end=True) + 0.2), zoomIn=(12.6, 14.4), legHeld=w(3, 'worth'),
    legAct=w(3, 'Blue') + 0.25, zoomOut=(16.7, 18.6), counters=17.9,
    # cena 4: cartão bruto, Mandy em três-quartos, painel de origem em "where"
    raw=19.95, lxmGlow=w(4, 'Nineteen'), mandy4=(19.75, 20.6), origin=w(4, 'where'), push4=(22.6, 25.45),
    # cena 5: remetente, 19 recebimentos em grupos, mensagens
    drop=25.62, sender=25.85, arrivals0=w(5, 'One') + 0.45, arrivalGroups=[4, 4, 4, 4, 3], arrivalStep=0.46,
    msg1=w(5, 'One') + 0.5, msg2=w(5, 'Identical') - 0.05, msg3=w(5, 'transfers') + 0.1, filtered=w(5, 'spot') + 0.15,
    # cena 6: linhas do score
    rows=(w(6, 'Five') + 0.1, w(6, 'ranking', end=True)), quality=w(6, 'Wallet'), rail=(38.9, 39.95),
    # cena 7: revelação
    bubble=40.0, winner=w(7, 'Mantle') - 0.05, arc=w(7, 'eighty'), second=w(7, 'Score') + 0.1, bass=39.8,
    # cena 8: wallet #12
    line8=(47.25, 47.95), wcard=w(8, 'twelve'), held=w(8, 'held'), swap=w(8, 'position'), tcard=w(8, 'Liquidity') - 0.1,
    risk=w(8, 'high'), toFace=(51.2, 52.25),
    # cena 9: fechamento e lockup
    mandy9=(51.6, 52.4), dot=w(9, 'score'), lockup=(55.6, 56.55), mandyOut=(55.3, 56.1),
)
E['arrivals'] = []
t0 = E['arrivals0']
for g, n in enumerate(E['arrivalGroups']):
    for k in range(n):
        E['arrivals'].append(round(t0 + g * E['arrivalStep'] + k * 0.07, 3))

# eventos de som (o audio.py lê daqui)
SFX = []
SFX.append(dict(t=E['light'], k='tone'))
for g, t in enumerate(E['groups']):
    SFX.append(dict(t=t, k='click', n=E['groupRanks'][g] - (E['groupRanks'][g - 1] if g else 0)))
SFX.append(dict(t=E['goldFirst'], k='glass'))
for g in range(5):
    SFX.append(dict(t=E['arrivals0'] + g * E['arrivalStep'] + 0.25, k='pulse', n=E['arrivalGroups'][g]))
SFX.append(dict(t=E['origin'], k='panel'))
SFX.append(dict(t=E['filtered'], k='settle'))
SFX.append(dict(t=E['arc'], k='reveal'))
SFX.append(dict(t=E['line8'][0], k='trace'))
SFX.append(dict(t=E['risk'], k='warn'))
SFX.append(dict(t=E['dot'], k='dot'))
SFX.append(dict(t=E['lockup'][0], k='lockup'))

tl = dict(fps=FPS, duration=DURATION, frames=int(DURATION * FPS),
          scenes=[dict(n=s['n'], img=s['img'], vo=s['vo'], mode=s['mode']) for s in SCENES],
          words=WORDS, cues=cues, E=E, sfx=SFX, takes=V['takes'])
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), indent=1)
print('legendas', len(cues), '· eventos ok · fim da voz', round(max(x['e'] for x in WORDS), 2))
for c in cues:
    print(f"  {c['s']:6.2f}-{c['e']:6.2f}  {c['text'].replace(chr(10), ' / ')}")
