# $TIBBIR on Altcoinist, beat by beat (alt.js). Darker and drier than the other one: the bass leads.
P2 = ['Dm', 'Gm', 'Bb', 'A']
def accent(b, m, g=.24, d=.6): x = pluck(m, d, 1.3); put(mu, b * B, x, g); put(wet, b * B, x, g * .9)
def sub(b0, b1, prog=P2, g=.34):                  # a rolling bass, three sixteenths between the kicks
    for b in np.arange(b0, b1, 1.):
        r = CH[prog[int((b - b0) // 4) % len(prog)]][0]
        for i in (1, 2, 3): put(bs, (b + i * .25) * B, bass(r, .20 * B), g * (1 if i != 2 else 1.25))
def climb(b0, b1, lo, hi, g=.10): t = T((b1 - b0) * B); k = t / t[-1]; k = k ** 3 * (k * (6 * k - 15) + 10); ph = 2 * np.pi * np.cumsum(hz(lo) * (hz(hi) / hz(lo)) ** k) / SR; x = (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * (.15 + .85 * k) * np.minimum(1, t / .05) * np.minimum(1, (t[-1] - t) / .02); put(mu, b0 * B, x, g); put(wet, b0 * B, x, g * .7)
hit(0, .95, True); [K(b) for b in range(4)]; sub(0, 4, P2, .30); accent(0, 62, .3); accent(0, 74, .2); hit(2, .55); accent(2, 65, .28); accent(2, 77, .2); [put(dr, (b + .5) * B, hat(.03), .22) for b in range(4)]; rise(2.4, 4, .12)
# 4 seven letters, seven notes
hit(4, .9, True); groove(4, 8, 3, P2); sub(4, 8)
for i, m in enumerate((62, 65, 69, 74, 77, 81, 86)): accent(4 + i * .25, m, .27); put(dr, (4 + i * .25) * B, tom(80 + 9 * i, .3), .34)
hit(5.75, .6); rise(6.6, 8, .10)
# 8 the list
hit(8, .8, True); groove(8, 20, 3, P2, 4); sub(8, 20, P2[1:] + P2[:1]); whoosh(10.8, .09); sfx('chime', 8, .22)
for i, m in enumerate((69, 72, 74, 77, 81)): accent(12 + i * .5, m, .22); put(fx, (12 + i * .5) * B, tom(110, .2), .16)
rise(15.4, 17, .11); hit(17, .7, True); accent(17, 86, .22); accent(17.25, 81, .16); accent(17.5, 86, .16); rise(18.4, 20, .13)
for i in range(8): put(dr, (19 + i / 8) * B, snap(), .10 + .035 * i)
# 20 the number climbs, 24 it lands
hit(20, .7); groove(20, 30, 4, P2); sub(20, 30); climb(20, 24, 50, 86, .11); hit(24, 1.05, True); sfx('chime', 24, .32); th(24, .25, 0, 92, 2); put(mu, 24 * B, pad(CH['Gm'][1], 3 * B, 2600, 500, .01, .5), .5); th(27, .25, 0, 78, 1.2); rise(28.6, 30, .08)
# 30 it moved
hit(30, .45); groove(30, 34, 1, ['F']); whoosh(32.4, .11, 1.); hit(33.4, .6, True); accent(33.4, 81, .22)
for i in range(42): put(fx, (34 + i * .04) * B, filt(noise(.02, False, (2200, 8000)), 'high', 1700), .10 + .03 * (i % 3), -.5 + i / 42)
groove(34, 40, 2, ['Bb', 'A']); sub(36, 40, ['A']); hit(36, .65); accent(36, 76, .2); rise(38.4, 40, .11)
# 40 inside NEXORA, 46 the tap
hit(40, .55); groove(40, 48, 3, P2); sub(40, 48); whoosh(42.8, .11, 1.1); hit(44, .4); sfx('tick', 46, .9); sfx('blip', 46, .5); hit(46, .55); accent(46, 86, .22); accent(46.25, 89, .18); rise(46.4, 48, .14)
for i in range(8): put(dr, (47 + i / 8) * B, snap(), .10 + .035 * i)
# 48 the last card
hit(48, 1.05, True); groove(48, 55, 4, P2); sub(48, 55); th(48, .5, 0, 98, 2.5); put(mu, 48 * B, pad(CH['Dm'][1], 4 * B, 2400, 500, .01, .8), .55); th(52, .5, 0, 84, 2.5)
hit(56, .85, True); chord(56, 'Dm', 3, 92); put(mu, 56 * B, pad(CH['Dm'][1], 1.6 * B, 1700, 400, .01, .8), .5)
