# VÍDEO 3 · 128 BPM, Dó menor, house de órgão com balanço de garage; os "pings" são as notificações
BPM = 128; NB = 23; SEED = 23
CH = [[60, 63, 67, 70, 74], [56, 60, 63, 67, 70], [53, 60, 63, 68, 72], [55, 58, 62, 65, 70]]; RT = [36, 32, 41, 43]      # Cm9  Abmaj9  Fm9  Gm7
RIFF = [(0, 0, 2), (3, 0, 1), (4, 12, 1), (6, 0, 2), (9, 0, 1), (10, 10, 1), (12, 12, 1), (14, 7, 2)]
BASS = []; STAB = [2, 5, 8, 11, 14]
LEAD = {0: [(0, 79), (3, 82), (6, 86), (8, 84), (11, 82), (14, 79)], 1: [(0, 79), (3, 82), (6, 84), (8, 82), (11, 79), (14, 75)], 2: [(0, 80), (3, 84), (6, 87), (8, 86), (11, 84), (14, 80)], 3: [(0, 82), (3, 86), (6, 89), (8, 86), (11, 84), (14, 82)]}
G = dict(kick=.80, clap=1.0, hats=1.0, perc=.9, bass=.62, stab=2.7, lead=1.15, pad=2.2, fx=.62)
# ----- arranjo (compasso = 4 tempos = 1,875 s)
SW = .02; SN = snap(); q_ = BEAT; HT = heart()
def bt(n): return n * BEAT
def ping(t, g=1., m=86): put(B['lead'], pluck(m, .5), t, .5 * g); put(B['lead'], pluck(m + 5, .7), t + .07, .55 * g); ev('ping', t, g)
def g3(b, kick_=1, clap_=1, hats=1, shk=1, bass=1, stab_=1, lead=0, prc=0, last=16, br=1., cut=2700):
    c = b % 4
    for s in range(last):
        t = st(b, s); t4 = b * BAR + s * BEAT / 4
        if kick_ and s % 4 == 0: K_(t4)
        if clap_ and s in (4, 12): C_(t4, .8); put(B['clap'], SN, t4, .6)
        if clap_ and s == 15 and b % 2: put(B['clap'], SN, t, .22)
        if hats and s % 4 == 2: put(B['hats'], ohat(), t, .6, .12); ev('ohat', t)
        if shk: g = (.8, .5, .6, .75)[s % 4]; put(B['hats'], hat(.04, 110), t, .34 * g, -.3); ev('hat', t, g)
        if prc and s in (3, 6, 11, 14): put(B['perc'], conga({3: 262, 6: 349, 11: 311, 14: 233}[s]), t, .4, .35 if s % 2 else -.35); ev('perc', t)
        if stab_ and s in STAB: put(B['stab'], stab([m + 0 for m in CH[c]], .16, cut), t, .72 * stab_); ev('stab', t)
    if bass:
        for s, iv, d in RIFF:
            if s < last: m = RT[c] + iv; put(B['bass'], organ(m, d * BEAT / 4 * .9, br) + (np.sin(2 * np.pi * hz(m if m > 35 else m) * tt(d * BEAT / 4 * .9 + .06)) * .25), st(b, s), .95 * bass); ev('bass', st(b, s), m)
    if lead:
        for s, m in LEAD[c]:
            if s < last: put(B['lead'], pluck(m, .6), st(b, s), .55 * lead, .15 if s % 2 else -.15); ev('lead', st(b, s), m)
# 0: três avisos e o baque
put(B['bass'], boom(), 0, .5)
for i in range(4): K_(bt(i), .95)
for i, m in enumerate((86, 89, 91)): ping(bt(i), .9, m)
C_(bt(2), .8); C_(bt(3), .5)
for s in range(4, 16): put(B['hats'], hat(.04, 110), st(0, s), .16 + .012 * s, -.2); ev('hat', st(0, s), .6)
for s, iv, d in RIFF: 
    if s >= 4: put(B['bass'], organ(36 + iv, d * BEAT / 4 * .9, .4), st(0, s), .7); ev('bass', st(0, s), 36)
# 1: subida de $160; 2: quase $100K
for s in range(16): m = 60 + [0, 3, 7, 10, 12, 15, 19, 22, 24, 27, 31, 34, 36, 39, 43, 46][s] * .82; m = min([60, 63, 65, 67, 70, 72, 75, 77, 79, 82, 84, 87, 89, 91, 94, 96, 99], key=lambda x: abs(x - m)); put(B['lead'], pluck(m, .4), st(1, s), .4 + .012 * s, .3 * (-1) ** s); ev('up', st(1, s), 1)
for i in range(4): K_(bt(4 + i), .9)
put(B['fx'], rise(BAR * .98, 300, 9000), bt(4), .5)
put(B['fx'], crash(), bt(8), 1.); put(B['bass'], boom(), bt(8), .6); g3(2, stab_=.7, lead=0)
# 3–5: os achados
for b in (3, 4, 5): put(B['fx'], crash(1.4), bt(b * 4), .5); g3(b, lead=.6 if b > 3 else 0, prc=b > 3)
# 6–8: a comunidade
g3(6, lead=0, prc=1, stab_=.8); g3(7, lead=.8, prc=1); g3(8, lead=.8, prc=1)
for s in (12, 13, 14, 15): C_(st(8, s), .25)
# 9: respiro
put(B['fx'], rise(BAR * .97, 300, 9500), bt(36), .8); put(B['pad'], pad([48, 60, 63, 67, 70, 74], BAR), bt(36), 1.5); put(B['bass'], boom(), bt(36), .8); ping(bt(36), .7, 84); ping(bt(38), .8, 91)
for s in range(6, 15): C_(st(9, s), .12 + .04 * (s - 5))
# 10–13: Mandy, feed e avisos
put(B['fx'], crash(2.8), bt(40), 1.15); put(B['bass'], boom(), bt(40), .7)
g3(10, lead=1, prc=1, br=1.2); g3(11, lead=1, prc=1, br=1.2); g3(12, lead=.0, prc=1); g3(13, lead=.0, prc=1)
for i, m in enumerate((86, 89, 91, 86, 89, 91)): ping(bt(49 + i), .8, m)
# 14: campo de asteroides; 15–16: anéis; 17: você decide
put(B['fx'], crash(), bt(56), .7); g3(14, stab_=.5, clap_=0, prc=1, cut=1700); g3(15, stab_=.8, prc=1); g3(16, stab_=.8, prc=1, lead=.6)
g3(17, bass=0, stab_=.8, hats=0, prc=1, clap_=1)
# 18–19: contagem
put(B['fx'], rise(BAR * 1.95, 220, 10500), bt(72), .9); put(B['pad'], pad([48, 60, 63, 67, 70, 74], BAR * 1.9), bt(72), 1.5)
for i in range(4): K_(bt(72 + i), .85)
for s in range(16): C_(st(18, s), .1 + .014 * s) if s % 2 == 0 else None
for i in range(3): K_(bt(76 + i), 1.); C_(bt(76 + i), .7); ping(bt(76 + i), .9, (84, 87, 91)[i])
for s in range(0, 24):
    t = bt(76) + s * BEAT / 8
    if t < bt(79): C_(t, .12 + .012 * s)
# 20–22: convite
put(B['fx'], crash(2.8), bt(80), 1.2); put(B['bass'], boom(), bt(80), .7)
g3(20, lead=1, prc=1, br=1.2); g3(21, lead=1, prc=1, br=1.2); g3(22, lead=1, prc=1, br=1.2, last=14)
K_(bt(92), 1.); C_(bt(92), 1.); put(B['fx'], crash(2.), bt(92), 1.2); put(B['bass'], boom(), bt(92), 1.); put(B['stab'], stab([60, 63, 67, 70, 74, 79], .7, 3600), bt(92), 1.3); ping(bt(92), 1., 91); ev('stab', bt(92)); ev('bass', bt(92), 36)
SFX = [['chime', bt(84), 1]]
