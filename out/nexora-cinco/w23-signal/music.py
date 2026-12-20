"""NEXORA · Mandy Signal · trilha original + efeitos do site + fala → audio/mix.wav.

120 BPM, Mi menor → Sol maior no fim (tonalidade nova na série). Forma, pelos tempos de tl.json:
  0–1        intro: pad escuro e "pings" de radar (sino curto de seno) subindo até o corte do logo
  1–build    radar e análise: bumbo 4/4, aro no contratempo, baixo em semicolcheias pulsando, riff de pings em síncope;
             Em9 · Cmaj7 · G6 · Dadd9 (um por compasso); sino a cada linha do cartão (E.checks)
  build–gap  o bumbo sai, rufo acelerando, baixo subindo até o silêncio
  gap–drop   silêncio seco (só o swoosh do site)
  8–10       os posts: Cmaj7 → D (um por segundo), acordes largos com pump, a 1ª frase do tema; sino em cada celular
  10–11      a comunidade entra: Em, rufo e baixo subindo (a tensão do gráfico)
  11–12      o token dispara: impacto, acorde de Sol aberto e o tema uma oitava acima
  12–fim     assinatura: Gmaj9, um sino em cada palavra e fade
A música abaixa sozinha quando a Mandy fala (0,55 → 0,2), como no site; por baixo da voz o arranjo fica mais vazio."""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
from short_music import *
import synth as sy

M = Track(D, seed=9663); E = M.E; DUR = M.DUR; beat, bar, s16 = M.beat, M.bar, M.s16
BUILD, DROP, END, GAP, COMM, NET = E['build'], E['drop'][0], E['end'][0], E['zoom3'][0], E['comm'], E['net']   # 6,5 · 8 · 12 · 7,75 · 10 · 11

# (nota do baixo, notas do acorde) em MIDI
EM = (40, [54, 59, 62, 67]); CM = (36, [55, 59, 64, 67]); G6 = (43, [59, 62, 64, 67]); DA = (38, [57, 62, 64, 66])
DD = (38, [54, 57, 62, 66]); GO = (43, [55, 62, 67, 69, 71])
PROG = [EM, CM, G6, DA]                 # ato 1 e 2: um por compasso
DROPP = [CM, DD, EM, GO]                # queda: um por segundo (posts · posts · comunidade · disparo)
FINAL = (31, [43, 50, 55, 59, 62, 66, 69, 74])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP: return DROPP[min(3, int(t - DROP))]
    return PROG[int(t / bar) % 4]


def in_groove(t): return 1.0 - 1e-6 <= t < BUILD - 1e-6
def in_drop(t): return DROP - 1e-6 <= t < END - beat - 1e-6


# ---------------------------------------------------------------- instrumentos próprios
def ping(m, d=.5, bright=1.0):
    """ping de radar: seno com leve FM e queda rápida (instrumento da trilha, não efeito)"""
    s_t = sy.T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t + .6 * bright * np.sin(2 * np.pi * 3 * f * s_t) * np.exp(-s_t / .03)) * np.exp(-s_t / .16)
    s += .18 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / .05)
    return s * env(len(s_t), .001, .05)


def pbass(m, d=.11, fc=900):
    """baixo de sequenciador: dente de serra filtrado, curto"""
    s_t = sy.T(d); f = note(m)
    s = (2 * ((f * s_t) % 1) - 1) * .6 + np.sin(2 * np.pi * f * s_t) * .7
    return lp(s, fc) * np.exp(-s_t / .07) * env(len(s_t), .003, .02)


def stab(ms, d=.22):
    return lp(supersaw(ms, d, .004, .09, voices=5, det=.22), 6200)


def crash(d=2.0):
    s_t = sy.T(d); n = hp(sy.rng.standard_normal(len(s_t)), 5200)
    return n * np.exp(-s_t / .55) * env(len(s_t), .002, .4)


# ---------------------------------------------------------------- pads (abertura do filtro e volume seguem a forma)
spans = []; t0 = 0.0
while t0 < END:
    t1 = min(END, (np.floor(t0 / bar) + 1) * bar) if t0 < DROP else min(END, np.floor(t0 - DROP + 1e-6) + 1 + DROP)
    if t0 < DROP and t1 > DROP: t1 = DROP
    spans.append((t0, t1, chord_at(t0 + .01)[1])); t0 = t1
spans.append((END, DUR, FINAL[1]))
M.pads(spans, [(0, 0), (.95, .3), (1.0, .35), (BUILD, .55), (GAP - .05, 1), (GAP, 0), (DROP, .6), (COMM, .7), (NET - .05, .8), (NET, 1), (END, 1), (DUR, .5)],
       [(0, 0), (.35, .8), (.9, 1.0), (1.0, .5), (BUILD - .1, .55), (BUILD, .8), (GAP - .05, 1.1), (GAP, 0), (DROP, 0), (DROP + .01, .32),
        (COMM, .38), (NET - .05, .45), (NET, .55), (END - .05, .5), (END, 1.3), (DUR - .9, 1.1), (DUR - .2, 0), (DUR, 0)])

# ---------------------------------------------------------------- intro: pings subindo até o corte do logo
for j, m in enumerate([64, 71, 76, 79, 83, 86, 88, 91]):
    M.place(M.pl, ping(m, .5, .6 + .6 * j / 7), .2 + j * (.78 / 8), pan=(-.45 if j % 2 else .45) * (1 - j / 10), gain=.1 + .05 * j / 7)

# ---------------------------------------------------------------- bateria
for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t): M.kick(t, .42)
    if in_drop(t): M.kick(t, .5 if t < NET else .58)
    if in_drop(t) and b % 2 == 1 and not (COMM <= t < NET): M.place(M.music, clap(), t, pan=.05, gain=.28 if t < NET else .36)
for t, g in ((E['act'][0], .5), (BUILD, .45), (DROP, 1.0), (COMM, .45), (NET, 1.2), (END, .9)):
    M.boom(t, .34 * g)
M.place(M.music, crash(2.2), NET, pan=-.15, gain=.07)
M.place(M.music, crash(1.6), DROP, pan=.2, gain=.045)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t):
        if q % 4 == 2: M.place(M.music, rim(), t, pan=.3, gain=.09)
        if q % 2 == 1 and t > E['act'][0]: M.place(M.music, chat(.06, .04, .008, 8000), t, pan=-.2)
        elif q % 4 == 0 and t > 1.9: M.place(M.music, chat(.09), t, pan=.15)
    if in_drop(t):
        if q % 4 == 2: M.place(M.music, ohat(), t, pan=.2, gain=.09 if t < NET else .12)
        else: M.place(M.music, chat(.08 * (1 if q % 2 == 0 else .6), .04, .009, 7500), t, pan=-.25 if q % 2 else .1)
def roll(a, b, g0, g1):
    q0, q1 = int(round(a / s16)), int(round(b / s16))
    for q in range(q0, q1):
        f = (q - q0) / max(1, q1 - q0)
        if f < .4 and q % 2: continue
        M.place(M.music, snare(), q * s16, pan=-.1 + .2 * f, gain=g0 + (g1 - g0) * f ** 1.6)
roll(BUILD, GAP, .05, .25)                      # rufo do build até o silêncio
roll(COMM, NET, .04, .26)                       # a comunidade entra: rufo até o disparo
for j in range(4): M.place(M.music, snare(), END - beat + j * s16, pan=.15 - j * .1, gain=.12 + .05 * j)

# ---------------------------------------------------------------- baixo
for q in range(0, int(DUR / s16) + 1):          # ato 1 e 2: semicolcheias pulsando na tônica de cada acorde
    t = q * s16
    if not in_groove(t): continue
    root = chord_at(t + .01)[0]; acc = q % 4 == 0
    M.place(M.music, pbass(root + 12 if q % 8 == 6 else root, .11, 1100 if acc else 750), t, gain=.15 if acc else .1)
for e8 in range(0, int(DUR / (beat / 2)) + 1):  # queda: sub no contratempo, oitava acima no meio do tempo
    t = e8 * beat / 2
    if not in_drop(t): continue
    root = chord_at(t + .01)[0]
    if e8 % 2 == 1: M.place(M.music, sub(note(root), beat * .42, .1), t, gain=.24 if t < NET else .28)
    elif e8 % 4 == 2: M.place(M.music, sub(note(root + 12), beat * .25, .05), t, gain=.12)
M.place(M.music, bass_slide(28, 31, GAP - BUILD), BUILD, gain=.1)
M.place(M.music, bass_slide(40, 43, NET - COMM), COMM, gain=.08)

# ---------------------------------------------------------------- riff de pings (o gancho deste curta)
RIFF = [0, None, 2, None, None, 1, None, 3, None, None, 2, None, 1, None, 3, None]
for q in range(int(1.0 / s16), int(BUILD / s16)):
    t = q * s16; step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    under = any(w['s'] - .1 <= t <= w['e'] + .1 for w in M.TL['words'])     # mais vazio por baixo da voz
    M.place(M.pl, ping(m, .45, .5 + .7 * min(1, (t - 1.0) / 2.0)), t, pan=-.38 if step % 3 else .38,
            gain=.11 * (1.15 if step in (0, 8) else .9) * (.7 if under else 1))
for j, t in enumerate(E['checks']):
    M.place(M.pl, bell([79, 83, 86, 88][j % 4], 1.0, 1.3), t, pan=-.36 + .24 * j, gain=.1)
M.place(M.pl, bell(91, 1.4, 1.2), E['lock'], pan=.3, gain=.06)               # a trava no token
M.place(M.pl, bell(95, 1.4, 1.2), E['send'], pan=.1, gain=.05)               # o SEND

# ---------------------------------------------------------------- queda: acordes largos com pump + tema
for k in range(4):
    t = DROP + k; root, ms = DROPP[k]
    if k == 2:                                   # comunidade: acorde segurado, mais baixo, o rufo leva
        M.place(M.wide, lp(supersaw([m + 12 for m in ms] , .95, .02, .2), 5200), t, gain=.06)
        continue
    for sl, off in enumerate([0, .25, .625, .875] if k < 3 else [0, .25, .375, .625, .875]):
        if t + off >= END - beat: break
        M.place(M.wide, stab([m + 12 for m in ms[1:]] + [ms[0]], .22 if sl % 2 else .3), t + off, gain=.08 if k < 3 else .1)
THEME = [(0, 76, .25), (.25, 79, .25), (.5, 83, .5),                            # C   · o post no X e no Telegram
         (1.0, 81, .25), (1.25, 78, .25), (1.5, 74, .5),                         # D   · o FOMO
         (2.0, 76, .375), (2.375, 79, .125), (2.5, 81, .25), (2.75, 83, .25),   # Em  · a comunidade entra
         (3.0, 86, .25), (3.25, 88, .25), (3.5, 91, .375)]                       # G   · o token dispara (oitava acima)
prev = None
for o, m, d in THEME:
    t = DROP + o
    M.place(M.music, lead(m, d * .95 + .06, prev), t, gain=.08 if o < 3 else .095)
    M.place(M.music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, gain=.025 if o < 3 else .04)
    prev = m
for t, m in zip(list(E['drop'][1:]) + [COMM], (90, 93, 95)):
    M.place(M.pl, bell(m, 1.6, 1.2), t, gain=.05)

# ---------------------------------------------------------------- assinatura
for t, m in ((E['words'][0], 86), (E['words'][1], 90), (E['words'][2], 93), (E['words'][2] + .25, 98)):
    M.place(M.pl, bell(m, 2.0, 1.2), t, gain=.06)

M.gap(GAP, DROP)
M.finish(ref=(DROP + .05, END - .55))
