"""The music of THE PARTNER: an original slow waltz in D minor, 90 to the minute (a beat = 2/3 s, a bar of three = 2 s; every cut falls on a bar). It is a
CANON: one voice sings, and one bar later a second, darker voice sings the very same thing. That is the case. The Boss has his own five low notes (the
ones of THE BOSS, here in D). When the light shows who it is, the two voices stop following each other and walk side by side. It closes with the five
notes that end every file. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 77.5; BR = 2.0; B = BR / 3; b_ = lambda bar, q=0: bar * BR + q * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
ms, bass, piano, vib, bow, gl, gls = P('strum', pan=.22, width=.8), P('bass', width=.5), P('piano', pan=-.20, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7), P('glass', pan=.1, width=1)
harp, tpt, opn, bones, tuba, horn, stab, bst = P('harp', pan=-.30, width=.9), P('trumpet', pan=.08), P('open', pan=.24), P('bone', pan=-.14), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28), P('bonest', pan=-.20)
ct, vt, cel, vln, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('cello', pan=-.22), P('violin', pan=.30), P('viola', pan=.05), P('pizz', pan=.36), P('cpizz', pan=-.36)
clar, bsn, slo, sax, bdn, flute = P('clar', pan=-.12), P('bsn', pan=-.16), P('slo', pan=.10), P('sax', pan=-.20), P('bdn', pan=.16, width=.8), P('flute', pan=.2)
br, orc = P('brush', width=1), P('orch', width=1)
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.25); timp = lambda t, n, v, d=1.4: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.4); gong = lambda t, w, g=.6, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.6); swell = lambda t, w, g=.6, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off); tri = lambda t, g=.3: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g)
cym = lambda t, v, d=None: orc.hit(t, D + 'crash/crash_vl*.wav', v, .7, d=d, rel=.4); tap = lambda t, v: br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, .55, cut=6000)
def troll(t0, t1, n, a, z):                                                     # a roll on the timpani
    k = int((t1 - t0) / .085); [timp(t0 + (t1 - t0) * i / k, n, a + (z - a) * (i / k) ** 1.5, .3) for i in range(k)]
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.06, rel=.14)
SW = [(0, .70), (.20, .95), (.6, 1), (1, .60)]
def trem(t, n, d, v, r=.078, swell=1):                                          # plucked back and forth on two strings, faster than one can count
    k = max(1, int(round(d / r)))
    for i in range(k):
        u = i / max(1, k - 1); g = v * (.74 + .26 * np.sin(np.pi * min(1, u * 1.1 + .12)) if swell else 1) * (1.12 if i == 0 else (.94 if i % 2 else 1) * rnd.uniform(.92, 1.04)); ms.note(t + i * d / k, n, r * 1.25, g, rel=.07, hum=.002); ms.note(t + i * d / k + .004, n + .06, r * 1.25, g * .75, rel=.07, hum=.002)
# the tune: bar by bar, (beat, note, beats). Any bar sounds well over the one before it: that is what makes it a canon
TUNE = [[(0, 74, 1.5), (1.5, 76, .5), (2, 77, 1)], [(0, 81, 2), (2, 80, 1)], [(0, 77, 1), (1, 76, 1), (2, 74, 1)], [(0, 73, 2), (2, 76, 1)], [(0, 79, 1), (1, 82, 1), (2, 81, 1)], [(0, 77, 1.5), (1.5, 76, .5), (2, 69, 1)], [(0, 75, 1.5), (1.5, 74, .5), (2, 73, 1)], [(0, 74, 2.8)]]
CH = [(38, [57, 62, 65]), (38, [56, 62, 65]), (43, [58, 62, 67]), (33, [55, 61, 64]), (40, [55, 58, 61]), (38, [57, 62, 65]), (39, [55, 58, 63]), (38, [57, 62, 65])]
def sing(who, bar, k, tr=0, v=.6, **o):                                         # one bar of it, by somebody
    for q, n, l in TUNE[k]:
        t, d = b_(bar, q) + .012, l * B * .97; n += tr
        if who is ms: trem(t, n, d, v)
        elif who in (harp, piano, vib, gl, pz, cpz): who.note(t, n, d * 1.5, v, rel=.3)
        else: who.note(t, n, d, v * (1.05 if l > 1.2 else .96), bend=o.get('bend', .6) * (1 if q == 0 else .4), bt=.10, vib=o.get('vib', 22) if d > .5 else 0, swell=SW if d > .6 else None, at=o.get('at', .03), rel=.12)
def oom(bar, k, v=.5, h=1, p=1, tr=0):                                          # bass on one; harp and plucked strings on two and three
    lo, ns = CH[k]; lo += tr; bass.note(b_(bar) - .004, lo, B * 1.7, v * 1.15, rel=.10); cpz.note(b_(bar), lo + (12 if lo < 36 else 0), .3, v * .8)
    for q in (1, 2): t = b_(bar, q) + (.018 if q == 1 else 0); h and harp.chord(t, [n + tr for n in ns], B * .9, v * (.72 if q == 1 else .62), .010, rel=.2); p and pz.chord(t, [n + tr + 12 for n in ns[1:]], .2, v * .52); cpz.note(t, ns[0] + tr, .2, v * .6)
def hitall(t, lo, ns, d, v): bones.chord(t, ns[:3], d, v * .9, at=.012, rel=.2, bend=.3); opn.chord(t, [n + 12 for n in ns[1:3]], d, v * .7, at=.012, rel=.2, bend=.3); tuba.note(t, max(31, lo), min(d, .5), v); piano.chord(t, [lo - 12, lo, lo + 12] + ns, d * 1.3, v * .85, .003, rel=.3); bass.note(t, lo, d, v); drum(t, v); timp(t, lo if lo > 34 else lo + 12, v * .9, min(1.8, d * 1.5)); stab.chord(t, [n + 12 for n in ns[1:3]], .14, v * .7); bst.chord(t, ns[:2], .14, v * .7)
BOSS = [(0, 38, 1.5), (1.5, 33, .5), (2, 34, .5), (2.5, 37, .5), (3, 38, 2.4)]
def boss(bar, v=.7, tr=0): [(bones.note(b_(bar, q), n + 12 + tr, l * B * .95, v, at=.012, rel=.12, bend=.25), tuba.note(b_(bar, q), max(31, n + tr), min(.5, l * B), v), bass.note(b_(bar, q), n + tr, l * B * .9, v), bsn.note(b_(bar, q), n + 12 + tr, l * B * .95, v * .7)) for q, n, l in BOSS]
def howl(t, n, v, up=7, d=2.2):                                                 # far away, and then not so far: it climbs, holds, and falls
    slo.note(t, n + up, d, v, bend=up, bt=.75, vib=30, vr=4.6, vd=.8, swell=[(0, .25), (.35, 1), (.7, .8), (1, .15)], at=.12, rel=.5, fall=4); sax.note(t + .05, n + up - 12, d, v * .8, bend=up, bt=.80, vib=26, vr=4.3, vd=.9, swell=[(0, .2), (.4, 1), (1, .15)], at=.15, rel=.5, fall=4)

# ===== bar 0-3 · rain, an empty chair; one string. Then the sky, and two ears
bass.note(.05, 26, 3.4, .52, rel=.4); ct.chord(.1, [38, 45], 3.75, .30, at=1.6, rel=.1); gls.chord(.4, [69, 74], 3.3, .34, at=1.4, rel=.3); harp.note(b_(0, 1), 62, 1.6, .34); harp.note(b_(0, 2), 69, 1.6, .30); trem(b_(1), 69, B * 2 - .05, .30); trem(b_(1, 2), 70, B * .6, .34); trem(b_(1, 2) + B * .6, 69, B * .3, .30); swell(b_(1, .4), 'Short', .5, 1.56, .1)
hitall(b_(2), 38, [50, 57, 62], 1.5, .86); gong(b_(2), 'f', .42, 4.5); drum(b_(2) + .16, .6); troll(b_(2) + .2, b_(2, 2), 38, .5, .1); ct.chord(b_(2) + .2, [38, 44], 1.7, .40, at=.1, rel=.2)
sing(ms, 2, 0, 0, .66); sing(ms, 3, 1, 0, .70); [vln.note(b_(2, q) + .01, n - 0, l * B, .50, at=.08, rel=.15, vib=20) for q, n, l in TUNE[0]]; [vln.note(b_(3, q) + .01, n, l * B, .55, at=.08, rel=.15, vib=22) for q, n, l in TUNE[1]]; oom(3, 1, .58); harp.chord(b_(2, 1), [57, 62, 65], .6, .5, .01); harp.chord(b_(2, 2), [57, 62, 65], .6, .44, .01)
sing(bsn, 3, 0, -24, .56)
# ===== bar 4-6 · her: every chord feels like it is telling a secret
for i, k in enumerate((2, 3, 4)): oom(4 + i, k, (.46, .42, .40)[i], 1, 0); stir(b_(4 + i), 1.6, .20, i)
sing(ms, 4, 2, 0, .44); sing(bsn, 4, 1, -24, .42); sing(bsn, 5, 2, -24, .38); vib.note(b_(5), 73, 1.2, .26); vib.note(b_(5, 2), 76, .8, .24)
troll(b_(6, 1) - .02, b_(6, 1) + .7, 40, .46, .08); drum(b_(6, 1), .50); vt.chord(b_(6, 1), [70, 73], 1.25, .40, at=.02, rel=.06, swell=[(0, 1), (.3, .4), (1, .9)]); sing(clar, 6, 3, -12, .36)
# ===== bar 7-9 · the Boss, and his five notes. Somebody goes by
gong(b_(7), 'mf', .30, 3); drum(b_(7), .7); boss(7, .78); piano.chord(b_(7), [26, 38, 50, 57], 1.8, .60, .004, rel=.3); piano.chord(b_(8), [26, 38, 53, 57], 1.8, .5, .004, rel=.3); timp(b_(7), 38, .7); timp(b_(8), 38, .6); [harp.chord(b_(7 + i, q), [57, 62, 65], .5, .34, .01) for i in (0, 1) for q in (1, 2)]; cel.note(b_(8, 1), 57, B * 3.4, .44, at=.2, rel=.3, vib=20)
bass.note(b_(9), 34, .6, .6); bass.note(b_(9, 1), 33, 1.2, .6); vt.chord(b_(8, 2), [74, 80], 2.0, .32, at=1.0, rel=.1); sing(slo, 9, 0, -12, .40, bend=2); harp.chord(b_(9, 1), [55, 61, 64], .6, .36, .012); harp.chord(b_(9, 2), [55, 61, 64], .6, .34, .012); swell(b_(9, 1), 'Short', .5, 1.30, .22)
# ===== bar 10-13 · four strikes: the first voice sings, the second comes after it, nearer every time
for i, (lo, ns) in enumerate(((38, [50, 57, 62]), (38, [50, 56, 62]), (43, [50, 58, 62]), (45, [49, 55, 61]))):
    t = b_(10 + i); v = .74 + .07 * i; hitall(t, lo, ns, .9, v); gong(t, ('mf', 'mf', 'f', 'f')[i], .22 + .06 * i, 1.9); drum(t + .14, .5 + .08 * i); troll(t + .22, t + 1.1, lo, .40, .08); [harp.chord(b_(10 + i, q), [n + 12 for n in ns], .5, .46, .010) for q in (1, 2)]; [pz.chord(b_(10 + i, q), [n + 12 for n in ns[1:]], .2, .5) for q in (1, 2)]; ct.chord(t + .1, [lo, lo + 7 - (i == 1)], 1.8, .42 + .06 * i, at=.3, rel=.1)
    sing(ms, 10 + i, i, 0, .66 + .04 * i)
    if i: sing(bsn, 10 + i, i - 1, -24, .44 + .14 * i); sing(cel, 10 + i, i - 1, -24, .40 + .14 * i, at=.05); i > 1 and sing(sax, 10 + i, i - 1, -12, .44 + .10 * i)
swell(b_(13, .5), 'Short', .7, 1.62, .05)
# ===== bar 14-16 · groups of wallets that move together. And it is in her eyes
bass.note(b_(14), 38, 1.6, .56); bass.note(b_(15), 37, 1.6, .54); bass.note(b_(16), 36, 1.6, .56); [cpz.note(b_(14 + i, q), n, .3, .46) for i in range(3) for q, n in ((1, 50 - i), (2, 50 - i))]; vt.chord(b_(14), [77, 81], 3.9, .26, at=1.6, rel=.1); [harp.note(b_(14, q), n, 1.4, .30) for q, n in ((1, 69), (2, 74), (4, 68), (5, 73))]
vt.chord(b_(16), [75, 80, 86], 1.9, .52, at=.6, rel=.05); piano.chord(b_(16), [24, 30, 36], 1.8, .52, .003, rel=.1); howl(b_(16) + .05, 62, .34, 7, 1.5); timp(b_(16), 36, .55); timp(b_(16) + .24, 36, .40); timp(b_(16, 1.5), 36, .55); timp(b_(16, 1.5) + .24, 36, .40); swell(b_(16, .6), 'Short', .5, 1.52, .1)
# ===== bar 17-22 · two hands on one table; the Boss's five notes answer the waltz; then every coin is a note
oom(17, 0, .62); [stir(b_(17 + i), 1.6, .24, i) for i in range(4)]; harp.note(b_(17), 38, 1.6, .5); [slo.note(b_(17, q), n - 12, l * B * .96, .60, bend=1.4, bt=.12, vib=20 if l > 1 else 0, at=.02, rel=.1) for q, n, l in TUNE[0]]; [bsn.note(b_(17, q), n - 24, l * B * .96, .56, bend=.6, at=.02, rel=.1) for q, n, l in TUNE[0]]
[(bones.note(b_(18) + q * B, n + 12, l * B * .95, .70, at=.012, rel=.1, bend=.25), bass.note(b_(18) + q * B, n, l * B * .9, .70), tuba.note(b_(18) + q * B, max(31, n), min(.4, l * B), .62)) for q, n, l in ((0, 38, .95), (1, 33, .5), (1.5, 34, .5), (2, 37, .5), (2.5, 38, .5))]; [harp.chord(b_(18, q), [57, 62, 65], .5, .40, .01) for q in (1, 2)]
UP = [50, 53, 57, 58, 62, 61, 64, 67, 69, 70, 73, 74, 72, 74, 77, 79, 81, 80, 82, 85, 86, 89]
for i, n in enumerate(UP): t = b_(19) + i * B / 5 + .30; v = .42 + .018 * i; harp.note(t, n, .8, v, rel=.3, hum=.001); pz.note(t, n, .1, v * .9, hum=.001); i > 5 and gl.note(t, n + (12 if n < 76 else 0), .3, v * .6, hum=.001); i > 11 and ms.note(t, n, .14, v, hum=.001)
for i, (lo, ns) in enumerate(((38, [57, 62, 65]), (36, [57, 60, 66]))): bass.note(b_(19 + i), lo, 1.2, .6); cpz.note(b_(19 + i), lo, .3, .56); [cpz.chord(b_(19 + i, q), ns[:2], .2, .44) for q in (1, 2)]
sing(cel, 19, 2, -12, .40, at=.08); sing(cel, 20, 3, -12, .46, at=.08); sing(bsn, 20, 2, -24, .44); vt.chord(b_(20), [73, 79], 3.0, .36, at=2.4, rel=.04)
bass.note(b_(21), 34, .6, .62); bass.note(b_(21, 1), 33, .6, .66); [harp.note(b_(21) + i * B / 8, n, .6, .40 + .02 * i, rel=.2, hum=.001) for i, n in enumerate((62, 65, 67, 70, 74, 77, 79, 82, 86))]; swell(b_(21, .4), 'Short', .7, 1.40, .1); troll(b_(21, 1), b_(21, 2) + .32, 33 + 12, .15, .6)
LAND = b_(21, 2) + .34; hitall(LAND, 38, [50, 57, 62], 1.1, .92); cym(LAND, .8, 1.6); tri(LAND, .3)
tpt.note(LAND + .05, 77, 1.0, .6, bend=.8, vib=24, at=.02); [harp.chord(b_(22, q) + .0, [57, 62, 65], .5, .40, .01) for q in (1.5, 2.25)]; bass.note(b_(22, 1.5), 33, .4, .5); bass.note(b_(22, 2.25), 37, .4, .5); clar.note(b_(22, 1.5), 69, .45, .36, bend=.5); clar.note(b_(22, 2.25), 73, .45, .36)
# ===== bar 23 · the light goes. Pick a token to see who stands behind it
bass.note(b_(23), 26, 1.9, .55, rel=.3); ct.chord(b_(23), [38, 39], 2.0, .30, at=1.2, rel=.02); gls.chord(b_(23) + .1, [74, 75], 1.75, .36, at=.9, rel=.02); harp.note(b_(23), 38, 1.6, .4)
# ===== bar 24-27 · he opens his eyes; the blind opens; and the two voices are one
E = b_(24); drum(E, .95); piano.chord(E, [21, 26, 33, 38], 2.0, .82, .002, rel=.4); gong(E, 'p', .60, 4); timp(E, 38, .75); timp(E + .26, 38, .55); howl(E + .22, 62, .72, 7, 2.5); vt.chord(E + .1, [74, 75, 81], 1.95, .56, at=1.6, rel=.03); [timp(b_(24, q), 38, .5 + .1 * q) for q in (1, 1.36, 2, 2.36)]; ct.chord(E + .3, [38, 45], 1.75, .58, at=1.2, rel=.03); swell(b_(24, .55), 'Short', .8, 1.64, .02); troll(b_(24, 1.6), b_(25) - .02, 38, .3, .85)
for i, k in enumerate((0, 1, 2)):
    bar = 25 + i; lo, ns = CH[k]; v = (.98, 1.0, .72)[i]; hitall(b_(bar), lo, [n - 7 if j == 0 else n for j, n in enumerate(ns)], 1.3, v * .92); [harp.chord(b_(bar, q), ns, .5, .6, .008) for q in (1, 2)]; [pz.chord(b_(bar, q), [n + 12 for n in ns], .2, .66) for q in (1, 2)]; [cpz.note(b_(bar, q), ns[0], .2, .6) for q in (1, 2)]; [horn.chord(b_(bar, q), ns, .30, .56 * v, at=.01) for q in (1, 2)]; [drum(b_(bar, q), .30) for q in (1, 2)]
    sing(ms, bar, k, 0, .92 * v); sing(vln, bar, k, 0, .86 * v, at=.05); sing(opn, bar, k, 0, .66 * v, at=.02); sing(tpt, bar, k, 0, .70 * v, at=.02); sing(vla, bar, k, -12, .70 * v, at=.05)
    third = {74: 65, 76: 67, 77: 69, 81: 72, 80: 71}; [(p.note(b_(bar, q) + .012, third[n] - tr, l * B * .96, w * v, bend=.8, bt=.12, vib=24 if l > 1 else 0, at=.03, rel=.12, swell=SW if l > 1 else None)) for q, n, l in TUNE[k] for p, tr, w in ((slo, 0, .74), (sax, 12, .82), (cel, 12, .84), (bsn, 12, .70))]
cym(b_(25), .9, 2.2); gong(b_(25), 'f', .36, 3.5); cym(b_(26), .9, 2.0); gong(b_(26), 'fff', .30, 4.0); troll(b_(26) + .2, b_(26, 2), 38, .7, .2)
# the same person? the band asks, and nobody answers
vt.chord(b_(27, 1), [69, 73, 79], 1.25, .34, at=.2, rel=.05)
# ===== bar 28-30 · three bags, whole
for i, (lo, ns) in enumerate(((38, [50, 57, 62]), (36, [48, 54, 62]), (34, [50, 58, 65]))):
    t = b_(28 + i); hitall(t, lo, ns, .30, .96 - .03 * i); [(cpz.note(b_(28 + i, q), lo + (12 if q else 0), .3, .62), harp.chord(b_(28 + i, q), [n + 12 for n in ns], .4, .5, .008), pz.chord(b_(28 + i, q), [n + 12 for n in ns[1:]], .2, .56)) for q in (1, 2)]; bass.note(b_(28 + i, 1.5), lo + 7, .3, .5); bass.note(b_(28 + i, 2), lo + 12 if lo < 38 else lo - 5, .3, .56)
[bsn.note(b_(28, q), n - 24, l * B * .92, .58, bend=.5, at=.015, rel=.08) for bar_, k in ((0, 4), (1, 5), (2, 6)) for q, n, l in [(q + 3 * bar_ + .0, n, l) for q, n, l in TUNE[k]]]; [slo.note(b_(28, q), n - 12, l * B * .92, .50, bend=.8, at=.02, rel=.08) for bar_, k in ((0, 4), (1, 5), (2, 6)) for q, n, l in [(q + 3 * bar_, n, l) for q, n, l in TUNE[k]]]
# ===== bar 31-33 · a little dangerous. In a friendly way
for i, k in enumerate((0, 1, 2)): oom(31 + i, k, (.44, .40, .40)[i], 1, 0); stir(b_(31 + i), 1.6, .20, i + 2)
vib.note(b_(31, 1.5), 76, .5, .26); vib.note(b_(31, 2), 77, 1, .28); sing(clar, 32, 0, -12, .32); vt.chord(b_(32), [77, 81], 1.9, .20, at=1, rel=.2)
wk = b_(33, 1); vib.chord(wk, [65, 69, 74, 76, 81], 1.2, .60, .014, rel=.1); gl.note(wk + .01, 88, .9, .74); gl.note(wk + .07, 93, .8, .56); tri(wk, .3); [harp.note(wk + i * .028, n, .9, .40, rel=.3, hum=.001) for i, n in enumerate((62, 65, 69, 72, 76, 77, 81, 84, 88))]; bass.note(b_(33, 2), 33, .5, .5); swell(b_(33, 2) - .1, 'Short', .4, .74, .3)
# ===== bar 34-37 · the sign, and the five notes with which every file closes
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.2, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .66, at=.02, rel=.2, off=.02, bend=.2); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.3); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .6); timp(t, low if low > 34 else low + 12, .8, 1)
harp.note(b_(34), 38, .8, .4); night(b_(34, 1), 38, [50, 53, 60, 64, 69], .92, .64); cym(b_(34, 1), .8, 1.4); night(b_(34, 2), 34, [50, 56, 60, 65, 72], .90, 1.2); cym(b_(34, 2), .6, 1.4)
drum(b_(35, 1), .7); troll(b_(35, 1) + .1, b_(35, 2), 38, .4, .08); [harp.chord(b_(35, q), [57, 62, 65], .5, .42, .01) for q in (1, 2)]; bass.note(b_(35, 1), 38, .5, .56); bass.note(b_(35, 2), 33, .5, .58); sing(ms, 35, 0, 0, .40)
for k, n, l in ((0, 69, .32), (.5, 74, .32), (1, 76, .32), (1.5, 77, .32), (2, 78, 1.9)): t = b_(36, k); [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.2, vib=24 if k == 2 else 0, swell=[(0, .9), (.3, 1), (1, .3)] if k == 2 else None) for p, v, tr in ((tpt, .80, 0), (opn, .46, 0), (clar, .56, -12))]; vib.note(t, n + 12, .6, .4); trem(t, n, l, .5) if k == 2 else ms.note(t, n, .3, .6)
bass.note(b_(36), 33, .5, .66); bass.note(b_(36, 1), 40, .3, .62); bass.note(b_(36, 1.5), 33, .3, .66); night(b_(36, 2), 38, [50, 54, 61, 64, 71], .80, 1.9); [harp.note(b_(36, 2) + .05 + i * .045, n, 1.2, .36 + .01 * i, rel=.5) for i, n in enumerate((50, 54, 57, 61, 64, 66, 69, 73, 76, 78, 81, 85, 88))]; howl(b_(36, 2) + .30, 62, .20, 7, 1.6)

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
