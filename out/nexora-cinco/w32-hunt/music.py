"""Mandy, Token Hunter · 32 s · trilha original (96 BPM, Lá menor → Dó maior) com a voz da Mandy por cima.
Intro calma no terminal; na varredura entra o pulso, bumbo discreto e chimbal; os descartes têm um golpe cada
(poeira seco, robô metálico, cabala grave com quatro notas); os finalistas, três tons; as nove carteiras, nove notas;
no fim, um acorde maior longo e um sino na marca. A música abaixa sozinha quando ela fala (master)."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
init(DUR, seed=3207)
music, sfx = Bus(), Bus()
BPM = 96; beat = 60 / BPM; s16 = beat / 4


def pad(ms, t0, t1, g=1.0, cut=1200):
    p = saw_pad(ms, t1 - t0 + 1.2, a=.8, r=1.1, det=.09, saw=.24, sine=.55)
    music.add(lp(p, cut, 2) * g, t0)


def key(g=1.0, f=2600):
    s_t = T(.06)
    c = bp(sy.rng.standard_normal(len(s_t)), f * .6, f * 1.5) * np.exp(-s_t / .005) * .6
    c += np.sin(2 * np.pi * (210 + 40 * sy.rng.random()) * s_t) * np.exp(-s_t / .012) * .5
    return c * g


def bell(m, d=1.4, g=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .9), (2, .3, .5), (3.01, .14, .3), (4.2, .06, .15)):
        s += np.sin(2 * np.pi * f * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .003, .1) * g


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); out = np.zeros(n)
    for o, p in parts: i = int(o * SR); out[i:i + len(p)] += p
    return out


def hit(f0, dec=.12, noise=.4, g=1.0):
    """golpe de carimbo: corpo grave + estalo"""
    s_t = T(.35)
    body = np.sin(2 * np.pi * f0 * s_t * (1 + .6 * np.exp(-s_t / .02))) * np.exp(-s_t / dec)
    top = bp(sy.rng.standard_normal(len(s_t)), 1500, 6000) * np.exp(-s_t / .008) * noise
    return (body + top) * g


# ---------------------------------------------------------------- harmonia
CH = [(0.0, 6.1, [45, 52, 55, 59], .6, 900, 33),             # Am9
      (6.05, 10.4, [41, 48, 52, 57], .7, 1200, 29),          # Fmaj7
      (10.35, 14.45, [38, 45, 48, 53, 57], .72, 1100, 26),   # Dm9 (tensão nos descartes)
      (14.4, 17.4, [48, 55, 59, 62, 64], .75, 1400, 36),     # Cmaj9 (os finalistas)
      (17.35, 20.6, [43, 50, 55, 59, 64], .72, 1300, 31),    # G6
      (20.55, 24.5, [45, 52, 55, 59], .68, 1100, 33),        # Am9
      (24.45, 27.5, [41, 48, 52, 57, 60], .7, 1300, 29),     # Fmaj9
      (27.45, DUR, [36, 48, 55, 59, 62, 64], .85, 1400, 24)] # Cmaj9 longo
for t0, t1, ms, g, cut, root in CH:
    pad(ms, t0, t1, g, cut)
    music.add(sub(note(root), d=min(3.0, t1 - t0 + .4), dec=(t1 - t0) * .45) * .85, t0 + (.5 if t0 == 0 else 0))

# pulso em semicolcheias, da varredura até a saída
ARPS = [(6.05, [57, 60, 64, 67, 69, 67, 64, 60]), (10.35, [57, 60, 62, 65, 69, 65, 62, 60]), (14.4, [60, 64, 67, 71, 72, 71, 67, 64]),
        (17.35, [59, 62, 67, 71, 74, 71, 67, 62]), (20.55, [57, 60, 64, 67, 69, 67, 64, 60]), (24.45, [57, 60, 65, 69, 72, 69, 65, 60])]
t = E['send1'] + .2; i = 0
while t < E['out'][0] + .3:
    arp = [a for t0, a in ARPS if t >= t0 - .01]; arp = arp[-1] if arp else ARPS[0][1]
    g = (.085 + .05 * (i % 4 == 0)) * min(1, .2 + (t - E['send1']) / 2.0)
    g *= 1 - .5 * np.clip((t - E['out'][0]) / .3, 0, 1)
    music.add(lp(pluck(note(arp[i % 8] + 12), d=.25, dec=14, h2=.25), 3500) * max(g, 0), t, pan=-.3 if i % 2 else .3)
    t += s16; i += 1
# bumbo e chimbal discretos na varredura e nos finalistas; somem no detalhe da liquidez e voltam no gráfico
t = E['trans'][1]; i = 0
while t < E['out'][0]:
    quiet = E['detail'][0] < t < E['graph'][0]
    if not quiet:
        music.add(kick(.3, .1, 46, 66) * (.5 if i % 4 == 0 else .34), t)
        music.add(hat() * .2, t + beat / 2, pan=.25)
    t += beat; i += 1
verb(music, .3, 2.6)

# ---------------------------------------------------------------- efeitos
room = lp(sy.rng.standard_normal(sy.N), 300) * .04 * np.clip(np.minimum(sy.tt / .6, (DUR - .2 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
sfx.add(whoosh(1.1, 120, 900, .35), 0.0)                                       # o terminal acende
for q, ks in ((TL['q1'], E['keys1']), (TL['q2'], E['keys2'])):                  # digitação
    for k, ts in enumerate(ks):
        sfx.add(key(.32 if q[k] != ' ' else .45, 2300 + 600 * sy.rng.random()), ts, pan=-.15 + .3 * sy.rng.random())
for sd in (E['send1'], E['send2']):
    sfx.add(key(.6, 1700) + plip(1568, .06, .05)[:int(.06 * SR)] * .3, sd)
    sfx.add(whoosh(.5, 600, 3000, .3), sd + .02, pan=.3)
sfx.add(whoosh(.9, 300, 2200, .45), E['trans'][0], pan=.4)                       # o painel de varredura abre
for k, ts in enumerate(E['lanes']): sfx.add(mix((0, plip(note(76 + [0, 3, 7][k]), .4, .07) * .5), (0, tick(2400, .004) * .3)), ts, pan=.4)
# contadores girando: ticks bem baixos durante a varredura
t = E['scan'][0]; k = 0
while t < E['cut']:
    sfx.add(tick(3000 + 300 * (k % 3), .003) * .07, t, pan=.5); t += .085 + .03 * (k % 2); k += 1
sfx.add(hit(140, .10, .35, .55), E['dust'], pan=.25)                           # poeira: golpe seco
sfx.add(mix((0, hit(220, .08, .5, .5)), (0, bell(88, .5, .12))), E['bot'], pan=.35)     # robô: metálico
sfx.add(mix((0, hit(70, .2, .45, .8)), (0, sub(note(33), d=.6, dec=.25) * .5)), E['cabal'], pan=.2)   # cabala: grave
for j in range(4): sfx.add(plip(note(81 - j * 2), .3, .06) * .35, E['same'] - .05 + j * .05, pan=.1 + .1 * j)
sfx.add(whoosh(.8, 2600, 300, .4), E['collapse'][0], pan=.3)
for j, ts in enumerate(E['fin']): sfx.add(bell([76, 79, 83][j], 1.2, .35), ts, pan=.1 + .25 * j)
sfx.add(mix((0, bell(84, 1.4, .35)), (.08, bell(88, 1.3, .28))), E['lead'], pan=.1)
for j in range(9): sfx.add(plip(note(72 + [0, 2, 4, 7, 9, 12, 14, 16, 19][j]), .3, .05) * .26, E['nine'] + j * .045, pan=-.1 + .05 * j)
sfx.add(tick(2200, .005) * .4, E['early'], pan=.1)
sfx.add(whoosh(.6, 400, 2000, .3), E['detail'][0], pan=.4)
t = E['liq'][0]; k = 0
while t < E['liq'][1]:
    sfx.add(tick(2600 + 40 * k, .003) * .1, t, pan=.4); t += .06; k += 1
sfx.add(mix((0, bell(88, 1.3, .3)), (.07, bell(92, 1.2, .22))), E['healthy'], pan=.3)
sfx.add(tick(1900, .005) * .4, E['chip'], pan=.5)
sfx.add(thock() * 1.05, E['tap'], pan=.5)
gw = np.zeros(int(1.6 * SR)); w = whoosh(1.1, 300, 2400, .3); gw[:len(w)] += w
for j, ts in enumerate(E['gw']):
    p = plip(note(76 + [0, 3, 5, 7, 10, 12, 15, 17, 19][j]), .45, .07) * .15; i0 = int((ts - E['gw'][0]) * SR); gw[i0:i0 + len(p)] += p
sfx.add(gw, E['gw'][0] - .05, pan=.35)
sfx.add(whoosh(.9, 1800, 200, .35), E['out'][0])
music.add(bell(84, 2.4, .32), E['logos'][0] + .05, pan=.1)
music.add(bell(79, 2.0, .2), E['tag'] + .05, pan=-.1)

on = [tuple(v) for v in E['lines'].values()]
r = master(D, music, sfx, onscreen=on, mus_db=float(os.environ.get('MUSDB', -50)), sfx_db=float(os.environ.get('SFXDB', -15)), target=-15.0)
print('voz − música por fala (dB):', r)
