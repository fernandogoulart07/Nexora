"""Linha do tempo do filme das rádios: ações no site (cursor, cliques, digitação), trocas de estação, janelas das falas,
poses do busto (terminal) e da figura inteira (página), boca, falas no painel da Mandy, efeitos e legendas → tl.json
(lido pelo rec.js e pelo music.py).
Cada clique numa estação cai na colcheia da estação que está tocando; a nova começa 0,46 s depois do clique (como no site:
o ganho cai em 0,38 s e a sequência recomeça do passo 0 em +0,08 s)."""
import json, math, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import importlib.util
_sp = importlib.util.spec_from_file_location('script', os.path.join(D, 'script.py')); S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S)
FPS = 30; SR = 48000
take = lambda n: json.load(open(os.path.join(D, 'audio', 'takes', f'vo{n}_{S.TAKES[n]}.json')))
VD = {n: take(n)['words'][-1][2] - take(n)['words'][0][1] for n in range(1, 15)}
SAY = {sc['n']: sc['say'] for sc in S.SCENES}
# semicolcheia (s) de cada estação: 60/BPM/4 (scripts/radio.py)
BPM = {'NEXORA FM': 66, 'LO-FI BEATS': 78, 'SYNTHWAVE': 100, 'DEEP HOUSE': 122, 'TECHNO': 128, 'METAL': 150, 'AKU AKU BEAT': 116,
       'ORCHESTRAL': 84, 'NY': 90, 'CITY POP': 108}
STEP = {k: 60 / v / 4 for k, v in BPM.items()}
START = .46   # do clique até a 1ª nota da nova estação

A = []      # ações
VO = {}     # início de cada fala
SFX = []    # efeitos: (tempo, tipo)
E = {}      # marcos
ST = []     # estações: (início da 1ª nota, nome, instante do clique)
MS = []     # falas no painel da Mandy (página): (tempo, texto)


def move(tgt, t0, t1, arc=.08, ease='io'): A.append(dict(k='move', tgt=tgt, t0=round(t0, 3), t1=round(t1, 3), arc=arc, ease=ease))
def click(t, sfx='tick'):
    A.append(dict(k='click', t=round(t, 3))); sfx and SFX.append((round(t, 3), sfx)); return t
def say(n, t, panel=False):
    VO[n] = round(t, 3)
    if panel: MS.append((round(t - .05, 3), SAY[n]))
    return t + VD[n]
def grid(t):
    """próxima colcheia da estação que está tocando, a partir de t"""
    s0, name = ST[-1][0], ST[-1][1]; g = 2 * STEP[name]
    return s0 + math.ceil((t - s0) / g - 1e-6) * g
def station(name, t_click):
    ST.append((round(t_click + START, 4), name, round(t_click, 3)))


# ---- entrada no site (a NEXORA FM, estação de fábrica, começa no "initialize")
E['fadein'] = (0.0, 0.6)
move('pt:1160,760', 0.0, 0.01)
move('pt:960,556', 0.55, 1.15)
t = click(1.30, 'init'); E['init'] = t
ST.append((round(t + .6, 4), 'NEXORA FM', t))
move('sel:#skip', 3.55, 4.25, arc=.12)
t = click(4.45, 'tick'); E['skip'] = t
# ---- liga a Mandy e abre o terminal
move('sel:#mwake', 5.2, 6.0, arc=.1)
t = click(6.2, 'power'); E['mandy_on'] = t
move('sel:#mtopen', 7.1, 7.7, arc=.08)
t = click(7.9, 'open'); E['term'] = t
e1 = say(1, t + 1.0)
E['wave1'] = (t + .3, e1 + .35)
# ---- pergunta digitada: "play some music" → a resposta do site (fala 2)
move('input', e1 + .1, e1 + .75, arc=.1)
t = click(e1 + .9, 'tick'); E['input'] = t
txt = 'play some music'; t0 = t + .55; dt = .062
A.append(dict(k='type', text=txt, t0=round(t0, 3), dt=dt))
for i in range(len(txt)): SFX.append((round(t0 + i * dt, 3), 'key'))
t = t0 + len(txt) * dt + .3; A.append(dict(k='key', key='Enter', t=round(t, 3))); SFX.append((round(t, 3), 'send')); E['enter'] = t
E['listen'] = (E['input'] - .2, t + .4)
e2 = say(2, t + 1.25)
# ---- Esc: volta para a página, a Mandy de corpo inteiro aponta para a rádio
t = e2 + .6; A.append(dict(k='key', key='Escape', t=round(t, 3))); SFX.append((round(t, 3), 'close')); E['esc'] = t
e3 = say(3, t + .9, panel=True)
move('sel:#nxrname', VO[3] + .45, VO[3] + 1.3, arc=.1)
t = click(VO[3] + 1.5, 'tick'); SFX.append((t + .04, 'menu')); E['menu'] = t
# ---- as estações
want = max(e3 + .45, E['menu'] + 1.1)
E['st'] = []
for n, name in zip(range(4, 12), ['LO-FI BEATS', 'SYNTHWAVE', 'DEEP HOUSE', 'TECHNO', 'METAL', 'AKU AKU BEAT', 'ORCHESTRAL', 'NY']):
    tc = grid(want)
    move('st:' + name, tc - .62, tc - .1, arc=.05)
    click(tc, 'station'); station(name, tc); E['st'].append([name, round(tc, 3)])
    e = say(n, tc + .85, panel=True)
    want = e + (2.3 if name != 'NY' else 2.6)
# ---- estrela em CITY POP, fecha o menu, seta › (volta para a NEXORA FM)
e12 = say(12, want - .3, panel=True)
move('fav:CITY POP', VO[12] + .25, VO[12] + .85, arc=.06)
t = click(VO[12] + 1.0, 'star'); E['star'] = t
move('sel:#nxrm .nxrm-x', VO[12] + 1.75, VO[12] + 2.35, arc=.08)
t = click(max(VO[12] + 2.5, e12 - .2), 'close2'); E['menu_x'] = t
move('sel:#nxradio .nxr-b[data-d="1"]', t + .2, t + .8, arc=.1)
tc = grid(t + 1.0); click(tc, 'station'); station('NEXORA FM', tc); E['arrow'] = tc
e13 = say(13, tc + .9, panel=True)
move('pt:1600,470', e13 - .6, e13 + .9, arc=.06)
e14 = say(14, e13 + 1.0, panel=True)
E['wave2'] = (VO[14] - .3, e14 + 6)
E['card'] = (e14 + .6, e14 + 1.4)
DUR = round(e14 + 5.8, 2)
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

# ---- boca do busto (falas 1 e 2, no terminal): envelope da voz + lábios fechados em m/b/p, boca estreita em o/u/w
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

# ---- poses: busto no terminal (out/nexora-cinco/mandy) e figura inteira na página (full/); crossfade de 0,35 s,
# cada pose toca do quadro 13 em diante em vai e volta, a 24 qps
def poses(meta, SEG):
    LO = 13
    def fidx(pose, t0, t):
        n = meta[pose]['n']; span = n - 1 - LO; i = int(max(0, t - t0) * meta[pose]['fps']) % (2 * span)
        return LO + (2 * span - i if i > span else i)
    out = []
    for fr in range(NF):
        t = fr / FPS; k = max(i for i, (s, _) in enumerate(SEG) if s <= t)
        s, p = SEG[k]; cur = [p, fidx(p, s, t)]
        if k and t - s < .35: pr = SEG[k - 1]; out.append(dict(A=[pr[1], fidx(pr[1], pr[0], t)], B=cur, m=round((t - s) / .35, 3)))
        else: out.append(dict(A=cur, B=None, m=0))
    return out
MB = json.load(open(os.path.join(D, '..', 'mandy', 'meta.json')))
MF = json.load(open(os.path.join(D, 'full', 'meta.json')))
bpose = poses(MB, [(0, 'wave'), (E['wave1'][1], 'idle'), (E['listen'][0], 'listening'), (E['listen'][1], 'idle')])
fpose = poses(MF, [(0, 'wave'), (E['term'] + .5, 'idle'), (VO[3] - .15, 'point'), (E['menu'] + .9, 'listening'),
                   (VO[12] - .1, 'point'), (VO[13] - .1, 'idle'), (E['wave2'][0], 'wave')])

# ---- legendas (SRT, não queimadas no vídeo)
import tlib
CUES = [(1, 'Hey.', 'noise.', 'Hey. Fifty wallets,\nhundreds of tokens, no noise.'), (1, 'Where', 'start?', 'Where do you want to start?'),
        (2, 'Tap', 'browser.', 'Tap the radio at the top: nineteen stations,\nall original and made live in your browser.'),
        (2, 'Nexora', 'favorite.', 'Nexora FM is my favorite.'),
        (3, 'Right', 'few.', 'Right up here. Let me play you a few.'),
        (4, 'Lo-fi,', 'research.', 'Lo-fi, for slow research.'), (5, 'Synthwave,', 'charts.', 'Synthwave, for late night charts.'),
        (6, 'Deep', 'moving.', 'Deep house, when the wallets start moving.'), (7, 'Techno,', 'day.', 'Techno, for launch day.'),
        (8, 'Metal,', 'vertical.', 'Metal, when a chart goes vertical.'), (9, 'An', 'breath.', 'An island beat, to catch your breath.'),
        (10, 'Orchestral,', 'moves.', 'Orchestral, for the big moves.'), (11, 'And', 'grind.', 'And New York rap, for the grind.'),
        (12, 'Tap', 'station.', 'Tap a star to keep a station.'), (12, 'The', 'favorites.', 'The arrows play your favorites.'),
        (13, 'And', 'FM.', 'And this one is the original. Nexora FM.'),
        (14, 'Pick', 'hunting.', 'Pick a station, and keep hunting.'), (14, 'See', 'chain!', 'See you on chain!')]
cues = tlib.build_cues(V['words'], CUES)
tlib.write_srt(os.path.join(D, S.NAME + '.en.srt'), cues)

json.dump(dict(fps=FPS, duration=DUR, frames=NF, E=E, A=A, VO=VO, W=W, sfx=sorted(SFX), ST=ST, MS=MS, mo=mo, nw=nw, spk=spk,
               pose=bpose, fpose=fpose, cues=cues), open(os.path.join(D, 'tl.json'), 'w'))
print('duração', DUR, 's ·', NF, 'quadros · falas', {n: (VO[n], round(VO[n] + VD[n], 2)) for n in VO})
print('estações', [(round(s, 2), n) for s, n, _ in ST])
