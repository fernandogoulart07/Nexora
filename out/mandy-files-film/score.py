"""The music of MANDY FILES: an original swing for a big band in F minor, 150 to the minute, written on the picture (a beat = 0.4 s, a bar = 1.6 s, and
every cut is a bar). The riff belongs to the harmon mute; every folder, card, coin, padlock and page of the calendar has its own note. It closes with
the five notes that end every file. Real recordings, played by band.py.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 60.0; B = .4; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
bass, piano, vib, bow, gl = P('bass', width=.5), P('piano', pan=-.20, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7)
tpt, opn, bones, bst, tuba, horn, stab, sax = P('trumpet', pan=.10), P('open', pan=.24), P('bone', pan=-.14), P('bonest', pan=-.20), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28), P('sax', pan=-.24)
ct, vt, vln, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('violin', pan=.34), P('viola', pan=.02), P('pizz', pan=.36), P('cpizz', pan=-.36)
dr, br, orc = P('drums', width=1), P('brush', width=1), P('orch', width=1)
sw = lambda b: int(b) + (.655 if abs(b % 1 - .5) < .01 else b % 1)              # swung eighths, in beats
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
ride = lambda t, v: dr.hit(t, D + 'ride/ride_vl*.wav', v, .55); foot = lambda t, v=.5: dr.hit(t, D + 'hat_foot/hh_foot_vl*.wav', v, .5); snare = lambda t, v, g=.9, **o: dr.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, g, **o); kick = lambda t, v: dr.hit(t, D + 'kick_buzz/buzz_kick_with*_vl*.wav', v, .9); crash = lambda t, v, d=None: dr.hit(t, D + 'crash/crash_vl*.wav', v, .8, d=d, rel=.2); tom = lambda t, v, r=1: dr.hit(t, D + 'tom_floor/tom_floor_vl*.wav', v, .9, rate=r)
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.15); timp = lambda t, n, v, d=1.2: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.3); gong = lambda t, w, g=.8, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.2); swell = lambda t, w, g=.7, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off); tri = lambda t, g=.4: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.04, rel=.10)
def brushes(t0, n=4, v=.5):
    for q in range(n):
        t = t0 + q * B; stir(t, .36, .20 + .10 * v if q % 2 == 0 else .30 + .12 * v, q + int(t0)); q % 2 and br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .10 + .22 * v, .55, cut=6500); q % 2 and foot(t, .22 + .3 * v); q % 2 and br.hit(t + .262, D + 'snare_main/snare_hit_vl*_top.wav', .05 + .10 * v, .40, cut=6000)
def swing(t0, n=4, v=.6, bs=1):
    for q in range(n):
        t = t0 + q * B; ride(t, v * (1 if q % 2 else .8)); q % 2 and ride(t + .262, v * .6); q % 2 and foot(t, .5); kick(t, .10 + .12 * v); q % 2 and bs and snare(t, .16 + .30 * v, .6, cut=8000); q % 2 and rnd.random() < .45 and snare(t + .262, .12 + .1 * v, .45)
def walk(t0, ns, v=.62, d=.92):
    for i, n in enumerate(ns):
        bass.note(t0 + i * B - .006, n, d * B, v + (.05 if i % 2 == 0 else 0), rel=.06)
        if rnd.random() < .24: bass.note(t0 + i * B + .262, n if rnd.random() < .7 else n + 12, .08, v * .42, rel=.05)
def snap(t, v=.5):                                                              # two fingers: the rim of the drum and a dry pluck of the lowest string
    br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .30, .60 * v, d=.03, rel=.03, cut=5200); cpz.note(t, 31, .03, .30 * v, rel=.02)
SW = [(0, .72), (.18, .95), (.6, 1), (1, .62)]
def tune(p, t0, L, v=.6, bend=.8, vib=26, tr=0, **o):                           # (beat, note, beats): leans into the note, swells, the vibrato comes late
    for i, (k, n, l) in enumerate(L):
        d = l * B * .96; p.note(t0 + sw(k) * B + .008, n + tr, d, v * (1.06 if l > 1.2 else .96), bend=bend * (1 if i == 0 or l > 1 else .35), bt=.08, vib=vib if d > .35 else 0, swell=SW if d > .45 else None, at=.010, rel=.08, **o)
def horns(t, ns, d, v, fall=0):                                                 # the section: open trumpets over trombones, and a bite in front of each
    for n in ns: (opn if n > 58 else bones).note(t, n, d, v * rnd.uniform(.94, 1.05), at=.008, rel=.06, bend=.3, bt=.05, fall=fall); (stab if n > 58 else bst).note(t, n, .12, v * .75, hum=.002)
def comp(t, ns, d, v): piano.chord(t, ns, d, v, .002, rel=.05)
def tutti(t, ns, d, v, low=29, fall=0): horns(t, ns, d, v, fall); comp(t, [low, low + 12] + [n for n in ns if n < 70], d * 1.2, min(1, v)); bass.note(t, low, d, v); tuba.note(t, max(31, low), min(d, .4), v); kick(t, v); drum(t, v * .9); snare(t, v * .8)
# the chords: F minor, then the whole band half a step up, a dominant that bites, and home
Fm, FmM, Gb, C7, Bb, Db, Eb = [56, 60, 62, 67], [56, 60, 64, 67], [58, 61, 64, 68], [58, 64, 68, 75], [56, 61, 65, 68], [56, 60, 65, 68], [55, 61, 65, 70]
RIFF = [[(0, 77, .9), (1, 75, .4), (1.5, 72, 1.0), (2.5, 74, .4), (3, 75, .4), (3.5, 72, 1.6)], [(1.5, 68, .4), (2, 70, .4), (2.5, 71, .4), (3, 72, .8)], [(0, 78, .9), (1, 77, .4), (1.5, 73, 1.0), (2.5, 75, .4), (3, 77, .4), (3.5, 73, 1.6)], [(1, 70, .4), (1.5, 72, .4), (2, 73, .4), (2.5, 76, .8), (3.5, 79, .5)]]

# ===== 0-3.2 · the lamp, the television, a name
gl.note(.42, 84, .8, .5, rel=.4); bass.note(.40, 29, .9, .55); piano.chord(.40, [29, 41], 1.4, .42); swell(.05, 'Short', .22, .72, .2); ct.note(.8, 41, 2.3, .30, at=.8, rel=.1)
for i, n in enumerate((68, 72, 74, 79)): vib.note(.82 + i * .055, n, 1.0, .34 + .03 * i, rel=.3); bow.note(.85 + i * .04, n, 1.2, .24, at=.4, rel=.3)
horns(2.0, [56, 60, 62, 67], .60, .52); comp(2.0, [29, 41, 56, 62, 67], .7, .5); kick(2.0, .7); drum(2.0, .5); gl.note(2.0, 91, .8, .5); ride(2.0, .5); snap(2.4, .7); snap(2.8 + .0, .5)
walk(2.4, [36, 40], .7); [snare(3.0 + q * .067, .14 + .08 * q, .5) for q in range(3)]
# ===== 3.2-6.4 · she looks up: a bass, two fingers, a left hand
walk(3.2, [41, 44, 46, 47], .66); walk(4.8, [48, 44, 43, 36], .66); [snap(3.2 + q * B, .95) for q in (1, 3, 5, 7)]; brushes(3.2, 8, .34)
comp(3.20 + .262, Fm, .10, .32); comp(4.8 + .262, Fm, .10, .30); comp(5.6 + .262, C7, .22, .36); vib.note(3.62, 84, .6, .34); vib.note(3.88, 79, .5, .28); tune(vib, 4.8, [(2, 75, .5), (2.5, 74, .5), (3, 72, .5), (3.5, 67, .5)], .40, 0, 0)
# ===== 6.4-11.2 · into the page: the riff
crash(6.4, .55, 1.4); tutti(6.4, Fm, .16, .82)
swing(6.4, 8, .56); walk(6.4, [41, 44, 46, 47], .74); walk(8.0, [48, 47, 46, 43], .70); tune(tpt, 6.4, RIFF[0], .92, 1.0, 28); tune(tpt, 8.0, RIFF[1][:2], .60, .5)
comp(7.2 + .262, Fm, .12, .40); comp(8.262, Fm, .10, .34); brushes(8.0, 4, .3)
# the folders come out of the screen: one step up for each
walk(9.6, [42, 44, 46, 48], .78); swing(9.6, 4, .50, 0); vt.chord(9.6, [70, 73, 76], 1.56, .52, at=1.1, rel=.03); ct.chord(9.6, [42, 48], 1.56, .5, at=1.0, rel=.03); swell(9.65, 'Long', .6, 1.53, 1.0)
for i, n in enumerate((70, 73, 76, 78, 80, 82, 85)): pz.note(9.6 + i * .2, n, .16, .62 + .03 * i, hum=.001); vib.note(9.6 + i * .2, n + 12, .5, .40 + .04 * i, hum=.001); cpz.note(9.6 + i * .2, n - 24, .16, .5)
[snare(10.8 + q * .1, .22 + .10 * q, .6) for q in range(4)]
# ===== 11.2-14.4 · seven folders, seven blows
STEP = [[53, 56, 60, 65], [55, 58, 61, 67], [56, 60, 63, 68], [58, 61, 65, 70], [60, 63, 66, 72], [61, 65, 68, 73], [64, 68, 70, 76]]; LOW = [41, 40, 39, 37, 36, 34, 36]
for i in range(7): t = 11.2 + i * B; tutti(t, STEP[i], .14 if i < 6 else .30, .74 + .035 * i, LOW[i] - 12 if LOW[i] > 40 else LOW[i]); timp(t, LOW[i] if LOW[i] < 42 else 41, .45 + .06 * i, .35); i % 2 and snare(t + .262, .4, .6); ride(t + .262, .4)
crash(11.2, .7, 1.2); crash(13.6, .8, 1.0); [snare(14.0 + q * .1, .36 + .14 * q, .8) for q in range(4)]; [tom(14.0 + q * .1, .3 + .12 * q, 1.2 - .1 * q) for q in range(4)]
# ===== 14.4-17.6 · let's find something: on tiptoe
bass.note(14.4, 41, .30, .7); comp(14.4, [41, 53, 56, 62], .12, .5); walk(14.4 + B, [44, 46, 47], .58); walk(16.0, [48, 47, 46, 36], .60); [snap(14.4 + q * B, .95) for q in (1, 3, 5, 7)]; brushes(14.4, 8, .26)
tune(sax, 14.4, [(.5, 60, .4), (1, 63, .4), (1.5, 65, .8)], .44, 1.0, 18); vib.note(16.6, 80, .5, .30); vib.note(16.86, 79, .5, .28); vib.note(17.0 + .02, 85, .7, .46); gl.note(17.02, 97, .5, .4); comp(17.2 + .1, C7, .16, .46); [snare(17.3 + q * .1, .2 + .1 * q, .5) for q in range(3)]
# ===== 17.6-22.4 · the cards: dealt in one breath; then a note for each that turns
for q in range(12): pz.note(17.58 + q * .032, 65 + [0, 3, 7, 10][q % 4] + 12 * (q // 4) - 12, .06, .40 + .02 * q, hum=.001); snare(17.58 + q * .032, .16 + .015 * q, .40, cut=7000)
tutti(17.6, Fm, .16, .78); swing(17.6, 12, .60); walk(17.6, [41, 44, 48, 47], .76); walk(19.2, [46, 44, 43, 42], .76); walk(20.8, [41, 39, 37, 36], .72)
for t, n in ((18.0, 72), (18.4, 75), (18.8, 77)): pz.note(t + .10, n, .14, .85); vib.note(t + .10, n + 12, .6, .55); stab.chord(t + .16, [n - 12, n - 5], .09, .55); snare(t + .16, .5, .7); cpz.note(t + .10, n - 24, .14, .7)
horns(19.2, [58, 61, 64, 70], .12, .70); horns(19.2 + .262, [58, 61, 64, 70], .22, .86, .5)
RUN = [65, 67, 68, 70, 72, 73, 76, 77, 79, 80, 82, 84, 82, 85, 84, 87, 85, 88, 87, 89, 91, 92]
for q, n in enumerate(RUN): t = 19.6 + .11 * q + .12; pz.note(t, n, .07, .56 + .012 * q, hum=.001); vib.note(t, n if n > 76 else n + 12, .20, .30 + .012 * q, hum=.001); snare(t, .14 + .010 * q, .34, cut=7500)
for t, ns, v, d in ((20.0, Fm, .52, .10), (20.262 + .4, [55, 58, 61, 65], .46, .10)): horns(t, ns, d, v)
bones.note(20.95, 53, .30, .30, bend=.4); bones.note(21.4, 49, .30, .30, bend=.4); horn.note(20.8, 60, 1.4, .30, at=.2, rel=.2); swell(21.3, 'Short', .4, 1.08, .1); tutti(22.0, [58, 64, 68, 73], .20, .80, 36)
# ===== 22.4-27.2 · in the dark: one string that repeats itself, a bowed bell, a light that passes
for j in range(3):
    for k, n, a in ((0, 29, .8), (.5, 41, .5), (1.5, 40, .55), (2, 41, .7), (3, 44, .6), (3.5, 42, .55)):
        t = 22.4 + 1.6 * j + sw(k) * B
        if t < 25.58: bass.note(t, n, .20, .62 * a + .22, rel=.05); cpz.note(t, n + 12, .14, .52 * a + .05 * j)
    if j < 2: [foot(22.4 + 1.6 * j + q * B, .34) for q in (1, 3)]; stir(22.4 + 1.6 * j, 1.5, .22, j)
for t, n in ((22.4, 80), (23.2, 79), (24.0, 78), (24.8, 76)): bow.note(t, n, 1.1, .46, at=.25, rel=.35); vib.note(t + .26, n + 5, .6, .28); gl.note(t + .26, n + 17, .4, .20)
ct.chord(24.0, [41, 47], 1.54, .46, at=1.2, rel=.03); vt.chord(24.4, [77, 80, 83], 1.14, .44, at=.9, rel=.03); swell(24.4, 'Short', .55, 1.17, .05); [timp(25.0 + q * .067, 36, .14 + .06 * q, .07) for q in range(8)]
tutti(25.6, [56, 60, 64, 67, 71], .55, 1.0); crash(25.6, .9); timp(25.6, 29, .9, 1.0); gl.note(25.6, 91, .8, .6)      # the lamp of the room
for i, (t, n) in enumerate(((25.86, 72), (26.0, 75), (26.13, 77), (26.27, 80), (26.4, 83))): stab.note(t, n, .10, .62 + .05 * i); snare(t, .4 + .05 * i, .6); vib.note(t, n + 12, .5, .42)
swing(26.4, 2, .6); walk(26.4, [44, 42], .78); horns(26.8, [58, 64, 68, 73], .16, .85); [snare(26.93 + q * .09, .3 + .15 * q, .7) for q in range(3)]
# ===== 27.2-30.4 · the receipts: a question, half an answer, and the other half
swing(27.2, 8, .46, 0); walk(27.2, [41, 44, 46, 48], .72); walk(28.8, [37, 41, 44, 48], .74); comp(27.2, Fm, .14, .5); tune(pz, 27.2, [(0, 72, .3), (.5, 75, .3), (1, 77, .3)], .62, 0, 0)
for t, c, top in ((28.0, [56, 60, 65], 80), (28.8, [56, 60, 65, 68], 84)): horns(t + .20, c, .14 if t < 28.5 else .55, .72 if t < 28.5 else .92); vib.note(t + .20, top, .9, .62); gl.note(t + .20, top + 12, .6, .5); snare(t + .20, .6, .7); kick(t + .2, .7); pz.note(t + .2, top, .15, .8)
tune(tpt, 28.8, [(1.5, 77, .4), (2, 80, .4), (2.5, 82, .4), (3, 84, .8)], .80, .6, 24); [snare(30.0 + q * .1, .3 + .13 * q, .8) for q in range(4)]
# ===== 30.4-33.6 · case closed: the riff, with the mute off
tutti(30.4, [53, 56, 60, 65, 72], .30, 1.0); timp(30.4, 29, 1, 1.2); crash(30.4, .9, 1.6); gong(30.4, 'mf', .3, 2.0); swing(30.4, 8, .72); walk(30.4, [41, 44, 46, 47], .82); walk(32.0, [42, 46, 49, 48], .82)
for p, v, tr in ((opn, .86, 0), (sax, .55, -12)): tune(p, 30.4, [(1, 75, .4), (1.5, 72, 1.0), (2.5, 74, .4), (3, 75, .4), (3.5, 77, .5)], v, .7, 24, tr); tune(p, 32.0, RIFF[2], v, 1.0, 26, tr)
[bones.note(t, n, .5, .62, bend=.3, at=.02) for t, n in ((30.8, 48), (31.6, 51), (32.0, 54), (32.8, 49))]; swell(31.2, 'Short', .4, .82, .3); gl.note(32.8, 90, .8, .55); vib.chord(32.8, [66, 70, 73, 78], .7, .42, .02); horns(33.2, [58, 64, 68, 73], .22, .9, .6); snare(33.2, .8)
# ===== 33.6-36.8 · two drawers for everybody: light feet, two bells
swing(33.6, 8, .44, 0); walk(33.6, [41, 48, 44, 41], .70); walk(35.2, [37, 44, 41, 40], .70); comp(33.6, Fm, .14, .5); kick(33.6, .7)
for t, c, top in ((34.4, [60, 65, 68, 72], 84), (34.8, [61, 65, 70, 73], 89)): vib.chord(t, [c[1], c[2], c[3], top - 5], .8, .52, .012); gl.note(t, top, .8, .72); gl.note(t + .06, top + 7, .6, .5); horns(t, c, .12, .56); tri(t, .22); snare(t, .4, .6)
tune(tpt, 35.2, [(0, 80, .8), (1, 77, .4), (1.5, 75, .4), (2, 72, .8), (3, 70, .4), (3.5, 71, .4)], .74, .8, 24); comp(35.2 + .262, Db, .12, .40); comp(36.0 + .262, C7, .12, .42)
# ===== 36.8-40 · fifty thousand, five times
comp(36.8, [36, 48, 58, 64], .2, .6); ct.chord(36.8, [36, 43], 1.9, .5, at=1.4, rel=.04); foot(36.8, .4)
PILE = [[55, 58, 64, 67], [56, 60, 65, 68], [58, 61, 67, 70], [60, 64, 70, 73], [61, 65, 68, 72, 77]]; PL = [36, 36, 36, 36, 29]
for i in range(5):
    t = 37.2 + i * B; tutti(t, PILE[i], .13 if i < 4 else 1.0, .66 + .08 * i, PL[i]); [gl.note(t - .10 + q * .024 * 3, 84 + [0, 3, 7, 10][q] + 2 * i, .15, .30 + .04 * i, hum=.001) for q in range(4)]; timp(t, 36 if i < 4 else 29, .5 + .1 * i, .4); snare(t + .262, .3 + .05 * i, .6)
crash(38.8, .95, 1.4); swing(38.8, 3, .66); walk(38.8 + B, [44, 46], .8); vib.chord(38.82, [68, 72, 77, 80], 1.0, .5, .02); [snare(39.6 + q * .1, .3 + .13 * q, .8) for q in range(4)]
# ===== 40-41.6 · got it: everybody stops
tutti(40.0, [58, 64, 68, 75], .14, .92, 36); snap(40.4, .9); bass.note(40.4, 37, .24, .5); snap(41.2, .9); tune(pz, 40.0, [(1.0, 73, .2), (1.5, 72, .2)], .5, 0, 0); [snare(41.4 + q * .067, .3 + .18 * q, .8) for q in range(3)]; tom(41.4, .5, 1.2); tom(41.5, .6, 1.0)
# ===== 41.6-44.8 · five padlocks: the loudest of it
crash(41.6, 1, 1.8); swing(41.6, 8, .80); walk(41.6, [41, 44, 46, 47], .88); walk(43.2, [48, 46, 44, 43], .88)
for i, (t, c) in enumerate(((41.6, [56, 60, 65, 72, 77]), (42.0, [58, 61, 65, 73, 78]), (42.4, [60, 63, 68, 75, 80]), (42.8, [61, 65, 70, 77, 82]), (43.2, [63, 67, 72, 79, 84]))): horns(t, c, .16 if i < 4 else .50, .88 + .02 * i, .0 if i < 4 else .5); comp(t, [n - 12 for n in c[:3]], .14, .7); drum(t, .7); kick(t, 1); gl.note(t + .02, 84 + 2 * i, .4, .55); tri(t + .16, .10); i < 4 and snare(t + .262, .55, .7)
tune(opn, 43.2, [(1.5, 82, .4), (2, 80, .4), (2.5, 77, .4), (3, 75, .4), (3.5, 72, .4)], .84, .5, 20); tune(sax, 43.2, [(1.5, 70, .4), (2, 68, .4), (2.5, 65, .4), (3, 63, .4), (3.5, 60, .4)], .6, .5, 20); horns(44.0, [56, 60, 62], .3, .6); [snare(44.4 + q * .1, .35 + .15 * q, .8) for q in range(4)]
# ===== 44.8-49.6 · every day: the riff again, and a page torn off on the beat
crash(44.8, .8, 1.6); tutti(44.8, Fm, .16, .88); swing(44.8, 12, .68); walk(44.8, [41, 44, 46, 47], .82); walk(46.4, [48, 47, 46, 43], .82); walk(48.0, [42, 46, 48, 40], .84)
tune(tpt, 44.8, RIFF[0], .92, 1.0, 28); tune(sax, 44.8, RIFF[0], .55, .8, 20, -12); tune(tpt, 46.4, RIFF[1], .86, .6); tune(sax, 46.4, RIFF[1], .5, .6, 20, -12)
for t, a in ((45.6, 72), (47.2, 73)): [vib.note(t + q * .033, a + [0, 3, 5, 8, 10, 12, 15, 17][q], .3, .34 + .02 * q, hum=.001) for q in range(8)]; swell(t - .15, 'Short', .35, .4, .5)
for t, n in ((46.0, 36), (46.4, 41), (47.6, 36)): drum(t, .6); tom(t, .5, .9); horns(t, [n + 20, n + 24, n + 27], .10, .60)
for p, v, tr in ((opn, .88, 0), (sax, .6, -12)): tune(p, 48.0, [(0, 78, .9), (1, 77, .4), (1.5, 73, 1.0), (2.5, 76, .4), (3, 79, .4), (3.5, 82, .4)], v, .9, 26, tr)
[bones.note(t, n, .5, .6, bend=.3, at=.02) for t, n in ((48.0, 54), (48.8, 49), (49.2, 48))]; [snare(49.2 + q * .1, .3 + .14 * q, .8) for q in range(4)]
# ===== 49.6-52.8 · hey you: a bass, two fingers, her voice; and the wink
tutti(49.6, Fm, .12, .62); walk(49.6 + B, [44, 46, 47], .58); walk(51.2, [48, 47], .56); [snap(49.6 + q * B, .95) for q in (1, 3, 5)]; brushes(49.6, 5, .26)
vib.chord(51.77, [68, 72, 75, 80, 84], .9, .62, .014, rel=.3); gl.note(51.78, 92, 1.0, .80); gl.note(51.84, 99, .9, .62); tri(51.77, .32); bass.note(51.77, 41, .5, .55); pz.note(51.77, 84, .2, .6); swell(52.0, 'Short', .55, .78, .30); [snare(52.4 + q * .067, .2 + .10 * q, .7) for q in range(6)]; tom(52.6, .5, 1.1); tom(52.7, .7, .95)
# ===== 52.8-59.2 · the sign: a chord for each word, and the five notes with which every file closes
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.15, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .70, at=.02, rel=.15, off=.02, bend=.2); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.2); kick(t, .8); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .7)
night(52.8, 29, [53, 56, 60, 65, 72], 1.0, .30); crash(52.8, 1, 1.6); night(53.2, 37, [53, 56, 60, 68, 73], .96, .30); night(53.6, 36, [52, 58, 61, 68, 75], .96, .70); crash(53.6, .6, 1.2); timp(52.8, 29, .8, .4); timp(53.2, 37, .8, .4); timp(53.6, 36, .9, .9)
swing(54.4, 8, .56); walk(54.4, [41, 44, 46, 47], .72); walk(56.0, [48, 46, 43, 36], .72); tune(tpt, 54.4, RIFF[0], .80, 1.0, 28); vib.note(54.45, 84, .8, .4); comp(54.4 + .262, Fm, .12, .4); comp(55.2 + .262, Fm, .12, .36); tune(tpt, 56.0, [(1.5, 68, .4), (2, 70, .4), (2.5, 71, .4)], .70, .5); horns(56.0, [55, 58, 61, 65], .14, .55); vt.chord(56.4, [70, 73, 76], .78, .36, at=.5, rel=.04)
for k, n, l in ((0, 72, .8), (1, 77, .8), (2, 79, .8), (3, 80, .8), (4, 81, 3.4)): t = 57.2 + k * B * .667; [p.note(t, n + tr, l * B if k < 4 else 1.25, v, bend=.4, bt=.06, at=.012, rel=.12, vib=24 if k == 4 else 0) for p, v, tr in ((tpt, .8, 0), (opn, .5, 0), (sax, .45, -12))]; vib.note(t, n + 12, .5, .4)
bass.note(57.2, 36, .5, .7); bass.note(57.73, 31, .5, .7); T_ = 57.2 + 4 * B * .667
night(T_, 29, [53, 57, 60, 67, 74], .80, 1.15); vib.chord(T_ + .02, [69, 72, 76, 79], 1.1, .4, .02); crash(T_, .5, 1.2); gl.note(T_ + .02, 93, .8, .5); [snare(57.73 + q * .089, .2 + .08 * q, .6) for q in range(6)]

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
