"""The music of the Christmas update: Carol of the Bells (Mykola Leontovych, "Shchedryk", 1916: it belongs to everybody) as a jazz waltz, 180 to the minute: a bar is one second, and something happens on every bar.
The arrangement is ours. Played by the band of the films (../the-naughty-list/band.py: real recordings, all CC0; stage.py: everybody has his place in a small club).
    NXV_WORK=… python3 music.py → $NXV_WORK/music.wav (48 kHz, stereo, float)
0 the bells, and something heavy · 2 she comes in · 4 the calendar · 6, 9, 12, 15 a door, and the band · 18 nobody breathes · 19 the last door: the same four notes, slower, a muted trumpet · 23 the bass has them now · 33 free, locked · 35 the sign, everybody · 38 G major"""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../mandy-kit']
from band import Part, SR, K, V, W, rnd; import band, stage, soundfile as sf
WHO = 1; LEN = 40.0; N = int(LEN * SR); db = lambda x: 10 ** (x / 20)
DR, PC = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'; S = {}
def p(n):
    if n not in S: S[n] = Part(n, LEN + .5)
    return S[n]
r0 = np.random.default_rng(24); LATE = dict(bass=-.004, bsn=.010, clar=.010, sax=.016, trumpet=.012, open=.004, bone=.006, xylo=0, vibes=.006, slo=.014)
# ---- the kit
class Kit:
    d = 'drums'
    kick = lambda s, t, v=.6, g=1.0: p(s.d).hit(t, DR + 'kick_buzz/buzz_kick_with_snare_buzz_vl*.wav', v, g, d=.35)
    floor = lambda s, t, v=.6, g=1.0: p('toms').hit(t, DR + 'tom_floor/tom_floor_vl*.wav', v, g, d=.42)
    low = lambda s, t, v=.6, g=.9: p('toms').hit(t, DR + 'tom_mlow/tom_mlow_vl*.wav', v, g, d=.36)
    mid = lambda s, t, v=.6, g=.85: p('toms').hit(t, DR + 'tom_mhi/tom_mhi_vl*.wav', v, g, d=.32)
    snare = lambda s, t, v=.6, g=.8: p(s.d).hit(t, DR + 'snare_main/snare_hit_vl*_top.wav', v, g, d=.30)
    rim = lambda s, t, v=.8, g=.9: p(s.d).hit(t, DR + 'snare_edge/snare_edge_vl*_top.wav', v, g, d=.30)
    foot = lambda s, t, v=.7, g=.35: p(s.d).hit(t, DR + 'hat_foot/hh_foot_vl*.wav', v, g, d=.10)
    hat = lambda s, t, v=.5, g=.30: p(s.d).hit(t, DR + 'hat_closed/hh_closed_vl*.wav', v, g, d=.10)
    ride = lambda s, t, v=.6, g=.42: p('cym').hit(t, DR + 'ride/ride_vl*.wav', v, g, d=.9, rel=.4)
    crash = lambda s, t, v=.8, g=1.0, d=2.2: p('cym').hit(t, DR + 'crash/crash_vl*.wav', v, g, d=d, rel=.8)
    splash = lambda s, t, v=.8, g=.8, d=.35: p('cym').hit(t, DR + 'splash/splash_vl*.wav', v, g, d=d, rel=.2)
    brush = lambda s, t, v=.5, g=.5, d=.5, o=0: p('brush').hit(t, DR + f'snare_stir/stir_dl{1 + o % 4}_rr*.wav', v, g, d=d, off=.8 + .4 * (o % 5), at=.05, rel=.12)
    tap = lambda s, t, v=.25, g=.5: p('brush').hit(t, DR + 'snare_main/snare_hit_vl*_top.wav', v, g, d=.2, cut=5200)
    gran = lambda s, t, v=.9, g=1.0: p('orch').hit(t, PC + 'BDrumNewhit_v*_Sum.wav', v, g, d=1.0, rel=.5)
    gong = lambda s, t, g=.5: p('orch').hit(t, PC + 'gongHit_mf.wav', .9, g, d=2.6, rel=1.0)
    swell = lambda s, t, g=.7, k='Short': p('orch').hit(t, PC + f'susCymb1-cresc-{k}*.wav', .9, g)
    tri = lambda s, t, g=.35: p('orch').hit(t, PC + 'Triangle3-Hit_*.wav', .7, g, d=1.2, rel=.4)
    tree = lambda s, t, g=.35: p('orch').hit(t, PC + 'BellTree_Stroke1*.wav', .7, g, d=1.6, rel=.6)
    def fill(s, t, q, L, v0=.5, v1=1.0):                                    # L: the drums one after the other, q seconds apart
        for i, k in enumerate(L):
            if k != '.': dict(f=s.floor, l=s.low, m=s.mid, s=s.snare, k=s.kick, r=s.rim)[k](t + i * q, v0 + (v1 - v0) * i / max(1, len(L) - 1))
D_ = Kit()
# ---- the brass: a chord thrown at a word. low: trombones and tuba, high: trumpets; d None: short
def stab(t, low, high=(), v=.95, d=None, fall=0, tuba=1):
    for n in low:
        if d: p('bone').note(t, n, d, v, vib=22, vd=.3, fall=fall, swell=[(0, 1), (.18, .66), (1, 1.05)], rel=.10)
        p('bonest').note(t, n, .30, v, rel=.06)
    for n in high:
        if d: p('open').note(t, n, d, v * .95, vib=20, vd=.3, fall=fall, swell=[(0, 1), (.18, .62), (1, 1.1)], rel=.10)
        p('stab').note(t, n, .26, v, rel=.06)
    if tuba and low: p('tuba').note(t, min(low) - 12, .34 if not d else min(d, .7), v, rel=.08)
def bass(t, n, d, v=.6): p('bass').note(t + LATE['bass'], n, d, v, rel=.06)
def tune(n, L, v=.7, **o): p(n).line([(*q, 0)[:4] for q in L], v, late=LATE.get(n, 0), **o)


SW = .58; Q = 1 / 3; T = lambda b, q=0: b + q * Q
MO = [(0, 70, .9), (1, 69, .5), (1 + SW, 70, .4), (2, 67, .9)]                                  # the four notes
PO = [[(0, 79, .95), (1, 79, .5), (1 + SW, 77, .4), (2, 75, .9)], [(0, 74, .95), (1, 74, .5), (1 + SW, 72, .4), (2, 70, .9)], [(0, 72, .95), (1, 72, .5), (1 + SW, 74, .4), (2, 72, .9)], [(0, 67, 2.8)]]      # oh, how they pound
sl = lambda t, v=.5: p('bells').hit(t, PC + 'Sleighbells_Hit_v*_Mid.wav', v, .8, rel=.25)
CAP = dict(clst=.10, stab=.14, xylo=.08, pizz=.14)                                             # short strings and short tongues
def motif(b, n, up=0, v=.6, d=1.3):
    for q, k, l in MO: p(n).note(T(b, q), k + up, min(l * Q * d, CAP.get(n, 9)), v * (1.12 if q == 0 else .92), rel=.10, hum=.001)
def sing(n, b, L, up=0, v=.7, **o): tune(n, [(T(b, q), k + up, l * Q * .97, 1 if q == 0 else 0) for q, k, l in L], v, **o)
def wz(b, root, five, v=.62, k=1, ride=1):                                                      # one bar of the waltz: the bass, brushes on two and three, a ride that skips, sleigh bells
    bass(T(b), root, Q * 1.9 if k == 2 else Q * .95, v * 1.1); k != 2 and (bass(T(b, 1), five, Q * .9, v * .85), bass(T(b, 2), root + 12 if root < 36 else root, Q * .9, v * .9)); D_.kick(T(b), .55, .5)
    for q in (1, 2): D_.brush(T(b, q), .5, .55, Q, b + q); D_.tap(T(b, q), .30, .5); sl(T(b, q), .42)
    if ride: [D_.ride(T(b, q), .55 if q == 0 else .42, .40) for q in (0, 1, 2)]; D_.ride(T(b, 1 + SW), .34, .30); D_.ride(T(b, 2 + SW), .30, .26)
GM, GF, EB, D7, CM, BB = ([43, 50, 58, 62], [67, 70, 74]), ([41, 50, 57, 62], [65, 70, 74]), ([39 + 12, 55, 58, 63], [67, 70, 75]), ([42, 50, 54, 60], [66, 69, 74]), ([48, 55, 58, 63], [67, 72, 75]), ([46, 53, 58, 62], [65, 70, 77])
RT = {'g': (31, 38), 'f': (29, 36), 'e': (39, 34), 'd': (38, 33), 'c': (36, 31), 'b': (34, 41)}
# 0–2 · the bells; a word; and what they get
for b in (0, 1): motif(b, 'glock', 12, .5); motif(b, 'pizz', 0, .62); sl(T(b, 1), .5); sl(T(b, 2), .5)
stab(0, *GM, .92, .16); D_.kick(0, .9, .8); D_.splash(0, .7, .5); bass(0, 31, .9, .8); [p('ctrem').note(0, n, .95, .5, swell=[(0, .4), (1, 1)], rel=.06) for n in (43, 46, 50)]; D_.fill(T(0, 2), Q / 3, 'sml', .5, .8)
stab(1.0, [39, 45, 51, 55], [61, 67, 73], 1.0, .55, fall=3.0); D_.gran(1.0); D_.crash(1.0, .95, .9, .8); D_.floor(1.0, 1.0); p('timp').note(1.0, 39, .8, 1.0, rel=.4); bass(1.0, 27 + 12, .7, .9); p('piano').chord(1.0, [27, 39, 51], .8, .9, 0, rel=.2); D_.fill(T(1, 1.5), Q / 2, 'lff', .7, 1)
# 2–4 · she. 4–6 · the calendar comes down
for i, (b, r) in enumerate(((2, 'g'), (3, 'f'), (4, 'e'), (5, 'd'))): wz(b, *RT[r], .66); motif(b, 'vibes', 0, .62); motif(b, 'pizz', 12, .55); motif(b, 'clar', 0, .5, 1.0)
stab(2.0, *GM, .86, .14); stab(3.0, *GF, .95, .20); D_.snare(3.0, .85, .8); D_.crash(3.0, .6, .5, .8); D_.splash(2.0, .7, .5)
[p('violin').note(4.0, n, .95, .5, swell=[(0, .4), (1, .8)], rel=.05) for n in (75, 79)]; [p('violin').note(5.0, n, .95, .62, swell=[(0, .6), (1, 1.1)], rel=.04) for n in (74, 81)]; [p('viola').note(4.0 + i, n, .95, .5, rel=.05) for i, n in enumerate((67, 66))]; D_.swell(4.75, .55); [p('glock').note(4.0 + i * Q / 2, 79 + (0, 3, 5, 7, 10, 12, 10, 7, 5, 3, 0, 2)[i], .4, .38, rel=.3) for i in range(12)]; D_.fill(5.5, Q / 3, 'ssmmlf'[:4], .5, .95)
# 6–18 · four doors, three bars each. The brass has the bells; then the reeds; then how they pound
CH = 'gfe dgf ebc gcd'.replace(' ', ''); AC = dict(g=GM, f=GF, e=EB, d=D7, c=CM, b=BB)
for i, r in enumerate(CH):
    b = 6 + i; wz(b, *RT[r], .74); l, h = AC[r]; D_.foot(T(b, 1), .8, .45)
    if i % 3 == 0: stab(b, l, h, .95, .16); D_.crash(b, .8, .6, .9); D_.gran(b, .7, .6); D_.snare(b, .8, .7); [p('harp').note(b + .03 * k, n, .7, .5, rel=.3, hum=.001) for k, n in enumerate((67, 70, 74, 79, 82, 86))]
    else: [p('piano').chord(T(b, q), [n + 12 if n < 50 else n for n in l[1:]] + h[:1], .16, .5, .004, rel=.08) for q in (1, 2 + SW)]
    if i % 3 == 2: D_.fill(T(b, 2), Q / 3, ('sml', 'rsm', 'smf', 'sss')[i // 3], .55, .9)
for b in (6, 7, 8): motif(b, 'open', 0, .74, 1.0); motif(b, 'stab', 12, .55, .6); motif(b, 'glock', 12, .42)
for b in (9, 10, 11): motif(b, 'sax', 0, .76, 1.15); motif(b, 'clst', 12, .6, .6); motif(b, 'vibes', 12, .5)
[p('bone').note(9 + i, n, .9, .6, swell=[(0, .4), (.7, 1), (1, .7)], rel=.08) for i, n in enumerate((54, 55, 53))]
for i in range(3): sing('open', 12 + i, PO[i], -12, .82, vib=18, scoop=.5); sing('violin', 12 + i, PO[i], 0, .7, vib=10, scoop=.3); motif(12 + i, 'pizz', 12, .5); motif(12 + i, 'glock', 12, .36)
[p('horn').note(12 + i, n, .92, .7, swell=[(0, .5), (.6, 1), (1, .8)], rel=.08) for i, n in enumerate((58, 58, 60))]
for i, k in enumerate((0, 5, 7)): motif(15 + i, 'open', k, .80 + .04 * i, 1.0); motif(15 + i, 'violin', k + 12, .64, 1.0); motif(15 + i, 'bone', k - 12, .74, 1.0); motif(15 + i, 'xylo', k + 12, .6, .5)
[p('timp').note(17 + i * Q / 3, 38, .1, .35 + .06 * i, rel=.05) for i in range(9)]; D_.swell(16.9, .6)
# 18–19 · nobody breathes. 19 · the door
bass(18.0, 38, .5, .5); p('piano').chord(18.0, [38, 50, 57, 63], .8, .42, .0, rel=.4); [p('glock').note(18.0 + q, n, .5, .32, rel=.5) for q, n in ((0, 94), (Q, 93), (2 * Q, 94))]; [p('vtrem').note(18.0, n, .98, .35, swell=[(0, .1), (1, 1)], rel=.03) for n in (69, 75)]; D_.swell(18.25, .5)
stab(19.0, [43, 50, 53, 58], [65, 69, 74], 1.0, 1.4, fall=.6); D_.crash(19.0, 1.0, 1.0, 2.4); D_.gran(19.0); D_.gong(19.0, .5); p('timp').note(19.0, 43, 1.4, .95, rel=.6); p('piano').chord(19.0, [31, 43, 55, 58, 62, 69], 1.6, .8, 0, rel=.4)
for b, r, v in ((19, 'g', .7), (20, 'f', .66), (21, 'e', .66), (22, 'd', .66)): wz(b, *RT[r], v, 2, 0); D_.ride(T(b), .45, .34); D_.ride(T(b, 2), .34, .28); D_.foot(T(b, 1), .7, .4)
tune('trumpet', [(19.62, 70, .60, 1), (20.26, 69, .32), (20.62, 70, .34), (21.0, 67, .92, 1), (21.98, 66, .42), (22.40, 69, .55)], .80, vib=30, scoop=1.1); [[p('vtrem').note(19.4 + (b - 19) * 1.0, n, 1.0, .42, swell=[(0, .6), (.5, 1), (1, .6)], rel=.2) for n in c] for b, c in ((19, (62, 65)), (20, (62, 65)), (21, (58, 63)), (22, (60, 66)))]
[p('piano').chord(T(b, 1.5), c, .5, .40, .010, rel=.25) for b, c in ((20, [53, 57, 62, 65]), (21, [51, 55, 58, 62]), (22, [48, 54, 57, 63]))]; [motif(b, 'vibes', 12, .34) for b in (21, 22)]; D_.fill(22.67, Q / 3, 'sml', .4, .7)
# 23–31 · the bass has the bells now. A game every two bars, and the band lands on it
for i, b in enumerate(range(23, 31)):
    up = (0, 0, 0, 0, 1, 1, 0, 0)[i]; [p('bsn').note(T(b, q), k - 24 + 12 + up, l * Q * .9, .74, rel=.06) for q, k, l in MO]; [bass(T(b, q), k - 36 + 12 - 12 + 12 + up if k - 24 + up > 40 else k - 24 + up, l * Q * .9, .74 if q == 0 else .62) for q, k, l in MO]; [D_.brush(T(b, q), .5, .5, Q, b + q) for q in range(3)]; [D_.tap(T(b, q), .3, .55) for q in (1, 2)]; D_.kick(T(b), .55, .5); [D_.ride(T(b, q), .46, .34) for q in range(3)]; D_.ride(T(b, 1 + SW), .32, .26); sl(T(b, 2), .36)
[motif(b, 'xylo', 12, .55, .5) for b in (23, 24)]; [motif(b, 'pizz', 0, .6) for b in (23, 24, 29, 30)]
for b, (l, h) in ((25, GM), (27, ([44, 51, 59, 63], [68, 71, 75])), (29, GM)): stab(b, l, h, .95, .14); D_.crash(b, .7, .5, .7); D_.snare(b, .8, .75); D_.gran(b, .7, .5); D_.fill(b - Q, Q / 3, 'sml', .5, .85)
tune('clar', [(T(25, 1), 74, .3), (T(25, 1.9), 75, .16), (T(25, 2.4), 73, .16), (T(26), 74, .3, 1), (T(26, 1), 70, .16), (T(26, 1.6), 69, .16), (T(26, 2.2), 66, .24)], .7, vib=10, scoop=.4)
[(p('xylo').note(27 + i * Q / 2, 80 + (0, 3, 6, 3)[i % 4], .08, .5 + .02 * i, rel=.05), D_.rim(27 + i * Q / 2, .35 + .03 * i, .5)) for i in range(11)]
[p('pizz').note(T(29, q), n, .16, .66) for q, n in ((.5, 79), (1.5, 78), (2.5, 77), (3.5, 76), (4.5, 75))]; stab(30.35, [50, 54, 60], [66, 72], .8, tuba=0); [p('glock').note(30.36 + .04 * i, n, .7, .42, rel=.4) for i, n in enumerate((86, 90, 93))]
# 31–33 · how they pound, for the file. 33 · free: the only major chord so far. 34 · and locked
for i in (0, 1): wz(31 + i, *RT['eb'[i]], .74); sing('violin', 31 + i, PO[i], 0, .72, vib=10, scoop=.3); sing('sax', 31 + i, PO[i], -12, .74, vib=18, scoop=.6); motif(31 + i, 'glock', 12, .34); [p('viola').note(31 + i, n, .92, .55, rel=.06) for n in ((67, 63), (62, 58))[i]]
D_.crash(31, .6, .45, .8); D_.fill(32.67, Q / 3, 'sml', .5, .8); wz(33, *RT['b'], .70); wz(34, *RT['d'], .74)
stab(33.0, *BB, .92, .30); D_.splash(33.0, .8, .6); D_.tri(33.0, .4); [p('harp').note(33.0 + .035 * k, n, .8, .5, rel=.3, hum=.001) for k, n in enumerate((70, 74, 77, 82, 86, 89, 94))]; [p('glock').note(33.0 + .06 * i, n, .7, .4, rel=.4) for i, n in enumerate((82, 86, 89))]
stab(34.0, *D7, .95, .22); D_.gran(34.0, .8, .6); D_.snare(34.0, .85, .8); [p('timp').note(34.33 + i * Q / 4, 38, .08, .35 + .07 * i, rel=.05) for i in range(8)]; D_.swell(34.2, .55); D_.fill(34.67, Q / 4, 'ssmf', .7, 1)
# 35–40 · the sign: everybody. The last bell is in the major
for i, r in enumerate('egcd'): b = 35 + i * .75 if 0 else 35 + i
for i, r in enumerate('egc'):
    b = 35 + i; wz(b, *RT[r], .82); l, h = AC[r]; stab(b, l, h, .95, .9 if i < 2 else .5); D_.crash(b, .95 if i == 0 else .6, .8 if i == 0 else .4, 1.2); D_.gran(b, .9, .7); sing('open', b, PO[i], 0, .88, vib=16, scoop=.4); sing('violin', b, PO[i], 12, .74, vib=10, scoop=.3); sing('sax', b, PO[i], -12, .74, vib=16, scoop=.5); motif(b, 'glock', 12, .5); motif(b, 'xylo', 12, .6, .5); motif(b, 'pizz', 12, .6); [sl(T(b, q), .6) for q in range(3)]
[stab(T(37, q), [50, 54, 60], [66, 69, 74], .9, tuba=0) for q in (1.5, 2.25)]; D_.fill(37.5, Q / 3, 'smlf', .7, 1); [p('timp').note(37.4 + i * .06, 38, .08, .5 + .05 * i, rel=.05) for i in range(9)]
stab(38.0, [43, 50, 55, 59], [67, 71, 74, 79], 1.0, 1.7, fall=.3); D_.crash(38.0, 1.0, 1.0, 1.9); D_.gran(38.0); D_.kick(38.0, 1, 1); p('timp').note(38.0, 43, 1.5, 1.0, rel=.4); bass(38.0, 31, 1.6, .95); p('piano').chord(38.0, [31, 43, 55, 59, 62, 67, 74], 1.7, .8, 0, rel=.3); [p('violin').note(38.0, n, 1.8, .66, rel=.2) for n in (79, 83, 86)]; [p('harp').note(38.05 + .035 * k, n, 1.0, .5, rel=.4, hum=.001) for k, n in enumerate((67, 71, 74, 79, 83, 86, 91, 95))]; D_.tree(38.1, 1.0, .4) if 0 else D_.tree(38.1, .40); [sl(38.0 + q * Q, .5) for q in range(5)]
[p('glock').note(38.33 + q * Q * 1.0, n + 12, .6, .5 - .04 * i, rel=.5) for i, (q, n) in enumerate(((0, 71), (1, 69), (1.5, 71), (2, 67), (3, 79)))]
# ---- how loud each one plays while he plays, and where he stands
LV = dict(bass=-18.5, bone=-20, bonest=-21, tuba=-23, open=-21, stab=-21.5, trumpet=-20.5, horn=-26, bsn=-23, bsst=-24, clar=-20, clst=-24, sax=-20.5, xylo=-25, vibes=-25, glock=-29, glass=-32, harp=-25, piano=-24, cpizz=-22, pizz=-25, violin=-24, viola=-25, cello=-25, vtrem=-28, flute=-25, bells=-30, ctrem=-27, timp=-24, drums=-21, toms=-18.5, cym=-26, brush=-27, orch=-23, clap=-30)
stage.AT.update(bells=(2.0, 3.6, 1.2, .9), toms=(1.0, 3.2, .8, .8), cym=(1.5, 3.3, 1.2, .7), clst=stage.AT['clar'], bsst=stage.AT['bsn'], xylo=(2.4, 2.8, 1.0, .9), timp=(-.6, 5.4, .9, 1.0), clap=(-1.4, 2.6, 1.3, 1.0))
dry, far = np.zeros((N, 2)), np.zeros((N, 2)); peaks = {}
for n, q in S.items():
    x = q.y.astype(np.float64)[:N]; b = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = b[b > max(b.max() * .12, 1e-9)]
    if not len(on): print('silent', n); continue
    x *= db(LV[n]) / np.sqrt((on ** 2).mean())
    if n in ('bone', 'open', 'trumpet', 'sax'): x = np.tanh(x * 2.2) / 2.0
    if n == 'bass': x = .6 * x + .4 * np.tanh(x * 7) / 5.2
    a, e, f = stage.place(x, n); dry += a + .62 * e; far += f; peaks[n] = round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)
mu = dry + .50 * stage.tail(far, (1.7, 1.4, .7)); mu = np.tanh(mu * 1.3) / 1.2; sf.write(f'{W}/music.wav', mu.astype(np.float32), SR, subtype='FLOAT'); print(WHO, 'peaks', peaks); print('level', ' '.join(f'{20 * np.log10(np.sqrt((mu[int(i * .5 * SR):int((i + 1) * .5 * SR)] ** 2).mean()) + 1e-9):.0f}' for i in range(int(LEN * 2))))
