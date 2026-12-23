"""Trilha do SELECT YOUR SMART WALLET (film.js): "arcade de luta", 120 BPM, 56 batidas = 28 s. Instrumentos, sala e acabamento do ../site-identity/score.py.
NXV_WORK=… python3 score_fight.py luta → $NXV_WORK/mix-luta.wav (antes: node ../site-identity/render_sfx.js tick blip swell chime rev pulse token wallet swoosh)"""
import os
Q = os.path.dirname(os.path.abspath(__file__)) + '/../site-identity/score.py'; S = open(Q).read(); __file__ = Q
exec(S[S.index('import os, random'):S.index("if ST == 'aaa'")].replace("B, DUR = 48000, .625, 30", "B, DUR = 48000, .5, 28"))
PROG.update(gtr=(0, 30), gt2=(0, 29), lead=(0, 81), bass=(0, 34), brass=(0, 61), str=(0, 48), timp=(0, 47), choir=(0, 52), cym=(128, 48), kit=(128, 16), glock=(0, 9), taiko=(0, 116))
def pw(b, r, l, v=108): ch('gtr', b, [r, r + 7, r + 12], l, v); ch('gt2', b, [r, r + 7, r + 12], l, v - 8)
def drums(a, b, busy=1):
    for i in range(int(a * 4), int(b * 4)):
        q = i / 4; d = i % 16; d in ((0, 3, 6, 8, 11) if busy else (0, 8)) and note('kit', q, 36, .2, 120); d in (4, 12) and note('kit', q, 38, .2, 122); busy and d in (7, 15) and note('kit', q, 38, .1, 56); note('kit', q, 42, .1, 92 if i % 2 == 0 else 58); d == 14 and note('kit', q, 46, .2, 84)
def fill(b, n=8):
    for k in range(n): note('kit', b + k / 8, [38, 48, 47, 45][k * 4 // n], .1, 78 + 5 * k)
def hit(b, c, l=1, v=118): ch('brass', b, c, l, v); ch('str', b, [n + 12 for n in c], l, v - 6); note('timp', b, 45, 1.5, 116); note('cym', b, 49, 3, 106); note('taiko', b, 40, 1, 120)
RIFF = [(0, 38), (.5, 38), (.75, 38), (1, 41), (1.5, 38), (1.75, 38), (2, 43), (2.5, 41), (3, 36), (3.5, 38)]
def riff(b, tr=0, v=106):
    for q, n in RIFF: pw(b + q, n + tr, .22 if q % 1 else .42, v); note('bass', b + q, n - 12 + tr if n - 12 + tr > 27 else n + tr, .4, 112)
def mel(b, L, v=108): [(note('lead', b + q, n, l, v), note('brass', b + q, n - 12, l, v - 18)) for q, n, l in L]
SIG = [(0, 69, .5), (.5, 74, .25), (.75, 76, .25), (1, 77, .5), (1.5, 81, 1.4)]                               # a assinatura da NEXORA
# 0–4 título: escuro, duas pancadas, riff
ch('str', 0, [38, 50, 57], 1, 60); [note('timp', k / 8, 38, .1, 40 + 9 * k) for k in range(8)]; hit(1, [50, 57, 62], .9); hit(2, [50, 57, 62, 65], 1); pw(1, 38, .8); pw(2, 38, .9); fill(3)
# 4–16 seleção: groove que cresce, uma pancada por carteira
drums(4, 15.5)
for j, tr in enumerate((0, -2, 3)): riff(4 + 4 * j, tr, 92 + 6 * j)
for b, c in ((4, [50, 57, 62]), (6, [50, 57, 65]), (8, [48, 55, 60]), (10, [48, 55, 64]), (12, [53, 60, 65, 69])): ch('brass', b, c, .3, 108); note('cym', b, 55, 1, 84)
mel(12, SIG); hit(14, [50, 57, 62, 66, 69], 1.2); [note('glock', 14 + i / 8, n, .4, 90) for i, n in enumerate((74, 78, 81, 86, 90, 93))]
for i in range(32): b = 4 + i / 4; note('glock', b, [74, 77, 81, 77][i % 4] + (-2 if 8 <= b else 0), .1, 38 + i // 2)
# 16–20 VS: parada, trêmulo e coro
hit(16, [38, 50, 57], .7); hit(17, [50, 56, 62, 68], 2.4); pw(17, 38, 2.2); ch('choir', 17, [62, 68, 74], 2.7, 104); [note('timp', 18 + k / 8, 38 + k // 6, .1, 50 + 4 * k) for k in range(15)]; ch('str', 17, [74, 80], 2.8, 92)
# 20–24 ROUND 1 / FIGHT!
hit(20, [45, 52, 57], .8); note('taiko', 21, 40, 1, 110); note('taiko', 21.5, 40, 1, 116); hit(22, [50, 57, 62, 69], .9); pw(22, 38, .9); drums(22, 23.5); fill(23.5, 4)
# 24–38,5 a luta: riff cheio; os golpes nas batidas 25,5 29,5 33,5 38,5; antes do último, meia batida de vazio
drums(24, 37)
for j, tr in enumerate((0, 3, -2, 0)): riff(24 + 4 * j if j < 3 else 35.9 + .1, tr, 114) if j < 3 else None
[(pw(36 + q, 38, .4, 112), note('bass', 36 + q, 38, .4, 112)) for q in (0, .5, 1)]
for b, L in ((26, [(0, 81, .5), (.5, 77, .25), (.75, 76, .25), (1, 74, 1)]), (30, [(0, 84, .5), (.5, 81, .25), (.75, 79, .25), (1, 77, 1)]), (34, SIG)): mel(b, L, 112)
for b, c in ((25.5, [50, 57, 62, 65]), (29.5, [44, 53, 56, 60]), (33.5, [48, 55, 60, 64])): hit(b, c, .4, 122)
for i in range(6): note('str', 36 + i / 4, 74 + i, .25, 88 + 5 * i); note('timp', 36.5 + i / 8, 45, .1, 70 + 7 * i)
hit(38.5, [38, 50, 57, 62, 66, 69], 3, 126); pw(38.5, 38, 2.8, 120); ch('choir', 38.5, [62, 66, 69, 74], 3.2, 112); hit(39.7, [50, 57, 62, 66], 1.6, 118)
# 42–50 vencedor em ré maior e elenco
drums(42, 49.5); MAJ = [(0, 81, .5), (.5, 86, .5), (1, 88, .5), (1.5, 90, .5), (2, 93, 1.8)]
for b, r, c in ((42, 38, [62, 66, 69]), (44, 34, [62, 65, 70]), (46, 36, [60, 64, 67]), (48, 33, [61, 64, 69])): [pw(b + q, r, .4, 104) for q in (0, .75, 1.5)]; [note('bass', b + q / 2, r + (0 if r > 34 else 12) - (12 if r > 40 else 0), .4, 108) for q in range(4)]; ch('str', b, c, 1.95, 94); ch('choir', b, c, 1.95, 88)
mel(42, [(q, n - 5 if n > 90 else n, l) for q, n, l in MAJ], 110); mel(46, [(0, 79, .5), (.5, 84, .5), (1, 88, .9), (2, 85, .5), (2.5, 88, .5), (3, 91, .8)], 108); hit(42, [50, 57, 62, 66], .8); hit(46, [48, 55, 60, 64], .6); note('cym', 47.5, 55, 1, 96); fill(49.5, 4)
# 50–56 logo: a assinatura em ré maior
hit(50, [50, 57, 62, 66, 69], 2.4); pw(50, 38, 3.6, 104); ch('str', 50, [38, 50, 62, 66, 69, 74], 5, 102); ch('choir', 50, [62, 66, 69], 5, 96)
for q, n, l in MAJ: note('glock', 50.5 + q, n, l, 84); note('brass', 50.5 + q, n - 12, l + (1 if q == 2 else 0), 104)
band(dict(gtr=(-21.5, -.55, .12), gt2=(-22.5, .55, .12), lead=(-23.5, .1, .3), bass=(-20.5, 0, .02), brass=(-21, .2, .35), str=(-24.5, -.1, .5), timp=(-22, .05, .35), choir=(-25, 0, .6), cym=(-24.5, .1, .35), kit=(-17.5, 0, .1), glock=(-29, .3, .45), taiko=(-20, 0, .25)))
for i in range(24 * 4, 37 * 4): b = i / 4; put(osc('pulse', hz([62, 69, 74, 77][i % 4] + 12), .06, .25, dec=16, lp=5200), b * B, .045, .5 if i % 2 else -.5, .3)
F_ = S[S.index('def sf('):S.index("A = [('swell'")]; G_ = S[S.index('def hall('):S.index("print([(a, b, 'música'")]
music_dry, music_send = dry, send; dry, send = np.zeros((N, 2)), np.zeros((N, 2)); gate = np.interp(t / B, [0, 15.6, 15.68, 15.985, 15.99, 37.9, 37.98, 38.485, 38.49, 56], [1, 1, 0, 0, 1, 1, 0, 0, 1, 1])[:, None]; exec(F_)
A = [('swell', 0, -4), ('pulse', 1, -3), ('pulse', 2, 0), ('swoosh', 3.6, -3), ('chime', 14, -4), ('swoosh', 16, -1), ('pulse', 17, 0), ('pulse', 22, -2), ('chime', 42.3, -4), ('swoosh', 49.6, -4), ('pulse', 50, -2), ('chime', 50, -4)]
for b in (4, 6, 8, 10, 12): A += [('tick', b, 7), ('token', b + .05, -3)] + [('blip', b + .15 + .09 * k, -1) for k in range(4)]
[A.append(('tick', b, 5)) for b in (2.5, 3, 13, 13.25, 13.5, 13.75)]
[sf(*a, .1) for a in A]
def smack(b, g, big=0):                                                                      # soco: estalo + corpo grave + rabo curto
    put(nz(.09, 'bandpass', [900, 5200], 46), b * B, 1.0 * g, 0, .25); put(nz(.22, 'bandpass', [180, 900], 20), b * B, 1.1 * g, 0, .15); put(boom(.7 + big, 170, 42, 7 - 4 * big), b * B, .75 * g)
def whoosh(b, l, g, p): n = int(l * B * SR); q = np.linspace(0, 1, n); put(bq(rng.standard_normal(n), 'bandpass', [500, 2600]) * np.sin(np.pi * q) ** 2 * q * 2, (b - l) * B, g, p, .1)
for b, p in ((25.5, -.4), (29.5, .4), (33.5, -.4), (38.5, -.2)): whoosh(b, .55, .22, p); smack(b, .75 if b < 38 else 1.05, b > 38)
put(boom(2.6, 120, 30, 1.9), 38.5 * B, .6); smack(41.02, .4); put(boom(1.2, 90, 36, 4), 41.02 * B, .35)               # o K.O. e a queda no chão
put(rise(2 * B, 260, 4200), 14 * B, .14, 0, .2); put(rise(1.5 * B, 300, 5000), 36.4 * B, .2, 0, .2)
crowd = bq(rng.standard_normal((N, 2)), 'bandpass', [420, 1900]) * np.interp(t / B, [19.5, 21, 25.4, 25.7, 27, 29.4, 29.7, 31, 33.4, 33.7, 35, 37.9, 38, 38.5, 39, 42, 46, 50, 52], [0, .02, .02, .07, .025, .025, .07, .025, .025, .08, .03, .04, .008, .03, .12, .08, .05, .05, 0])[:, None] * (.75 + .25 * np.sin(t * 5.1) * np.sin(t * 2.3))[:, None]; dry += crowd
for b, g in ((2, .4), (17, .5), (22, .45), (50, .45)): put(boom(1.8, 110, 32, 2.8), b * B, g)
exec(G_.replace('int(12 * B * SR):int(26 * B * SR)', 'int(4 * B * SR):int(37 * B * SR)').replace("2.4 if ST == 'aaa' else 1.2", '1.3'))
print([(a, 'mus', seg(mu * gate, a, b), 'fx', seg(fx, a, b)) for a, b in zip([0, 4, 16, 20, 24, 38.5, 42, 50], [4, 15.5, 20, 24, 37.9, 42, 50, 54])])
