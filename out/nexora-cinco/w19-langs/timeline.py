"""Mandy · idiomas (19 s) · timeline única (cena, áudio e legendas) → tl.json e NAME.srt.
Lê a faixa de voz montada (audio/vo_track.wav, audio/vo_words.json, feita pelo common/vo_build.py) e as tomadas
com tempo por caractere. A boca da Mandy abre com o envelope da voz e fecha em m, b, p (f e v pela metade).
Inglês e português acendem primeiro (1º e 2º, já disponíveis); a página troca para o português quando ela diz
"português"; os idiomas que vêm aí acendem um a um, com a saudação."""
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
G = [L[n][0] for n in (3, 4, 5, 6, 7)]
E = dict(
    intro=[0.0, 0.7], globe=[0.0, 0.9], en=W('English'), pt=W('português'), flip=round(W('português') - .05, 3), soon=W('mais'),
    hint=round(W('português') - .4, 3), hudoff=[round(W('português') - .05, 3), round(W('português') + .15, 3)], tap1=-9, tap2=-9,   # o globo da barra pulsa e a barra troca de idioma
    trans=[-2, -1], keys=[], send=99,
    greet=G, greet_end=[L[n][1] for n in (3, 4, 5, 6, 7)],
    out=[13.05, 13.65], mandy=[13.35, 14.15], ciao=L[8][0], logos=[14.7, 15.3], tag=15.4, tag2=15.8, langs=16.1, foot=16.5, end=[18.4, 19.0],
    lines={str(n): [round(a, 3), round(b, 3)] for n, (a, b) in L.items()},
)
sh = 21.3 - G[0]   # mesmos quadros-chave do globo do filme de 32 s, no tempo novo
E['spin'] = [[0.0, -80, 8]] + [[round(t - sh, 3), lo, la] for t, lo, la in
             [[20.2, -70, 10], [21.05, -38, 22], [22.25, -4, 30], [23.45, 9, 32], [24.05, 14, 30], [24.75, 122, 26], [25.85, 129, 30], [27.4, 150, 26]]]

# legendas por frase, com a etiqueta do idioma e a tradução em inglês
def span(n, a, b):
    ws = [w for w in VW if w['scene'] == n]; return ws[a]['s'], ws[b]['e']
CAP = []
def cap(n, a, b, text, code, trn=None, tail=.3):
    s0, e0 = span(n, a, b); CAP.append(dict(n=n, s=round(s0 - .1, 3), e=round(e0 + tail, 3), text=text, code=code, tr=trn))
cap(1, 0, 4, 'Hi! I already speak English…', 'EN')
cap(2, 0, 1, '…e português!', 'PT', '…and Portuguese!', .25)
cap(2, 2, 10, 'E em breve, a NEXORA chega a mais países.', 'PT', 'And soon, NEXORA reaches more countries.')
for n, code, tx in ((3, 'ES', '¡Hola!'), (4, 'FR', 'Bonjour !'), (5, 'DE', 'Hallo!'), (6, 'JA', 'こんにちは！'), (7, 'KO', '안녕하세요!'), (8, 'IT', 'Ciao!')):
    ws = [w for w in VW if w['scene'] == n]; cap(n, 0, len(ws) - 1, tx, code, 'Bye!' if n == 8 else 'Hello!', .45)
for a, b in zip(CAP, CAP[1:]):
    if a['e'] > b['s'] - .04: a['e'] = round(b['s'] - .04, 3)

LANGS = [dict(c='EN', n='ENGLISH', live=1, ord=1, pins=[[39, -98], [53, -2]]),
         dict(c='PT', n='PORTUGUÊS', live=1, ord=2, pins=[[-12, -50]]),
         dict(c='ES', n='ESPAÑOL', g='¡HOLA!', pins=[[40, -4], [23, -102]]),
         dict(c='FR', n='FRANÇAIS', g='BONJOUR !', pins=[[46.6, 2.4]]),
         dict(c='DE', n='DEUTSCH', g='HALLO!', pins=[[51, 10.4]]),
         dict(c='JA', n='日本語', g='こんにちは！', pins=[[36.2, 138.3]]),
         dict(c='KO', n='한국어', g='안녕하세요!', pins=[[36.4, 127.9]]),
         dict(c='IT', n='ITALIANO', g='CIAO!', pins=[[42.8, 12.6]])]
GL = json.load(open(os.path.join(D, '..', 'w32-lang', 'globe.json')))['pts']
json.dump(dict(fps=FPS, duration=DUR, frames=NF, E=E, mo=mo, nw=nw, cap=CAP, langs=LANGS, land=GL),
          open(os.path.join(D, 'tl.json'), 'w'), separators=(',', ':'))
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'
with open(os.path.join(D, S.NAME + '.srt'), 'w') as f:
    for i, c in enumerate(CAP, 1):
        f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}" + (f"\n({c['tr']})" if c['tr'] else '') + '\n\n')
print('en', E['en'], 'pt', E['pt'], 'soon', E['soon'], 'spin', E['spin'][:3], 'boca: quadros abertos', sum(1 for x in mo if x > .05))
for c in CAP: print(f"  {c['s']:6.2f}-{c['e']:6.2f} [{c['code']}] {c['text']}  ({c['tr']})")
