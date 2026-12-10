"""Bolhas → Altcoinist · 32 s · trilha original (98 BPM, Ré menor → Fá maior) com a voz da Mandy por cima.
Galáxia: pad calmo e um brilho de vidro. Wallet nº 1: entra o pulso em semicolcheias e um bumbo leve; cada token que
orbita ganha um "plip"; nas nove wallets, nove notas subindo. No mapa de convicção, as três checagens ganham um tique
e um sino; "good" bate um carimbo (BULLISH). TRADE e Altcoinist: cliques, o menu abre, o celular sobe; a compra tem um
toque, um zumbido curto e um acorde maior de confirmação. No fim, Fá maior longo e um sino na marca. Não cita nenhuma
música existente. A música abaixa sozinha quando ela fala (master)."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
init(DUR, seed=3232)
music, sfx = Bus(), Bus()
BPM = 98; beat = 60 / BPM; s16 = beat / 4


def pad(ms, t0, t1, g=1.0, cut=1200):
    p = saw_pad(ms, t1 - t0 + 1.2, a=.8, r=1.1, det=.08, saw=.22, sine=.58)
    music.add(lp(p, cut, 2) * g, t0)


def bell(m, d=1.4, g=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .9), (2, .3, .5), (3.01, .14, .3), (4.2, .06, .15)):
        s += np.sin(2 * np.pi * f * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .003, .1) * g


def key(g=1.0, f=2600):
    s_t = T(.06)
    c = bp(sy.rng.standard_normal(len(s_t)), f * .6, f * 1.5) * np.exp(-s_t / .005) * .6
    c += np.sin(2 * np.pi * (210 + 40 * sy.rng.random()) * s_t) * np.exp(-s_t / .012) * .5
    return c * g


def hit(f0, dec=.12, noise=.4, g=1.0):
    """golpe de carimbo: corpo grave + estalo"""
    s_t = T(.35)
    body = np.sin(2 * np.pi * f0 * s_t * (1 + .6 * np.exp(-s_t / .02))) * np.exp(-s_t / dec)
    top = bp(sy.rng.standard_normal(len(s_t)), 1500, 6000) * np.exp(-s_t / .008) * noise
    return (body + top) * g


def buzz(g=1.0):
    """vibração curta do celular (compra enviada)"""
    s_t = T(.22)
    return np.sin(2 * np.pi * 165 * s_t) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 30 * s_t))) * env(len(s_t), .01, .06) * g


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); out = np.zeros(n)
    for o, p in parts: i = int(o * SR); out[i:i + len(p)] += p
    return out


# ---------------------------------------------------------------- harmonia (início, fim, notas, ganho, corte, baixo)
CH = [(0.0, E['click1'], [50, 57, 60, 64, 65], .6, 900, 38),                     # Dm9: a galáxia
      (E['click1'] - .05, E['nine'] - .05, [46, 53, 57, 60, 65], .68, 1200, 34),  # B♭maj9: wallet nº 1
      (E['nine'] - .1, E['click2'], [48, 55, 58, 62, 64], .7, 1300, 36),          # C9sus: as nove wallets
      (E['click2'] - .05, E['good'] - .05, [50, 57, 60, 64, 69], .7, 1250, 38),  # Dm9: checagens
      (E['good'] - .1, E['tapA'], [41, 48, 53, 57, 60, 64], .74, 1450, 29),       # Fmaj9: "that's a good one"
      (E['tapA'] - .05, E['tap4'], [43, 50, 53, 57, 60, 62], .68, 1300, 31),      # Gm9: o celular
      (E['tap4'] - .05, E['out'][0] + .1, [46, 53, 57, 60, 62, 65], .74, 1450, 34),  # B♭6/9: comprou
      (E['out'][0], DUR, [41, 53, 57, 60, 64, 67], .7, 1400, 29)]                  # Fmaj9 longo
for t0, t1, ms, g, cut, root in CH:
    pad(ms, t0, t1, g, cut)
    music.add(sub(note(root), d=min(3.0, t1 - t0 + .4), dec=(t1 - t0) * .45) * .8, t0 + (.5 if t0 == 0 else 0))


def chord_at(t):
    c = [x for x in CH if x[0] <= t + .01]; return c[-1] if c else CH[0]


# pulso em semicolcheias (arpejo do acorde atual), da wallet nº 1 até a saída
t = E['click1'] + .1; i = 0
while t < E['out'][0] + .3:
    ms = chord_at(t)[2]; up = sorted(m + 12 for m in ms if m >= 52)
    arp = up + up[-2:0:-1]
    g = (.08 + .05 * (i % 4 == 0)) * min(1, .2 + (t - E['click1']) / 2.0)
    g *= 1 - .5 * np.clip((t - E['out'][0]) / .3, 0, 1)
    if E['tapA'] < t < E['card']: g *= .55                                       # respira na troca para o celular
    music.add(lp(pluck(note(arp[i % len(arp)]), d=.25, dec=14, h2=.25), 3400) * max(g, 0), t, pan=-.3 if i % 2 else .3)
    t += s16; i += 1
# bumbo e chimbal discretos a partir das nove wallets; somem na troca para o celular e voltam na compra
t = E['nine']; i = 0
while t < E['out'][0]:
    if not (E['tapA'] - .05 < t < E['card']):
        music.add(kick(.3, .1, 46, 64) * (.5 if i % 4 == 0 else .32), t)
        music.add(hat() * .2, t + beat / 2, pan=.25)
    t += beat; i += 1
verb(music, .3, 2.6)

# ---------------------------------------------------------------- efeitos
room = lp(sy.rng.standard_normal(sy.N), 300) * .04 * np.clip(np.minimum(sy.tt / .6, (DUR - .2 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
sfx.add(whoosh(1.1, 120, 900, .5), 0.0)                                            # o painel acende
s_t = T(2.0); swell = np.sin(2 * np.pi * 55 * s_t) * np.sin(np.pi * np.clip(s_t / 2.0, 0, 1)) ** 2 * .3
sfx.add(mix((0, swell), (.2, glass(783.99, 2.2, .8) * .1), (.4, glass(1174.66, 1.8, .6) * .07)), E['gal'][0], pan=.3)   # galáxia
for j in range(5): sfx.add(plip(note(84 + [0, 2, 5, 7, 9][j]), .25, .04) * .3, E['bubble'] + .06 * j, pan=.2 + .06 * j)   # bolhas
sfx.add(mix((0, bell(86, 1.0, .3)), (.07, bell(93, .9, .2))), E['bigger'], pan=.35)                                       # maior = score
sfx.add(mix((0, key(.7, 1900)), (0, plip(1568, .06, .05)[:int(.06 * SR)] * .35)), E['click1'], pan=.3)                    # clique 1
sfx.add(whoosh(.8, 300, 2400, .45), E['open'][0], pan=.35)                                                                 # abre a wallet
for j in range(10): sfx.add(plip(note(76 + [0, 2, 5, 7, 9, 12, 14, 17, 19, 21][j]), .3, .05) * .2, E['orbit'][0] + j * .11, pan=-.1 + .06 * j)
sfx.add(mix((0, tick(2400, .004) * 1.0), (.05, plip(note(81), .3, .06) * .8), (.12, plip(note(88), .3, .06) * .5)), E['badges'], pan=.4)                       # selos n/50
sfx.add(mix((0, bell(81, 1.3, .42)), (.08, bell(88, 1.2, .3))), E['tokB'] - .03, pan=.4)                                 # TOKEN B acende
for j in range(9): sfx.add(plip(note(72 + [0, 2, 4, 7, 9, 12, 14, 16, 19][j]), .3, .05) * .4, E['nine'] + j * .045, pan=-.1 + .05 * j)   # nove
sfx.add(mix((0, key(1.3, 1900)), (0, thock() * .45), (0, plip(1568, .06, .05)[:int(.06 * SR)] * .6)), E['click2'], pan=.35)                    # clique 2
sfx.add(whoosh(.9, 2400, 400, .45), E['open2'][0], pan=.3)                                                                 # mapa de convicção
gw = np.zeros(int(1.6 * SR))
for j in range(9):
    p = plip(note(76 + [0, 3, 5, 7, 10, 12, 15, 17, 19][j]), .45, .07) * .2; i0 = int(j * .11 * SR); gw[i0:i0 + len(p)] += p
sfx.add(gw, E['wave'][0], pan=.35)                                                                                          # linhas douradas
for k, ts in enumerate((E['early'], E['liq'], E['cabal'])):                                                                 # três checagens
    sfx.add(mix((0, tick(2200, .005) * .6), (.03, plip(note(84 + [0, 4, 7][k]), .35, .06) * .45)) * (2.0 if k == 0 else 1), ts + .05, pan=.45)
sfx.add(mix((0, hit(120, .12, .5, .7)), (.06, bell(88, 1.4, .3)), (.12, bell(93, 1.2, .2))), E['good'] - .02, pan=.4)     # BULLISH
sfx.add(mix((0, key(1.1, 1800)), (0, thock() * .75)), E['tapT'], pan=.3)                                                    # TRADE
sfx.add(whoosh(.35, 800, 3000, .35), E['menu'][0], pan=.2)                                                                  # menu abre
sfx.add(tick(2600, .004) * .3, E['hover'], pan=.2)
sfx.add(mix((0, key(.8, 1800)), (0, thock() * .7)), E['tapA'], pan=.25)                                                   # Altcoinist
sfx.add(whoosh(1.0, 200, 1800, 1.15), E['trans'][0], pan=.3)                                                                 # celular sobe
sfx.add(mix((0, plip(1318.5, .2, .05) * .5), (.07, plip(1760, .25, .06) * .4)), E['msg1'], pan=.3)                       # /start
for j in range(3): sfx.add(tick(2000 + 300 * j, .004) * .18, E['typing'][0] + .15 * j, pan=.3)                           # digitando…
sfx.add(mix((0, plip(1046.5, .25, .05) * .45), (.06, plip(1568, .3, .06) * .35)), E['card'], pan=.3)                      # cartão do token
sfx.add(mix((0, thock() * .9), (0, key(.7, 1700))), E['tap4'], pan=.3)                                                    # Buy $50
sfx.add(buzz(.35), E['buying'] + .05, pan=.2)
t = E['buying'] + .2; k = 0
while t < E['bought'] - .05:
    sfx.add(tick(2600 + 80 * k, .003) * .12, t, pan=.4); t += .1; k += 1
sfx.add(mix((0, bell(84, 1.6, .55)), (.07, bell(88, 1.5, .42)), (.14, bell(91, 1.4, .34)), (.14, glass(1396.9, 1.4, .5) * .12)) * .7, E['bought'], pan=.25)   # confirmado
sfx.add(mix((0, whoosh(.9, 1800, 200, 1.4)), (0, tick(1800, .006) * .5)), E['out'][0])
sfx.add(mix((0, whoosh(.6, 300, 1500, 1.2)), (.25, glass(1174.66, 1.2, .6) * .25)), E['mandy'][0] - .1, pan=-.4)
sfx.add(mix((0, bell(84, 2.4, .55)), (0, glass(1046.5, 1.6, .5) * .18)), E['logos'][0] + .05, pan=.1)                  # NEXORA × Altcoinist
music.add(bell(79, 2.0, .22), E['tag'] + .05, pan=-.1)
for j in range(4): sfx.add(plip(note(84 + [0, 2, 4, 7][j]), .3, .05) * .95, E['tag'] + .4 + j * .12, pan=.1 + .05 * j)   # caminho

on = [tuple(v) for v in E['lines'].values()]
r = master(D, music, sfx, onscreen=on, mus_db=float(os.environ.get('MUSDB', -53.5)), sfx_db=float(os.environ.get('SFXDB', -15)), target=-15.0)
print('voz − música por fala (dB):', r)
