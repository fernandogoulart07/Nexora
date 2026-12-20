"""NEXORA · Radio · trilha original + efeitos do site + fala da Mandy → audio/mix.wav.

120 BPM, Ré maior (D · A · Bm · G), diferente das outras (Am, C, Dm, Fá lídio). A forma segue os tempos de tl.json:
  0–1        intro: arpejo de Ré subindo até o corte do logo
  1–3,5      groove do site: bumbo 4/4, palma no 2 e no 4, baixo no contratempo, riff de pluck próprio
  3,5–6,5    a NEXORA FM: groove de rádio mais vazio por baixo da fala (a música abaixa sozinha como no site), acorde de
             piano elétrico no contratempo, um sino por peça do painel (E.checks)
  6,5–7,75   build: rufo e baixo subindo; acorde curto no clique em DANCE! (7,25)
  7,75–8     silêncio seco (só o swoosh do site)
  8–12       queda: uma estação por segundo, cada uma com a cara do gênero e a mesma harmonia por baixo:
             DEEP HOUSE (bumbo reto, chimbal aberto no contratempo, acorde de órgão), SYNTHWAVE (caixa grande, arpejo de onda
             quadrada em semicolcheias), AKU AKU (marimba sincopada, bongôs, chocalho), METAL (power chords distorcidos,
             bumbo duplo); um chiado curto de sintonia em cada troca, como o sintonizador do site
  12–fim     assinatura: Ré com 7ª maior e 9ª, um sino em cada palavra e fade"""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *

M = Track(D, seed=2207); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
BUILD, DROP, END, GAP, DANCE = E['build'], E['drop'][0], E['end'][0], E['zoom3'][0], E['stamp']   # 6,5 · 8 · 12 · 7,75 · 7,25
DM = (38, [57, 62, 66, 69]); AA = (45, [57, 61, 64, 69]); BM = (47, [59, 62, 66, 71]); GG = (43, [55, 59, 62, 67]); A2 = (45, [57, 61, 64, 67])
PROG = [DM, AA, BM, GG]
FINAL = (38, [50, 57, 62, 64, 66, 69, 73])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP:
        k = int(t - DROP)
        return A2 if k == 3 and t - DROP >= 3.5 else PROG[min(k, 3)]
    return PROG[int(t / bar) % 4]


def station(t): return int(t - DROP) if DROP - 1e-6 <= t < END - 1e-6 else -1     # 0 house · 1 synth · 2 aku · 3 metal
def in_site(t): return 1.0 - 1e-6 <= t < E['act'][0] - 1e-6
def in_fm(t): return E['act'][0] - 1e-6 <= t < BUILD - 1e-6


# ---------------------------------------------------------------- instrumentos desta trilha
def organ(ms, d=.2):
    s_t = T(d); s = np.zeros(len(s_t))
    for m in ms:
        f = note(m)
        for h, g in ((1, 1), (2, .55), (3, .3), (4, .18)): s += np.sin(2 * np.pi * f * h * s_t) * g
    return lp(s, 3600) * env(len(s_t), .004, .06) * .3


def epiano(ms, d=.6):
    s_t = T(d); s = np.zeros(len(s_t))
    for m in ms:
        f = note(m); s += np.sin(2 * np.pi * f * s_t + .8 * np.sin(2 * np.pi * f * s_t) * np.exp(-s_t / .12)) * np.exp(-s_t / .35)
    return lp(s, 2800) * env(len(s_t), .003, .12) * .3


def sqarp(m, d=.11):
    s_t = T(d); f = note(m); s = np.sign(np.sin(2 * np.pi * f * s_t)) * .6 + np.sin(2 * np.pi * 2 * f * s_t) * .2
    return lp(s, 3000) * env(len(s_t), .002, .04)


def marimba(m, d=.32):
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t) * np.exp(-s_t * 9) + .35 * np.sin(2 * np.pi * 3.9 * f * s_t) * np.exp(-s_t * 34)
    return s * env(len(s_t), .0015, .03)


def bongo(f0, d=.16):
    s_t = T(d); f = f0 * (1 + .45 * np.exp(-s_t / .012))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / .07) + bp(sy.rng.standard_normal(len(s_t)), 1500, 5000) * np.exp(-s_t / .006) * .25)


def bigsnare():
    s_t = T(.5)
    n = bp(sy.rng.standard_normal(len(s_t)), 700, 6500) * (np.exp(-s_t / .05) * .7 + np.exp(-s_t / .22) * .35 * (s_t < .32))
    return n + np.sin(2 * np.pi * 185 * s_t) * np.exp(-s_t / .03) * .6


def power(root, d, mute=False):
    x = supersaw([root, root + 7, root + 12], d, .002, .03 if mute else .08, voices=3, det=.18)
    x = np.tanh(x * 5) * .45
    return hp(lp(x, 1300 if mute else 3300), 90)


def tune_static(d=.17):
    s_t = T(d); n = bp(sy.rng.standard_normal(len(s_t)), 1200, 6500)
    return n * np.sin(np.pi * np.clip(s_t / d, 0, 1)) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 31 * s_t))


# ---------------------------------------------------------------- pads (só no site, no build e na assinatura; a queda tem as próprias cores)
spans = []; t0 = 0.0
while t0 < DROP:
    t1 = min(DROP, (np.floor(t0 / bar) + 1) * bar); spans.append((t0, t1, chord_at(t0 + .01)[1])); t0 = t1
spans.append((DROP, END, GG[1])); spans.append((END, DUR, FINAL[1]))
M.pads(spans, [(0, 0), (.95, .35), (1.0, .4), (BUILD, .55), (GAP - .05, 1), (GAP, 0), (END - .05, 0), (END, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .5), (E['act'][0], .5), (BUILD - .1, .55), (BUILD, .8), (GAP - .05, 1.1), (GAP, 0), (END - .01, 0),
        (END, 1.3), (DUR - .9, 1.1), (DUR - .2, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: arpejo de Ré até o corte do logo
for j, m in enumerate([62, 66, 69, 74, 69, 78, 81, 86]):
    M.place(M.pl, spluck(m, .5, 8, bright=.8 + .5 * j / 7), .22 + j * (.78 / 8), pan=(.5 if j % 2 else -.5) * (1 - j / 10), gain=.09 + .06 * j / 7)

# ---------------------------------------------------------------- site e NEXORA FM: bateria e baixo
for b in range(0, int(BUILD / beat) + 1):
    t = b * beat
    if in_site(t): M.kick(t, .42)
    if in_fm(t): M.kick(t, .36)
    if (in_site(t) or in_fm(t)) and b % 2 == 1: M.place(M.music, clap(), t, pan=.05, gain=.2 if in_site(t) else .13)
for q in range(0, int(BUILD / s16) + 1):
    t = q * s16
    if in_site(t) or in_fm(t):
        if q % 4 == 2: M.place(M.music, chat(.15 if in_site(t) else .11), t, pan=.25)
        elif q % 2 == 1: M.place(M.music, chat(.05, .04, .008, 8000), t, pan=-.2)
for e8 in range(0, int(BUILD / (beat / 2)) + 1):
    t = e8 * beat / 2
    if not (in_site(t) or in_fm(t)): continue
    root = chord_at(t + .01)[0]
    if e8 % 2 == 1: M.place(M.music, sub(note(root), beat * .42, .1), t, gain=.2)
    elif e8 % 8 == 6: M.place(M.music, sub(note(root + 12), beat * .25, .05), t, gain=.09)
# riff do site (gancho próprio), só no ato 1
RIFF = [0, None, 1, None, None, 2, None, 3, None, 1, None, None, 2, None, 0, None]
for q in range(int(1.0 / s16), int(E['act'][0] / s16)):
    t = q * s16; idx = RIFF[q % 16]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    M.place(M.pl, spluck(m, .42, 9, bright=.55 + .7 * min(1, (t - 1.0) / 2.0)), t, pan=-.35 if q % 3 else .35, gain=.12 * (1.12 if q % 8 == 0 else .92))
# NEXORA FM: piano elétrico no contratempo, por baixo da fala
for b in range(int(E['act'][0] / beat), int(BUILD / beat)):
    t = b * beat + beat / 2; ms = chord_at(t + .01)[1]
    M.place(M.wide, epiano([m + 12 for m in ms[1:]], .45), t, pan=(-.2 if b % 2 else .2), gain=.09)
for j, t in enumerate(E['checks'] + [BUILD]):
    M.place(M.pl, bell([78, 81, 83, 86, 90][j % 5], 1.0, 1.2), t, pan=-.4 + .2 * j, gain=.07)
for t, g in ((E['act'][0], .5), (DROP, 1.0), (END, .9), (E['net'], .55)):
    M.boom(t, .34 * g)

# ---------------------------------------------------------------- build: rufo, baixo subindo, acorde no clique em DANCE!
q0, q1 = int(BUILD / s16), int(GAP / s16)
for q in range(q0, q1):
    t = q * s16; f = (q - q0) / max(1, q1 - q0)
    if f < .35 and q % 2: continue
    M.place(M.music, snare(), t, pan=-.1, gain=.05 + .2 * f ** 1.6)
for b in range(int(BUILD / beat), int(GAP / beat)): M.kick(b * beat, .3 + .1 * (b * beat - BUILD))
M.place(M.music, bass_slide(33, 38, GAP - BUILD), BUILD, gain=.1)
M.place(M.wide, organ([66, 69, 74, 78], .3), DANCE, gain=.32)
M.place(M.pl, bell(90, 1.2, 1.2), DANCE, pan=.3, gain=.06)

# ---------------------------------------------------------------- queda: uma estação por segundo
for e16 in range(int(DROP / s16), int(END / s16)):
    t = e16 * s16; k = station(t); q = e16 % 16; st = e16 % 4; ch = chord_at(t + .005); root, ms = ch
    if k < 0: continue
    if k == 0:    # DEEP HOUSE
        if st == 0: M.kick(t, .5, d=.45, dec=.15)
        if st == 2: M.place(M.music, ohat(), t, pan=.2, gain=.13); M.place(M.wide, organ([m + 12 for m in ms], .16), t, pan=-.15, gain=.3)
        if q % 8 == 4: M.place(M.music, clap(), t, pan=.05, gain=.26)
        if st in (1, 3): M.place(M.music, chat(.07, .04, .009, 7500), t, pan=-.25)
        if st == 2 or q == 7: M.place(M.music, sub(note(root), .2, .07), t, gain=.24)
        if st == 0: M.place(M.music, sub(note(root + 12), .1, .04), t, gain=.07)
    elif k == 1:  # SYNTHWAVE
        if st == 0: M.kick(t, .5 if q % 8 == 0 else .4)
        if q % 8 == 4: M.place(M.music, bigsnare(), t, pan=0, gain=.4)
        if q % 8 == 0: M.place(M.wide, lp(supersaw([m + 12 for m in ms], .5, .01, .12), 2600), t, gain=.075)
        arp = [ms[0], ms[1], ms[2], ms[1] + 12, ms[2], ms[3], ms[1] + 12, ms[3]]
        M.place(M.pl, sqarp(arp[q % 8] + 12, .1), t, pan=.35 if q % 2 else -.35, gain=.12)
        if st in (0, 2): M.place(M.music, sub(note(root), .2, .08), t, gain=.26)
        if q % 2 == 1: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=.2)
    elif k == 2:  # AKU AKU
        if q % 8 in (0, 3, 6): M.kick(t, .4, d=.3, dec=.1)
        MRB = [0, None, 2, 1, None, 3, None, 2, 1, None, 3, None, 2, None, 1, 0]
        if MRB[q] is not None: M.place(M.pl, marimba(ms[MRB[q]] + 12, .3), t, pan=-.3 + .2 * (q % 4), gain=.2)
        if q in (2, 6, 10, 11, 14): M.place(M.music, bongo(330 if q % 4 == 2 else 245), t, pan=.4 if q % 4 == 2 else -.35, gain=.16)
        if q % 8 == 4: M.place(M.music, rim(), t, pan=.1, gain=.16)
        M.place(M.music, chat(.06 if st == 2 else .035, .05, .02, 5500), t, pan=.3)
        if q in (0, 3, 8, 11): M.place(M.music, sub(note(root), .17, .07), t, gain=.24)
    elif k == 3:  # METAL
        M.kick(t, .34 if st % 2 else .44, d=.22, dec=.06, f0=52, f1=95)
        if q % 8 == 4: M.place(M.music, bigsnare(), t, pan=0, gain=.32)
        mute = q % 4 != 0
        M.place(M.music, power(root - 12 if root > 40 else root, s16 * (.9 if mute else 1.9), mute), t, pan=-.3, gain=.15 if mute else .19)
        M.place(M.music, power(root - 12 if root > 40 else root, s16 * (.9 if mute else 1.9), mute), t + .006, pan=.3, gain=.15 if mute else .19)
        if st == 0: M.place(M.music, sub(note(root if root < 40 else root - 12), .14, .06), t, gain=.24)
M.place(M.music, hp(sy.rng.standard_normal(int(1.2 * SR)), 5200) * np.exp(-T(1.2) / .35), E['net'], pan=.2, gain=.09)   # prato do METAL
# tema do lead por cima das quatro estações (amarra a queda)
THEME = [(0, 78, .5), (.5, 81, .25), (.75, 78, .25), (1.0, 76, .5), (1.5, 73, .25), (1.75, 76, .25), (2.0, 74, .375),
         (2.375, 78, .125), (2.5, 81, .5), (3.0, 83, .25), (3.25, 81, .25), (3.5, 79, .25), (3.75, 81, .25)]
prev = None
for o, m, d in THEME:
    t = DROP + o
    M.place(M.music, lead(m, d * .95 + .06, prev, fc=3800 if o < 3 else 5200), t, gain=.07)
    M.place(M.music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, gain=.02)
    prev = m
for t in E['drop'][1:] + [E['net']]: M.place(M.music, tune_static(), t - .07, pan=0, gain=.045)      # chiado de sintonia, curto
for t, m in zip([DROP] + E['drop'][1:] + [E['net']], (86, 88, 90, 93)): M.place(M.pl, bell(m, 1.4, 1.2), t, gain=.045)
for j in range(4): M.place(M.music, snare(), END - beat + j * s16, pan=.15 - j * .1, gain=.12 + .05 * j)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 81), (E['words'][1], 85), (E['words'][2], 88), (E['words'][2] + .25, 93)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.finish(ref=(DROP + .05, END - .55))
