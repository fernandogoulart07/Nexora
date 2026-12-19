"""NEXORA CABALS (15,5 s) · trilha original + efeitos do site + voz da Mandy → audio/mix.wav.

120 BPM (batida 0,5 s), Lá menor harmônico (o Sol sustenido dá o clima de investigação): Am · F · Dm · E.
Lá é o centro dos efeitos do site (pulse e rise em 55 Hz) e o fim é um Lá menor com 9ª, que contém o Dó com sétima maior
do swell do site.
  0–1      intro: pad escuro e arpejo subindo (Lá menor harmônico) até o corte do logo
  1–6,5    casos, quadro e pistas: bumbo 4/4, aro no 2 e no 4, chimbal, baixo pulsando, riff de pluck (um acorde por compasso);
           impacto no quadro (3,5) e uma nota subindo a cada ✓ das pistas (5,0–6,25)
  6,5–7,75 SUSPECT: impacto, o bumbo sai, rufo de caixa acelerando, baixo subindo meio tom
  7,75–8   silêncio (só o swoosh do site)
  8–13     a Mandy fala: bumbo, chimbal e acordes largos com pump (um acorde por segundo), sem lead; a música abaixa com a
           fala como no site; acento grave e sino no carimbo TEST (10,5)
  13–15,5  assinatura: Lá menor com 9ª, sinos no CASES. CLUES. e no TEST VERSION, fade
Efeitos: só os do site, no volume relativo real (tl.json → sfx)."""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *

M = Track(D, seed=1503); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
BUILD, DROP, END, GAP = E['stamp'], E['mandy'][0], E['end'][0], E['zoom3'][0]     # 6,5 · 8,0 · 13,0 · 7,75

AM = (45, [57, 60, 64, 69]); FF = (41, [57, 60, 65, 69]); DM = (38, [57, 62, 65, 69]); EE = (40, [56, 59, 64, 68])
PROG = [AM, FF, DM, EE]
FINAL = (33, [45, 52, 57, 60, 64, 67, 71])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP: return PROG[int((t - DROP) / (2 * beat)) % 4]
    return PROG[int(t / bar) % 4]


def in_groove(t): return 1.0 - 1e-6 <= t < BUILD - 1e-6
def in_drop(t): return DROP - 1e-6 <= t < END - beat - 1e-6


# ---------------------------------------------------------------- pads
spans = []; t0 = 0.0
while t0 < END:
    t1 = min(END, (np.floor(t0 / bar) + 1) * bar) if t0 < DROP else min(END, t0 + 2 * beat)
    if t0 < DROP and t1 > DROP: t1 = DROP
    spans.append((t0, t1, chord_at(t0 + .01)[1])); t0 = t1
spans.append((END, DUR, FINAL[1]))
M.pads(spans, [(0, 0), (.95, .3), (1.0, .38), (6.5, .5), (7.7, 1), (7.75, 0), (8.0, .6), (12.9, .7), (13.0, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .55), (6.4, .6), (6.5, .85), (7.7, 1.1), (7.75, 0), (8.0, 0), (8.01, .5), (12.95, .55),
        (13.0, 1.3), (14.6, 1.1), (15.3, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: arpejo subindo em Lá menor harmônico
for j, m in enumerate([57, 60, 64, 68, 69, 72, 76]):
    M.place(M.pl, spluck(m, .5, 8, bright=.8 + .6 * j / 6), .25 + j * (.75 / 7), pan=-.5 + j / 6, gain=.1 + .06 * j / 6)

# ---------------------------------------------------------------- bateria
for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t): M.kick(t, .42)
    if in_drop(t): M.kick(t, .44)
    if in_groove(t) and b % 2 == 1 and t > 1.4: M.place(M.music, rim(), t, pan=-.15, gain=.16)
    if in_drop(t) and b % 2 == 1: M.place(M.music, clap(), t, pan=.05, gain=.16)
for t, g in ((BUILD, .4), (DROP, .9), (END, .85), (E['board'][0], .5), (E['test'], .35)):
    M.boom(t, .34 * g)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t):
        if q % 4 == 2: M.place(M.music, chat(.15), t, pan=.25)
        elif q % 2 == 1 and t > 3.5: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=-.2)
    if in_drop(t):
        if q % 4 == 2: M.place(M.music, ohat(), t, pan=.2, gain=.08)
        elif q % 2 == 0: M.place(M.music, chat(.07, .04, .009, 7500), t, pan=.1)
q0, q1 = int(BUILD / s16), int(GAP / s16)
for q in range(q0, q1):
    t = q * s16; f = (q - q0) / max(1, q1 - q0)
    if f < .4 and q % 2: continue
    M.place(M.music, snare(), t, pan=-.1, gain=.05 + .2 * f ** 1.6)
for j in range(4): M.place(M.music, snare(), END - beat + j * s16, pan=.15 - j * .1, gain=.08 + .04 * j)

# ---------------------------------------------------------------- baixo
for e8 in range(0, int(DUR / (beat / 2)) + 1):
    t = e8 * beat / 2
    if not (in_groove(t) or in_drop(t)): continue
    root = chord_at(t + .01)[0]
    if e8 % 2 == 1: M.place(M.music, sub(note(root), beat * .42, .1), t, gain=.23 if in_drop(t) else .19)
M.place(M.music, bass_slide(32, 33, GAP - BUILD), BUILD, gain=.1)            # Sol# subindo até o Lá do drop

# ---------------------------------------------------------------- riff de pluck (casos, quadro e pistas)
RIFF = [0, None, 1, 2, None, 1, 3, None, 0, None, 2, None, 3, 2, 1, None]
for q in range(int(1.0 / s16), int(BUILD / s16)):
    t = q * s16; step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    M.place(M.pl, spluck(m, .4, 10, bright=.55 + .7 * min(1, (t - 1.0) / 2.0)), t, pan=-.3 if step % 2 else .3,
            gain=.11 * (1.15 if step % 4 == 0 else .9))
for j, t in enumerate(E['checks']):                                        # Mi · Fá · Sol# · Lá · Si · Dó
    M.place(M.pl, bell([76, 77, 80, 81, 83, 84][j], 1.0, 1.3), t, pan=-.4 + .16 * j, gain=.1)

# ---------------------------------------------------------------- a Mandy fala: acordes largos com pump, sem lead
for k in range(int((END - DROP) / (2 * beat))):
    t = DROP + k * 2 * beat; root, ms = PROG[k % 4]
    for sl, off in enumerate([0, .375, .75]):
        if t + off >= END - beat: break
        M.place(M.wide, lp(supersaw([m + 12 for m in ms[1:]] + [ms[0]], .32 if sl < 2 else .2, .004, .1), 6000), t + off, gain=.075)
M.place(M.pl, bell(93, 2.0, 1.1), E['test'], gain=.05)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 76), (E['words'][1], 79), (E['test2'], 81), (E['test2'] + .25, 88)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.finish(ref=(1.05, 6.45))
