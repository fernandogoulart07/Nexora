"""The music of THE FASTEST HAND: an original piece for a duel in a saloon, D minor, 120 to the minute, straight (a beat = .5 s, a bar of four = 2 s; every
cut falls on a bar). Two strings gallop, a clock of wood counts, a harmonica cries, somebody whistles (it is a flute). The tune begins with three notes
that are over before one has heard them: that is the hand. What the machine does is iron: an anvil, a brake drum, a ratchet. When it knocks on the
table, the piano player stops. It closes with the five notes that end every file. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav; the instants of the picture come from times.json (info.js)"""
import json, os
import numpy as np, soundfile as sf
from band import Part, SR, V, C, K, W, rnd
D_ = os.path.dirname(os.path.abspath(__file__)); TT = json.load(open(D_ + '/times.json')); DUR = 78.0; BR = 2.0; B = BR / 4; b_ = lambda bar, q=0: bar * BR + q * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
gt, gt2, bass, piano, honky, vib, bow, gl = P('strum', pan=.30, width=.8), P('strum', pan=-.34, width=.8), P('bass', width=.5), P('piano', pan=-.18, width=.9), P('honky', pan=-.30, width=.8), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.34, width=.7)
gt2.n = 'strum'; harp, opn, bones, tuba, horn, stab = P('harp', pan=-.30, width=.9), P('open', pan=.20), P('bone', pan=-.14), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.28)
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
# ---- the rhythm: long short-short, long short-short; the horse does not know where it is going
CH = {'d': (38, [50, 57, 62, 65]), 'c': (36, [52, 55, 60, 67]), 'bb': (34, [53, 58, 62, 65]), 'a': (33, [52, 57, 61, 64]), 'g': (31, [50, 55, 58, 62]), 'f': (29, [53, 57, 60, 65])}
def ride(bar, k, v=.6, q0=0, q1=4, dr=1.0, low=1, g=(gt, gt2)):
    r, ns = CH[k]
    for q in range(4):
        if not q0 <= q < q1: continue
        t = b_(bar, q)
        for d, a in ((0, 1), (.5, .62), (.75, .78)): g[0].chord(t + d * B, ns[:2] if d == 0 else ns[1:3], .10, v * a, .006, rel=.06); d and g[1].chord(t + d * B, ns[2:4], .09, v * a * .72, .005, rel=.05)
        if low: bass.note(t - .004, r + (12 if r < 33 else 0) + (7 if q == 2 else 0) - (0 if q != 3 else 5 if r > 35 else 0), B * .9, v * (1.05 if q % 2 == 0 else .9), rel=.07)
        if dr: tap(t + .5 * B, .30 * dr, .36); tap(t + .75 * B, .42 * dr, .40); q % 2 and tap(t, .60 * dr); q % 2 == 0 and drum(t, .42 * dr, .5); shake(t + .5 * B, .26 * dr)
def pick(bar, k, v=.42, q0=0, q1=4):                                             # one string after the other
    r, ns = CH[k]; O = [0, 1, 2, 3, 2, 1, 2, 3]
    for i in range(8):
        if q0 <= i / 2 < q1: gt.note(b_(bar, i / 2), ns[O[i]], .5, v * (1.1 if i % 4 == 0 else .9), rel=.25)
    if q0 == 0: bass.note(b_(bar), r + (12 if r < 33 else 0), 1.3, v, rel=.2)
# ---- the tune: three notes, gone before one has heard them; and then the long one. (beat, note, beats)
TUNE = [(0, 74, .25), (.25, 76, .25), (.5, 77, 1.0), (1.5, 74, .5), (2, 69, 1.4), (3.5, 72, .5), (4, 74, .75), (4.75, 72, .25), (5, 70, 1.0), (6, 69, 1.9)]
def sing(p, bar, q=0, tr=0, v=.6, part=(0, 10), th=None, **o):
    N = [(b_(bar, q + a), n + tr, l * B * .97, 0) for a, n, l in TUNE[part[0]:part[1]]]
    if p in (harp, piano, honky, vib, gl, pz, cpz, xy, gt, gt2): [p.note(t, n, d * 1.2, v, rel=.3) for t, n, d, _ in N]
    else: p.line(N, v, **{'slur': .035, 'vib': 26, **o})
    if th: sing(th, bar, q, tr - 4, v * .8, part, **o)
def hit(t, k, d=.3, v=.8, br_=1):
    lo, ns = CH[k]; lo += 12 if lo < 36 else 0
    if br_: bones.chord(t, [n + (0 if n > 52 else 12) for n in ns[:3]], d, v * .85, at=.010, rel=.14, bend=.3); opn.chord(t, [n + 12 for n in ns[1:3]], d, v * .62, at=.010, rel=.14, bend=.3); stab.chord(t, [n + 12 for n in ns[-2:]], .14, v * .7); tuba.note(t, lo, min(d, .4), v)
    piano.chord(t, [lo - 12, lo] + ns, d * 1.4, v * .85, .003, rel=.3); gt.chord(t, ns, d * 1.5, v, .010, rel=.3); bass.note(t, lo, max(.3, d), v); drum(t, v); timp(t, lo, v * .8, .8)
def cry(N, v=.55, **o): bdn.line([(b_(*a), n, l, 0) for a, n, l in N], v, **{'vib': 34, 'vr': 5.6, 'scoop': 1.4, 'slur': .08, 'breath': .8, **o})

# ===== bar 0-1 · a saloon, late. The piano player is in no hurry; then something knocks on the table, and he stops
HK = [(0, [50, 57], [65, 69]), (.5, [], [74]), (1, [45, 53], [62, 69]), (1.5, [], [73, 76]), (2, [50, 57], [74, 77]), (2.75, [], [72]), (3, [43, 50], [70, 74]), (3.5, [], [69]), (4, [45, 52], [69, 73]), (4.5, [], [67]), (5, [38, 45], [65, 69, 74])]
[honky.chord(b_(0, q) + .004 * (q % 1 > 0), lo + hi, .42, .50 if lo else .40, .012, rel=.12) for q, lo, hi in HK]; [bass.note(b_(0, q), n, .42, .46) for q, n in ((0, 38), (1, 45), (2, 38), (3, 43), (4, 45), (5, 38))]; [tap(b_(0, q), .22, .3) for q in (1, 3, 5)]; cry([((0, 2), 81, .85)], .30)
[(brake(b_(1, 2) + i * .085, .3, .42, 1.25 - .08 * i), cpz.note(b_(1, 2) + i * .085, 50 - i, .08, .5)) for i in range(4)]; honky.note(b_(1, 2) + .05, 66, .22, .30, rel=.05); trem(ct, b_(1, 2.6), [38, 45], .72, .34)
# ===== bar 2-3 · the hand. Low strings of the guitar, and its fingers are the drum
for bar in (2, 3):
    for q, n in ((0, 50), (.5, 50), (1.5, 53), (2, 50), (2.5, 50), (3.5, 51 if bar == 3 else 48)): gt.note(b_(bar, q), n, .30, .62, bend=.25, rel=.2); bass.note(b_(bar, q), n - 12, .22, .62)
    tick(b_(bar, 1)); tick(b_(bar, 3), 1)
for r in TT['ROLL']: [(brake(r + i * .075, .28 + .06 * i, .40, 1.3 - .08 * i), cpz.note(r + i * .075, 50 - i, .07, .52)) for i in range(4)]
hit(b_(2), 'd', .20, .72); hit(b_(2, 2), 'd', .9, .92); cym(b_(2, 2), .45, 1.8); anvil(b_(2, 2), .6, .42, .8); cry([((2, 2.5), 81, 1.25), ((3, 1), 80, .2), ((3, 1.4), 81, .9)], .62, fall=2.0); trem(vt, b_(3), [69, 74], 1.9, .30)
# ===== bar 4-5 · a coin falls, slowly. The clock counts; the strings climb; it takes one and a half seconds
S0, S1 = TT['BORN'], TT['SNAP']; gl.note(S0, 93, 1.0, .40, rel=.6); vib.note(S0, 81, 1.4, .40, rel=.5); [tick(S0 + i * .25, i % 2, .34 + .040 * i) for i in range(12)]; bass.note(b_(4), 38, .9, .56); pick(4, 'd', .30, 0, 1)
for i, n in enumerate((57, 58, 59, 60, 61, 62)): trem(ct, S0 + i * .5, [n - 12], .52, .28 + .05 * i, 0); trem(vt, S0 + i * .5, [n + 12, n + 15], .52, .24 + .05 * i, 0)
[timp(S0 + d, 38, .22 + .05 * i, .3) for i, d in enumerate((0, .30, 1, 1.30, 2, 2.30, 2.5, 2.8))]; [harp.note(S0 + .1 + i * .13, 98 - [0, 3, 5, 9, 12, 15, 17, 21, 24, 27, 29, 33, 36, 39, 41, 45, 48, 51, 53, 57][i], .4, .28, rel=.3) for i in range(20)]
anvil(S1, 1, 1.0); hit(S1, 'd', .16, 1.0); clap(S1, .5)
# ===== bar 6 · and it is taken
gong(S1 + .02, 'mf', .22, 2.6); gt.note(b_(6), 50, 1.4, .6, bend=.4, rel=.5); bass.note(b_(6), 38, 1.6, .56); flute.line([(b_(6, 1), 86, .12, 0), (b_(6, 1.25), 88, .12, 0), (b_(6, 1.5), 89, .55, 0), (b_(6, 2.75), 86, .30, 0), (b_(6, 3.25), 81, .40, 0)], .44, vib=30, slur=.03); tick(b_(6, 2)); tick(b_(6, 3), 1)
# ===== bar 7-8 · the first people. They run; they are late
for i in range(6): cpz.note(b_(7, i * .5), [50, 53, 57, 58, 60, 61][i], .10, .60); bsn.note(b_(7, i * .5), [50, 53, 57, 58, 60, 61][i], .14, .56, rel=.05); tap(b_(7, i * .5), .30 + .04 * i, .4)
[clap(TT['LATE'] + d, .42) for d in (0, .16, .30)]; bones.line([(TT['LATE'] + .32, 62, .30, 0), (TT['LATE'] + .62, 61, .55, 0)], .60, vib=0, fall=3.0)
for q, n in ((0, 50), (.5, 50), (1.5, 53), (2, 50), (2.5, 50), (3.5, 49)): gt.note(b_(8, q), n, .30, .56, bend=.25, rel=.2); bass.note(b_(8, q), n - 12, .22, .56)
clar.line([(b_(8, .5), 74, .22, 0), (b_(8, 1), 73, .22, 0), (b_(8, 1.5), 72, .22, 0), (b_(8, 2), 69, .7, 0)], .44, fall=1.0); troll(b_(8, 2.5), b_(9) - .02, 45, .12, .62); tick(b_(8, 1)); tick(b_(8, 3), 1)
# ===== bar 9-11 · again, again: at every cut the iron; and over it somebody whistles
for bar, k in ((9, 'd'), (10, 'c'), (11, 'bb')): ride(bar, k, .66, q1=4 if bar < 11 else 2, dr=1.1)
ride(11, 'a', .72, 2, 4, 1.2); sing(flute, 9, 0, 12, .66, vib=30); sing(gt2, 9, 0, 0, .60)
for i, (t, e) in enumerate(zip(TT['CUTS'], TT['CUTS'][1:] + [TT['CEND']])): h = t + (e - t) * (.62 if e - t > .4 else .55); anvil(h, .55 + .04 * i, .46 + .02 * i, 1 + .02 * i, .5); drum(h, .5); stab.chord(h, [62 + i % 3, 69], .10, .40 + .02 * i); xy.note(h, 74 + i, .2, .42)
troll(b_(11, 1), b_(12) - .02, 45, .10, .8); [harp.note(b_(11, 2.6) + i * .034, n, .5, .32 + .012 * i, rel=.3) for i, n in enumerate((45, 49, 52, 55, 57, 61, 64, 67, 69, 73, 76, 79, 81, 85, 88, 91, 93))]
# ===== bar 12 · a hundred and twenty-seven
hit(b_(12), 'd', .9, 1.0); cym(b_(12), .6, 2.2); anvil(b_(12), .8, .5, .8); [(brake(b_(12, q) + i * .06, .25, .34, 1.3 - .08 * i), cpz.note(b_(12, q) + i * .06, 50 - i, .06, .44)) for q in (1, 2, 3) for i in range(4)]; opn.line([(b_(12, 1.5), 74, .12, 0), (b_(12, 1.75), 76, .12, 0), (b_(12, 2), 77, .9, .2)], .56, vib=26, slur=.03)
# ===== bar 13-15 · and everybody puts money on the table: faster, higher
for bar, k, v in ((13, 'd', .58), (14, 'bb', .68), (15, 'c', .78)): ride(bar, k, v, q1=4 if bar < 15 else 2, dr=.9 + .15 * (bar - 13))
ride(15, 'a', .84, 2, 4, 1.3); sing(opn, 14, 0, 0, .66, th=None, vib=26); sing(bones, 14, 0, -12, .54, vib=16); sing(flute, 14, 0, 12, .50); [vln.chord(b_(13 + i), [n + 12 for n in CH[k][1][1:3]], 1.96, .30 + .09 * i, at=.25, rel=.12, vib=16) for i, k in enumerate(('d', 'bb', 'c'))]; [cel.note(b_(13 + i), CH[k][1][0] - (0 if i else 0), 1.96, .34 + .08 * i, at=.2, rel=.12) for i, k in enumerate(('d', 'bb', 'c'))]
rng = np.random.default_rng(5); [(gl if i % 3 else xy).note(t, int(rng.choice([86, 89, 93, 96, 98, 101])), .2, .22 + .16 * (t - TT['BUYS']) / 5, rel=.15) for i, t in enumerate(np.sort(TT['BUYS'] + 5.2 * rng.random(56) ** .8))]
troll(b_(15), b_(16) - .02, 45, .10, .85)
# ===== bar 16 · it opens. Nothing moves; and out
hit(b_(16), 'd', .14, .92); trem(ct, b_(16) + .1, [38, 44], .85, .40); tick(b_(16, .5), 1, .5); anvil(TT['SELL'], .4, .34, 1.4, .5); hit(TT['SELL'] + .28, 'd', .8, .72, 0); gt.note(TT['SELL'] + .28, 50, 1.2, .66, bend=.5, rel=.4); cry([((16, 2.2), 77, .35), ((16, 3), 74, .5)], .46, fall=1.5)
# ===== bar 17 · with one arm
harp_ = [98, 96, 93, 89, 86, 84, 81, 77, 74, 72, 69, 65, 62, 60, 57, 53, 50, 48, 45, 41, 38]; [harp.note(TT['SWEEP'] + i * .042, n, .5, .48 - .006 * i, rel=.3) for i, n in enumerate(harp_)]; [honky.note(TT['SWEEP'] + i * .042, n - 2, .10, .34, rel=.05) for i, n in enumerate(harp_)]; troll(b_(17), b_(17, 2), 38, .7, .2); hit(b_(17, 2), 'd', .20, .70, 0)
for q, n in ((2, 50), (2.5, 50), (3.5, 49)): gt.note(b_(17, q), n, .30, .60, bend=.25, rel=.2); bass.note(b_(17, q), n - 12, .22, .60)
# ===== bar 18-20 · eighteen of them press; the scale climbs
UPS = [50, 52, 53, 55, 57, 58, 60, 62, 64, 65, 67, 69, 70, 72, 74, 76, 77, 80]
for i, t in enumerate(TT['PUSH']): xy.note(t, UPS[i] + 24, .25, .46 + .012 * i); pz.note(t, UPS[i] + 12, .12, .48); cpz.note(t, UPS[i], .12, .56); brake(t, .3, .34, 1 + .03 * i); i % 2 == 0 and (bass.note(t, 38 + [0, 0, 7, 0, 5, 0, 7, 0, 6][i // 2], .40, .60), tick(t, 0, .4)); i % 2 and tap(t, .34, .4)
for i, ns in enumerate(([50, 57], [50, 58], [49, 57])): cel.chord(b_(18, .5 + i * 3.1), ns, 1.55, .26 + .06 * i, at=.3, rel=.2)
hit(TT['ONE'], 'a', .10, .60, 0); trem(vt, TT['ONE'] + .02, [76, 82], .30, .30); T1 = TT['ONE'] + .30; anvil(T1, .8, .60, .75); bass.note(T1, 38, .8, .8); timp(T1, 38, .8); tuba.note(T1, 38, .5, .8); piano.chord(T1, [26, 38], .8, .7, rel=.3)
# ===== bar 21-23 · the board: every token, and what was left of it
pick(21, 'd', .44); bow.note(b_(21), 69, 1.9, .34, at=.3, rel=.5); bow.note(b_(21), 74, 1.9, .30, at=.3, rel=.5)
for i, (t, w) in enumerate(TT['FLIP']):
    if w: gl.note(t, [86, 89, 93, 96][i % 4], .3, .40, rel=.2); vib.note(t, [74, 77, 81][i % 3], .3, .34, rel=.2)
    elif i % 2 == 0: cpz.note(t, [50, 49, 48, 46, 45, 43][(i // 14) % 6], .06, .40); tap(t, .22, .30)
for bar, k in ((22, 'bb'), (23, 'g')): r, ns = CH[k]; [bass.note(b_(bar, q), r + 12, B * .9, .56) for q in range(4)]; cel.chord(b_(bar), ns[:2], 1.95, .34, at=.2, rel=.15); vla.chord(b_(bar), ns[2:], 1.95, .30, at=.2, rel=.15)
clar.line([(b_(23, 1.5), 74, .24, 0), (b_(23, 2), 73, .24, 0), (b_(23, 2.5), 70, .24, 0), (b_(23, 3), 69, .46, 0)], .40)
# ===== bar 24 · five of them paid for all the others
bass.note(b_(24), 45, 1.7, .6); cel.chord(b_(24), [45, 52], 1.9, .36, at=.15, rel=.2)
for j, n in enumerate((69, 73, 76, 79, 81)): t = TT['BEST'] + j * .25; gl.note(t, n + 12, .8, .50, rel=.5); vib.note(t, n, .8, .52, rel=.5); harp.note(t, n, .6, .48, rel=.4); opn.note(t, n, .14 if j < 4 else .60, .42 + .04 * j, rel=.12, vib=20)
troll(b_(24, 2.5), b_(25) - .02, 38, .08, .55)
# ===== bar 25-27 · the duel: a bell; a harmonica; nobody breathes
def bell(t, v=.8): piano.chord(t, [26, 38, 50], 1.9, v * .8, rel=.5); vib.chord(t, [50, 62, 65], 1.9, v * .55, rel=.6); gong(t, 'mf', .20 * v, 2.4); timp(t, 38, v * .7); gt.note(t, 50, 1.6, v * .7, bend=.4, rel=.4)
bell(b_(25), .9); cry([((25, .5), 81, .75), ((25, 2), 80, .28), ((25, 2.6), 81, .62)], .62, fall=1.2); trem(ct, b_(25), [38, 45], 1.95, .30); [tick(b_(25, q), int(q) % 2, .34) for q in (1, 2, 3)]
bell(b_(26), .8); trem(vt, b_(26), [69, 70], 1.95, .30); trem(ct, b_(26), [38, 44], 1.95, .36); [(brake(b_(26, .5 + i * .75), .25, .36, 1.3 - .07 * i), cpz.note(b_(26, .5 + i * .75), 53 - i, .08, .5)) for i in range(4)]; [tick(b_(26, q), int(q) % 2, .36) for q in (1, 2, 3)]
bell(b_(27), .7); U0, U1 = TT['UP'], TT['SNAP2']; vib.note(U0, 81, 1.2, .40, rel=.4); gl.note(U0, 93, .8, .36, rel=.5); trem(vt, U0, [69, 70, 75], U1 - U0, .46); trem(ct, U0, [39, 45], U1 - U0, .46); [tick(U0 + i * .125, i % 2, .30 + .04 * i) for i in range(12)]; troll(U0 + .4, U1 - .03, 38, .10, .75)
anvil(U1, 1, 1.0); hit(U1, 'd', .12, .95); clap(U1, .4)
# ===== bar 28-29 · she did not move
pick(28, 'g', .46); pick(29, 'd', .44); flute.line([(b_(28, 2.75), 86, .12, 0), (b_(28, 3), 88, .12, 0), (b_(28, 3.25), 89, .50, 0), (b_(29, .5), 86, .24, 0), (b_(29, 1), 81, 1.3, 0)], .42, vib=32, slur=.03); cel.chord(b_(28), [43, 50], 1.9, .28, at=.3, rel=.3); cel.chord(b_(29), [50, 57], 1.9, .28, at=.3, rel=.3); [tick(b_(29, q), int(q) % 2, .3) for q in (1, 3)]
# ===== bar 30-31 · look at the seconds: the clock again, and the guitar thinks
pick(30, 'bb', .52); pick(31, 'c', .52); [tick(b_(30, i / 2), i % 2, .34) for i in range(16)]; clar.line([(b_(30, .5), 69, .3, 0), (b_(30, 1.5), 70, .3, 0), (b_(30, 2.5), 74, .9, 0), (b_(31, 1), 72, .3, 0), (b_(31, 2), 67, .3, 0), (b_(31, 3), 64, .6, 0)], .44); vla.chord(b_(30), [58, 62], 1.95, .28, at=.3, rel=.2); vla.chord(b_(31), [60, 64], 1.95, .28, at=.3, rel=.2)
# ===== bar 32-33 · the plate: a number, not a name
trem(ct, b_(32), [38, 45], 1.95, .34); trem(ct, b_(33), [37, 45], 1.95, .36); bow.note(b_(32), 74, 1.9, .36, at=.3, rel=.4); bow.note(b_(33), 76, 1.9, .36, at=.3, rel=.4); bass.note(b_(32), 38, 1.6, .6); bass.note(b_(33), 45, 1.6, .6); vib.line if 0 else [vib.note(b_(32, q), n, .7, .40, rel=.4) for q, n in ((1, 77), (2, 76), (3, 73), (5, 79), (6, 77), (7, 76))]; cry([((33, 2), 76, .3), ((33, 2.8), 73, .55)], .42)
# ===== bar 34-35 · no rush
pick(34, 'd', .50); pick(35, 'g', .50, 0, 2); cry([((34, 2.2), 74, .35), ((34, 3), 77, .55), ((35, .2), 79, .5)], .36, breath=.4); cel.chord(b_(34), [50, 57], 1.9, .28, at=.3, rel=.3)
t = TT['WINK']; vib.chord(t, [74, 77, 81, 86], 1.0, .50, .012, rel=.5); orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, .24); bass.note(t, 38, .25, .62); [gt2.note(b_(35, 3) + i * .0625, 62 + i, .07, .42 + .03 * i, rel=.04) for i in range(8)]; troll(b_(35, 2.5), b_(36) - .02, 45, .16, .66)
# ===== bar 36-37 · her sign, everybody has the tune; the five notes with which every file closes; and the hand turns it off
hit(b_(36), 'd', .30, .95); cym(b_(36), .55, 2.0); ride(36, 'd', .80, dr=1.4); hit(b_(36, 2), 'a', .12, .6)
for p, tr, v in ((opn, 0, .76), (flute, 12, .60), (vln, 0, .52), (bones, -12, .56)): sing(p, 36, 0, tr, v, (0, 6))
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.2, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .66, at=.02, rel=.2, off=.02, bend=.2); piano.chord(t, [low - 12, low] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.3); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .6); timp(t, low, .8, 1)
for k, n, l in ((0, 74, .24), (.5, 79, .20), (1, 81, .24), (1.5, 82, .20), (2, 83, .46)):
    t = b_(37, k); [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.10, vib=20 if k == 2 else 0) for p, v, tr in ((opn, .80, 0), (clar, .56, -12))]; vib.note(t, n, .5, .4); gt.note(t, n - 12, .3, .6)
bass.note(b_(37), 38, .4, .74); bass.note(b_(37, 1), 45, .25, .70); bass.note(b_(37, 1.5), 42, .18, .70); hit(b_(37), 'a', .12, .6); night(b_(37, 2), 43, [55, 59, 66, 69, 76], .84, .50); anvil(TT['GRIP'], .8, .7); tick(TT['OFF'], 0, .7); bass.note(TT['OFF'], 31 + 12, .3, .6)

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values():
    if p is gt: p.y += gt2.y
    if p is gt2: continue
    sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
