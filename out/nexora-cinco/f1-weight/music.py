"""The Weight of a Wallet · trilha original (84 BPM, Lá menor): ataques curtos de feltro e metal, baixo discreto que recua nas
falas em quadro, som físico de discos para cada grupo selecionado, encaixe curto quando cada média fecha e uma única nota
sustentada no encerramento."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=5401)
import synth
music, sfx = Bus(), Bus()
BPM = 84; beat = 60 / BPM; bar = beat * 4
CH = [[57, 64, 67, 71, 72], [53, 60, 64, 69, 72], [50, 57, 60, 64, 65], [52, 59, 62, 64, 68]]   # Am9 · Fmaj7 · Dm9 · E7(sus)
ROOT = [33, 29, 26, 28]
END = E['lockup'][0] - .2          # a música rítmica para antes do lockup


def felt(m, d=.9, bright=1.0):
    """martelo de feltro: ataque macio, poucas harmônicas, abafado"""
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t) + .35 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / .12) + .12 * np.sin(2 * np.pi * 3 * f * s_t) * np.exp(-s_t / .06)
    s *= np.exp(-s_t / .32) * env(len(s_t), .006, .08)
    thump = lp(sy.rng.standard_normal(len(s_t)), 900) * np.exp(-s_t / .01) * .25
    return lp(s + thump, 2400 * bright)


def metal(f0=2600, d=.45, dec=.16):
    """barra pequena de metal percutida: parciais inarmônicas, decaimento curto"""
    s_t = T(d); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, 1), (2.32, .55, .6), (4.25, .3, .35), (6.63, .16, .22)):
        s += np.sin(2 * np.pi * f0 * r * s_t + r) * a * np.exp(-s_t / (dec * dd))
    s += hp(sy.rng.standard_normal(len(s_t)), 5000) * np.exp(-s_t / .002) * .4
    return s * env(len(s_t), .0008, .03)


def coin(f0=3100, d=.5):
    """disco de cobre tocando a bancada: tilintar + baque surdo"""
    s_t = T(d); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .2), (1.47, .6, .14), (2.09, .45, .1), (2.94, .25, .07)):
        s += np.sin(2 * np.pi * f0 * r * s_t + r * 2) * a * np.exp(-s_t / dd)
    body = np.sin(2 * np.pi * 180 * s_t) * np.exp(-s_t / .02) * .6 + lp(sy.rng.standard_normal(len(s_t)), 1200) * np.exp(-s_t / .012) * .4
    return (s * .5 + body) * env(len(s_t), .0005, .03)


def thud(d=.25):
    s_t = T(d)
    return (np.sin(2 * np.pi * 110 * s_t) * np.exp(-s_t / .05) + lp(sy.rng.standard_normal(len(s_t)), 700) * np.exp(-s_t / .015) * .6) * env(len(s_t), .001, .02)


def latch():
    """encaixe: clique mecânico duplo + corpo grave"""
    out = np.zeros(int(.5 * SR))
    for j, (f, g) in enumerate(((3400, .5), (2200, .8))):
        s_t = T(.08); c = (np.sin(2 * np.pi * f * s_t) * .5 + bp(sy.rng.standard_normal(len(s_t)), 1500, 6000) * .6) * np.exp(-s_t / .005)
        i = int(j * .028 * SR); out[i:i + len(c)] += c * g
    s_t = T(.3); out[:len(s_t)] += np.sin(2 * np.pi * 140 * s_t) * np.exp(-s_t / .04) * .7
    return out


# ---------------------------------------------------------------- pad discreto (metal escovado: brilho baixo)
CL = bar
pad = np.zeros(synth.N); k = 0
while k * CL < END + 1:
    t0 = k * CL; s = saw_pad(CH[k % 4][:4], min(CL + 1.8, synth.DUR - t0), 1.6, 1.8, det=.04, saw=.12, sine=.8)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]; k += 1
pad = lp(pad, 900)
music.add(pad * curve([(0, 0), (1.0, .3), (6.0, .35), (6.8, .6), (13.6, .6), (14.2, .4), (22.6, .4), (23.2, .5), (34.0, .55), (34.6, .75),
                       (43.6, .7), (44.2, .35), (50.0, .3), (END, .12), (END + 1.2, 0), (synth.DUR, 0)]) * .045, 0)

# ---------------------------------------------------------------- baixo discreto (recua nas falas em quadro)
bass = np.zeros(synth.N)
x = 0.0; j = 0
while x < END:
    c = int(x // CL) % 4; f = note(ROOT[c])
    for off, d, g in ((0, beat * 1.6, 1.0), (beat * 2.5, beat * .9, .55)):
        s_t = T(d); s = (np.sin(2 * np.pi * f * s_t) + .18 * np.sin(2 * np.pi * 2 * f * s_t)) * env(len(s_t), .02, .12) * np.exp(-s_t / 1.2)
        i = int((x + off) * SR); bass[i:i + len(s)] += s[:synth.N - i] * g
    x += CL
music.add(lp(bass, 260) * curve([(0, 0), (5.6, 0), (6.6, .8), (13.6, .8), (14.3, .2), (20.6, .2), (21.4, .7), (34.0, .75), (34.6, 1.0), (43.6, .95),
                                  (44.3, .15), (49.6, .15), (50.4, .3), (END, 0), (synth.DUR, 0)]) * .16, 0)

# ---------------------------------------------------------------- feltro: arpejo curto em colcheias; metal nos tempos fortes
pat = [0, 2, 3, 1, 2, 4, 3, 2]
dens = gfun([(0, .35), (5.8, .35), (6.6, 1), (13.6, 1), (14.2, .55), (22.4, .55), (23.0, .5), (33.8, .5), (34.4, 1), (43.6, 1), (44.2, .5),
             (END, .4), (END + .01, 0), (99, 0)])
x = 0.0; j = 0
while x < END:
    g = dens(x); c = int(x // CL) % 4
    if g > .01 and (g > .6 or j % 2 == 0):
        m = CH[c][pat[j % 8]] + 12
        music.add(felt(m, .8) * (.11 if j % 4 == 0 else .07) * g, x + (.012 if j % 2 else 0), pan=-.25 if j % 2 else .2)
    if j % 8 == 0 and 6.4 < x < END and not (14 < x < 22.6) and not (44 < x < 51):
        music.add(metal(2480 + 140 * c, .5, .12), x, pan=.3, gain=.02)
    # pulso de feltro (bumbo macio) no 1 e no 3 fora das falas em quadro
    if j % 4 == 0 and 6.6 < x < END and not (14.2 < x < 22.4) and not (44.2 < x < 51):
        s_t = T(.3); kk = np.sin(2 * np.pi * np.cumsum(52 + 40 * np.exp(-s_t / .025)) / SR) * np.exp(-s_t / .09)
        music.add(lp(kk, 400), x, gain=.16 * (.4 if 23 < x < 34 else 1))
    j += 1; x += beat / 2

# ---------------------------------------------------------------- nota única sustentada no encerramento (Lá)
s_t = T(synth.DUR - E['lockup'][0] + .1); f = note(57)
fin = (np.sin(2 * np.pi * f * s_t) + .25 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / 1.2) + .1 * np.sin(2 * np.pi * 3 * f * s_t) * np.exp(-s_t / .6))
fin *= env(len(s_t), .04, .3) * (.6 + .4 * np.exp(-s_t / 1.5))
music.add(lp(fin, 2400) * .2, E['lockup'][0] - .1)
music.add(metal(2200, 2.0, .7) * .5, E['lockup'][0] - .1, pan=0, gain=.06)

# ---------------------------------------------------------------- efeitos
NUMN = {'A': [76, 79, 81], 'B': [72, 74, 76]}
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'group':      # um som físico por grupo: n discos de cobre
        for i in range(ev['n']):
            sfx.add(coin(2900 + 260 * i + (300 if ev.get('sel') else 0)), t + .07 * i, pan=ev.get('pan', 0) + .06 * (i - ev['n'] / 2), gain=.05)
    elif k == 'tag': sfx.add(tick(2600, .004), t, pan=ev.get('pan', 0), gain=.03)
    elif k == 'info': sfx.add(plip(note(88), .3, .05), t, pan=.5, gain=.06)
    elif k == 'tap': sfx.add(click(1, 2600), t, pan=.1, gain=.15); sfx.add(thud(), t, gain=.12)
    elif k == 'plate': sfx.add(thud(.3), t, pan=ev.get('pan', 0), gain=.16)
    elif k == 'notes':
        for i in range(8): sfx.add(tick(2300 + 90 * i, .003), t + .14 * i + (.55 if i >= 3 else 0) - (.42 if i >= 3 else 0), pan=-.4 + .1 * i, gain=.3)
    elif k == 'panel': sfx.add(whoosh(.7, 700, 2400, .12), t, pan=0); sfx.add(chime([(81, .3), (88, .15)], 1.0), t + .25, gain=.05)
    elif k == 'num': sfx.add(metal(note(NUMN[ev['g']][ev['i']] + 24) / 4 * 2, .5, .12), t + .5, pan=.25, gain=.08); sfx.add(felt(NUMN[ev['g']][ev['i']], .6), t + .5, pan=.25, gain=.11)
    elif k == 'snap': sfx.add(latch(), t, pan=.3, gain=.13); sfx.add(felt(69 if ev['g'] == 'A' else 64, 1.0), t + .02, pan=.3, gain=.1)
    elif k == 'fold': sfx.add(whoosh(.9, 1800, 600, .15), t); sfx.add(thud(.3), t + .9, gain=.2)
    elif k == 'weight': sfx.add(metal(1760, .9, .3), t, pan=-.1, gain=.07); sfx.add(felt(57, 1.2), t, gain=.12)
    elif k == 'other':
        for i in range(6): sfx.add(tick(1900, .003), t + .06 * i, pan=.2 + .05 * i, gain=.25)
    elif k == 'open': sfx.add(felt(69, 1.0), t, pan=.35, gain=.05); sfx.add(felt(76, 1.0), t + .05, pan=.35, gain=.04)
    elif k == 'refl':
        s_t = T(1.4); sh = bp(sy.rng.standard_normal(len(s_t)), 4000, 11000) * np.sin(np.pi * s_t / 1.4) ** 2
        sfx.add(sh, t, pan=-.4, gain=.06); sfx.add(sh[::-1], t + .05, pan=.4, gain=.06)
    elif k == 'lockup': pass
for (t, d, f0, f1, g) in TL['whoosh']:
    sfx.add(whoosh(d, f0, f1, g * 3), t)
verb(music, .2, 2.2); verb(sfx, .16, 1.8)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
