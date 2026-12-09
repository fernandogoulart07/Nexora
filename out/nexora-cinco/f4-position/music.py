"""Inside a Position · trilha original (94 BPM, Fá maior): marimba macia, texturas de papel, clique de ponta de madeira e graves
pequenos. As quatro peças soam como uma frase de quatro notas (a mesma frase volta na barra e na prateleira).
A trilha recua durante a conta; o ponto mais silencioso é a leitura de 48%. Um toque de papel marca a volta ao ativo."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=5404)
import synth
music, sfx = Bus(), Bus()
BPM = 94; beat = 60 / BPM; bar = beat * 4
CH = [[53, 57, 60, 64], [50, 53, 57, 60], [46, 50, 53, 57], [48, 52, 55, 60]]      # Fmaj7 · Dm7 · Bbmaj7 · C
ROOT = [41, 38, 34, 36]
PHRASE = [72, 69, 65, 67]                                                           # a frase das quatro peças (C A F G)
END = E['lockup'][0] - .1


def marimba(m, d=.9, bright=1.0):
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t) * np.exp(-s_t / (.42 if m < 72 else .3))
    s += .32 * np.sin(2 * np.pi * 3.93 * f * s_t) * np.exp(-s_t / .05) * bright
    s += .06 * np.sin(2 * np.pi * 9.2 * f * s_t) * np.exp(-s_t / .012) * bright
    s += bp(sy.rng.standard_normal(len(s_t)), 1800, 6000) * np.exp(-s_t / .004) * .12
    return s * env(len(s_t), .002, .12)


def wood(g=1.0, f=950):
    """clique de ponta de madeira"""
    s_t = T(.09)
    return (np.sin(2 * np.pi * f * s_t) * np.exp(-s_t / .018) * .7 + bp(sy.rng.standard_normal(len(s_t)), 2200, 6500) * np.exp(-s_t / .003) * .5) * g


def paper(d=.5, lo=1500, hi=7500, grain=40):
    """papel: ruído filtrado com grãos de amassado"""
    n = int(d * SR); x = bp(sy.rng.standard_normal(n), lo, hi)
    am = np.repeat(np.abs(sy.rng.standard_normal(int(d * grain) + 2)), int(SR / grain) + 1)[:n]
    return x * (.35 + am * .65) * np.sin(np.linspace(0, np.pi, n)) ** 1.2


def thump(f=110, g=1.0):
    s_t = T(.25); return np.sin(2 * np.pi * f * s_t * (1 + .3 * np.exp(-s_t / .02))) * np.exp(-s_t / .07) * g


# ---------------------------------------------------------------- dinâmica: recuo na conta, silêncio na leitura de 48%
CALC0, CALC1 = E['pctA'] - .3, E['den4'][1] + .2
lvl = gfun([(0, .35), (6.6, .4), (7.4, .8), (12.4, .8), (13.0, 1), (14.6, 1), (15.4, .7), (23.6, .75), (24.3, .9), (CALC0 - .2, .9), (CALC0 + .4, .05), (CALC1 - .2, .05),
            (CALC1 + .9, .75), (35.0, .8), (35.6, .6), (41.4, .6), (41.8, .75), (42.4, .5), (44.6, .55), (45.6, .45), (50.6, .45), (51.4, .7), (END, .6), (END + .05, 0), (99, 0)])

# leito macio (quase só na leitura)
pad = np.zeros(synth.N); k = 0
while k * bar < END + 1:
    t0 = k * bar; s = saw_pad(CH[k % 4], min(bar + 1.4, synth.DUR - t0), 1.2, 1.4, det=.04, saw=.1, sine=.85)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]; k += 1
music.add(lp(pad, 1100) * curve([(0, 0), (1.0, .35), (CALC0, .35), (CALC0 + .4, .22), (CALC1, .22), (CALC1 + 1, .3), (END, .25), (END + .6, 0), (synth.DUR, 0)]) * .04, 0)

# ostinato de marimba (colcheias), densidade segue a dinâmica
pat = [0, 2, 1, 3, 2, 1, 3, 2]
x = 0.0; j = 0
while x < END:
    g = lvl(x); c = int(x // bar) % 4
    if g > .15 and (j % 2 == 0 or g > .7):
        n = CH[c][pat[j % 8]] + 12
        music.add(marimba(n, .8, .8), x + (.012 if j % 2 else 0), pan=-.25 if j % 4 < 2 else .25, gain=.11 * g * (1 if j % 2 == 0 else .7))
    j += 1; x += beat / 2

# graves pequenos (pluck grave na cabeça do compasso e no 3º tempo)
x = 0.0
while x < END:
    c = int(x // bar) % 4; g = lvl(x)
    if g > .3:
        for off, gg in ((0, 1.0), (beat * 2.5, .55)):
            s_t = T(beat * 1.4); f = note(ROOT[c])
            s = (np.sin(2 * np.pi * f * s_t) + .25 * np.sin(2 * np.pi * 2 * f * s_t)) * np.exp(-s_t / .35) * env(len(s_t), .006, .1)
            music.add(lp(s, 300), x + off, gain=.17 * g * gg)
    x += bar

# chocalho de papel muito leve nos contratempos
x = beat / 2
while x < END:
    g = lvl(x)
    if g > .6: music.add(paper(.07, 4000, 11000, 120), x, pan=.35, gain=.05 * g)
    x += beat

# nota final curta no logo
LK = E['lockup'][0]
for i, m in enumerate((53, 60, 65, 69, 72)):
    music.add(marimba(m, 1.2, .9), LK + .02 * i, pan=-.2 + .1 * i, gain=.14 if i else .18)

# ---------------------------------------------------------------- efeitos
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'room':
        s_t = T(6.0); sfx.add(lp(sy.rng.standard_normal(len(s_t)), 1600) * .05 * env(len(s_t), 1.5, 2.0), t, gain=.5)
    elif k == 'place': sfx.add(thump(150, .9), t, pan=-.1, gain=.42); sfx.add(wood(.5, 700), t, pan=-.1, gain=.42); sfx.add(paper(.18, 2000, 7000), t - .05, pan=-.1, gain=.2)
    elif k == 'tilt': sfx.add(whoosh(1.5, 600, 2400, .9), t, gain=.42)
    elif k == 'select': sfx.add(wood(1.0, 1150), t, pan=-.2, gain=.5); sfx.add(marimba(84, .5), t + .03, pan=-.2, gain=.12)
    elif k == 'card': sfx.add(paper(.45, 1800, 8000, 60), t, pan=-.15, gain=.4); sfx.add(marimba(77, .6), t + .3, pan=-.15, gain=.1)
    elif k == 'fold': sfx.add(paper(.8, 1500, 7000, 45), t, pan=-.1, gain=.2); sfx.add(thump(120, .6), t + .85, gain=.3)
    elif k == 'link':
        for i in range(5): sfx.add(marimba(72 + [0, 2, 4, 5, 7][i], .4, .6), t + .12 * i, pan=-.4 + .2 * i, gain=.07)
    elif k == 'slide': sfx.add(paper(1.0, 900, 5000, 25) * .8, t, pan=.2, gain=.32)
    elif k == 'roll': sfx.add(whoosh(1.3, 500, 2600, .9), t, gain=.4)
    elif k == 'unfold': sfx.add(paper(.7, 1600, 8000, 55), t, pan=.3, gain=.2 if 35 < t < 41.5 else .42); sfx.add(thump(140, .5), t + .7, pan=.3, gain=.25)
    elif k == 'row': sfx.add(wood(.6, 1300), t, pan=.4, gain=.55 if ev['i'] == 0 else .3); sfx.add(marimba(PHRASE[0], .7), t, pan=.4, gain=.12 if ev['i'] == 0 else 0)
    elif k == 'piece':
        i = ev['i']; sfx.add(paper(.3, 2000, 7000, 70), t - .25, pan=.3, gain=.22)
        sfx.add(wood(.9, 850), t, pan=.1, gain=.3); sfx.add(marimba(PHRASE[i], .7), t, pan=-.1 + .1 * i, gain=.14)
    elif k == 'sum':
        for i in range(4): sfx.add(wood(.7, 1400 + 120 * i), t + [0, .32, .67, 1.02][i], pan=.4, gain=.45)
    elif k == 'total': sfx.add(marimba(77, .9) + marimba(81, .9) * .7, t, pan=.4, gain=.16)
    elif k == 'shift': sfx.add(whoosh(.9, 700, 2400, .8), t, gain=.35); sfx.add(paper(.6, 1200, 6000, 40), t, gain=.2)
    elif k == 'fit':
        i = ev['i']; sfx.add(wood(1.0, 900 + 60 * i), t, pan=-.3 + .2 * i, gain=.3); sfx.add(thump(160, .5), t, pan=-.3 + .2 * i, gain=.22)
        sfx.add(marimba(PHRASE[i], .7), t, pan=-.3 + .2 * i, gain=.13)
    elif k == 'pct': sfx.add(marimba(84 if ev['i'] == 0 else 79, .4, .5), t, pan=-.3 + .2 * ev['i'], gain=.05 if ev['i'] == 0 else .04)
    elif k == 'eq': sfx.add(wood(.5, 1600), t, gain=.2)
    elif k == 'cursor': sfx.add(paper(.4, 3000, 9000, 80) * .6, t, pan=.3, gain=.35)
    elif k == 'click': sfx.add(wood(1.1, 1250), t, pan=-.2, gain=.55); sfx.add(marimba(81, .5), t + .02, pan=-.2, gain=.12)
    elif k == 'paper':     # o toque de papel reservado para a volta ao ativo
        sfx.add(paper(.9, 1200, 7500, 35), t, pan=-.2, gain=.5); sfx.add(thump(130, .8), t + .95, pan=-.2, gain=.4); sfx.add(wood(.5, 760), t + .95, pan=-.2, gain=.4)
    elif k == 'line':
        i = ev['i']; sfx.add(paper(.25, 2000, 7000, 70), t - .2, pan=.4, gain=.15)
        sfx.add(wood(.7, 900), t, pan=.4, gain=.22); sfx.add(marimba(PHRASE[i] - 12, .7), t, pan=.4, gain=.12)
        if i == 3: sfx.add(paper(.35, 1500, 6500, 50), t, pan=.4, gain=.26)
    elif k == 'sheet': sfx.add(paper(1.0, 900, 6500, 30), t, pan=.5, gain=.45)
    elif k == 'lockup': pass
verb(music, .18, 1.8); verb(sfx, .12, 1.4)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
