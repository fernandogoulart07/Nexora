"""Mandy fala a sua língua · timeline única (cena, áudio e legendas) → tl.json e NAME.srt.
Lê a faixa de voz montada (audio/vo_track.wav, audio/vo_words.json, feita pelo common/vo_build.py) e as tomadas
com tempo por caractere. A boca da Mandy abre com o envelope da voz e fecha em m, b, p (f e v pela metade).
Os tempos da troca de idioma seguem os do site: o HUD fica na tela ~1 s, a página troca 0,62 s depois do clique
e o HUD some 0,25 s depois da troca."""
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


rng = np.random.default_rng(41)
def keys(q, t0, cps=21):
    out, t = [], t0
    for ch in q:
        out.append(round(t, 3)); t += (1 / cps) * (1.5 if ch == ' ' else 1) * (.7 + .6 * rng.random())
    return out, round(t, 3)


Q = 'Me mostra a melhor carteira.'
kq, eq = keys(Q, 11.4)
L = {sc['n']: (sc['vo'][0], max(w['e'] for w in VW if w['scene'] == sc['n'])) for sc in S.SCENES}
click = 7.40   # clique em "Português"
E = dict(
    intro=[0.0, 1.0],
    hint=W('globe'),                                  # o globo da barra pulsa quando ela diz "globe"
    cur=[5.55, 6.42], tap1=6.58, menu=[6.6, 6.78], cur2=[6.84, 7.22], hover=7.12, tap2=click,
    hud=[click + .05, click + .05 + .18], bar=[click + .05, click + .85], glitch=[click + .05, click + .55],
    swap=round(click + .05 + .62, 3), hudoff=[round(click + .05 + .62 + .25, 3), round(click + .05 + .62 + .25 + .18, 3)],
    keys=kq, send=round(eq + .25, 3), trans=[round(eq + .35, 3), round(eq + 1.15, 3)],
    wallet=[13.85, 14.45], score=W('score'), pos=W('posições'), wout=[17.55, 18.05],
    globe=[17.95, 18.9], soon=W('mais'), live=W('NEXORA', 5),
    greet=[L[n][0] for n in (6, 7, 8, 9, 10)], greet_end=[L[n][1] for n in (6, 7, 8, 9, 10)],
    zoom=[5.7, 6.4, 8.15, 8.95],
    out=[27.15, 27.75], mandy=[27.45, 28.25], ciao=L[11][0], logos=[28.75, 29.35], tag=29.45, tag2=29.85, langs=30.15, foot=30.45, end=[31.4, 32.0],
    lines={str(n): [round(a, 3), round(b, 3)] for n, (a, b) in L.items()},
)
# globo: longitude e latitude do centro (quadros-chave, s) para cada saudação ficar de frente
E['spin'] = [[17.95, -78, 8], [20.2, -70, 10], [21.05, -38, 22], [22.25, -4, 30], [23.45, 9, 32], [24.05, 14, 30], [24.75, 122, 26],
             [25.85, 129, 30], [27.4, 150, 26]]

# legendas: a frase falada (e a tradução em inglês nas falas em outra língua)
TR = {3: 'Done! NEXORA is now in Portuguese.', 4: "Here's this wallet. Its score and positions are on the screen.",
      5: 'And soon, NEXORA reaches more countries.', 6: 'Hello!', 7: 'Hello!', 8: 'Hello!', 9: 'Hello!', 10: 'Hello!', 11: 'Bye!'}
CODE = {'eng': 'EN', 'por': 'PT', 'spa': 'ES', 'fra': 'FR', 'deu': 'DE', 'jpn': 'JA', 'kor': 'KO', 'ita': 'IT'}
CAP = []
for sc in S.SCENES:
    ws = [w for w in VW if w['scene'] == sc['n']]; text = ' '.join(w['w'] for w in ws).replace(' !', ' !')
    CAP.append(dict(n=sc['n'], s=round(ws[0]['s'] - .1, 3), e=round(ws[-1]['e'] + (.45 if len(ws) < 3 else .3), 3), text=sc['say'],
                    code=CODE[sc['lang']], tr=TR.get(sc['n'])))
for a, b in zip(CAP, CAP[1:]):
    if a['e'] > b['s'] - .04: a['e'] = round(b['s'] - .04, 3)

LANGS = [dict(c='EN', n='ENGLISH', live=1, pins=[[39, -98], [53, -2]]),
         dict(c='PT', n='PORTUGUÊS', live=1, pins=[[-12, -50]]),
         dict(c='ES', n='ESPAÑOL', g='¡HOLA!', pins=[[40, -4], [23, -102]]),
         dict(c='FR', n='FRANÇAIS', g='BONJOUR !', pins=[[46.6, 2.4]]),
         dict(c='DE', n='DEUTSCH', g='HALLO!', pins=[[51, 10.4]]),
         dict(c='JA', n='日本語', g='こんにちは！', pins=[[36.2, 138.3]]),
         dict(c='KO', n='한국어', g='안녕하세요!', pins=[[36.4, 127.9]]),
         dict(c='IT', n='ITALIANO', g='CIAO!', pins=[[42.8, 12.6]])]
WALLET = dict(id='#01', addr='0x7A3F...C91E', chain='ROBINHOOD CHAIN', score=92, best='×6,4', entry='+3 MIN', held=12,
              pos=[['$NOVA', 41, 'US$ 19,8 mil'], ['$ORBIT', 27, 'US$ 13,0 mil'], ['$KITE', 18, 'US$ 8,7 mil']])
G = json.load(open(os.path.join(D, 'globe.json')))['pts']
json.dump(dict(fps=FPS, duration=DUR, frames=NF, E=E, q=Q, mo=mo, nw=nw, cap=CAP, langs=LANGS, wallet=WALLET, land=G),
          open(os.path.join(D, 'tl.json'), 'w'), separators=(',', ':'))
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'
with open(os.path.join(D, S.NAME + '.srt'), 'w') as f:
    for i, c in enumerate(CAP, 1):
        f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}" + (f"\n({c['tr']})" if c['tr'] else '') + '\n\n')
print('send', E['send'], 'trans', E['trans'], 'swap', E['swap'], 'legendas', len(CAP), 'boca: quadros abertos', sum(1 for x in mo if x > .05))
for c in CAP: print(f"  {c['s']:6.2f}-{c['e']:6.2f} [{c['code']}] {c['text']}  ({c['tr']})")
