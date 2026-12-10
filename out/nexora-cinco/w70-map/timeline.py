"""Linha do tempo do filme: ações no site (cursor, cliques, digitação), janelas das falas, poses e boca da Mandy,
efeitos e legendas → tl.json (lido pelo rec.js e pelo music.py). Os cliques depois da entrada da música caem no tempo
do Deep House (122 BPM, meio tempo = 0,246 s)."""
import json, os, re, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
FPS = 30; SR = 48000
BEAT = 60 / 122; BAR = 4 * BEAT
take = lambda n: json.load(open(os.path.join(D, 'audio', 'takes', f'vo{n}_a.json')))
VD = {n: take(n)['words'][-1][2] - take(n)['words'][0][1] for n in range(1, 11)}

A = []      # ações
VO = {}     # início de cada fala
SFX = []    # efeitos: (tempo, tipo)
E = {}      # marcos
DROP = 7.25
snap = lambda t: DROP + round((t - DROP) / (BEAT / 2)) * (BEAT / 2) if t > DROP else t


def move(tgt, t0, t1, arc=.08, ease='io'): A.append(dict(k='move', tgt=tgt, t0=round(t0, 3), t1=round(t1, 3), arc=arc, ease=ease))
def click(t, sfx='tick'):
    t = snap(t); A.append(dict(k='click', t=round(t, 3))); SFX.append((round(t, 3), sfx)); return t
def say(n, t): VO[n] = round(t, 3); return t + VD[n]


# ---- entrada no site
E['fadein'] = (0.0, 0.6)
move('pt:1160,760', 0.0, 0.01)
move('pt:960,556', 0.55, 1.15)
t = click(1.30, 'init'); E['init'] = t
move('sel:#skip', 3.55, 4.25, arc=.12)
t = click(4.45, 'tick'); E['skip'] = t
# ---- rádio: DEEP HOUSE (a música entra no clique)
move('sel:#nxrname', 5.15, 5.95, arc=.1)
t = click(6.05, 'tick'); SFX.append((t + .05, 'menu'))
move('text:DEEP HOUSE', 6.35, 7.05, arc=.06)
A.append(dict(k='click', t=DROP)); SFX.append((DROP, 'drop')); E['drop'] = DROP
# ---- liga a Mandy e abre o terminal
move('sel:#mwake', 7.7, 8.6, arc=.1)
t = click(8.8, 'power'); E['mandy_on'] = t
move('sel:#mtopen', 9.85, 10.45, arc=.08)
t = click(10.6, 'open'); E['term'] = t
e1 = say(1, t + 1.0)
E['wave1'] = (t + .3, e1 + .35)
# ---- mapa: visão geral
move('chip:Bubble map', e1 + .1, e1 + .8, arc=.08)
t = click(e1 + .95, 'tick'); E['chip'] = t; SFX.append((t + 1.0, 'mapopen'))
e2 = say(2, t + 1.45)
s2 = VO[2]
move('node:w:w12', s2 + .3, s2 + 1.1, arc=.1)
move('node:w:w5', s2 + 1.6, s2 + 2.4, arc=.1)
move('node:w:w2', s2 + 3.1, s2 + 3.9, arc=.1)
move('node:w:w1', s2 + 4.6, s2 + 5.4, arc=.08)
# ---- nº 1
t = click(e2 + .25, 'node'); E['n1'] = t
e3 = say(3, t + .7)
move('node:t:$ORL', VO[3] + 1.4, VO[3] + 2.2, arc=.1)
move('node:t:$CLU', VO[3] + 3.6, VO[3] + 4.4, arc=.1)
# ---- $CLU
t = click(e3 + .3, 'node'); E['clu'] = t
e4 = say(4, t + .7)
move('node:w:w49', VO[4] + 1.9, VO[4] + 2.7, arc=.1)
move('node:w:w6', VO[4] + 3.7, VO[4] + 4.5, arc=.1)
# ---- pergunta digitada
move('input', e4 + .15, e4 + .85, arc=.1)
t = click(e4 + 1.0, 'tick'); E['input'] = t
e5 = say(5, t + .2)
txt = 'show me wallet 2'; t0 = t + .75; dt = .062
A.append(dict(k='type', text=txt, t0=round(t0, 3), dt=dt))
for i in range(len(txt)): SFX.append((round(t0 + i * dt, 3), 'key'))
t = snap(t0 + len(txt) * dt + .3); A.append(dict(k='key', key='Enter', t=round(t, 3))); SFX.append((t, 'send')); E['enter'] = t
E['listen'] = (E['input'] - .2, t + .4)
# ---- nº 2
e6 = say(6, t + 1.25)
SFX.append((t + .9, 'node'))
move('node:t:$MARKETS', VO[6] + 1.8, VO[6] + 2.7, arc=.1)
t = click(e6 + .3, 'node'); E['markets'] = t
e7 = say(7, t + .7)
move('node:w:w2', VO[7] + .9, VO[7] + 1.6, arc=.1)
move('node:w:w7', VO[7] + 2.6, VO[7] + 3.4, arc=.1)
t = click(e7 + .25, 'node'); E['n7'] = t
e8 = say(8, t + .7)
move('node:t:$PERP', VO[8] + 1.0, VO[8] + 1.8, arc=.1)
move('crumb0', e8 + .05, e8 + .7, arc=.1)
t = click(e8 + .85, 'node'); E['top'] = t
e9 = say(9, t + .75)
move('pt:1180,640', VO[9] + .2, VO[9] + 1.6, arc=.06)
t = snap(e9 + .35); A.append(dict(k='key', key='Escape', t=round(t, 3))); SFX.append((t, 'close')); E['esc'] = t
e10 = say(10, t + 1.25)
E['wave2'] = (t + .2, e10 + 6)
E['card'] = (e10 + .55, e10 + 1.35)
DUR = round(e10 + 5.6, 2)
E['fadeout'] = (DUR - .7, DUR)
SFX.append((E['card'][0], 'card'))
A.sort(key=lambda a: a.get('t', a.get('t0')))

# ---- janelas das falas → faixa de voz
W = {str(n): [VO[n], round(VO[n] + VD[n] + .02, 3)] for n in VO}; W['_dur'] = DUR
json.dump(W, open(os.path.join(D, 'audio', 'windows.json'), 'w'))
subprocess.run([sys.executable, os.path.join(D, '..', 'common', 'vo_build.py'), D], check=True)
V = json.load(open(os.path.join(D, 'audio', 'vo_words.json')))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'audio', 'vo_track.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64)
NF = int(round(DUR * FPS))

# ---- boca (mesmo método dos filmes anteriores: envelope da voz + lábios fechados em m/b/p, boca estreita em o/u/w)
CH = []
for n in VO:
    al = take(n)['alignment']; w0 = take(n)['words'][0][1]
    at = next(x['s'] for x in V['words'] if x['scene'] == n) - w0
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

# ---- poses do busto (crossfade de 0,35 s; cada pose toca do quadro 13 em diante, em vai e volta, a 24 qps)
MM = json.load(open(os.path.join(D, '..', 'mandy', 'meta.json')))
SEG = [(0, 'wave'), (E['wave1'][1], 'idle'), (E['listen'][0], 'listening'), (E['listen'][1], 'idle'), (E['wave2'][0], 'wave')]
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

# ---- legendas (SRT, não queimadas no vídeo)
import tlib
CUES = [(1, 'Hi,', 'guide.', "Hi, I'm Mandy, your NEXORA guide."), (1, 'Ask', 'below.', 'Ask me about any wallet, token or score,\nor tap a question below.'),
        (2, 'Each', 'score.', 'Each sphere is a smart wallet,\nand its size is the score.'), (2, 'Tap', 'holds.', 'Tap one and its token galaxy opens,\nshowing what it holds.'),
        (3, 'This', 'wallet.', 'This is the number one wallet.'), (3, 'A', 'C.L.U.', 'A score of 96, and two thirds\nof its bag is in $CLU.'),
        (4, 'Four', 'C.L.U.', 'Four smart wallets are in $CLU.'), (4, 'Gold', 'traded.', 'Gold lines are still holding.\nDashed lines only traded.'),
        (5, 'You', 'me.', 'You can also just ask me.'),
        (6, 'Wallet', 'Markets.', 'Wallet #2 put more than half\nof its bag into $MARKETS.'),
        (7, 'And', 'same.', 'And wallet #7 did the same.'), (7, 'When', 'attention.', 'When top wallets agree, I pay attention.'),
        (8, 'Every', 'want.', 'Every bubble opens the next one.\nFollow it as deep as you want.'),
        (9, 'Tap', 'it.', "Tap any bubble, and I'll explain it."), (10, 'See', 'chain!', 'See you on chain!')]
cues = tlib.build_cues(V['words'], CUES)
tlib.write_srt(os.path.join(D, 'NEXORA-Mandy-Bubble-Map.en.srt'), cues)

json.dump(dict(fps=FPS, duration=DUR, frames=NF, E=E, A=A, VO=VO, W=W, sfx=sorted(SFX), mo=mo, nw=nw, spk=spk, pose=pose,
               cues=cues, beat=BEAT, bar=BAR, drop=DROP), open(os.path.join(D, 'tl.json'), 'w'))
print('duração', DUR, 's ·', NF, 'quadros · falas', {n: (VO[n], round(VO[n] + VD[n], 2)) for n in VO})
print('marcos', {k: v for k, v in E.items()})
