"""Mandy, Token Hunter · timeline única (cena, áudio e legendas) → tl.json e NAME.en.srt.
Lê a faixa de voz montada (audio/vo_track.wav, audio/vo_words.json, feita pelo common/vo_build.py) e as tomadas
com tempo por caractere. Calcula a abertura da boca da Mandy em cada quadro: envelope da voz (ataque rápido,
soltura curta) com fechamento nos sons de lábio (m, b, p; f e v pela metade) e boca mais estreita em o, u, w."""
import json, os, re, subprocess, wave
import numpy as np
import importlib.util
D = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('script', os.path.join(D, 'script.py')); S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S)
FPS, DUR, NF = S.FPS, S.DURATION, S.FRAMES
SR = 48000

# ---------------------------------------------------------------- voz
with wave.open(os.path.join(D, 'audio', 'vo_track.wav')) as f:
    vo = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(np.float64) / 32767
VW = json.load(open(os.path.join(D, 'audio', 'vo_words.json')))['words']


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def onset(x):   # o mesmo critério do vo_build.py
    hop = 480; r = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, 'same'))[::hop]
    db = 20 * np.log10(r + 1e-9); thr = db.max() - 38
    return np.argmax(db > thr) * hop / SR


CH = []   # (caractere, início, fim) no tempo do filme
for sc in S.SCENES:
    tg = S.TAKES[sc['n']]; base = os.path.join(D, 'audio', 'takes', f"vo{sc['n']}_{tg}")
    at = sc['vo'][0] - onset(load(base + '.wav'))
    al = json.load(open(base + '.json'))['alignment']
    CH += [(c, at + s, at + e) for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds'])]

hop = 240; win = 720
rms = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, 'same'))[::hop]
tt = np.arange(len(rms)) * hop / SR
db = 20 * np.log10(rms + 1e-9)
v = np.zeros_like(db)
for sc in S.SCENES:   # normaliza por fala (cada tomada tem seu volume de pico)
    m = (tt >= sc['vo'][0] - .1) & (tt <= sc['vo'][1] + .3)
    if not m.any(): continue
    ref = np.percentile(db[m], 95)
    v[m] = np.clip((db[m] - (ref - 24)) / 20, 0, 1) ** .9
# fechamentos e lábios arredondados a partir dos caracteres
close = np.zeros_like(v); narrow = np.zeros_like(v)
def bump(s, e, r=.025): return np.clip(np.minimum((tt - s + r) / r, (e + r - tt) / r), 0, 1)
for c, s, e in CH:
    cl = c.lower()
    if cl in 'mbp': close = np.maximum(close, .92 * bump(s, min(e, s + .09)))
    elif cl in 'fv': close = np.maximum(close, .5 * bump(s, min(e, s + .08)))
    if cl in 'ouw': narrow = np.maximum(narrow, .8 * bump(s, e, .04))
v *= 1 - close
# ataque e soltura (por amostra de 5 ms)
a_up, a_dn = np.exp(-hop / SR / .018), np.exp(-hop / SR / .055)
sm = np.zeros_like(v); z = 0.0
for i, x in enumerate(v):
    z = a_up * z + (1 - a_up) * x if x > z else a_dn * z + (1 - a_dn) * x; sm[i] = z
mo, nw = [], []
for fr in range(NF):
    t = fr / FPS; m = (tt >= t - 1 / 60) & (tt < t + 1 / 60)
    mo.append(round(float(sm[m].mean()) if m.any() else 0.0, 3)); nw.append(round(float(narrow[m].mean()) if m.any() else 0.0, 2))

# ---------------------------------------------------------------- eventos
def W(word, n=None, k=0):
    c = [w for w in VW if re.sub(r'\W', '', w['w']).lower() == word.lower() and (n is None or w['scene'] == n)]
    return c[k]['s']


rng = np.random.default_rng(32)
def keys(q, t0, cps=21):
    out, t = [], t0
    for ch in q:
        out.append(round(t, 3)); t += (1 / cps) * (1.5 if ch == ' ' else 1) * (.7 + .6 * rng.random())
    return out, round(t, 3)


Q1, Q2 = 'Early tokens smart wallets are buying.', 'Liquidity?'
k1, e1 = keys(Q1, 3.75); k2, e2 = keys(Q2, 19.75)
L = {sc['n']: (sc['vo'][0], max(w['e'] for w in VW if w['scene'] == sc['n'])) for sc in S.SCENES}
E = dict(
    intro=[0.0, 1.0], keys1=k1, send1=round(e1 + .25, 3), trans=[round(e1 + .4, 3), round(e1 + 1.2, 3)],
    lanes=[round(W('Robinhood') - .12, 3), round(W('Base') - .12, 3), round(W('Elysium') - .12, 3)],
    scan=[6.6, 14.35], dust=W('Dust'), bot=W('bots'), cabal=W('cabal'), same=W('same'),
    collapse=[14.45, 15.15], fin=[round(W('Three') + .05 + .15 * i, 3) for i in range(3)], cut=W('cut'),
    lead=W('Token', 4), nine=W('nine'), early=W('early'),
    keys2=k2, send2=round(e2 + .25, 3), detail=[20.6, 21.2], liq=[W('hundred'), W('thousand') + .3], healthy=W('Healthy'),
    chip=24.35, cur=[24.45, 24.95], tap=25.0, graph=[25.15, 25.85], gw=[round(25.35 + .08 * i, 3) for i in range(9)],
    out=[27.35, 27.95], mandy=[27.6, 28.4], logos=[28.85, 29.5], tag=29.6, foot=30.1, end=[31.4, 32.0],
    lines={str(n): [round(a, 3), round(b, 3)] for n, (a, b) in L.items()},
)

# legendas: frases curtas (corta em . : ! ?), no tempo das palavras
CAP = []
for sc in S.SCENES:
    ws = [w for w in VW if w['scene'] == sc['n']]; cur = []
    for w in ws:
        cur.append(w)
        if re.search(r'[.:!?]$', w['w']) or w is ws[-1]:
            CAP.append(dict(s=round(cur[0]['s'] - .08, 3), e=round(cur[-1]['e'] + .3, 3), text=' '.join(x['w'] for x in cur).rstrip(':')))
            cur = []
for a, b in zip(CAP, CAP[1:]):   # sem sobreposição
    if a['e'] > b['s'] - .04: a['e'] = round(b['s'] - .04, 3)

TOK = dict(B=dict(chain='BASE', score=88, smart=9, liq=112000, fdv=460000, age='2 DAYS'),
           C=dict(chain='ROBINHOOD', score=81, smart=7), D=dict(chain='ELYSIUM', score=76, smart=6))
SCAN = dict(tokens=1284, wallets=18960, cut=3)
assert SCAN['tokens'] - SCAN['cut'] == 1281 and len(E['gw']) == TOK['B']['smart']
json.dump(dict(fps=FPS, duration=DUR, frames=NF, E=E, q1=Q1, q2=Q2, mo=mo, nw=nw, cap=CAP, tok=TOK, scan=SCAN),
          open(os.path.join(D, 'tl.json'), 'w'))
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'
with open(os.path.join(D, S.NAME + '.en.srt'), 'w') as f:
    for i, c in enumerate(CAP, 1): f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}\n\n")
print('send1', E['send1'], 'send2', E['send2'], 'legendas', len(CAP), 'boca: quadros abertos', sum(1 for x in mo if x > .05),
      'média na fala', round(np.mean([x for x in mo if x > .05]), 2))
