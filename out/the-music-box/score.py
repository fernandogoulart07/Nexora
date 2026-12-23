"""The music of THE MUSIC BOX: an original waltz in G minor, 180 to the minute, written on the picture (one bar = one second of film, so every cut is
a downbeat). tune.py holds the tune and the notes of the steel comb; here it is given to an orchestra, taken away from it mirror by mirror, run down
like a spring, and handed back to the little comb. Real recordings (band.py), except the comb of the box, which is modelled here.
    NXV_WORK=… python3 score.py → stems in NXV_WORK/stems/*.wav; the instants of the picture come from times.json (info.js)"""
import json, os
import numpy as np, soundfile as sf
from band import Part, SR, V, K, W, rnd
from tune import bar, m, B, THEME
D_ = os.path.dirname(os.path.abspath(__file__)); DUR = 74.0; os.makedirs(W + '/stems', exist_ok=True); TT = json.load(open(D_ + '/times.json')); TUNE = json.load(open(D_ + '/tune.json'))['box']
P = lambda n, **o: Part(n, DUR, **o)
bass, piano, vib, bow, gl = P('bass', width=.5), P('piano', pan=-.18, width=.9), P('vibes', pan=.28), P('bowed', pan=.2), P('glock', pan=.32, width=.7)
tpt, opn, bones, tuba, horn, stab = P('trumpet', pan=.10), P('open', pan=.22), P('bone', pan=-.12), P('tuba', pan=-.05), P('horn', pan=-.28), P('stab', pan=.25)
ct, vt, cel, vln, vl2, vla, pz, cpz = P('ctrem', pan=-.25), P('vtrem', pan=.25), P('cello', pan=-.25), P('violin', pan=.38), P('violin', pan=-.34), P('viola', pan=.05), P('pizz', pan=.35), P('cpizz', pan=-.35)
dr, br, orc, bx = P('drums', width=1), P('brush', width=1), P('orch', width=1), P('box')
D, Q = K + 'karoryfer.swirly-drums/Samples/', V + 'Percussion/'
ride = lambda t, v: dr.hit(t, D + 'ride/ride_vl*.wav', v, .55); foot = lambda t, v=.5: dr.hit(t, D + 'hat_foot/hh_foot_vl*.wav', v, .5); snare = lambda t, v, g=.9: dr.hit(t, D + 'snare_main/snare_hit_vl*_top.wav', v, g); kick = lambda t, v: dr.hit(t, D + 'kick_buzz/buzz_kick_with*_vl*.wav', v, .9); crash = lambda t, v, d=None: dr.hit(t, D + 'crash/crash_vl*.wav', v, .8, d=d, rel=.2)
drum = lambda t, v, d=None: orc.hit(t, Q + 'BDrumNewhit_v*_Sum.wav', v, 1.0, d=d, rel=.15); timp = lambda t, n, v, d=1.2: orc.hit(t, Q + 'Timpani/Timpani1_Hit_v*_Sum.wav', v, .9, d=d, rate=2 ** ((n - 41.46) / 12), rel=.3); gong = lambda t, w, g=.8, d=4: orc.hit(t, Q + f'gongHit_{w}.wav', 1, g, d=d, rel=1.2); swell = lambda t, w, g=.7, d=None, off=0: orc.hit(t, Q + f'susCymb1-cresc-{w}_v1.wav', 1, g, d=d, off=off); tri = lambda t, g=.4: orc.hit(t, Q + 'Triangle6-Hit_v*_Sum.wav', .9, g)
def stir(t, d, v=.4, k=0): br.hit(t, D + f'snare_stir/stir_dl{1 + k % 4}_rr*.wav', .9, v, d=d, off=.8 + .7 * (k % 5), at=.05, rel=.12)


# ---- the comb: a steel tooth is a bar held at one end: its own note, a second one 6.27 times higher that dies at once, a third at 17.5, the
# click of the pin that lets it go, and the wood of the box round it all
def tooth(t, n, v=1.0, ring=1.0, rate=None):
    f = 440 * 2 ** ((n - 69) / 12) * (1 + .0009 * np.sin(n * 7.7)); T = np.arange(int(2.6 * SR)) / SR; t60 = 2.3 * (660 / f) ** .42 * ring; r = np.random.default_rng(int(n * 31 + t * 977)); y = np.zeros(len(T))
    for k, (q, g, d) in enumerate(((1, 1, t60), (1.0021, .32, t60 * .8), (2.0, .055, t60 * .4), (6.267, .16 * (1200 / f) ** .5, .16), (17.55, .05, .035))):
        if f * q < 19000: y += g * np.sin(2 * np.pi * f * q * T + (0 if k < 2 else 1)) * 10 ** (-3 * T / d)
    c = r.normal(size=int(.004 * SR)) * np.exp(-np.arange(int(.004 * SR)) / (.0007 * SR)); y[:len(c)] += .30 * c; y *= np.minimum(1, T / .0006)
    for q, g, d in ((310, .040, .05), (520, .030, .04), (890, .022, .03)): y += g * np.sin(2 * np.pi * q * T) * np.exp(-T / d)
    p = np.clip((n - 84) / 26, -.7, .7); a = int(t * SR); x = np.stack([y * np.sqrt(.5 - .5 * p), y * np.sqrt(.5 + .5 * p)], 1) * .11 * v; k = min(len(x), len(bx.y) - a)
    if k > 0: bx.y[a:a + k] += x[:k].astype(np.float32)
    b = int(.007 * SR); z = r.normal(size=b) * np.hanning(b) * .006 * v                                                             # the pin touches the tooth just before
    if a > b: bx.y[a - b:a] += np.stack([z, z], 1).astype(np.float32)


SW = [(0, .62), (.22, .95), (.65, 1), (1, .70)]
def line(p, t0, mel, v, tr=0, vib=24, bend=.25, leg=.98, off=.10, at=.03, rel=.10, **o):
    for x, l, n in mel: p.note(t0 + x * B, n + tr, l * B * leg, v * (1.05 if x == 0 else .95), at=at, rel=rel, off=off, vib=vib if l >= 2 else 0, bend=bend if x == 0 else 0, bt=.06, vd=.16, vr=5.8, swell=SW if l >= 2 else None, **o)


def pah(t0, c, v, who=('vla', 'pz', 'piano'), d=.17):                          # the second and third beats: a shade late, the third lighter
    for q in (1, 2):
        t = t0 + q * B + .012; w = v * (1 if q == 1 else .86)
        if 'vla' in who: vla.chord(t, [n + (12 if n < 55 else 0) for n in c], d, w * .8, off=.09, at=.012, rel=.07)
        if 'pz' in who: pz.chord(t, [n + 12 for n in c], .16, w * .75)
        if 'cpz' in who: cpz.chord(t, c[1:], .16, w * .7)
        if 'piano' in who: piano.chord(t, c, d, w * .62, .002, rel=.07)
        if 'horn' in who: horn.chord(t, [n for n in c], d, w * .7, off=.05, at=.012, rel=.06)
        if 'vib' in who: vib.chord(t, [n + 12 for n in c], .26, w * .5, rel=.12)


def full(k, i, v=.9, parts='all', mel=True):
    """bar k of the film, bar i of the tune, everybody"""
    has = lambda p: parts == 'all' or p in parts; b, c, L = bar(i); t = float(k)
    if has('low'): bass.note(t, b - (12 if b >= 43 else 0), .40, v, rel=.10); cpz.note(t, b, .30, v); tuba.note(t, b - (12 if b > 45 else 0), .24, v * .75)
    if has('pah'): pah(t, c, v * .82, ('vla', 'pz', 'piano', 'horn'))
    if has('vln') and mel: line(vln, t, L, v, 0); line(vl2, t, L, v * .82, -12); line(cel, t, L, v * .5, -24, vib=30)
    if has('brass') and mel: line(opn, t, L, v * .74, -12, off=.02, at=.012, bend=.4)
    if has('ctr'): bones.note(t, c[2], .94, v * .5, at=.05, rel=.08, off=.05); bones.note(t, c[0], .94, v * .45, at=.05, rel=.08, off=.05)
    if has('gl') and mel:
        for x, l, n in L: gl.note(t + x * B, n + 12, .7, v * .5, rel=.4)
    if has('drm'):
        drum(t, .30 + .32 * v, .5); [dr.hit(t + q * B + .008, D + 'snare_main/snare_hit_vl*_top.wav', .14 + .12 * v, .5, cut=6500) for q in (1, 2)]; ride(t, .35 * v); foot(t + B, .35)
        if i % 2 == 0: timp(t, (b if b < 46 else b - 12), .45 * v, .5)


# ===== 0-4 · the key: a room, a held breath, a spring that tightens with each turn of her hand
ct.chord(.05, [43, 50], 3.7, .30, at=1.0, rel=.25); bow.note(.30, 74, 3.2, .34, at=1.1, rel=.5); bass.note(.02, 31, 2.6, .46)
for k, t in enumerate((.52, 1.52, 2.52)):
    for q in range(7): cpz.note(t + q * .077, [43, 45, 46, 48, 50, 51, 54][q] + (0, 3, 7)[k], .10, .22 + .05 * k + .02 * q, hum=.001)      # the spring
    timp(t + .54, 38, .20 + .08 * k, .5); vt.note(t, [79, 81, 84][k], .95, .20 + .06 * k, at=.35, rel=.2)
piano.chord(2.0, [31, 43], 1.6, .34); piano.note(2.66, 38, 1.0, .36)
# ===== the comb plays from 3.67 to 13, alone; the room breathes under it
for t, n, v in TUNE: tooth(t, n, v)
bow.note(8.0, 82, 2.4, .26, at=.9, rel=.9); vt.chord(9.0, [70, 74], 3.0, .22, at=1.6, rel=.2); ct.note(9.0, 43, 3.9, .30, at=1.5, rel=.12); bass.note(9.0, 31, 1.6, .40); bass.note(11.0, 38, 1.3, .48)
vt.chord(11.6, [69, 72, 75, 78], 1.38, .55, at=1.0, rel=.04); swell(11.55, 'Long', .55, 1.44, .9)
for q in range(14): timp(12.0 + q * (1 / 14), 38, .16 + .045 * q, .12)
for q, n in enumerate([62, 66, 69, 72, 74, 78, 81, 84, 86]): vln.note(12.55 + q * .05, n, .09, .5 + .05 * q, off=.10, at=.01, rel=.05); pz.note(12.55 + q * .05, n - 12, .08, .4 + .05 * q)
# ===== 13-21 · the ball: everybody
for k in range(13, 21): full(k, k - 13, .94 if k < 17 else 1.0)
for t in (13, 17): crash(t, .95); drum(t, 1); kick(t, .9); piano.chord(t, [31, 43, 55, 58, 62, 67], .5, .9)
gong(13, 'mf', .35, 3); tuba.note(16.667, 38, .2, .7); [timp(16.667 + q * .083, 38, .5 + .1 * q, .1) for q in range(4)]
for k, L in ((13, [(0, 3, 70)]), (14, [(0, 3, 67)]), (15, [(0, 2, 66), (2, 1, 67)]), (16, [(0, 3, 69)]), (17, [(0, 3, 72)]), (18, [(0, 3, 69)]), (19, [(0, 2, 67), (2, 1, 65)]), (20, [(0, 1, 63), (1, 1, 65), (2, 1, 66)])): line(horn, k, L, .85, -12, off=.04, at=.03, vib=14)      # the horns answer from below
for q, n in enumerate([67, 70, 74, 79, 82, 86]): gl.note(20 + 1 / 3 + q / 9, n + 12, .6, .5)
# ===== 21-27 · she says that she wants to go in: half a dozen players, so that she can be heard
for k in range(21, 27):
    i = k - 21 + 8; b, c, L = bar(i); bass.note(k, b - (12 if b >= 43 else 0), .55, .62); pah(k, c, .46, ('pz', 'vib', 'cpz')); stir(k, .92, .22, k); [br.hit(k + q * B, D + 'snare_main/snare_hit_vl*_top.wav', .10, .4, cut=6000) for q in (1, 2)]
    for x, l, n in L:
        if k < 26: tooth(k + x * B, n + 12, .60)
    vla.chord(k, [n + 12 for n in c[:2]], .99, .26, at=.2, off=.05, rel=.2); cel.note(k, c[2], .99, .30, at=.15, off=.05, rel=.2)
for x, n, g in ((26, 90, .6), (26.4, 90, .5), (26.6, 90, .4), (26.8, 90, .3)): tooth(x, n, g)      # a tooth that sticks: something is wrong
vt.chord(26.38, [74, 75], .62, .42, at=.25, rel=.05); bow.note(26.4, 87, .9, .34, at=.2, rel=.4)
# ===== 27-33 · with each glass that breaks a part of the orchestra is gone
for k, parts in ((27, 'all'), (28, ('low', 'pah', 'vln', 'gl', 'drm')), (29, ('low', 'pah', 'vln')), (30, ('low', 'pah'))): full(k, k - 27, 1.0, parts)
for k, ns in ((28, [55, 58, 62, 66, 73]), (29, [54, 57, 60, 63, 72]), (30, [54, 57, 60, 63, 69]), (31, [50, 54, 57, 60, 63])): stab.chord(k, [n + 12 for n in ns], .16, .95); bones.chord(k, [n - 12 for n in ns[:3]], .22, .9, at=.006, rel=.08); drum(k, 1); kick(k, .9); crash(k, .9, .7); piano.chord(k, [26, 38] + ns, .35, .95); vt.chord(k, [n + 12 for n in ns[2:]], .5, .6, at=.01, rel=.3, off=.1)
gong(31, 'f' if os.path.exists(Q + 'gongHit_f.wav') else 'mf', .5, 2.4); bass.note(31, 26, 1.6, .9)
for k in (31, 32):
    for x, l, n in bar(k - 27)[2]: tooth(k + x * B, n + 12, .95)
    [tooth(k + q * B, bar(k - 27)[1][q % 3] + 12, .5) for q in (0, 1, 2)]
    pah(k, bar(k - 27)[1], .30, ('cpz',)); k == 32 and bass.note(k, 38, .5, .5)
# ===== 33-35 · her eye goes round
bow.note(33, 85, 1.9, .5, at=.4, rel=.2); bow.note(33.1, 78, 1.8, .4, at=.6, rel=.2); ct.chord(33, [38, 39], 1.96, .50, at=.5, rel=.05); [timp(33 + q, 38, .34, .3) or timp(33.22 + q, 38, .24, .3) for q in (0, 1)]
for q in range(12): tooth(33 + q / 6, [90, 93, 98, 93, 90, 87, 86, 87, 90, 93, 98, 102][q], .30 + .02 * q)
swell(34.0, 'Short', .4, .98, .25)
# ===== 35-42 · every turn of the chain is a note: who buys is plucked high, who sells is plucked low; the bass goes down a step every bar
GOLD, REDS = [74, 77, 79, 82, 84, 86, 81, 78], [43, 46, 50, 48, 51, 55, 53, 50]
for t, i, d in TT['EV']:
    k = int(t) - 35; v = .55 + .05 * k + .06 * (abs(t - round(t)) < .01)
    if d > 0: n = GOLD[i % 8] + (12 if i % 8 == 7 else 0); pz.note(t, n, .15, v); vib.note(t, n, .30, v * .6); t < 39 and tooth(t, n + 12, .45)
    else: n = REDS[i % 8]; cpz.note(t, n, .15, v); piano.note(t, n, .14, v * .55, rel=.06)
DOWN = [(43, [58, 62, 67]), (42, [57, 60, 62]), (41, [58, 62, 65]), (40, [58, 60, 67]), (39, [58, 63, 67]), (38, [57, 60, 66]), (38, [60, 63, 66])]
for j, (b, c) in enumerate(DOWN):
    k = 35 + j; v = .42 + .085 * j; bass.note(k, b - 12, .5, v + .15); bass.note(k + 2 * B, b, .2, v); ct.chord(k, [b, b + 7 if j != 1 else b + 8], .98, v * .75, at=.05, rel=.06); vla.chord(k, c, .97, v * .62, at=.06, off=.07, rel=.06); drum(k, .3 + .06 * j, .4); [foot(k + q * B, .3 + .05 * j) for q in (1, 2)]
    if j >= 2: vln.note(k, c[2] + 12, .97, v * .6, at=.05, off=.08, vib=20, rel=.05); vl2.note(k, c[1] + 12, .97, v * .55, at=.05, off=.08, rel=.05)
    if j >= 4: horn.chord(k, [n - 12 if n > 65 else n for n in c], .95, v * .75, at=.04, off=.04, rel=.05); [snare(k + q / 6, .10 + .05 * (j - 4) + .02 * (q % 2 == 0), .5) for q in range(6)]
opn.note(40, 74, .95, .8, at=.02, bend=.5, vib=24); opn.note(41, 78, .62, .9, at=.02, bend=.5); opn.note(41.667, 81, .31, .95, at=.01); swell(40.9, 'Short', .5, 1.08, .15); [timp(41 + q / 12, 38, .3 + .05 * q, .1) for q in range(12)]
# ===== 42-45 · the spring runs down (a bar and a half, played at full speed here: the mix slows it with the picture, mW in film_tail.js)
full(42, 0, .95); b, c, L = bar(1); full(43, 1, .8, ('low', 'vln', 'gl', 'drm')); crash(42, .8, 1.2); drum(42, .9)
for k in (42, 43): [tooth(k + x * B, n + 12, .9) for x, l, n in bar(k - 42)[2]]
# ===== 45-48 · silence, and the fire. One low string when the last mask has stopped.
piano.chord(47.05, [26, 38], 1.0, .40, rel=.12); bow.note(46.2, 73, 1.7, .30, at=1.0, rel=.15)
# ===== 48-57 · the back room: bass, brushes, and the trumpet with its mute in
G7s = [([31, 38, 34], [58, 62, 65, 69]), ([36, 31, 39], [58, 63, 67, 70]), ([33, 40, 39], [55, 60, 63, 67]), ([38, 33, 30], [54, 60, 63, 66]), ([31, 38, 41], [58, 62, 65, 69]), ([39, 34, 31], [55, 58, 61, 65]), ([33, 39, 36], [55, 60, 63, 67]), ([38, 36, 33], [54, 58, 60, 63]), ([31, 34, 38], [57, 58, 62, 66])]
for j, (w, c) in enumerate(G7s):
    k = 48 + j
    for q in range(3): bass.note(k + q * B - .004, w[q], B * .92, .70 + .05 * (q == 0), rel=.06)
    stir(k, .31, .30, j); stir(k + B, .62, .36, j + 1); ride(k, .34); [ride(k + q * B + .008, .26) or br.hit(k + q * B + .006, D + 'snare_main/snare_hit_vl*_top.wav', .16, .5, cut=6500) for q in (1, 2)]; foot(k + B, .40); ride(k + 2 * B + .20, .2)
    piano.chord(k + B + .01, c, .13, .36, .003, rel=.06); j % 2 and piano.chord(k + 2 * B + .19, c, .12, .30, .003, rel=.06); vib.chord(k + .004, [n + 12 for n in c[1:]], .5, .26, .01, rel=.3)
drum(48, .7); piano.chord(48, [31, 43], .5, .6)
def mute(L, v=.8):
    for t, n, d in L: tpt.note(t, n, d, v, at=.012, rel=.08, bend=.7 if d > .3 else .3, bt=.09, vib=26 if d > .5 else 0, vd=.22, swell=SW if d > .4 else None)
mute([(48.667, 74, .30), (49.0, 79, .62), (49.667, 78, .30), (50.0, 75, .28), (50.333, 72, .60), (51.0, 69, .30), (51.333, 70, .30), (51.667, 66, .30), (52.0, 67, .95), (53.0, 73, .28), (53.333, 74, .60)])
for k in range(8): n = [79, 82, 84, 86, 87, 90, 91, 94][k]; gl.note(55 + k / 6, n, .5, .55); vib.note(55 + k / 6, n - 12, .4, .5); pz.note(55 + k / 6, n - 12, .12, .5)      # eight bills
stab.chord(55, [66, 70, 75], .12, .6); drum(55, .6, .5)
# ===== 57-59 · fourteen candles
for t, n, v in ((57.0, 94, .8), (57.333, 93, .6), (57.667, 91, .6), (58.0, 86, .8), (58.5, 82, .5)): tooth(t, n, v, 1.3)
bow.note(57.0, 79, 1.9, .34, at=.5, rel=.5); ct.note(57.0, 43, 1.95, .26, at=.6, rel=.2); vla.note(57.1, 58, 1.8, .24, at=.5, rel=.3, off=.05)
# ===== 59-64 · for her alone
for j, i in enumerate((10, 11, 12, 13, 14)):
    k = 59 + j; b, c, L = bar(i); [tooth(k + x * B, n + 12, .72) for x, l, n in L]; bass.note(k, b - (12 if b >= 43 else 0), .75, .58); [tooth(k + q * B, c[q] + 12, .32) for q in (1, 2)]; pah(k, c, .34, ('cpz', 'vib')); stir(k, .95, .20, k)
    vla.chord(k, c[:2], .99, .34, at=.12, off=.05, rel=.15); cel.note(k, c[2], .99, .36, at=.12, off=.05, rel=.15, vib=16)
    line(vl2, k, L, .34, -12, at=.06, vib=28)
# ===== 64-67 · the wink, and the lid
for t, n, v in ((64.0, 86, .7), (64.333, 90, .6), (64.667, 93, .6), (65.72, 91, .5), (66.12, 90, .42)): tooth(t, n, v)
bass.note(64, 38, .9, .5); vla.chord(64, [60, 66], 1.0, .3, at=.1, off=.05, rel=.2); vib.chord(65.13, [67, 70, 74, 78, 81], 1.1, .62, .018, rel=.3); gl.note(65.14, 98, 1.0, .75); gl.note(65.20, 102, 1.0, .6); tri(65.13, .30); bass.note(65.12, 31, 1.2, .55); pz.note(65.13, 79, .2, .6)
# ===== 67-73 · the sign: a night chord for each word, and the five notes with which every file will close
bass.note(67.02, 31, .9, .42); ct.chord(67.0, [43, 50], 1.0, .30, at=.6, rel=.1)
def night(t, low, ns, v, d): bass.note(t, low, d, v); bones.chord(t, ns[:3], d * .92, v * .72, at=.03, rel=.2, off=.03, bend=.2); horn.chord(t, ns[2:4], d * .92, v * .62, at=.04, rel=.2, off=.03); piano.chord(t, [low, low + 12] + [n + 12 for n in ns[1:]], d, v * .72, .006, rel=.2); kick(t, .6); drum(t, .55, .8); vla.chord(t, [n + 12 for n in ns[1:3]], d, v * .4, at=.10, off=.05, rel=.3)
night(68.0, 31, [46, 53, 57, 62], .86, .96); night(69.0, 27, [43, 49, 53, 57], .92, .94); snare(68.667, .3, .6); crash(69.0, .45, 1.6); ride(68.333, .4); ride(69.667, .3)
night(70.0, 31, [46, 54, 57, 62], .74, 2.7); vib.chord(70.02, [66, 69, 74, 81], 2.2, .34, .03, rel=.6); stir(70, 1.9, .25, 2)
mute([(70.0, 74, .30), (70.333, 79, .32), (70.667, 81, .30), (71.0, 82, .48), (71.5, 78, 1.15)], .88)
tooth(72.33, 98, .5, 1.2)
for p, n in ((bass, 'bass'), (piano, 'piano'), (vib, 'vibes'), (bow, 'bowed'), (gl, 'glock'), (tpt, 'trumpet'), (opn, 'open'), (bones, 'bone'), (tuba, 'tuba'), (horn, 'horn'), (stab, 'stab'), (ct, 'ctrem'), (vt, 'vtrem'), (cel, 'cello'), (vln, 'violin'), (vl2, 'violin2'), (vla, 'viola'), (pz, 'pizz'), (cpz, 'cpizz'), (dr, 'drums'), (br, 'brush'), (orc, 'orch'), (bx, 'box')): sf.write(f'{W}/stems/{n}.wav', p.y, SR, subtype='FLOAT'); print(n, round(float(np.abs(p.y).max()), 2), end=' ')
