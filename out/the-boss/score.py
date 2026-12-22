"""The music of THE BOSS, original, C minor, 120 to the minute, written on the picture: every cut, photo, thread, stamp and dying match has its note.
The boss has a motif in the low brass (C G Ab B C); Mandy has a tune for the harmon mute (G C Eb B | C D Ab G). Real recordings, played by band.py.
    NXV_WORK=… python3 score.py            stems in NXV_WORK/stems/*.wav; the instants come from the picture (times(), the same sums as film.js)"""
import json, os, random, sys
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, IX, rnd
DUR = 62.0; os.makedirs(W + '/stems', exist_ok=True); CASE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'case.json'))); R = CASE['rows']; N = len(R)
def times():
    x0 = next(i for i, r in enumerate(R) if r['s'] == 'RAVO'); at = [0] * N; at[x0] = 22.0; n = 0
    for k in range(N):
        i = (k * 17 + 9) % N
        if i == x0: continue
        at[i] = 22.5 + n * .125 if n < 8 else 23.5 + (n - 8) * .0625; n += 1
    return sorted(at), [26.12 + k * .035 + .42 for k in range(N)], [34.02 + i / N * .62 for i in range(N)], sorted((34.75 + r['ss'] * .1, i) for i, r in enumerate(R))
AT, TH, ON, OFF = times()
P = lambda n, **o: Part(n, DUR, **o)
bass, piano, vib, bow, tpt, opn, sax = P('bass', width=.5), P('piano', pan=-.18, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('trumpet', pan=.10), P('open', pan=.22), P('sax', pan=-.22)
bones, tuba, stab = P('bone', pan=-.12), P('tuba', pan=-.05), P('stab', pan=.25); ct, vt, cel, vln, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('cello', pan=-.2), P('violin', pan=.3), P('viola', pan=.05), P('pizz', pan=.35), P('cpizz', pan=-.35)
dr, br, orc = P('drums', width=1), P('brush', width=1), P('orch', width=1); B = .5
sw = lambda b: int(b) + (.655 if abs(b % 1 - .5) < .01 else b % 1)              # swung eighths, in beats
D = K + 'karoryfer.swirly-drums/Samples/'; Q = V + 'Percussion/'
ride = lambda t, v: dr.hit(t, D + 'ride/ride_vl*.wav', v, .62); foot = lambda t, v=.5: dr.hit(t, D + 'hat_foot/hh_foot_vl*.wav', v, .5); snare = lambda t, v, g=.9: dr.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, g); kick = lambda t, v: dr.hit(t, D + 'kick_buzz/buzz_kick_with*_vl*.wav', v, .9); crash = lambda t, v, d=None: dr.hit(t, D + 'crash/crash_vl*.wav', v, .85, d=d, rel=.15); tom = lambda t, v, r=1: dr.hit(t, D + 'tom_floor/tom_floor_vl*.wav', v, .9, rate=r)
drum = lambda t, v: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0); timp = lambda t, n, v, d=1.6: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.4); gong = lambda t, w, g=.8, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.2); tri = lambda t, g=.5: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g); swell = lambda t, w, g=.7, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.05, rel=.12)
def brushes(b, n=4, v=.5, lead=True):                                          # four in the bar: the left hand stirs, the right hand sweeps two and four
    for q in range(n):
        t = (b + q) * B; stir(t, .46, .20 + .10 * v if q % 2 == 0 else .30 + .12 * v, b + q); q % 2 and br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .10 + .22 * v, .55, cut=6500); q % 2 and foot(t, .22 + .3 * v)
        if lead and q % 2: br.hit(t + .327, D + 'snare_main/snare_hit_vl*_top.wav', .05 + .10 * v, .42, cut=6000)
def swing(b, n=4, v=.6):
    for q in range(n):
        t = (b + q) * B; ride(t, v * (1 if q % 2 else .8)); q % 2 and ride(t + .327, v * .6); q % 2 and foot(t, .5); kick(t, .10 + .12 * v); q % 2 and rnd.random() < .5 and snare(t + .327, .12 + .1 * v, .5)
def walk(b, ns, v=.62, d=.92):
    for i, n in enumerate(ns):
        bass.note((b + i) * B - .006, n, d * B, v + (.05 if i % 2 == 0 else 0), rel=.07)
        if rnd.random() < .28: bass.note((b + i) * B + .327, n if rnd.random() < .7 else n + 12, .09, v * .42, rel=.05)
SW = [(0, .72), (.18, .95), (.6, 1), (1, .62)]
def tune(p, b, L, v=.6, bend=.8, vib=26, g=None, **o):                         # (beat, note, beats): leans into the note, swells, the vibrato comes late
    for i, (k, n, l) in enumerate(L):
        d = l * B * .96; p.note((b + sw(k)) * B + .010, n, d, v * (1.06 if l > 1.2 else .96), bend=bend * (1 if i == 0 or l > 1 else .35), bt=.10, vib=vib if d > .4 else 0, swell=SW if d > .5 else None, at=.012, rel=.09, **o)
BOSS = [36, 31, 32, 35, 36]; Cm9, CmM, Fm6, Dm, G7, Cm6 = [51, 55, 58, 62], [51, 55, 59, 62], [53, 56, 60, 62], [53, 56, 60, 62], [53, 59, 63, 68], [51, 55, 57, 62]
def low(t, n, d, v, tb=1): bones.note(t, n + 12, d, v, at=.01, rel=.12, bend=.25); bones.note(t, n + 19 if n < 34 else n + 12, d, v * .8, at=.01, rel=.12); tuba.note(t, n, min(d, .5), v) if tb and n >= 31 else None
def horns(t, ns, d, v, fall=0):                                               # the section: three open trumpets over two trombones
    for i, n in enumerate(ns): (opn if n > 58 else bones).note(t, n, d, v * rnd.uniform(.92, 1.05), at=.008, rel=.07, bend=.3, bt=.05, fall=fall)

# ===== 0-4 · a match, a voice, a dark piano. It stops when she blows the match out.
piano.chord(0, [24, 36, 43], 3.42, .42, .02); piano.chord(.52, [51, 58, 62], 2.9, .26, .03); stir(.55, 2.9, .30, 1); bass.note(0, 24, 1.8, .50); ct.chord(0, [36, 43], 3.40, .30, at=1.2, rel=.10)
for t, n, v in ((1.50, 67, .22), (2.0, 63, .20), (2.5, 72, .34), (2.827, 71, .30), (3.0, 68, .32), (3.327, 67, .26)): piano.note(t, n, 3.46 - t, v, rel=.12)
bass.note(2.5, 32, .42, .48); bass.note(3.0, 31, .44, .52)
# ===== 4-8 · THE BOSS: everybody, and his motif at the bottom
def tutti(t, ns, d, v): horns(t, ns, d, v); piano.chord(t, [24, 36, 43, 48, 51, 55, 60], d * 1.3, min(1, v), .003); kick(t, 1); drum(t, v)
tutti(4.0, [51, 55, 62, 63, 67, 74], .95, 1.0); crash(4.0, 1); gong(4.0, 'mf', .5, 3.5); timp(4.0, 36, 1, 2); swell(3.62, 'Short', .35, .38, .30)
for k, (b, n, l) in enumerate(((8, 36, 1.6), (9.655, 31, .8), (10.655, 32, .8), (11.655, 35, 1.2), (13, 36, 2.4))): low(b * B, n, l * B, .82); bass.note(b * B, n, l * B, .82); piano.note(b * B, n, l * B, .6); timp(b * B, n if n < 40 else n - 12, .55, .6)
walk(15, [35], .8); swing(8, 8, .62)
tune(tpt, 8, [(1, 67, .9), (2, 72, .6), (2.5, 75, 1.6), (4, 71, 1.4)], .95, 1.2, 30); tune(opn, 8, [(1, 67, .9), (2, 72, .6), (2.5, 75, 1.6), (4, 71, 1.4)], .42, 1.0, 20)
tune(tpt, 12, [(1.5, 72, .5), (2, 74, .5), (2.5, 68, .8)], .85, .6)
horns(6.5, [53, 56, 60, 65, 68], .20, .72); snare(6.5, .7); horns(7.655 - .0, [53, 59, 63, 68, 71], .26, .95, 1.5); snare(7.655, .95); kick(7.655, 1); piano.chord(7.655, [31, 43, 53, 59, 63], .26, .8)
for q in range(3): snare(7.0 + q / 6, .35 + .12 * q)
# ===== 8-12 · the wet window: bass, brushes, a bowed vibraphone, and room for the voice
walk(16, [36, 39, 43, 41], .58); walk(20, [32, 36, 38, 31], .58); brushes(16, 4, .35); brushes(20, 4, .42)
piano.chord(8.0, Cm9, .9, .30, .012); piano.chord(9.327, Cm9, .2, .24); piano.chord(10.0, Fm6, .9, .30, .012); piano.chord(11.327, G7, .5, .32)
bow.note(8.0, 74, 2.1, .4, at=.5, rel=.6); bow.note(9.9, 72, 1.9, .4, at=.5, rel=.5); vib.note(8.02, 79, 1.6, .28); vib.note(8.14, 82, 1.5, .24); vib.note(9.327, 86, 1.2, .26); vib.note(11.5, 80, .4, .3); vib.note(11.827, 83, .4, .34)
# ===== 12-20 · the trick in four moves, on tiptoe
FIG = [(0, 48, 1), (.5, 55, .6), (1, 51, .8), (1.5, 55, .6), (2, 56, .95), (2.5, 55, .6), (3, 51, .8), (3.5, 59, .7)]
for s, up in enumerate((0, 1, 3, 4)):
    b = 24 + s * 4; t0 = b * B
    for k, n, a in FIG:
        if s == 3 and k >= 1: break
        cpz.note((b + sw(k)) * B, n + up - 12, .22, .55 * a + .05 * s); pz.note((b + sw(k)) * B, n + up + 12, .2, .42 * a + .06 * s)
    if s < 3: bass.note(t0, 36 + up, .8, .66); bass.note(t0 + 1.0, 32 + up, .42, .60); bass.note(t0 + 1.5, 31 + up, .4, .64); foot(t0 + .5, .4); foot(t0 + 1.5, .4); stir(t0, .9, .26, s); stir(t0 + 1, .9, .28, s + 1)
    horns(t0, [n + up for n in (51, 59, 62, 67)], .13, .62 + .08 * s); kick(t0, .7); piano.chord(t0, [24 + up, 36 + up], 1.2, .55)
drum(12.95, .5); timp(12.95, 36, .5, .5)                                      # the envelope stops
for i in range(14): vib.note(14.36 + i * .115, [75, 80, 82, 87][i % 4] + 1, .7, .26 * (1 - i / 22), hum=.002)   # the coin, turning
tri(14.02, .30); kick(14.30, .4); tri(14.30, .18)
bones.note(16.32, 55, 1.36, .62, at=.05, rel=.12, fall=0, bend=-0.0, swell=[(0, .5), (.7, 1), (1, .7)]); [None]
def gliss(p, t, a, b, d, v, k=None):                                          # one slide from a to b
    e = p.pick(k or p.n, (a + b) // 2, v); from band import raw; x, sr = raw(e[0]); n = int(d * SR); T = np.arange(n) / n; c = a + (b - a) * (T ** 1.7) - e[1] + .12 * np.sin(2 * np.pi * 5.6 * np.arange(n) / SR) * T; q = .15 * sr + np.concatenate([[0], np.cumsum(2 ** (c[:-1] / 12))]) * sr / SR; i = np.minimum(q.astype(int), len(x) - 2); f = (q - i)[:, None]; g = np.minimum(1, T * 14) * np.clip((1 - T) * 9, 0, 1) * (.7 + .5 * T); p.add(t, (x[i] * (1 - f) + x[i + 1] * f) * (g * .10 / e[3] * v)[:, None])
bones.y[int(16.30 * SR):int(17.95 * SR)] = 0; horns(16.0, [54, 62], .0001, .01); gliss(bones, 16.30, 58, 41, 1.46, .95); gliss(sax, 16.30, 70, 53, 1.46, .35); ct.chord(16.3, [39, 45], 1.5, .4, at=.2, rel=.15)
for q in range(6): tom(17.25 + q * .125, .16 + .07 * q, 1.15)
piano.chord(18.0, [28, 40], .45, .7)
tutti(18.5, [53, 59, 63, 68, 71], .16, 1.0); snare(18.5, 1, 1.1); timp(18.5, 35, 1, .8); drum(18.5, 1); ct.chord(18.62, [35, 41], 1.4, .26, at=.5, rel=.1)
for t, v in ((19.0, .3), (19.5, .34)): cpz.note(t, 43, .15, v); pz.note(t, 67, .12, v)
pz.note(19.827, 71, .12, .4); cpz.note(19.827, 47, .12, .4)
# ===== 20-22 · her eyes follow the thread: the saxophone goes with them
tune(sax, 40, [(0, 60, .4), (.5, 63, .5), (1, 67, .5), (1.5, 72, 1.3), (3, 71, .5), (3.5, 68, .5)], .72, 1.4, 34); walk(40, [36, 34, 32, 31], .66); brushes(40, 4, .5); piano.chord(20.0, Cm6, .8, .34, .02); piano.chord(21.0, Fm6, .4, .32); piano.chord(21.5, G7, .3, .36)
[snare(21.5 + k / 6, .3 + .15 * k) for k in range(3)]
# ===== 22-30 · the board: a photo on every hit
tutti(22.0, [51, 57, 62, 63, 67, 74], .30, .98); crash(22.0, .8)
for k, t in enumerate(AT[1:]):
    if t < 23.45: snare(t, .45 + .03 * k, .8); pz.note(t, [60, 63, 67, 72, 63, 67, 72, 75][k], .1, .6 + .03 * k, hum=.001); cpz.note(t, [36, 39, 43, 48][k % 4], .1, .6, hum=.001); k % 2 == 0 and stab.note(t, [60, 63, 67, 72][k // 2], .1, .55 + .05 * k)
    else: j = k - 8; snare(t, .26 + .30 * (j % 4 == 0) + .012 * j, .62); vib.note(t, 60 + [0, 3, 7, 11, 12, 15, 19, 23][j % 8] + (12 if (j // 8) % 2 else 0), .35, .30 + .010 * j, hum=.001); j % 2 == 0 and pz.note(t, 72 + [0, 3, 7, 11][(j // 2) % 4], .08, .5, hum=.001)
swing(44, 12, .74); walk(44, [36, 39, 43, 45], .80); walk(48, [46, 43, 41, 38], .80); walk(52, [36, 38, 39, 42], .84)
for t, ns, v, d in ((23.5, [51, 58, 62, 67, 74], .92, .26), (23.827, [51, 58, 62, 67, 74], .62, .12), (24.75, [53, 60, 63, 68, 75], .96, .26), (25.077, [53, 60, 63, 68, 75], .64, .12), (25.5, [53, 59, 63, 68, 71], .8, .14)): horns(t, ns, d, v, .6 if d > .2 else 0); piano.chord(t, [n for n in ns if n < 66], d, v * .7); kick(t, .9)
tutti(26.0, [51, 55, 59, 62, 66], .5, 1.0); crash(26.0, .9); gong(26.0, 'p', .5, 2); low(26.0, 36, .6, .95); low(26.5, 31, .32, .8); low(27.0, 32, .32, .84); low(27.5, 35, .36, .92)   # the card of the boss, and his motif
for q, n in enumerate((36, 31, 32, 35)): bass.note(26 + q * .5, n, .42, .85); timp(26 + q * .5, n if n < 40 else n - 12, .5 + .1 * q, .5)
for q in range(4): c = [n + q for n in (55, 61, 67)]; vt.chord(26 + q * .5, [n + 12 for n in c], .5, .45 + .15 * q, at=.03, rel=.05); ct.chord(26 + q * .5, [36 + q, 43 + q], .5, .5 + .12 * q, at=.03, rel=.05)
for k, t in enumerate(TH): k % 2 == 0 and pz.note(t, 60 + (k // 2) + (k // 2 % 3), .07, .28 + .010 * k, hum=.001)
swell(26.45, 'Median', .60, 1.42, .2)
tutti(28.0, [51, 57, 62, 63, 67, 74, 79], .7, 1.0); low(28.0, 36, 1.5, 1.0); crash(28.0, 1); gong(28.0, 'f', .55, 5); timp(28.0, 36, 1, 2.2); snare(28.0, 1); bass.note(28.0, 24, 1.6, .95)
tune(tpt, 56, [(2.5, 67, .5), (3, 72, .5), (3.5, 75, 2.0)], .42, .8); ct.chord(28.9, [36, 43], 1.2, .3, at=.4, rel=.3); bass.note(29.5, 35, .4, .6)
# ===== 30-34 · behind the threads: only the bass, a bowed vibraphone, a few keys
walk(60, [36, 43, 39, 36], .54); walk(64, [32, 31, 35, 36], .54); brushes(60, 8, .30, False); piano.chord(30.0, Cm6, 1.4, .28, .02); piano.chord(32.0, Dm, .9, .27, .02); piano.chord(33.0, G7, .5, .30, .02)
bow.note(30.1, 75, 1.9, .4, at=.6, rel=.5); bow.note(32.0, 77, 1.6, .4, at=.5, rel=.4); tune(tpt, 60, [(0, 63, .9), (1, 62, .5)], .30, .6)
for k in range(4): vib.note(33.5 + k * .125, [67, 71, 75, 80][k], .5, .26 + .05 * k)
swell(32.55, 'Median', .30, 1.42, .2)
# ===== 34-42 · forty-two matches: they take fire up the scale, and each one that dies takes its note away
SC = [48, 50, 51, 55, 56, 60, 62, 63, 67, 68, 72, 74, 75, 79, 80, 84]
for i, t in enumerate(ON): vib.note(t, SC[i * 16 // N] + (12 if i % 3 == 1 else 0), .9, .26 + .008 * i, hum=.001); i % 3 == 0 and piano.note(t, SC[i * 16 // N], 1.0, .28 + .008 * i)
drum(34.0, .7); swell(33.95, 'Short', .4, .9)
last = OFF[-1][0]; KEEP = [(36, .72), (43, .70), (51, .62), (55, .56), (60, .46), (62, .40), (67, .30), (71, .20), (74, .10)]    # the chord thins out as they go
for n, f in KEEP: e = next(t for j, (t, i) in enumerate(OFF) if (N - j - 1) / N <= f * .9); (ct if n < 58 else vt).note(34.72, n, e - 34.72, .34, at=.5, rel=.06, swell=[(0, .6), (1, 1)])
vt.note(34.72, 79, last - 34.72, .34, at=1.0, rel=.02, swell=[(0, .25), (.45, .55), (.8, 1), (1, 1.15)])
cnt = {}
for j, (t, i) in enumerate(OFF):
    c = cnt[t] = cnt.get(t, 0) + 1; n = [84, 80, 79, 75, 74, 72, 68, 67, 63, 62, 60, 56, 55, 51, 50, 48][min(15, j * 16 // N)]; pz.note(t + (c - 1) * .004, n + (0 if c == 1 else [0, 3, 7, 12][min(3, c - 1)]), .1, .66 if c == 1 else .5, hum=.001); vib.note(t, n - 12 if n > 66 else n, .5, .22, hum=.001); cpz.note(t, max(36, n - 24), .1, .5, hum=.001); br.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', .10, .4, cut=4000, hum=.001)
for q in range(13): t = 35.0 + q * .5; v = .34 if t < 38.5 else .30 - .02 * (q - 7); timp(t, 36, v, .35); timp(t + .17, 36, v * .66, .3)       # a heart
bass.note(36.25, 24, 1.4, .5); bass.note(39.25, 24, 1.2, .5); piano.chord(36.25, [24, 36, 51, 59], 1.6, .40, .01); piano.chord(39.25, [24, 36, 50, 59], 1.6, .38, .01)
# ===== 42-48 · the chair turns: the motif, slow, in the dark. The light comes on: nobody.
ct.chord(42.0, [36, 39, 43], 2.96, .40, at=.8, rel=.05, swell=[(0, .4), (1, 1.1)]); vt.chord(43.5, [59, 62], 1.46, .30, at=.8, rel=.05, swell=[(0, .4), (1, 1.2)])
for t, n in ((42.5, 36), (43.0, 31), (43.5, 32), (44.0, 35)): low(t, n, .40, .50); bass.note(t, n, .42, .6); timp(t, n if n < 40 else n - 12, .35, .5)
swell(43.55, 'Median', .42, 1.42, .2)
horns(45.02, [51, 57, 62, 66, 71], .34, .86); piano.chord(45.02, [24, 36, 51, 57, 62, 66, 71], 1.8, .8, .003); crash(45.02, .7, .5); drum(45.02, .9); timp(45.02, 36, .8, 1.5); low(45.02, 36, .9, .8)
bass.note(45.75, 31, .2, .6); bass.note(46.0, 32, .4, .66); bass.note(46.25, 35, .22, .7); bass.note(46.5, 36, .9, .8); piano.chord(46.5, CmM, .9, .5, .01); kick(46.5, .6); foot(46.0, .4); foot(47.0, .4); vib.chord(46.52, [71, 74, 79], 1.3, .4, .03); tune(tpt, 93, [(0, 67, .9), (1, 72, .5), (1.5, 75, .5), (2, 71, .9)], .56, 1.0); stir(46.5, 1.4, .3, 2); bass.note(47.5, 31, .42, .66)
# ===== 48-52 · in, out: left hand, right hand
for q in range(8):
    t = 48 + q * .5; (cpz if q % 2 == 0 else pz).note(t, [36, 67, 43, 75, 32, 72, 31, 71][q], .2, .72); (cpz if q % 2 == 0 else pz).note(t + .327, [48, 63, 51, 72, 44, 68, 47, 68][q], .15, .46); foot(t, .35 if q % 2 else .2)
bass.note(48.0, 36, .7, .7); bass.note(49.0, 43, .7, .7); bass.note(50.0, 32, .7, .7); bass.note(50.5, 31, .3, .72)
vib.note(48.02, 60, .8, .5); vib.note(49.0, 79, .8, .5); piano.chord(48.02, [36, 48, 51], .4, .55); piano.chord(49.0, [63, 67, 74], .4, .5); tri(49.0, .2)
horns(50.5, [53, 59, 63, 68], .16, .6); gliss(bones, 50.75, 55, 50, .55, .6); gliss(bones, 51.25, 54, 43, .68, .62); piano.chord(50.5, G7, .3, .5); kick(50.5, .6); stir(50.0, 1.9, .28, 3)
# ===== 52-57 · her favourite part: a warm chord, slow; the wink has its own note; the hat comes down
for t, ns, d in ((52.0, [48, 55, 63], 2.05), (54.0, [44, 53, 60], 1.05), (55.0, [43, 53, 59], 2.0)): cel.chord(t, ns[:2], d, .42, at=.25, rel=.3); vla.note(t, ns[2], d, .42, at=.3, rel=.3)
for t, n, d in ((52.0, 74, 1.05), (53.0, 72, 1.05), (54.0, 72, 1.05), (55.0, 71, 1.95)): vln.note(t, n, d, .34, at=.3, rel=.3)
walk(104, [36, 43, 46, 43], .52); walk(108, [41, 44], .54); bass.note(55.0, 31, 1.2, .58); brushes(104, 6, .28, False); piano.chord(52.0, Cm9, 1.6, .34, .03); piano.chord(54.0, Fm6, .8, .32, .03)
tune(tpt, 104, [(0, 75, .9), (1, 74, .5), (1.5, 72, .5)], .34, .8)
tri(55.25, .62); vib.note(55.25, 91 - 3, 1.3, .55, hum=0); vib.note(55.29, 83, 1.3, .36, hum=0); piano.note(55.25, 95, .9, .30, hum=0)
tune(tpt, 111, [(.5, 67, .5), (1, 68, .5), (1.5, 65, .5), (2, 63, .5), (2.5, 62, .4)], .44, .6); bass.note(56.0, 29, .42, .56); bass.note(56.5, 31, .44, .62)
# ===== 57-61 · the case stays open
piano.chord(57.0, [24, 36, 43, 51, 57, 62, 67], 3.2, .58, .02); bass.note(57.0, 24, 1.0, .75); horns(57.0, [51, 57, 62, 67], .9, .34); vib.chord(57.05, [74, 79, 86], 2.6, .42, .06); cel.note(57.0, 36, 2.6, .36, at=.1, rel=.6); vln.note(57.0, 74, 2.4, .30, at=.2, rel=.7); drum(57.0, .5); br.hit(57.0, D + 'crash/crash_vl*.wav', .3, .6)
for t, n, d in ((58.25, 36, .4), (58.75, 31, .4), (59.0, 32, .22), (59.25, 35, .22), (59.5, 24, 1.3)): bass.note(t, n, d, .66)
low(59.5, 36, .8, .34); piano.chord(59.5, [24, 36], 1.2, .4); tri(59.5, .22)

ALL = [bass, piano, vib, bow, tpt, opn, sax, bones, tuba, stab, ct, vt, cel, vln, vla, pz, cpz, dr, br, orc]
f = lambda t: int(t * SR)
for p in ALL:                                                                   # the silences are part of the score
    for a, b, k in ((3.50, 3.60, 0), (7.94, 8.0, 0), (last, last + .02, 0)):
        e = f(4.0 if a < 4 else 8.0 if a < 9 else 42.0) - 200; n = f(b) - f(a); p.y[f(a):f(b)] *= np.linspace(1, 0, n)[:, None] ** .7
        if a != 7.94: p.y[f(b):e] = p.y[f(b):e] * (0 if p is not orc or a > 9 else np.linspace(0, 1, e - f(b))[:, None] ** 2)
    sf.write(f'{W}/stems/{p.n}.wav', p.y, SR, subtype='FLOAT')
print({p.n: (round(float(np.abs(p.y).max()), 2), round(20 * np.log10(np.sqrt((p.y ** 2).mean()) + 1e-9), 1)) for p in ALL}); json.dump({'AT': AT, 'TH': TH, 'ON': ON, 'OFF': [t for t, _ in OFF]}, open('times.json', 'w'))
