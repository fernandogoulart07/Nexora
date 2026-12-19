"""Linha do tempo do vídeo do filtro: ações no site (cursor, cliques), falas, marcos da camada do filtro (filtro.js),
poses e boca da Mandy, efeitos do site e legendas → tl_<idioma>.json (lido pelo rec.js e pelo mix.py).
Uso: NXLANG=pt python3 timeline.py   (antes: as tomadas em audio/takes/vo<n>_<idioma>.*)"""
import json, os, re, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
LANG = os.environ.get('NXLANG', 'pt')
FPS = 30; SR = 48000
take = lambda n: json.load(open(os.path.join(D, 'audio', 'takes', f'vo{n}_{LANG}.json')))
NS = range(1, 10)
VD = {n: take(n)['words'][-1][2] - take(n)['words'][0][1] for n in NS}

# frases das legendas e do texto do terminal (números em algarismos; a voz diz por extenso)
SENT = {
    'pt': {1: ['482 tokens entraram no meu radar.', 'Só 39 passaram.', 'Vem ver por quê.'],
           2: ['Eu começo pelas carteiras: 1.122, 30 dias de operações na Robinhood.'],
           3: ['Robôs, grupos coordenados e quem está no prejuízo saem.', '139 ficam no mapa.'],
           4: ['O que elas compram, junto com os tokens novos da rede, vira candidato.'],
           5: ['Sem liquidez, sem volume, ninguém comprando na última hora?', 'Fora.'],
           6: ['Contrato com armadilha ou volume de robô?', 'Fora também.'],
           7: ['E a regra mais dura: o dev nunca pode ter vendido.', 'Nem um centavo.'],
           8: ['Sobraram 39.', 'Os outros 443 ficaram de fora.'],
           9: ['Isso não é sinal de compra.', 'É por onde eu começo a olhar.']},
    'en': {1: ['482 tokens hit my radar.', 'Only 39 made it through.', 'Let me show you why.'],
           2: ['I start with the wallets: 1,122, 30 days of trades on Robinhood.'],
           3: ['Bots, coordinated groups and wallets in the red are out.', '139 stay on the map.'],
           4: ['What they buy, plus the new tokens on the chain, becomes a candidate.'],
           5: ['No liquidity, no volume, nobody buying in the last hour?', 'Out.'],
           6: ['A contract with a trap, or bot volume?', 'Out too.'],
           7: ['And the hardest rule: the dev can never have sold.', 'Not a single cent.'],
           8: ['39 left.', 'The other 443 stayed out.'],
           9: ['This is not a buy signal.', "It's where I start looking."]},
}[LANG]


def sentences(words):
    """divide as palavras de uma fala em frases (., ?, !) → [(i0, i1)]"""
    out, i0 = [], 0
    for i, w in enumerate(words):
        if re.search(r'[.?!]["”]?$', w[0]): out.append((i0, i)); i0 = i + 1
    if i0 < len(words): out.append((i0, len(words) - 1))
    return out


for n in NS:   # confere que as frases das legendas batem com as da voz
    assert len(sentences(take(n)['words'])) == len(SENT[n]), (n, len(sentences(take(n)['words'])), SENT[n])

A, VO, SFX, E = [], {}, [], {}
def move(tgt, t0, t1, arc=.08): A.append(dict(k='move', tgt=tgt, t0=round(t0, 3), t1=round(t1, 3), arc=arc))
def click(t, *sfx):
    A.append(dict(k='click', t=round(t, 3)))
    for i, s in enumerate(sfx): SFX.append((round(t + .14 * i, 3), s))
    return t
def say(n, t): VO[n] = round(t, 3); return t + VD[n]
w0 = lambda n: take(n)['words'][0][1]
def wt(n, k, end=False):   # tempo (no vídeo) da k-ésima palavra da fala n
    w = take(n)['words'][k]; return VO[n] + (w[2] if end else w[1]) - w0(n)
def sent_start(n, j): return wt(n, sentences(take(n)['words'])[j][0])

# ---- abre o terminal e o gancho 482 → 39
E['fadein'] = (0.0, 0.45)
move('pt:1300,720', 0.0, 0.01)
move('sel:#mtopen', 0.12, 0.62, arc=.1)
t = click(0.72, 'pulse', 'swoosh'); E['term'] = t
e1 = say(1, t + 1.5)   # a saudação do terminal (= fala 1) aparece ~1,5 s depois do clique
E['hook'] = [sent_start(1, 0) - .05, sent_start(1, 1) + .05, 0]
move('sel:#mtmap', e1 - 1.25, e1 - .45, arc=.1)
t = click(e1 + .2, 'swoosh'); E['map'] = t; E['hook'][2] = t - .15
# ---- TOP CARTEIRAS: a Mandy varre as carteiras
move('tab:1', t + .25, t + .85, arc=.1)
t = click(t + .95, 'swoosh'); E['tabv'] = t
e2 = say(2, t + .55)
SFX.append((round(VO[2] + .05, 3), 'wallet'))
move('wnode:w1', VO[2] + 1.6, VO[2] + 2.4, arc=.1); SFX.append((round(VO[2] + 2.42, 3), 'tick'))
move('wnode:w3', VO[2] + 3.6, VO[2] + 4.4, arc=.1); SFX.append((round(VO[2] + 4.42, 3), 'tick'))
move('pt:1540,760', VO[2] + 5.6, VO[2] + 6.6, arc=.06)
e3 = say(3, e2 + .35)
E['scan'] = [VO[2], VO[3], sent_start(3, 1), e3]
# ---- candidatos: o que elas compram + tokens novos
e4 = say(4, e3 + .45)
E['cand'] = [VO[4] - .1, VO[4] - .1 + .35 + 2.3 + .75]
SFX.append((round(E['cand'][0] + .35, 3), 'token'))
# ---- etapa 1: mercado
e5 = say(5, max(e4 + .45, E['cand'][1] + .15))
E['g1'] = [VO[5] - .15, e5 + .6]
E['lay1'] = [E['g1'][1] + .1, E['g1'][1] + .8]
SFX.append((round(E['g1'][0], 3), 'metal'))
# ---- etapa 2: contrato e robôs
e6 = say(6, E['lay1'][1] - .1)
E['g2'] = [max(VO[6] - .1, E['lay1'][1] + .05), e6 + .35]
E['lay2'] = [E['g2'][1] + .1, E['g2'][1] + .75]
SFX.append((round(E['g2'][0], 3), 'metal'))
# ---- etapa 3: dev (a varredura começa depois de "a regra mais dura:")
e7 = say(7, E['lay2'][1] - .05)
ws7 = take(7)['words']; kd = next(i for i, w in enumerate(ws7) if w[0].endswith(':')) + 1
E['g3'] = [wt(7, kd) - .1, wt(7, len(ws7) - 1, end=True) - .2]
SFX.append((round(E['g3'][0], 3), 'metal'))
# por baixo da camada (ainda opaca), volta para a aba RADAR
move('tab:0', e7 - 1.0, e7 - .3, arc=.1)
t = click(e7 + .05, 'swoosh'); E['tabo'] = t
E['lay3'] = [e7 + .35, e7 + 1.0]
# ---- resultado: 39 passaram; as 12 do topo viram as bolhas de verdade do RADAR
e8 = say(8, e7 + .8)
E['fin'] = [VO[8], sent_start(8, 1), sent_start(8, 1) + 1.6]
SFX.append((round(VO[8] + .05, 3), 'chime'))
e9 = say(9, max(e8 + .45, E['fin'][2] + .1))
move('tnode:VELOUR', VO[9] + .2, VO[9] + 1.0, arc=.1); SFX.append((round(VO[9] + 1.02, 3), 'tick'))
move('pt:1540,800', e9 - .4, e9 + .5, arc=.06)
E['card'] = [e9 + .75]
SFX.append((round(E['card'][0], 3), 'swell'))
DUR = round(E['card'][0] + 4.4, 2)
E['fadeout'] = (DUR - .6, DUR)
A.sort(key=lambda a: a.get('t', a.get('t0')))

# ---- janelas das falas → faixa de voz
W = {str(n): [VO[n], round(VO[n] + VD[n] + .02, 3)] for n in VO}; W['_dur'] = DUR
json.dump(W, open(os.path.join(D, 'audio', f'windows_{LANG}.json'), 'w'))
env = dict(os.environ, NXLANG=LANG)
subprocess.run([sys.executable, os.path.join(D, '..', 'common', 'vo_build.py'), D], check=True, env=env)
V = json.load(open(os.path.join(D, 'audio', 'vo_words.json')))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'audio', 'vo_track.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64)
NF = int(round(DUR * FPS))

# ---- boca (envelope da voz + lábios fechados em m/b/p, boca estreita em o/u/w), como nos vídeos anteriores
CH = []
for n in VO:
    al = take(n)['alignment']
    at = next(x['s'] for x in V['words'] if x['scene'] == n) - w0(n)
    CH += [(c, at + s, at + e) for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds'])]
hop = 240; win = 720
rms = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, 'same'))[::hop]
tt = np.arange(len(rms)) * hop / SR
db = 20 * np.log10(rms + 1e-9); v = np.zeros_like(db)
for n in VO:
    m = (tt >= W[str(n)][0] - .1) & (tt <= W[str(n)][1] + .3)
    ref = np.percentile(db[m], 95); v[m] = np.clip((db[m] - (ref - 24)) / 20, 0, 1) ** .9
close = np.zeros_like(v); narrow = np.zeros_like(v)
def bump(s, e, r=.025): return np.clip(np.minimum((tt - s + r) / r, (e + r - tt) / r), 0, 1)
for c, s, e in CH:
    cl = c.lower()
    if cl in 'mbp': close = np.maximum(close, .92 * bump(s, min(e, s + .09)))
    elif cl in 'fv': close = np.maximum(close, .5 * bump(s, min(e, s + .08)))
    if cl in 'ouw': narrow = np.maximum(narrow, .8 * bump(s, e, .04))
v *= 1 - close
a_up, a_dn = np.exp(-hop / SR / .018), np.exp(-hop / SR / .055)
sm = np.zeros_like(v); z = 0.0
for i, x in enumerate(v):
    z = a_up * z + (1 - a_up) * x if x > z else a_dn * z + (1 - a_dn) * x; sm[i] = z
mo, nw, spk = [], [], []
for fr in range(NF):
    t = fr / FPS; m = (tt >= t - 1 / 60) & (tt < t + 1 / 60)
    mo.append(round(float(sm[m].mean()) if m.any() else 0.0, 3)); nw.append(round(float(narrow[m].mean()) if m.any() else 0.0, 2))
    spk.append(int(any(W[str(n)][0] - .05 <= t <= W[str(n)][1] + .15 for n in VO)))

# ---- poses do busto: aceno na abertura, depois parada (crossfade de 0,35 s; cada pose em vai e volta a partir do quadro 13)
MM = json.load(open(os.path.join(D, '..', 'mandy', 'meta.json')))
SEG = [(0, 'wave'), (e1 + .3, 'idle')]
LO = 13
def fidx(pose, t0, t):
    n = MM[pose]['n']; span = n - 1 - LO; i = int(max(0, t - t0) * MM[pose]['fps']) % (2 * span)
    return LO + (2 * span - i if i > span else i)
pose = []
for fr in range(NF):
    t = fr / FPS; k = max(i for i, (s, _) in enumerate(SEG) if s <= t)
    s, p = SEG[k]; cur = [p, fidx(p, s, t)]
    if k and t - s < .35: pr = SEG[k - 1]; pose.append(dict(A=[pr[1], fidx(pr[1], pr[0], t)], B=cur, m=round((t - s) / .35, 3)))
    else: pose.append(dict(A=cur, B=None, m=0))

# ---- legendas (uma por frase; frase curta junta com a anterior) e o texto que aparece no terminal
cues = []
for n in NS:
    sw = [x for x in V['words'] if x['scene'] == n]
    for j, (i0, i1) in enumerate(sentences(take(n)['words'])):
        c = dict(scene=n, s=round(sw[i0]['s'] - .08, 3), e=round(sw[i1]['e'] + .3, 3), text=SENT[n][j])
        if cues and cues[-1]['scene'] == n and (sw[i1]['e'] - sw[i0]['s'] < .8 or cues[-1]['e'] - cues[-1]['s'] < .9):
            cues[-1]['e'] = c['e']; cues[-1]['text'] += ' ' + c['text']
        else: cues.append(c)
for a, b in zip(cues, cues[1:]):
    if a['e'] > b['s'] - .06: a['e'] = round(b['s'] - .06, 3)
import tlib
NAME = {'pt': 'NEXORA-Filtro-Mandy', 'en': 'NEXORA-Filter-Mandy'}[LANG]
tlib.write_srt(os.path.join(D, f'{NAME}.{LANG}.srt'), cues)
says = [[VO[n], ' '.join(SENT[n])] for n in NS]

VOJ = {str(n): dict(t0=VO[n], t1=round(VO[n] + VD[n], 3)) for n in VO}
json.dump(dict(lang=LANG, fps=FPS, duration=DUR, frames=NF, E=E, A=A, VO=VOJ, W=W, sfx=sorted(SFX), mo=mo, nw=nw, spk=spk,
               pose=pose, cues=cues, says=says), open(os.path.join(D, f'tl_{LANG}.json'), 'w'))
print('duração', DUR, 's ·', NF, 'quadros · falas', {n: (VO[n], round(VO[n] + VD[n], 2)) for n in VO})
print('marcos', json.dumps({k: (np.round(v, 2).tolist() if isinstance(v, (list, tuple)) else round(v, 2)) for k, v in E.items()}))
