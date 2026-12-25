"""The music of the film: the noir jazz of the first two videos of this case (../parichka-verdict-video/band.py: D minor, the band of the kit, real recordings, all CC0), faster: 150 to the minute in cut time, a quarter note is 0.2 s.
    KIT=… NXV_WORK=… python3 band.py → $NXV_WORK/mus.wav (48 kHz, stereo, float)      x below = quarters of 0.2 s: the grid of v.js
 0 the hook · 16 the fall: the xylophone plays the price itself · 40 four photographs and WE SAID IT · 56 thirty cards on a snare · 70 one coin, one sale · 86 on tiptoe, then four shots · 102 the front page · 114 not FUD, she speaks · 132 a flat line · 140 it swings · 158 one chord for each word · 176 the sign"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.environ.get('KIT', HERE + '/../mandy-kit')]
from band import Part, SR, K, V, W, rnd; import band, stage, soundfile as sf
LEN = 40.4; N = int(LEN * SR); db = lambda x: 10 ** (x / 20); DATA = json.load(open(HERE + '/data.json'))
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
D_ = Kit(); q = .2; SW = .64; OFF = [0]; T = lambda x: (x + OFF[0]) * q; L_ = lambda x: x * q
def stab(t, low, high=(), v=.95, d=None, fall=0, tuba=1):                   # a chord thrown at a word: trombones and tuba, trumpets
    for n in low:
        if d: p('bone').note(t, n, d, v, vib=22, vd=.3, fall=fall, swell=[(0, 1), (.18, .66), (1, 1.05)], rel=.10)
        p('bonest').note(t, n, .30, v, rel=.06)
    for n in high:
        if d: p('open').note(t, n, d, v * .95, vib=20, vd=.3, fall=fall, swell=[(0, 1), (.18, .62), (1, 1.1)], rel=.10)
        p('stab').note(t, n, .26, v, rel=.06)
    if tuba and low: p('tuba').note(t, min(low) - 12, .34 if not d else min(d, .7), v, rel=.08)
def bass(x, n, d, v=.6): p('bass').note(T(x) + LATE['bass'], n, L_(d), v, rel=.06)
def tune(n, x, L, v=.7, **o): p(n).line([(T(x + a), m, L_(d), *c, 0)[:4] for a, m, d, *c in L], v, late=LATE.get(n, 0), **o)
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
    jungle(x + 10, x + 14, .7); [bass(x + 10 + a, n + k, .9, .8) for a, n in enumerate((35, 36, 37, 38))]; D_.fill(T(x + 13), L_(1 / 3), 'rsm', .7, 1)
def alarm(x, k=0):                                                         # ten quarters: two words, a watch that ticks, the number
    stab(T(x), [n + k for n in (50, 53, 57, 62)], [n + k for n in (65, 69, 74)], .92); D_.crash(T(x), .8, .5, .8); D_.kick(T(x), .9, .9); D_.snare(T(x), .8, .7); stab(T(x + 2), [n + k for n in (51, 54, 58, 63)], [n + k for n in (66, 70, 75)], .90); D_.snare(T(x + 2), .8, .7); [snap(x + a, .42) for a in range(5)]; [bass(x + a, n + k, .9, .72) for a, n in enumerate((38, 38, 39, 39, 40, 38, 41, 43, 44, 45))]
    t = T(x + 5); stab(t, [n + k for n in (44, 50, 56, 60)], [n + k for n in (65, 68, 74, 77)], .98, .5, fall=2.5); D_.crash(t, 1, .8, 1.0); D_.gran(t, .9, .9); D_.kick(t, 1, 1); jungle(x + 6, x + 10, .52); D_.fill(T(x + 9), L_(1 / 3), 'smf', .6, 1)
TW = (38, 41, 45, 47, 48, 45, 43, 41, 43, 46, 45, 49, 50, 45)
sm = lambda t, a, b: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, (t - a) / (b - a))))
Dm, Bb7, A7, F6, Gm, Eb7 = ([50, 53, 57, 62], [65, 69, 74]), ([46, 53, 56, 62], [68, 74, 77]), ([45, 55, 58, 61], [67, 73, 76]), ([48, 53, 57, 60], [69, 72, 77]), ([50, 55, 58, 62], [67, 70, 74]), ([51, 55, 58, 61], [67, 73, 77])
LOW = ([44, 50, 56, 60], [65, 68, 74, 77])                                  # the chord of the bad news
def hit(x, c, v=.95, d=None, fall=0, big=0): t = T(x); stab(t, *c, v, d, fall=fall); D_.kick(t, 1, 1); D_.snare(t, .85, .75); big and (D_.crash(t, 1, .55 + .25 * big, .8 + .5 * big), D_.gran(t, 1, .55 * big + .3)); bass(x, c[0][0] - 12, .95, .9)
def drive(a, z, WK, v=.62):                                                # what keeps running under the pictures: toms, a foot, a bass that walks at that speed
    jungle(a, z, v); [bass(x, WK[(x - a) % len(WK)], .92, .74) for x in range(a, z)]; [D_.ride(T(x + .5), .5, .30) for x in range(a, z)]
MW = (38, 41, 44, 45, 38, 40, 41, 43)
# 0–16 · the hook: the name, one day later, down, not dead
hit(.06, LOW, 1.0, .5, fall=2.0, big=2); D_.gong(.02, .36); p('timp').note(.012, 38, 1.2, 1.0, rel=.5); drive(1, 16, MW, .52); hit(2, Dm, .80); hit(4, LOW, 1.0, .7, fall=5.0, big=2); hit(8, ([48, 53, 57, 62], [69, 72, 77, 81]), .98, .5, big=2); shine(T(8), [77, 81, 84, 89], .5)
tune('trumpet', 9, [(.64, 74, .36), (1, 77, .64, 1), (1.64, 76, .36), (2, 74, .64), (3, 72, .64, 1), (3.64, 69, .36), (4, 71, .36), (4.64, 72, .36), (5, 74, .9, 1)], .72, vib=30, scoop=1.0, fall=.8); D_.fill(T(15), L_(1 / 3), 'sms', .6, 1); D_.swell(T(13.6), .6)
# 16–40 · the fall: every eighth of a second the price is a note
hit(16, LOW, .95, big=1); PX = [p for p in DATA['px'] if p[0] >= 0]; PX = PX[max(range(len(PX)), key=lambda i: PX[i][1]):]; seg = [0]
for a, b in zip(PX, PX[1:]): seg.append(seg[-1] + math.hypot((b[0] - a[0]) * 328, (b[1] - a[1]) * 1.705))
pr = lambda k: float(np.interp(k * seg[-1], seg, [p[1] for p in PX])); SC = [n for n in range(50, 104) if n % 12 in (2, 4, 5, 7, 8, 9, 11, 0)]
for i in range(27):
    u = .45 + .1 * i; n = 58 + 42 * math.log(max(20, pr(sm(u, .45, 3.05))) / 20) / math.log(484 / 20); n = min(SC, key=lambda m: abs(m - n)); t = T(16) + u; p('xylo').note(t, n, .09, .66 + .010 * i, rel=.05, hum=.001); p('pizz').note(t, n - 12, .10, .58, rel=.05, hum=.001); i % 2 == 0 and p('clst').note(t, max(52, n - 12), .10, .6, rel=.05); D_.low(t, .34 + .018 * i, .8); i % 2 == 0 and D_.floor(t, .45 + .02 * i, .9)
[p('vtrem').note(T(18), n, 2.7, .6, swell=[(0, .2), (.8, .8), (1, 1)], rel=.04) for n in (68, 69, 74)]; [p('ctrem').note(T(18), n, 2.7, .55, swell=[(0, .2), (1, 1)], rel=.04) for n in (50, 56)]; [bass(18 + a, n, .9, .8) for a, n in enumerate((50, 49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38))]; tune('bone', 22, [(0, 62, 1.0, 1), (1.2, 61, 1.0), (2.4, 60, 1.0), (3.6, 58, 1.0), (4.8, 57, 1.0), (6.0, 56, 1.0), (7.2, 53, 1.0)], .75, scoop=0, fall=1.0); D_.swell(T(29.4), .7)
hit(32, LOW, 1.0, 1.1, fall=6.0, big=3); D_.gong(T(32), .5); p('timp').note(T(32), 38, 1.4, 1.0, rel=.5); hit(34, Dm, .85); drive(35, 40, (38, 37, 36, 35, 33), .66); D_.fill(T(38), L_(1 / 3), 'smfsmf', .55, 1)
# 40–56 · four photographs on the table, and three words
for x, c in ((40, Dm), (42, Eb7), (44, Gm), (46, A7)): hit(x, c, .92, big=x == 40); D_.rim(T(x + 1), .7, .7); D_.low(T(x + 1), .55); D_.low(T(x + 1.5), .5)
hit(48, LOW, 1.0, .9, fall=2.0, big=3); D_.gong(T(48), .3); tip(50, [(0, 41), (1, 45), (2, 44), (3, 43), (4, 41), (5, 45), (6, 48), (7, 47), (8, 46)], .72); [snap(50.5 + a, .42) for a in range(9)]; tune('clar', 50, [(.5, 73, .5), (1, 74, .5), (1.5, 77, .5), (2, 80, 1.0, 1), (3, 77, .5), (3.5, 74, .5), (4, 73, .8, 1), (5, 76, .5), (5.5, 79, .5), (6, 82, 1.0, 1), (7, 79, .5), (7.5, 76, .5), (8, 73, .8, 1)], .66, scoop=.5); D_.fill(T(59), L_(1 / 3), 'sms', .6, 1)
OFF[0] = 4                                                                  # the words stay four quarters longer: from here on the numbers are four behind the grid
# 56–70 · thirty cards turn on a roll of the snare
hit(56, Dm, .95, big=1); hit(58, Eb7, .86)
for i in range(30): t = T(58) + .04 * i + .06; p('drums').hit(t, DR + 'snare_main/snare_hit_vl*_top.wav', .30 + .022 * i, .62, d=.08); i % 3 == 0 and p('xylo').note(t, 98 - i, .07, .55 + .01 * i, rel=.04)
[bass(59 + a, n, .9, .8) for a, n in enumerate((50, 48, 46, 44, 41))]; [D_.floor(T(58 + a / 2), .5 + .03 * a) for a in range(12)]; [p('ctrem').note(T(58), n, 1.18, .6, swell=[(0, .2), (1, 1)], rel=.04) for n in (50, 56, 62)]
hit(64, LOW, 1.0, .6, fall=4.0, big=2); drive(65, 70, (38, 41, 43, 44, 45), .66); tune('trumpet', 65, [(0, 74, .5), (.5, 77, .5), (1, 80, .9, 1), (2, 77, .5), (2.5, 74, .5), (3, 73, 1.2, 1)], .74, vib=34, scoop=1.0); D_.fill(T(69), L_(1 / 3), 'smf', .7, 1)
# 70–86 · one holder: it holds its breath, it breaks
hit(70, Dm, .95, big=1); hit(72, Bb7, .90); [snap(73 + a * .5, .40 + .02 * a) for a in range(10)]; [p('vtrem').note(T(73), n, .98, .6, swell=[(0, .1), (.6, .4), (1, 1)], rel=.03) for n in (68, 69, 75)]; [D_.kick(T(73 + a), .55 + .08 * a) for a in range(5)]; [bass(73 + a, n, .5, .7) for a, n in enumerate((44, 45, 46, 47, 48))]; D_.swell(T(74.6), .8)
hit(78, LOW, 1.0, .35, big=3); D_.splash(T(78), 1, 1.0, .5); D_.gong(T(78), .4); [p('xylo').note(T(78) + .05 * i, n, .07, .62, rel=.05) for i, n in enumerate((98, 95, 93, 92, 89, 86, 83, 80))]; hit(80, A7, .95, .4, fall=3.0, big=1); drive(81, 86, (45, 43, 41, 40, 38), .66); tune('bone', 81, [(0, 50, .6, 1), (.64, 53, .36), (1, 55, .62, 1), (1.64, 56, .7, 1), (2.64, 53, .36), (3, 50, 1.2, 1)], .82, scoop=1.0, **GR); D_.fill(T(85), L_(1 / 3), 'sms', .6, 1)
# 86–102 · on tiptoe past two hundred cards, then four shots
D_.rim(T(86), .9, .9); tip(86, [(0, 41), (.5, 45), (1, 44), (1.5, 43), (2, 41), (2.5, 45), (3, 48), (3.5, 47), (4, 46), (4.5, 45), (5, 44), (5.5, 43)], .70); [snap(86.5 + a, .4) for a in range(6)]; [p('xylo').note(T(88) + .05 * i, 74 + (i * 5) % 17, .06, .42, rel=.04) for i in range(16)]; hit(86, Dm, .82)
hit(92, Eb7, .86); [D_.foot(T(92.5 + a / 2), .9, .6) for a in range(3)]
for i, c in enumerate((([44, 50, 56], [65, 68, 74]), ([45, 51, 57], [66, 69, 75]), ([46, 52, 58], [67, 70, 76]), ([47, 53, 59], [68, 71, 77]))): hit(94 + i, c, .94); D_.rim(T(94 + i), 1, 1.0); D_.gran(T(94 + i), .8, .5)
hit(98, F6, .98, .20, big=2); hit(99, Dm, .95, .5, fall=2.0, big=1); D_.fill(T(100), L_(1 / 3), 'rsmsmf', .6, 1)
# 102–114 · the front page: the whole band
hit(102, Dm, 1.0, big=2); hit(104, Gm, .88); hit(106, LOW, 1.0, .5, fall=1.5, big=2); hit(108, A7, .95, .5, fall=2.0, big=1); drive(102, 114, (38, 41, 45, 43, 44, 41, 38, 37, 45, 43, 41, 40), .60); tune('sax', 109, [(0, 81, .5, 1), (.5, 80, .5), (1, 77, .5), (1.5, 74, .5), (2, 73, .5, 1), (2.5, 76, .5), (3, 74, 1.4, 1)], .8, vib=24, scoop=.8); D_.fill(T(113), L_(1 / 3), 'smf', .7, 1)
# 114–132 · not FUD: the brushes let her speak, two chords on the gold paper
hit(114, Dm, .92, big=1); hit(116, F6, .92, big=1); [bass(114 + a, n, .92, .66) for a, n in enumerate((38, 41, 45, 48, 46, 45, 43, 41, 43, 46, 45, 49, 50, 48, 45, 43, 41, 40))]; [D_.brush(T(114 + a), .5, .75, .22, a) for a in range(18)]; [D_.foot(T(115 + a), .9, .5) for a in range(0, 17, 2)]; hit(122, F6, .92, .3, big=1); hit(124, ([48, 53, 57, 62], [69, 72, 77, 81]), .98, .5, big=2); shine(T(124), [81, 84, 88, 93], .45)
tune('trumpet', 126, [(0, 77, .36), (.36, 79, .3), (.66, 81, .9, 1), (1.64, 79, .36), (2, 77, .64), (2.64, 74, .36), (3, 72, .64, 1), (3.64, 74, 1.4, 1)], .74, vib=32, scoop=1.0); D_.fill(T(131), L_(1 / 3), 'ssm', .5, .8)
# 132–140 · a flat line: one high note, nothing else; then the heart
[p('glass').note(T(132), n, .76, .6, swell=[(0, 1), (1, .9)], rel=.03) for n in (81, 93)]; p('vtrem').note(T(132), 81, .76, .30, swell=[(0, .6), (1, 1)], rel=.03); [D_.gran(T(x), .7, .55) or D_.floor(T(x), .7) for x in (134.2, 135.1)]
hit(136, ([48, 53, 57, 62], [69, 72, 77, 81]), 1.0, .5, big=3); shine(T(136), [77, 81, 84, 89], .5); jungle(137, 139, .6); D_.fill(T(139), L_(1 / 6), 'ssmmff', .6, 1)
# 140–158 · still standing: it swings, a chord and a bell for every line
stab(T(140), [50, 53, 57, 64], [69, 73, 76], .95, .20); D_.crash(T(140), .9, .7, 1.0); D_.gran(T(140), .8, .6); [(stab(T(140 + a), l, h, .86, tuba=0), D_.snare(T(140 + a), .8, .7), p('glock').note(T(140 + a), h[-1] + 12, .6, .45, rel=.3)) for a, l, h in ((2, [48, 53, 57], [65, 69, 72]), (4, [50, 55, 58], [67, 70, 74]), (6, [52, 57, 60], [69, 72, 76]), (8, [53, 57, 62], [69, 74, 77]))]
swing(140, 18, TW + (38, 41, 43, 45), 'sax', [(2.64, 81, .36), (3, 84, .64, 1), (4.64, 82, .36), (5, 81, .64), (6.64, 79, .36), (7, 77, .64, 1), (8.64, 81, .36), (9, 84, .64, 1), (9.64, 86, .36), (10, 84, .64), (10.64, 81, .36), (11, 77, .64, 1), (11.64, 79, .36), (12, 81, 1.2, 1), (13.64, 77, .36), (14, 76, .64), (14.64, 74, .36), (15, 73, .64, 1), (15.64, 76, .9)], .8); jungle(150, 158, .42); D_.fill(T(157), L_(1 / 3), 'sml', .7, 1)
# 158–176 · CASE · OPEN · the launch · the token · we keep watching
hit(158, Dm, 1.0, big=2); hit(160, F6, 1.0, .4, big=2); [(stab(T(158 + a), *c, .82, .14), D_.snare(T(158 + a), .7, .6)) for a, c in ((4.5, Gm), (7, F6), (10, ([53, 57, 60, 65], [69, 72, 77])))]; [bass(158 + a, n, .9, .8) for a, n in enumerate((38, 41, 43, 45, 43, 41, 40, 37, 38, 41, 43, 45, 48, 45, 43, 41, 40, 37))]; [D_.foot(T(158 + a), .9, .5) for a in range(1, 18, 2)]; [D_.brush(T(158 + a), .5, .75, .22, a) for a in range(18)]; shine(T(163.2), [81, 85, 88], .45); D_.tri(T(163.2), .30)
tune('trumpet', 169, [(0, 69, .3), (.34, 73, .36), (.7, 76, .64, 1), (1.34, 77, .36), (2, 76, .5, 1), (2.64, 74, .36), (3, 72, .64), (3.64, 70, .36), (4, 69, 1.6, 1)], .72, vib=34, scoop=1.2, fall=.8); D_.fill(T(175), L_(1 / 3), 'sml', .6, 1); D_.swell(T(173.6), .5)
# 176–198 · the sign
x = 176; stab(T(x), [50, 53, 57, 64], [69, 73, 76], 1.0, L_(7), fall=.4); D_.crash(T(x), 1, 1.0, 2.6); D_.gran(T(x), 1, .9); p('timp').note(T(x), 38, 1.2, .85, rel=.5); [(D_.ride(T(x + i), .58, .44), i % 2 and D_.ride(T(x + i + SW), .40, .30), i % 2 and D_.foot(T(x + i), .9, .5), bass(x + i, n, .94, .76)) for i, n in enumerate((38, 41, 45, 44, 43, 41, 40, 37, 38, 41, 45, 44, 43, 41, 40))]
tune('sax', x, [(1.64, 62, .36), (2, 65, .64), (2.64, 69, .36), (3, 73, .64, 1), (3.64, 76, 1.5, 1), (6, 74, .64), (6.64, 73, .36), (7, 69, .64), (7.64, 65, .36), (8, 68, .64, 1), (8.64, 69, 1.4, 1), (10.64, 74, .36), (11, 77, .64, 1), (11.64, 76, .36), (12, 74, .64), (12.64, 73, .36), (13, 69, 1.4, 1)], .78, vib=26, scoop=.8)
D_.fill(T(x + 14), L_(1 / 3), 'smsl', .6, 1); stab(T(x + 14.64), [49, 55, 58, 64], [67, 70, 76], .90, tuba=0); t = T(x + 16); stab(t, [50, 53, 57, 64], [69, 73, 77], 1.0, .30, fall=2.0); D_.kick(t, 1, 1); D_.crash(t, .9, .7, .9); bass(x + 16, 38, 3.0, .9); p('piano').chord(t, [26, 38, 53, 57, 64, 69], .8, .8, 0, rel=.3); shine(t + .10, [81, 85, 88, 93], .34)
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
