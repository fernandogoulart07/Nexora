"""The music of the three short films, played by the band of the kit (../mandy-kit/band.py: real recordings, all CC0; stage.py: everybody has his place in a small club). Each one is written on the grid of its film.
    NXV_WORK=… python3 band3.py 1|2|3 → $NXV_WORK/mus1.wav (48 kHz, stereo, float)
1 THE PACK       240 to the minute in cut time (two of them are one beat of the film): toms all the way, trombones that growl, G minor, a half step up with every wolf
2 THE DETECTIVE  200, fast swing, C minor: a bar for every file, the band lands on the two words
3 LOOK CLOSER    100, on tiptoe, D minor: plucked strings, bassoon, clarinet; every time the glass stops, something shines"""
import os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../mandy-kit']
from band import Part, SR, K, V, W, rnd; import band, stage, soundfile as sf
WHO = int(sys.argv[1]); LEN = {1: 15.0, 2: 16.8, 3: 15.6}[WHO]; N = int(LEN * SR); db = lambda x: 10 ** (x / 20)
DR, PC = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'; S = {}
def p(n):
    if n not in S: S[n] = Part(n, LEN + .5)
    return S[n]
r0 = np.random.default_rng(WHO); LATE = dict(bass=-.004, bsn=.010, clar=.010, sax=.016, trumpet=.012, open=.004, bone=.006, xylo=0, vibes=.006, slo=.014)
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


def pack():
    q = .25; T = lambda x: x * q; SW = .64                                          # x: quarter notes in cut time. One film beat = two
    def jungle(a, z, v=.6, up=0):                                          # DUM da-da DUM da-da
        for x in range(a, z):
            e = v * (1 + up * (x - a) / max(1, z - a))
            if x % 2 == 0: D_.floor(T(x), min(1, e * 1.25)); D_.kick(T(x), min(1, e), .8)
            else: D_.low(T(x), e * .72); D_.low(T(x + SW), e * .60); D_.foot(T(x))
            if x % 8 == 7: D_.mid(T(x + SW), e * .9)
    GR = dict(vib=34, vr=6.4, breath=.4, bright=1.5, slur=.05)
    def theme(x, k, tail=1):                                               # what the wolves are: bones, bassoon, bass and tuba on one line, with the blue fifth
        L = [(0, 43, .9, 1), (1, 43, .6), (1 + SW, 46, .36), (2, 48, .62, 1), (2 + SW, 49, 1.0, 1), (3 + SW, 48, .36), (4, 46, .62), (4 + SW, 43, 1.1, 1), (6, 41, .6), (6 + SW, 43, 1.0, 1)][:10 if tail else 8]
        tune('bone', [(T(x + a), n + k, T(d), *c) for a, n, d, *c in L], .92, scoop=1.0, **GR); tune('bsn', [(T(x + a), n + k, T(d), *c) for a, n, d, *c in L], .8, breath=0, bright=1.3)
        for a, n, d, *c in L: bass(T(x + a), n + k - 12 + (12 if n + k - 12 < 28 else 0), T(d) * .95, .85 if c else .66); p('bonest').note(T(x + a), n + k, .22, .8 if c else .5, rel=.05); c and p('tuba').note(T(x + a), n + k - 12, .3, .85)
    # 0–3 s · in the dark: the toms come nearer; a word, a word, and then the three of them
    jungle(0, 8, .34, .5); bass(T(0), 31, 1.8, .55); bass(T(4), 30, .9, .55); p('timp').note(T(0), 43, 1.6, .5, rel=.5)
    for x, n in ((0, 43), (4, 42)): p('bone').note(T(x), n, T(2.4), .45, vib=26, vr=6.4, bend=1.2, bt=.22, swell=[(0, .3), (.4, 1), (1, .2)], rel=.2)
    [p('ctrem').note(T(0), n, 1.95, .5, swell=[(0, .15), (1, 1)], rel=.08) for n in (43, 49)]; tune('trumpet', [(T(2), 73, T(.5)), (T(2.6), 74, T(1.2), 1)], .5, scoop=1.2, vib=30); D_.swell(.75, .5)
    stab(T(8), [43, 49, 53, 58], [65, 70, 74], 1.0, .30); D_.crash(T(8), 1.0, .9); D_.gran(T(8)); D_.gran(T(9.36), .7, .7); D_.fill(T(9.36), T(1 / 3), 'ssmml', .5, .85); D_.fill(T(11), T(1 / 3), 'llf', .9, 1)
    # 3–5.5 · the Boss. 5.5–8 · the Partner, a half step up. 8–10.5 · the one who never stays, another half step
    for i, (x, k) in enumerate(((12, 0), (22, 1), (32, 2))):
        m = [43 + k, 50 + k, 53 + k, 58 + k]; h = [65 + k, 70 + k, 74 + k]
        if i < 2:
            jungle(x, x + 8, .62 + .08 * i); theme(x, k); D_.crash(T(x), .9, .55, 1.0); stab(T(x + 2), m, h, .95); [stab(T(x + a), [], h, .72, tuba=0) for a in (5, 5 + SW)]
            stab(T(x + 8), [z + 1 for z in m], [z + 1 for z in h], 1.0, .16); D_.splash(T(x + 8), .9, .8, .22); D_.fill(T(x + 8.67), T(1 / 3), 'smlf', .6, 1)
            if i: [p('bone').note(T(x + 5), n + k, .55, 1, vib=60, vr=8, bend=2.5, bt=.18, fall=5, rel=.2) for n in (46, 49, 55)]; D_.gran(T(x + 5), .9, .8)
        else:                                                              # he runs: the cymbal in fours, the xylophone up the stairs
            D_.crash(T(x), .9, .5, .8); [(D_.ride(T(x + a), .7 if a % 2 else .6, .5), a % 2 and D_.ride(T(x + a + SW), .4, .34), a % 2 and D_.foot(T(x + a), .9, .5)) for a in range(8)]; [bass(T(x + a), n, T(.94), .8) for a, n in enumerate((33, 36, 38, 39, 40, 39, 38, 36, 33, 45))]
            R = [57, 60, 62, 63, 64, 63, 62, 60, 57, 60, 62, 63, 64, 67, 69, 72, 74, 75, 76]; [(p('xylo').note(T(x + .5 * a + (SW - .5 if a % 2 else 0)), n + 12, .16, .62 + .02 * a, rel=.08), p('clst').note(T(x + .5 * a + (SW - .5 if a % 2 else 0)), n, .12, .7, rel=.05)) for a, n in enumerate(R[:15])]
            stab(T(x + 2), m, h, .95); stab(T(x + 4), m, h, .8); stab(T(x + 8), [44, 50, 54, 60], [66, 69, 74], 1.0, .20); D_.gran(T(x + 8), .9, .8); [D_.kick(T(x + a), .7, .7) for a in (0, 2, 4, 6)]; D_.fill(T(x + 6), T(1 / 3), 'smlsml', .45, .8); D_.fill(T(x + 8.67), T(1 / 3), 'rsmf', .7, 1)
    # 10.5–12.5 · she. The floor drops out: a walking bass in two, a muted trumpet with all the time in the world
    x = 42; [D_.rim(T(x + a) + .02, .8, .7) for a in (0, .72, 1.44)]; [bass(T(x + a), n, T(1.9), .72) for a, n in ((0, 38), (2, 42), (4, 45), (6, 42))]; [(D_.ride(T(x + a), .5, .36), D_.foot(T(x + a + 1), .8, .4)) for a in (0, 2, 4, 6)]; [D_.ride(T(x + a + SW), .35, .26) for a in (1, 3, 5)]
    tune('trumpet', [(T(x + .9), 69, T(.9)), (T(x + 2), 72, T(.62)), (T(x + 2 + SW), 73, T(.4)), (T(x + 3), 74, T(2.4), 1), (T(x + 5.5), 72, T(.5)), (T(x + 6), 70, T(.62)), (T(x + 6 + SW), 69, T(.8))], .74, vib=30, scoop=1.0, fall=.4); p('piano').chord(T(x + 4), [42, 54, 60, 63, 70], T(1.6), .55, .008, rel=.2); [p('vibes').note(T(x + 4) + .02 * i, n, 1.2, .45, rel=.4) for i, n in enumerate((66, 70, 75, 78))]
    D_.fill(T(x + 7), T(1 / 3), 'sml', .7, 1)
    # 12.5–15 · the sign
    x = 50; stab(T(x), [43, 50, 53, 58], [64, 69, 74], 1.0, T(5.2), fall=.6); D_.crash(T(x), 1.0, 1.0, 2.3); D_.gran(T(x)); jungle(x, x + 5, .5); [bass(T(x + a), n, T(.95), .8) for a, n in enumerate((31, 34, 36, 37, 38))]
    tune('sax', [(T(x + 1), 67, T(.6)), (T(x + 1 + SW), 70, T(.36)), (T(x + 2), 72, T(.6)), (T(x + 2 + SW), 73, T(.4)), (T(x + 3), 74, T(.6)), (T(x + 3 + SW), 77, T(1.2), 1)], .8, vib=26, scoop=.8); D_.fill(T(x + 5), T(1 / 3), 'sm', .8, 1)
    stab(T(x + 5 + SW), [42, 49, 54, 58], [66, 70, 73], .95); stab(T(x + 6), [43, 50, 53, 58], [64, 69, 74], 1.0, .34, fall=2.0); D_.kick(T(x + 6), 1, 1); D_.crash(T(x + 6), .9, .8, .9); bass(T(x + 6), 31, .8, .9); p('piano').chord(T(x + 6), [31, 43, 53, 58, 64, 69], .7, .8, 0, rel=.3); [p('vibes').note(T(x + 6) + .05 + .03 * i, n, 1.0, .4, rel=.5) for i, n in enumerate((69, 74, 81))]


def detective():
    B = .3; SW = .62; T = lambda x: x * B
    def swing(a, z, L, v=.62, kick=1):                                     # ride, hat on two and four, a bass that walks; L: the notes, one for each beat
        for i, x in enumerate(range(a, z)):
            D_.ride(T(x), .62, .46); x % 2 and (D_.ride(T(x + SW), .42, .32), D_.foot(T(x), .9, .55)); kick and x % 4 == 0 and D_.kick(T(x), .55, .55)
            bass(T(x), L[i % len(L)], B * .96, v * (1.1 if i % 2 == 0 else .95))
    # 0–8 · seven / cases · one / detective · you
    C1, C2, C3 = ([48, 55, 58, 63], [67, 70, 75]), ([47, 53, 56, 62], [65, 68, 74]), ([48, 54, 58, 63], [66, 72, 75])
    for x, (l, h), d in ((0, C1, None), (1, C2, None), (3, C1, None), (4, C3, .16)): stab(T(x) + .02, l, h, .92, d); D_.kick(T(x), .9, .9); D_.snare(T(x), .8, .7)
    D_.fill(T(2), T(1 / 3), 'sms', .4, .6); D_.hat(T(5), .8, .6); D_.fill(T(5), T(1 / 3), 'msm', .5, .9); stab(T(6), [48, 55, 60, 63], [67, 72, 79], 1.0, .30, fall=1.5); D_.crash(T(6), 1, .9, 1.2); D_.gran(T(6), .9, .8); D_.fill(T(7), T(1 / 3), 'smf', .8, 1); [p('pizz').note(T(x), n, .2, .7) for x, n in ((2, 67), (2.33, 70), (2.66, 72))]
    # 8–36 · seven files, seven bars: Cm Cm F7 Cm Ab7 G7 Ddim-G7. A tune in one breath over them, clarinet and xylophone together; the band lands on the two words of each
    WK = [(36, 39, 43, 45), (46, 45, 43, 39), (41, 45, 48, 51), (48, 46, 43, 39), (44, 48, 51, 54), (43, 47, 50, 53), (50, 48, 47, 43)]; swing(8, 36, [n - (12 if n > 47 else 0) for w in WK for n in w], .74)
    HT = [([48, 55, 58, 63], [67, 70, 75]), ([48, 55, 58, 63], [67, 72, 75]), ([45, 51, 55, 62], [67, 69, 75]), ([48, 55, 58, 63], [67, 72, 74]), ([44, 54, 58, 60], [66, 70, 72]), ([43, 53, 59, 63], [65, 71, 75]), ([44, 50, 53, 59], [68, 71, 74])]
    for i, (l, h) in enumerate(HT): x = 8 + 4 * i; stab(T(x), l, h, .88, tuba=i % 2 == 0); stab(T(x + 1), [z - 1 for z in l], [z - 1 for z in h], .62, tuba=0); D_.snare(T(x), .8, .75); D_.snare(T(x + 1), .55, .5); D_.crash(T(x), .55, .30, .5)
    M = [[(1.62, 72), (2, 75), (2.62, 74), (3, 72), (3.62, 70)], [(1.62, 67), (2, 70), (2.62, 72), (3, 75), (3.62, 79)], [(1.62, 77), (2, 75), (2.62, 74), (3, 72), (3.62, 69)], [(1.62, 70), (2, 72), (2.62, 67), (3, 63), (3.62, 60)], [(1.62, 72), (2, 75), (2.62, 78), (3, 80), (3.62, 78)], [(1.62, 77), (2, 74), (2.62, 71), (3, 68), (3.62, 65)], [(1.62, 71), (2, 74), (2.62, 77), (3, 80), (3.62, 83)]]
    for i, L in enumerate(M):
        x = 8 + 4 * i; E = [(T(x + a), n, T((L[j + 1][0] if j + 1 < len(L) else 4.0) - a) * .98, 1 if j in (1, 3) else 0) for j, (a, n) in enumerate(L)]; tune('clar', E, .8, vib=14, scoop=.4, breath=.5); [p('xylo').note(t, n + 12, .14, .72, rel=.08) for t, n, *_ in E]; [p('pizz').note(t, n, .16, .7) for t, n, *_ in E[::2]]
        D_.fill(T(x + 3), T(1 / 3), ['s.s', '.ms', 'sm.', '..s', 'ssm', 'sml', 'rsm'][i], .4, .75)
    [p('horn').note(T(8 + 4 * i), n, T(3.8), .6, swell=[(0, .5), (.6, 1), (1, .8)], rel=.12) for i, n in enumerate((55, 58, 57, 55, 54, 53, 53))]; D_.swell(T(33.4), .55); [p('timp').note(T(34 + a / 3), 43, .1, .4 + .1 * a) for a in range(6)]
    # 36–40 · nobody plays; the stamp; and then the fanfare
    t = T(36.5); stab(t, [48, 55, 60, 64], [67, 72, 76, 79], 1.0, T(2.9), fall=.5); D_.crash(t, 1.0, 1.1, 2.2); D_.gran(t); D_.kick(t, 1, 1); p('timp').note(t, 36, 1.4, 1.0, rel=.6); bass(t, 36, 1.0, .95); [p('glock').note(t + .04 * i, n, 1.0, .5, rel=.5) for i, n in enumerate((79, 84, 88, 91))]
    # 40–48 · shhh: brushes, a bass, the clarinet down in its boots
    for i, x in enumerate(range(40, 48)): D_.brush(T(x), .5, .8 if x % 2 else .55, B * 1.02, i); x % 2 and D_.tap(T(x), .3, .6); bass(T(x), (36, 39, 41, 42, 43, 41, 39, 38)[i], B * .95, .62)
    tune('clar', [(T(40.62), 48, T(.36)), (T(41), 51, T(.62)), (T(41.62), 54, T(1.2), 1), (T(43), 53, T(.6)), (T(43.62), 51, T(.4))], .62, vib=12, scoop=.5); [p('pizz').note(T(x), n, .2, .75) for x, n in ((41.5, 60), (41.5, 63), (41.5, 67))]; stab(T(41.5), [48, 55, 60], [63, 67], .55, tuba=0)
    t = T(44); stab(t, [44, 51, 54, 60], [66, 70, 75], .86); D_.splash(t, .8, .6); [p('vibes').note(t + .10 + .05 * i, n, 1.0, .5, rel=.4) for i, n in enumerate((68, 72, 75, 80, 84))]; [stab(T(x), [43, 53, 59], [68, 71, 77], .7 + .1 * i, tuba=0) for i, x in enumerate((46, 46.62, 47.3))]; D_.fill(T(47), T(1 / 3), 'sml', .7, 1)
    # 48–56 · the sign
    x = 48; stab(T(x), [48, 55, 58, 63], [65, 69, 74], 1.0, T(5.0), fall=.5); D_.crash(T(x), 1, 1, 2.2); D_.gran(T(x)); swing(x, x + 5, [36, 39, 41, 42, 43], .8); tune('clar', [(T(x + .62), 67, T(.36)), (T(x + 1), 70, T(.6)), (T(x + 1.62), 72, T(.36)), (T(x + 2), 75, T(.6)), (T(x + 2.62), 79, T(.36)), (T(x + 3), 82, T(1.7), 1)], .8, vib=20, scoop=.4); [p('xylo').note(T(x + a), n + 12, .14, .7, rel=.08) for a, n in ((.62, 67), (1, 70), (1.62, 72), (2, 75), (2.62, 79))]
    D_.fill(T(x + 4.9), T(1 / 3), 'sm', .8, 1); stab(T(x + 5.62), [47, 53, 56, 62], [65, 68, 74], .95); t = T(x + 6.3); stab(t, [48, 55, 58, 63], [67, 70, 75, 79], 1.0, .26, fall=2.0); D_.kick(t, 1, 1); D_.crash(t, .9, .8, .9); bass(t, 36, .7, .9); p('piano').chord(t, [36, 48, 58, 63, 67, 74], .6, .8, 0, rel=.3)


def closer():
    B = .6; SW = .66; T = lambda x: x * B; sn = lambda x, g=1.0: p('clap').hit(T(x), V + 'Percussion/Claves1_Hit_v*_Sum.wav', .6, .32 * g, d=.10)
    def tip(x, L, v=.62):                                                  # on tiptoe: plucked low strings and bassoon, short, two to a beat
        for a, n in L: p('cpizz').note(T(x + a), n, .22, v, rel=.10); p('bsst').note(T(x + a), n, .13, v * .9, rel=.05); a == int(a) and bass(T(x + a), n - 12 if n - 12 >= 28 else n, .30, v * .85)
    def shine(t, ns, v=.55):                                               # the glass stops: vibraphone, harp and wineglasses, one on top of the other
        for i, n in enumerate(ns): p('vibes').note(t + .035 * i, n, 1.3, v, rel=.5); p('harp').note(t + .035 * i, n, 1.0, v, rel=.4, hum=.001); i % 2 == 0 and p('glass').note(t, n - 12 if n > 84 else n, .95, .5, swell=[(0, .2), (.2, 1), (1, .4)], rel=.3)
    # 0–4 · the glass goes up, one step with every step; look / closer
    tip(0, [(0, 38), (SW, 41), (1, 45), (1 + SW, 44)]); [D_.brush(T(i), .5, .7, .5, i) for i in range(4)]; [sn(x) for x in (1, 3)]; tune('clar', [(T(0), 57, T(.6)), (T(SW), 62, T(.3)), (T(1), 65, T(.45), 1)], .6, vib=10, scoop=.4)
    stab(T(1.5), [50, 53, 57], [62, 65, 69], .8, tuba=0); D_.snare(T(1.5), .7, .7); stab(T(2.5), [49, 55, 58, 64], [67, 70, 76], .95, .22); D_.kick(T(2.5), .9, .9); D_.splash(T(2.5), .8, .6, .3); tip(3, [(0, 45), (SW, 43), (SW + .34, 40)]); p('trumpet').note(T(3), 76, .42, .6, bend=2, bt=.2, vib=40, swell=[(0, .2), (.5, 1), (1, .3)])
    # 4–16 · three pages: four beats each, the glass stops on the third
    for i, (x, up) in enumerate(((4, 0), (8, 1), (12, 3))):
        k = [38, 36, 34][i]; tip(x, [[(0, 38), (SW, 41), (1, 45), (1 + SW, 47)], [(0, 36), (SW, 40), (1, 43), (1 + SW, 46)], [(0, 34), (SW, 38), (1, 41), (1 + SW, 44)]][i], .66); D_.kick(T(x), .6, .7); stab(T(x), [[50, 53, 57, 64], [48, 55, 58, 64], [46, 53, 56, 62]][i], [[69, 74], [67, 76], [68, 74]][i], .72, tuba=0); [D_.brush(T(x + j), .5, .7, .5, i + j) for j in range(4)]; [sn(x + a) for a in (1, 3)]
        tune('clar', [[(T(x + .34), 65, .19), (T(x + SW), 69, .20), (T(x + 1), 74, .36, 1), (T(x + 1 + SW), 73, .19)], [(T(x + .34), 67, .19), (T(x + SW), 70, .20), (T(x + 1), 76, .36, 1), (T(x + 1 + SW), 74, .19)], [(T(x + .34), 68, .19), (T(x + SW), 74, .20), (T(x + 1), 77, .36, 1), (T(x + 1 + SW), 76, .19)]][i], .58, vib=8, scoop=.3)
        shine(T(x + 2), [[69, 74, 76, 81, 85], [70, 76, 79, 82, 88], [73, 77, 80, 85, 89]][i], .56 + .05 * i); D_.tree(T(x + 2), .12); [p('ctrem').note(T(x + 2), n, 1.0, .42 + .08 * i, swell=[(0, .3), (.7, 1), (1, .3)], rel=.15) for n in [(46, 52), (48, 54), (49, 55)][i]]
        tune('trumpet', [(T(x + 2.5), [73, 76, 77][i], .22), (T(x + 3), [74, 77, 80][i], .50, 1)], .56 + .05 * i, vib=36, scoop=1.4, fall=.5); bass(T(x + 3), [45, 43, 45][i] - 12, .5, .6)
    D_.swell(T(14.7), .5)
    # 16–21 · nobody plays while she says it; then the band says the rest
    p('piano').chord(T(16), [38, 45, 53, 57, 64], 1.1, .5, .015, rel=.3); D_.brush(T(16), .4, .5, 1.0, 1); bass(T(16), 38, 1.0, .6); p('vibes').note(T(16) + .1, 76, 1.2, .35, rel=.5)
    for x, l, h, v in ((18.57, [50, 53, 57], [62, 65, 69], .8), (18.88, [49, 55, 58], [64, 67, 70], .86)): stab(T(x), l, h, v, tuba=0); D_.snare(T(x), .75, .75)
    t = T(19.17); stab(t, [46, 53, 56, 62], [68, 74, 77], 1.0, .55, fall=.8); D_.crash(t, .9, .8, 1.0); D_.kick(t, 1, .9); D_.gran(t, .8, .6); [p('harp').note(t + .20 + .032 * i, n, .9, .5, rel=.3, hum=.001) for i, n in enumerate((61, 64, 67, 70, 73, 76, 79, 82, 85))]; D_.fill(T(20.33), T(1 / 6), 'smsl', .6, 1)
    # 21–26 · the sign
    x = 21; stab(T(x), [38 + 12, 53, 57, 64], [69, 73, 76], .98, T(2.6), fall=.4); D_.crash(T(x), 1, 1, 2.2); D_.gran(T(x), .9, .8); p('timp').note(T(x), 38, 1.0, .8, rel=.5); tip(x, [(0, 38), (SW, 41), (1, 45), (1 + SW, 44), (2, 43), (2 + SW, 40)], .7); [(D_.ride(T(x + a), .5, .4), D_.ride(T(x + a + SW), .35, .3)) for a in range(3)]; [sn(x + a) for a in (1,)]
    tune('sax', [(T(x + SW), 62, .20), (T(x + 1), 65, .38), (T(x + 1 + SW), 69, .20), (T(x + 2), 73, .38), (T(x + 2 + SW), 76, .55, 1)], .74, vib=24, scoop=.8); D_.fill(T(x + 3), T(1 / 6), 's.m', .6, .9)
    stab(T(x + 3), [49, 55, 58, 64], [67, 70, 76], .86, tuba=0); t = T(x + 3 + SW); stab(t, [50, 53, 57, 64], [69, 73, 77], .95, .26, fall=1.6); D_.kick(t, 1, .9); D_.splash(t, .9, .8, .6); bass(t, 38, .9, .85); p('piano').chord(t, [26, 38, 53, 57, 64, 69], .7, .7, 0, rel=.3); shine(t + .10, [81, 85, 88], .34)


(pack, detective, closer)[WHO - 1]()
# ---- how loud each one plays while he plays, and where he stands
LV = dict(bass=-18.5, bone=-20, bonest=-21, tuba=-23, open=-21, stab=-21.5, trumpet=-20.5, horn=-26, bsn=-23, bsst=-24, clar=-20, clst=-24, sax=-20.5, xylo=-25, vibes=-25, glock=-29, glass=-32, harp=-25, piano=-24, cpizz=-22, pizz=-25, ctrem=-27, timp=-24, drums=-21, toms=-18.5, cym=-26, brush=-27, orch=-23, clap=-30)
stage.AT.update(toms=(1.0, 3.2, .8, .8), cym=(1.5, 3.3, 1.2, .7), clst=stage.AT['clar'], bsst=stage.AT['bsn'], xylo=(2.4, 2.8, 1.0, .9), timp=(-.6, 5.4, .9, 1.0), clap=(-1.4, 2.6, 1.3, 1.0))
dry, far = np.zeros((N, 2)), np.zeros((N, 2)); peaks = {}
for n, q in S.items():
    x = q.y.astype(np.float64)[:N]; b = np.sqrt((x[:N // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); on = b[b > max(b.max() * .12, 1e-9)]
    if not len(on): print('silent', n); continue
    x *= db(LV[n]) / np.sqrt((on ** 2).mean())
    if n in ('bone', 'open', 'trumpet', 'sax'): x = np.tanh(x * 2.2) / 2.0
    if n == 'bass': x = .6 * x + .4 * np.tanh(x * 7) / 5.2
    a, e, f = stage.place(x, n); dry += a + .62 * e; far += f; peaks[n] = round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)
mu = dry + .50 * stage.tail(far, (1.7, 1.4, .7)); mu = np.tanh(mu * 1.3) / 1.2; sf.write(f'{W}/mus{WHO}.wav', mu.astype(np.float32), SR, subtype='FLOAT'); print(WHO, 'peaks', peaks); print('level', ' '.join(f'{20 * np.log10(np.sqrt((mu[int(i * .5 * SR):int((i + 1) * .5 * SR)] ** 2).mean()) + 1e-9):.0f}' for i in range(int(LEN * 2))))
