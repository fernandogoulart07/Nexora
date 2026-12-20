"""NEXORA · Roadmap · trilha original + efeitos do site (+ fala, se houver) → audio/mix.wav.

120 BPM, Fá lídio (Fmaj7 · G/F · Em · Am7) → Fá maior com 7ª e 11ª aumentada no fim: claro e curioso, de visita guiada.
Tonalidade, riff e tema novos (os outros curtas são em Lá menor, Dó maior e Ré menor). A forma segue os tempos de tl.json:
  0–1        intro: pad filtrado e arpejo subindo até o corte do logo
  1–build    groove: bumbo 4/4, palma no 4, chimbal, baixo pulsando, riff de pluck em síncope; impacto na entrada do ato 2;
             um sino subindo a cada linha (E.checks)
  build–gap  o bumbo sai, rufo acelerando, baixo subindo
  gap–drop   silêncio seco (só o swoosh do site): o vácuo faz a queda bater
  drop–end   queda: um acorde por segundo (um por coisa nova), acordes largos com pump, tema do lead e um sino por item
  end–fim    assinatura: acorde final com 9ª, um sino em cada palavra e fade
Com fala, a música abaixa sozinha como no site (0,55 → 0,2): deixe o arranjo mais vazio por baixo da voz."""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *

M = Track(D, seed=3602); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
BUILD, DROP, END, GAP = E['build'], E['drop'][0], E['end'][0], E['zoom3'][0]     # 6,5 · 8,0 · 12,0 · 7,75

# (nota do baixo, notas do acorde) em MIDI
FF = (41, [57, 60, 64, 69]); GF = (41, [59, 62, 67, 71]); EM = (40, [55, 59, 64, 67]); AM = (45, [57, 60, 64, 67])
PROG = [FF, GF, EM, AM]
FINAL = (41, [53, 57, 60, 64, 67, 71, 76])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP: return PROG[int((t - DROP) / (2 * beat)) % 4]
    return PROG[int(t / bar) % 4]


def in_groove(t): return 1.0 - 1e-6 <= t < BUILD - 1e-6
def in_drop(t): return DROP - 1e-6 <= t < END - beat - 1e-6


# ---------------------------------------------------------------- pads (abertura do filtro e volume seguem a forma)
spans = []; t0 = 0.0
while t0 < END:
    t1 = min(END, (np.floor(t0 / bar) + 1) * bar) if t0 < DROP else min(END, t0 + 2 * beat)
    if t0 < DROP and t1 > DROP: t1 = DROP
    spans.append((t0, t1, chord_at(t0 + .01)[1])); t0 = t1
spans.append((END, DUR, FINAL[1]))
M.pads(spans, [(0, 0), (.95, .35), (1.0, .4), (BUILD, .55), (GAP - .05, 1), (GAP, 0), (DROP, .75), (END - .1, .8), (END, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .55), (BUILD - .1, .6), (BUILD, .8), (GAP - .05, 1.1), (GAP, 0), (DROP, 0), (DROP + .01, .35),
        (END - .05, .4), (END, 1.3), (DUR - .9, 1.1), (DUR - .2, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: arpejo até o corte do logo
for j, m in enumerate([65, 69, 72, 76, 79, 76, 83, 88]):
    M.place(M.pl, spluck(m, .5, 8, bright=.8 + .5 * j / 7), .22 + j * (.78 / 8), pan=(-.5 if j % 2 else .5) * (1 - j / 10), gain=.09 + .06 * j / 7)

# ---------------------------------------------------------------- bateria
for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t): M.kick(t, .42)
    if in_drop(t): M.kick(t, .52)
    if in_drop(t) and b % 2 == 1: M.place(M.music, clap(), t, pan=.05, gain=.3)
    if in_groove(t) and b % 4 == 3: M.place(M.music, clap(), t, pan=.05, gain=.18)
for t, g in ((BUILD, .5), (DROP, 1.0), (END, .9), (E['act'][0], .5), (E['net'], .5)):
    M.boom(t, .34 * g)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t):
        if q % 4 == 2: M.place(M.music, chat(.15), t, pan=.25)
        elif q % 2 == 1 and t > E['act'][0]: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=-.2)
    if in_drop(t):
        if q % 4 == 2: M.place(M.music, ohat(), t, pan=.2, gain=.1)
        else: M.place(M.music, chat(.08 * (1 if q % 2 == 0 else .6), .04, .009, 7500), t, pan=-.25 if q % 2 else .1)
q0, q1 = int(BUILD / s16), int(GAP / s16)
for q in range(q0, q1):                         # rufo acelerando do build até o silêncio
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
M.place(M.music, bass_slide(38, 41, GAP - BUILD), BUILD, gain=.1)

# ---------------------------------------------------------------- riff de pluck em síncope (o gancho: troque a cada curta)
RIFF = [0, None, None, 1, None, 2, 3, None, 0, None, None, 3, None, 2, None, 1]
for q in range(int(1.0 / s16), int(BUILD / s16)):
    t = q * s16; step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    M.place(M.pl, spluck(m, .42, 9, bright=.55 + .7 * min(1, (t - 1.0) / 2.0)), t, pan=-.35 if step % 3 else .35,
            gain=.12 * (1.15 if step in (0, 8) else .92))
for j, t in enumerate(E['checks']):            # um sino subindo a cada capítulo (pentatônica de Mi menor)
    M.place(M.pl, bell([76, 79, 81, 83, 86, 88, 91, 93][j % 8], 1.0, 1.3), t, pan=-.42 + .12 * j, gain=.085)
for j, t in enumerate(E['qs']):                # e um a cada pergunta que entra
    M.place(M.pl, bell([84, 88, 91][j], 1.0, 1.2), t, pan=.3 - .3 * j, gain=.08)

# ---------------------------------------------------------------- queda: acordes largos com pump + tema
for k in range(4):
    t = DROP + k * 2 * beat; root, ms = PROG[k]
    for sl, off in enumerate([0, .25, .625, .875]):
        if t + off >= END - beat: break
        M.place(M.wide, lp(supersaw([m + 12 for m in ms[1:]] + [ms[0]], .22 if sl % 2 else .3, .004, .1), 7500), t + off, gain=.085)
THEME = [(0, 81, .25), (.25, 83, .25), (.5, 84, .5),                            # Fmaj7: lá si dó (o si lídio)
         (1.0, 86, .375), (1.375, 83, .125), (1.5, 79, .5),                      # G/F: ré si sol
         (2.0, 76, .25), (2.25, 79, .25), (2.5, 83, .25), (2.75, 84, .25),      # Em: mi sol si dó
         (3.0, 81, .25), (3.25, 84, .25), (3.5, 88, .5)]                         # Am7: lá dó mi
prev = None
for o, m, d in THEME:
    t = DROP + o
    M.place(M.music, lead(m, d * .95 + .06, prev), t, gain=.085)
    M.place(M.music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, gain=.025)
    prev = m
for t, m in zip(list(E['drop'][1:]) + [E['net']], (91, 95, 100)):
    M.place(M.pl, bell(m, 1.6, 1.2), t, gain=.05)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 81), (E['words'][1], 84), (E['words'][2], 88), (E['words'][2] + .25, 95)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.finish(ref=(DROP + .05, END - .55))
