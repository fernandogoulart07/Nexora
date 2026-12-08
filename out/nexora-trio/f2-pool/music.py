"""Inside the Pool · trilha original (102 BPM): toques secos curtos, graves suaves, ticks na janela de 24 h cortados no ponto
de observação, nota longa sob a liquidez, pulsação que volta devagar no lado a lado, som de superfície na fonte e nota final simples."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=4663)
import synth
music, sfx = Bus(), Bus()
BPM = 102; beat = 60 / BPM; bar = beat * 4; M0 = E['handLight'][0]
# Dm9 · B♭maj7 · Fmaj7/A · C6sus — o acorde muda a cada 2 compassos
CH = [[50, 57, 60, 64, 65], [46, 53, 57, 62, 65], [45, 53, 57, 60, 64], [48, 55, 60, 62, 67]]
ROOT = [38, 34, 33, 36]
CL = bar * 2
chord_at = lambda t: int(max(0, t - M0) // CL) % 4
STOP, LIQ, Q0, Q1 = E['stop'], E['liq'], TL['scenes'][6]['vo'][0], TL['scenes'][6]['vo'][1]
END = E['lockup'][0]

# pad discreto (só cama); some quase por completo na pergunta final
pad = np.zeros(synth.N); k = 0
while M0 + k * CL < Q0 - .5:
    t0 = M0 + k * CL; s = saw_pad(CH[k % 4], min(CL + 1.8, synth.DUR - t0), 1.6 if k else 2.4, 1.8, det=.05, saw=.22, sine=.62)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]; k += 1
pad = lp(pad, 900) * .7 + lp(pad, 2200) * .3
music.add(pad * curve([(0, 0), (.4, .35), (5.0, .45), (6.0, .7), (18.3, .7), (19.2, .45), (26.4, .5), (27.4, .75), (42.4, .7),
                       (43.1, .12), (45.8, .12), (46.6, .3), (END - .4, .25), (END + .4, 0), (synth.DUR, 0)]) * .05, 0)

# nota limpa no ponto de luz da mão
s_t = T(4.0); tone = (np.sin(2 * np.pi * note(74) * s_t) + .2 * np.sin(2 * np.pi * note(86) * s_t)) * env(len(s_t), .006, 0) * np.exp(-s_t / 1.3)
music.add(tone * .16, E['handLight'][0])

# graves suaves por tempo: entram com o cartão, recuam na régua, voltam devagar no lado a lado
bass = np.zeros(synth.N); nb = int((synth.DUR - M0) / beat) + 1
for b in range(nb):
    t0 = M0 + b * beat
    if t0 >= synth.DUR: break
    s = sub(note(ROOT[chord_at(t0)]), .40, .14) * (1.0 if b % 2 == 0 else .62)
    i = int(t0 * SR); bass[i:i + len(s)] += s[:synth.N - i]
pb0, pb1 = E['pulseBack']
music.add(lp(bass, 340) * curve([(0, 0), (5.4, 0), (6.4, .8), (18.6, .75), (STOP, .15), (26.8, .1), (pb0, .12), (pb1, .85),
                                 (42.3, .8), (43.0, 0), (synth.DUR, 0)]) * .12, 0)

# toques secos curtos (sequência de 8 colcheias, curta e repetida)
seqg = gfun([(0, 0), (5.6, 0), (6.4, .8), (11.6, .8), (12.4, .55), (STOP - .05, .55), (STOP, 0), (pb0, 0), (pb1, .7),
             (42.2, .7), (42.8, 0), (99, 0)])
x = M0; kk = 0
while x < synth.DUR - .5:
    g = seqg(x)
    if g > .01 and kk % 8 in (0, 3, 4, 6):
        c = CH[chord_at(x)]; m = [c[2], c[4], c[3], c[1] + 12][(kk // 2) % 4] + 12
        music.add(pluck(note(m), .22, 16.0, h2=.05) * .055 * g, x, pan=.3 if kk % 2 else -.3)
    kk += 1; x += beat / 2

# janela de volume: conjunto limitado de ticks em semicolcheias, mais densos no centro; corte seco em "same pool"
p0 = E['pulses'][0]; x = p0; j = 0
while x < STOP - .02:
    ph = (x - p0) / (STOP - p0)
    dens = .35 + .65 * np.sin(np.pi * min(1, ph * 1.15)) ** 2
    if sy.rng.random() < dens and j % 2 == 0 or j % 4 == 0:
        sfx.add(tick(2600 + 500 * sy.rng.random(), .003), x, pan=-.6 + 1.2 * sy.rng.random(), gain=.022 * (.6 + .4 * dens))
    j += 1; x += beat / 4
# 'stop': o último tick fica e a sala respira
sfx.add(tick(1900, .006), STOP, pan=0, gain=.04)

# nota longa sob a liquidez (seno quente + quinta suave, ~6 s)
s_t = T(6.5); f = note(50)
lnote = (np.sin(2 * np.pi * f * s_t) + .35 * np.sin(2 * np.pi * f * 1.5 * s_t) + .18 * np.sin(2 * np.pi * f * 2 * s_t + .4))
lnote *= env(len(s_t), .35, 2.2) * (1 + .04 * np.sin(2 * np.pi * 4.6 * s_t))
music.add(lp(lnote, 1400) * .075, LIQ - .1, pan=.1)

# textura de sala (ar filtrado lento)
air = bp(sy.rng.standard_normal(synth.N), 600, 4800) * (.6 + .4 * np.sin(2 * np.pi * synth.tt / 7.3))
music.add(air * curve([(0, .3), (5.2, .45), (18.3, .5), (26.8, .45), (42.6, .4), (43.2, .1), (45.8, .1), (46.6, .25),
                       (synth.DUR, .15)]) * .007, 0)

# nota final simples (depois da última palavra)
s_t = T(synth.DUR - END + .1); f = note(62)
fin = (np.sin(2 * np.pi * f * s_t) + .22 * np.sin(2 * np.pi * 2 * f * s_t) + .08 * np.sin(2 * np.pi * 3 * f * s_t))
fin *= env(len(s_t), .01, 0) * np.exp(-s_t / 1.1)
music.add(fin * .15, END)

# ---------------------------------------------------------------- efeitos
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'fields': sfx.add(whoosh(1.0, 900, 2400, .012), t, pan=-.2)
    elif k == 'light': sfx.add(plip(note(86), .3, .05), t, pan=.3, gain=.02)
    elif k == 'tap': sfx.add(click(1, 2500), t, pan=.25, gain=.06)
    elif k == 'tag': sfx.add(tick(2300), t, pan=.4, gain=.03)
    elif k == 'settle': sfx.add(plip(note(81), .4, .08), t, pan=.2, gain=.022)
    elif k == 'stop': pass                       # o corte dos ticks já marca o ponto
    elif k == 'liq': sfx.add(chime([(74, .5), (81, .25)], 1.6), t, pan=.35, gain=.02)
    elif k == 'cards': sfx.add(thock(), t, pan=-.1, gain=.045)
    elif k == 'surface':                         # superfície discreta: batida abafada + escovado curto
        s_t = T(.35); n = sy.rng.standard_normal(len(s_t))
        brush = bp(n, 900, 3200) * np.exp(-s_t / .05) * env(len(s_t), .004, .02)
        knock = np.sin(2 * np.pi * 180 * s_t) * np.exp(-s_t / .035)
        sfx.add(lp(knock * .8 + brush * .5, 3800), t, pan=.15, gain=.07)
    elif k == 'row': sfx.add(tick(2000, .005), t, pan=.3, gain=.03)
    elif k == 'lockup': pass                     # a nota final já está na trilha
for (t, d, f0, f1, g) in TL['whoosh']:
    sfx.add(whoosh(d, f0, f1, g), t)
verb(music, .2); verb(sfx, .18)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
