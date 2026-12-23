"""The music of THE REPEAT OFFENDER: an original hot swing in C minor for a big band and a saloon piano, 144 to the minute (a beat = 5/12 s, a bar =
5/3 s; every cut falls on a beat). One riff, and it comes back again and again, half a tone higher: the case in one bar of music. The band stops with
each wheel, a coin is a note, the receipt is a line of eighths that never breathes; and when she pulls the plug, the band dies with the machine
(mix.py). It closes with the five notes that end every file. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 73.0; B = 5 / 12; b_ = lambda bar, q=0: (bar * 4 + q) * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
bass, piano, hk, vib, bow, gl, xy = P('bass', width=.5), P('piano', pan=-.20, width=.9), P('honky', pan=-.26, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7), P('xylo', pan=.32, width=.6)
tpt, opn, bones, bst, tuba, horn, stab, sax = P('trumpet', pan=.10), P('open', pan=.24), P('bone', pan=-.14), P('bonest', pan=-.20), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28), P('sax', pan=-.24)
ct, vt, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('pizz', pan=.36), P('cpizz', pan=-.36)
clar, clst, bsn, bsst, slo, slst, bon = P('clar', pan=-.12), P('clst', pan=-.12), P('bsn', pan=.20), P('bsst', pan=.20), P('slo', pan=.12), P('slst', pan=.12), P('bongo', pan=.22, width=1)
dr, br, orc, trap = P('drums', width=1), P('brush', width=1), P('orch', width=1), P('traps', width=1)
E8 = .64 * B; sw = lambda b: int(b) + (.64 if abs(b % 1 - .5) < .01 else b % 1)              # swung eighths, in beats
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

I_ = '/home/user/sgossner/vcsl/Idiophones/Struck Idiophones/'
wood = lambda t, v=.5, hi=1: trap.hit(t, I_ + 'Woodblock/wood_click_*.wav', v, .55 * v + .15, rate=1.12 if hi else .84); cow = lambda t, v=.5: trap.hit(t, I_ + 'Cowbells/Cowbell1_Hit_v*_rr*_Mid.wav', v, .30, d=.16, rel=.06); whip = lambda t, v=.7: trap.hit(t, I_ + 'Slapstick/slapstick_rr*.wav', v, .55 * v)
rat = lambda t, d, v=.5: trap.hit(t, I_ + 'Ratchet/Ratchet2_Fast_rr*_Mid.wav', v, .30 * v, d=d, rel=.02); hat = lambda t, v, d=None: dr.hit(t, D + 'ride/ride_vl*.wav', v, .30, d=.05, rel=.03, rate=1.5)
def roll(t0, t1, a=.1, z=.5, n=None):
    k = n or int((t1 - t0) / .052)
    for i in range(k): u = i / k; snare(t0 + (t1 - t0) * u, a + (z - a) * u ** 1.6, .55)
def hot(t0, n=4, v=.7):                                                         # the drummer of a big band: four on the floor, the ride, two and four
    for q in range(n):
        t = t0 + q * B; ride(t, v * (1 if q % 2 else .82)); q % 2 and ride(t + E8, v * .7); kick(t, .22 + .16 * v); q % 2 and foot(t, .7); q % 2 and snare(t, .24 + .36 * v, .7); rnd.random() < .4 and snare(t + E8, .14 + .16 * v, .5)
def stride(t0, L, v=.6):                                                        # the left hand jumps, the right hand bites: one bar per chord
    for i, (lo, ns) in enumerate(L):
        for q in range(4): t = t0 + (i * 4 + q) * B; hk.note(t, lo + (-5 if q == 2 else 0), .20, v, rel=.05) if q % 2 == 0 else hk.chord(t, ns, .11, v * .86, .003, rel=.04)
def under_(t, k):                                                               # what the section plays below a melody note, moving with it
    return [k - 12, k - 9, k - 5, k] if (k % 12) in (0, 7, 5) else [k - 12, k - 8, k - 5, k] if (k % 12) in (3, 10) else [k - 12, k - 9, k - 6, k]
RIFF = [(0, 72, .30), (.5, 75, .30), (1.5, 79, .62), (3, 78, .28), (3.5, 75, .30)]
def riff(t0, v=.8, tr=0, who='band', cut=9, last=0):
    for k, n, l in RIFF:
        if k >= cut: break
        t = t0 + sw(k) * B; n += tr; d = l * B * 1.05
        if who == 'band': horns(t, under_(t, n), d, v * (1 if l > .5 else .92), last if l > .5 else 0); (l > .5 or k == 0) and kick(t, v)
        elif who == 'bones': [bones.note(t, q - 12, d, v, at=.008, rel=.05, bend=.4, bt=.05) for q in under_(t, n)[1:]]; [bst.note(t, q - 12, .1, v * .7, hum=.002) for q in under_(t, n)[1:]]
        elif who == 'reeds': slst.note(t, n, .12, v, hum=.002); slo.note(t, n, d, v * .8, at=.01, rel=.05, bend=.5, bt=.06); sax.note(t, n - 12, d, v * .8, at=.01, rel=.05); clst.note(t, n - 5 if n - 5 > 62 else n, .1, v * .7)
        elif who == 'harmon': tpt.note(t, n, d, v, at=.008, rel=.05, bend=.6, bt=.06)
        elif who == 'soft': pz.note(t, n, .1, v, hum=.001); vib.note(t, n, .3, v * .8); clst.note(t, n - 12, .09, v * .8)
# the chords: C minor with its sixth and ninth, F, the flat six, the dominant with its two thirds
Cm, Cm9, F13, Ab, G7, Dd = [57, 60, 63, 67], [58, 62, 63, 67], [57, 63, 67, 74], [54, 60, 63, 70], [59, 65, 70, 75], [57, 60, 63, 66]
W1, W2, W3, W4, W5 = [36, 39, 41, 42], [43, 41, 39, 38], [41, 45, 48, 45], [44, 43, 42, 41], [43, 31, 35, 38]

# ===== bar 0-1 · a coin that spins, and the slit
bass.note(0.02, 36, 1.2, .66); hk.chord(.02, [24, 36], 1.3, .46); bow.note(.10, 79, 1.5, .42, at=.9, rel=.03); ct.chord(.05, [36, 43], 1.58, .40, at=1.2, rel=.02); [foot(b_(0, q), .6) for q in (1, 3)]; roll(.70, b_(1) - .02, .04, .30); swell(.55, 'Short', .42, 1.08, .25)
hk.chord(b_(1), [24, 36, 43], .5, .82); bass.note(b_(1), 36, .4, .8); kick(b_(1), .8); clst.note(b_(1), 60, .08, .5)                  # it is in
UP = [60, 61, 63, 64, 66, 67, 69, 70, 72, 73, 75, 76, 78, 79, 81, 82, 84]
for i, n in enumerate(UP): t = b_(1) + .12 + i * (1.02 / 16); v = .36 + .032 * i; xy.note(t, n, .2, v, hum=.001); pz.note(t, n, .08, v, hum=.001); clst.note(t, n, .06, v * .9, hum=.001); snare(t, .06 + .022 * i, .5); i > 7 and gl.note(t, n, .2, v * .5, hum=.001)
swell(b_(1) + .3, 'Short', .60, 1.32, .1); [tom(b_(1, 3) + i * B / 3, .5 + .12 * i, 1.3 - .15 * i) for i in range(3)]; [snare(b_(1, 3) + i * B / 3, .4 + .12 * i, .7) for i in range(3)]; vt.chord(b_(1) + .9, [79, 84], .74, .5, at=.6, rel=.01)
# ===== bar 2-3 · the riff, and the name of the picture
def shout(bar, tr=0, v=.95, ch=(36, 41), who='band'): hot(b_(bar), 4, .8 * v); riff(b_(bar), v, tr, who); bass.note(b_(bar), ch[0], .3, v); tuba.note(b_(bar), ch[0], .2, v)
crash(b_(2), 1, 1.8); drum(b_(2), .9); timp(b_(2), 36, .9, .8); shout(2); walk(b_(2, 1), [39, 41, 42], .84); crash(b_(2, 2), .8, 1.4); shout(3, 0, .84, (43,), 'bones'); riff(b_(3), .74, 0, 'reeds'); walk(b_(3, 1), [41, 39, 38], .82); stride(b_(2), [(36, Cm), (36, G7)], .7)
horns(b_(3, 3) + E8, [60, 63, 66, 72], .16, .8)
# ===== bar 4-6 · her
walk(b_(4), W1, .80); walk(b_(5), W2, .78); walk(b_(6), W4, .80); brushes(b_(4), 11, .42); [comp(b_(4, q) + E8, Cm9, .10, .34) for q in (0, 2)]; comp(b_(5, 1), F13, .10, .32); comp(b_(5, 2) + E8, G7, .12, .34); comp(b_(6), Ab, .12, .34); comp(b_(6, 1) + E8, G7, .10, .32)
[vib.note(b_(4, q), n, .5, .30) for q, n in ((1.5, 79), (3, 78), (3.5, 75))]; riff(b_(5), .36, 0, 'soft'); clar.note(b_(6), 63, .6, .34, bend=.4); [tom(b_(6, 3) + i * B / 3, .36 + .10 * i, 1.3 - .14 * i) for i in range(3)]; snare(b_(6, 3) + 2 * B / 3, .5)
# ===== bar 7-9 · the first pull: the band holds its breath, and stops with each wheel
tutti(b_(7), [60, 63, 66, 69], .12, .72, 36); [wood(b_(7, q), .5, q % 2) for q in (.5, 1)]; bass.note(b_(7, 1), 42, .3, .7, bend=-3, bt=.3); slo.note(b_(7, 1) + .10, 58, .42, .5, bend=-5, bt=.32, at=.02, rel=.04)
for i in range(16): t = b_(7, 2) + .06 + i * .048; xy.note(t, [72, 75, 78, 81][i % 4], .06, .26 + .012 * i, hum=.001); clst.note(t, [60, 63, 66, 69][i % 4], .05, .30 + .012 * i, hum=.001)
roll(b_(7, 2) + .05, b_(8) - .03, .08, .34); swell(b_(7, 2), 'Short', .45, .82, .2)
for q, ns, lo in ((0, [55, 58, 63, 67], 36), (1, [57, 60, 65, 69], 37), (2, [58, 64, 68, 74], 38)): t = b_(8, q); tutti(t, ns, .12 if q < 2 else .34, .74 + .10 * q, lo, 0 if q < 2 else 1); vib.chord(t, [n + 12 for n in ns[2:]], .3, .5); q < 2 and [xy.note(t + .10 + i * .05, 79 + q * 2 + (i % 2) * 3, .05, .3, hum=.001) for i in range(5)]
crash(b_(8, 2), .8, 1.5); walk(b_(8, 3), [43], .7); walk(b_(9), [36, 39, 43], .72); brushes(b_(8, 3), 4, .4); riff(b_(9), .62, 0, 'harmon', 3); comp(b_(9) + E8, Cm9, .1, .34); slo.note(b_(9, 2) + .22, 58, .32, .46, bend=-5, bt=.26, at=.02, rel=.04); roll(b_(9, 3), b_(10) - .03, .1, .5)
# ===== bar 10-13 · again, and again; every bar half a tone higher; and then twice as fast
crash(b_(10), .9, 1.6)
for bar, tr, v in ((10, 0, .86), (11, 1, .80)):
    shout(bar, tr, v, (36 + tr,)); walk(b_(bar, 1), [39 + tr, 41 + tr, 42 + tr], .86)
    for q in range(4): t = b_(bar, q); hk.chord(t, [48 + tr + q * 3 % 12, 60 + tr, 63 + tr], .10, .66, rel=.03); wood(t, .7, 1); xy.note(t, 84 + tr + [0, 3, 6, 7][q], .15, .52, hum=.001); drum(t, .45)
for j in range(16):
    t = b_(12) + j * B / 2; n = 60 + j; v = .62 + .024 * j; ns = [n - 5, n, n + 3, n + 7] if j % 2 == 0 else [n - 6, n - 1, n + 3, n + 6]
    horns(t, [min(q, 81) for q in ns], .10, v); hk.chord(t, [n - 12, n, n + 3], .08, v, rel=.03); xy.note(t, n + 12, .1, v * .8, hum=.001); slst.note(t, min(n + 3, 80), .08, v * .9, hum=.002); bass.note(t, 36 + j // 2, .14, .84, rel=.03); kick(t, .6); snare(t, .24 + .034 * j, .7); snare(t + B / 4, .14 + .03 * j, .5); j % 2 == 0 and (ride(t, .7), foot(t + B / 2, .7)); wood(t, .55, j % 2)
swell(b_(12, 2), 'Long' if 0 else 'Short', .7, 2.45, .05); vt.chord(b_(12), [72, 79], 3.3, .55, at=2.8, rel=.01); roll(b_(13, 2), b_(14) - .02, .3, .8)
# ===== bar 14-15 · it stops: twenty-five, in seven days
tutti(b_(14), [60, 63, 69, 74, 79], .16, 1, 24 + 12); crash(b_(14), 1, 1.8); timp(b_(14), 36, .9, .9); whip(b_(14), .8); tutti(b_(14, 1), [58, 63, 67, 72], .14, .82, 34); tutti(b_(14, 3), [59, 65, 70, 75], .40, .92, 31, 1.4); crash(b_(14, 3), .7, 1.3); timp(b_(14, 3), 31 + 6, .8, .8)
walk(b_(15), W1, .74); brushes(b_(15), 4, .40); riff(b_(15), .60, 0, 'harmon'); comp(b_(15) + E8, Cm9, .1, .36); comp(b_(15, 2) + E8, G7, .1, .34); snare(b_(15, 3) + E8, .5)
# ===== bar 16-18 · three wheels in her eyes
bass.note(b_(16), 36, .9, .66); ct.chord(b_(16), [36, 42], 1.62, .42, at=.4, rel=.02); vt.chord(b_(16, 1), [78, 81], 1.24, .42, at=1, rel=.02); [wood(b_(16) + i * B / 2, .30 + .03 * i, i % 2 == 0) for i in range(8)]; [xy.note(b_(16) + .10 + i * .0521, [84, 87, 90, 93][i % 4], .05, .14 + .007 * i, hum=.001) for i in range(29)]; bass.note(b_(16, 2), 42, .3, .62); bass.note(b_(16, 3), 41, .3, .62)
for q, n in ((0, 72), (1, 75), (2, 78)): t = b_(17, q); pz.note(t, n, .2, .8); vib.chord(t, [n, n + 7 if q < 2 else n + 6], .5, .56); hk.chord(t, [n - 24, n - 12], .16, .62); wood(t, .8, 1); bass.note(t, [36, 39, 42][q], .16, .74); gl.note(t, n + 12, .4, .4)
walk(b_(17, 3), [41], .5); walk(b_(18), [36, 39, 43], .72); bass.note(b_(18, 3), 31, .3, .7); brushes(b_(18), 4, .36); comp(b_(18) + E8, Cm9, .1, .34); comp(b_(18, 2), G7, .12, .34); clar.note(b_(18, 1), 63, .5, .44, bend=1, bt=.12); clar.note(b_(18, 2) + E8, 59, .4, .44)
# ===== bar 19-20 · a saloon piano: what goes in, and a little less that comes out
stride(b_(19), [(43, [58, 63, 67]), (41, [57, 60, 65])], .62); [bass.note(b_(19, q), n, .26, .66) for q, n in ((0, 36), (2, 31), (4, 41), (6, 36))]; [br.hit(b_(19, q), D + 'snare_main/snare_hit_vl*_top.wav', .26, .5, cut=6000) for q in (1, 3, 5, 7)]; [foot(b_(19, q), .6) for q in (1, 3, 5, 7)]
DOWN = [84, 82, 79, 78, 77, 75, 79, 77, 75, 74, 73, 72, 75, 73, 72, 70, 69, 68, 67]
for i, n in enumerate(DOWN): t = b_(19) + .10 + i * B * .375 + .225; xy.note(t, n, .12, .48, hum=.001); pz.note(t, n - 12, .08, .5, hum=.001); i % 3 == 0 and vib.note(t, n, .3, .36)
tune(bsn, b_(19), [(.5, 48, .4), (1, 51, .4), (1.5, 55, .8), (3, 54, .4), (3.5, 51, .4), (4, 53, .4), (4.5, 51, .4), (5, 48, 1.1)], .62, .4, 10); tpt.note(b_(20, 2) + E8, 70, .5, .6, bend=.8, bt=.08, fall=2); roll(b_(20, 3), b_(21) - .03, .12, .6); swell(b_(20, 1), 'Short', .5, 1.2, .1)
# ===== bar 21-23 · six times the machine pays
crash(b_(21), 1, 1.6); hot(b_(21), 7, .84); stride(b_(21), [(39, [58, 63, 67]), (41, [57, 63, 69])], .74); walk(b_(21), [39, 43, 46, 48], .88); walk(b_(22), [41, 45, 48], .88); cow(b_(21), .7); [cow(b_(21, q), .6) for q in range(1, 7)]
for (k, n, l) in ((0, 75, .5), (1, 79, .3), (1.5, 82, .8), (3, 84, .3), (3.5, 82, .4), (4, 81, .5), (5, 79, .3), (5.5, 77, .3), (6, 75, .9)): t = b_(21) + sw(k) * B; horns(t, [n - 12, n - 8 if n % 12 in (3, 10, 5) else n - 9, n - 5, n], l * B, .92)
[(gl.note(t, n, .25, .52, hum=.001), xy.note(t, n - 12, .12, .5, hum=.001)) for i in range(26) for t, n in [(b_(21) + .06 + i * B / 4, 84 + [0, 3, 7, 10, 12, 10, 7, 3][i % 8] + (i // 8) * 2)]]
bass.note(b_(22, 3), 43, .3, .7); roll(b_(22, 3), b_(23) - .03, .1, .4); tutti(b_(23), [58, 62, 65, 69], .16, .78, 34); tutti(b_(23, 1), [60, 64, 67, 74], .40, .94, 36, .8); crash(b_(23, 1), .8, 1.4); [bass.note(b_(23, q), n, .24, .72) for q, n in ((2, 41), (3, 43))]; [snare(b_(23, 3) + i * B / 3, .3 + .1 * i, .6) for i in range(3)]; comp(b_(23, 2) + E8, G7, .12, .4)
# ===== bar 24-28 · one. two. three.
hk.chord(b_(24), [36, 48], .3, .7); bass.note(b_(24), 36, .3, .74); slo.note(b_(24) + .14, 60, .36, .5, bend=-5, bt=.26, at=.02, rel=.03); roll(b_(24, 1), b_(25) - .05, .06, .42); ct.chord(b_(24, 1), [36, 43], 1.22, .5, at=1, rel=.02); [xy.note(b_(24, 1) + .06 + i * .0521, [72, 75, 79, 82][i % 4], .05, .20 + .008 * i, hum=.001) for i in range(22)]
for t, z, ns, lo in ((b_(25), b_(25, 2), [55, 60, 63, 67], 36), (b_(25, 2), b_(26), [57, 61, 66, 70], 37)): tutti(t, ns, .18, .84, lo); timp(t, lo, .8, .4); vib.chord(t, [n + 12 for n in ns[2:]], .5, .5); gl.note(t, ns[-1] + 24, .4, .5); roll(t + .20, z - .05, .08, .52); [xy.note(t + .18 + i * .0521, ns[i % 4] + 12, .05, .22 + .014 * i, hum=.001) for i in range(11)]; ct.chord(t + .15, [lo, lo + 7], z - t - .2, .5, at=.4, rel=.02)
swell(b_(25, 1), 'Short', .6, 1.22, .1)
crash(b_(26), 1, 2); drum(b_(26), 1); timp(b_(26), 38, .9, .8); whip(b_(26), .8); tutti(b_(26), [62, 66, 69, 74, 78], .30, 1, 38)
for bar, tr, v in ((26, 2, 1.0), (27, 2, .96)): hot(b_(bar), 4, .95); riff(b_(bar), v, tr, 'band', 9, .6 if bar == 27 else 0); riff(b_(bar), v * .9, tr, 'reeds'); walk(b_(bar), [38, 41, 43, 44], .90); stride(b_(bar), [(38, [59, 62, 65])], .8); [cow(b_(bar, q), .5) for q in range(4)]; [gl.note(b_(bar) + i * B / 2, 86 + [0, 3, 7, 12][i % 4], .2, .44, hum=.001) for i in range(8)]
crash(b_(26, 2), .8, 1.4); crash(b_(27), .7, 1.4); riff(b_(28), .72, 2, 'bones'); brushes(b_(28), 4, .5); walk(b_(28), [38, 41, 40, 37], .82); [snare(b_(28, 3) + i * B / 3, .3 + .08 * i, .6) for i in range(3)]
# ===== bar 29-31 · she read all of it
walk(b_(29), W1, .78); walk(b_(30), W2, .76); walk(b_(31), [41, 42, 43], .76); bass.note(b_(31, 3), 31, .3, .74); brushes(b_(29), 12, .42); [comp(b_(29, q) + E8, Cm9, .10, .34) for q in (0, 2)]; comp(b_(30, 1), F13, .1, .30); comp(b_(30, 3), G7, .1, .32)
tune(sax, b_(30, 2), [(.5, 63, .4), (1, 66, .4), (1.5, 67, 1.3), (3, 65, .4), (3.5, 63, .4), (4, 60, .4), (4.5, 58, .4), (5, 59, .8)], .62, .8, 20); vib.note(b_(29, 1) + E8, 79, .4, .3); vib.note(b_(29, 3), 78, .5, .3)
# ===== bar 32-35 · the receipt: a line of eighths that never breathes, one for each token
T9 = b_(32) + .06; LINE = [60, 63, 62, 63, 67, 66, 67, 63, 61, 64, 63, 64, 68, 67, 68, 64, 62, 65, 64, 65, 69, 68, 69, 72, 73]
for i, n in enumerate(LINE):
    t = T9 + i * B / 2; v = .46 + .014 * i; hk.note(t, n, .09, v, rel=.03); hk.note(t, n + 12, .09, v * .9, rel=.03); clst.note(t, n, .07, v, hum=.001); pz.note(t, n + 12, .07, v, hum=.001); xy.note(t, n + 12, .1, v * .8, hum=.001); br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .16 + .010 * i, .5, cut=7000); wood(t, .30 + .014 * i, i % 2 == 0)
    i % 2 == 0 and (bass.note(t, [36, 43, 39, 42, 37, 44, 40, 43, 38, 45, 41, 44, 45][i // 2], .20, .74), foot(t + B / 2, .5)); i % 8 == 4 and horns(t, [n - 5, n, n + 3], .08, .5 + .01 * i)
vt.chord(b_(33, 2), [75, 78], 2.7, .5, at=2.4, rel=.01); swell(b_(34), 'Short', .7, 1.95, .05); KEPT = T9 + 25 * B / 2 + B / 2; roll(KEPT - .8, KEPT - .03, .1, .7)
tutti(KEPT, [54, 60, 63, 66], .75, 1, 30, 1.6); timp(KEPT, 36, 1, 1.4); crash(KEPT, 1, 1.8); gong(KEPT, 'mf', .30, 1.8); hk.chord(KEPT, [24, 30, 36, 42], 1.1, 1); [bass.note(KEPT + .55 + i * B / 2, n, .16, .56) for i, n in enumerate((33, 32))]
# ===== bar 36-38 · watching; the wink; the plug
walk(b_(36), W1, .80); walk(b_(37), [43, 41, 39], .78); brushes(b_(36), 7, .42); [comp(b_(36, q) + E8, Cm9, .10, .34) for q in (0, 2)]; comp(b_(37, 1), G7, .1, .32); riff(b_(36), .34, 0, 'soft')
wk = b_(37, 3); vib.chord(wk, [62, 67, 70, 74, 79], 1.3, .62, .014, rel=.05); gl.note(wk + .01, 86, .9, .74); gl.note(wk + .07, 91, .8, .56); tri(wk, .3); bass.note(wk, 36, .5, .62); tpt.note(wk + .30, 79, .25, .5, bend=1, bt=.08)
hot(b_(38), 5, .74); riff(b_(38), .84, 0, 'band'); riff(b_(38), .7, 0, 'reeds'); walk(b_(38), [36, 39, 41, 42], .84); walk(b_(39), [43], .8); stride(b_(38), [(36, Cm)], .7); opn.note(b_(39), 79, .5, .7)                      # it plays on under the cut: mix.py pulls the plug at 64.17
# ===== bar 39-42 · the sign, and the five notes with which every file closes
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.15, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .70, at=.02, rel=.15, off=.02, bend=.2); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.2); kick(t, .8); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .7)
swell(b_(39, 1) - .55, 'Short', .4, .54, .3); night(b_(39, 1), 36, [48, 51, 57, 62, 67], .96, .72); crash(b_(39, 1), .9, 1.6); timp(b_(39, 1), 36, .8, .8); night(b_(39, 3), 32, [48, 54, 58, 63, 70], .94, .9); crash(b_(39, 3), .6, 1.2); timp(b_(39, 3), 38, .8, .8)
walk(b_(40, 1), [43, 31], .70); brushes(b_(39, 3), 8, .4); riff(b_(40), .44, 0, 'soft', 3); hk.chord(b_(40, 1) + E8, G7, .1, .4)
for k, n, l in ((0, 67, .36), (1, 72, .36), (2, 74, .36), (3, 75, .36), (4, 76, 1.5)): t = b_(40, 3) + k * B; [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.14, vib=24 if k == 4 else 0) for p, v, tr in ((tpt, .8, 0), (opn, .5, 0), (clar, .6, -12))]; vib.note(t, n + 12, .5, .4); xy.note(t, n + 12, .3, .34, hum=.001)
bass.note(b_(40, 3), 31, .36, .7); bass.note(b_(41, 1), 38, .36, .7); bass.note(b_(41, 2), 31, .36, .72); night(b_(42), 36, [48, 52, 57, 62, 69], .86, 1.45); vib.chord(b_(42) + .02, [64, 67, 71, 74], 1.4, .4, .02, rel=.4); crash(b_(42), .6, 1.5); gl.note(b_(42) + .02, 88, 1.0, .5); [hk.note(b_(42) + .05 + i * .045, n, .9, .34 + .01 * i, rel=.3) for i, n in enumerate((48, 52, 55, 57, 62, 64, 67, 69, 74, 76, 79, 81, 86))]; roll(b_(41, 2), b_(42) - .03, .08, .5)

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
