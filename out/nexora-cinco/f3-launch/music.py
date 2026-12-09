"""Minutes After Launch · trilha original (76 BPM, Ré menor): cliques de mesa, pulsação fina de régua de edição (contador de
projetor), piano elétrico macio e graves discretos. A marca A tem um tick curto; a B usa o mesmo timbre em outro tom.
A trilha baixa quando a distância aparece, e a última nota dura menos de um segundo."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=5203)
import synth
music, sfx = Bus(), Bus()
BPM = 76; beat = 60 / BPM; bar = beat * 4
CH = [[50, 57, 60, 64, 65], [46, 53, 57, 62, 64], [43, 50, 53, 57, 58], [45, 52, 55, 57, 61]]   # Dm9 · Bbmaj9 · Gm9 · A7sus→A
ROOT = [38, 34, 31, 33]
END = E['lockup'][0] - .25


def ep(m, d=1.2, bright=1.0):
    """piano elétrico macio (sino + corpo senoidal)"""
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t + 1.2 * np.sin(2 * np.pi * f * s_t) * np.exp(-s_t / .25)) * np.exp(-s_t / .9)
    s += .25 * np.sin(2 * np.pi * 4 * f * s_t) * np.exp(-s_t / .08)
    return lp(s, 3200 * bright) * env(len(s_t), .003, .15)


def rtick(f=3800, dec=.0025, body=.0):
    """tick de régua: estalo seco agudo, com corpo opcional"""
    s_t = T(.06)
    s = (np.sin(2 * np.pi * f * s_t) * .5 + hp(sy.rng.standard_normal(len(s_t)), 3000) * .5) * np.exp(-s_t / dec)
    if body: s += np.sin(2 * np.pi * 220 * s_t) * np.exp(-s_t / .02) * body
    return s


def desk_click(g=1.0):
    """clique de mesa: plástico na madeira"""
    s_t = T(.12)
    return (np.sin(2 * np.pi * 1300 * s_t) * np.exp(-s_t / .006) * .6 + bp(sy.rng.standard_normal(len(s_t)), 900, 4200) * np.exp(-s_t / .01) * .6
            + np.sin(2 * np.pi * 160 * s_t) * np.exp(-s_t / .025) * .5) * g


def friction(d=.8):
    """acetato/marcador deslizando no papel"""
    return bp(sy.rng.standard_normal(int(d * SR)), 1800, 7000) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 1.5


# ---------------------------------------------------------------- pad
pad = np.zeros(synth.N); k = 0
while k * bar < END + 1:
    t0 = k * bar; s = saw_pad(CH[k % 4][:4], min(bar + 1.6, synth.DUR - t0), 1.4, 1.6, det=.05, saw=.18, sine=.7)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]; k += 1
pad = lp(pad, 1300)
GAP0 = E['gap5'] - .2
music.add(pad * curve([(0, 0), (1.2, .25), (5.6, .3), (6.4, .4), (13.8, .4), (14.4, .32), (22.4, .32), (23.2, .42), (GAP0 - .4, .42), (GAP0 + .2, .3),
                       (42.0, .25), (43.4, .25), (48.0, .2), (END, .1), (END + .8, 0), (synth.DUR, 0)]) * .05, 0)

# ---------------------------------------------------------------- grave discreto
bass = np.zeros(synth.N); x = 0.0
while x < END:
    c = int(x // bar) % 4; f = note(ROOT[c])
    for off, d, g in ((0, beat * 1.7, 1.0), (beat * 2.5, beat * .8, .5)):
        s_t = T(d); s = (np.sin(2 * np.pi * f * s_t) + .2 * np.sin(2 * np.pi * 2 * f * s_t)) * env(len(s_t), .02, .12) * np.exp(-s_t / 1.1)
        i = int((x + off) * SR); bass[i:i + len(s)] += s[:synth.N - i] * g
    x += bar
music.add(lp(bass, 240) * curve([(0, 0), (5.8, 0), (6.6, .6), (13.8, .6), (14.4, .2), (22.6, .2), (23.3, .65), (GAP0 - .3, .65), (GAP0 + .2, 0),
                                  (41.6, 0), (42.6, .3), (43.4, .1), (END, 0), (synth.DUR, 0)]) * .15, 0)

# ---------------------------------------------------------------- pulsação fina (régua/contador): semicolcheias muito leves
pulse = gfun([(0, .25), (5.8, .25), (6.6, 1), (13.8, 1), (14.4, .45), (22.6, .45), (23.2, 1), (GAP0 - .3, 1), (GAP0, 0), (41.4, 0), (42.4, .5),
              (43.4, .3), (END, .3), (END + .01, 0), (99, 0)])
x = 0.0; j = 0
while x < END:
    g = pulse(x)
    if g > .01:
        acc = 1.0 if j % 4 == 0 else .45
        music.add(rtick(5200 if j % 4 == 0 else 6100, .0016), x, pan=.25 if j % 2 else -.15, gain=.04 * g * acc)
    j += 1; x += beat / 4

# ---------------------------------------------------------------- piano elétrico: figura curta (fora das falas em quadro)
pat = [0, 2, 4, 3, 1, 2, 4, 2]
dens = gfun([(0, 0), (5.8, 0), (6.6, .8), (13.8, .8), (14.4, 0), (22.8, 0), (23.3, 1), (GAP0 - .3, 1), (GAP0, 0), (99, 0)])
x = 0.0; j = 0
while x < END:
    g = dens(x); c = int(x // bar) % 4
    if g > .01 and j % 2 == 0:
        music.add(ep(CH[c][pat[(j // 2) % 8]] + 12, 1.1), x + (.01 if j % 4 else 0), pan=-.2 if j % 4 else .2, gain=.055 * g)
    j += 1; x += beat / 2

# ---------------------------------------------------------------- nota final curta (menos de um segundo) sobre o logo
LK = E['lockup'][0]
for i, m in enumerate((62, 69, 74, 77)):
    s_t = T(1.0); f = note(m)
    s = (np.sin(2 * np.pi * f * s_t) + .2 * np.sin(2 * np.pi * 2 * f * s_t)) * env(len(s_t), .004, .25) * np.exp(-s_t / .35)
    music.add(lp(s, 3000) * (.16 if i == 0 else .08), LK + .01 * i, pan=-.2 + .13 * i)

# ---------------------------------------------------------------- efeitos
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'room':
        s_t = T(5.5); hum = (np.sin(2 * np.pi * 60 * s_t) * .5 + np.sin(2 * np.pi * 120 * s_t) * .3) * env(len(s_t), 1.2, 1.8)
        sfx.add(lp(hum, 400) + lp(sy.rng.standard_normal(len(s_t)), 3000) * .05 * env(len(s_t), 1.2, 1.8), t, gain=.12)
    elif k == 'tilt': sfx.add(whoosh(1.6, 2400, 500, 1.0), t, gain=.5)
    elif k == 'drag': sfx.add(friction(.8), t, pan=-.15, gain=.045 if 6 < t < 41 else .4)
    elif k == 'stop': sfx.add(desk_click(), t, pan=-.15, gain=.4); sfx.add(rtick(3000, .003, .4), t + .01, pan=-.15, gain=.3)
    elif k == 'label': sfx.add(plip(note(86), .4, .08), t, pan=.2, gain=.14)
    elif k == 'zero': sfx.add(rtick(2800, .004, .5), t, gain=.35); sfx.add(plip(note(74), .5, .1), t + .02, gain=.12)
    elif k == 'sheet': sfx.add(friction(.7) * .8 + bp(sy.rng.standard_normal(int(.7 * SR)), 5000, 11000) * .2, t, pan=.4, gain=.13)
    elif k == 'row':
        for i in range(9): sfx.add(rtick(3300 + 120 * i, .003, .3), t + .045 * i, pan=-.4 + .1 * i, gain=.32)
        sfx.add(plip(note(81 if ev['g'] == 'A' else 76), .4, .08), t + .42, gain=.12)
    elif k == 'bracket': sfx.add(desk_click(.8), t, pan=.4, gain=.6); sfx.add(plip(note(88), .35, .07), t + .3, pan=.4, gain=.2)
    elif k == 'flip': sfx.add(whoosh(1.2, 500, 2600, 1.0), t, gain=.55); sfx.add(desk_click(.6), t + 1.0, gain=.25)
    elif k == 'switch': sfx.add(click(2, 3000), t, pan=.3, gain=.35); sfx.add(plip(note(84), .3, .06), t + .05, pan=.3, gain=.12)
    elif k == 'axis':
        for i in range(5): sfx.add(rtick(2600 + 200 * i, .004, .35), t + .3 * i, pan=-.3 + .15 * i, gain=.5)
    elif k == 'move': sfx.add(whoosh(.7, 900, 2600, 1.0), t, gain=.4)
    elif k == 'zoom': sfx.add(whoosh(1.4, 600, 3400, 1.0), t, gain=.5); sfx.add(friction(1.2) * .4, t, pan=.4, gain=.25)
    elif k == 'unzoom': sfx.add(whoosh(1.4, 3400, 600, 1.0), t, gain=.32); sfx.add(friction(1.2) * .4, t, pan=.4, gain=.1)
    elif k == 'mark':     # mesmo timbre, outro tom
        f0 = 2093 if ev['g'] == 'A' else 1568
        sfx.add(rtick(f0, .006, .5), t, pan=-.2 if ev['g'] == 'A' else .3, gain=.5)
        sfx.add(plip(f0 / 2, .45, .09), t, pan=-.2 if ev['g'] == 'A' else .3, gain=.16)
    elif k == 'tc':
        for i in range(4): sfx.add(rtick(4200 + 250 * i, .004, .4), t + .06 * i, pan=-.2 if ev['g'] == 'A' else .3, gain=.42)
        sfx.add(plip(note(93 if ev['g'] == 'A' else 88), .3, .06), t + .26, pan=-.2 if ev['g'] == 'A' else .3, gain=.18)
    elif k == 'path':
        for i in range(6): sfx.add(rtick(3000 - 150 * i, .004, .35), t + .2 * i, pan=-.1 * i, gain=.5)
        sfx.add(friction(1.2) * .5, t, pan=-.2, gain=.2)
    elif k == 'arrow': sfx.add(whoosh(.9, 1200, 2400, .8), t, gain=.35)
    elif k == 'gap': sfx.add(chime([(74, .3), (81, .2), (86, .12)], 2.0), t, gain=.12)
    elif k == 'wipe': sfx.add(whoosh(1.3, 3000, 700, 1.0), t, pan=-.3, gain=.45)
    elif k == 'lockup': pass
verb(music, .2, 2.2); verb(sfx, .15, 1.8)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
