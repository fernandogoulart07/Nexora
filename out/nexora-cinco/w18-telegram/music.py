"""NEXORA · Telegram (15,5 s) · trilha original + voz da Mandy no fim + efeitos do site → audio/mix.wav.

120 BPM, Dó maior (F · Am · G · C), aberta e para cima, riff e tema novos (a mesma família dos outros curtos).
  0–1       intro: pad filtrado e arpejo de Fá subindo até o corte do logo
  1–6       o site, entrar no grupo e as novidades: bumbo 4/4, chimbal, baixo pulsando e riff de pluck; sino a cada novidade
  6–7,75    o chat enchendo: rufo acelerando e baixo subindo
  7,75–8    silêncio (só o swoosh do site)
  8–12,25   queda: acordes largos com pump, palmas no 2 e no 4 e o tema do lead (a comunidade e os atalhos)
  12,5–15,5 assinatura: Fá com 7ª maior e 9ª, sinos no JOIN. ASK. STAY TUNED.; a Mandy fala por cima ("Join us on
            Telegram. See you there.") e a música abaixa como no site (0,55 → 0,2)
Efeitos: só os do site, no volume relativo real (tl.json → sfx)."""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *

M = Track(D, seed=1818); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
BUILD, GAP, DROP, END = 6.0, E['zoom3'][0], E['comm'][0], E['end'][0]     # 6 · 7,75 · 8 · 12,5
WHIP2 = E['whip2'][0]                                                     # 12,25

FF = (41, [57, 60, 65, 69]); AM = (45, [57, 60, 64, 69]); GG = (43, [55, 59, 62, 67]); CC = (48, [55, 60, 64, 67])
PROG = [FF, AM, GG, CC]
FINAL = (41, [53, 57, 60, 64, 67, 72])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP: return PROG[int((t - DROP) / (2 * beat)) % 4]
    return PROG[int(t / bar) % 4]


def in_groove(t): return 1.0 - 1e-6 <= t < GAP - 1e-6
def in_drop(t): return DROP - 1e-6 <= t < WHIP2 - 1e-6
def riff_on(t): return 1.0 - 1e-6 <= t < GAP - beat - 1e-6


# ---------------------------------------------------------------- pads
spans = []; t0 = 0.0
while t0 < END:
    t1 = min(END, (np.floor(t0 / bar) + 1) * bar) if t0 < DROP else min(END, t0 + 2 * beat)
    if t0 < DROP and t1 > DROP: t1 = DROP
    spans.append((t0, t1, chord_at(t0 + .01)[1])); t0 = t1
spans.append((END, DUR, FINAL[1]))
M.pads(spans, [(0, 0), (.95, .35), (1.0, .4), (6.0, .5), (7.7, 1), (7.75, 0), (8.0, .75), (12.2, .85), (12.5, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .55), (5.9, .6), (6.0, .7), (7.7, 1.1), (7.75, 0), (8.0, 0), (8.01, .35),
        (12.2, .4), (12.5, 1.3), (14.6, 1.1), (15.3, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: arpejo de Fá subindo até o corte do logo
for j, m in enumerate([65, 69, 72, 77, 81, 84, 89, 93]):
    M.place(M.pl, spluck(m, .5, 8, bright=.8 + .5 * j / 7), .22 + j * (.78 / 8), pan=(-.5 if j % 2 else .5) * (1 - j / 10), gain=.09 + .06 * j / 7)

# ---------------------------------------------------------------- bateria
for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t): M.kick(t, .42)
    if in_drop(t): M.kick(t, .52)
    if in_drop(t) and b % 2 == 1: M.place(M.music, clap(), t, pan=.05, gain=.3)
    if in_groove(t) and b % 4 == 3: M.place(M.music, clap(), t, pan=.05, gain=.18)
for t, g in ((E['phone'][0], .5), (E['join'], .4), (DROP, 1.0), (E['links'], .45), (END, .9)):
    M.boom(t, .34 * g)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t):
        if q % 4 == 2: M.place(M.music, chat(.15), t, pan=.25)
        elif q % 2 == 1 and t >= 4.5: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=-.2)
    if in_drop(t):
        if q % 4 == 2: M.place(M.music, ohat(), t, pan=.2, gain=.1)
        else: M.place(M.music, chat(.08 * (1 if q % 2 == 0 else .6), .04, .009, 7500), t, pan=-.25 if q % 2 else .1)
q0, q1 = int(BUILD / s16), int(GAP / s16)                          # rufo acelerando enquanto o chat enche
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

# ---------------------------------------------------------------- riff de pluck (o site, entrar e as novidades)
RIFF = [0, None, 2, 1, None, 3, None, 1, 0, None, 2, None, 3, None, 1, None]
for q in range(int(1.0 / s16), int(GAP / s16)):
    t = q * s16
    if not riff_on(t): continue
    step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    M.place(M.pl, spluck(m, .42, 9, bright=.55 + .7 * min(1, (t - 1.0) / 2.0)), t, pan=-.35 if step % 3 else .35,
            gain=.12 * (1.15 if step in (0, 8) else .92))
for j, t in enumerate(E['adm']):                                    # um sino a cada novidade da NEXORA
    M.place(M.pl, bell([81, 84, 89][j], 1.0, 1.3), t, pan=-.3 + .3 * j, gain=.08)

# ---------------------------------------------------------------- queda: acordes largos com pump + tema
for k in range(5):
    t = DROP + k * 2 * beat; root, ms = PROG[k % 4]
    for sl, off in enumerate([0, .25, .625, .875]):
        if t + off >= WHIP2 - beat: break
        M.place(M.wide, lp(supersaw([m + 12 for m in ms[1:]] + [ms[0]], .22 if sl % 2 else .3, .004, .1), 7500), t + off, gain=.085)
THEME = [(0, 72, .25), (.25, 77, .25), (.5, 81, .5),                       # F
         (1.0, 79, .25), (1.25, 76, .25), (1.5, 72, .5),                   # Am
         (2.0, 74, .25), (2.25, 79, .25), (2.5, 83, .375), (2.875, 81, .125),   # G
         (3.0, 79, .375), (3.375, 76, .125), (3.5, 84, .5)]                # C
prev = None
for o, m, d in THEME:
    t = DROP + o
    M.place(M.music, lead(m, d * .95 + .06, prev), t, gain=.085)
    M.place(M.music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, gain=.025)
    prev = m
M.place(M.pl, bell(93, 1.6, 1.2), E['reply'], gain=.045)
M.place(M.pl, bell(96, 1.6, 1.2), E['links'], gain=.05)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 84), (E['words'][1], 89), (E['words'][2], 93), (E['words'][2] + .25, 96)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.gap(WHIP2, END)
M.finish(ref=(8.05, 12.2))
