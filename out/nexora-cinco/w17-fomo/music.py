"""NEXORA · Mandy on FOMO (15,5 s) · trilha original + voz da Mandy + efeitos do site → audio/mix.wav.

120 BPM, Dó maior (C · G · Am · F), clara e amigável, riff e tema novos (a mesma família dos outros curtos).
  0–1       intro: pad filtrado e arpejo de Dó subindo até o corte do logo
  1–3       o site: bumbo 4/4, chimbal, baixo pulsando e riff de pluck
  3–5,75    o cartão: a Mandy fala ("My signals go out on FOMO. Come in and follow me."); o riff sai e fica só o pulso
            (a música abaixa sozinha enquanto ela fala, como no site: 0,55 → 0,2)
  6–7,75    o celular: o riff volta, rufo acelerando no último compasso e baixo subindo
  7,75–8    silêncio (só o swoosh do site)
  8–12,75   queda: acordes largos com pump, palmas no 2 e no 4 e o tema do lead (comprar e a comunidade)
  13–15,5   assinatura: Dó com 7ª maior e 9ª, sinos no SIGNALS. BUY. FOLLOW. e fade
Efeitos: só os do site, no volume relativo real (tl.json → sfx)."""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *

M = Track(D, seed=1717); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
CARD, BUILD, GAP, DROP, END = E['card'][0], E['whip1'][1], E['zoom3'][0], E['detail'], E['end'][0]   # 3 · 6 · 7,75 · 8 · 13
WHIP2 = E['whip2'][0]                                                                                # 12,75

CC = (36, [55, 60, 64, 67]); GG = (43, [55, 59, 62, 67]); AM = (45, [57, 60, 64, 69]); FF = (41, [57, 60, 65, 69])
PROG = [CC, GG, AM, FF]
FINAL = (36, [48, 55, 59, 62, 64, 67, 72])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP: return PROG[int((t - DROP) / (2 * beat)) % 4]
    return PROG[int(t / bar) % 4]


def in_groove(t): return 1.0 - 1e-6 <= t < GAP - 1e-6
def in_drop(t): return DROP - 1e-6 <= t < WHIP2 - 1e-6
def riff_on(t): return (1.0 - 1e-6 <= t < CARD - 1e-6) or (BUILD - 1e-6 <= t < GAP - beat - 1e-6)


# ---------------------------------------------------------------- pads
spans = []; t0 = 0.0
while t0 < END:
    t1 = min(END, (np.floor(t0 / bar) + 1) * bar) if t0 < DROP else min(END, t0 + 2 * beat)
    if t0 < DROP and t1 > DROP: t1 = DROP
    spans.append((t0, t1, chord_at(t0 + .01)[1])); t0 = t1
spans.append((END, DUR, FINAL[1]))
M.pads(spans, [(0, 0), (.95, .35), (1.0, .4), (3.0, .45), (6.0, .5), (7.7, 1), (7.75, 0), (8.0, .75), (12.7, .85), (13.0, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .55), (3.0, .6), (5.9, .6), (6.0, .7), (7.7, 1.1), (7.75, 0), (8.0, 0), (8.01, .35),
        (12.7, .4), (13.0, 1.3), (14.6, 1.1), (15.3, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: arpejo de Dó subindo até o corte do logo
for j, m in enumerate([60, 64, 67, 72, 76, 79, 84, 88]):
    M.place(M.pl, spluck(m, .5, 8, bright=.8 + .5 * j / 7), .22 + j * (.78 / 8), pan=(-.5 if j % 2 else .5) * (1 - j / 10), gain=.09 + .06 * j / 7)

# ---------------------------------------------------------------- bateria
for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t): M.kick(t, .42 if not (CARD <= t < BUILD) else .36)
    if in_drop(t): M.kick(t, .52)
    if in_drop(t) and b % 2 == 1: M.place(M.music, clap(), t, pan=.05, gain=.3)
    if in_groove(t) and b % 4 == 3 and not (CARD <= t < BUILD): M.place(M.music, clap(), t, pan=.05, gain=.18)
for t, g in ((CARD, .45), (BUILD, .4), (DROP, 1.0), (E['bought'], .45), (END, .9)):
    M.boom(t, .34 * g)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t):
        if q % 4 == 2: M.place(M.music, chat(.15 if not (CARD <= t < BUILD) else .1), t, pan=.25)
        elif q % 2 == 1 and t >= BUILD: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=-.2)
    if in_drop(t):
        if q % 4 == 2: M.place(M.music, ohat(), t, pan=.2, gain=.1)
        else: M.place(M.music, chat(.08 * (1 if q % 2 == 0 else .6), .04, .009, 7500), t, pan=-.25 if q % 2 else .1)
q0, q1 = int(BUILD / s16), int(GAP / s16)                          # rufo acelerando no celular, até o silêncio
for q in range(q0, q1):
    t = q * s16; f = (q - q0) / max(1, q1 - q0)
    if f < .4 and q % 2: continue
    M.place(M.music, snare(), t, pan=-.1, gain=.05 + .2 * f ** 1.6)
for j in range(4): M.place(M.music, snare(), WHIP2 - beat + j * s16, pan=.15 - j * .1, gain=.12 + .05 * j)

# ---------------------------------------------------------------- baixo
for e8 in range(0, int(DUR / (beat / 2)) + 1):
    t = e8 * beat / 2
    if not (in_groove(t) or in_drop(t)): continue
    root = chord_at(t + .01)[0]
    if e8 % 2 == 1: M.place(M.music, sub(note(root), beat * .42, .1), t, gain=.25 if in_drop(t) else .19)
    elif in_drop(t) and e8 % 4 == 2: M.place(M.music, sub(note(root + 12), beat * .25, .05), t, gain=.12)
M.place(M.music, bass_slide(31, 36, GAP - BUILD), BUILD, gain=.1)

# ---------------------------------------------------------------- riff de pluck (o site e o celular)
RIFF = [0, None, 1, None, 2, None, 1, 3, None, 2, None, 1, 0, None, 2, None]
for q in range(int(1.0 / s16), int(GAP / s16)):
    t = q * s16
    if not riff_on(t): continue
    step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    M.place(M.pl, spluck(m, .42, 9, bright=.55 + .7 * min(1, abs(t - 1.0) / 2.0)), t, pan=-.35 if step % 3 else .35,
            gain=.12 * (1.15 if step in (0, 8) else .92))
for j, t in enumerate(E['sigs']):                                   # um sino a cada sinal da Mandy
    M.place(M.pl, bell([79, 84, 88][j], 1.0, 1.3), t, pan=-.3 + .3 * j, gain=.08)

# ---------------------------------------------------------------- queda: acordes largos com pump + tema
for k in range(5):
    t = DROP + k * 2 * beat; root, ms = PROG[k % 4]
    for sl, off in enumerate([0, .25, .625, .875]):
        if t + off >= WHIP2 - beat: break
        M.place(M.wide, lp(supersaw([m + 12 for m in ms[1:]] + [ms[0]], .22 if sl % 2 else .3, .004, .1), 7500), t + off, gain=.085)
THEME = [(0, 76, .25), (.25, 79, .25), (.5, 84, .5),                       # C
         (1.0, 83, .25), (1.25, 79, .25), (1.5, 74, .5),                   # G
         (2.0, 76, .25), (2.25, 81, .25), (2.5, 84, .375), (2.875, 83, .125),   # Am
         (3.0, 81, .375), (3.375, 79, .125), (3.5, 77, .5),                # F
         (4.0, 76, .25), (4.25, 79, .25)]                                  # C
prev = None
for o, m, d in THEME:
    t = DROP + o
    M.place(M.music, lead(m, d * .95 + .06, prev), t, gain=.085)
    M.place(M.music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, gain=.025)
    prev = m
M.place(M.pl, bell(96, 1.6, 1.2), E['bought'], gain=.05)
M.place(M.pl, bell(91, 1.6, 1.2), E['pin'], gain=.045)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 84), (E['words'][1], 88), (E['words'][2], 91), (E['words'][2] + .25, 96)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.gap(WHIP2, END)
M.finish(ref=(8.05, 12.45))
