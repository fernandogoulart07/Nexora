# The score, beat by beat (the same beats as film.js).
PR = ['Dm', 'Bb', 'Gm', 'C']
# 0 Mandy: You slept. (a quiet room, one piano) · 2 She scanned. (the band is already there)
chord(0, 'Dm', 2, 70); piano.append((0, 81, 1.0, 74)); put(mu, 0, pad(CH['Dm'][1], 2 * B, 260, 900, .01, .6), .5); put(fx, 0, tom(64, 1.), .45); rise(.6, 2, .08)
hit(2, .75); th(2, .5, 0, 84, 1.8); groove(2, 7, 2, PR); put(fx, 7 * B, noise(1 * B, True, (300, 8000)), .10); K(7)
# 8 the number rolls: 1,659
hit(8, .8, True); groove(8, 15, 3, PR)
for i in range(18): put(dr, (8 + 1.8 * (1 - (1 - i / 18) ** .5)) * B, pluck(74 + (i % 5) * 2, .07), .07 * (1 - i / 30), .4 * (-1) ** i)
whoosh(11.4, .10); [put(mu, (11.4 + i * .11) * B, pluck((62, 65, 69, 72, 74, 77, 81, 84)[i], .4), .10, -.7 + .2 * i) for i in range(8)]
# 15.4 the line crosses the field: a note for the wallets it finds
rise(15, 15.6, .05); groove(15, 19, 1, PR, 7); put(fx, 15.4 * B, noise(3.2 * B, True, (400, 5000)), .06)
KP = [i for i, v in enumerate(json.load(open(HERE + '/data/day.json'))['wal']) if v[0]]; ms = (74, 77, 81, 84, 86, 89)
for c in sorted({i % 79 for i in KP}):
    u = (c + 60 / 21.4) / (78 + 120 / 21.4); k = np.linspace(0, 1, 400); s_ = k ** 3 * (k * (6 * k - 15) + 10); b = 15.4 + 3.2 * k[np.searchsorted(s_, u)]; b = round(b * 8) / 8
    put(mu, b * B, pluck(ms[c % 6], .30, .7), .075, -.8 + 1.6 * c / 78); put(wet, b * B, pluck(ms[c % 6], .30, .7), .06)
# 19 150 made the map · 22 in · 23 out
hit(19, .55); groove(19, 23, 3, PR, 11); whoosh(18.9, .08)
sfx('chime', 22, .34)
for i in range(6): x = pluck((69, 72, 76, 77, 81, 84)[i], .5, 1.1); put(mu, (22 + i * .125) * B, x, .15, -.6 + .24 * i); put(wet, (22 + i * .125) * B, x, .12)
K(23); put(fx, 23 * B, noise(1.1, False, (200, 5200)), .10); x = snap(); put(dr, 23 * B, x, .5); put(wet, 23 * B, x, .4)
# 24 1,064 tokens
hit(24, .85, True); groove(24, 29, 3, ['Bb', 'F', 'Gm', 'C'])
for i in range(18): put(dr, (24 + 1.8 * (1 - (1 - i / 18) ** .5)) * B, pluck(74 + (i % 5) * 2, .07), .07 * (1 - i / 30), .4 * (-1) ** i)
whoosh(26.9, .10); [put(mu, (27 + i * .11) * B, pluck((62, 65, 69, 72, 74, 77, 81, 84)[i], .4), .10, .7 - .2 * i) for i in range(8)]
# 29 four checks: the band stops, each one is a hit and a sweep
for i, b in enumerate((29, 30.5, 32, 33.5)):
    put(fx, b * B, noise(.75 * B, True, (600, 9000)), .13); K(b, .9); put(dr, b * B, tom((82, 76, 70, 62)[i], .7), .5); x = snap(); put(dr, b * B, x, .45); put(wet, b * B, x, .3); put(fx, (b + .75) * B, clap(), .28); put(wet, (b + .75) * B, clap(), .25)
    put(mu, b * B, pad(CH[('Dm', 'Bb', 'Gm', 'A')[i]][1][:4], 1.2 * B, 300, 1800, .02, .3), .55); put(bs, b * B, bass(CH[('Dm', 'Bb', 'Gm', 'A')[i]][0], 1.1 * B), .5)
for b in np.arange(29, 34.9, .25): put(dr, b * B, hat(.014), .11 if b % .5 else .17, .2)
rise(34.4, 36, .13)
# 36 52 passed
hit(36, 1., True); groove(36, 40, 4, ['Dm', 'Bb']); th(36, .5, 0, 92, 2); put(fx, 39 * B, noise(1 * B, True), .07)
# 40 live
hit(40, .55); groove(40, 52, 3, ['F', 'C', 'Dm', 'Bb']); whoosh(43.6, .09)
for i in range(5): x = pluck((69, 72, 77, 81, 84)[i], .6, 1.2); put(mu, (44 + i * .25) * B, x, .20, -.6 + .3 * i); put(wet, (44 + i * .25) * B, x, .18)
whoosh(48, .06); rise(50.6, 52, .10)
# 52 rejected · 56 · 58
hit(52, .8, True); put(bs, 52 * B, bass(31, 2 * B), .5); put(mu, 52 * B, pad(CH['Gm'][1][:4], 4 * B, 300, 1100, .02, .5), .5); put(fx, 53 * B, filt(noise(.7, False, (120, 1500)), 'low', 900), .16); K(53, .8)
for b in np.arange(52, 60, .5): put(dr, b * B, hat(.012), .10 if b % 1 else .17)
for b in (54, 55): K(b, .6); 
for b, n_ in ((56, 'Dm'), (58, 'A')):
    K(b); chord(b, n_, 1.8, 80); put(mu, b * B, pad(CH[n_][1][:4], 1.8 * B, 300, 1600, .02, .4), .5); put(bs, b * B, bass(CH[n_][0], 1.6 * B), .5); K(b + .35, 1.); x = clap(); put(fx, (b + .35) * B, x, .5); put(wet, (b + .35) * B, x, .4); K(b + 1, .5)
rise(58.9, 60, .10)
# 60 fifteen more · 62 four passed
hit(60, .7); groove(60, 68, 4, ['Bb', 'F'])
for i in range(4): x = pluck((74, 77, 81, 86)[i], .6, 1.2); put(mu, (62.5 + i * .5) * B, x, .24, -.6 + .4 * i); put(wet, (62.5 + i * .5) * B, x, .2)
sfx('chime', 64, .30); rise(66.6, 68, .10)
# 68 the top 10 · 72 five are new
hit(68, .8, True); groove(68, 77, 4, ['Dm', 'Bb', 'F'])
for i in range(10): put(mu, (69 + i * .2) * B, pluck(62 + (0, 3, 7, 10, 12, 15, 19, 22, 24, 27)[i], .4), .11, -.7 + .15 * i)
for i in range(5): x = pluck((74, 77, 81, 84, 89)[i], .6, 1.2); put(mu, (72 + i * .5) * B, x, .24, .6 - .3 * i); put(wet, (72 + i * .5) * B, x, .2)
put(fx, 77 * B, noise(1 * B, True, (300, 8000)), .10)
# 78 still scanning: the room again, one step at a time · 84 NEXORA
hit(78, .4); chord(78, 'Bb', 3, 84); put(mu, 78 * B, pad(CH['Bb'][1][:4], 6 * B, 220, 900, .2, .8), .4); K(79, .6); K(79.5, .6); chord(81, 'C', 2.6, 78)
for b in np.arange(80, 84, .5): put(dr, b * B, shaker(), .22, .3)
for b in (80, 81, 82, 83): K(b, .55)
rise(82, 84, .11)
hit(84, .95, True); K(84); chord(84, 'Dm', 7, 92); th(84, .5, 0, 100, 5); put(mu, 84 * B, pad(CH['Dm'][1], 6 * B, 1900, 400, .02, 1.), .60)
for b in (86, 87, 88): K(b, .5)
put(dr, 87 * B, snap(), .35); put(wet, 87 * B, snap(), .3)
