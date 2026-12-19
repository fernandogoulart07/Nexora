"""NEXORA · Top Tokens (14,5 s) · trilha original + efeitos do site → audio/mix.wav. Sem voz.

120 BPM, Lá menor → Dó maior no fim (a mesma família do w14, de que o dono gostou), riff e tema novos.
  0–1      intro: pad filtrado e arpejo descendo e subindo até o corte do logo
  1–6,5    mapa, radar e galáxia: bumbo 4/4, palma no 4, chimbal, baixo pulsando, riff de pluck em síncope (Am · F · C · G);
           impacto na galáxia (3,5) e uma nota subindo a cada linha da ficha (5,0–6,25)
  6,5–7,75 carteira #4: impacto, o bumbo sai, rufo acelerando, baixo subindo
  7,75–8   silêncio (só o swoosh do site)
  8–12     queda: cada token aberto tem o seu acorde (8 Am · 9 F · 10 C · 11 G), acordes largos com pump, tema do lead
           e um sino a cada token novo
  12–14,5  assinatura: Dó maior com 9ª, sinos no OPEN. CONNECT. FOLLOW. e fade
Efeitos: só os do site, no volume relativo real (tl.json → sfx)."""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *

M = Track(D, seed=1606); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
BUILD, DROP, END, GAP = E['card'], E['opens'][0], E['end'][0], E['zoom3'][0]     # 6,5 · 8,0 · 12,0 · 7,75

AM = (45, [57, 60, 64, 71]); FF = (41, [57, 60, 65, 67]); CC = (48, [55, 60, 64, 67]); GG = (43, [55, 59, 62, 69])
PROG = [AM, FF, CC, GG]
FINAL = (36, [48, 55, 60, 62, 64, 67, 71])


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
M.pads(spans, [(0, 0), (.95, .35), (1.0, .4), (6.5, .55), (7.7, 1), (7.75, 0), (8.0, .75), (11.9, .8), (12.0, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .55), (6.4, .6), (6.5, .8), (7.7, 1.1), (7.75, 0), (8.0, 0), (8.01, .35), (11.95, .4),
        (12.0, 1.3), (13.6, 1.1), (14.3, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: arpejo (desce e sobe) até o corte do logo
for j, m in enumerate([69, 64, 60, 64, 69, 72, 76, 81]):
    M.place(M.pl, spluck(m, .5, 8, bright=.8 + .5 * j / 7), .22 + j * (.78 / 8), pan=(-.5 if j % 2 else .5) * (1 - j / 10), gain=.09 + .06 * j / 7)

# ---------------------------------------------------------------- bateria
for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t): M.kick(t, .42)
    if in_drop(t): M.kick(t, .52)
    if in_drop(t) and b % 2 == 1: M.place(M.music, clap(), t, pan=.05, gain=.3)
    if in_groove(t) and b % 4 == 3: M.place(M.music, clap(), t, pan=.05, gain=.18)
for t, g in ((BUILD, .5), (DROP, 1.0), (END, .9), (E['gal'][0], .5), (E['net'], .5)):
    M.boom(t, .34 * g)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t):
        if q % 4 == 2: M.place(M.music, chat(.15), t, pan=.25)
        elif q % 2 == 1 and t > 3.5: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=-.2)
    if in_drop(t):
        if q % 4 == 2: M.place(M.music, ohat(), t, pan=.2, gain=.1)
        else: M.place(M.music, chat(.08 * (1 if q % 2 == 0 else .6), .04, .009, 7500), t, pan=-.25 if q % 2 else .1)
q0, q1 = int(BUILD / s16), int(GAP / s16)
for q in range(q0, q1):
    t = q * s16; f = (q - q0) / max(1, q1 - q0)
    if f < .4 and q % 2: continue
    M.place(M.music, snare(), t, pan=-.1, gain=.05 + .2 * f ** 1.6)
for j in range(4): M.place(M.music, snare(), END - beat + j * s16, pan=.15 - j * .1, gain=.12 + .05 * j)

# ---------------------------------------------------------------- baixo
for e8 in range(0, int(DUR / (beat / 2)) + 1):
    t = e8 * beat / 2
    if not (in_groove(t) or in_drop(t)): continue
    root = chord_at(t + .01)[0]
    if e8 % 2 == 1: M.place(M.music, sub(note(root), beat * .42, .1), t, gain=.25 if in_drop(t) else .19)
    elif in_drop(t) and e8 % 4 == 2: M.place(M.music, sub(note(root + 12), beat * .25, .05), t, gain=.12)
M.place(M.music, bass_slide(31, 33, GAP - BUILD), BUILD, gain=.1)

# ---------------------------------------------------------------- riff de pluck em síncope (mapa, radar e galáxia)
RIFF = [0, None, None, 2, None, None, 1, None, 3, None, 2, None, None, 1, 0, None]
for q in range(int(1.0 / s16), int(BUILD / s16)):
    t = q * s16; step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    M.place(M.pl, spluck(m, .42, 9, bright=.55 + .7 * min(1, (t - 1.0) / 2.0)), t, pan=-.35 if step % 3 else .35,
            gain=.12 * (1.15 if step in (0, 8) else .92))
for j, t in enumerate(E['checks']):
    M.place(M.pl, bell([76, 79, 81, 84, 86, 88][j], 1.0, 1.3), t, pan=-.4 + .16 * j, gain=.1)

# ---------------------------------------------------------------- queda: acordes largos com pump + tema
for k in range(4):
    t = DROP + k * 2 * beat; root, ms = PROG[k]
    for sl, off in enumerate([0, .25, .625, .875]):
        if t + off >= END - beat: break
        M.place(M.wide, lp(supersaw([m + 12 for m in ms[1:]] + [ms[0]], .22 if sl % 2 else .3, .004, .1), 7500), t + off, gain=.085)
THEME = [(0, 76, .25), (.25, 79, .25), (.5, 81, .5),            # Am
         (1.0, 84, .25), (1.25, 81, .25), (1.5, 79, .5),         # F
         (2.0, 76, .25), (2.25, 79, .25), (2.5, 84, .375), (2.875, 86, .125),   # C
         (3.0, 88, .375), (3.375, 86, .125), (3.5, 84, .5)]      # G
prev = None
for o, m, d in THEME:
    t = DROP + o
    M.place(M.music, lead(m, d * .95 + .06, prev), t, gain=.085)
    M.place(M.music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, gain=.025)
    prev = m
for t, m in ((E['opens'][1], 93), (E['opens'][2], 96), (E['net'], 100)):
    M.place(M.pl, bell(m, 1.6, 1.2), t, gain=.05)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 84), (E['words'][1], 88), (E['words'][2], 91), (E['words'][2] + .25, 96)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.finish(ref=(8.05, 11.45))
