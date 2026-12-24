# The score, beat by beat (the same beats as anim.js).
# 0 Paste. Scan. Know. (one hit each, one beat of nothing) → NEXORA
for b, m in ((0, 50), (1, 53), (2, 57)): K(b); put(dr, b * B, snap(), .7); put(wet, b * B, snap(), .45); put(mu, b * B, pluck(m + 12, .5), .30); put(wet, b * B, pluck(m + 12, .5), .2); put(bs, b * B, bass(m - 12, .22), .5)
rise(2.6, 4, .07); hit(4, .8); chord(4, 'Dm', 4, 60); put(mu, 4 * B, pad(CH['Dm'][1], 4 * B, 300, 1500, .3, .6), .40); th(4, .5, 0, 74, 2)
# 8 the queue, now faster
groove(8, 16, 2); whoosh(8, .06)
for i in range(16): put(dr, (12 + i * .25) * B, hat(.02), .06 + .010 * i, .4 * (-1) ** i)
for i in range(5): x = pluck((62, 65, 69, 72, 77)[i] + 12, .5); put(mu, (12.5 + i * .5) * B, x, .20, -.6 + .3 * i); put(wet, (12.5 + i * .5) * B, x, .16)
whoosh(11, .16, .7); rise(14, 16, .09)
# 16 the field: locked (half the band), 21 unlocked (all of it)
hit(16, .45); whoosh(16, .07); groove(16, 21, 1)
for i in range(9): put(dr, (18 + i * .25) * B, pluck(74 + (i % 5) * 2, .08), .05)
sfx('chime', 21, .40); hit(21, .35); th(21, .25, 0, 66, 1.4); groove(21, 40, 2, PR, 5)
for b0 in (24, 32):
    for i in range(21): put(fx, (b0 + 2 * i / 21) * B, filt(noise(.03, False, (1800, 7000)), 'high', 1500), .09 + .03 * (i % 3), .2)
for b in (27, 35): x = snap(); put(fx, b * B, x, .5); put(wet, b * B, x, .5); whoosh(b + .5, .08)
for b in (31,): whoosh(b, .06)
rise(38, 40, .09)
# 40 live: five at once
hit(40, .5); groove(40, 60, 3)
for i in range(5): x = pluck((69, 74, 76, 77, 81)[i], .6, 1.2); put(mu, (44 + i * .5) * B, x, .22, -.6 + .3 * i); put(wet, (44 + i * .5) * B, x, .2)
whoosh(43.8, .08); whoosh(50, .08); whoosh(53, .07); hit(55, .38); rise(57, 60, .11)
# 60 the top 10; 66 a breath; 68 OVERDRIVE
hit(60, .6); groove(60, 66, 4)
for i in range(10): put(mu, (62 + i * .25) * B, pluck(62 + (0, 3, 7, 10, 12, 15, 19, 22, 24, 27)[i], .4), .12, -.7 + .15 * i)
put(fx, 66 * B, noise(2 * B, True, (300, 8000)), .13); chord(66, 'A', 1.6, 50)
hit(68, 1., True); groove(68, 84, 4); th(68, .5, 0, 80, 2); hit(74, .4); hit(80, .4)
whoosh(74, .08); whoosh(80, .08); put(fx, 83 * B, noise(1 * B, True), .07)
# the tokens drop in, one note each
for i in range(5): x = pluck((74, 77, 81, 84, 86)[i], .5, 1.1); put(mu, (74.5 + i * .5) * B, x, .20, -.6 + .3 * i); put(wet, (74.5 + i * .5) * B, x, .16)
for i in range(5): x = pluck((69, 74, 77, 81, 86)[i], .5, 1.1); put(mu, (80 + i * .25) * B, x, .18, -.6 + .3 * i); put(wet, (80 + i * .25) * B, x, .15)
# 84 colours: the band steps back, every colour has its chord
hit(84, .45); groove(84, 90, 1); put(mu, 84 * B, pad(CH['Gm'][1], 6 * B, 300, 1300, .4, .5), .3); whoosh(88, .06)
for b, n_, g in ((91, 'F', .30), (93, 'Gm', .30), (95, 'F', .36), (97, 'Gm', .30)): chord(b, n_, 2, 92); put(mu, b * B, pad(CH[n_][1], 2 * B, 300, 2400, .02, .4), g * 1.6); K(b, .8); x = snap(); put(dr, b * B, x, .3); put(wet, b * B, x, .3)
th(95, .25, 0, 70, 1.2)
for b in np.arange(91, 99, .5): put(dr, b * B, shaker(), .22)
hit(99, .85, True); put(bs, 99 * B, bass(25, 2.2 * B), .5); put(fx, 99 * B, filt(noise(1.6, False, (120, 1500)), 'low', 900), .14)
# 102 how it went out: a clock, a low note
for b in np.arange(102, 112, .5): put(dr, b * B, hat(.012), .10 if b % 1 else .17)
for b in (104, 107, 110): put(dr, b * B, tom(62, 1.1), .5); chord(b, {104: 'Dm', 107: 'Bb', 110: 'Gm'}[b], 2.6, 74); put(mu, b * B, pad(CH[{104: 'Dm', 107: 'Bb', 110: 'Gm'}[b]][1][:3], 2.6 * B, 200, 900, .3, .5), .42)
piano.append((112 * B, 81, 3 * B, 66)); piano.append((112.5 * B, 80, 2.4 * B, 56)); rise(114.5, 116, .12)
hit(116, 1.1, True); K(116); put(mu, 116 * B, pad((50, 57, 62, 65), 1.6 * B, 900, 300, .004, .8), .5)
# 120 rejected, not forgotten → the band comes back, a step at a time
groove(120, 128, 2); hit(120, .35); groove(128, 136, 3); whoosh(128, .07); rise(134, 136, .09)
# 136 the market
hit(136, .5); groove(136, 143, 4)
for i, b in enumerate((140, 141, 142)): x = pluck((69, 74, 81)[i], .7, 1.2); put(mu, b * B, x, .26); put(wet, b * B, x, .25)
for i in range(6): x = pluck((62, 65, 69, 74, 77, 81)[i] + 0, .5, 1.); put(mu, (137 + i * .25) * B, x, .16, -.75 + .3 * i); put(wet, (137 + i * .25) * B, x, .12)
put(fx, 143 * B, noise(1 * B, False, (200, 4000)), .06)
# 144 one more thing: only the piano; the hat falls on 154
chord(144, 'Dm', 4, 74); th(148, .5, 0, 82, 1.8); chord(148, 'Bb', 4, 70); put(fx, 150 * B, noise(.35, False, (900, 7000)), .07); whoosh(152, .06)
chord(152, 'F', 4, 80); put(mu, 144 * B, pad(CH['Dm'][1][:4], 16 * B, 200, 900, 2.5, 1.), .24); rise(153, 154, .06)
put(fx, 154 * B, tom(88, .5), .55); put(wet, 154 * B, tom(120, .3), .25); x = snap(); put(fx, 154 * B, x, .22); put(wet, 154 * B, x, .35); put(fx, 154.62 * B, tom(110, .25), .16)
chord(156, 'C', 4, 78); [piano.append(((156 + i * .5) * B, m, .8, 80)) for i, m in enumerate((76, 74, 72, 74))]; rise(158, 160, .09)
# 160 NEXORA
hit(160, .9, True); K(160); chord(160, 'Dm', 7, 92); th(160, .5, 0, 100, 5); put(mu, 160 * B, pad(CH['Dm'][1], 6 * B, 1900, 400, .02, 1.), .62)
for b in (162, 163, 164): K(b, .55); 
for b in (163,): put(dr, b * B, snap(), .4); put(wet, b * B, snap(), .3)
