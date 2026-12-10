"""Das bolhas à compra (32 s) · timeline única (cena, áudio e legendas) → tl.json e NAME.srt.
Lê a faixa de voz (audio/vo_track.wav, audio/vo_words.json, feita pelo common/vo_build.py) e as tomadas com tempo por
caractere; a boca da Mandy abre com o envelope da voz e fecha em m, b, p. Os eventos da cena saem das palavras:
"bubble" pulsa as bolhas, "Bigger" acende as maiores, "Nine" acende o 9/50 do TOKEN B, "Early", "liquidity" e "cabal"
marcam as checagens, "Trade" e "Altcoinist" são os toques do menu, "tap" é o Buy $50 no bot. Dados simulados."""
import json, os, re, wave
import numpy as np
import importlib.util, subprocess
D = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('script', os.path.join(D, 'script.py')); S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S)
FPS, DUR, NF = S.FPS, S.DURATION, S.FRAMES
SR = 48000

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


CH = []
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
for sc in S.SCENES:
    m = (tt >= sc['vo'][0] - .1) & (tt <= sc['vo'][1] + .3)
    if not m.any(): continue
    ref = np.percentile(db[m], 95)
    v[m] = np.clip((db[m] - (ref - 24)) / 20, 0, 1) ** .9
close = np.zeros_like(v); narrow = np.zeros_like(v)
def bump(s, e, r=.025): return np.clip(np.minimum((tt - s + r) / r, (e + r - tt) / r), 0, 1)
for c, s, e in CH:
    cl = c.lower()
    if cl in 'mbp': close = np.maximum(close, .92 * bump(s, min(e, s + .09)))
    elif cl in 'fv': close = np.maximum(close, .5 * bump(s, min(e, s + .08)))
    if cl in 'ouwô' or c in 'うおㅗㅜ': narrow = np.maximum(narrow, .8 * bump(s, e, .04))
v *= 1 - close
a_up, a_dn = np.exp(-hop / SR / .018), np.exp(-hop / SR / .055)
sm = np.zeros_like(v); z = 0.0
for i, x in enumerate(v):
    z = a_up * z + (1 - a_up) * x if x > z else a_dn * z + (1 - a_dn) * x; sm[i] = z
mo, nw = [], []
for fr in range(NF):
    t = fr / FPS; m = (tt >= t - 1 / 60) & (tt < t + 1 / 60)
    mo.append(round(float(sm[m].mean()) if m.any() else 0.0, 3)); nw.append(round(float(narrow[m].mean()) if m.any() else 0.0, 2))


def W(word, n=None, k=0, end=False):
    c = [w for w in VW if re.sub(r'\W', '', w['w']).lower() == word.lower() and (n is None or w['scene'] == n)]
    return c[k]['e' if end else 's']



L = {sc['n']: (sc['vo'][0], max(w['e'] for w in VW if w['scene'] == sc['n'])) for sc in S.SCENES}
r3 = lambda x: round(x, 3)
click1 = r3(W('one', 2, end=True) + .14)
click2 = 13.30
tapT = r3(W('Trade', 5) + .12)
tapA = r3(W('Altcoinist', 5, end=True) - .1)
tap4 = r3(W('tap', 6) + .2)
E = dict(
    intro=[0.0, 0.7], gal=[0.15, 2.1], bubble=W('bubble'), bigger=W('Bigger'),
    cur=[4.55, 6.25], click1=click1, open=[r3(click1 + .05), r3(click1 + .95)], orbit=[r3(click1 + .6), r3(click1 + 1.9)], badges=r3(click1 + 2.0),
    tokB=W('B', 3), nine=W('Nine'), cur2=[12.25, 13.1], click2=click2, open2=[13.4, 14.3], wave=[13.85, 14.95],
    early=W('Early'), liq=W('liquidity'), cabal=W('cabal'), good=W('good'),
    cur3=[19.15, r3(tapT - .05)], tapT=tapT, menu=[r3(tapT + .05), r3(tapT + .35)], hover=r3(W('then') + .05), tapA=tapA,
    trans=[r3(tapA + .1), r3(tapA + .9)], phone=[r3(tapA + .3), r3(tapA + 1.2)],
    msg1=r3(tapA + 1.35), typing=[r3(tapA + 1.6), r3(tapA + 2.1)], card=r3(tapA + 2.1), kb=r3(tapA + 2.4),
    finger=[r3(tap4 - .5), r3(tap4 - .1)], tap4=tap4, buying=r3(tap4 + .1), bought=r3(tap4 + .95),
    out=[26.75, 27.3], mandy=[27.38, 28.0], happy=L[7][0], logos=[28.7, 29.3], tag=29.5, foot=30.0, end=[31.4, 32.0],
    lines={str(n): [r3(a), r3(b)] for n, (a, b) in L.items()},
)
E['steps'] = [0.5, click1, click2, tapA]

# legendas por frase
def span(n, a, b):
    ws = [w for w in VW if w['scene'] == n]; return ws[a]['s'], ws[b if b >= 0 else len(ws) + b]['e']
CAP = []
def cap(n, a, b, text, tail=.3):
    s0, e0 = span(n, a, b); CAP.append(dict(n=n, s=r3(s0 - .1), e=r3(e0 + tail), text=text))
cap(1, 0, 5, 'Every bubble is a smart wallet.')
cap(1, 6, 10, 'Bigger means a higher score.')
cap(2, 0, -1, "Let's open the top one.")
cap(3, 0, 4, 'Token B keeps showing up.')
cap(3, 5, -1, 'Nine top wallets are holding it.')
cap(4, 0, 6, 'Early entries, real liquidity, and no cabal.')
cap(4, 7, -1, "That's a good one.")
cap(5, 0, -1, 'Tap Trade, then Altcoinist.')
cap(6, 0, -1, "One tap, and it's yours.")
cap(7, 0, -1, 'Happy hunting!', .45)
for a, b in zip(CAP, CAP[1:]):
    if a['e'] > b['s'] - .04: a['e'] = r3(b['s'] - .04)

# dados simulados: 50 smart wallets (score), a nº 1 e os tokens dela, o TOKEN B (o mesmo do filme Token Hunter)
import random
rg = random.Random(3205)
HEX = '0123456789ABCDEF'
def addr(): return '0x' + ''.join(rg.choice(HEX) for _ in range(4)) + '…' + ''.join(rg.choice(HEX) for _ in range(4))
sc = sorted([96.4, 94.1, 93.0, 92.2, 91.6, 91.1, 90.6, 90.2] + [round(rg.uniform(71, 89.8), 1) for _ in range(42)], reverse=True)
WAL = [dict(rank=i + 1, a=addr(), s=s) for i, s in enumerate(sc)]
WAL[0]['a'] = '0x9C41…7A2E'
TOKS = [dict(c='B', alloc=31, top=9, held=1), dict(c='E', alloc=18, top=4, held=1), dict(c='F', alloc=12, top=2, held=1),
        dict(c='G', alloc=9, top=3, held=1), dict(c='H', alloc=6, top=1, held=1)] + \
       [dict(c=c, alloc=0, top=0, held=0) for c in 'JKMNP']
TOK = dict(name='TOKEN B', chain='BASE', score=88, top=9, early=7, liq=112000, fdv=460000, price=0.00046, age='2 DAYS')
HOLD = [0, 1, 3, 4, 6, 9, 13, 17, 22]   # posições (rank − 1) das 9 do Top 50 que seguram o TOKEN B
BUY = 50.0
json.dump(dict(fps=FPS, duration=DUR, frames=NF, E=E, mo=mo, nw=nw, cap=CAP, wal=WAL, toks=TOKS, tok=TOK, hold=HOLD, buy=BUY,
               got=int(BUY / TOK['price'])), open(os.path.join(D, 'tl.json'), 'w'), separators=(',', ':'))
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'
with open(os.path.join(D, S.NAME + '.en.srt'), 'w') as f:
    for i, c in enumerate(CAP, 1):
        f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}\n\n")
print({k: v for k, v in E.items() if k != 'lines'})
for c in CAP: print(f"  {c['s']:6.2f}-{c['e']:6.2f} {c['text']}")
