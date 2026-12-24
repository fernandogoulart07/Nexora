# "Naughty or nice?" A swing band in the snow: D minor while nobody knows, F major when it is nice.
SW = .62; ROOM = [1.5, .30, 1.0]; EQ = 'bass=g=-3:f=110:w=0.6,equalizer=f=2600:t=q:w=0.8:g=1.5,treble=g=3:f=6500:w=0.6'
LEV = dict(dr=-23, bass=-24, pno=-30, cl=-24, pizz=-25, glk=-30, tpt=-20.5, tbn=-24, sax=-25, cel=-26, harp=-24, bells=-35)   # where each player stands, in LUFS
part('dr', 32, 1.15, .16, 0, True); part('bass', 32, 1.5, .05); part('pno', 0, .62, .22, -.25); part('cl', 71, .62, .35, .25); part('pizz', 45, 1.25, .35, -.2); part('glk', 9, .62, .45, .3); part('tpt', 56, .62, .34, .2); part('tbn', 57, .62, .34, -.25); part('sax', 66, .52, .3, -.1); part('cel', 8, .9, .5, .1); part('harp', 46, 1.0, .5, -.1); part('bells', 0, .85, .3, 0, True)
def sleigh(b0, b1, v=58):
    for b in np.arange(b0, b1, .5): n('bells', b, 83, .2, v + (14 if b % 1 == 0 else 0))
def swing(b0, b1, lv=1):
    for b in np.arange(b0, b1):
        k = int(b) % 2; n('dr', b, 36, .2, 74 if lv > 1 else 52)
        n('dr', b, 51 if lv > 1 else 42, .3, 66); k and n('dr', b + .5, 51 if lv > 1 else 42, .2, 50); n('dr', b, 44, .1, 60) if k else 0
        if k: n('dr', b, 39, .2, 78 if lv > 1 else 56); lv > 1 and (n('dr', b, 38, .2, 84), n('dr', b, 54, .2, 70))
def walk(b, s, v=92): line('bass', b, ' '.join(x + ':1' for x in s.split()), v, 0, .86)
def stab(b, c, d=.35, v=104, low=True): c = [p(x) for x in c.split()]; n('tpt', b, c[-3:], d, v); n('sax', b, c[:3], d, v - 8); low and n('tbn', b, [c[0] - 12, c[1] - 12], d, v)
def snaps(b0, b1):
    for b in np.arange(b0, b1): int(b) % 2 and (n('dr', b, 39, .1, 66), n('dr', b, 37, .1, 80))
# 0 Mandy, one finger up: bass, snaps and a sly clarinet, from the first instant
hit(0, .30, 48, 1.4); walk(0, 'D2 F2 E2 A1 D2 A1'); snaps(0, 6); sleigh(0, 13, 50); r = 'D5:.5 F5:.5 A5:.5 Ab5:.5 G5:1 F5:.5 E5:.5 D5:1 C#5:.5 E5:.5'; line('cl', 0, r, 92); line('pizz', 0, r, 88)
n('pno', 1.5, [p('F3'), p('B3'), p('E4')], .3, 60); n('pno', 3.5, [p('F3'), p('B3'), p('E4')], .3, 62); n('glk', 1, p('A6'), 1, 60); rise(5, 6, .05)
# 6 paste any token: the light side of the tune
n('dr', 6, 49, 1, 60); walk(6, 'F2 A2 D2 F#2 G2 Bb2 C2'); swing(6, 13); r = 'A5:.5 C6:.5 D6:1 C6:.5 A5:.5 F#5:1 G5:.5 Bb5:.5 D6:1 C6:.5 Bb5:.5'; line('pizz', 6, r, 92); line('cel', 6, r, 92); line('glk', 6, r, 48)
for b, c in ((6.5, 'A3 D4 G4'), (7.5, 'A3 D4 G4'), (8.5, 'F#3 C4 E4'), (9.5, 'F#3 C4 Eb4'), (10.5, 'F3 Bb3 D4'), (11.5, 'F3 Bb3 D4'), (12.5, 'E3 Bb3 D4')): n('pno', b, [p(x) for x in c.split()], .3, 72)
for i in range(11): TR['bells'][5].append(((7.42 + i * .083) * B, 76 if i % 3 else 77, .05, 44 + 10 * (i % 2)))
n('dr', 9.5, 37, .1, 80)
for i, m in enumerate((89, 86, 84, 81, 79, 77, 74, 72)): TR['harp'][5].append(((10.55 + i * .055) * B, m, .8, 70))
n('glk', 11, [p('F6'), p('C7')], 1, 76); rise(12, 13.2, .07)
# 13.2 the line of lights: one bell for each good answer, and the drums hold their breath at the fourth
walk(13, 'D2 D2 A1 D2 F2 G2 F2 D2')
for b in range(13, 21): n('dr', b, 36, .2, 70); n('dr', b, 42, .1, 58); n('dr', b + .5, 42, .1, 44); b % 2 and n('dr', b, 37, .1, 74)
sleigh(13, 21, 44)
for b, c, g in ((14, 'D4 F4 A4 D5', 'D6 A6'), (16, 'E4 G4 Bb4 E5', 'E6 Bb6'), (18, 'F4 A4 D5 F5', 'F6 D7')): stab(b, c, .3, 84, False); n('glk', b, [p(x) for x in g.split()], 1.5, 92); n('cel', b, [p(x) for x in g.split()], 1.2, 96); hit(b, .22, 55, .8)
line('cl', 14.5, 'A4:.5 D5:.5 -:.5 Bb4:.5 E5:.5 -:1 D5:.5 F5:.5', 74)
for i in range(16): TR['dr'][5].append(((20 + i / 16) * B, 38, .06, 30 + i * 4.5))
# 21 red: the wrong chord. 22 it falls. 23 naughty.
stab(21, 'D4 Ab4 C#5 G5', 1.1, 112); hit(21, .55, 40, 1.6); n('dr', 21, 49, 1.2, 84); n('bass', 21, p('Ab1'), 1, 100)
for i in range(14): TR['tbn'][5].append(((22 + i * .062) * B, 65 - i, .06 * 1.4 * B, 88 - i * 2)); TR['cl'][5].append(((22 + i * .062) * B, 84 - i, .06 * 1.4 * B, 82 - i * 2))
hit(23, .75, 38, 2.4); n('dr', 23, [49, 36, 38], 1, 112); stab(23, 'D4 F4 B4 E5', .5, 118); n('bass', 23, p('D1') + 12, 1.6, 112); n('pno', 23, [p('D2'), p('D3'), p('F3'), p('B3')], 1.5, 96)
walk(24, 'F2 E2 D2', 84); snaps(24, 27); line('cl', 24, 'A4:.5 Ab4:.5 G4:.5 F4:.5 F4:.5 E4:.5', 84); line('pizz', 24, 'A4:.5 Ab4:.5 G4:.5 F4:.5 F4:.5 E4:.5', 84); sleigh(24, 27, 46); rise(26.6, 28, .06)
for i in range(4): n('dr', 27 + i * .25, 38, .1, 50 + 12 * i, 0)
# 28 five lights, five steps up. 33 nice.
for i, (c, g, w) in enumerate((('F4 A4 C5 F5', 'F6', 'F2'), ('G4 Bb4 D5 G5', 'G6', 'G2'), ('A4 C5 Eb5 A5', 'A6', 'A2'), ('Bb4 D5 F5 Bb5', 'Bb6', 'Bb2'), ('B4 D5 F5 B5', 'B6', 'B2'))): stab(28 + i, c, .3, 88 + 5 * i); n('glk', 28 + i, p(g), 1.4, 88); n('cel', 28 + i, p(g), 1.4, 96); n('bass', 28 + i, p(w), .8, 96); n('dr', 28 + i, [36, 42], .2, 84); n('dr', 28 + i + .5, 42, .2, 60); hit(28 + i, .16, 60, .5)
sleigh(28, 44, 56); rise(32, 33, .08); [n('dr', 32 + i * .25, 38, .1, 60 + 14 * i, 0) for i in range(4)]
hit(33, .7, 44, 2.); n('dr', 33, [49, 36], 1, 112); stab(33, 'C5 F5 A5 C6', .9, 116); walk(33, 'C3 A2 G2'); swing(34, 36, 2); line('tpt', 34, 'D5+A5:.5 C5+G5:.5 A4+F5:1', 100); line('glk', 34, 'A6:.5 G6:.5 F6:1', 70); [n('glk', 33 + i * .125, m, .6, 66) for i, m in enumerate((77, 81, 84, 89, 93, 96))]
# 36 five at a time: the whole band
walk(36, 'F2 A2 D2 F#2 G2 Bb2 C2 E2', 98); swing(36, 44, 2); n('dr', 36, 49, 1, 100); hit(36, .4, 44, 1.4); r = 'A4:.5 C5:.5 D5:1 F#5:.5 A5:1 F#5:.5 G5:.5 Bb5:.5 A5:.5 G5:.5 E5:.5 D5:.5 C5:1'; line('tpt', 36, r, 104); line('sax', 36, r, 96, -12); line('cl', 36, r, 86, 12)
for b, c in ((37.5, 'A3 D4 G4 C5'), (39.5, 'F#3 C4 Eb4 A4'), (41.5, 'F3 Bb3 D4 A4'), (43.5, 'E3 Bb3 D4 A4')): n('pno', b, [p(x) for x in c.split()], .3, 92); n('tbn', b, [p(x) for x in c.split()][:3], .28, 98)
for j, m in enumerate(('C6', 'F6', 'A6', 'C7', 'F7')): n('glk', 36.5 + j * .5, p(m), 1, 84)
rise(42.8, 44, .08); [n('dr', 43 + i * .25, 38, .1, 66 + 14 * i, 0) for i in range(4)]
# 44 merry christmas: the tune comes home
hit(44, .6, 44, 2.2); n('dr', 44, [49, 36], 1.5, 108); sleigh(44, 52, 62); walk(44, 'F2 A2 Bb2 B2 C3 D2 G2 C2', 98); swing(45, 51, 2)
r = 'C5:.5 D5:.5 F5:1 D5:.5 F5:.5 G#5:1 A5:.5 C6:.5 A5:.5 F#5:.5 G5:.5 A5:.5 Bb5:.5 E5:.5'; line('tpt', 44, r, 104); line('sax', 44, r, 94, -12); line('glk', 44, r, 66, 12)
for b, c in ((45.5, 'A3 D4 G4'), (46.5, 'Bb3 D4 G4'), (47.5, 'B3 D4 G#4'), (48.5, 'A3 C4 F4'), (49.5, 'F#3 C4 Eb4'), (50.5, 'F3 Bb3 D4'), (51.5, 'E3 Bb3 D4')): n('pno', b, [p(x) for x in c.split()], .3, 90); n('tbn', b, [p(x) for x in c.split()], .25, 94)
hit(52, .6, 44, 1.8); n('dr', 52, [49, 36], 1.8, 112); stab(52, 'A4 D5 G5 C6', 1.1, 114); n('bass', 52, p('F1') + 12, 1.8, 112); n('pno', 52, [p(x) for x in 'F2 F3 A3 D4 G4 C5'.split()], 1.8, 96); [n('glk', 52 + i * .09, m, 1.5, 74, 0) for i, m in enumerate((77, 81, 84, 86, 89, 93, 96, 98))]; n('bells', 52, 83, .6, 110); n('bells', 52.5, 83, .4, 80)
