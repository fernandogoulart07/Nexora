# Mandy is on fomo, beat by beat (fomo.js). It starts at full stride: she is there on the first hit.
def accent(b, m, g=.24, d=.6): x = pluck(m, d, 1.2); put(mu, b * B, x, g); put(wet, b * B, x, g * .9)
def climb(b0, b1, lo, hi, g=.10):                 # the line of the chart: a tone that rises as the number does
    t = T((b1 - b0) * B); k = t / t[-1]; k = k ** 3 * (k * (6 * k - 15) + 10); f = hz(lo) * (hz(hi) / hz(lo)) ** k; ph = 2 * np.pi * np.cumsum(f) / SR; x = (np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * (.15 + .85 * k) * np.minimum(1, t / .05) * np.minimum(1, (t[-1] - t) / .02); put(mu, b0 * B, x, g); put(wet, b0 * B, x, g * .7)
hit(0, .75); groove(0, 4, 2); th(0, .25, 0, 84, 1.6); accent(2, 74); accent(2.5, 77); rise(2.4, 4, .12)
hit(4, 1.0, True); groove(4, 16, 4); th(4, .5, 0, 80, 2); put(mu, 4 * B, pad(CH['Dm'][1], 3.5 * B, 2600, 500, .01, .5), .5); whoosh(7.6, .12, .8); hit(9, .30); sfx('chime', 10, .32); accent(12, 81, .2); accent(12.5, 77, .16); rise(14, 16, .10)
# 16 rare, and real: two hits and a lot of air
hit(16, .9, True); put(mu, 16 * B, pad(CH['Bb'][1], 2 * B, 300, 1100, .1, .5), .5); hit(18, .9, True); put(mu, 18 * B, pad(CH['C'][1], 2 * B, 300, 2400, .1, .3), .55); chord(16, 'Bb', 2, 70); chord(18, 'C', 2, 78); rise(18, 20, .16)
for i in range(8): put(dr, (19 + i / 8) * B, snap(), .10 + .035 * i)
# 20 three runs: the tone climbs with the line, the hit is the peak
groove(20, 36, 4, ['Dm', 'Bb', 'F', 'C']); hit(20, .5); climb(20, 23.5, 50, 86); hit(23.5, .95, True); sfx('chime', 23.5, .28)
for b in (28, 32): hit(b, .45); climb(b, b + 2, 53, 86, .10); hit(b + 2, .85, True); sfx('chime', b + 2, .24)
for b in (24, 30.5, 34.5):
    for i in range(6): accent(b + i * .25, (86, 81, 77, 81, 84, 89)[i], .13, .4)
rise(34.6, 36, .10)
# 36 most never do
hit(36, .7, True); put(mu, 36 * B, pad(CH['Gm'][1][:4], 2 * B, 260, 900, .1, .4), .5); chord(36, 'Gm', 2, 66); hit(38, .5); groove(38, 40, 2, ['A']); rise(38.4, 40, .10)
# 40 the night: a clock under the band, one step more every four beats
groove(40, 44, 1); groove(44, 48, 2, PR, 4); groove(48, 52, 3, PR, 8); groove(52, 56, 4, PR, 12); hit(40, .5)
for b in np.arange(40, 56, .25): put(dr, b * B, hat(.010), .11 if b % 1 else .19, .35)
for b in (43.3, 47.3, 51.3): whoosh(b + .1, .10, .8); [put(fx, (b + i / 12) * B, hat(.008), .10 + .02 * i, -.3) for i in range(8)]
for b in (44, 48, 52): hit(b, .4); accent(b, 69 + (b - 44), .2)
rise(54, 56, .12)
# 56 until she finds it
hit(56, .55); groove(56, 61, 2, ['Bb', 'C'])
for i in range(16): put(mu, (57 + i * .25) * B, pluck((62, 65, 69, 74, 72, 69, 65, 77)[i % 8] + 12, .3), .075, -.9 + 1.8 * i / 15)
whoosh(61, .10, 1.2); hit(62, .7, True); accent(61.5, 86, .22, 1.2); put(mu, 61.5 * B, pad((62, 69, 74, 81), 2.4 * B, 500, 3600, .5, .15), .55); put(dr, 63 * B, tom(58, .7), .7); rise(61.6, 64, .19)
for i in range(8): put(dr, (63 + i / 8) * B, snap(), .10 + .04 * i)
# 64 follow the hunt
hit(64, 1.05, True); groove(64, 71, 4); th(64, .5, 0, 98, 2.5); put(mu, 64 * B, pad(CH['Dm'][1], 5 * B, 2400, 500, .01, .8), .55); hit(67, .3); th(68, .5, 0, 84, 2.5); sfx('chime', 66, .26)
hit(72, .85, True); chord(72, 'Dm', 3, 92); put(mu, 72 * B, pad(CH['Dm'][1], 1.6 * B, 1700, 400, .01, .8), .5)
