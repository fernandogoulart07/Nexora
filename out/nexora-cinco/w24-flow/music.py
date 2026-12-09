"""Ask · Check · Trade · 24 s · trilha original (92 BPM, Dó menor → Mi bemol maior), sem fala.
Ato 1 (terminal): pad cobalto e teclado macio. Ato 2 (página do token): o pulso entra, bumbo discreto, uma onda
de doze notas para as carteiras. Ato 3 (BasedBot): chimbal, sons de mensagem, toque no botão, uma subida curta
enquanto compra e um acorde maior na confirmação. Fim: acorde longo e um sino na marca."""
import json, os, sys, wave
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
init(DUR, seed=2407)
music, sfx = Bus(), Bus()
BPM = 92; beat = 60 / BPM; s16 = beat / 4


def pad(ms, t0, t1, g=1.0, cut=1200):
    p = saw_pad(ms, t1 - t0 + 1.2, a=.8, r=1.1, det=.09, saw=.24, sine=.55)
    music.add(lp(p, cut, 2) * g, t0)


def key(g=1.0, f=2600):
    """tecla macia (mecânica abafada)"""
    s_t = T(.06)
    c = bp(sy.rng.standard_normal(len(s_t)), f * .6, f * 1.5) * np.exp(-s_t / .005) * .6
    c += np.sin(2 * np.pi * (210 + 40 * sy.rng.random()) * s_t) * np.exp(-s_t / .012) * .5
    return c * g


def bell(m, d=1.4, g=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .9), (2, .3, .5), (3.01, .14, .3), (4.2, .06, .15)):
        s += np.sin(2 * np.pi * f * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .003, .1) * g


def pop(f0, f1, d=.12, g=1.0):
    """bolha de mensagem: tom curto que desliza"""
    s_t = T(d); fr = np.geomspace(f0, f1, len(s_t)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * np.exp(-s_t / (d / 4)) * env(len(s_t), .002, .02) * g


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); out = np.zeros(n)
    for o, p in parts: i = int(o * SR); out[i:i + len(p)] += p
    return out


# ---------------------------------------------------------------- harmonia
# Cm9 · Abmaj7 · Fm9 · Bbsus · Gm7 · Ebmaj9 (confirmação e marca)
CH = [(0.0, 6.5, [48, 55, 58, 62], .6, 900, 36),
      (6.45, 9.6, [44, 51, 55, 60], .7, 1200, 32),
      (9.55, 12.45, [41, 48, 51, 56, 60], .7, 1200, 29),
      (12.4, 15.4, [46, 53, 58, 63], .72, 1300, 34),
      (15.35, 18.05, [43, 50, 53, 58, 62], .72, 1300, 31),
      (18.0, 20.3, [51, 58, 62, 65, 70], .8, 1600, 39),
      (20.25, DUR, [39, 51, 58, 62, 67], .85, 1300, 27)]
for t0, t1, ms, g, cut, root in CH:
    pad(ms, t0, t1, g, cut)
    music.add(sub(note(root), d=min(3.0, t1 - t0 + .4), dec=(t1 - t0) * .45) * .85, t0 + (.5 if t0 == 0 else 0))

# pulso em semicolcheias: do envio da pergunta até o fim do ato 3
ARPS = {0: [60, 63, 67, 70, 72, 70, 67, 63], 1: [56, 60, 63, 67, 68, 67, 63, 60], 2: [53, 56, 60, 63, 65, 63, 60, 56],
        3: [58, 60, 65, 70, 72, 70, 65, 60], 4: [55, 58, 62, 65, 67, 65, 62, 58], 5: [58, 62, 65, 67, 70, 67, 65, 62]}
t = E['send']; i = 0
while t < E['out'][0] + .3:
    sec = 0 if t < 6.45 else 1 if t < 9.55 else 2 if t < 12.4 else 3 if t < 15.35 else 4 if t < 18.0 else 5
    m = ARPS[sec][i % 8]
    g = (.09 + .05 * (i % 4 == 0)) * min(1, .3 + (t - E['send']) / 2.5)
    g *= 1 - .55 * (1 - min(1, abs(t - E['trans1'][0]) / .6)) - .55 * (1 - min(1, abs(t - E['trans2'][0]) / .6))
    g *= 1 - .5 * np.clip((t - E['out'][0]) / .3, 0, 1)
    music.add(lp(pluck(note(m + 12), d=.25, dec=14, h2=.25), 3500) * max(g, 0), t, pan=-.3 if i % 2 else .3)
    t += s16; i += 1

# bumbo discreto no ato 2 e 3 (some enquanto compra e volta na confirmação); chimbal no ato 3
t = E['page'][0]; i = 0
while t < E['out'][0]:
    buying = E['buying'] - .05 < t < E['bought'] - .02
    if not buying: music.add(kick(.3, .1, 46, 66) * (.55 if i % 4 == 0 else .38), t)
    if t > E['phone'][0] and not buying: music.add(hat() * .22, t + beat / 2, pan=.25)
    t += beat; i += 1
verb(music, .3, 2.6)

# ---------------------------------------------------------------- efeitos
room = lp(sy.rng.standard_normal(sy.N), 300) * .04 * np.clip(np.minimum(sy.tt / .6, (DUR - .2 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
sfx.add(whoosh(1.1, 120, 900, .35), 0.0)                                       # o terminal acende
# ato 1 · pergunta e resposta
for k, ts in enumerate(E['keys']):
    ch = TL['q'][k]
    sfx.add(key(.32 if ch != ' ' else .45, 2300 + 600 * sy.rng.random()), ts, pan=-.15 + .3 * sy.rng.random())
sfx.add(key(.6, 1700) + plip(1568, .06, .05)[:int(.06 * SR)] * .3, E['send'])  # enviar
sfx.add(whoosh(.5, 600, 3000, .3), E['send'] + .02, pan=-.4)
sfx.add(mix((0, bell(84, 1.2, .5)), (.07, bell(91, 1.2, .35))), E['ans'])     # a resposta chega
for k, ts in enumerate(E['rows']): sfx.add(tick(2400 - 200 * k, .004) * .35, ts, pan=.5)
sfx.add(tick(1900, .005) * .4, E['chips'], pan=-.3)
sfx.add(thock() * 1.05, E['tap1'], pan=-.4)                                     # OPEN TOKEN A
# ato 2 · página do token
sfx.add(whoosh(.85, 2400, 300, .5), E['trans1'][0])                           # o anel se fecha no token
sfx.add(bell(79, 1.5, .45), E['trans1'][1] - .05, pan=.2)
wv = np.zeros(int(1.6 * SR))                                                   # doze carteiras: uma onda só
w = whoosh(1.2, 300, 2600, .35); wv[:len(w)] += w
PENT = [0, 3, 5, 7, 10]
for k in range(len(E['wave'])):
    p = plip(note(75 + 12 * (k // 5) + PENT[k % 5]), .5, .08) * .14; i0 = int((E['wave'][k] - E['wave'][0]) * SR); wv[i0:i0 + len(p)] += p
sfx.add(wv, E['wave'][0] - .05, pan=.3)
for k, ts in enumerate(E['stats']): sfx.add(tick(2600 - 150 * k, .004) * .3, ts, pan=-.5)
sfx.add(mix((0, bell(82, 1.0, .25)), (.09, bell(86, 1.0, .2)), (.18, bell(89, 1.0, .18))), E['tops'], pan=.35)
sfx.add(thock() * 1.05, E['tap2'], pan=-.45)                                    # TRADE
sfx.add(mix((0, pop(700, 1100, .1, .6)), (0, whoosh(.3, 800, 2400, .25))), E['menu'][0], pan=-.2)
sfx.add(tick(2200, .004) * .3, E['hover3'], pan=-.1)
sfx.add(thock() * 1.05, E['tap3'], pan=-.1)                                     # Trade on BasedBot
# ato 3 · BasedBot
sfx.add(whoosh(1.0, 2600, 260, .5), E['trans2'][0])
sfx.add(mix((0, sub(note(43), d=.5, dec=.16) * .6), (0, thock() * .35)), E['phone'][1] - .1, pan=.3)  # o celular pousa
sfx.add(pop(900, 1500, .11, .65), E['msg1'], pan=.35)                           # mensagem enviada
for k in range(3): sfx.add(tick(1500, .006) * .12, E['typing'][0] + .12 + k * .22, pan=.3)
sfx.add(mix((0, pop(1200, 760, .1, .65)), (.08, pop(1500, 1000, .1, .5))), E['card'], pan=.3)  # o bot responde
sfx.add(mix(*[(k * .05, tick(2000 + 180 * k, .004) * .32) for k in range(3)]), E['kb'], pan=.3)
sfx.add(mix((0, thock() * .8), (0, key(.5, 2000))), E['tap4'], pan=.3)          # Buy $50
riser = np.zeros(int((E['bought'] - E['buying']) * SR)); r_t = np.arange(len(riser)) / SR
for k, tk in enumerate(np.arange(0, E['bought'] - E['buying'] - .05, s16)):     # ticks do "comprando…" que aceleram de leve
    p = tick(1700 + 600 * tk / 1.3, .004) * (.12 + .14 * tk / 1.3); i0 = int(tk * SR); riser[i0:i0 + len(p)] += p[:len(riser) - i0]
riser += bp(sy.rng.standard_normal(len(riser)), 1200, 4200) * .05 * (r_t / r_t[-1]) ** 2
sfx.add(riser, E['buying'], pan=.3)
sfx.add(mix((0, chime([(75, .5), (79, .4), (82, .35), (87, .3)], 2.2, .004)), (0, bell(87, 1.6, .35)),
            (.12, bell(94, 1.4, .22))), E['bought'], pan=.25)                    # compra confirmada
sfx.add(bell(91, 1.2, .3), E['done3'], pan=-.5)                                # terceiro passo marcado
# fim · marca
sfx.add(whoosh(.9, 1800, 200, .35), E['out'][0])
music.add(bell(87, 2.4, .32), E['logos'][0] + .05, pan=.1)
music.add(bell(82, 2.0, .2), E['tag'] + .05, pan=-.1)

os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
with wave.open(os.path.join(D, 'audio', 'vo_track.wav'), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.zeros(sy.N, '<i2').tobytes())
master(D, music, sfx, onscreen=(), mus_db=-19, sfx_db=float(os.environ.get("SFXDB", 10)), target=-15.0)
