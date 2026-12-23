"""The music of THE SUSPECT: an original tango in D minor, 120 to the minute, written on the picture (a bar = two seconds of film, so every cut is a
beat). The bandoneon is three recordings of a chromatic harmonica, in octaves. The tune hunts its own tail: it is the sign tune of the files (the five
notes that close every film) turned into a dance; when the suspect is cleared it is in major for the first time.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 75.0; B = .5; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
bass, piano, vib, bow, gl, gls = P('bass', width=.5), P('piano', pan=-.20, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.32, width=.7), P('glass', pan=.12, width=1)
tpt, opn, bones, tuba, horn, stab = P('trumpet', pan=.10), P('open', pan=.22), P('bone', pan=-.12), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.25)
ct, vt, cel, vln, vl2, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('cello', pan=-.25), P('violin', pan=.38), P('violin', pan=-.34), P('viola', pan=.05), P('pizz', pan=.35), P('cpizz', pan=-.35)
bd, bl, dr, br, orc = P('bdn', pan=.16, width=.8), P('bdn', pan=-.14, width=.8), P('drums', width=1), P('brush', width=1), P('orch', width=1)
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
ride = lambda t, v: dr.hit(t, D + 'ride/ride_vl*.wav', v, .55); foot = lambda t, v=.5: dr.hit(t, D + 'hat_foot/hh_foot_vl*.wav', v, .5); snare = lambda t, v, g=.9, **o: dr.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, g, **o); kick = lambda t, v: dr.hit(t, D + 'kick_buzz/buzz_kick_with*_vl*.wav', v, .9); crash = lambda t, v, d=None: dr.hit(t, D + 'crash/crash_vl*.wav', v, .8, d=d, rel=.2)
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.15); timp = lambda t, n, v, d=1.2: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.3); gong = lambda t, w, g=.8, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.2); swell = lambda t, w, g=.7, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off); tri = lambda t, g=.4: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.05, rel=.12)


# ---- the bandoneon: the right hand sings (two reeds a hair apart and an octave below), the left hand bites
SW = [(0, .72), (.10, 1), (.40, .86), (.72, 1.02), (1, .78)]
def band(t, n, d, v=.7, low=True, vb=0, bend=0):
    a = d < .30; o = dict(at=.006 if a else .014, rel=.05, off=.03, vib=vb if d > .6 else 0, vr=5.2, vd=.25, bend=bend, bt=.07, swell=None if a else SW, hum=.002)
    bd.note(t, n, d, v, k='bdna' if v > .72 or a else 'bdn', **o); bd.note(t + .004, n + .07, d, v * .72, k='bdn', **o)
    if low: bd.note(t + .002, n - 12, d, v * .66, k='bdn', **o)
def bite(t, c, v=.6, d=.13): [bl.note(t, n, d, v * .8, k='bdna', at=.004, rel=.04, off=.03, hum=.002) for n in c]
def sing(t0, L, v=.8, tr=0, low=True, vb=22):                                 # L: (beat, length in beats, note)
    for x, l, n in L: band(t0 + x * B, n + tr, l * B * (.96 if l >= 1 else .80), v * (1.06 if x % 1 == 0 else .92), low, vb, .35 if l >= 1.5 else 0)
def bow_(p, t0, L, v=.8, tr=0, vb=26):
    for x, l, n in L: p.note(t0 + x * B, n + tr, l * B * (1.0 if l >= 1 else .84), v, at=.02 if l < 1 else .035, rel=.09, off=.09, vib=vb if l >= 1 else 0, bend=.30 if l >= 1 else 0, bt=.07, vd=.14, vr=5.8, swell=SW if l >= 1.5 else None)
# the tune, eight bars: D minor, down by steps in the bass, the diminished chord that every tango hides behind, and home
TH = [[(.5, .5, 74), (1, .5, 76), (1.5, .5, 77), (2, 1.5, 81), (3.5, .5, 80)], [(0, 1, 81), (1, .5, 77), (1.5, 1.5, 74), (3, .5, 76), (3.5, .5, 77)], [(0, 1.5, 79), (1.5, .5, 77), (2, .5, 76), (2.5, .5, 74), (3, 1, 70)], [(0, 1.5, 73), (1.5, .5, 76), (2, .5, 79), (2.5, .5, 77), (3, .5, 76), (3.5, .5, 73)],
      [(.5, .5, 74), (1, .5, 76), (1.5, .5, 77), (2, 1.5, 86), (3.5, .5, 85)], [(0, 1, 86), (1, .5, 82), (1.5, 1.5, 79), (3, .5, 81), (3.5, .5, 82)], [(0, 1, 83), (1, .5, 80), (1.5, .5, 77), (2, .5, 76), (2.5, .5, 74), (3, .5, 71), (3.5, .5, 68)], [(0, .5, 69), (.5, .5, 73), (1, .5, 76), (1.5, .5, 81), (2, .5, 77), (2.5, .5, 76), (3, .5, 73), (3.5, .5, 69)]]
CH = [(38, [57, 62, 65]), (36, [57, 62, 65]), (34, [58, 62, 67]), (33, [55, 61, 64]), (38, [57, 62, 65]), (31, [58, 62, 67]), (32, [59, 62, 65]), (33, [55, 61, 64])]
DM = (38, [57, 62, 65])
def drag(t, n, v=.7):                                                        # the arrastre: the low strings climb into the beat
    ct.note(t - .20, n, .21, v, at=.10, rel=.02, bend=5, bt=.21); bass.note(t - .16, n - 12 if n > 40 else n, .16, v * .8, at=.05, rel=.02, bend=5, bt=.16); piano.note(t - .06, n - 1, .05, v * .5, rel=.02)
def marc(t0, c, v=.7, beats=(0, 1, 2, 3), who='all', bs=True):               # four even steps, the first and the third heavier
    b, h = c
    for q in beats:
        t = t0 + q * B; w = v * (1 if q % 2 == 0 else .82)
        if bs: bass.note(t, (b if q % 2 == 0 else b + 7 if b < 36 else b - 5), .30, w, rel=.06)
        if who in ('all', 'str'): cpz.note(t, b + 12 if b < 36 else b, .22, w * .8); vla.chord(t, h, .13, w * .62, off=.09, at=.008, rel=.05); cel.note(t, b + 12 if b < 36 else b, .15, w * .7, off=.09, at=.008, rel=.05)
        if who in ('all', 'pno', 'soft'): piano.chord(t, [b, b + 12] if q % 2 == 0 else h, .16, w * .62, .001, rel=.05)
        if who in ('all', 'bdn'): bite(t, h[:2], w * .72)
def sinc(t0, c, v=.7, who='all'):                                             # the síncopa: short, LONG, short, and two steps
    b, h = c
    for x, l, a in ((0, .5, .80), (.5, 1, 1), (1.5, .5, .75), (2, .8, .9), (3, .8, .75)):
        t = t0 + x * B; bass.note(t, b if x in (0, .5, 2) else b + 7 if b < 36 else b - 5, l * B * .8, v * a, rel=.05); piano.chord(t, ([b] if x == .5 else []) + h, l * B * .7, v * a * .62, .001, rel=.05); vla.chord(t, h, l * B * .75, v * a * .55, off=.09, at=.008, rel=.05)
        if who == 'all': bite(t, h[:2], v * a * .62, l * B * .7)
def tres(t0, c, v=.8, who='all', half=2):                                    # 3 + 3 + 2
    b, h = c
    for r in range(half):
        for x in ((0, 1.5, 3) if half == 1 else (0, .75, 1.5)):
            t = t0 + (r * 2 + x) * B if half == 2 else t0 + x * B; w = v * (1 if x == 0 else .88); bass.note(t, b, .20, w, rel=.05); piano.chord(t, [b, b + 12] + h, .12, w * .7, .001, rel=.04); cpz.note(t, b + 12 if b < 36 else b, .16, w * .8); vla.chord(t, h, .11, w * .7, off=.09, at=.006, rel=.04); kick(t, .30 * w + .1)
            if who == 'all': bones.chord(t, [n - 12 for n in h[:2]], .11, w * .7, at=.006, rel=.05); bite(t, h, w * .7)
def hitall(t, c, v=1.0, d=.45):                                              # everybody at once
    b, h = c; piano.chord(t, [b - 12 if b > 33 else b, b, b + 12] + h, d, v * .95); bass.note(t, b - 12 if b > 40 else b, d, v); stab.chord(t, [n + 12 for n in h], .16, v * .9); bones.chord(t, [n - 12 for n in h], .22, v * .9, at=.006, rel=.08); tuba.note(t, b, .22, v * .9); horn.chord(t, h, .3, v * .8, at=.01, rel=.1); vln.chord(t, [n + 12 for n in h[1:]], d * .7, v * .7, off=.09, at=.008, rel=.1); cel.note(t, b + 12 if b < 36 else b, d, v * .8, off=.08, at=.008); drum(t, v); kick(t, .8 * v)


# ===== 0-4 · red light and water: rubbed glasses, and a note for each drop
gls.note(.1, 74, 3.9, .5, at=1.2, rel=.5); gls.note(.9, 69, 3.1, .42, at=1.0, rel=.4); gls.note(2.1, 65, 1.9, .40, at=.7, rel=.3); ct.note(.05, 38, 3.7, .26, at=1.4, rel=.2)
for t, n, v in ((1.0, 86, .60), (2.5, 81, .42), (3.0, 77, .50), (3.5, 80, .46)): vib.note(t, n, .9, v, rel=.4); pz.note(t, n, .14, v)
drag(2.0, 38, .55); piano.chord(2.0, [26, 38], 1.5, .72); bass.note(2.0, 26, 1.4, .8); drum(2.0, .55); sing(2.0, [(1.0, .4, 69), (1.5, .4, 74), (2.0, .4, 76), (2.5, 1.2, 77)], .46, 0, False)
[bass.note(3.5 + q * .125, n, .11, .5 + .05 * q) for q, n in enumerate((33, 35, 36, 37))]
# ===== 4-8 · she comes in on her toes: bass, brushes, a left hand
for j, c in ((0, DM), (1, (36, [57, 60, 65]))):
    t = 4 + 2 * j; marc(t, c, .52, who='soft'); [bite(t + q * B, c[1][:2], .34, .09) for q in (1, 3)]; stir(t, .95, .26, j); stir(t + 1, .95, .24, j + 2); [snare(t + q * B, .10, .4, cut=6000) for q in (1, 3)]
gls.note(4.0, 81, 3.8, .26, at=.8, rel=.3); sing(6.0, [(1, .4, 69), (1.5, .4, 71), (2, .5, 73), (2.5, .4, 74), (3, .3, 76)], .55, 0, False); vib.note(6.5, 81, .6, .35)
swell(6.9, 'Short', .45, 1.1, .1); ct.chord(7.0, [33, 45], .98, .5, at=.6, rel=.03); [timp(7.0 + q / 8, 33 + 0, .14 + .06 * q, .1) for q in range(8)]
# ===== 8-16 · four blows of light, and what runs away from each
BL = [DM, (34, [58, 62, 67]), (32, [59, 62, 65]), (33, [55, 61, 64])]
for j, c in enumerate(BL):
    t = 8 + 2 * j; hitall(t, c, .92 + .02 * j); crash(t, .8, 1.5); [tres(t + 1.0, c, .60 + .07 * j, 'all' if j > 0 else 'low', 1) if 0 else None]
    for x in (.75, 1.5, 2.0, 2.75, 3.5): q = t + x * B; bass.note(q, c[0], .17, .62 + .05 * j, rel=.04); cpz.note(q, c[0] + (12 if c[0] < 36 else 0), .15, .55 + .05 * j); piano.chord(q, [c[0], c[0] + 12], .10, .50 + .05 * j, rel=.04); vla.chord(q, c[1], .10, .42 + .06 * j, off=.09, at=.006, rel=.04)
    vt.chord(t + .1, [n + 12 for n in c[1]], 1.8, .30 + .05 * j, at=.4, rel=.05)
RUN = [[74, 73, 74, 76, 77, 76, 74, 72], [70, 69, 70, 72, 74, 77, 79, 82], [80, 79, 80, 83, 86, 83, 80, 77], [76, 77, 79, 81, 82, 85, 88, 91]]
for j, r in enumerate(RUN): [band(8 + 2 * j + .75 + q * .125, n, .11, .62 + .03 * j + .02 * q, True) for q, n in enumerate(r)]
sing(9.75, [(0, .4, 73)], .7); swell(14.9, 'Short', .55, 1.0, .1); [timp(15.0 + q / 12, 33, .25 + .05 * q, .08) for q in range(10)]; vln.note(14.9, 85, .92, .7, at=.6, rel=.03, off=.08, vib=20); vl2.note(14.9, 82, .92, .6, at=.6, rel=.03, off=.08)
# ===== 16-20 · alone with the tray: the tune, asked softly
gls.note(16.0, 74, 3.9, .40, at=.6, rel=.3); gls.note(18.0, 73, 2.0, .36, at=.5, rel=.2)
for j in (0, 1): sing(16 + 2 * j, TH[j], .58, -12, False); cpz.note(16 + 2 * j, CH[j][0], .4, .5); cpz.note(17 + 2 * j, CH[j][0] + 7, .3, .42); bass.note(16 + 2 * j, CH[j][0], .9, .5, rel=.1); vla.chord(16 + 2 * j, CH[j][1], 1.95, .26, at=.3, off=.06, rel=.2)
for t, n in ((16.0, 86), (16.5, 81), (17.0, 77), (18.0, 84), (18.5, 81), (19.0, 80)): vib.note(t, n, .7, .40, rel=.4); pz.note(t, n, .12, .36)
ct.note(18.6, 33, 1.35, .42, at=.9, rel=.04)
# ===== 20-26 · the line: a print, a step; the violins take the tune
for j, i in enumerate((4, 5, 6)):
    t = 20 + 2 * j; c = CH[i]; drag(t, c[0] if c[0] > 35 else c[0] + 12, .85); marc(t, c, .82); bow_(vln, t, TH[i], .82); bow_(vl2, t, TH[i], .66, -12); crash(t, .5, .8); drum(t, .75); [snare(t + q * B, .22, .6, cut=7000) for q in (1, 3)]
    [band(t + x * B, n, .10, .55, False) for x, n in ((3.0, c[1][0] + 12), (3.25, c[1][1] + 12), (3.5, c[1][2] + 12), (3.75, c[1][1] + 24 - 12))]
horn.note(24, 68, 1.4, .6, at=.05, rel=.1); vln.note(25.25, 80, .7, .75, at=.25, rel=.05, off=.08, vib=24); swell(25.2, 'Short', .4, .85, .2)
# ===== 26-30 · just like her: a step on one foot, room for the voice, and an answer that winks
sinc(26, DM, .50, 'soft'); sinc(28, (33, [55, 61, 64]), .52, 'soft'); stir(26, .95, .22, 1); stir(27, .95, .2, 2); stir(28, .95, .22, 3); gls.note(26.0, 77, 2.2, .24, at=.6, rel=.3)
sing(28, [(1.0, .4, 69), (1.25, .2, 73), (1.5, .4, 76), (2, .4, 79), (2.5, .2, 77), (2.75, .2, 76), (3, .7, 73)], .66, 0, False); vib.chord(29.5, [73, 76, 82], .5, .4, .02)
ct.note(29.2, 37, .80, .45, at=.5, rel=.03, bend=-1.0, bt=.8)
# ===== 30-36 · it comes up on the paper: the bass climbs by half steps, and nobody breathes
for j, b in enumerate((38, 39, 40, 41, 42)):
    t = 30 + j; v = .34 + .09 * j; [cpz.note(t + q * .25, b if q % 2 == 0 else b + 7, .16, v) for q in range(4)]; bass.note(t, b - 12, .85, v + .1); ct.chord(t, [b, b + 6], .98, v * .85, at=.10, rel=.05); vt.chord(t, [b + 36, b + 39, b + 42], .98, v * .55, at=.12, rel=.05); [piano.note(t + q * .5, b + 24 + (6 if q else 3), .2, v * .7) for q in (0, 1)]; timp(t, b, v * .8, .6)
for t, n in ((31.0, 93), (32.5, 94)): gl.note(t, n, 1.0, .72, rel=.4); vib.note(t, n - 12, 1.2, .55, rel=.4); stab.note(t, n - 24, .12, .55); bow.note(t, n - 12, 1.3, .4, at=.2, rel=.3)
gls.note(33.0, 78, 1.96, .55, at=1.0, rel=.02); gls.note(33.0, 73, 1.96, .5, at=1.2, rel=.02); vln.chord(33.5, [90, 91], 1.46, .75, at=1.1, rel=.02, off=.08); swell(33.55, 'Long', .6, 1.42, 1.0); [timp(34.0 + q / 12, 38, .24 + .045 * q, .08) for q in range(12)]; [snare(34.25 + q / 12, .10 + .05 * q, .5) for q in range(9)]
pz.note(35.0, 74, .2, .62); piano.note(35.0, 62, .3, .34)                    # Oh.
# ===== 36-40 · her own eyes: a heart, a glass; and the two chords that end every tango, said under the breath
gls.note(36.0, 81, 3.0, .34, at=.8, rel=.5); [drum(36 + q, .20, .4) or drum(36.22 + q, .13, .3) for q in range(3)]; bow.note(36.2, 73, 1.7, .30, at=.6, rel=.3); bass.note(36.0, 38, 1.6, .36)
bite(39.42, [57, 61, 64], .60, .12); bass.note(39.42, 33, .16, .72); piano.chord(39.42, [45, 57, 61], .12, .5); bite(39.72, [57, 62, 65], .46, .16); bass.note(39.72, 38, .24, .62); piano.chord(39.72, [38, 50, 57], .2, .42)
# ===== 40-42 · the lamp
ct.chord(40.05, [37, 43], .94, .5, at=.6, rel=.02); hitall(41.0, (33, [58, 61, 67]), .9, .7); vt.chord(41.1, [79, 82, 85], .86, .5, at=.3, rel=.03); swell(41.0, 'Short', .5, .98, .15)
# ===== 42-46 · a turn in front of the wall with the numbers on it: the whole band, very politely
for j, c in enumerate((DM, (36, [57, 62, 65]))):
    t = 42 + 2 * j; marc(t, c, .56 if j == 0 else .74, who='str' if j == 0 else 'all'); stir(t, .95, .22, j); stir(t + 1, .95, .22, j + 1)
bow_(vln, 44, TH[1], .62); sing(44, TH[1], .56, -12, False); sing(42, TH[0][:2], .4, -12, False); vib.note(43.95, 86, .5, .4); hitall(45.0, (36, [57, 62, 65]), .62, .3); drag(46.0, 38, .8)
# ===== 46-50 · forty doors: three, three and two, and a hand that cannot stop
VAR = [74, 76, 77, 76, 74, 73, 74, 77, 81, 80, 81, 77, 74, 77, 76, 73, 74, 77, 81, 86, 85, 82, 79, 76, 77, 74, 70, 74, 73, 76, 79, 82]
for j, c in enumerate((DM, (34, [58, 62, 65]))): tres(46 + 2 * j, c, .86 + .06 * j)
for q, n in enumerate(VAR[:22]): band(46 + q * .125, n, .105, .70 + .008 * q, True)
bow_(vl2, 46, [(0, 3, 69), (3, 1, 70)], .5); bow_(vl2, 48, [(0, 1.4, 74)], .6); [snare(46 + q * .25, .14 + .015 * q, .45, cut=7500) for q in range(11)]
hitall(48.75, (32, [59, 62, 65]), .95, .6); crash(48.75, .7, 1.0); ct.chord(48.9, [32, 44], 1.08, .55, at=.7, rel=.02); [timp(49.0 + q / 12, 33, .20 + .05 * q, .08) for q in range(12)]; swell(48.95, 'Long', .7, 1.04, 1.5); [vln.note(49.25 + q * .09, 73 + [0, 3, 6, 9, 12, 15, 18, 20][q], .10, .5 + .05 * q, off=.10, at=.01, rel=.04) for q in range(8)]
# ===== 50-54 · the furnace: the tune as loud as it goes
for j, i in enumerate((4, 5)):
    t = 50 + 2 * j; c = CH[i]; hitall(t, c, 1.0, .6); crash(t, .9); marc(t, c, .92); bow_(vln, t, TH[i], .96); bow_(vl2, t, TH[i], .84, -12); sing(t, TH[i], .84); bow_(cel, t, TH[i], .5, -24)
    for x, l, n in TH[i]: opn.note(t + x * B, n - 12, l * B * .92, .74, at=.012, rel=.06, off=.02, vib=20 if l >= 1 else 0)
    horn.note(t, c[1][2], .95, .8, at=.03, rel=.08); horn.note(t + 1, c[1][1], .95, .8, at=.03, rel=.08); bones.chord(t + 1, [n - 12 for n in c[1]], .8, .62, at=.02, rel=.1); [snare(t + q * B, .30, .7) for q in (1, 3)]; [timp(t + q * B, c[0] if c[0] > 33 else c[0] + 12, .5, .4) for q in (0, 2)]; drum(t + 1, .7)
gong(50, 'mf', .35, 3.5); ct.note(53.4, 33, .58, .6, at=.3, rel=.05)
# ===== 54-58 · never sold: for the first time in major, a cello by the fire
bass.note(54, 38, 1.7, .55, rel=.15); vla.chord(54, [57, 62, 66], 2.0, .36, at=.25, off=.06, rel=.2); bow_(cel, 54, [(0, 1.5, 54), (1.5, .5, 52), (2, 1, 50), (3, 1, 57)], .62); gls.note(54.0, 78, 3.0, .28, at=.8, rel=.6); piano.chord(54, [50, 57, 66], 1.6, .30, .02)
bass.note(56, 31, .9, .52, rel=.1); bass.note(57, 33, .8, .55, rel=.1); vla.chord(56, [58, 62, 67], .98, .36, at=.15, off=.06, rel=.1); vla.chord(57, [57, 61, 67], .98, .38, at=.12, off=.06, rel=.1); bow_(cel, 56, [(0, 1.5, 58), (1.5, .5, 57), (2, 1, 55), (3, 1, 52)], .62); piano.chord(56, [43, 58, 62], .9, .28, .02); sing(56.5, [(0, .8, 81), (1, .4, 79), (1.5, .4, 78), (2, .9, 76)], .44, 0, False)
stir(54, 1.9, .18, 1); stir(56, 1.9, .18, 3)
# ===== 58-60 · the book: a pluck for every line of it, a nought, a red word
for q in range(8): n = [74, 78, 81, 83, 86, 85, 88, 90][q]; pz.note(58.06 + q * .0625, n, .10, .55); gl.note(58.06 + q * .0625, n, .4, .32); 
bass.note(58, 38, .8, .6); piano.chord(58, [38, 50], .5, .5); piano.chord(59.0, [33, 45, 57], .45, .7); bass.note(59.0, 33, .4, .8); drum(59.0, .5, .4); hitall(59.5, (33, [55, 61, 64]), .70, .35)
# ===== 60-64 · three stamps: a doubt, another, and the door of the court wide open (D major)
for t, c, v in ((60.0, (34, [58, 61, 64]), .74), (61.0, (33, [55, 60, 63]), .80)): hitall(t, c, v, .3); ct.chord(t + .1, [c[0], c[0] + 12], .84, .36, at=.4, rel=.03)
timp(61.75, 33, .5, .1); timp(61.875, 33, .6, .1); drag(62.0, 38, .8); hitall(62.0, (38, [57, 62, 66]), 1.0, .8); crash(62.0, .85); gong(62.0, 'mf', .3, 2.5); marc(62, (38, [57, 62, 66]), .80, (1, 2, 3)); MJ = [(.5, .5, 74), (1, .5, 76), (1.5, .5, 78), (2, 1.5, 81), (3.5, .5, 83)]
bow_(vln, 62, MJ, .86); bow_(vl2, 62, MJ, .7, -12); sing(62, MJ, .8); horn.chord(62, [62, 66], 1.6, .6, at=.04, rel=.1); [band(63.0 + q * .125, n, .10, .6, False) for q, n in enumerate((81, 83, 86, 88, 90, 88, 86, 83))]
# ===== 64-67 · the wink, and good night
bass.note(64, 38, .9, .56); stir(64, .95, .22, 0); stir(65, .95, .2, 1); sing(64, [(0, .9, 81), (1, .4, 78), (1.5, .4, 74)], .5, 0, False); vla.chord(64, [57, 62, 66], .95, .3, at=.1, off=.05, rel=.2)
vib.chord(65.13, [66, 69, 74, 78, 81], 1.0, .60, .018, rel=.3); gl.note(65.14, 93, 1.0, .75); gl.note(65.20, 98, 1.0, .6); tri(65.13, .30); bass.note(65.12, 38, .7, .55); pz.note(65.13, 86, .2, .6)
for t, b, h, v in ((66.0, 33, [55, 61, 64], .84), (66.5, 38, [57, 62, 66], .64)): bite(t, h, v, .13); bass.note(t, b, .18, v, rel=.05); piano.chord(t, [b, b + 12] + h, .13, v * .7, rel=.04); cpz.note(t, b if b > 35 else b + 12, .15, v * .8); vla.chord(t, h, .12, v * .6, off=.09, at=.006, rel=.05); pz.chord(t, [n + 12 for n in h], .12, v * .6)
# ===== 67-74 · the sign: a night chord for each word, and the five notes with which every file closes
bass.note(67.02, 38, .9, .40); ct.chord(67.0, [38, 45], 1.4, .26, at=.6, rel=.1); gls.note(67.0, 74, 5.6, .30, at=1.2, rel=1.0)
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .72, at=.03, rel=.2, off=.03, bend=.2); horn.chord(t, ns[2:4], d * .92, v * .62, at=.04, rel=.2, off=.03); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:]], d, v * .72, .006, rel=.2); kick(t, .6); drum(t, .55, .8); vla.chord(t, [n + 12 for n in ns[1:3]], d, v * .4, at=.10, off=.05, rel=.3)
night(67.5, 38, [53, 57, 60, 64], .84, .96); night(68.5, 34, [50, 53, 57, 60], .90, 1.4); crash(68.5, .45, 1.6); ride(68.0, .4); snare(68.25, .28, .6); drag(70.0, 38, .5); night(70.0, 38, [50, 57, 61, 66], .74, 3.2); vib.chord(70.02, [66, 69, 73, 78], 2.6, .34, .03, rel=.6); stir(70, 1.9, .25, 2)
sing(70.0, [(0, .6, 69), (.667, .6, 74), (1.333, .6, 76), (2.0, .9, 77), (3.0, 3.0, 78)], .66, 0, False, 26); tpt.note(71.5, 78, 1.5, .5, at=.03, rel=.2, bend=.5, vib=24)
gl.note(73.0, 93, .8, .4)
for p, n in ((bass, 'bass'), (piano, 'piano'), (vib, 'vibes'), (bow, 'bowed'), (gl, 'glock'), (gls, 'glass'), (tpt, 'trumpet'), (opn, 'open'), (bones, 'bone'), (tuba, 'tuba'), (horn, 'horn'), (stab, 'stab'), (ct, 'ctrem'), (vt, 'vtrem'), (cel, 'cello'), (vln, 'violin'), (vl2, 'violin2'), (vla, 'viola'), (pz, 'pizz'), (cpz, 'cpizz'), (bd, 'bandoneon'), (bl, 'bandoneonl'), (dr, 'drums'), (br, 'brush'), (orc, 'orch')): sf.write(f'{W}/stems/{n}.wav', p.y, SR, subtype='FLOAT'); print(n, round(float(np.abs(p.y).max()), 2), end=' ')
