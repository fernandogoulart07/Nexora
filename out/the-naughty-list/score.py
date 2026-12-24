"""The music of THE NAUGHTY LIST, 120 to the minute, swung: a beat = half a second, a bar = 2 s. Two carols that belong to everybody: Jingle Bells (J. Pierpont, 1857) on a
music box, but in D MINOR, while somebody walks on tiptoe; God Rest Ye Merry, Gentlemen (England, 16th century: it was always in the minor, and it asks to be saved from Satan's
power) as a dark swing for the list and for the three who are on it; its refrain, tidings of comfort and joy, for her. When the sign lights up, Jingle Bells comes back in D MAJOR
with the whole band. The arrangement is ours. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav"""
import os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
DUR = 55.5; BR = 2.0; B = .5; b_ = lambda bar, q=0: bar * BR + (int(q) + (.66 if abs(q % 1 - .5) < .01 else q % 1)) * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
bass, piano, vib, gl, gls, harp = P('bass', width=.5), P('piano', width=.9), P('vibes'), P('glock', width=.7), P('glass', width=1), P('harp', width=.9)
tpt, opn, bones, tuba, horn = P('trumpet'), P('open'), P('bone'), P('tuba'), P('horn')
ct, vt, cel, vln, vla, pz, cpz = P('ctrem'), P('vtrem'), P('cello'), P('violin'), P('viola'), P('pizz'), P('cpizz')
clar, bsn, sax, flute = P('clar'), P('bsn'), P('sax'), P('flute')
br, orc = P('brush', width=1), P('orch', width=1); sl = P('bells', width=1)
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
r0 = np.random.default_rng(24); PH = r0.uniform(0, 6.28, 3); drift = lambda t: .006 * float(np.sin(t * .9 + PH[0]) + .6 * np.sin(t * 2.1 + PH[1]) + .4 * np.sin(t * 4.3 + PH[2])); LATE = dict(sax=.016, trumpet=.012, open=.014, clar=.012, bsn=.008, bone=.010, violin=.004, viola=.006, cello=.006, flute=.008, horn=.012)
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.25); timp = lambda t, n, v, d=1.4: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.4)
gong = lambda t, w, g=.6, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', .9, g, d=d, rel=.8); cym = lambda t, v, d=None: orc.hit(t, D + 'crash/crash_vl*.wav', v, .7, d=d, rel=.4); tri = lambda t, v=.4: orc.hit(t, Q + 'Triangle6-Hit_v*.wav', .7, v, rel=.4)
tap = lambda t, v: br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, .55, cut=6000); tree = lambda t, k=1, g=.5: orc.hit(t, Q + f'BellTree_Stroke{k}_v1_Sum.wav', .8, g, rel=.5); ratchet = lambda t, d, g=.3: orc.hit(t, Q + 'Ratchet1-Fast_v1*.wav', .8, g, d=d, rel=.05)
def sleigh(t, v): sl.hit(t, Q + 'Sleighbells_Hit_v*.wav', v, .8, rel=.25)
def swell(t, w, v, d, off=0): orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', .9, v, d=d, off=off, rel=.03)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.06, rel=.14)
def troll(t0, t1, n, a, z): k = int((t1 - t0) / .085); [timp(t0 + (t1 - t0) * i / k, n, a + (z - a) * (i / k) ** 1.5, .3) for i in range(k)]
def sing(p, bar, L, tr=0, v=.6, **o): p.line([((t := b_(bar, q)) + drift(t), n + tr, (b_(bar, q + l) - t) * .98, (a or [0])[0]) for q, n, l, *a in L], v, late=LATE.get(p.n, 0), **o)
def pick(p, bar, L, tr=0, v=.5, r=1.4, **o): [p.note(b_(bar, q) + drift(b_(bar, q)), n + tr, l * B * r, v * (1.1 if q % 2 == 0 else .94), hum=.001, **o) for q, n, l, *a in L]
def hitall(t, lo, ns, d, v): bones.chord(t, ns[:3], d, v * .9, at=.012, rel=.2, bend=.3); opn.chord(t, [n + 12 for n in ns[1:3]], d, v * .7, at=.012, rel=.2, bend=.3); tuba.note(t, max(31, lo), min(d, .5), v); piano.chord(t, [lo - 12, lo, lo + 12] + ns, d * 1.2, v * .8, .003, rel=.25); bass.note(t, lo, d, v); drum(t, v * .7)
def swing(bar, walk, ns, v=.55, q0=0, q1=4, comp=1, ride=1):                    # one bar of the rhythm section: a walking bass, brushes, a piano that answers off the beat, sleigh bells on two and four
    for q in range(q0, q1):
        t = b_(bar, q); t += drift(t); bass.note(t - .005, walk[q], B * 1.02, v * (1.12, .92, 1.04, .90)[q], rel=.07); stir(t, .48, .34 * v / .55, q + bar)
        if q % 2: tap(t, .34 * v / .55); tap(b_(bar, q + .5), .15 * v / .55); ride and sleigh(t, .50 * v / .55)
        elif ride > 1: sleigh(t, .26)
    if comp: [piano.chord(b_(bar, q) + drift(b_(bar, q)) + .008, ns, d * B, v * g, .010, rel=.14) for q, d, g in ((1.5, .5, .74), (3, .3, .60)) if q0 <= q < q1]
# --- the carols. (beat, note, beats, accent)
JM = [(0, 77, 1), (1, 77, 1), (2, 77, 2), (4, 77, 1), (5, 77, 1), (6, 77, 2), (8, 77, 1), (9, 81, 1), (10, 74, 1.5), (11.5, 76, .5), (12, 77, 4)]          # Jingle Bells with its third made small
JD = [(q, {77: 78}.get(n, n), l) for q, n, l in JM]
G1 = [(-1, 62, 1), (0, 62, 1, 1), (1, 69, 1), (2, 69, 1), (3, 67, 1), (4, 65, 1, 1), (5, 64, 1), (6, 62, 1), (7, 60, 1), (8, 62, 1, 1), (9, 64, 1), (10, 65, 1), (11, 67, 1), (12, 69, 3, 1)]
G2 = [(0, 69, 1, 1), (1, 70, 1), (2, 67, 1), (3, 69, 1), (4, 70, 1), (5, 72, 1, 1), (6, 74, 1), (7, 69, 1)]
G3 = [(-2, 65, 1), (-1, 67, 1), (0, 69, 2, 1), (2, 67, 1), (3, 69, 1), (4, 70, 2, 1), (6, 69, 1), (7, 70, 1)]
J8 = [(0, 69, 1, 1), (1, 67, 1), (2, 65, 1), (3, 64, 1), (4, 62, 2, 1), (6, 65, .5), (6.5, 64, .5), (7, 62, 1), (8, 67, 2, 1), (10, 65, 1), (11, 67, 1), (12, 69, 1), (13, 70, 1), (14, 72, 1), (15, 74, 1), (16, 69, 1), (17, 67, 1), (18, 65, 1), (19, 64, 1), (20, 62, 3, 1)]

# ===== bar 0-2 · eleven fifty-eight, snow; a music box; three pairs of feet on tiptoe
gls.chord(.05, [62, 69], 5.4, .22, at=1.4, rel=.5); ct.chord(.2, [50, 57], 5.5, .16, at=2, rel=.2); tree(.25, 2, .22)
pick(gl, 0, JM[:10], 12, .40); pick(harp, 0, JM[:10], 0, .34); [gl.note(b_(k // 4, k % 4 + .5) + .0, n, .4, .16, hum=.001) for k, n in enumerate((81, 86, 81, 86, 81, 86, 81, 86, 82, 86, 81, 85))]
for k in range(2, 24): t = k * .25 + .5; (k % 2 == 0) and cpz.note(t, (50, 45, 50, 45, 53, 45, 50, 45, 46, 45, 49)[(k - 2) // 2], .16, .40 + .012 * k); (k % 2 == 0) and bsn.note(t, (50, 45, 50, 45, 53, 45, 50, 45, 46, 45, 49)[(k - 2) // 2] - 0, .13, .34 + .012 * k, at=.01, rel=.05)
E = b_(2, 2); timp(E, 33, .55); vt.chord(E, [70, 73], .95, .34, at=.03, rel=.05); clar.note(E + .02, 57, .8, .38, bend=1, vib=20, fall=.6); swell(b_(2, 2), 'Short', .34, .98, .1)
# ===== bar 3-5 · her
bass.note(b_(3), 38, 1.7, .66, rel=.15); piano.chord(b_(3), [53, 57, 59, 64], 1.7, .42, .02, rel=.4); vib.chord(b_(3), [65, 69, 74, 76], 1.8, .42, .014, rel=.4); gl.note(b_(3), 89, 1.2, .34); cym(b_(3), .30, 1.6); stir(b_(3), .9, .30, 1); stir(b_(3, 2), .9, .26, 2)
tree(6.90, 1, .30); [sleigh(6.90 + i * .11, .42 - .07 * i) for i in range(4)]
for bar, w, ns, v in ((4, (43, 41, 40, 38), [53, 58, 62, 64], .40), (5, (33, 37, 40, 45), [55, 58, 61, 65], .46)): swing(bar, w, ns, v, ride=bar == 5)
vib.note(b_(4, 3), 79, .7, .28); vib.note(b_(4, 3.5), 77, .9, .26); sing(clar, 5, [(0, 70, .5), (.5, 69, .5), (1, 67, .5), (1.5, 65, .5), (2, 64, 1.0)], 0, .40); cel.note(b_(4), 46, 1.9, .30, at=.2, rel=.2); vla.note(b_(4), 53, 1.9, .28, at=.2, rel=.2); cel.note(b_(5), 45, 1.8, .32, at=.1, rel=.1); vla.note(b_(5), 55, 1.8, .30, at=.1, rel=.1)
# ===== bar 6-9 · the list: the carol, swung. A name every two beats
sing(sax, 6, G1, 0, .66, breath=1, scoop=.6, vib=26); sing(tpt, 6, G1, 12, .52, breath=.8, scoop=.4, vib=24); sing(cel, 6, G1, -12, .40, breath=0, scoop=0, vib=16)
CHG = [((38, 36, 34, 33), [53, 57, 62, 64]), ((34, 33, 31, 33), [53, 57, 58, 65]), ((31, 34, 36, 31), [53, 58, 62, 65]), ((33, 40, 37, 33), [55, 58, 61, 67])]
for i, (w, ns) in enumerate(CHG): swing(6 + i, w, ns, .58 + .03 * i, ride=2); [(bones.chord(b_(6 + i, q), [n - 12 if n > 60 else n for n in ns[:3]], .16, .46 + .05 * i, at=.012, rel=.06), pz.chord(b_(6 + i, q), [n + 12 for n in ns[1:]], .14, .50)) for q in (0, 2)]
hitall(b_(6), 38, [50, 57, 62], .7, .72); cym(b_(6), .55, 1.6); tree(b_(9, .5), 3, .30); swell(b_(9, 1), 'Short', .5, 1.45, .1); troll(b_(9, 2), b_(10) - .05, 33, .16, .50)
[flute.note(b_(9, q), n, l * B, .42, at=.02, rel=.08) for q, n, l in ((1, 81, .5), (1.5, 82, .5), (2, 85, .5), (2.5, 88, .5), (3, 91, .9))]
# ===== bar 10-12.5 · a torch, a box that moves. There you are
t = b_(10); bass.note(t, 38, .8, .7); drum(t, .55); ct.chord(t, [50, 53], 1.95, .30, at=.3, rel=.05); sing(bsn, 10, [(0, 50, .5, 1), (1, 57, .5), (2, 57, .5), (3, 55, .5)], 0, .56, breath=0); pick(cpz, 10, [(0, 38, .4), (1, 45, .4), (2, 45, .4), (3, 43, .4)], 0, .50, .5); [pz.note(b_(10, q), n, .12, .40) for q, n in ((1.5, 74), (2.5, 77), (3.5, 76))]
gls.chord(b_(11), [73, 74], .95, .34, at=.3, rel=.02); vt.note(b_(11), 81, .9, .20, at=.2, rel=.02)                                                    # she speaks: only a thin thread of glass
hitall(22.5, 37, [49, 55, 61], .34, .92); ratchet(22.42, .10, .3); tree(22.5, 4, .5); cym(22.5, .8, 1.2); swing(11, (38, 38, 41, 44), [53, 57, 62, 64], .66, 2, 4, ride=2); sing(tpt, 11, [(1.5, 77, .5, 1), (2, 81, 1, 1), (3, 80, .5), (3.5, 81, .5)], 0, .64, scoop=1.2, fall=.4)
swing(12, (45, 43, 41, 38), [53, 57, 62, 64], .62, 0, 2, ride=2); sing(sax, 12, [(0, 69, .5, 1), (.5, 67, .5), (1, 65, .5), (1.5, 64, .5)], 0, .64)
# ===== bar 12.5-14 · in the tree: that ball is not a ball
t = 25.0; harp.chord(t, [50, 57, 62, 65, 69, 74], .9, .44, .03, rel=.3); vt.chord(t, [74, 77], 1.45, .26, at=.5, rel=.05); gl.note(t, 86, .7, .30); [gl.note(25.0 + .25 * k, n, .3, .22 + .02 * k, hum=.001) for k, n in enumerate((81, 82, 79))]; cpz.note(25.5, 45, .2, .4)
tri(25.75, .7); gl.note(25.75, 98, .8, .5); hitall(26.0, 34, [50, 56, 62], .30, .90); timp(26.0, 34, .7); clar.note(26.02, 74, .5, .55, bend=2, fall=2); swing(13, (34, 38, 44, 45), [56, 60, 62, 65], .64, 1, 4, ride=2); sing(sax, 13, [(1, 74, .5, 1), (1.5, 72, .5), (2, 70, .5), (2.5, 69, .5), (3, 67, .5), (3.5, 69, .5)], 0, .64)
# ===== bar 14-15.4 · ho, ho, ho: D major, a fat tuba, a jolly trombone. Something is not right with it
for k, (n, c) in enumerate(((38, 0), (0, [57, 62, 66]), (33, 0), (0, [57, 62, 66]), (38, 0), (0, [57, 62, 66]))[:6]):
    t = 28 + k * .5
    if t >= 30.7: break
    if n: tuba.note(t, n, .34, .66, at=.015); bass.note(t, n, .40, .56); drum(t, .30)
    else: opn.chord(t, c, .14, .38, at=.01, rel=.05); pz.chord(t, [x + 12 for x in c], .12, .46); tap(t, .30)
    sleigh(t, .60); sleigh(t + .33, .30)
pick(gl, 14, [(0, 78, 1), (1, 78, 1), (2, 78, 2), (4, 78, 1), (5, 78, .5)], 12, .46); [bones.note(28.0 + q * .5, n, .30, .74, at=.012, rel=.08, bend=1.2, fall=1.2) for q, n in ((2, 50), (3, 50), (4, 47))]; sing(horn, 14, [(0, 62, 2), (2, 66, 2), (4, 63, 1.4)], 0, .34)
# ===== 30.75 · her: names can be faked
t = 30.75; bass.note(t, 34, 1.0, .58, rel=.1); piano.chord(t, [50, 56, 60, 65], 1.0, .36, .02, rel=.3); vib.chord(t, [68, 72, 77], 1.1, .32, .014, rel=.3); stir(t, .9, .26, 2); bass.note(32.0, 33, .9, .54, rel=.1); vib.chord(32.0, [67, 70, 73], .9, .26, .01, rel=.2); stir(32.0, .9, .24, 3); ct.chord(32.0, [45, 49], 1.0, .24, at=.5, rel=.03)
# ===== 33-36 · the string breaks
[harp.note(33.0 + .055 * k, n, .3, .40, hum=.001) for k, n in enumerate((86, 82, 79, 76, 73, 70, 67, 64))]; pz.note(33.5, 50, .4, .9); cpz.note(33.5, 38, .4, .9); hitall(33.75, 38, [50, 57, 62], .32, .94); cym(33.75, .8, 1.3)
sing(tpt, 17, [(0, 69, .5, 1), (.5, 70, .5), (1, 67, .5), (1.5, 69, .5), (2, 70, .5), (2.5, 72, .5, 1), (3, 74, .9, 1)], 0, .64, fall=.5); sing(sax, 17, [(0, 65, .5, 1), (.5, 67, .5), (1, 64, .5), (1.5, 65, .5), (2, 67, .5), (2.5, 69, .5, 1), (3, 70, .9, 1)], 0, .58, fall=.5); swing(17, (38, 41, 43, 45), [53, 57, 62, 65], .68, ride=2); bones.chord(b_(17, 3), [50, 56, 62], .4, .70, at=.01, rel=.08)
# ===== bar 18-19.5 · three for a photograph. Don't smile. Okay, smile
for k in range(4): t = 36 + k * .5; tuba.note(t, (38, 33, 38, 33)[k], .24, .52, at=.015) if k % 2 == 0 else pz.chord(t, [57, 62, 65], .12, .44); k % 2 == 0 and cpz.note(t, (38, 0, 33, 0)[k], .2, .5)
sing(bsn, 18, [(0, 62, .5, 1), (.5, 62, .5), (1, 62, .5, 1)], -12, .50, breath=0)
gls.chord(37.2, [69, 74], .7, .24, at=.2, rel=.1); harp.note(37.5, 45, .8, .34); [cpz.note(38 + .5 * k, 45, .2, .36) for k in (0, 1)]; harp.chord(38.0, [57, 62, 66], .8, .30, .02); swell(38.05, 'Short', .60, .95, .55); vt.chord(38.2, [74, 78, 81], .78, .30, at=.6, rel=.02)
hitall(39.0, 38, [50, 57, 62], .9, .96); cym(39.0, .9, 2.2); gong(39.0, 'mf', .28, 2.4); tree(39.02, 1, .42)
bass.note(39.75, 33, .24, .5); hitall(40.0, 34, [50, 58, 65], .26, .95); timp(40.0, 34, .8); bass.note(40.5, 34, .4, .56); tap(40.5, .4); sleigh(40.5, .5); hitall(41.0, 33, [49, 55, 61], .5, .90); timp(41.0, 33, .8); troll(41.1, 41.9, 33, .40, .06); sing(sax, 20, [(1, 70, .5, 1), (1.5, 69, .5), (2, 67, 1.6, 1)], 0, .60, fall=1); vt.chord(41.0, [73, 79], .95, .30, at=.4, rel=.05)
# ===== bar 21-22 · tidings of comfort and joy
for bar, w, ns in ((21, (38, 36, 34, 41), [53, 57, 62, 64]), (22, (43, 45, 33, 33), [55, 58, 62, 65])): swing(bar, w, ns, .40, ride=0)
sing(sax, 21, G3[2:6], 0, .40, breath=1.2, scoop=.5, vib=28); [vib.note(b_(21, q), n, l * B * 1.3, .26) for q, n, l in ((1, 77, 1), (3, 81, 1), (5, 79, 1))]; cel.note(b_(21), 46, 1.9, .28, at=.2, rel=.2); vla.note(b_(21), 57, 1.9, .26, at=.2, rel=.2)
wk = 44.98; vib.chord(wk, [69, 73, 76, 81], 1.0, .58, .014, rel=.2); gl.note(wk + .01, 93, .9, .74); gl.note(wk + .07, 97, .8, .56); tri(wk, .4); [harp.note(wk + i * .028, n, .9, .40, rel=.3, hum=.001) for i, n in enumerate((57, 61, 64, 67, 69, 73, 76, 81, 85, 88))]; swell(45.05, 'Short', .55, .95, .5)
# ===== bar 23-26 · the sign: and now the third is a great one
W4 = [((38, 42, 45, 42), [54, 57, 61, 64]), ((38, 45, 42, 38), [54, 57, 61, 66]), ((43, 45, 47, 45), [54, 59, 62, 66])]
for i, (w, ns) in enumerate(W4): swing(23 + i, w, ns, .70, ride=2); [(bones.chord(b_(23 + i, q), [n - 12 if n > 61 else n for n in ns[:3]], l, .60, at=.012, rel=.08, bend=.2), opn.chord(b_(23 + i, q), [n + 12 for n in ns[1:3]], l, .46, at=.012, rel=.08)) for q, l in ((0, .22), (2, .6))]; cym(b_(23 + i), (.85, .45, .5)[i], 1.8); drum(b_(23 + i), .7)
for p, tr, v in ((tpt, 0, .70), (vln, 12, .60), (sax, -12, .54), (cel, -12, .46)): sing(p, 23, JD[:10], tr, v, breath=.8 if p is tpt else .3, scoop=.4 if p in (tpt, sax) else 0, vib=26)
pick(gl, 23, JD[:10], 12, .66); pick(vib, 23, JD[:10], 0, .40); [harp.note(b_(24, 2) + i * .062, n, .7, .34 + .01 * i, hum=.001) for i, n in enumerate((62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90, 93, 95, 98))]; tree(b_(23), 1, .45); tree(b_(25, 2), 3, .34)
swell(b_(25, 2), 'Short', .55, .98, .5); troll(b_(25, 2), b_(26) - .04, 33, .24, .60)
e = b_(26); hitall(e, 38, [50, 57, 62], 1.6, .84); cym(e, .9, 2.6); gong(e, 'mf', .22, 3); bones.chord(e, [50, 57, 61], 1.7, .60, at=.02, rel=.3); vln.note(e, 90, 1.8, .52, at=.02, rel=.4, vib=24); vln.note(e, 85, 1.8, .40, at=.02, rel=.4, vib=22); tpt.note(e, 78, 1.6, .60, at=.012, rel=.3, vib=26, swell=[(0, 1), (.3, .8), (1, .2)]); vib.chord(e, [66, 69, 73, 76], 1.8, .50, .02, rel=.4)
[gl.note(e + .10 + .125 * k, n, .9, .52 - .03 * k, rel=.5, hum=.001) for k, n in enumerate((90, 93, 98, 93, 90, 93, 98, 102))]; tree(e, 2, .40); [sleigh(e + .5 * k, .55 - .1 * k) for k in range(4)]; tri(e + 1.0, .35)

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
