# VÍDEO 1 · 120 BPM, Lá menor, afro/tech house com log drum
BPM = 120; NB = 22; SEED = 7
CH = [[57, 60, 64, 67], [53, 57, 60, 64], [50, 57, 60, 65], [52, 55, 59, 62]]; RT = [33, 29, 26, 28]        # Am7  Fmaj7  Dm7  Em7
BASS = [(0, 0, 3), (3, 0, 2), (6, 12, 1), (7, 0, 2), (10, 0, 2), (13, 10, 1), (14, 7, 2)]                 # (passo, intervalo, duração)
STAB = [0, 3, 6, 10, 13]
LEAD = {0: [(0, 76), (3, 79), (6, 76), (8, 72), (11, 74), (14, 76)], 1: [(0, 76), (3, 77), (6, 76), (8, 72), (11, 69), (14, 72)],
        2: [(0, 74), (3, 77), (6, 74), (8, 72), (11, 69), (14, 72)], 3: [(0, 71), (3, 74), (6, 79), (8, 76), (11, 74), (14, 71)]}
G = dict(kick=.78, clap=1.05, hats=1.05, perc=.95, bass=.6, stab=3.0, lead=1.25, pad=2.2, fx=.62)
# ----- arranjo (compasso de 2 s)
for q in range(8):                                                      # 0–1: gancho, bumbo e poucas notas
    if q != 7: K_(q * .5, .95)
for s, m in LEAD[0][:4] + [(16, 76), (19, 79), (22, 81), (24, 84)]: put(B['lead'], pluck(m), s * .125, .5); ev('lead', s * .125, m)
for s in range(8, 30): put(B['hats'], shaker(), s * .125, .06 + .2 * (s - 8) / 22, -.2); ev('hat', s * .125, .5)
put(B['pad'], pad([45, 57, 64], 3.9), 0, .9); put(B['fx'], rise(1.9, 400, 8000), 2.06, .55); put(B['bass'], boom(), 0, .7)
for i, s in enumerate((28, 29, 30, 30.5, 31, 31.5)): C_(s * .125, .28 + .08 * i)
put(B['fx'], crash(), 4, .9)
for b in (2, 3, 4, 5): groove(b, st_=0 if b < 4 else .7, prc=b > 2)
for s in (12, 13, 14, 15): C_(st(5, s), .3)
put(B['fx'], crash(), 12, .7)
for b in (6, 7, 8): groove(b, st_=1, lead=.75 if b > 6 else 0)
put(B['fx'], rise(1.96, 300, 9500), 18.0, .75); put(B['pad'], pad([57, 60, 64, 67], 2.), 18, 1.5); put(B['bass'], boom(), 18, .9); C_(18, .9)          # 9: quebra
for s in range(0, 14):
    if s >= 4: C_(18 + s * .125, .12 + .035 * s)
for i in range(0, 6): C_(19.25 + i * .0625 * 1.0, .3 + .05 * i)
put(B['fx'], crash(2.8), 20, 1.15); put(B['bass'], boom(), 20, .6)
for b in (10, 11, 12, 13): groove(b, st_=1, lead=1)
put(B['fx'], crash(), 28, .8)
for b in (14, 15, 16): groove(b, st_=0 if b == 14 else .6, lead=0, shk=1)
for b in (17,): groove(b, bass=0, st_=1, prc=1, hats=0, clap_=0)
put(B['fx'], rise(3.7, 220, 10500), 34.0, .85); put(B['pad'], pad([57, 60, 64, 67, 71], 3.7), 34, 1.4)
for s in range(16): C_(34 + s * .25 / 2, .16 + .018 * s) if s % 2 == 0 else None
for q in range(3): K_(36 + q * .5, .9)
for s in range(0, 24):
    if 36 + s * .0625 < 37.5: C_(36 + s * .0625, .2 + .014 * s)
put(B['fx'], crash(2.8), 38, 1.2); put(B['bass'], boom(), 38, .7)
for b in (19, 20): groove(b, st_=1, lead=1)
groove(21, st_=1, lead=1, last=14)
K_(44, 1.); C_(44, 1.); put(B['fx'], crash(2.), 44, 1.2); put(B['bass'], boom(), 44, 1.); put(B['stab'], stab(CH[0], .7, 3600), 44, 1.5); put(B['lead'], pluck(81, 1.2), 44, .8); ev('stab', 44); ev('bass', 44, 33)
