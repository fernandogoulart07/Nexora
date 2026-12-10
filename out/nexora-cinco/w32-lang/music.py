"""Mandy fala a sua língua · 32 s · trilha original (100 BPM, Dó maior) com a voz da Mandy por cima.
Inglês: pad calmo e marimba esparsa. Troca de idioma: a música se fecha num filtro, o HUD tem estalos digitais e uma
subida, e a página "encaixa" com dois sinos. Português: entra um balanço leve de bossa (clave de bossa no aro, chocalho
e baixo no 1 e no "e" do 2), sem citar nenhuma música. Globo: cada "oi" num novo acorde, com um sino que sobe na escala
pentatônica e um "ping" no pino. No fim, Dó maior longo e um sino na marca. A música abaixa sozinha quando ela fala."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
init(DUR, seed=3212)
music, sfx = Bus(), Bus()
BPM = 100; beat = 60 / BPM; s16 = beat / 4; G0 = 0.3      # grade: as saudações caem nos tempos (21,3 + 1,2·k)


def pad(ms, t0, t1, g=1.0, cut=1200):
    p = saw_pad(ms, t1 - t0 + 1.2, a=.7, r=1.0, det=.08, saw=.22, sine=.6)
    music.add(lp(p, cut, 2) * g, t0)


def mallet(m, g=1.0, d=.5):
    """marimba: fundamental + 4º harmônico curto (madeira)"""
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t) * np.exp(-s_t * 9) + .35 * np.sin(2 * np.pi * 4 * f * s_t) * np.exp(-s_t * 38) + .12 * np.sin(2 * np.pi * 10 * f * s_t) * np.exp(-s_t * 90)
    return s * env(len(s_t), .002, .03) * g


def bell(m, d=1.4, g=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .9), (2, .3, .5), (3.01, .14, .3), (4.2, .06, .15)):
        s += np.sin(2 * np.pi * f * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .003, .1) * g


def rim(g=1.0):
    s_t = T(.08)
    return (np.sin(2 * np.pi * 1650 * s_t) * np.exp(-s_t / .006) * .6 + bp(sy.rng.standard_normal(len(s_t)), 1800, 6000) * np.exp(-s_t / .004) * .5) * g


def shaker(g=1.0):
    n = int(.07 * SR); return bp(sy.rng.standard_normal(n), 5000, 11000) * np.sin(np.linspace(0, np.pi, n)) ** 3 * g


def key(g=1.0, f=2600):
    s_t = T(.06)
    c = bp(sy.rng.standard_normal(len(s_t)), f * .6, f * 1.5) * np.exp(-s_t / .005) * .6
    c += np.sin(2 * np.pi * (210 + 40 * sy.rng.random()) * s_t) * np.exp(-s_t / .012) * .5
    return c * g


def zap(g=1.0):
    """estalo digital curto (o "glitch" do nome no HUD)"""
    s_t = T(.05); f = 900 + 2600 * sy.rng.random()
    return (np.sign(np.sin(2 * np.pi * f * s_t)) * .4 + bp(sy.rng.standard_normal(len(s_t)), 2000, 9000) * .5) * np.exp(-s_t / .012) * g


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); out = np.zeros(n)
    for o, p in parts: i = int(o * SR); out[i:i + len(p)] += p
    return out


# ---------------------------------------------------------------- harmonia (início, fim, notas, ganho, corte, baixo)
gr = E['greet']
CH = [(0.0, 5.75, [48, 55, 59, 62, 64], .62, 900, 36),          # Cmaj9: inglês
      (5.7, 7.45, [41, 48, 52, 57, 60], .55, 800, 29),           # Fmaj9: o globo, o menu
      (7.42, 8.5, [43, 50, 55, 57, 62], .35, 500, 31),           # G6/9 abafado: HUD
      (8.45, 11.25, [45, 52, 55, 59, 64], .66, 1300, 33),        # Am9: "Pronto!"
      (11.2, 13.75, [41, 48, 52, 57, 64], .62, 1200, 29),        # Fmaj9: digitação
      (13.7, 15.75, [38, 45, 48, 53, 57], .62, 1200, 26),        # Dm9: a carteira
      (15.7, 17.9, [43, 50, 53, 57, 59, 64], .62, 1250, 31),     # G13
      (17.85, gr[0] - .05, [41, 48, 52, 55, 60, 64], .7, 1400, 29),   # Fmaj9 → "mais países"
      (gr[0] - .1, gr[1], [45, 52, 55, 59, 64], .7, 1500, 33),   # Am9 · ¡Hola!
      (gr[1] - .05, gr[2], [41, 48, 53, 57, 60, 64], .7, 1500, 29),   # Fmaj9 · Bonjour
      (gr[2] - .05, gr[3], [48, 55, 59, 62, 64], .7, 1500, 36),  # Cmaj9 · Hallo
      (gr[3] - .05, gr[4], [43, 50, 55, 59, 62, 64], .72, 1600, 31),  # G6/9 · こんにちは
      (gr[4] - .05, E['out'][0] + .1, [40, 47, 52, 55, 59, 62], .7, 1500, 28),   # Em7 · 안녕하세요
      (E['out'][0], DUR, [36, 48, 55, 59, 62, 64, 67], .85, 1500, 24)]          # Cmaj9 longo
for t0, t1, ms, g, cut, root in CH:
    pad(ms, t0, t1, g, cut)
    if t0 > 7 or t0 == 0: music.add(sub(note(root), d=min(2.4, t1 - t0 + .3), dec=(t1 - t0) * .4) * .7, t0 + (.5 if t0 == 0 else 0))


def chord_at(t):
    c = [x for x in CH if x[0] <= t + .01]; return c[-1][2] if c else CH[0][2]


# marimba: colcheias esparsas no inglês, semicolcheias no globo; some no HUD
t = G0; i = 0
while t < E['out'][0] + .2:
    hud = E['tap2'] - .1 < t < E['hudoff'][1]
    ms = chord_at(t); up = [m + 12 for m in ms if m >= 52] or [m + 24 for m in ms]
    if t < E['tap2']:            # inglês: uma nota a cada colcheia, metade das vezes
        if i % 2 == 0 and (i // 2) % 3 != 2: music.add(mallet(up[(i // 2) % len(up)], .16), t, pan=-.3 if (i // 2) % 2 else .3)
    elif not hud:
        dense = t >= E['soon']
        if dense or i % 2 == 0:
            g = .12 if dense else .14
            music.add(mallet(up[(i * 3) % len(up)] + (12 if dense and i % 8 == 6 else 0), g * (1.25 if i % 4 == 0 else 1)), t, pan=-.35 if i % 2 else .35)
    t += s16; i += 1

# bossa leve no português e no globo: clave de bossa no aro (3-2), chocalho, bumbo suave e baixo no 1 e no "e" do 2
CLAVE = {0, 3, 6, 10, 13}
t0 = E['hudoff'][1] + .2; t = G0 + np.ceil((t0 - G0) / beat) * beat; i = 0
while t < E['out'][0]:
    bar16 = i % 16; ramp = min(1, (t - t0) / 1.5)
    if bar16 in CLAVE and (i // 16) % 2 == 0 or bar16 in {2, 8} and (i // 16) % 2 == 1:
        music.add(rim(.22 * ramp), t, pan=.2)
    music.add(shaker((.07 if i % 2 else .045) * ramp), t + (s16 * .08 if i % 2 else 0), pan=-.25)
    if bar16 in (0, 8): music.add(kick(.3, .09, 46, 60) * .42 * ramp, t)
    if bar16 in (0, 6, 8, 14):
        root = [x for x in CH if x[0] <= t + .01][-1][5]
        music.add(lp(sub(note(root + (7 if bar16 in (6, 14) else 0)), d=.4, dec=.16), 600) * .5 * ramp, t)
    t += s16; i += 1
# o HUD fecha a música num filtro (troca o trecho por uma versão abafada que volta a abrir)
a, b = int(E['tap2'] * SR), int((E['hudoff'][1] + .15) * SR)
for bus in (music,):
    for ch in ('L', 'R'):
        x = getattr(bus, ch); seg_ = x[a:b].copy(); low = lp(seg_, 420, 2)
        w = np.clip(np.minimum(np.arange(len(seg_)) / (.08 * SR), (len(seg_) - np.arange(len(seg_))) / (.12 * SR)), 0, 1)
        x[a:b] = seg_ * (1 - w) + low * w * .8
verb(music, .26, 2.4)

# ---------------------------------------------------------------- efeitos
room = lp(sy.rng.standard_normal(sy.N), 300) * .04 * np.clip(np.minimum(sy.tt / .6, (DUR - .2 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
sfx.add(whoosh(1.1, 120, 900, .6), 0.0)                                         # o terminal acende
sfx.add(mix((0, glass(1046.5, 1.2, .5) * .34), (.09, glass(1318.5, 1.0, .5) * .26)), E['hint'], pan=.5)   # o globo pulsa
sfx.add(whoosh(.9, 200, 1400, .32), E['zoom'][0], pan=.4)                        # câmera aproxima
sfx.add(thock() * .9, E["tap1"], pan=.45)   # clique no globo
sfx.add(mix((0, tick(2000, .004) * .8), (.04, plip(1318, .2, .04) * .5)), E['menu'][0] + .02, pan=.45)    # menu abre
sfx.add(tick(2600, .003) * .45, E['hover'], pan=.4)
sfx.add(thock() * 1.0, E['tap2'], pan=.4)                                         # "Português"
sfx.add(whoosh(.7, 2400, 500, .75), E['hud'][0], pan=.1)                          # HUD entra
for k in range(8):                                                                 # estalos do nome
    sfx.add(zap(.13 if k % 2 == 0 else .08), E['glitch'][0] + k * .0625, pan=-.2 + .05 * k)
s_t = T(E['bar'][1] - E['bar'][0]); fsw = 300 * (1 + 3 * (s_t / s_t[-1]) ** 1.5)  # a barra enche: subida
sfx.add(np.sin(2 * np.pi * np.cumsum(fsw) / SR) * .09 * env(len(s_t), .05, .05) * (.4 + .6 * s_t / s_t[-1]), E['bar'][0], pan=0)
sfx.add(mix((0, bell(84, 1.6, .42)), (.09, bell(88, 1.5, .34)), (.18, bell(91, 1.4, .24))), E['swap'], pan=0)   # a página encaixa
sfx.add(whoosh(.8, 900, 3500, .3), E['hudoff'][0], pan=-.1)                       # HUD sai, câmera volta
sfx.add(whoosh(1.0, 1400, 300, .28), E['zoom'][2], pan=.2)
for k, ts in enumerate(E['keys']):                                                 # digitação
    sfx.add(key(1.0 if TL['q'][k] != ' ' else 1.3, 2300 + 600 * sy.rng.random()), ts, pan=-.15 + .3 * sy.rng.random())
sfx.add(key(1.3, 1700) + plip(1568, .06, .05)[:int(.06 * SR)] * .6, E['send'])
sfx.add(whoosh(.5, 600, 3000, .3), E['send'] + .02, pan=.3)
sfx.add(whoosh(.9, 300, 2200, .85), E['trans'][0], pan=.4)                         # a carteira abre
sfx.add(tick(2200, .005) * .35, E['wallet'][0] + .3, pan=.45)
t = E['wallet'][0] + .2; k = 0
while t < E['score'] + .8:                                                         # o score conta
    sfx.add(tick(2800 + 30 * k, .003) * .08, t, pan=.4); t += .07; k += 1
sfx.add(mix((0, bell(88, 1.3, .3)), (.07, bell(92, 1.2, .22))), E['score'] + .05, pan=.35)
for j in range(3): sfx.add(plip(note(79 + [0, 4, 7][j]), .35, .06) * .3, E['pos'] - .25 + j * .12, pan=.4)
sfx.add(whoosh(.8, 2000, 300, .32), E['wout'][0], pan=.4)                          # a carteira sai
s_t = T(2.2); swell = np.sin(2 * np.pi * 55 * s_t) * np.sin(np.pi * np.clip(s_t / 2.2, 0, 1)) ** 2 * .35
sfx.add(mix((0, swell), (.15, glass(783.99, 2.4, .8) * .12), (.3, glass(1174.66, 2.0, .6) * .08)), E['globe'][0] - .1, pan=.3)   # o globo aparece
sfx.add(mix((0, plip(note(84), .4, .07) * .32), (.25, plip(note(88), .4, .07) * .3)), E['live'], pan=.25)       # inglês e português acesos
sfx.add(whoosh(.9, 500, 2600, .22), E['live'] + .1, pan=.3)
for j in range(6): sfx.add(plip(note(91 + [0, 2, 4, 7, 9, 12][j]), .25, .04) * .3, E['soon'] + .08 * j, pan=.15 + .06 * j)   # os próximos aparecem
PENT = [72, 74, 76, 79, 81]
for j, g in enumerate(gr):                                                          # as saudações
    sfx.add(whoosh(.62, 700, 3200, .2), g - .58, pan=.3)
    sfx.add(mix((0, bell(PENT[j] + 12, 1.5, .34)), (0, plip(note(PENT[j] + 24), .3, .05) * .18)), g - .02, pan=.2 + .05 * j)
sfx.add(whoosh(.85, 300, 1800, .34), E['spin'][5][0], pan=.35)                       # o globo gira até o Japão
sfx.add(whoosh(.9, 1800, 200, .35), E['out'][0])
sfx.add(mix((0, bell(84, 1.3, .3)), (.06, bell(91, 1.2, .2))), E['ciao'] - .02, pan=-.25)
sfx.add(bell(84, 2.4, .4), E['logos'][0] + .05, pan=.1)
music.add(bell(79, 2.0, .2), E['tag'] + .05, pan=-.1)
music.add(bell(88, 2.0, .16), E['langs'] + .05, pan=.15)

on = [tuple(v) for v in E['lines'].values()]
r = master(D, music, sfx, onscreen=on, mus_db=float(os.environ.get('MUSDB', -53.5)), sfx_db=float(os.environ.get('SFXDB', -15)), target=-15.0)
print('voz − música por fala (dB):', r)
