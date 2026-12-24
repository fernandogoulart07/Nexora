"""The music of THE SUITCASE: an original caper for a small band, G minor, 100 to the minute, swing (a beat = .6 s, a bar of four = 2.4 s; every cut
falls on a bar). A walking bass: one note on every beat, and they are the footsteps in the corridor. The tune is the amount of money that goes from hand to
hand: 7.513421, read as the steps of the scale: F D G B flat C A G. Whenever the suitcase changes hands, so does the tune: another instrument has it. It
closes with the five notes that end every file. Played by band.py: free recordings (CC0) of real instruments.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav; the instants of the picture come from times.json (info.js)"""
import json, os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
D_ = os.path.dirname(os.path.abspath(__file__)); TT = json.load(open(D_ + '/times.json')); DUR = 76.0; BR = 2.4; B = BR / 4; sw = lambda q: np.floor(q) + (2 / 3 if abs(q % 1 - .5) < 1e-6 else q % 1); b_ = lambda bar, q=0: bar * BR + float(sw(q)) * B; os.makedirs(W + '/stems', exist_ok=True); P = lambda n, **o: Part(n, DUR, **o)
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
def trem(p, t, ns, d, v): [p.note(t, n, d, v, at=.12, rel=.25, swell=[(0, .4), (.6, 1), (1, .8)]) for n in ns]
# ---- the rhythm
G = {'g1': ([43, 46, 48, 49], [58, 62, 65]), 'g2': ([50, 48, 46, 45], [58, 62, 65]), 'g3': ([43, 50, 46, 47], [58, 62, 67]), 'c': ([48, 51, 50, 47], [58, 63, 67]), 'cd': ([48, 43, 50, 42], [58, 63, 67]), 'd': ([50, 45, 42, 38], [60, 66, 69]), 'eb': ([51, 50, 48, 46], [58, 62, 67]), 'ad': ([45, 51, 50, 42], [60, 63, 67])}
def walk(bar, k, v=.62, br_=1, q0=0, q1=4, ch=.40, w=vib):                      # one note on every beat, the brushes round the drum, two chords behind the beat
    bs, ns = G[k]
    for q in range(4):
        if q0 <= q < q1: bass.note(b_(bar, q) - .006, bs[q], B * .96, v * (1.08 if q % 2 == 0 else 1), rel=.07)
    if br_:
        for q in range(4):
            if q0 <= q < q1: stir(b_(bar, q) - .02, B * 1.05, .34 * br_, q + bar); q % 2 and tap(b_(bar, q), .36 * br_)
    if ch:
        for q in (1.5, 3): q0 <= q < q1 and w.chord(b_(bar, q), ns, .55 if w is vib else .22, v * ch, .006, rel=.25)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.06, rel=.14)
def bongo(t, k=0, v=.5): cpz.note(t, 67 - 5 * k, .08, v * .6, rel=.03); br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .25, .30 * v, cut=1500 + 500 * (1 - k), rate=1.5 - .3 * k)
# ---- the tune: 7 . 5 1 3 4 2 1. (beat from the start, note, beats)
TUNE = [(0, 77, .95), (1, 74, .95), (2, 67, 1.6), (4, 70, .62), (4.5, 72, 1.3), (6, 69, .92), (7, 67, .95)]
def sing(p, bar, q=0, tr=0, v=.6, part=(0, 7), k=1.0, **o):
    N = [(b_(bar, q + a * k), n + tr, l * B * k, 0) for a, n, l in TUNE[part[0]:part[1]]]
    if p in (harp, piano, vib, gl, pz, cpz, gls, ms): [p.note(t, n, d * 1.3, v, rel=.3) for t, n, d, _ in N]
    else: p.line(N, v, **o)
def hit(t, lo, ns, d=.3, v=.8): bones.chord(t, ns[:3], d, v * .9, at=.010, rel=.14, bend=.3); opn.chord(t, [n + 12 for n in ns[-2:]], d, v * .7, at=.010, rel=.14, bend=.3); tuba.note(t, max(31, lo - 12 if lo > 43 else lo), min(d, .4), v); piano.chord(t, [lo - 12, lo] + ns, d * 1.3, v * .85, .003, rel=.3); bass.note(t, lo, max(.3, d), v); stab.chord(t, [n + 12 for n in ns[-2:]], .14, v * .7); drum(t, v)

# ===== bar 0-1 · a hotel bar at midnight. She listens; then somebody walks by
walk(0, 'g1', .60, 1); walk(1, 'cd', .60, 1); piano.chord(0, [55, 58, 62, 65, 69], 1.6, .40, .02, rel=.5); tpt.line([(b_(1, .5) - .3, 74, .28, 0), (b_(1, 1) - .3, 77, .5, .3)], .40, vib=18); [bongo(TT['WALK'] + i * B, i % 2, .8) for i in range(3)]; clar.line([(b_(1, 2), 62, .6, 0), (b_(1, 3), 60, .55, 0)], .40); trem(ct, b_(1, 2), [50, 57], 1.2, .34)
# ===== bar 2-4 · the corridor: footsteps. The clarinet has the tune; then nobody, only the bass; then he stops, and so does it
hit(b_(2), 43, [58, 62, 65], .25, .70); walk(2, 'g1', .72, 1.1); sing(clar, 2, 0, 0, .66, (0, 3), vib=20, scoop=.6); [bongo(b_(2, q), k, .7) for q, k in ((1, 0), (1.5, 1), (3, 0), (3.5, 0))]
walk(3, 'c', .90, .7, ch=0); sing(clar, 3, 0, 0, .62, (3, 5)); harp.chord(b_(3, 1.5), [58, 63, 67], .5, .30, .01)
walk(4, 'd', .78, 1, 0, 2, ch=0); sing(clar, 4, -.0, 0, .56, (5, 7)); bass.note(b_(4, 2), 43, .30, .80); bongo(b_(4, 2), 1, .9); trem(ct, b_(4, 2), [46, 53], 1.25, .40); trem(vt, b_(4, 2), [70, 77], 1.25, .32); vib.chord(TT['DOOR'], [70, 77, 81], 1.6, .46, .05, rel=.7); gl.note(TT['DOOR'], 89, 1.0, .34, rel=.5)
# ===== bar 5 · two latches
trem(ct, b_(5), [43, 50, 56], 2.25, .40); trem(vt, b_(5), [68, 74], 2.25, .34); [cpz.note(b_(5, q), n, .14, .52) for q, n in ((0, 43), (1, 44), (2, 46), (3, 47))]; [pz.note(t, n, .12, .60) for t, n in zip(TT['CLICK'], (74, 75))]; [harp.note(b_(5, 3) + .10 + i * .037, n, .8, .30 + .025 * i, rel=.4) for i, n in enumerate((43, 46, 50, 53, 55, 58, 62, 65, 67, 70, 74, 77, 79))]
# ===== bar 6-7 · the light: the tune, very slowly, in glass
gong(b_(6), 'soft' if 0 else 'p', .30, 4) if 0 else None; tri(b_(6), .22); hit(b_(6), 39, [55, 58, 62], .9, .62); cel.chord(b_(6), [51, 58], 4.4, .40, at=.25, rel=.4, swell=[(0, .5), (.4, 1), (1, .7)]); vla.chord(b_(6), [62, 67], 4.4, .36, at=.25, rel=.4); vln.chord(b_(6), [74, 79], 4.4, .34, at=.3, rel=.4, vib=16)
for p, tr, v in ((gls, 0, .52), (gl, 12, .40), (vib, 0, .42)): sing(p, 6, .5, tr, v)
bass.note(b_(6, 2), 46, 1.0, .5); bass.note(b_(7), 39, 1.1, .5); bass.note(b_(7, 2), 38, .5, .52)
for i in range(16): q = i / 16; pz.note(b_(7, 1) + (SH := TT['SHUT'] - .25 - b_(7, 1)) * (q ** .62), 62 + [0, 3, 6, 9][i % 4], .06, .30 + .34 * q); cpz.note(b_(7, 1) + SH * (q ** .62), 50 + [0, 3][i % 2], .06, .28 + .30 * q)
troll(b_(7, 2), b_(8) - .02, 38, .10, .62)
# ===== bar 8 · shut. Empty. And a label
hit(b_(8), 43, [55, 58, 62], .22, .95); timp(b_(8), 43, .9, 1.0); bone_ = bones; bsn.line([(b_(8, .5), 46, .25, 0), (b_(8, 1), 45, .25, 0), (b_(8, 1.5), 43, .5, .2)], .50); bass.note(b_(8, 1), 45, .3, .5); hit(TT['LT'][0], 50, [60, 66, 69], .12, .70); bass.note(b_(8, 3), 42, .5, .66); stir(b_(8, 3), B, .34, 2); tap(b_(8, 3), .4)
# ===== bar 9 · the next hand. The muted trumpet takes over
walk(9, 'g3', .74, 1.1); sing(tpt, 9, 0, 0, .56, (0, 3), vib=22); [bongo(b_(9, q), k, .7) for q, k in ((1, 0), (1.5, 1), (3, 0), (3.5, 0))]; trem(ct, b_(9, 2), [55, 58], 1.1, .26)
# ===== bar 10-12 · from hand to hand: at every cut somebody else has it
C = TT['CUTS']; WHO = [(sax, 0, .72), (bones, -12, .72), (clar, 0, .74), (horn, -12, .72), (tpt, 0, .66), (vln, 0, .62), (bsn, -12, .72), (flute, 12, .62), (opn, 0, .70), (slo, 0, .70), (sax, 0, .74)]
RUN = [[(0, 77, .9), (1, 74, .9)], [(0, 67, 1.0), (1, 70, .5), (1.5, 72, .42)], [(0, 69, .9), (1, 67, .85)], [(0, 74, .85)], [(0, 77, .45), (.5, 76, .4)], [(0, 74, .85)], [(0, 67, .85)], [(0, 70, .45)], [(0, 72, .45)], [(0, 69, .45)], [(0, 67, .5)]]
for i, (t, (p, tr, v), r) in enumerate(zip(C, WHO, RUN)): p.line([(t + float(sw(q)) * B, n + tr, l * B, .3 if not q else 0) for q, n, l in r], v, vib=20, breath=.3); hit(t, [43, 50, 48, 50, 42, 43, 46, 48, 49, 50, 42][i], [[58, 62, 65], [58, 62, 67], [58, 63, 67], [60, 66, 69], [60, 66, 69], [58, 62, 65], [58, 62, 65], [58, 63, 67], [58, 63, 67], [60, 66, 69], [60, 66, 72]][i], .14, .46 + .02 * i)
for bar, k in ((10, 'g1'), (11, 'cd'), (12, 'g2')): walk(bar, k, .78, 1.25, ch=.3, w=piano); [bongo(b_(bar, q), kk, .85) for q, kk in ((.5, 0), (1, 0), (1.5, 1), (2.5, 0), (3, 0), (3.5, 1))]
troll(b_(12, 2), b_(13) - .02, 38, .16, .70); swell(b_(12, 1), 'short' if 0 else 'fast', .35, 1.7) if 0 else None; [ms.note(b_(12, 2) + i * .075, 62 + i // 2, .08, .4 + .02 * i, rel=.05) for i in range(16)]
# ===== bar 13 · one window at a time: a note for every room
hit(b_(13), 43, [55, 58, 62], .16, .62); bass.note(b_(13), 43, 1.2, .46); bass.note(b_(13, 2), 38, 1.1, .44); WN = [77, 74, 67, 70, 72, 69, 67, 74]
for i, n in enumerate(WN): t = b_(13) + i * .3 + .01; vib.note(t, n, .9, .52, rel=.4); gl.note(t, n + 12, .7, .36, rel=.4); cpz.note(t, n - 24, .12, .34)
# ===== bar 14-16 · more and more of them, until every room was used
t = b_(14); i = 0
while t < b_(16, 1) - .02:
    u = (t - b_(14)) / (b_(16, 1) - b_(14)); n = WN[i % 8] + 12 * ((i // 8) % 2) - (0 if u < .5 else 0); (pz, harp, ms)[i % 3].note(t, n, .25, .34 + .34 * u, rel=.12); i % 2 or vib.note(t, n, .4, .32 + .22 * u, rel=.2); i % 4 or gl.note(t, n + 12, .4, .3 + .2 * u, rel=.2); t += .30 / (1 + 4.6 * u ** 1.3); i += 1
for q in range(9): t = b_(14, q); bass.note(t, [43, 43, 45, 45, 46, 46, 48, 49, 50][q], B * .9, .46 + .045 * q); cpz.note(t, [55, 55, 57, 57, 58, 58, 60, 61, 62][q], .15, .4 + .04 * q); q > 1 and [bongo(b_(14, q + d), k, .4 + .05 * q) for d, k in ((0, 0), (.5, 1))]
for d, ns, v in ((0, [55, 58, 62], .28), (4, [58, 63, 67], .38), (8, [60, 66, 69], .52)): l = (4 if d < 8 else .95) * B; cel.chord(b_(14, d), [ns[0] - 12, ns[1] - 12], l, v, at=.3, rel=.15); vla.chord(b_(14, d), ns[:2], l, v, at=.3, rel=.15); vln.chord(b_(14, d), [ns[1] + 12, ns[2] + 12], l, v, at=.3, rel=.15, vib=18); horn.chord(b_(14, d), ns[:2], l, v * .9, at=.2, rel=.15)
troll(b_(15), b_(16, 1) - .02, 38, .10, .85)
hit(b_(16, 1), 43, [55, 58, 62, 69], 1.6, 1.0); timp(b_(16, 1), 43, .95, 1.6); cym(b_(16, 1), .6, 2.4); tpt.note(b_(16, 1), 74, 1.5, .7, bend=.6, vib=22, swell=[(0, 1), (1, .35)]); vln.chord(b_(16, 1), [79, 82], 1.6, .55, rel=.4, vib=20); gl.note(b_(16, 2.5), 91, 1.4, .40, rel=.8); vib.note(b_(16, 2.5), 79, 1.4, .34, rel=.6)
# ===== bar 17 · in her eyes
bass.note(b_(17), 39, 1.1, .56); bass.note(b_(17, 2), 38, 1.0, .56); trem(ct, b_(17), [46, 51], 2.3, .32); [vib.note(b_(17) + i * .3 + .06, n, .6, .40, rel=.3) for i, n in enumerate((75, 74, 70, 67, 66, 69, 72, 74))]; slo.line([(b_(17, 2), 62, .5, 0), (b_(17, 3), 60, .5, 0)], .40)
# ===== bar 18-19 · the lounge: all of them, the same step, the same instant
for bar, bs, ns in ((18, [43, 43, 42, 42], [55, 58, 62]), (19, [41, 41, 40, 38], [55, 58, 62])):
    for q in range(4): t = b_(bar, q); bass.note(t, bs[q], .30, .80); cpz.chord(t, [bs[q] + 12, ns[0]], .10, .62); pz.chord(t, ns[1:], .10, .52); stab.chord(t, [n + 12 for n in ns[1:]], .07, .40); tap(t, .55); drum(t, .55 if q % 2 == 0 else .3); piano.chord(t, [bs[q] - 12, bs[q]], .22, .5, rel=.05)
for p, tr, v in ((bsn, -24, .64), (bones, -24 + 12, .50), (clar, -12, .52), (cel, -12, .46)): p.line([(b_(18, q), n + tr, l * B, .2) for q, n, l in ((0, 77, .5), (1, 74, .5), (2, 67, .5), (3, 70, .5), (4, 72, .5), (5, 69, .5), (6, 67, .5), (7, 66, .8))], v, breath=0, vib=0, slur=.02)
# ===== bar 20 · they look at the one who came from outside
hit(b_(20), 42, [54, 60, 63, 69], .20, .92); trem(ct, b_(20) + .1, [45, 51], 2.2, .44); trem(vt, b_(20) + .1, [72, 78], 2.2, .38); flute.line([(b_(20, 1), 77, .30, 0), (b_(20, 1.5), 74, .22, 0), (b_(20, 2), 67, .8, 0)], .36, vib=30); bass.note(b_(20, 3), 38, .5, .6); cpz.note(b_(20, 3.5), 42, .12, .6)
# ===== bar 21-22 · three hats
for i, t in enumerate(TT['SWAP']): hi = [79, 77, 75, 74, 72, 70][i]; clar.line([(t + k * .1, n, .10, 0) for k, n in enumerate((hi, hi - 2, hi - 4, hi - 5, hi - 7, hi - 5))], .56, breath=0, vib=0, slur=.03); bass.note(t, [43, 46, 48, 50, 51, 50][i], .30, .70); pz.chord(t + B / 2, [[58, 62], [58, 62], [60, 63], [60, 66], [58, 63], [60, 66]][i], .08, .52); cpz.note(t, 55, .08, .5); bongo(t, 0, .8); bongo(t + B * .667, 1, .7)
[(p.line([(TT['LIFT'][k], n, .34, .2), ], .66, vib=0, breath=0, fall=2.2, rel=.12), bass.note(TT['LIFT'][k], lo, .25, .66)) for k, n, lo in ((0, 58, 50), (1, 57, 45)) for p in (bones,)]; [pz.note(TT['LIFT'][k] + .02, n, .1, .5) for k, n in ((0, 70), (1, 69))]
# ===== bar 23 · there it is
hit(b_(23), 43, [55, 58, 64, 69], .9, .92); cym(b_(23), .45, 1.8); [harp.note(b_(23) + i * .03, n, 1.2, .40, rel=.5) for i, n in enumerate((43, 50, 55, 58, 62, 64, 69, 74, 79, 82))]; walk(23, 'g1', .60, .8, 1, 4, ch=.3); sing(sax, 23, 1 - 0, 0, .58, (3, 7), k=.75) if 0 else sax.line([(b_(23, 1.5), 70, .30, 0), (b_(23, 2), 72, .55, .2), (b_(23, 3), 69, .28, 0), (b_(23, 3.5), 67, .30, 0)], .60, vib=22)
# ===== bar 24-25 · her verdict; and the trumpet agrees
walk(24, 'eb', .60, .9, ch=.34); walk(25, 'ad', .60, .9, ch=.34); tpt.line([(b_(25, 2) - .1, 74, .28, 0), (b_(25, 2.5), 77, .34, .3), (b_(25, 3), 75, .28, 0), (b_(25, 3.5), 74, .30, 0)], .50, vib=20)
# ===== bar 26 · the tag has no name
trem(ct, b_(26), [38, 45, 51], 2.3, .44); trem(vt, b_(26), [66, 72], 2.3, .34); bass.note(b_(26), 38, 1.2, .6); [harp.note(b_(26) + .42 + i * .036, n, .8, .34 + .01 * i, rel=.4) for i, n in enumerate((50, 54, 57, 60, 63, 66, 69, 72, 75, 78, 81, 84))]; vib.chord(b_(26, 2), [66, 72, 75], 1.2, .40, .04, rel=.4); clar.line([(b_(26, 2), 69, .28, 0), (b_(26, 2.5), 72, .3, 0), (b_(26, 3), 75, .55, .2)], .42)
# ===== bar 27-28 · what she always says
walk(27, 'g1', .62, 1, ch=.38); walk(28, 'cd', .62, 1, 0, 2, ch=.38); piano.chord(b_(27), [55, 58, 62, 65], 1.2, .34, .02, rel=.4); cel.line([(b_(27, 2), 62, 1.1, 0), (b_(28), 63, .55, 0), (b_(28, 1), 60, .55, 0)], .36); tri(TT['WINK'], .26); vib.chord(TT['WINK'], [74, 79, 82, 86], 1.0, .50, .012, rel=.5); bass.note(TT['WINK'], 43, .25, .66); [ms.note(b_(28, 3) + i * .075, 62 + i, .08, .4 + .03 * i, rel=.05) for i in range(8)]; troll(b_(28, 3), b_(29) - .02, 38, .2, .6)
# ===== bar 29-30 · her sign, everybody has the tune; and the five notes with which every file closes
hit(b_(29), 43, [55, 58, 62, 65], .30, .92); cym(b_(29), .5, 2.0); walk(29, 'g1', .82, 1.3, 1, 4, ch=.4, w=piano); [bongo(b_(29, q), k, .9) for q, k in ((.5, 0), (1, 0), (1.5, 1), (2.5, 0), (3, 0), (3.5, 1))]
for p, tr, v in ((tpt, 0, .74), (sax, -12, .70), (clar, 0, .60), (vln, 0, .50)): p.line([(b_(29, q), n + tr, l * B, .2) for q, n, l in ((0, 77, .9), (1, 74, .9), (2, 67, .62), (2.5, 70, .3), (3, 72, .62), (3.5, 69, .3))], v, vib=22, breath=.3)
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .74, at=.02, rel=.2, off=.02, bend=.2); opn.chord(t, ns[3:], d * .92, v * .66, at=.02, rel=.2, off=.02, bend=.2); piano.chord(t, [low - 12, low] + [n + 12 for n in ns[1:4]], d, v * .72, .005, rel=.3); drum(t, .8, .8); stab.chord(t, ns[3:], .12, v * .6); timp(t, low, .8, 1)
for k, n, l in ((0, 74, .29), (.5, 79, .18), (1, 81, .29), (1.5, 82, .18), (2, 83, 1.15)):
    t = b_(30, k); [p.note(t, n + tr, l, v, bend=.4, bt=.06, at=.012, rel=.2, vib=24 if k == 2 else 0, swell=[(0, .9), (.3, 1), (1, .3)] if k == 2 else None) for p, v, tr in ((tpt, .80, 0), (opn, .46, 0), (clar, .56, -12))]; vib.note(t, n, .6, .4); ms.note(t, n - 12, .3, .6)
bass.note(b_(30), 38, .5, .74); bass.note(b_(30, 1), 45, .3, .70); bass.note(b_(30, 1.5), 42, .2, .70); hit(b_(30), 38, [54, 60, 63], .12, .6); night(b_(30, 2), 43, [55, 59, 66, 69, 76], .84, 1.2); [harp.note(b_(30, 2) + .05 + i * .04, n, 1.2, .36 + .01 * i, rel=.5) for i, n in enumerate((43, 47, 50, 54, 57, 59, 62, 66, 69, 71, 74, 78, 81))]

for p in {id(v): v for v in list(globals().values()) if isinstance(v, Part)}.values(): sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT'); print(p.n, round(float(np.abs(p.y).max()), 2), end=' · ')
