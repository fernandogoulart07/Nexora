"""Follow the Swap · trilha original (~88 BPM, sintetizador discreto, textura de sala), efeitos nos eventos e mixagem."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=8453)
import synth
music, sfx = Bus(), Bus()
BPM = 88; beat = 60 / BPM; bar = beat * 4; M0 = E['light']
# Fmaj9 · Am7 · Dm9 · B♭maj7(#11) — final em Fmaj9 aberto
CH = [[53, 57, 60, 64, 67], [52, 57, 60, 64, 67], [50, 57, 60, 64, 65], [46, 53, 57, 62, 64]]
ROOT = [41, 45, 38, 34]
FINAL = [41, 48, 55, 57, 64, 67, 72]
CL = bar * 2
chord_at = lambda t: int(max(0, t - M0) // CL) % 4

pad = np.zeros(synth.N); k = 0
while M0 + k * CL < E['lockup'][0] - .3:
    t0 = M0 + k * CL; s = saw_pad(CH[k % 4], min(CL + 1.6, synth.DUR - t0), 1.4 if k else 2.6, 1.6)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]; k += 1
t0 = E['lockup'][0] - .2; s = saw_pad(FINAL, synth.DUR - t0, 1.0, 0.01, det=.07, saw=.26, sine=.6)
s *= np.exp(-np.maximum(0, T(synth.DUR - t0) - 1.2) / 2.0); i = int(t0 * SR); pad[i:i + len(s)] += s[:synth.N - i]
pad = lp(pad, 950) * .6 + lp(pad, 2400) * .4
music.add(pad * curve([(0, 0), (.4, .5), (5.2, .62), (6.5, .8), (18.6, .8), (19.4, .5), (26.6, .55), (27.4, .85), (36.8, .8),
                       (44.6, .7), (45.4, .5), (51.6, .45), (52.2, 1.0), (synth.DUR, 1.0)]) * .055, 0)
# nota limpa no primeiro ponto de luz
s_t = T(5.0); tone = (np.sin(2 * np.pi * note(77) * s_t) + .25 * np.sin(2 * np.pi * note(89) * s_t)) * env(len(s_t), .006, 0) * np.exp(-s_t / 1.5)
music.add(tone * .18, E['light'])
# pulso grave por tempo (mesa de leitura); recua com a Mandy em quadro
bass = np.zeros(synth.N); nb = int((synth.DUR - M0) / beat) + 1
for b in range(nb):
    t0 = M0 + b * beat
    if t0 >= synth.DUR: break
    s = sub(note(ROOT[chord_at(t0)]), .45, .16) * (1.0 if b % 4 == 0 else .7)
    i = int(t0 * SR); bass[i:i + len(s)] += s[:synth.N - i]
music.add(lp(bass, 380) * curve([(0, 0), (4.8, 0), (6.2, .85), (18.4, .85), (19.2, .3), (26.8, .3), (27.6, .9), (44.4, .85),
                                 (45.3, .25), (51.0, .2), (52.0, 0), (synth.DUR, 0)]) * .12, 0)
# plucks em colcheias (rota e transferências)
ag = gfun([(0, 0), (11.2, 0), (12.4, .7), (18.6, .7), (19.3, 0), (27.4, 0), (28.2, .8), (36.6, .8), (37.4, .45), (44.4, .45), (45.2, 0), (99, 0)])
x = M0; kk = 0
while x < synth.DUR - .5:
    g = ag(x)
    if g > .01:
        c = CH[chord_at(x)]; seq = c + [c[1] + 12, c[2] + 12]
        m = seq[[0, 2, 4, 1, 3, 2, 5, 3][kk % 8] % len(seq)] + 12
        music.add(pluck(note(m), .6, 7.0) * .05 * g, x, pan=.35 if kk % 2 else -.35)
    kk += 1; x += beat / 2
# chimbal macio só nas transferências e no recibo
hg = gfun([(0, 0), (27.6, 0), (28.6, 1), (44.2, 1), (44.8, 0), (99, 0)])
for b in range(nb):
    t0 = M0 + b * beat + beat / 2; g = hg(t0)
    if g > .01: music.add(hp(hat(), 7500, 4) * .025 * g, t0, pan=.15)
# textura de sala: ar filtrado e brilho lento
air = bp(sy.rng.standard_normal(synth.N), 700, 5200) * (.6 + .4 * np.sin(2 * np.pi * synth.tt / 6.9))
music.add(air * curve([(0, .25), (5.2, .5), (18.6, .55), (27.2, .5), (44.6, .45), (52, .3), (synth.DUR, .2)]) * .007, 0)
shim = sum(np.sin(2 * np.pi * note(m) * synth.tt + ph) * (.5 + .5 * np.sin(2 * np.pi * synth.tt / (5 + ph))) for m, ph in ((84, 0), (91, 1.2)))
music.add(shim * curve([(0, 0), (12, 0), (14, .6), (18.6, .6), (19.4, 0), (36.8, 0), (38, .5), (44.4, .5), (45, 0), (synth.DUR, 0)]) * .005, 0)

# ---------------------------------------------------------------- efeitos
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'tap': sfx.add(click(1, 2600), t, pan=.2, gain=.06)
    elif k == 'select': sfx.add(plip(note(84)), t, pan=.15, gain=.025)
    elif k == 'route':
        for j in range(6): sfx.add(tick(1500 + 120 * j), t + j * .16, pan=-.5 + j * .2, gain=.03)
    elif k == 'panel': sfx.add(chime([(81, .6), (88, .3)], 1.2), t, pan=.45, gain=.03)
    elif k == 'tag': sfx.add(tick(2200), t, pan=.5, gain=.035)
    elif k == 'sweepC': sfx.add(whoosh(1.2, 500, 2600, .018), t, pan=.2)
    elif k == 'sweepG': sfx.add(whoosh(1.2, 2200, 700, .016), t, pan=.4)
    elif k == 'weth':                        # tom mais baixo, cauda curta
        s_t = T(.5); s = (np.sin(2 * np.pi * note(57) * s_t) + .3 * np.sin(2 * np.pi * note(64) * s_t)) * np.exp(-s_t / .09) * env(len(s_t), .004, .02)
        sfx.add(s, t, pan=.5, gain=.06)
    elif k == 'virtual': sfx.add(glass(523.25, 2.4, .7), t, pan=-.5, gain=.03)   # vidro quente, volume controlado
    elif k == 'open': sfx.add(thock(), t, gain=.09)
for (t, d, f0, f1, g) in TL['whoosh']:
    sfx.add(whoosh(d, f0, f1, g), t)
verb(music, .18); verb(sfx, .2)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
