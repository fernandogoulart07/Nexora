"""Trilha do KING OF THE HILL (koth.js e koth16.js): a mesma música em duas roupas, 96 BPM, 62 batidas = 38,75 s.
NXV_WORK=… python3 score_koth.py hd|16bit → mix-hd.wav (piano, cordas e batida calma) · mix-16bit.wav (amostras em 16 kHz e eco, som de console dos anos 90)"""
import os
S = open(os.path.dirname(os.path.abspath(__file__)) + '/score.py').read()
exec(S[S.index('import os, random'):S.index("if ST == 'aaa'")].replace("B, DUR = 48000, .625, 30", "B, DUR = 48000, .625, 38.75").replace('N = DUR * SR', 'N = int(DUR * SR)').replace('.reshape(-1, SR // 10)', '[:len(x) // 4800 * 4800].reshape(-1, 4800)'))
S16 = ST == '16bit'
PRG = [(0, 4, 38, [57, 62, 65]), (4, 4, 34, [58, 62, 65]), (8, 4, 33, [57, 61, 64]), (12, 4, 38, [57, 62, 65]), (16, 4, 38, [57, 62, 65]), (20, 4, 34, [58, 62, 65]), (24, 4, 41, [57, 60, 65]), (28, 4, 36, [55, 60, 64]), (32, 4, 31, [58, 62, 67]), (36, 4, 34, [58, 62, 65]),
       (40, 2, 36, [60, 64, 67]), (42, 2, 33, [61, 64, 69]), (44, 3, 38, [57, 62, 65]), (47, 3, 34, [58, 62, 65]), (50, 2, 41, [57, 60, 65]), (52, 2, 36, [55, 60, 64]), (54, 1.5, 34, [58, 62, 65]), (55.5, 1.5, 33, [57, 61, 64]), (57, 5, 38, [57, 62, 66])]
at = lambda b: next(c for c in PRG[::-1] if b >= c[0])
MEL = [(0.5, 69, .5), (1, 74, .5), (1.5, 76, .5), (2, 77, 1.5), (3.5, 76, .5), (4, 74, 1.5), (5.5, 70, .5), (6, 74, 1.5),
       (16, 69, .5), (16.5, 74, .5), (17, 76, .5), (17.5, 77, 1.5), (19, 81, 1), (20, 82, 1), (21, 81, .5), (21.5, 77, .5), (22, 74, 2), (24, 72, .5), (24.5, 77, .5), (25, 79, .5), (25.5, 81, 1.5), (27, 84, 1), (28, 79, 1.5), (29.5, 76, .5), (30, 72, 2),
       (32, 74, .5), (32.5, 79, .5), (33, 81, .5), (33.5, 82, 1.5), (35, 86, 1), (36, 86, 1), (37, 84, .5), (37.5, 82, .5), (38, 77, 2), (40, 79, .5), (40.5, 84, .5), (41, 88, 1), (42, 85, 1), (43, 81, 1),
       (44, 86, 1.5), (45.5, 84, .5), (46, 81, 1), (47, 82, 1.5), (48.5, 81, .5), (49, 77, 1), (50.5, 72, .5), (51, 77, 1), (52, 79, 1), (53, 76, 1), (54, 77, .75), (54.75, 74, .75), (55.5, 73, .75), (56.25, 76, .7), (57, 69, .5), (57.5, 74, .5), (58, 76, .5), (58.5, 78, .75), (59.25, 81, 2.5)]
if S16: PROG.update(lead=(0, 80), fl=(0, 73), str=(0, 48), bass=(0, 36), harp=(0, 46), mar=(0, 12), brass=(0, 62), kit=(128, 0), orch=(0, 55))
else: PROG.update(lead=(0, 0), fl=(0, 11), str=(0, 48), bass=(0, 38), harp=(0, 46), mar=(0, 12), brass=(0, 60), kit=(128, 25), cel=(0, 42), choir=(0, 52))
full = lambda b: 16 <= b < 44 or 44 <= b < 50
for b0, l, r, c in PRG:
    ch('str', b0, c + ([c[0] + 12] if not S16 else []), l * .98, 74 if b0 >= 16 else 62)
    if not S16: note('cel', b0, r + 12, l * .98, 74); b0 >= 24 and ch('choir', b0, c, l * .98, 58)
    k = 4 if S16 else 2
    for i in range(int(l * k)):
        b = b0 + i / k; x = c + [c[0] + 12, c[1] + 12]; 12 <= b < 16 or note('harp', b, x[[0, 1, 2, 3, 4, 3, 2, 1][i % 8]] + (12 if S16 else 0), .6, 62 if b < 57 else 54)
    if b0 >= 16 and b0 < 57:
        for i in range(int(l * 2)):
            b = b0 + i / 2
            if S16: note('bass', b, r + (12 if r < 33 else 0) + (12 if i % 4 == 3 else 7 if i % 4 == 2 and i % 8 != 2 else 0), .4, 106)
            elif i % 4 in (0, 3): note('bass', b, r + (12 if r < 33 else 0), 1.2 if i % 4 == 0 else .45, 88)
for b, n, l in MEL: note('lead', b, n, l, 92 if S16 else 84, .004 if S16 else .012); b >= 32 and note('fl', b, n + (0 if S16 else 12), l, 78 if S16 else 60)
ch('brass', 8, [45, 57, 61, 64, 69], 1.6, 108); ch('str', 8, [57, 61, 64, 69, 73], 3.6, 92); note('harp', 9, 81, 1, 80); note('harp', 10, 76, 1, 74); note('harp', 11, 73, 1, 68)
for n in range(7): g = 16 + 4 * n; note('mar', g, 74, .3, 84); note('mar', g + .25, 69, .3, 76); note('mar', g + 2.2, 81, .3, 84); note('mar', g + 2.45, 86, .4, 88)                         # sai / entra
for i in range(16 * 4, 50 * 4):
    b = i / 4; d = i % 16
    if S16: d in (0, 6, 8) and note('kit', b, 36, .2, 112); d in (4, 12) and note('kit', b, 38, .2, 112); i % 2 == 0 and note('kit', b, 42, .1, 74 if i % 4 else 92); d == 14 and note('kit', b, 46, .2, 70)
    else: d in (0, 7, 8) and note('kit', b, 36, .2, 96 if d != 7 else 60); d in (4, 12) and note('kit', b, 37 if b < 32 else 38, .2, 84); i % 2 == 0 and note('kit', b, 42, .1, 50 if i % 4 else 66)
for b in (8, 16, 32, 44, 57): note('kit', b, 49, 3, 96 if S16 else 74)
for k in range(8): note('kit', 43 + k / 8, 38 if S16 else 41, .1, 50 + 6 * k); note('kit', 15 + k / 8, 38 if S16 else 41, .1, 40 + 6 * k)
ch('brass', 57, [50, 57, 62, 66, 69], 2, 104); ch('brass', 44, [50, 57, 62, 65], 1.2, 96); note('bass', 57, 38, 3, 96)
if S16: ch('orch', 57, [62], .6, 100); ch('orch', 8, [57], .6, 104)
band(dict(lead=(-22, .1, .3), fl=(-25, -.2, .35), str=(-25, 0, .4), bass=(-20.5, 0, .05), harp=(-26, -.35, .35), mar=(-26, .35, .3), brass=(-24, .2, .3), kit=(-20, 0, .1), orch=(-24, 0, .3)) if S16 else
     dict(lead=(-21, -.1, .35), fl=(-31, .3, .5), str=(-24, .05, .5), bass=(-21, 0, .03), harp=(-28, -.35, .5), mar=(-28, .35, .4), brass=(-25, .2, .45), kit=(-22.5, 0, .1), cel=(-25, .15, .3), choir=(-29, 0, .6)))
i0, i1, i2 = (int(x * B * SR) for x in (16, 18, 12.4)); e = np.interp(np.arange(i1 - i0) / SR, [0, .08, 1.1, 1.25], [0, 1, 1, 0])[:, None]; dry[i2:i2 + i1 - i0] += dry[i0:i1][::-1] * .6 * e   # rebobinar
if S16: # console: 16 kHz, 12 bits e o eco do chip
    from scipy.signal import resample_poly as rp
    y = rp(bq(dry, 'lowpass', 7000), 1, 3, axis=0); y = np.round(y * 1024) / 1024; y = rp(y, 3, 1, axis=0)[:N]; dry = np.pad(y, ((0, N - len(y)), (0, 0))); d = int(.21 * SR); w = bq(dry, 'lowpass', 3200)
    for k in range(1, 5): dry[d * k:] += w[:-d * k][:, ::(-1) ** k] * .30 * .55 ** (k - 1)
    send *= .25
F_ = S[S.index('def sf('):S.index("A = [('swell'")]; G_ = S[S.index('def hall('):S.index("print([(a, b, 'música'")]
music_dry, music_send = dry, send; dry, send = np.zeros((N, 2)), np.zeros((N, 2)); gate = np.interp(t / B, [0, 7.7, 7.78, 7.98, 7.99, 62], [1, 1, 0, 0, 1, 1])[:, None]; exec(F_)
A = [('pulse', 8, -2), ('rev', 12.3, -4), ('pulse', 44, -5), ('chime', 57, -5), ('swell', 0, -8)] + [('tick', .75 + i * .42, 3) for i in range(10)]
for n in range(7): g = 16 + 4 * n; A += [('swoosh', g + .45, -5), ('wallet', g + 2.2, -4)]
if not S16: [sf(*a, .1) for a in A]; put(boom(1.8, 100, 32, 3), 8 * B, .4); put(boom(1.8, 100, 32, 3), 57 * B, .3)
else:                                                                                                    # pulo, chegada, queda e a letrinha da caixa de diálogo
    def sweep(f0, f1, d, g, b, pan=0, duty=.5): n = int(d * SR); q = np.linspace(0, 1, n); ph = np.cumsum(f0 * (f1 / f0) ** q) / SR; put(bq(np.where(ph % 1 < duty, 1., -1.), 'lowpass', 6000) * np.minimum(1, (1 - q) * 6), b * B, g, pan, .1)
    for i in range(10): sweep(300 + i * 50, 700 + i * 60, .09, .06, .75 + i * .42, -.3)
    for n in range(7):
        g = 16 + 4 * n; sweep(620, 170, .30, .08, g + .45); sweep(260, 900, .28, .07, g + 1.42); [put(osc('pulse', hz(m), .07 if j == 0 else .3, .5, dec=5), (g + 2.2 + j * .12) * B, .08, -.2, .2) for j, m in enumerate((83, 88))]
        for a, b1 in ((g, g + .75), (g + 1.35, g + 2.05)):
            for x in np.arange(a, b1, .1): put(osc('pulse', 760, .018, .25), x * B, .022, .3)
    for x in np.arange(.9, 3.6, .13): put(osc('pulse', 760, .018, .25), x * B, .022, .3)
    for x in list(np.arange(44.3, 45, .08)) + list(np.arange(45.2, 45.9, .08)) + [46.1, 46.3, 46.5, 46.7, 46.9]: put(osc('pulse', 1180, .025, .25), x * B, .05, 0)
    put(boom(1.2, 130, 40, 5), 8 * B, .4); put(nz(.5, 'lowpass', 2500, 7), 8 * B, .25)
exec(G_.replace('int(12 * B * SR):int(26 * B * SR)', 'int(16 * B * SR):int(44 * B * SR)').replace("ST == 'aaa'", 'not S16').replace('* .16 / lv', '* .16 / lv'))
print([(a, b, 'mus', seg(mu * gate, a, b), 'fx', seg(fx, a, b)) for a, b in zip([0, 4, 8, 12, 16, 30, 44, 50, 57], [4, 7.7, 12, 16, 30, 44, 50, 57, 60])])
