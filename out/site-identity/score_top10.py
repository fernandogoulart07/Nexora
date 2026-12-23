"""Trilha do KING OF THE HILL (top10.js): "barroco arcade", 120 BPM, 48 batidas. Cravo e cordas em círculo de quintas + batida quebrada e baixo digital. Reaproveita os instrumentos e a sala do score.py.
NXV_WORK=… python3 score_top10.py barroco → $NXV_WORK/mix-barroco.wav"""
import os
S = open(os.path.dirname(os.path.abspath(__file__)) + '/score.py').read()
exec(S[S.index('import os, random'):S.index("if ST == 'aaa'")].replace("B, DUR = 48000, .625, 30", "B, DUR = 48000, .5, 24"))
MONTA_FIM = 48
PROG.update(vln=(0, 40), str=(0, 48), cell=(0, 42), harpsi=(0, 6), pizz=(0, 45), brass=(0, 61), timp=(0, 47), choir=(0, 52), cym=(128, 48), kit=(128, 0), glock=(0, 9))
def arp(p, b0, l, c, v, up=12):                                                                   # semicolcheias de cravo/violino
    x = c + [c[0] + 12]
    for i in range(int(l * 4)): note(p, b0 + i / 4, x[[0, 1, 2, 3, 2, 1, 2, 1][i % 8]] + up, .22, v + (14 if i % 4 == 0 else 0))
Dm, Gm, Cc, F, Bb, Em, A, D_ = [62, 65, 69], [62, 67, 70], [60, 64, 67], [60, 65, 69], [62, 65, 70], [58, 64, 67], [61, 64, 69], [62, 66, 69]
# 0–4: os dez tokens caem, do 10 ao 1 (uma nota do cravo por queda, .2 batida); 4: a pancada
arp('harpsi', 0, 3.75, Dm, 62); ch('cell', 0, [38, 50], 3.7, 74); ch('str', 0, [57, 62, 65], 3.7, 60)
for i in range(10): note('glock', .55 + i * .2, [62, 65, 69, 74, 77, 81, 86, 89, 93, 98][i], .5, 64 + i * 4); note('pizz', .55 + i * .2, [50, 53, 57, 62, 65, 69, 74, 77, 81, 86][i], .3, 84)
for k in range(8): note('timp', 2.75 + k / 8, 45, .1, 50 + k * 7)
ch('brass', 4, [50, 57, 61, 64, 69], 1.2, 116); ch('str', 4, [45, 57, 61, 64, 69, 73], 1.4, 112); note('timp', 4, 45, 2, 118); note('cym', 4, 49, 3, 108)
for i in range(4, 14): note('pizz', 4 + i / 4, [57, 69, 61, 69][i % 4], .2, 70 + i * 2)
# 12–28: círculo de quintas, uma harmonia a cada 2 batidas
PRG = [(Dm, 38), (Gm, 43), (Cc, 36), (F, 41), (Bb, 34), (Em, 40), (A, 33), (A, 33)]
MEL = [[81, 77, 74, 77, 81, 86, 84, 82], [82, 79, 74, 79, 82, 86, 84, 82], [79, 76, 72, 76, 79, 84, 82, 81], [81, 77, 72, 77, 81, 84, 82, 81], [82, 77, 74, 77, 82, 86, 84, 82], [79, 76, 70, 76, 79, 82, 81, 79], [81, 76, 73, 76, 81, 85, 88, 85], [81, 85, 88, 93, 91, 88, 85, 81]]
for j, (c, r) in enumerate(PRG):
    b = 12 + 2 * j; arp('harpsi', b, 2, c, 72, 0); ch('str', b, [n for n in c], 1.95, 82)
    for i, n in enumerate(MEL[j]): note('vln', b + i / 4, n, .23, 100 + (14 if i % 4 == 0 else 0)); j >= 4 and note('str', b + i / 4, n - 12, .22, 84)
    for i in range(8): note('cell', b + i / 4, r + (12 if i % 4 in (0, 2) else 19 if i % 4 == 1 else 24), .2, 96 if i % 4 == 0 else 78)
    j >= 4 and ch('choir', b, c, 1.95, 78)
for g in (14, 16.5, 19, 21.5, 24, 26.5): c, r = PRG[int((g - 12) // 2)]; ch('brass', g, [n - 12 for n in c] + c, .45, 112); note('timp', g, 45, 1, 108); note('cym', g, 55, 1, 92)
for i in range(12 * 4, 28 * 4):                                                                  # batida quebrada
    b = i / 4; d = i % 16; d in (0, 3, 6, 10) and note('kit', b, 36, .2, 118); d in (4, 12) and note('kit', b, 38, .2, 118); d in (7, 9, 15) and note('kit', b, 38, .1, 58); note('kit', b, 42, .1, 84 if i % 2 == 0 else 58)
for k in range(8): note('kit', 27 + k / 8, 38, .1, 60 + 7 * k)
# 28–32: ENTROU / SAIU / ENTROU / SAIU, só pancadas: aguda e grave
for n in range(4):
    b = 28 + n; inn = n % 2 == 0; ch('brass', b, [62, 69, 74] if inn else [44, 50, 56], .5, 118); ch('str', b, [74, 77, 81, 86] if inn else [44, 50, 56, 62], .5, 118); note('timp', b, 50 if inn else 44, .8, 116); note('kit', b, 36, .2, 120); note('kit', b + .5, 38, .2, 100)
    for i in range(3): note('harpsi', b + .25 + i / 4, ([86, 89, 93] if inn else [80, 77, 74])[i], .2, 92)
# 32–36: 14 mudanças / 63 minutos; 36–42: respiro, a assinatura no violino; 42: ré maior
for b, l, c, r in [(32, 1.5, Bb, 34), (33.5, 1, Cc, 36), (34.5, 1.5, A, 33)]: ch('brass', b, [n - 12 for n in c] + c, l * .9, 112); ch('str', b, c + [n + 12 for n in c], l, 104); ch('choir', b, c, l, 92); note('timp', b, r + 12, 1, 114); note('cym', b, 49, 2, 100); arp('harpsi', b, l, c, 78, 12)
for i in range(128, 144): b = i / 4; i % 4 == 0 and note('kit', b, 36, .2, 112); i % 8 == 4 and note('kit', b, 38, .2, 112); i % 2 == 0 and note('kit', b, 42, .1, 76)
for b, l, c, r in [(36, 2, Dm, 38), (38, 2, Bb, 34), (40, 2, A, 33)]: ch('str', b, c, l, 66); note('cell', b, r + 12, l, 72); arp('harpsi', b, l, c, 58, 12)
for b, n, l in [(36.5, 69, .5), (37, 74, .25), (37.25, 76, .25), (37.5, 77, .5), (38, 81, 2), (40, 85, .5), (40.5, 88, .5), (41, 91, .8)]: note('vln', b, n, l, 92)
for i in range(152, 168): note('pizz', i / 4, [57, 61, 64, 69][i % 4], .2, 54 + 3 * (i - 152)); 
for k in range(8): note('timp', 41 + k / 8, 45, .1, 56 + 7 * k)
ch('brass', 42, [50, 57, 62, 66, 69], 2.4, 116); ch('str', 42, [38, 50, 62, 66, 69, 74, 78], 4.5, 108); ch('choir', 42, D_, 4.5, 96); note('timp', 42, 50, 2, 120); note('cym', 42, 49, 4, 110); note('timp', 44.5, 50, 2, 104)
for b, n, l in [(42, 81, .5), (42.5, 86, .5), (43, 88, .5), (43.5, 90, 1), (44.5, 93, 3)]: note('vln', b, n, l, 108); note('glock', b, n, l, 76); note('harpsi', b, n - 12, l, 90)
band(dict(vln=(-20.5, .12, .45), str=(-23, -.1, .5), cell=(-22, .2, .25), harpsi=(-23.5, -.4, .35), pizz=(-23, .3, .4), brass=(-21.5, .2, .4), timp=(-21.5, .05, .4), choir=(-25, 0, .65), cym=(-25, .1, .4), kit=(-19.5, 0, .1), glock=(-28, .3, .5)))
for j, (c, r) in enumerate(PRG):
    for i in range(8): b = 12 + 2 * j + i / 4; put(osc('saw', hz(r + (12 if i % 4 == 2 else 0)), .10, dec=5, lp=1400, det=.004), b * B, .17); put(osc('pulse', hz(c[i % 3] + 24), .06, .25, dec=16, lp=5200), b * B, .04, .5 if i % 2 else -.5, .3)
i0, i1, i2 = (int(x * B * SR) for x in (12, 16, 8)); e = np.interp(np.arange(i1 - i0) / SR, [0, .05, 1.85, 1.97, 2], [0, 1, 1, 0, 0])[:, None]      # rebobinar = os 4 tempos seguintes ao contrário
dry[i2:i0] += bq(dry[i0:i1][::-1], 'highpass', 160) * .8 * e; send[i2:i0] += dry[i0:i1][::-1] * .15 * e
F_ = S[S.index('def sf('):S.index("A = [('swell'")]; G_ = S[S.index('def hall('):S.index("print([(a, b, 'música'")]
music_dry, music_send = dry, send; dry, send = np.zeros((N, 2)), np.zeros((N, 2)); gate = np.interp(t / B, [0, 3.80, 3.86, 3.985, 3.99, 11.8, 11.86, 11.985, 11.99, 41.88, 41.93, 41.985, 41.99, 48], [1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1])[:, None]
exec(F_); GO = (14, 16.5, 19, 21.5, 24, 26.5)
A = [('swell', 0, -4), ('pulse', 4, 0), ('rev', 8, -2), ('swoosh', 8, -3), ('swoosh', 11.4, -3), ('pulse', 32, -2), ('token', 33.5, -2), ('chime', 37.8, -3), ('pulse', 42, -2), ('chime', 42, -4)]
for g in GO: A += [('swoosh', g - 1.1, -5), ('token', g + .1, -4), ('wallet', g + 1.0, -3)]
for n in range(4): A += [('wallet' if n % 2 == 0 else 'swoosh', 28 + n, 0)]
for i in range(10): A += [('tick', .55 + i * .2, 5)]
[sf(*a, .1) for a in A]
put(rise(1.6 * B * 2, 260, 4200), .6 * B, .16, 0, .2)
for b, g in ((4, .6), (12, .5), (32, .45), (42, .5)): put(boom(1.9, 110, 32, 2.8), b * B, g); put(nz(1.8, 'lowpass', 900, 2.6), b * B, g * .45, 0, .3)
for g in GO: put(boom(.8, 120, 40, 6), g * B, .3)
exec(G_.replace("x[:, c]", "x[:, c]").replace('int(12 * B * SR):int(26 * B * SR)', 'int(12 * B * SR):int(28 * B * SR)').replace("ST == 'aaa'", 'True').replace('2.4 if True', '1.7 if True'))
print([(a, b, 'mus', seg(mu * gate, a, b), 'fx', seg(fx, a, b)) for a, b in zip([0, 4, 8, 12, 28, 32, 36, 42], [3.8, 8, 11.8, 28, 32, 36, 41.8, 46])])
