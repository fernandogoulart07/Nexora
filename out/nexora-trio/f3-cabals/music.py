"""Cabals · trilha original (84 BPM, Dó menor): seis notas curtas fixas para os seis IDs recorrentes (mesmo timbre e mesma nota
em A, B e C), som diferente para as entradas extras, baixo mais escuro, ticks que somem na sobreposição dos três lançamentos
com o acorde das seis notas sustentado, cauda que morre antes da volta da Mandy e última nota com a faixa dourada."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=9901)
import synth
music, sfx = Bus(), Bus()
BPM = 84; beat = 60 / BPM; bar = beat * 4
# nota de cada ID recorrente (a mesma nos três lançamentos): Dó menor pentatônico + 9ª, em ordem de chegada → figura sempre ascendente
IDN = {'W-01': 72, 'W-02': 75, 'W-03': 77, 'W-04': 79, 'W-05': 82, 'W-06': 86}
PAN = {k: -.45 + .18 * i for i, k in enumerate(IDN)}
CH = [[48, 55, 58, 62, 63], [44, 51, 55, 58, 60], [41, 48, 51, 55, 58], [43, 50, 53, 55, 58]]   # Cm9 · A♭maj7 · Fm9 · Gm7(sus)
ROOT = [36, 32, 29, 31]
CL = bar * 2; M0 = 0.0
chord_at = lambda t: int(max(0, t - M0) // CL) % 4
STK0, CHORD, MANDY6 = E['links'][0], E['gold'][0], 37.6


def idnote(m, d=1.1, soft=0):
    """toque curto de sino macio: fundamental + harmônicos suaves + um clique discreto no ataque"""
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t) + .28 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / .25) + .1 * np.sin(2 * np.pi * 3.01 * f * s_t) * np.exp(-s_t / .12)
    s *= np.exp(-s_t / (.38 if not soft else .32)) * env(len(s_t), .004, .05)
    c = hp(sy.rng.standard_normal(len(s_t)), 3500) * np.exp(-s_t / .003) * .12
    return s + c


def extra(d=.7):
    """entrada extra: sopro filtrado e tom grave abafado (outro timbre)"""
    s_t = T(d)
    br = bp(sy.rng.standard_normal(len(s_t)), 500, 1400) * np.exp(-s_t / .12) * env(len(s_t), .02, .05)
    tn = np.sin(2 * np.pi * note(55) * s_t) * np.exp(-s_t / .18) * env(len(s_t), .01, .05)
    return lp(br * .6 + tn * .5, 1800)


# pad escuro e discreto
pad = np.zeros(synth.N); k = 0
while k * CL < synth.DUR - .5:
    t0 = k * CL; s = saw_pad(CH[k % 4], min(CL + 2.0, synth.DUR - t0), 2.4 if k else 3.0, 2.2, det=.05, saw=.18, sine=.7)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]; k += 1
pad = lp(pad, 700) * .75 + lp(pad, 1700) * .25
music.add(pad * curve([(0, 0), (.6, .35), (5.6, .4), (6.4, .7), (13.4, .7), (14.0, .55), (33.2, .55), (34.0, .25), (37.0, .2),
                       (37.6, .22), (46.8, .22), (47.4, .55), (55.0, .5), (55.8, .25), (60.0, .2), (61.0, .05), (synth.DUR, 0)]) * .05, 0)

# baixo mais escuro: notas longas, ataque lento, só a fundamental grave
bass = np.zeros(synth.N); k = 0
while k * CL < synth.DUR - .5:
    t0 = k * CL; d = min(CL + .6, synth.DUR - t0); s_t = T(d); f = note(ROOT[k % 4])
    s = (np.sin(2 * np.pi * f * s_t) + .15 * np.sin(2 * np.pi * 2 * f * s_t)) * env(len(s_t), .9, .8)
    i = int(t0 * SR); bass[i:i + len(s)] += s[:synth.N - i]; k += 1
music.add(lp(bass, 220) * curve([(0, 0), (4.0, 0), (6.0, .7), (33.2, .8), (34.4, .45), (36.6, .25), (37.4, 0), (38.6, 0), (40.0, .12),
                                 (46.8, .12), (47.6, .7), (54.8, .65), (55.6, .15), (59.5, .1), (60.4, 0), (synth.DUR, 0)]) * .12, 0)

# ticks suaves de leitura (colcheias) no bloco de dados; somem na sobreposição dos três lançamentos e não voltam
tg = gfun([(0, 0), (13.4, 0), (14.2, .8), (33.0, .8), (STK0 - .05, 0), (99, 0)])
x = 0.0; j = 0
while x < synth.DUR:
    g = tg(x)
    if g > .01: sfx.add(tick(2400 if j % 2 else 3000, .003), x, pan=.35 if j % 2 else -.35, gain=.016 * g * (1 if j % 4 == 0 else .7))
    j += 1; x += beat / 2
# S7: pulso leve de volta (registros abertos)
x = E['ui7'][0]; j = 0
while x < E['m7out'][0]:
    sfx.add(tick(2600, .003), x, pan=.25 if j % 2 else -.25, gain=.009); j += 1; x += beat

# motivo na primeira cena: as seis notas, baixinho, no pulso dos pontos ("Watch their timing")
ordA = sorted(IDN, key=lambda k: TL['fx']['times'][k][0])
for j, idk in enumerate(ordA):
    music.add(idnote(IDN[idk], soft=1) * .07, E['watch'] + .35 + .11 * j, pan=PAN[idk])

# acorde das seis notas sustentado no empilhamento; cauda morre antes da Mandy (37.6)
s_t = T(MANDY6 - CHORD - .35); acc = np.zeros(len(s_t))
for idk, m in IDN.items():
    f = note(m)
    acc += (np.sin(2 * np.pi * f * s_t) + .2 * np.sin(2 * np.pi * 2 * f * s_t)) * (1 + .03 * np.sin(2 * np.pi * (4.3 + m * .01) * s_t))
acc *= env(len(s_t), .35, 0) * np.clip((len(s_t) / SR - s_t) / 1.6, 0, 1) ** 1.5
music.add(lp(acc, 3000) * .028, CHORD)

# última nota com a dissipação da faixa dourada (depois da última palavra)
s_t = T(synth.DUR - 60.3); f = note(60)
fin = (np.sin(2 * np.pi * f * s_t) + .3 * np.sin(2 * np.pi * 1.5 * f * s_t) * np.exp(-s_t / .8) + .18 * np.sin(2 * np.pi * 2 * f * s_t))
fin *= env(len(s_t), .02, 0) * np.exp(-s_t / 1.0)
music.add(fin * .17, 60.3)
music.add(idnote(IDN['W-01'], 1.6, soft=1) * .05, 60.3, pan=-.2)

# ---------------------------------------------------------------- efeitos
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'id': sfx.add(idnote(IDN[ev['id']], soft=ev.get('soft', 0)), t, pan=PAN[ev['id']], gain=.05 if not ev.get('soft') else .04)
    elif k == 'extra': sfx.add(extra(), t, pan=.3, gain=.08)
    elif k == 'label': sfx.add(plip(note(84), .3, .05), t, pan=-.5, gain=.015)
    elif k == 'sim': sfx.add(plip(note(91), .3, .04), t, pan=.5, gain=.012)
    elif k == 'tap': sfx.add(click(1, 2400), t, pan=.15, gain=.05)
    elif k == 'grid':
        for j in range(12): sfx.add(tick(2000 + 60 * j, .003), t + .07 * j, pan=-.5 + j * .09, gain=.014)
    elif k == 'tag': sfx.add(tick(2200), t, pan=.4, gain=.025)
    elif k == 'net': sfx.add(whoosh(.6, 900, 2600, .01), t, pan=.3)
    elif k == 'stack': sfx.add(whoosh(1.0, 1800, 600, .01), t)
    elif k == 'chord': pass                       # o acorde já está na trilha
    elif k == 'card': sfx.add(thock(), t, pan=.45, gain=.035)
    elif k == 'select': sfx.add(chime([(79, .4), (86, .2)], 1.2), t, pan=.45, gain=.022)
    elif k == 'rows':
        for j in range(3): sfx.add(tick(2100, .005), t + .3 * j, pan=.35, gain=.025)
    elif k == 'trails':                           # a nota de W-04 nos três lançamentos
        for j in range(3): sfx.add(idnote(IDN['W-04'], soft=1), t + .35 * j + .55, pan=.2, gain=.05)
    elif k == 'lockup': pass
for (t, d, f0, f1, g) in TL['whoosh']:
    sfx.add(whoosh(d, f0, f1, g), t)
verb(music, .22); verb(sfx, .2)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
