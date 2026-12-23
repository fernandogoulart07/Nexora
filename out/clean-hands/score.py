"""The music of CLEAN HANDS: an original piece for a small band in E minor, 100 to the minute, that walks on tiptoe (a beat = 0.6 s, a bar = 2.4 s; every
cut falls on a beat). A clarinet in its lowest register asks, the bassoon answers; two fingers snap; bongos are the fingers on the table. Every hand
that turns has its own chord: brass when it is red, one bell when it is clean. It closes with the five notes that end every file. Played by band.py.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 73.0; B = .6; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
bass, piano, vib, bow, gl = P('bass', width=.5), P('piano', pan=-.20, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7)
tpt, opn, bones, bst, tuba, horn, stab, sax = P('trumpet', pan=.10), P('open', pan=.24), P('bone', pan=-.14), P('bonest', pan=-.20), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28), P('sax', pan=-.24)
ct, vt, vln, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('violin', pan=.34), P('viola', pan=.02), P('pizz', pan=.36), P('cpizz', pan=-.36)
clar, clst, bsn, bsst, flu, harp, bon = P('clar', pan=-.12), P('clst', pan=-.12), P('bsn', pan=.20), P('bsst', pan=.20), P('flute', pan=.30), P('harp', pan=-.36, width=.9), P('bongo', pan=.22, width=1)
dr, br, orc = P('drums', width=1), P('brush', width=1), P('orch', width=1)
E8 = .662 * B; sw = lambda b: int(b) + (.662 if abs(b % 1 - .5) < .01 else b % 1)              # swung eighths, in beats
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
ride = lambda t, v: dr.hit(t, D + 'ride/ride_vl*.wav', v, .55); foot = lambda t, v=.5: dr.hit(t, D + 'hat_foot/hh_foot_vl*.wav', v, .5); snare = lambda t, v, g=.9, **o: dr.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, g, **o); kick = lambda t, v: dr.hit(t, D + 'kick_buzz/buzz_kick_with*_vl*.wav', v, .9); crash = lambda t, v, d=None: dr.hit(t, D + 'crash/crash_vl*.wav', v, .8, d=d, rel=.2); tom = lambda t, v, r=1: dr.hit(t, D + 'tom_floor/tom_floor_vl*.wav', v, .9, rate=r)
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.15); timp = lambda t, n, v, d=1.2: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.3); gong = lambda t, w, g=.8, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.2); swell = lambda t, w, g=.7, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off); tri = lambda t, g=.4: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.04, rel=.10)
def brushes(t0, n=4, v=.5):
    for q in range(n):
        t = t0 + q * B; stir(t, .36, .20 + .10 * v if q % 2 == 0 else .30 + .12 * v, q + int(t0)); q % 2 and br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .10 + .22 * v, .55, cut=6500); q % 2 and foot(t, .22 + .3 * v); q % 2 and br.hit(t + E8, D + 'snare_main/snare_hit_vl*_top.wav', .05 + .10 * v, .40, cut=6000)
def swing(t0, n=4, v=.6, bs=1):
    for q in range(n):
        t = t0 + q * B; ride(t, v * (1 if q % 2 else .8)); q % 2 and ride(t + E8, v * .6); q % 2 and foot(t, .5); kick(t, .10 + .12 * v); q % 2 and bs and snare(t, .16 + .30 * v, .6, cut=8000); q % 2 and rnd.random() < .45 and snare(t + E8, .12 + .1 * v, .45)
def walk(t0, ns, v=.62, d=.92):
    for i, n in enumerate(ns):
        bass.note(t0 + i * B - .006, n, d * B, v + (.05 if i % 2 == 0 else 0), rel=.06)
        if rnd.random() < .24: bass.note(t0 + i * B + E8, n if rnd.random() < .7 else n + 12, .08, v * .42, rel=.05)
CL = '/home/user/sgossner/vcsl/Idiophones/Struck Idiophones/Claps/'; BG = CL.replace('Idiophones/Struck Idiophones/Claps/', 'Membranophones/Struck Membranophones/Bongos/')
def snap(t, v=.5):                                                              # two fingers: the driest part of one clap, an octave up, and the rim of the drum
    br.hit(t, CL + 'SoloClap_vl*.wav', .55, 1.15 * v, d=.022, rate=1.75, rel=.030); br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .22, .30 * v, d=.02, rel=.02, cut=5200)
def bgo(t, hi=1, v=.5, mute=0): bon.hit(t, BG + (('BongoH_HitMuted1' if mute else 'BongoH_Hit1') if hi else ('BongoL_HitMuted2' if mute else 'BongoL_Hit1')) + '_v*_rr*_Mid.wav', v, .5 + .5 * v)
def bongos(t0, n=4, v=.45):                                                     # the fingers go on under everything
    for q in range(n):
        t = t0 + q * B; bgo(t, 1, v * .8, 1); bgo(t + E8, 1, v * (.95 if q % 2 else .5), q % 2 == 0); q % 2 and bgo(t + B / 3, 0, v * .45, 1); q % 4 == 3 and bgo(t + E8 + .001, 0, v * .9)
def gliss(t, d, a, b, v=.5, sc=(0, 2, 3, 6, 7, 9, 10)):                          # harp: every string of the scale between two notes
    L = [n for n in range(min(a, b), max(a, b) + 1) if (n - 40) % 12 in sc]; L = L if b > a else L[::-1]; [harp.note(t + d * (i / len(L)) ** .92, n, .9, v * (.7 + .5 * i / len(L)), rel=.5, hum=.001) for i, n in enumerate(L)]
SW = [(0, .72), (.18, .95), (.6, 1), (1, .62)]
def tune(p, t0, L, v=.6, bend=.8, vib=26, tr=0, **o):                           # (beat, note, beats): leans into the note, swells, the vibrato comes late
    for i, (k, n, l) in enumerate(L):
        d = l * B * .96; p.note(t0 + sw(k) * B + .008, n + tr, d, v * (1.06 if l > 1.2 else .96), bend=bend * (1 if i == 0 or l > 1 else .35), bt=.08, vib=vib if d > .35 else 0, swell=SW if d > .45 else None, at=.010, rel=.08, **o)
def horns(t, ns, d, v, fall=0):                                                 # the section: open trumpets over trombones, and a bite in front of each
    for n in ns: (opn if n > 58 else bones).note(t, n, d, v * rnd.uniform(.94, 1.05), at=.008, rel=.06, bend=.3, bt=.05, fall=fall); (stab if n > 58 else bst).note(t, n, .12, v * .75, hum=.002)
def comp(t, ns, d, v): piano.chord(t, ns, d, v, .002, rel=.05)
def tutti(t, ns, d, v, low=29, fall=0): horns(t, ns, d, v, fall); comp(t, [low, low + 12] + [n for n in ns if n < 70], d * 1.2, min(1, v)); bass.note(t, low, d, v); tuba.note(t, max(31, low), min(d, .4), v); kick(t, v); drum(t, v * .9); snare(t, v * .8)
# the chords: E minor with its sixth, A minor, the dominant that bites
Em, Em9, Am, B7, C9, Fs = [55, 61, 64, 71], [55, 59, 61, 66], [55, 60, 64, 66], [57, 63, 67, 74], [58, 62, 64, 67], [57, 60, 64, 66]
W1, W2, W3, W4 = [40, 43, 45, 46], [47, 46, 45, 43], [45, 48, 45, 42], [35, 42, 39, 35]
ASK = [(.5, 59, .45), (1, 62, .45), (1.5, 64, 1.4), (3, 67, .45), (3.5, 66, .5)]; ANS = [(0, 64, .45), (.5, 63, .45), (1, 62, .45), (1.5, 59, 1.6)]
TAPS, FAN, CHIP = [[1.2, .075], [2.4, .075], [3.0, .075], [3.6, .075], [4.2, .05]], [21.0 + .15 * i for i in range(11)], [14.4 + .1 * i for i in range(13)]

# ===== 0-4.8 · a lamp, and four fingers that wait
bass.note(.60, 28, 1.6, .74); piano.chord(.60, [28, 40, 47], 1.7, .40, .004); swell(.10, 'Short', .22, .52, .3); vib.chord(.62, [66, 71, 73], 1.4, .34, .05, rel=.4)
for b, d in TAPS: [bgo(b - .225 + i * d, i < 3, .40 + .12 * i, i < 3) for i in range(4)]
snap(1.8, .85); snap(3.0, .85); snap(4.2, .9); gliss(1.42, .40, 52, 83, .42); bass.note(1.8, 40, .5, .70); vib.chord(1.82, [67, 73, 78, 83], 1.8, .46, .02, rel=.5); bow.note(1.82, 78, 2.2, .40, at=.5, rel=.4); gl.note(1.82, 95, 1.2, .46); ct.chord(1.8, [40, 47], 2.6, .30, at=.6, rel=.2)
walk(2.4, [43, 45], .62); walk(3.6, [46, 47], .64); bass.note(4.2 + E8, 42, .16, .5); stir(2.4, 1.1, .22); stir(3.6, 1.1, .24, 1)
# ===== 4.8-9.6 · low lights, slow bass
walk(4.8, W1, .80); walk(7.2, W2, .80); bass.note(6.62 + .02, 34, .5, .74, bend=2.2, bt=.22); [snap(4.8 + q * B, .95) for q in (1, 3, 5, 7)]; brushes(4.8, 8, .34)
comp(4.8 + E8, Em9, .12, .34); comp(6.0 + E8, Em9, .10, .30); comp(7.2 + E8, Em9, .12, .32); comp(8.4 + E8, B7, .30, .38); vib.note(5.16 + .04, 83, .6, .32); tune(clar, 7.2, [(1.5, 55, .45), (2, 59, .45), (2.5, 61, .45), (3, 63, .9)], .46, .4, 14); vib.note(8.80, 78, .5, .34); vib.note(8.80 + .13, 75, .6, .32)
# ===== 9.6-14.4 · his hands: the question, very politely
walk(9.6, W1, .66); walk(12.0, W3, .70); brushes(9.6, 8, .28); bongos(9.6, 8, .36); [snap(9.6 + q * B, .7) for q in (1, 5, 7)]; comp(9.6, Em, .14, .42)
tune(clar, 9.6, ASK[:2], .50, .5, 16); gliss(10.93, .46, 59, 90, .50); swell(10.9, 'Short', .22, .50, .3)
vib.chord(12.0, [67, 71, 76, 79], 1.6, .58, .012, rel=.4); gl.note(12.0, 88, 1.0, .62); tri(12.0, .24); horns(12.0, Am, .12, .40); bass.note(12.0, 33, .5, .72)
tune(clar, 12.0, [(1, 60, .45), (1.5, 64, .9), (2.5, 66, .45), (3, 67, .45), (3.5, 63, .6)], .62, .5, 18); comp(12.6 + E8, Am, .12, .36); comp(13.8 + E8, B7, .16, .40); [bgo(14.0 + q * .1, q % 2, .3 + .1 * q) for q in range(4)]
# ===== 14.4-19.2 · thirteen chips, one string for each; and then nothing
RUN = [52, 54, 55, 57, 59, 61, 64, 66, 67, 69, 71, 73, 76]; bass.note(14.4, 40, .3, .7); snap(15.0, .7)
for i, (t, n) in enumerate(zip(CHIP, RUN)): pz.note(t, n + 12, .09, .58 + .025 * i, hum=.001); harp.note(t, n, .5, .42 + .03 * i, hum=.001); vib.note(t, n + 12, .28, .30 + .02 * i, hum=.001); i % 2 == 0 and clst.note(t, n, .07, .44 + .02 * i, hum=.002); snare(t, .10 + .012 * i, .32, cut=7000)
tutti(15.6, [55, 59, 64, 69], .15, .70, 28); vib.chord(15.6, [76, 81, 83], .8, .46, .01); walk(16.2, [42], .70); ct.chord(15.9, [42, 48], .86, .46, at=.7, rel=.02); vt.chord(15.9, [72, 76, 81], .86, .44, at=.7, rel=.02); swell(16.0, 'Short', .55, .79, .25)
gliss(16.42, .34, 88, 57, .56); gl.note(17.10, 95, .9, .34); harp.note(17.10, 83, .8, .34)                                         # gone: one bell in the empty hand
bass.note(17.4, 40, .22, .52); bass.note(18.0, 43, .22, .50); bass.note(18.6, 42, .22, .52); snap(18.0, .9); snap(18.6 + E8, .5); tune(bsn, 16.8, [(1.5, 47, .45), (2, 50, .45), (2.5, 52, .9)], .60, .4, 12); clst.note(18.0 + E8, 63, .10, .5); clst.note(18.6, 62, .10, .46); stir(17.4, 1.6, .22, 2)
# ===== 19.2-24 · a shadow opens like a fan
bass.note(19.2, 28, 1.6, .70); piano.chord(19.2, [28, 40], 1.5, .5); ct.chord(19.2, [40, 46], 1.74, .44, at=.3, rel=.05); tune(bsn, 19.2, [(0, 52, .45), (.5, 51, .45), (1, 50, .45), (1.5, 47, 1.3)], .66, .5, 14); vib.note(19.75, 76, .6, .34); timp(19.2, 28 + 12, .4, 1.0)
CLIMB = [52, 55, 58, 61, 63, 64, 67, 70, 73, 75, 76]
for i, (t, n) in enumerate(zip(FAN, CLIMB)):
    v = .50 + .042 * i; clst.note(t, n, .11, v); pz.note(t, n + 12, .12, v, hum=.001); bsst.note(t, n - 12, .11, v); (stab if n > 58 else bst).note(t, n, .10, .36 + .045 * i, hum=.002); snare(t, .16 + .05 * i, .5); i % 2 == 0 and tom(t, .26 + .05 * i, 1.25 - .05 * i); vib.note(t, n + 12, .3, .3 + .02 * i, hum=.001)
vt.chord(21.0, [70, 75, 79], 1.6, .50, at=1.2, rel=.03); ct.chord(21.0, [40, 46], 1.6, .55, at=1.0, rel=.03); swell(21.3, 'Short', .55, 1.33, .1)
tutti(22.8, [52, 58, 61, 67, 73], .62, .96, 28, 1.2); crash(22.8, .75, 1.8); timp(22.8, 40, .9, 1.2); gong(22.8, 'mf', .24, 1.6); tune(clar, 22.8, [(1.5, 64, .3), (2, 63, .3), (2.5, 62, .3), (3, 59, .6)], .5, .3, 0) if 0 else None
[bass.note(t, n, .2, .55) for t, n in ((23.4, 34), (23.4 + E8, 35))]; bsst.note(23.4, 46, .12, .5); bsst.note(23.4 + E8, 47, .12, .55)
# ===== 24-28.8 · the lamp dies; the torch; her eyes
bass.note(24.0, 40, .5, .6); vib.chord(24.0, [67, 73, 78], .56, .44, .01, rel=.03); comp(24.0, Em9, .5, .4)                         # cut by the switch at 24.6
dr.hit(24.92, D + 'kick_buzz/buzz_kick_with*_vl*.wav', .30, .8); dr.hit(25.10, D + 'kick_buzz/buzz_kick_with*_vl*.wav', .2, .7)
vt.chord(25.2, [83, 84], .5, .60, at=.005, rel=.5); stab.chord(25.2, [66, 72], .08, .40); bow.note(25.22, 90, 1.5, .5, at=.05, rel=.6); gl.note(25.22, 96, 1.0, .5); bass.note(25.2, 28, 1.0, .74); piano.chord(25.2, [28, 40], 1.6, .5)
for k, (n, a) in enumerate(((40, .8), (40, .4), (46, .7), (45, .55), (43, .7), (42, .6))): t = 26.4 + k * B * (2 / 3) + 0; t < 28.7 and (bass.note(t, n, .20, .60 * a + .2, rel=.05), cpz.note(t, n + 12, .14, .5 * a + .02 * k), bgo(t, k % 2, .22 + .03 * k, 1))
clar.note(26.0, 52, 2.1, .42, at=.5, vib=0, swell=[(0, .3), (.6, 1), (1, .7)], rel=.15); ct.chord(26.4, [40, 46, 52], 2.36, .52, at=1.9, rel=.03); vt.chord(27.0, [70, 76, 82], 1.76, .50, at=1.4, rel=.03); swell(26.9, 'Long', .60, 1.88, .7); [bgo(28.2 + q * .06, q % 2, .18 + .05 * q) for q in range(10)]
# ===== 28.8-31.2 · the light goes round
tutti(28.8, [58, 61, 64, 70], .18, .86, 34); crash(28.8, .7, 1.2)
SPIN = [76, 75, 73, 70, 73, 70, 67, 64, 67, 64, 61, 58, 61, 58, 55, 52]
for i in range(16): t = 28.8 + i * .15; clst.note(t, SPIN[i], .10, .52 + .015 * i); (vln if 0 else pz).note(t, SPIN[i] + 12, .10, .5, hum=.001); bsst.note(t, SPIN[i] - 24, .10, .5); snare(t, .22 + .035 * i, .55); bgo(t, i % 3 == 0, .4); i % 4 == 0 and tom(t, .4 + .02 * i, 1.2 - .02 * i)
ct.chord(29.4, [35, 41, 47], 1.76, .62, at=1.5, rel=.03); vt.chord(29.4, [71, 75, 81], 1.76, .60, at=1.5, rel=.03); swell(29.7, 'Short', .7, 1.48, .0); ride(29.4, .4); ride(30.0, .5); ride(30.6, .6); bass.note(29.4, 35, .5, .7); bass.note(30.0, 41, .5, .74); bass.note(30.6, 34, .5, .8)
# ===== 31.2-36 · red: there you are
RED = [[52, 58, 61, 64, 70], [53, 59, 62, 65, 71], [54, 60, 64, 69, 72], [51, 57, 60, 66, 72]]
tutti(31.24, RED[0], .34, 1.0, 28, .8); crash(31.24, .9, 1.6); timp(31.24, 40, .9, .9); gong(31.24, 'mf', .22, 1.5)
walk(31.8, [43, 45, 46], .74); swing(31.8, 3, .40, 0); snap(31.8, .7); snap(33.0, .8); tune(tpt, 31.2, [(3, 71, .4), (3.5, 70, .4)], .7, .4, 12); [snare(33.2 + q * .1, .26 + .14 * q, .7) for q in range(4)]
tutti(33.64, RED[1], .32, 1.0, 29, .8); crash(33.64, .8, 1.0); timp(33.64, 41, .9, .5); walk(34.2, [46], .8); swing(33.6, 2, .58); tune(opn, 33.6, [(1, 70, .3), (1.5, 72, .3)], .7, .3, 0)
horns(34.84, RED[2][1:4], .30, .84, .8); comp(34.84, [30, 42, 57], .3, .8); bass.note(34.84, 30, .4, .9); kick(34.84, .9); snare(34.84, .7); timp(34.84, 42, .7, .5); walk(35.4, [35], .8); swing(34.8, 2, .52); tune(tpt, 34.8, [(1, 66, .3), (1.5, 63, .3)], .7, .3, 0); snare(35.8, .4); snare(35.9, .5)
# ===== 36-38.4 · clean, clean, clean: a snap and a bell
for t, n, c in ((36.0, 83, [66, 71]), (36.6, 85, [67, 73]), (37.2, 88, [71, 76])): snap(t + .02, 1.0); gl.note(t + .04, n, .6, .62); harp.chord(t + .04, c + [n], .5, .50, .012, rel=.3); vib.note(t + .04, n - 12, .5, .5); bass.note(t, {36.0: 40, 36.6: 43, 37.2: 45}[t], .2, .66); clst.note(t + E8, c[0], .08, .42)
bass.note(37.8, 46, .5, .6, bend=1.0, bt=.2); clar.note(37.76, 58, .60, .40, bend=1.5, bt=.4, at=.1); stir(37.8, .56, .3)
# ===== 38.4-40.8 · one fingertip: one very small note
bass.note(38.4, 35, .5, .66); snap(38.42, .9); piano.chord(38.4, [35, 47], .5, .36); vt.chord(38.9, [82, 83], 1.5, .34, at=.8, rel=.15); bow.note(39.0, 87, 1.4, .36, at=.5, rel=.2); tpt.note(39.62, 76, .22, .56, bend=1.2, bt=.12); gl.note(39.62, 88, .8, .46); pz.note(39.62, 76, .12, .6)
[bgo(40.2 + q * .075, q % 2, .22 + .06 * q) for q in range(8)]; [snare(40.5 + q * .1, .2 + .12 * q, .6) for q in range(3)]
# ===== 40.8-45.6 · clean, clean, red; and a hand of brass
for t, n, c in ((40.8, 84, [67, 72]), (41.4, 86, [69, 74])): snap(t + .02, 1.0); gl.note(t + .04, n, .6, .62); harp.chord(t + .04, c + [n], .5, .50, .012, rel=.3); vib.note(t + .04, n - 12, .5, .5); bass.note(t, {40.8: 45, 41.4: 42}[t], .2, .66); clst.note(t + E8, c[0], .08, .42); snare(t + E8, .3, .5)
tutti(42.04, RED[3], .40, 1.0, 35, 1.0); crash(42.04, 1.0, 1.4); timp(42.04, 35 + 6, .9, .8); walk(42.6, [42], .84); swing(42.0, 2, .66); tune(opn, 42.0, [(1, 76, .3), (1.5, 75, .3)], .8, .3, 0); tune(sax, 42.0, [(1, 64, .3), (1.5, 63, .3)], .6, .3, 0); snare(43.0, .4); snare(43.1, .5)
gong(43.24, 'mp' if 0 else 'mf', .30, 2.4); bow.chord(43.24, [64, 70, 76], 2.0, .52, at=.06, rel=.4); vib.chord(43.26, [64, 70, 76, 82], 1.8, .5, .03, rel=.4); bass.note(43.2, 28, 1.6, .7); piano.chord(43.24, [28, 40, 46], 1.6, .5)
for q in range(8): t = 43.8 + q * .225; gl.note(t, [88, 94, 88, 94, 87, 93, 87, 93][q], .12, .26, hum=.001); harp.note(t, [64, 70, 64, 70, 63, 69, 63, 69][q], .3, .32, hum=.001); br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .2, .4, d=.012, rel=.015, rate=1.6)                                       # clockwork
bass.note(45.0, 34, .2, .6); bass.note(45.0 + E8, 35, .16, .6); stir(45.0, .5, .3)
# ===== 45.6-50.4 · what he did
walk(45.6, W1, .72); walk(48.0, W2, .74); [snap(45.6 + q * B, .95) for q in (1, 3, 5, 7)]; brushes(45.6, 8, .30); comp(45.6, Em9, .14, .40); comp(46.8 + E8, Em9, .10, .28); comp(48.0 + E8 - .04, B7, .10, .30)
horns(48.60, B7, .12, .48); comp(48.6, B7, .12, .5); vib.note(48.75, 79, .5, .36); vib.note(48.9, 75, .7, .36); tune(clar, 48.0, [(2, 55, .4), (2.5, 57, .4), (3, 58, .4), (3.5, 59, .4)], .54, .3, 0); [bgo(50.0 + q * .1, q % 2, .3 + .1 * q) for q in range(4)]
# ===== 50.4-55.2 · from above: the whole band, and five blows
crash(50.4, .7, 1.4); tutti(50.4, [55, 61, 64, 71], .16, .84, 28); walk(50.4, [40, 40, 41, 42], .86); walk(52.8, [35], .84); swing(50.4, 5, .62); bongos(50.4, 5, .4)
for (t, c), lo in zip(((51.0, RED[0]), (51.6, RED[1]), (52.2, RED[2]), (52.8, RED[3])), (28, 29, 30, 35)): horns(t, c, .16 if t < 52.7 else .60, .90, 0 if t < 52.7 else .8); comp(t, [n - 12 for n in c[:3]], .16, .75); drum(t, .75); kick(t, 1); timp(t, 40 if t < 52.7 else 41, .6, .4); gl.note(t + .02, c[-1] + 24, .4, .46)
tpt.note(52.5, 76, .12, .6); gl.note(52.5, 95, .4, .42); tune(opn, 50.4, [(1.5, 71, .3), (2.5, 74, .3), (3.5, 77, .3)], .72, .3, 0); crash(52.8, .8, 1.2)
snap(53.42, 1.0); gl.note(53.44, 90, 1.0, .72); harp.chord(53.44, [66, 71, 78, 90], 1.0, .56, .016, rel=.5); vib.chord(53.44, [66, 71, 73, 78], 1.2, .5, .012, rel=.4); tri(53.44, .24); bass.note(54.0, 39, .3, .6); snap(54.6, .9); bass.note(54.6, 35, .3, .6); clst.note(54.0 + E8, 63, .1, .46); clst.note(54.6, 66, .1, .46); clst.note(54.6 + E8, 69, .1, .5); stir(53.4, 1.7, .24, 1)
# ===== 55.2-60 · whose hands? a slow light on people without faces
bass.note(55.2, 45, .9, .66); bass.note(56.4, 40, .5, .6); bass.note(57.0, 42, .5, .62); bass.note(57.6, 35, 1.0, .70); bass.note(58.8, 41, .5, .6); bass.note(59.4, 34, .4, .6)
piano.chord(55.2, [45, 55, 60, 64, 71], 2.2, .40, .03, rel=.4); piano.chord(57.6, [35, 45, 51, 55, 62], 2.0, .42, .03, rel=.3); vla.chord(55.2, [55, 60], 2.3, .34, at=.6, rel=.3); vln.chord(55.2, [64, 71], 2.3, .32, at=.8, rel=.3); vla.chord(57.6, [51, 57], 2.2, .36, at=.6, rel=.1); vln.chord(57.6, [62, 67], 2.2, .34, at=.6, rel=.1); [stir(55.2 + q * 1.2, 1.1, .26, q) for q in range(4)]; [snap(55.2 + q * B, .55) for q in (1, 3, 5)]
tune(sax, 55.2, [(.5, 64, .45), (1, 67, .45), (1.5, 71, 1.5), (3, 69, .5), (3.5, 67, .5)], .66, 1.0, 30); tune(flu, 57.6, [(.25, 75, 1.2), (1.5, 74, .45), (2, 71, 1.7)], .52, .5, 20); vib.note(58.84, 67, .6, .34); vib.note(59.0, 63, .8, .34); clar.note(58.8, 57, .9, .36, at=.12, bend=.6)
# ===== 60-64.8 · real and public; the wink; the light goes
walk(60.0, W1, .72); walk(62.4, [47], .70); [snap(60.0 + q * B, .95) for q in (1, 3)]; brushes(60.0, 5, .28); comp(60.0, Em9, .12, .38); comp(61.2 + E8, Em9, .10, .28); bass.note(63.0, 34, .2, .6)
vib.chord(63.19, [66, 71, 73, 78, 83], .96, .62, .014, rel=.05); gl.note(63.20, 90, .9, .78); gl.note(63.26, 97, .8, .60); tri(63.19, .32); harp.chord(63.19, [71, 78, 83], .9, .5, .01, rel=.1); bass.note(63.19, 28, .96, .6, rel=.02); bow.note(63.2, 78, .98, .4, at=.2, rel=.02); snap(63.6, .8)
[bgo(64.575 + i * .075, i < 3, .44 + .12 * i, i < 3) for i in range(4)]                                                             # in the dark, four fingers
# ===== 64.8-72 · the sign, and the five notes with which every file closes
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.15, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .70, at=.02, rel=.15, off=.02, bend=.2); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.2); kick(t, .8); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .7)
bass.note(64.8, 35, .5, .6); swell(64.75, 'Short', .4, .62, .3); night(65.4, 28, [52, 55, 61, 64, 71], .96, 1.1); crash(65.4, .9, 1.8); timp(65.4, 40, .8, .9); night(66.6, 36, [52, 58, 62, 66, 74], .94, 1.0); crash(66.6, .6, 1.2); timp(66.6, 36, .8, .8)
walk(66.0, [38], .66); walk(67.2, [42], .66); brushes(65.4, 5, .4); bongos(66.6, 3, .4); tune(clar, 67.8, [(0, 59, .45), (.5, 63, .45)], .6, .3, 0); bass.note(67.8, 35, .5, .72); snap(67.2, .9)
for k, n, l in ((0, 71, .36), (1, 76, .36), (2, 78, .36), (3, 79, .36), (4, 80, 1.7)): t = 68.4 + k * .4; [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.14, vib=24 if k == 4 else 0) for p, v, tr in ((tpt, .8, 0), (opn, .5, 0), (clar, .6, -12))]; vib.note(t, n + 12, .5, .4); harp.note(t, n, .5, .5)
bass.note(68.4, 35, .5, .7); bass.note(69.2, 30, .5, .7); night(70.0, 28, [52, 56, 59, 66, 73], .80, 1.6); vib.chord(70.02, [68, 71, 75, 78], 1.5, .4, .02, rel=.4); crash(70.0, .5, 1.6); gl.note(70.02, 92, 1.0, .5); gliss(70.05, .7, 52, 88, .34, (0, 2, 4, 6, 7, 9, 11)); [snare(69.2 + q * .1, .2 + .08 * q, .6) for q in range(8)]

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
