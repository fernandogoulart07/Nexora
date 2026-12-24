"""The music of THE NAMESAKES: an original canon. One player has a tune, and one bar later somebody else plays exactly the same tune, and then another: the same
notes, another instrument; so are the tokens of this file. A minor, 112.5 to the minute, straight (a beat = .533 s, a bar of four = 2.133 s; every cut falls on
a bar). When the witness finds the one he saw, a muted trumpet has the tune alone. $TENEV: eleven players come in within seconds. $PONTE: all of them
together; and then one after the other stops. It closes with the five notes that end every file. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav; the instants of the picture come from times.json (info.js)"""
import json, os
import numpy as np, soundfile as sf
from band import Part, SR, V, C, K, W, rnd
D_ = os.path.dirname(os.path.abspath(__file__)); TT = json.load(open(D_ + '/times.json')); DUR = 66.0; BR = 128 / 60; B = BR / 4; b_ = lambda bar, q=0: bar * BR + q * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
gt, gt2, bass, piano, honky, vib, bow, gl = P('strum', pan=.30, width=.8), P('strum', pan=-.34, width=.8), P('bass', width=.5), P('piano', pan=-.18, width=.9), P('honky', pan=-.30, width=.8), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7)
gt2.n = 'strum'; tpt, opn, bones, tuba, horn, stab = P('trumpet', pan=-.10, width=.7), P('open', pan=.20), P('bone', pan=-.14), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28)
ct, vt, cel, vln, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('cello', pan=-.22), P('violin', pan=.30), P('viola', pan=.05), P('pizz', pan=.36), P('cpizz', pan=-.36)
clar, bsn, bdn, flute, xy = P('clar', pan=-.12), P('bsn', pan=-.16), P('bdn', pan=.14, width=.8), P('flute', pan=-.06), P('xylo', pan=.30)
br, orc, iron, clock = P('brush', width=1), P('orch', width=1), P('iron', width=.8), P('clock', pan=.12, width=.8)
D, Q, WB = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/', C + 'Idiophones/Struck Idiophones/'
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.25); timp = lambda t, n, v, d=1.4: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.4); gong = lambda t, w, g=.6, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.6)
cym = lambda t, v, d=None: orc.hit(t, D + 'crash/crash_vl*.wav', v, .7, d=d, rel=.4); tap = lambda t, v, g=.55: br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, g, cut=6000); shake = lambda t, g=.4: br.hit(t, Q + 'Tamb1-Shake_v1_rr*_Sum.wav', 1, g, d=.12, rel=.06)
anvil = lambda t, v=.8, g=.8, r=1.0, d=.9: iron.hit(t, Q + 'Anvil_Hit1_v*_Sum.wav', v, g, d=d, rate=r, rel=.3); brake = lambda t, v=.6, g=.6, r=1.0: iron.hit(t, Q + 'BrakeDrum1_Hammer_v*_Sum.wav', v, g, d=.4, rate=r, rel=.15); crank = lambda t, g=.4, d=.4: iron.hit(t, Q + 'Ratchet1-Crank_v1_rr*_Sum.wav', 1, g, d=d, rel=.05)
tick = lambda t, k=0, v=.5: clock.hit(t, WB + 'Woodblock/wood_click_f_rr*.wav', 1, v * (1 if k == 0 else .72), rate=1.0 if k == 0 else .84); clap = lambda t, g=.6: br.hit(t, WB + 'Claps/Clap_rr*.wav', 1, g)
def troll(t0, t1, n, a, z):                                                     # a roll on the timpani
    k = int((t1 - t0) / .085); [timp(t0 + (t1 - t0) * i / k, n, a + (z - a) * (i / k) ** 1.5, .3) for i in range(k)]
def trem(p, t, ns, d, v, up=1): [p.note(t, n, d, v, at=.12, rel=.25, swell=[(0, .4 if up else 1), (.7, 1), (1, .8)]) for n in ns]
# ---- the tune, four bars; every bar can lie on top of every other one. (beat, note, beats)
TUNE = [[(0, 69, .9), (1, 72, .45), (1.5, 71, .45), (2, 74, .9), (3, 71, .45), (3.5, 68, .45)], [(0, 76, .9), (1, 72, .45), (1.5, 76, .45), (2, 77, .9), (3, 76, .45), (3.5, 74, .45)],
        [(0, 72, .45), (.5, 69, .45), (1, 64, .9), (2, 65, .9), (3, 68, .45), (3.5, 64, .45)], [(0, 81, 1.4), (1.5, 76, .45), (2, 74, .45), (2.5, 77, .45), (3, 76, .9)]]
SHORT = (pz, cpz, xy, gl, vib, piano, honky, gt, gt2)
def play(p, bar, k, tr=0, v=.55, q0=0, q1=4, leg=.92, q=0, **o):
    N = [(b_(bar, q + a), n + tr, l * B * leg, 0) for a, n, l in TUNE[k % 4] if q0 <= a < q1]
    if not N: return
    if p in SHORT: [p.note(t, n, d * (.55 if p in (pz, cpz, xy) else 1.1), v, rel=.22) for t, n, d, _ in N]
    else: p.line(N, v, **{'slur': .035, 'vib': 24, 'breath': .5, **o})
CH = {'a': (45, [57, 60, 64, 69]), 'd': (38, [57, 62, 65, 69]), 'e': (40, [56, 59, 62, 64]), 'f': (41, [57, 60, 65, 69]), 'A': (45, [57, 61, 64, 69])}
def floor_(bar, v=.55, q0=0, q1=4, br_=1, walk=0):                               # bass and brushes: two steps on the tonic, one each on the other two
    R = [45, 52, 50, 40] if not walk else [45, 48, 50, 44]
    for q in range(4):
        if not q0 <= q < q1: continue
        t = b_(bar, q); bass.note(t - .004, R[q], B * .82, v * (1.05 if q % 2 == 0 else .92), rel=.07)
        if br_: tap(t + .5 * B, .26 * br_, .36); q % 2 and tap(t, .56 * br_, .5); shake(t + .5 * B, .22 * br_); q == 0 and drum(t, .40 * br_, .5)
def comp(bar, v=.36, q0=0, q1=4, p=None):
    for q, k in ((1, 'a'), (2.5, 'd'), (3.5, 'e')):
        if q0 <= q < q1: (p or gt).chord(b_(bar, q), CH[k][1][1:], .13, v, .008, rel=.08)
def hit(t, k, d=.3, v=.8, br_=1):
    lo, ns = CH[k]
    if br_: bones.chord(t, ns[:3], d, v * .85, at=.010, rel=.14, bend=.3); opn.chord(t, [n + 12 for n in ns[1:3]], d, v * .62, at=.010, rel=.14, bend=.3); stab.chord(t, [n + 12 for n in ns[-2:]], .14, v * .7); tuba.note(t, lo, min(d, .4), v)
    piano.chord(t, [lo - 12, lo] + ns, d * 1.4, v * .85, .003, rel=.3); bass.note(t, lo, max(.3, d), v); drum(t, v); timp(t, lo, v * .8, .8)
wrong = lambda t, v=.5: (bones.line([(t, 63, .20, 0), (t + .22, 62, .42, 0)], v, vib=0, fall=2.6), cpz.note(t, 51, .10, .6), vib.chord(t, [63, 64], .22, .34, rel=.10))

# ===== bar 0-1 · her. The tune, once
hit(0, 'a', .24, .72); cym(0, .30, 1.4); trem(ct, .10, [45, 52], 1.9, .26); [bass.note(b_(0, q), n, .40, .46) for q, n in ((1, 45), (2, 50), (3, 40))]
play(tpt, 1, 0, 0, .60, vib=30); floor_(1, .52, br_=.7); [pz.note(b_(1, q), n, .10, .40) for q, n in ((1, 64), (2.5, 65), (3.5, 62))]; troll(b_(1, 3), b_(2) - .02, 45, .08, .30)
# ===== bar 2 · steps; and somebody turns on the lamps
trem(ct, b_(2), [33 + 12, 46], 2.1, .30); [cpz.note(b_(2, q * .5), [45, 48, 47, 50, 48, 51, 50, 53][q], .09, .42 + .02 * q) for q in range(8)]
for i, t in enumerate(TT['CLACK']): anvil(t, .45 + .10 * i, .30, .8 + .1 * i, .5); drum(t, .55 + .1 * i, .6); piano.chord(t, [33, 45, 51 + i], .22, .50 + .10 * i, rel=.15); stab.chord(t, [69 + i, 75 + i], .12, .40 + .1 * i)
troll(b_(2, 2), b_(3) - .02, 45, .10, .80)
# ===== bar 3-4 · the line-up: one has the tune, another one repeats it
hit(b_(3), 'a', .9, 1.0); cym(b_(3), .55, 2.2); gong(b_(3), 'mf', .22, 2.4); floor_(3, .64); play(tpt, 3, 0, 0, .70, q0=1); play(clar, 4, 0, 0, .60); play(tpt, 4, 1, 0, .66); floor_(4, .64); comp(4)
# ===== bar 5-7 · the page: the canon walks in, one more at every bar
play(pz, 5, 0, 0, .56); play(vib, 5, 0, 0, .40); floor_(5, .56, br_=.8); comp(5, .32)
play(pz, 6, 1, 0, .56, q0=1); play(clar, 6, 0, 0, .52); floor_(6, .60, br_=.9); comp(6, .32, 1.5); [xy.note(TT['CLICK'] + .04 + i * .05, n, .2, .40) for i, n in enumerate((81, 84, 88))]; hit(TT['CLICK'], 'a', .10, .58, 0)
play(pz, 7, 2, 12, .56); play(clar, 7, 1, 0, .52); play(bsn, 7, 0, -12, .56, vib=10); floor_(7, .62, br_=1); comp(7, .34)
# ===== bar 8-10 · what he remembers; one after the other, and none of them is the one
trem(vt, b_(8), [76, 77], 2.05, .22); [tick(b_(8, i / 2), i % 2, .34) for i in range(8)]; [vib.note(b_(8, q), n, .5, .44, rel=.4) for q, n in ((.5, 81), (1, 77), (1.5, 81), (2, 69))]; bass.note(b_(8), 45, 1.2, .54); bass.note(b_(8, 3), 40, .4, .5); cpz.note(b_(8, 3.5), 44, .1, .5)
for bar in (9, 10): [tick(b_(bar, i / 2), i % 2, .32) for i in range(8)]; [cpz.note(b_(bar, q), n, .10, .52) for q, n in ((0, 45), (1, 52), (2, 50), (3, 44))]
for i, t in enumerate(TT['TAPS']): wrong(t, .50 + .04 * i); [pz.note(t - .02 + q * B, n, .10, .46) for q, n in ((.5, 69), (1, 72), (1.5, 71)) if not (i == 2 and q > 9)]
troll(b_(10, 2), b_(11) - .02, 40, .08, .62); trem(ct, b_(10, 2), [44, 50], 1.05, .36)
# ===== bar 11-13 · the lamp goes from one to the next; and stops
hit(b_(11), 'a', .16, .82); cym(b_(11), .35, 1.4); trem(ct, b_(11) + .1, [45, 51], 3.2, .30); [timp(b_(11, q) + d, 33 + 12, .30, .3) for q in (0, 1, 2, 3, 4, 5) for d in (0, .16)]
for (i, t) in TT['PICK'][:2]: wrong(t, .56); gong(t, 'mf', .08, 1.2)
bow.note(b_(12, 1), 76, 1.0, .34, at=.3, rel=.2); trem(vt, b_(12, 1), [75, 76], .98, .34); U = TT['PICK'][2][1]
vib.chord(U, [69, 73, 76, 81], 2.2, .56, .014, rel=.7); harp_ = [57, 61, 64, 69, 73, 76, 81, 85, 88, 93]; [gl.note(U + .04 + i * .045, n, .5, .34 + .012 * i, rel=.4) for i, n in enumerate(harp_[4:])]; piano.chord(U, [33, 45, 57, 64, 69, 73], 2.0, .54, .012, rel=.6); bass.note(U, 45, 1.8, .66); cel.chord(U, [45, 52], 2.4, .36, at=.12, rel=.4); vla.chord(U, [61, 64], 2.4, .30, at=.12, rel=.4); timp(U, 45, .5)
tpt.line([(b_(13, .5), 69, .5, 0), (b_(13, 1.5), 73, .24, 0), (b_(13, 2), 71, .24, 0), (b_(13, 2.5), 76, .78, .3)], .66, vib=34, slur=.03)
# ===== bar 14-15 · on the page: found. The one that everybody copied has the tune to itself
F = TT['FOUND']; [cpz.note(b_(14, q), 45, .1, .5) for q in (0, .5)]; hit(F, 'A', .14, .62, 0); [gl.note(F + .05 + i * .05, n, .4, .42, rel=.4) for i, n in enumerate((81, 85, 88, 93))]; vib.chord(F, [69, 73, 76], 1.4, .46, .01, rel=.5)
play(tpt, 14, 0, 0, .60, q0=1.9, vib=32); play(tpt, 15, 1, 0, .66, vib=32); [bass.note(b_(b0, q), n, B * 1.6, .56, rel=.15) for b0, q, n in ((14, 2), (15, 0), (15, 2)) and ((14, 2, 50), (15, 0, 45), (15, 2, 50), (15, 3, 40))]; piano.chord(b_(14, 2.02), [57, 62, 65], .9, .34, .01, rel=.2); piano.chord(b_(15), [57, 60, 64], 1.0, .36, .01, rel=.2); piano.chord(b_(15, 2), [57, 62, 65], .5, .36, .01, rel=.1); piano.chord(b_(15, 3), [56, 59, 64], .5, .36, .01, rel=.1); troll(b_(15, 2), b_(16) - .02, 45, .06, .50)
# ===== bar 16-17 · eleven within seconds: each of them comes in with the same three notes
hit(b_(16), 'a', .12, .70); J = TT['JUMP']; WHO = [(pz, 0), (clar, 0), (cpz, -12), (bsn, -12), (xy, 12), (bones, -12), (vib, 0), (opn, 0), (gl, 12), (piano, 0), (vln, 12)]; [bass.note(b_(16, q), n, .30, .60) for q, n in ((1, 45), (2, 50), (3, 40), (4, 45), (5, 52))]
for i, (t, (p, tr)) in enumerate(zip(J, WHO)):
    drum(t, .46); timp(t, 45, .30, .4); cpz.note(t, 45 + [0, 3, 2, 5, 3, 7, 5, 8, 7, 10, 12][i], .10, .60)
    for j, n in enumerate((69, 72, 71)):
        if p in SHORT: p.note(t + j * .105, n + tr, .12, .60, rel=.08)
    if p not in SHORT: p.line([(t + j * .115, n + tr, .11, 0) for j, n in enumerate((69, 72, 71))], .60, vib=0, breath=0, slur=.02)
troll(b_(17, 1), b_(18) - .02, 45, .14, .85); trem(vt, b_(17, 1), [69, 71, 75], 1.55, .40); [tick(b_(16) + .16 + i * B / 4, i % 2, .20) for i in range(20)]
# ===== bar 18-19 · all of them at once; and then, one after the other, nobody
hit(b_(18), 'a', .30, 1.0); cym(b_(18), .6, 2.0); floor_(18, .78, br_=1.3)
for p, k, tr, v in ((opn, 0, 0, .74), (clar, 0, 0, .60), (bones, 0, -12, .60), (vln, 1, 0, .56), (tpt, 1, 0, .60), (bsn, 2, -12, .60), (vib, 1, 12, .40)): play(p, 18, k, tr, v, q1=2.4)
G = TT['DROP']; SC = [93, 91, 89, 88, 86, 84, 83, 81, 80, 77, 76, 74, 72, 71, 69, 68, 65, 64, 62, 60, 57, 56, 52]
for i, t in enumerate(G): xy.note(t, SC[i], .16, .46); pz.note(t, SC[i] - 12, .10, .46 - .006 * i); i % 3 == 0 and drum(t, .34, .5); i % 2 == 0 and cpz.note(t, max(40, SC[i] - 24), .10, .50)
play(clar, 19, 1, 0, .46, q1=1.2); play(tpt, 18, 1, 0, .5, q0=2, q1=3); bsn.line([(b_(19, 2.5), 57, .24, 0), (b_(19, 3), 56, .24, 0), (b_(19, 3.5), 52, .40, 0)], .50, vib=8, fall=.8); bass.note(b_(19), 45, .4, .5); bass.note(b_(19, 2), 40, .5, .44)
# ===== bar 20-22 · the file: the canon again, at half a bar
for i in range(3): play(pz, 20 + i, i, 0, .54); play(vib, 20 + i, i, 0, .34); floor_(20 + i, .60 + .04 * i, br_=.9 + .1 * i, walk=i == 1); comp(20 + i, .32 + .03 * i)
play(clar, 20, 0, 0, .50, q=2, q1=2); play(clar, 21, 1, 0, .52, q=2, q1=2); play(clar, 21, 0, 0, .50, q0=2, q=-2); play(bsn, 21, 0, -12, .54, vib=8); play(bsn, 22, 1, -12, .56, vib=8); play(clar, 22, 3, 0, .56); play(tpt, 22, 0, 0, .56, q1=3); troll(b_(22, 2.5), b_(23) - .02, 45, .08, .5)
# ===== bar 23 · the same name: twice the same six notes. The address: the same as long as the tile stays, a semitone away when it turns
hit(b_(23), 'a', .12, .70, 0); [cpz.note(b_(23) + .10 + i * .09, 57 + [0, 3, 2, 5, 7, 5, 3, 2, 0, 3, 0][i], .08, .52) for i in range(11)]; [pz.note(b_(23) + .10 + i * .09, 69 + [0, 3, 2, 5, 7, 5, 3, 2, 0, 3, 0][i], .08, .50) for i in range(11)]; vib.chord(b_(23, 2), [69, 72], .5, .40, rel=.3); trem(ct, b_(23, 3), [45, 51], 2.2, .30)
UP = [57, 60, 59, 62, 64, 62, 65, 64, 68, 69, 72, 71, 74, 76, 74, 77, 76, 80, 81, 84, 83]
for i, (t, w) in enumerate(TT['READ']): n = UP[i // 2] + (0 if i % 2 else 12); pz.note(t, n, .08, .40 + .003 * i); w and xy.note(t, n + 13, .10, .26 + .004 * i); i % 4 == 0 and (bass.note(t, 45 + [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10][i // 4], .16, .50), tap(t, .30, .4))
troll(b_(24, 2), b_(25) - .02, 40, .10, .85)
# ===== bar 25 · never by the name
hit(b_(25), 'a', .8, .98); cym(b_(25), .5, 2.0); gong(b_(25), 'mf', .20, 2.2); tpt.line([(b_(25, 1.5), 76, .24, 0), (b_(25, 2), 74, .24, 0), (b_(25, 2.5), 71, .24, 0), (b_(25, 3), 68, .46, 0)], .56, fall=.6); [bass.note(b_(25, q), n, .4, .56) for q, n in ((2, 50), (3, 40))]
# ===== bar 26-27 · her, and the glass
bow.note(b_(26), 69, 2.0, .34, at=.3, rel=.4); bow.note(b_(26), 76, 2.0, .30, at=.3, rel=.4); [vib.note(b_(26, q), n, .6, .40, rel=.4) for q, n in ((.5, 81), (1, 84), (1.5, 88))]; cel.chord(b_(26), [45, 52], 2.0, .28, at=.3, rel=.3); [tick(b_(26, q), int(q) % 2, .26) for q in (0, 1, 2, 3)]; bass.note(b_(26), 45, 1.0, .50); floor_(27, .46, 0, 2.4, br_=.5); [pz.note(b_(27, q), n, .1, .38) for q, n in ((1, 64), (2, 65))]
t = TT['WINK']; vib.chord(t, [69, 73, 76, 81], 1.0, .50, .012, rel=.5); orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, .24); bass.note(t, 45, .25, .62); troll(b_(27, 3), b_(28) - .02, 40, .16, .66); [pz.note(b_(27, 3) + i * .066, 64 + i, .07, .40 + .03 * i) for i in range(8)]
# ===== bar 28-29 · her sign: everybody has the same tune now; and the five notes with which every file closes
hit(b_(28), 'a', .30, .95); cym(b_(28), .55, 2.0); floor_(28, .80, br_=1.4)
for p, k, tr, v in ((opn, 0, 0, .76), (clar, 0, 0, .56), (vln, 1, 0, .54), (bones, 0, -12, .56), (vib, 0, 12, .40)): play(p, 28, k, tr, v)
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.2, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .66, at=.02, rel=.2, off=.02, bend=.2); piano.chord(t, [low - 12, low] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.3); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .6); timp(t, low, .8, 1)
for k, n, l in ((0, 69, .26), (.5, 74, .21), (1, 76, .26), (1.5, 77, .21), (2, 78, .50)):
    t = b_(29, k); [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.10, vib=20 if k == 2 else 0) for p, v, tr in ((opn, .80, 0), (clar, .56, 0), (bsn, .5, -12))]; vib.note(t, n + 12, .5, .4); gt.note(t, n - 12, .3, .6)
bass.note(b_(29), 45, .4, .74); bass.note(b_(29, 1), 40, .27, .70); bass.note(b_(29, 1.5), 44, .19, .70); hit(b_(29), 'a', .12, .6); night(b_(29, 2), 38, [54, 61, 64, 66, 71], .84, .62); bass.note(b_(29, 3.5), 33 + 5, .3, .6)

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values():
    if p is gt: p.y += gt2.y
    if p is gt2: continue
    sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')

