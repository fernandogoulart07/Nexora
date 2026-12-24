# VÍDEO 2 · 120 BPM, Ré menor, melodic house: começa cheio, esvazia (o volume caiu), batimento de coração, volta com tudo
BPM = 120; NB = 23; SEED = 11
CH = [[50, 57, 60, 65], [46, 57, 62, 65], [43, 58, 62, 65], [45, 57, 60, 64]]; RT = [38, 34, 31, 33]      # Dm7  Bbmaj7  Gm9  Am7
ARP = [0, 2, 1, 3, 2, 0, 3, 1, 0, 2, 3, 1, 2, 3, 1, 2]
BASS = []; STAB = []
LEAD = {0: [(0, 81), (3, 77), (6, 76), (8, 77), (12, 74)], 1: [(0, 77), (3, 76), (6, 74), (8, 76), (12, 72)], 2: [(0, 74), (3, 77), (6, 81), (8, 82), (12, 81)], 3: [(0, 79), (3, 76), (6, 72), (8, 76), (11, 79), (14, 84)]}
G = dict(kick=.80, clap=1.0, hats=.95, perc=.9, bass=.72, stab=2.3, lead=1.2, pad=2.3, fx=.62)
# ----- arranjo (compasso de 2 s)
SN = snap(); HT = heart()
def H_(t, g=1.): put(B['kick'], HT, t, g); ev('heart', t, g)
def g2(b, kick_=1, clap_=1, hats=1, shk=1, bass=1, arp_=1, stab_=0, lead=0, cut=2400, prc=0, last=16, a0=0):
    c = b % 4
    for s in range(last):
        t = st(b, s); t4 = b * BAR + s * BEAT / 4
        if kick_ and s % 4 == 0: K_(t4)
        if clap_ and s in (4, 12): C_(t4, .95); put(B['clap'], SN, t4, .35)
        if hats and s % 4 == 2: put(B['hats'], ohat(), t, .55, .12); ev('ohat', t)
        if shk: g = (.9, .4, .7, .5)[s % 4]; put(B['hats'], shaker(), t, .28 * g, -.3); ev('hat', t, g)
        if prc and s in (3, 6, 11, 14): put(B['perc'], conga({3: 220, 6: 294, 11: 262, 14: 196}[s]), t, .4, .35 if s % 2 else -.35); ev('perc', t)
        if bass and s % 4: put(B['bass'], rbass(RT[c] + (12 if s in (7, 14) else 0), .105, 420 + 160 * bass), t, .85); ev('bass', t, RT[c]) if s % 4 == 2 else None
        if arp_ and s >= a0: m = CH[c][ARP[s]] + (24 if s % 8 in (3, 6) else 12); put(B['stab'], arp(m, .3, cut), t, .62 * arp_, .35 * (-1) ** s); ev('arp', t, .6 + .4 * (s % 3 == 0))
        if stab_ and s in (0, 3, 6, 10): put(B['stab'], stab([m + 12 for m in CH[c]], .22, 1900 + 900 * stab_), t, .8 * stab_); ev('stab', t)
    if lead:
        for s, m in LEAD[c]:
            if s < last: put(B['lead'], pluck(m, .7), st(b, s), .6 * lead, .15 if s % 2 else -.15); ev('lead', st(b, s), m)
# 0: todo mundo dançando, e a cada tempo sai uma parte
put(B['fx'], crash(), 0, .8); put(B['bass'], boom(), 0, .6)
for s in range(16):
    t = st(0, s); t4 = s * .125
    if s % 4 == 0: K_(t4, 1 - .12 * (s // 4))
    if s in (4, 12): C_(t4, .9 - .03 * s)
    if s < 12: put(B['hats'], shaker(), t, .28, -.3); ev('hat', t, .7)
    if s < 10 and s % 4: put(B['bass'], rbass(38, .105, 580), t, .85)
    if s < 8: put(B['stab'], arp(CH[0][ARP[s]] + 12, .3, 3000 - 250 * s), t, .7, .35 * (-1) ** s); ev('arp', t, .8)
# 1–2: as 21 barras do volume caem, uma nota por barra
SC = [2, 4, 5, 7, 9, 10, 12]
for i in range(21):
    t = 2 + i * .125; m = 86 - (i // 7) * 12 - [0, 2, 4, 5, 7, 9, 10][i % 7]; put(B['lead'], pluck(m, .5), t, .55 - .012 * i, .3 * (-1) ** i); ev('bar', t, 1)
for q in range(5): K_(2 + q * .5, .95); (C_(2 + q * .5, .8) if q % 2 else None)
for s in range(18): 
    if s % 4: put(B['bass'], rbass(38 if s < 16 else 34, .105, 480), st(1, s), .75); ev('bass', st(1, s), 38) if s % 4 == 2 else None
put(B['bass'], boom(), 5, .9); K_(5, 1); C_(5, .9); put(B['fx'], crash(1.6), 5, .5); put(B['pad'], pad([50, 57, 62, 65], 2.8), 5.1, 1.0)
# 3: silêncio, só um coração
for t in (6, 7): H_(t, .9); H_(t + .25, .6)
# 4–5: zero compras
for q in range(8): K_(8 + q * .5, .85)
for q in (1, 3, 5, 7): put(B['clap'], SN, 8 + q * .5, .55); ev('clap', 8 + q * .5, .8)
for s in range(32):
    t = 8 + s * .125
    if s % 8 in (3, 6): put(B['perc'], RM, t, .5, .3 * (-1) ** s); ev('perc', t)
    if s >= 8 and s % 2: put(B['hats'], shaker(), t, .16, -.3); ev('hat', t, .6)
    if s % 4: put(B['bass'], rbass(38 if s < 16 else 34, .1, 330), t + (SW if s % 2 else 0), .62); ev('bass', t, 38) if s % 4 == 2 else None
for i, m in enumerate((74, 81, 77, 72)): put(B['lead'], pluck(m, .9), 8 + i, .6); ev('lead', 8 + i, m)
# 6: linha reta
for t in (12, ): H_(t, 1.); H_(t + .25, .7)
H_(13, .5); put(B['pad'], pad([38, 45, 50], 2.0), 12, 1.1); t_ = tt(.95); put(B['fx'], fade(np.sin(2 * np.pi * 740 * t_), .01, .1) * .05, 13.0, 1.)
# 7–8: a etiqueta balança; os dois gráficos iguais
g2(7, arp_=.5, cut=1300, hats=0, bass=.6, a0=4); g2(8, arp_=.7, cut=1800, stab_=.45, prc=1)
# 9: respiro
put(B['fx'], rise(1.96, 300, 9500), 18.0, .8); put(B['pad'], pad([50, 57, 60, 65, 69], 2.), 18, 1.6); put(B['bass'], boom(), 18, .8); C_(18, .8)
for s in range(4, 15): C_(18 + s * .125, .12 + .04 * s)
for s in range(16): put(B['stab'], arp(CH[0][ARP[s]] + 12, .3, 700 + 170 * s), st(9, s), .5, .35 * (-1) ** s); ev('arp', st(9, s), .5)
# 10–15: DEV WALLET
put(B['fx'], crash(2.8), 20, 1.15); put(B['bass'], boom(), 20, .7)
g2(10, stab_=.9, arp_=1, cut=3000, lead=.8); g2(11, stab_=.6, arp_=.6, cut=1500, prc=1); g2(12, stab_=.6, arp_=.6, cut=1500, prc=1)
put(B['fx'], crash(), 26, .9); g2(13, stab_=.8, arp_=1, cut=3000, lead=1, prc=1); g2(14, stab_=.8, arp_=1, cut=3000, lead=1, prc=1); g2(15, stab_=.8, arp_=1, cut=3300, lead=1, prc=1)
for s in (13, 14, 15): C_(st(15, s), .3)
# 16–17: a máquina que separa
put(B['fx'], crash(), 32, .7); g2(16, clap_=0, arp_=.9, cut=1500, prc=1, hats=0); g2(17, arp_=.9, cut=2300, prc=1)
# 18–19: a maré sobe
put(B['fx'], rise(3.7, 220, 10500), 36.0, .9); put(B['pad'], pad([46, 57, 62, 65, 69], 1.9), 36, 1.5); put(B['pad'], pad([45, 57, 60, 64, 69], 1.8), 38, 1.6); put(B['bass'], boom(), 36, .6)
for s in range(30): put(B['stab'], arp(CH[2 + s // 16][ARP[s % 16]] + 12, .3, 700 + 100 * s), 36 + s * .125 + (SW if s % 2 else 0), .55, .35 * (-1) ** s); ev('arp', 36 + s * .125, .6)
for q in range(6): K_(36 + q * .5, .85)
for s in range(8, 28): C_(36 + s * .125, .1 + .022 * s) if s % 2 == 0 or s > 18 else None
# 20–22: convite
put(B['fx'], crash(2.8), 40, 1.2); put(B['bass'], boom(), 40, .7)
g2(20, stab_=.9, arp_=1, cut=3200, lead=1, prc=1); g2(21, stab_=.9, arp_=1, cut=3200, lead=1, prc=1); g2(22, stab_=.9, arp_=1, cut=3200, lead=1, prc=1, last=14)
K_(46, 1.); C_(46, 1.); put(B['fx'], crash(2.), 46, 1.2); put(B['bass'], boom(), 46, 1.); put(B['stab'], stab([62, 65, 69, 72, 76], .7, 3600), 46, 1.4); put(B['lead'], pluck(86, 1.2), 46, .8); ev('stab', 46); ev('bass', 46, 38)
SFX = [['swoosh', 6.05, 1], ['tick', 9, 1], ['tick', 10, 1], ['tick', 11, 1], ['token', 27.0, 1], ['token', 29.0, 1], ['token', 31.0, 1], ['chime', 42, 1]]
