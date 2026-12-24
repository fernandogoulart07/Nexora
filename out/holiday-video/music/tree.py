# "This tree is live." An orchestral waltz in G minor that opens into B flat when the tree stands. A beat of the picture = a bar of three.
SW = .5; ROOM = [2.8, .62, 1.15]; EQ = 'bass=g=-3:f=100:w=0.6,equalizer=f=2400:t=q:w=0.8:g=1.5,treble=g=3.5:f=6500:w=0.6'
LEV = dict(pizz=-26, cb=-29, vln=-20, vc=-26, cel=-23, glk=-28, harp=-25, hn=-25, tpt=-26, fl=-25, cho=-29, tim=-25, tub=-28, per=-26, bells=-36)   # where each player stands, in LUFS
part('pizz', 45, 1.35, .5, -.15); part('cb', 43, .95, .3, .2); part('vln', 48, .85, .6, -.2); part('vc', 48, .62, .5, .2); part('cel', 8, 1.15, .6, .25); part('glk', 9, .55, .6, .3); part('harp', 46, 1.1, .6, -.3); part('hn', 60, .72, .7, -.2); part('tpt', 56, .48, .6, .2); part('fl', 73, .55, .55, .1); part('cho', 52, .55, .8); part('tim', 47, 1.0, .5); part('tub', 14, .55, .8); part('per', 48, 1.0, .5, 0, True); part('bells', 0, .75, .4, .1, True)
c_ = lambda s: [p(x) for x in s.split()]; q = 1 / 3
CH = {'Gm': ('G2 D2', 'Bb3 D4 G4'), 'Cm': ('C2 G2', 'C4 Eb4 G4'), 'D7': ('D2 A1', 'C4 D4 F#4'), 'Eb': ('Eb2 Bb1', 'Bb3 Eb4 G4'), 'Bb': ('Bb1 F2', 'Bb3 D4 F4'), 'F': ('A1 F2', 'A3 C4 F4'), 'F7': ('F2 C2', 'A3 Eb4 F4'), 'Ebm': ('Eb2 Bb1', 'Bb3 Eb4 Gb4'), 'G7': ('B1 G2', 'B3 D4 F4')}
def oom(b, name, v=80, dbl=False):                    # one bar: bass, chord, chord
    lo, hi = CH[name]; r = p(lo.split()[int(b) % 2]); n('pizz', b, r, .3, v + 10); n('cb', b, r, .3 if not dbl else .8, v - 6); [n('pizz', b + k * q, c_(hi), .22, v - 12) for k in (1, 2)]
def bars(b, names, v=80, dbl=False): [oom(b + i, k, v, dbl) for i, k in enumerate(names.split())]
def wz(name, b, s, v=84, o=0, leg=.95): line(name, b, ' '.join(f"{w.split(':')[0]}:{float(w.split(':')[1]) * q:.5f}" for w in s.split()), v, o, leg)      # lengths in quarters of the waltz
def sl(b0, b1, v=46):
    for b in np.arange(b0, b1 - 1e-6, q): n('bells', b, 83, .1, v + (16 if abs(b - round(b)) < .01 else 0))
A = 'D5:1 G5:1 Bb5:1 A5:2 G5:1 G5:1 Eb5:1 C5:1 D5:2 F#5:1'; B2 = 'Bb5:2 D6:1 C6:2 A5:1 Bb5:1 G5:1 D5:1 Eb5:1 G5:1 Bb5:1'; B3 = 'D6:2 Bb5:1 C6:1 A5:1 F5:1 Bb5:3'
# 0 a tree in her hand: the music box is already turning
hit(0, .22, 50, 1.4); bars(0, 'Gm Gm Cm', 74); wz('cel', 0, 'D5:1 G5:1 Bb5:1 A5:2 G5:1 G5:1 Eb5:1 C5:1', 104); wz('glk', 0, 'D6:1 G6:1 Bb6:1 A6:2 G6:1 G6:1 Eb6:1 C6:1', 46); sl(0, 3)
# 3 the flakes: harp and voices, nothing on the ground
n('cho', 3, c_('D4 G4 Bb4 D5'), 2, 62); n('cho', 5, c_('D4 F#4 A4 D5'), 1.1, 66); n('per', 3, 81, 1, 60)
for i in range(18): b = 3 + i / 6; m = c_('G6 D6 Bb5 G5 D6 Bb5')[i % 6] if b < 4 else c_('G6 Eb6 C6 G5 Eb6 C6')[i % 6] if b < 5 else c_('F#6 D6 C6 A5 D6 C6')[i % 6]; n('harp', b, m - 12, .8, 66 + i); n('cel', b, m, .5, 72)
n('cb', 3, p('G1'), 1.9, 60); n('cb', 5, p('D2'), 1, 66); n('fl', 3, p('D6'), .95, 58); n('fl', 4, p('Eb6'), .95, 60); n('fl', 5, p('D6'), .9, 62)
# 6 they gather: the strings climb with them
rise(5.8, 8, .07); bars(6, 'Gm Eb', 82, True)
for i in range(12): b = 6 + i / 6; n('vln', b, c_('G4 A4 Bb4 C5 D5 Eb5 F5 G5 A5 Bb5 C6 D6')[i], .18, 64 + 4 * i); n('vc', b, c_('G3 A3 Bb3 C4 D4 Eb4 F4 G4 A4 Bb4 C5 D5')[i], .18, 60 + 4 * i)
for i in range(16): TR['harp'][5].append(((7.45 + i * .034) * B, 58 + (0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24, 28)[i], .9, 64 + 3 * i))
for i in range(8): n('tim', 7 + i / 8, p('F2'), .1, 40 + 7 * i)
# 8 the tree stands: B flat, all strings
hit(8, .55, 44, 2.4); n('per', 8, [49, 36], 1.5, 92); n('tim', 8, p('Bb1') + 12, .8, 100); bars(8, 'Bb F Gm Eb', 86, True); wz('vln', 8, B2, 96); wz('vln', 8, B2, 84, -12); wz('fl', 8, B2, 74, 0); sl(8, 13, 52)
for i, c in enumerate(('Bb3 D4 F4', 'A3 C4 F4', 'G3 Bb3 D4', 'G3 Bb3 Eb4')): n('hn', 8 + i, c_(c), .95, 74); n('vc', 8 + i, c_(c), .98, 64)
# 9.6 the garland: running eighths in the bells
for i in range(16): b = 9.667 + i / 6; n('glk', b, c_('F6 A6 C7 F7 G6 Bb6 D7 G7 Bb6 D7 Eb7 G7 F6 A6 Eb7 F7')[i], .3, 62 + i); n('cel', b, c_('F5 A5 C6 F6 G5 Bb5 D6 G6 Bb5 D6 Eb6 G6 F5 A5 Eb6 F6')[i], .3, 80)
bars(12, 'F7', 88, True); wz('vln', 12, 'C6:1 D6:1 Eb6:1', 100); wz('vln', 12, 'C5:1 D5:1 Eb5:1', 92); n('hn', 12, c_('A3 C4 Eb4'), .95, 84); rise(12, 13, .09); [n('tim', 12 + i / 8, p('F2'), .1, 50 + 7 * i) for i in range(8)]
# 13 the star: everybody. Then a bell for each of the ten.
hit(13, .75, 40, 2.8); n('per', 13, [49, 36], 2, 110); n('tim', 13, p('Bb1') + 12, 1, 112); n('tub', 13, c_('Bb4 F5'), 3, 96); bars(13, 'Bb F Gm Eb', 90, True); wz('vln', 13, 'D6:2 F6:1 C6:2 F5:1 D6:1 Bb5:1 G5:1 Eb6:1 D6:1 C6:1', 104); wz('vln', 13, 'D5:2 F5:1 C5:2 F4:1 D5:1 Bb4:1 G4:1 Eb5:1 D5:1 C5:1', 94); wz('tpt', 13, 'D5:2 F5:1 C5:2 F4:1 D5:1 Bb4:1 G4:1 Eb5:1 D5:1 C5:1', 84); sl(13, 17, 56)
for i, c in enumerate(('Bb3 D4 F4', 'A3 C4 F4', 'G3 Bb3 D4', 'G3 Bb3 Eb4')): n('hn', 13 + i, c_(c), .95, 88); n('vc', 13 + i, c_(c), .98, 76); n('cho', 13 + i, c_(c), .98, 66)
for i, m in enumerate(c_('Bb5 D6 F6 A6 C7 D7 F6 Bb6 Eb7 G7')): b = 13 + (i + 1) / 3; n('glk', b, m, .8, 90, 0); n('cel', b, m, .8, 100, 0)
# 17 it lets go · 18 it falls · 19 another one takes its place
bars(17, 'Cm', 80); n('vln', 17, c_('C5 Eb5 G5'), .9, 76); [n('tim', 17.333 + i / 12, p('G1') + 12, .08, 40 + 5 * i) for i in range(6)]
for i in range(14): TR['harp'][5].append(((17.92 + i * .045) * B, 91 - (0, 1, 3, 5, 7, 8, 10, 12, 13, 15, 17, 19, 20, 22)[i], .5, 86 - 2 * i)); TR['fl'][5].append(((17.92 + i * .045) * B, 91 - i, .07, 80 - 2 * i))
n('per', 18.6, 36, .5, 96); hit(18.6, .35, 38, 1.2); n('vln', 18, c_('F#4 A4 C5 Eb5'), .95, 66); n('pizz', 18, p('D2'), .3, 90); rise(18.4, 19, .06)
hit(19, .6, 44, 2.); n('per', 19, 49, 1.5, 96); n('glk', 19, c_('G6 D7 G7'), 1.5, 104, 0); n('tub', 19, c_('G4 D5'), 2, 84); bars(19, 'Eb F7', 86, True); wz('vln', 19, 'G5:1 Bb5:1 Eb6:1 D6:1 C6:1 A5:1', 100); wz('vln', 19, 'G4:1 Bb4:1 Eb5:1 D5:1 C5:1 A4:1', 90); n('hn', 19, c_('G3 Bb3 Eb4'), .95, 84); n('hn', 20, c_('A3 C4 Eb4'), .95, 86); n('vc', 19, c_('G3 Bb3 Eb4'), .98, 74); n('vc', 20, c_('A3 C4 Eb4'), .98, 74); sl(19, 29, 50)
# 21 the real map: the waltz goes light, flute and pizzicato
n('per', 21, 81, 1, 70); bars(21, 'Bb F Gm Eb', 86); wz('fl', 21, B2, 92); wz('cel', 21, B2, 96); wz('glk', 21, B2, 44, 12)
for i, c in enumerate(('D4 F4 Bb4', 'C4 F4 A4', 'D4 G4 Bb4', 'Eb4 G4 Bb4')): n('vln', 21 + i, c_(c), .98, 52)
rise(24.2, 25, .08); [n('tim', 24 + i / 8, p('F2'), .1, 44 + 7 * i) for i in range(8)]
# 25 the lights stay on: once more, all of it, and the last chord
hit(25, .65, 42, 2.6); n('per', 25, [49, 36], 2, 104); n('tim', 25, p('Bb1') + 12, 1, 108); n('tub', 25, c_('Bb4 F5'), 3, 84); bars(25, 'Bb F7', 90, True); wz('vln', 25, 'D6:2 Bb5:1 C6:1 A5:1 F5:1', 104); wz('vln', 25, 'D5:2 Bb4:1 C5:1 A4:1 F4:1', 94); wz('tpt', 25, 'D5:2 Bb4:1 C5:1 A4:1 F4:1', 80); bars(27, 'Eb F7', 84, True); wz('vln', 27, 'G5:1 Bb5:1 Eb6:1 D6:1 C6:1 A5:1', 98); wz('vln', 27, 'G4:1 Bb4:1 Eb5:1 D5:1 C5:1 A4:1', 88); wz('glk', 27, 'G6:1 Bb6:1 Eb7:1 D7:1 C7:1 A6:1', 60)
for i, c in enumerate(('Bb3 D4 F4', 'A3 Eb4 F4', 'G3 Bb3 Eb4', 'A3 C4 Eb4')): n('hn', 25 + i, c_(c), .95, 84); n('vc', 25 + i, c_(c), .98, 74); n('cho', 25 + i, c_(c), .98, 62)
rise(28.2, 29, .07); hit(29, .6, 42, 2.4); n('per', 29, [49, 36], 2, 100); n('tim', 29, p('Bb1') + 12, 1.6, 106); n('tub', 29, c_('Bb4 F5'), 2, 92)
for k, c in (('vln', 'Bb4 D5 F5 Bb5 D6'), ('vc', 'Bb2 F3 D4'), ('hn', 'Bb3 D4 F4'), ('cho', 'D4 F4 Bb4'), ('tpt', 'D5 F5'), ('cb', 'Bb1')): n(k, 29, c_(c), 1.7, 88)
for i, m in enumerate(c_('Bb3 D4 F4 Bb4 D5 F5 Bb5 D6 F6 Bb6')): TR['harp'][5].append(((29 + i * .05) * B, m, 1.5, 88)); TR['glk'][5].append(((29.05 + i * .06) * B, m + 12 if m < 89 else m, 1.2, 60))
