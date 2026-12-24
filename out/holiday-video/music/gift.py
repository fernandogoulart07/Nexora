# "Who wrapped it?" Three players late at night: brushes, upright bass, vibes; a muted trumpet asks the question and a music box is the gift.
SW = .64; ROOM = [2.2, .46, 1.1]; EQ = 'bass=g=-3:f=100:w=0.6,equalizer=f=2200:t=q:w=0.8:g=1.5,treble=g=4:f=6000:w=0.6'
LEV = dict(dr=-29, bass=-24.5, vib=-24, pno=-28, tpt=-21, cel=-22, harp=-24, glk=-31, str=-29, bells=-38, tub=-27)   # where each player stands, in LUFS
part('dr', 40, 1.2, .22, 0, True); part('bass', 32, 1.65, .08); part('vib', 11, .95, .5, -.2); part('pno', 0, .66, .35, -.1); part('tpt', 59, .85, .55, .15); part('cel', 8, 1.0, .6, .2); part('harp', 46, 1., .6, -.1); part('glk', 9, .5, .6, .3); part('str', 48, .50, .7); part('bells', 0, .7, .4, .2, True); part('tub', 14, .5, .8)
c_ = lambda s: [p(x) for x in s.split()]
def brush(b0, b1, v=70, ride=False):
    for b in np.arange(b0, b1): k = int(b) % 2; n('dr', b, 38, .5, v - 14); k and n('dr', b, 40, .3, v); n('dr', b, 44, .1, v - 4) if k else n('dr', b, 36, .2, v - 16); ride and (n('dr', b, 51, .4, v), k and n('dr', b + .5, 51, .3, v - 14))
def sleigh(b0, b1, v=40):
    for b in np.arange(b0, b1, 1.): n('bells', b, 83, .2, v + (12 if int(b) % 2 else 0))
# 0 the question: the bass walks down, the trumpet looks up
hit(0, .28, 46, 1.6); line('bass', 0, 'D2:1 D2:1 C#2:1 C#2:1 C2:1', 96); brush(0, 5, 66); n('vib', 0, c_('F3 A3 E4'), 1.9, 74); n('vib', 2, c_('F3 A3 C#4'), 1.9, 72); n('vib', 4, c_('F3 A3 C4'), .9, 72); line('tpt', 0, 'A4:.5 D5:.5 E5:.5 F5:1.5 E5:.5 C#5:.5 D5:.9', 92); sleigh(0, 13)
# 5 the gift: a music box on a white table
n('bells', 5, 81, 1, 70); line('bass', 5, 'G2:2 C2:2 F2:1.9', 88); r = 'D5:1 F5:.5 A5:.5 G5:1.5 E5:.5 F5:.5 A5:.5 C6:1 A5:.8'; line('cel', 5, r, 100); line('glk', 5, r, 50, 12)
for b, c in ((5, 'F3 Bb3 D4'), (7, 'E3 Bb3 D4'), (9, 'E3 A3 C4')): n('vib', b + .5, c_(c), 1.2, 58)
brush(5, 9, 58); n('dr', 9, 37, .1, 60)
# 9.3 the bow opens, the lid goes, and down into the dark
for i in range(16): TR['harp'][5].append(((9.35 + i * .085) * B, (62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98)[i], .9, 60 + i * 2))
n('bells', 10.9, 84, 1.5, 84); hit(11, .35, 50, 1.4); n('str', 11, c_('C#4 G4 Bb4 E5'), 2.6, 66); n('cel', 11, c_('E6 Bb6'), 1.5, 90); whoosh(11.1, .13, 2.8, (90, 5200)); line('bass', 11, 'A1:1 G1:1 F1:.8', 90)
for i in range(14): TR['vib'][5].append(((11.3 + i * .15) * B, 88 - i * 3, .5, 66))
# 14 the dev: one low note, one golden one. The story has a pulse now.
hit(14, .65, 36, 3.); n('pno', 14, c_('D1 D2'), 3, 96); n('tub', 14, p('D4'), 3, 70); n('vib', 14, c_('F3 A3 E4 A4'), 2.2, 84); n('bells', 14, 81, 1, 60)
for i, b in enumerate(range(15, 27)): n('bass', b, p(('D2 D2 D2 F2 A2 G2 F2 Bb1 Bb1 C2 C2 A1').split()[i]), .8, 90)
brush(15, 27, 62); sleigh(15, 27, 36)
for b, c in ((17, 'A4 D5'), (18, 'C5 F5'), (19, 'E5 A5')): n('vib', b + .5, c_(c), 1.4, 96, 0); n('cel', b + .5, c_(c), 1.2, 92, 0); whoosh(b, .035, .6, (900, 7000))
line('tpt', 20, 'A5:1 G5:.5 F5:.5 E5:.9', 86)
# 22 it launches · 24 they buy · 27 one sells
hit(22, .45, 44, 1.8); n('vib', 22, c_('Bb3 D4 A4 C5'), 1.8, 88); n('tub', 22, p('Bb4'), 2, 60); n('str', 22, c_('Bb3 F4 A4 D5'), 4.4, 58); n('dr', 22, 49, 1.5, 62)
for b, m in ((24, 'D6'), (24.5, 'F6'), (25, 'A6')): TR['glk'][5].append((b * B, p(m), 1., 100)); TR['cel'][5].append((b * B, p(m), 1., 108)); TR['vib'][5].append((b * B, p(m) - 12, 1., 92)); put(fx, b * B, noise(.25, False, (2000, 9000)), .03)
rise(25.6, 27, .06, (200, 5000)); hit(27, .8, 36, 2.6); n('pno', 27, c_('Ab1 A1 Eb2 D3'), 1.6, 112, 0); n('str', 27, c_('D4 Ab4 C#5 G5'), 1.6, 100); n('dr', 27, [49, 36], 1, 96); line('tpt', 27, 'Ab5:.18 G5:.16 F#5:.16 F5:.16 E5:.16 Eb5:.16 D5:.16', 104, 0, 1.2); n('pno', 28, c_('Ab1 D2'), 1, 96); hit(28, .45, 40, 1.4)
# 29 out, for good: everything stops
hit(29, .95, 34, 3.2); n('pno', 29, c_('D1 D2 A2 F3 Ab3'), 2, 118, 0); n('dr', 29, [49, 36, 40], 1.8, 112); n('tub', 29, p('D4'), 2, 92); n('str', 29, c_('D3 Ab3 D4 F4'), 1.8, 84); n('dr', 30, 44, .1, 60); [n('dr', 30.5 + i * .17, 40, .1, 50 + 12 * i, 0) for i in range(3)]
# 31 the map on the site: the trio swings
line('bass', 31, 'G2:1 Bb2:1 C2:1 E2:1 F2:1 A2:1 A1:1 C#2:1', 98); brush(31, 39, 78, True); n('dr', 31, 49, 1, 70); hit(31, .3, 48, 1.2); sleigh(31, 47, 46); r = 'D5:1 F5:.5 A5:.5 G5:1 E5:1 F5:.5 A5:.5 C6:.5 A5:.5 G5:.5 E5:.5 C#5:1'; line('tpt', 31, r, 98); line('vib', 31, r, 84, 0)
for b, c in ((31.5, 'F3 Bb3 D4 A4'), (33.5, 'E3 Bb3 D4 A4'), (35.5, 'E3 A3 C4 G4'), (37.5, 'G3 C#4 F4 Bb4')): n('pno', b, c_(c), .35, 86); n('pno', b + 1, c_(c), .3, 70)
rise(38, 39, .05)
# 39 now you know: the same tune, and the light is on
hit(39, .4, 44, 2.); n('dr', 39, 49, 1.5, 76); line('bass', 39, 'Bb1:1 D2:1 C2:1 E2:1 D2:1 F#2:1 A2:1 A1:1', 92); brush(39, 45, 66, True); r = 'D5:1 F5:.5 A5:.5 G5:1 C6:1 A5:1.5 F#5:.5 E5:.5 D5:.5 E5:1'; line('cel', 39, r, 104); line('vib', 39, r, 84); line('glk', 39, r, 44, 12)
for b, c in ((39, 'Bb3 D4 F4 A4'), (41, 'Bb3 C4 E4 G4'), (43, 'A3 D4 F#4 B4'), (45, 'G3 C#4 E4 A4')): n('str', b, c_(c), 2, 58); n('pno', b + .5, c_(c), .9, 74)
hit(46.9, .3, 48, 1.4); n('bass', 47 - .1, p('D2'), 1.1, 96)
for i, m in enumerate(c_('D3 A3 E4 F#4 B4 D5 A5 E6')): TR['harp'][5].append(((46.4 + i * .06) * B, m, 1.6, 84)); TR['vib'][5].append(((46.4 + i * .06) * B, m, 1.4, 70))
n('bells', 46.9, 81, 1, 70); n('str', 46.4, c_('D4 F#4 A4 E5'), 1.6, 66)
