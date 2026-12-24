"""The music of the film: the noir jazz of the first video of this case (../parichka-video/band.py: D minor, 120 to the minute in cut time, a quarter note is 0.25 s), written again on the grid of this one. Played by the band of the kit (mandy-kit/band.py: real recordings, all CC0).
    KIT=… NXV_WORK=… python3 band.py → $NXV_WORK/mus.wav (48 kHz, stereo, float)
 0 the stamp, and a bright chord when the case is still open · 3 thirty wallets, louder with every one · 6.5 the way down · 9 good news: it swings · 12.5 the eye · 14 on tiptoe · 17.5 the watch · 20 the same, darker · 22.5 all of it adds up · 26 it swings again · 29.5 one chord for each word · 33 the site · 35 the sign"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.environ.get('KIT', HERE + '/../mandy-kit')]
from band import Part, SR, K, V, W, rnd; import band, stage, soundfile as sf
LEN = 39.0; N = int(LEN * SR); db = lambda x: 10 ** (x / 20); DATA = json.load(open(HERE + '/data.json'))
DR, PC = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'; S = {}
def p(n):
    if n not in S: S[n] = Part(n, LEN + .5)
    return S[n]
LATE = dict(bass=-.004, bsn=.010, clar=.010, sax=.016, trumpet=.012, open=.004, bone=.006, xylo=0, vibes=.006)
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
D_ = Kit(); q = .25; SW = .64; T = lambda x: x * q
def stab(t, low, high=(), v=.95, d=None, fall=0, tuba=1):                   # a chord thrown at a word: trombones and tuba, trumpets
    for n in low:
        if d: p('bone').note(t, n, d, v, vib=22, vd=.3, fall=fall, swell=[(0, 1), (.18, .66), (1, 1.05)], rel=.10)
        p('bonest').note(t, n, .30, v, rel=.06)
    for n in high:
        if d: p('open').note(t, n, d, v * .95, vib=20, vd=.3, fall=fall, swell=[(0, 1), (.18, .62), (1, 1.1)], rel=.10)
        p('stab').note(t, n, .26, v, rel=.06)
    if tuba and low: p('tuba').note(t, min(low) - 12, .34 if not d else min(d, .7), v, rel=.08)
def bass(x, n, d, v=.6): p('bass').note(T(x) + LATE['bass'], n, T(d), v, rel=.06)
def tune(n, x, L, v=.7, **o): p(n).line([(T(x + a), m, T(d), *c, 0)[:4] for a, m, d, *c in L], v, late=LATE.get(n, 0), **o)
def jungle(a, z, v=.6, up=0):                                              # DUM da-da DUM da-da
    for x in range(a, z):
        e = v * (1 + up * (x - a) / max(1, z - a))
        if x % 2 == 0: D_.floor(T(x), min(1, e * 1.25)); D_.kick(T(x), min(1, e), .8)
        else: D_.low(T(x), e * .72); D_.low(T(x + SW), e * .60); D_.foot(T(x))
        if x % 8 == 7: D_.mid(T(x + SW), e * .9)
def tip(x, L, v=.62):                                                      # on tiptoe: plucked cellos, bassoon and bass, short
    for a, n in L: p('cpizz').note(T(x + a), n, .20, v, rel=.10); p('bsst').note(T(x + a), n, .12, v * .9, rel=.05); a == int(a) and bass(x + a, n - 12 if n - 12 >= 28 else n, .9, v * .9)
def shine(t, ns, v=.55):                                                   # the glass stops: vibraphone, harp and wineglasses, one on top of the other
    for i, n in enumerate(ns): p('vibes').note(t + .03 * i, n, 1.2, v, rel=.5); p('harp').note(t + .03 * i, n, 1.0, v, rel=.4, hum=.001); i % 2 == 0 and p('glass').note(t, n - 12 if n > 84 else n, .95, .5, swell=[(0, .2), (.2, 1), (1, .4)], rel=.3)
snap = lambda x, g=.32: p('clap').hit(T(x), V + 'Percussion/Claves1_Hit_v*_Sum.wav', .6, g, d=.10)
GR = dict(vib=34, vr=6.4, breath=.4, bright=1.5, slur=.05)

def swing(x, n, WK, lead, L, v=.8):                                        # a ride, a bass that walks, one that sings and the vibraphone behind
    for i, m in zip(range(n), WK): D_.ride(T(x + i), .64, .48); i % 2 and D_.ride(T(x + i + SW), .44, .34); i % 2 and D_.foot(T(x + i), .9, .55); i % 4 == 0 and D_.kick(T(x + i), .55, .55); bass(x + i, m - (12 if m > 47 else 0), .96, .78)
    L = [q for q in L if q[0] + q[2] <= n]; tune(lead, x, L, v, vib=20, scoop=.6); [p('vibes').note(T(x + a), m + (0 if m > 74 else 12), .5, .55, rel=.25) for a, m, *_ in L[1::2]]
def climb(x, k=0):                                                         # six quarters up, four chords, and it goes on
    D_.crash(T(x), .7, .4, .7); jungle(x, x + 6, .46, 1.0); [(p('xylo').note(T(x + .5 * a), n + k, .13, .56 + .03 * a, rel=.07), p('clst').note(T(x + .5 * a), (n - 12 if n > 84 else n) + k, .10, .55 + .03 * a, rel=.05)) for a, n in enumerate([62, 65, 68, 69, 74, 77, 80, 81, 86, 89, 92, 93])]
    tune('bsn', x, [(0, 38 + k, .6, 1), (.64, 41 + k, .36), (1, 43 + k, .62), (1.64, 44 + k, 1.0, 1), (2.64, 43 + k, .36), (3, 41 + k, .62), (3.64, 44 + k, .36), (4, 45 + k, .62, 1), (4.64, 46 + k, .5), (5.2, 48 + k, .8, 1)], .85, breath=0, bright=1.3); [bass(x + a, n + k, .9, .85) for a, n in enumerate((38, 41, 43, 44, 45, 47))]
    [p('ctrem').note(T(x), n + k, 1.46, .6, swell=[(0, .15), (1, 1)], rel=.05) for n in (50, 56, 57)]; [p('vtrem').note(T(x + 2), n + k, .96, .55, swell=[(0, .15), (1, 1)], rel=.05) for n in (68, 74)]; D_.swell(T(x + 4.4), .5)
    for i, (l, h) in enumerate((([44, 50, 56, 60], [65, 68, 74, 77]), ([45, 51, 57, 61], [66, 69, 75]), ([46, 52, 58, 62], [67, 70, 76]), ([47, 53, 59, 63], [68, 71, 77, 80]))):
        t = T(x + 6 + i); stab(t, [n + k for n in l], [n + k for n in h], 1.0 if i in (0, 3) else .86, {0: .22, 3: .80}.get(i), fall=1.4 if i == 3 else 0); D_.kick(t, 1, 1); D_.snare(t, .85, .8); i in (0, 3) and (D_.crash(t, 1, .85, 1.2), D_.gran(t, 1, 1.0)); bass(x + 6 + i, 32 + i + k, .9, .9)
    jungle(x + 10, x + 14, .7); [bass(x + 10 + a, n + k, .9, .8) for a, n in enumerate((35, 36, 37, 38))]; D_.fill(T(x + 13), T(1 / 3), 'rsm', .7, 1)
def alarm(x, k=0):                                                         # ten quarters: two words, a watch that ticks, the number
    stab(T(x), [n + k for n in (50, 53, 57, 62)], [n + k for n in (65, 69, 74)], .92); D_.crash(T(x), .8, .5, .8); D_.kick(T(x), .9, .9); D_.snare(T(x), .8, .7); stab(T(x + 2), [n + k for n in (51, 54, 58, 63)], [n + k for n in (66, 70, 75)], .90); D_.snare(T(x + 2), .8, .7); [snap(x + a, .42) for a in range(5)]; [bass(x + a, n + k, .9, .72) for a, n in enumerate((38, 38, 39, 39, 40, 38, 41, 43, 44, 45))]
    t = T(x + 5); stab(t, [n + k for n in (44, 50, 56, 60)], [n + k for n in (65, 68, 74, 77)], .98, .5, fall=2.5); D_.crash(t, 1, .8, 1.0); D_.gran(t, .9, .9); D_.kick(t, 1, 1); jungle(x + 6, x + 10, .52); D_.fill(T(x + 9), T(1 / 3), 'smf', .6, 1)
TW = (38, 41, 45, 47, 48, 45, 43, 41, 43, 46, 45, 49, 50, 45)
# 0–3 s · the stamp; at 1.5 a bright chord: the case is still open
stab(.012, [44, 50, 56, 60], [65, 68, 74, 77], 1.0, .95, fall=1.2); D_.crash(.0, 1, 1.0, 2.0); D_.gran(.0, 1, 1.1); D_.kick(.0, 1, 1); D_.gong(.02, .42); p('timp').note(.0, 38, 1.4, 1.0, rel=.5); p('piano').chord(.004, [26, 38, 44, 50, 56], 1.2, .9, 0, rel=.3)
jungle(2, 12, .30); [bass(x, n, 1.8, .62) for x, n in ((2, 38), (4, 37), (6, 41), (8, 39), (10, 37))]; [D_.brush(T(x), .5, .7, .26, x) for x in range(2, 12)]; [p('ctrem').note(T(2), n, 1.0, .36, swell=[(0, .4), (.5, .5), (1, 1)], rel=.08) for n in (50, 56)]; stab(T(6), [53, 57, 60], [65, 69, 72, 76], .82, .5); D_.snare(T(6), .8, .7); D_.crash(T(6), .7, .5, .8); shine(T(6), [77, 81, 84, 88], .5); D_.fill(T(11.34), T(1 / 3), 'sm', .5, .7)
# 3–6.5 · thirty wallets around the loaf
stab(T(12), [50, 53, 57, 62], [65, 69, 74], .8); stab(T(14), [51, 54, 58, 63], [66, 70, 75], .8); climb(12)
# 6.5–9 · down the stairs, a note for every coin
x = 26; stab(T(x), [50, 53, 57, 62], [65, 69, 74], .95); D_.crash(T(x), .9, .55, .9); D_.kick(T(x), .9, .9); D_.snare(T(x), .8, .7); stab(T(x + 2), [51, 54, 58, 63], [66, 70, 75], .92); D_.snare(T(x + 2), .8, .7); [bass(x + a, n, .9, .72) for a, n in enumerate((38, 38, 39, 39, 40, 41, 38, 37, 36, 33))]
for i, n in enumerate([98, 97, 95, 93, 92, 91, 89, 88, 86, 85, 83, 81, 80, 79, 77, 76, 74, 73, 71, 68]): t = T(x) + .72 + .034 * i; p('xylo').note(t, n, .10, .62 + .015 * i, rel=.06, hum=.001); p('pizz').note(t, n - 12, .12, .58, rel=.06, hum=.001); i % 2 and D_.low(t, .30 + .025 * i, .8)
t = T(x + 5.6); stab(t, [44, 50, 56, 60], [65, 68, 74], .95, .5, fall=4.0); D_.crash(t, 1, .8, 1.0); D_.gran(t, 1, 1.0); D_.kick(t, 1, 1); jungle(x + 7, x + 10, .5); D_.fill(T(x + 9), T(1 / 3), 'smf', .7, 1)
# 9–12.5 · good news: at last it swings
x = 36; stab(T(x), [50, 53, 57, 64], [69, 73, 76], .95, .20); D_.crash(T(x), .9, .6, 1.0); D_.gran(T(x), .8, .6); [(stab(T(x + a), [48, 53, 57, 62], [69, 72, 77], .80, tuba=0), D_.snare(T(x + a), .7, .6)) for a in (2, 5, 8)]
swing(x, 14, TW, 'sax', [(2.64, 69, .36), (3, 74, .64, 1), (3.64, 77, .36), (4, 76, .64), (4.64, 74, 1.0, 1), (6, 72, .64), (6.64, 69, .36), (7, 72, .64, 1), (7.64, 74, 1.0), (9, 70, .64), (9.64, 74, .36), (10, 77, .64, 1), (10.64, 79, .36), (11, 81, .64), (11.64, 80, .36), (12, 79, .64), (12.64, 76, .9, 1)]); D_.fill(T(x + 13), T(1 / 3), 'sml', .7, 1)
# 12.5–14 · the eye in the glass: three words
for a, l, h in ((50, [49, 55, 58], [64, 67, 73]), (52, [48, 54, 57], [63, 66, 72]), (54, [47, 53, 56], [62, 65, 71])): stab(T(a), l, h, .88, .34 if a == 54 else None); D_.kick(T(a), .9, .9); D_.snare(T(a), .6, .6); bass(a, l[0] - 12, 1.8, .85)
[p('ctrem').note(T(50), n, 1.4, .5, swell=[(0, .3), (.6, .7), (1, 1)], rel=.06) for n in (50, 56)]; shine(T(52), [73, 77, 80, 85], .5); D_.crash(T(54), .7, .45, .7); D_.fill(T(55), T(1 / 3), 'sms', .5, .9)
# 14–17.5 · alert 1: on tiptoe among a thousand people, then the number
x = 56; D_.rim(T(x), .8, .8); tip(x, [(0, 41), (1, 45), (2, 44), (3, 43)], .66); [snap(x + a) for a in (1, 3)]; shine(T(x + 2.6), [74, 77, 80, 86], .5)
for i, (l, h) in enumerate((([44, 50, 56, 60], [65, 68, 74, 77]), ([45, 51, 57, 61], [66, 69, 75]), ([46, 52, 58, 62], [67, 70, 76]))): t = T(x + 4 + i); stab(t, l, h, .95 if i == 0 else .84, .2 if i == 0 else None); D_.kick(t, 1, 1); D_.snare(t, .8, .75); i == 0 and (D_.crash(t, 1, .8, 1.1), D_.gran(t, .9, .9)); bass(x + 4 + i, 32 + i, .9, .85)
t = T(x + 8); stab(t, [47, 53, 59, 63], [68, 71, 77, 80], .96, .6, fall=1.4); D_.crash(t, 1, .7, 1.0); D_.gran(t, .9, .9); D_.kick(t, 1, 1); tip(x + 9, [(0, 45), (1, 44), (2, 43), (3, 42), (4, 41), (4 + SW, 40)], .7); [snap(x + a) for a in (9, 11, 13)]; [D_.brush(T(x + j), .5, .7, .26, j) for j in range(7, 14)]
tune('clar', x + 9.64, [(0, 61, .36), (.36, 60, .6, 1), (1.36, 58, .36), (1.72, 57, .6), (2.72, 55, .36), (3.08, 53, 1.0, 1)], .60, vib=10, scoop=.4); D_.fill(T(x + 13), T(1 / 3), 'sms', .6, 1)
# 17.5–20 · alert 2, the watch · 20–22.5 · alert 3, half a step darker
alarm(70); [p('xylo').note(T(70) + .20 + 1.05 * s / 60, n, .12, .62, rel=.08) for s, n in zip(DATA['first'], (81, 84, 88, 86, 89, 92, 93, 98))]; tune('bone', 77, [(0, 50, .6, 1), (.64, 53, .36), (1, 55, .62, 1), (1.64, 56, .5, 1), (2, 53, .36), (2.64, 50, .4)], .8, scoop=1.0, **GR)
alarm(80, 1); tune('trumpet', 86, [(.3, 74, .5, 1), (1, 73, .36), (1.64, 71, .5), (2.3, 69, 1.2, 1)], .72, vib=34, scoop=1.0, fall=1.2)
# 22.5–26 · all of it
stab(T(90), [50, 53, 57], [64, 69, 73], .8, tuba=0); climb(90)
# 26–29.5 · the good signs: it swings again, the clarinet this time, a chord for every line
x = 104; stab(T(x), [50, 53, 57, 64], [69, 73, 76], .95, .20); D_.crash(T(x), .9, .6, 1.0); D_.gran(T(x), .8, .6); [(stab(T(x + a), l, h, .82, tuba=0), D_.snare(T(x + a), .7, .6), p('glock').note(T(x + a), h[-1] + 12, .7, .4, rel=.3)) for a, l, h in ((1, [48, 53, 57], [65, 69, 72]), (3, [50, 55, 58], [67, 70, 74]), (5, [52, 57, 60], [69, 72, 76]), (7, [53, 57, 62], [69, 74, 77]))]
swing(x, 14, (38, 41, 43, 46, 45, 48, 41, 45, 50, 48, 46, 45, 43, 45), 'clar', [(1.64, 81, .36), (2, 84, .64, 1), (2.64, 82, .36), (3.64, 79, .36), (4, 82, .64, 1), (4.64, 81, .36), (5.64, 77, .36), (6, 81, .64, 1), (6.64, 84, .5), (8, 86, .64, 1), (8.64, 84, .36), (9, 81, .64), (9.64, 79, .36), (10, 77, .64, 1), (10.64, 74, .36), (11, 76, .64), (11.64, 77, .9, 1), (12.64, 76, .9)], .7); D_.fill(T(x + 13), T(1 / 3), 'sml', .7, 1)
# 29.5–33 · stop-time: CASE · OPEN · the launch · the token today · no panic
x = 118
for a, (l, h), v in ((0, ([50, 53, 57, 62], [65, 69, 74]), 1.0), (2, ([53, 57, 60, 64], [69, 72, 76]), .98), (4, ([50, 55, 58, 62], [67, 70, 74]), .82), (6, ([49, 55, 58, 64], [67, 73, 76]), .82), (9, ([53, 57, 60, 65], [69, 72, 77]), .88)): stab(T(x + a), l, h, v, .16 if a in (0, 9) else None); D_.kick(T(x + a), 1, 1); D_.snare(T(x + a), .8, .7); a in (0, 2) and (D_.crash(T(x + a), .9, .6, .7), D_.gran(T(x + a), .9, .8))
[bass(x + a, n, .9, .8) for a, n in enumerate((38, 41, 43, 45, 43, 41, 40, 37, 38, 41, 43, 45, 48, 45))]; [D_.foot(T(x + a), .9, .5) for a in range(1, 14, 2)]; [D_.brush(T(x + a), .5, .7, .26, a) for a in range(14)]; shine(T(x + 6.8), [81, 85, 88], .4); D_.tri(T(x + 6.8), .26)
tune('trumpet', x + 7, [(0, 69, .3), (.34, 73, .36), (.7, 76, .64, 1), (1.34, 77, .36), (3, 76, .5, 1), (3.64, 74, .36), (4, 72, .64), (4.64, 70, .36), (5, 69, 1.4, 1)], .70, vib=34, scoop=1.2, fall=.8); D_.fill(T(x + 13), T(1 / 3), 'sml', .6, 1)
# 33–35 · the site
x = 132; stab(T(x), [50, 53, 57, 64], [69, 73, 76], .92, .20); D_.crash(T(x), .8, .5, .8); stab(T(x + 2), [48, 53, 57, 62], [69, 72, 77], .86); D_.snare(T(x + 2), .8, .7); swing(x, 8, TW, 'sax', [(2.64, 69, .36), (3, 74, .64, 1), (3.64, 77, .36), (4, 76, .64), (4.64, 74, 1.0, 1), (6, 77, .64), (6.64, 79, .36), (7, 81, .8, 1)]); D_.fill(T(x + 7), T(1 / 3), 'smf', .7, 1); D_.swell(T(x + 5.6), .45)
# 35–39 · the sign
x = 140; stab(T(x), [50, 53, 57, 64], [69, 73, 76], 1.0, T(6.4), fall=.4); D_.crash(T(x), 1, 1.0, 2.6); D_.gran(T(x), 1, .9); p('timp').note(T(x), 38, 1.2, .85, rel=.5); [(D_.ride(T(x + i), .58, .44), i % 2 and D_.ride(T(x + i + SW), .40, .30), i % 2 and D_.foot(T(x + i), .9, .5), bass(x + i, n, .94, .76)) for i, n in enumerate((38, 41, 45, 44, 43, 41, 40, 37, 38, 41, 45))]
tune('sax', x, [(1.64, 62, .36), (2, 65, .64), (2.64, 69, .36), (3, 73, .64, 1), (3.64, 76, 1.5, 1), (6, 74, .64), (6.64, 73, .36), (7, 69, .64), (7.64, 65, .36), (8, 68, .64, 1), (8.64, 69, 1.4, 1)], .78, vib=26, scoop=.8)
D_.fill(T(x + 10), T(1 / 3), 'smsl', .6, 1); stab(T(x + 10.64), [49, 55, 58, 64], [67, 70, 76], .90, tuba=0); t = T(x + 12); stab(t, [50, 53, 57, 64], [69, 73, 77], 1.0, .30, fall=2.0); D_.kick(t, 1, 1); D_.crash(t, .9, .7, .9); bass(x + 12, 38, 3.0, .9); p('piano').chord(t, [26, 38, 53, 57, 64, 69], .8, .8, 0, rel=.3); shine(t + .10, [81, 85, 88, 93], .34)
# ---- how loud each one plays while he plays, and where he stands
LV = dict(bass=-18.5, bone=-20, bonest=-21, tuba=-23, open=-22, stab=-21.5, trumpet=-20.5, bsn=-22, bsst=-24, clar=-20.5, clst=-25, sax=-20, xylo=-23.5, vibes=-24.5, glock=-29, glass=-32, harp=-25, piano=-24, cpizz=-22, pizz=-25, ctrem=-27, vtrem=-29, timp=-24, drums=-21, toms=-18.5, cym=-26, brush=-27, orch=-22.5, clap=-29)
stage.AT.update(toms=(1.0, 3.2, .8, .8), cym=(1.5, 3.3, 1.2, .7), clst=stage.AT['clar'], bsst=stage.AT['bsn'], xylo=(2.4, 2.8, 1.0, .9), timp=(-.6, 5.4, .9, 1.0), clap=(-1.4, 2.6, 1.3, 1.0))
dry, far = np.zeros((N, 2)), np.zeros((N, 2)); peaks = {}
for n, s in S.items():
    x = s.y.astype(np.float64)[:N]; b = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = b[b > max(b.max() * .12, 1e-9)]
    if not len(on): print('silent', n); continue
    x *= db(LV[n]) / np.sqrt((on ** 2).mean())
    if n in ('bone', 'open', 'trumpet', 'sax'): x = np.tanh(x * 2.2) / 2.0
    if n == 'bass': x = .6 * x + .4 * np.tanh(x * 7) / 5.2
    a, e, f = stage.place(x, n); dry += a + .62 * e; far += f; peaks[n] = round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)
mu = dry + .50 * stage.tail(far, (1.7, 1.4, .7)); mu = np.tanh(mu * 1.3) / 1.2; sf.write(f'{W}/mus.wav', mu.astype(np.float32), SR, subtype='FLOAT'); print('peaks', peaks); print('level', ' '.join(f'{20 * np.log10(np.sqrt((mu[int(i * .5 * SR):int((i + 1) * .5 * SR)] ** 2).mean()) + 1e-9):.0f}' for i in range(int(LEN * 2))))
