"""The music of the site in the manner of the films (25/12/2026, the owner: "a musica do site tambem eu queria colcoar essa do video que é mais completa e menos repetitiva").
THE OFFICE AT NIGHT: an original song in D minor, 76 to the minute (the beat her foot already keeps in the page), for the band of the films: free recordings (CC0) of real instruments, played by
../mandy-kit/band.py in the room of ../mandy-kit/stage.py. The tune is the one Mandy has in THE BOSS (here A D F C# | D E Bb A); the low horn has the five notes of the Boss.
It is written in pieces of eight bars that can follow each other in many orders; the page chooses the order (scripts/mandy_files_sound.js): 7 minutes before anything comes back, and then not in the same order.
    NXV_WORK=… NXV_BAND=… python3 suite.py [piece …]      → $NXV_WORK/suite/<piece>.wav       then: python3 suite.py encode → assets/noir/j-*.{webm,mp3}, data/mandy_band.json
A file: a click at .10 s (so that the page finds the first sample whatever the decoder adds), the first beat at .45 s, eight bars, and what still rings after them (it goes on under the next piece)."""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent; ROOT = D.parent.parent; sys.path[:0] = [str(D.parent / 'mandy-kit')]
W = os.environ.get('NXV_WORK', '/tmp'); O = Path(W) / 'suite'; O.mkdir(parents=True, exist_ok=True)
BPM, B, BARS, MARK, PRE, RING = 76, 60 / 76, 8, .10, .45, 3.2; BR = 4 * B; DUR = PRE + BARS * BR + RING
PCS = {n: i for i, n in enumerate(('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'))}; PCS.update(Bb=10, Ab=8, Eb=3, Db=1, Gb=6)
mid = lambda s: PCS[s[:-1]] + 12 * (int(s[-1]) + 1)
# chord: root of the bass, its steps, the piano's hand (no root)
CH = {'Dm69': (38, (0, 3, 7, 9), (53, 57, 59, 64)), 'DmM': (38, (0, 3, 7, 11), (53, 57, 61, 64)), 'Dm9': (38, (0, 3, 7, 10), (53, 57, 60, 64)), 'Gm9': (43, (0, 3, 7, 10), (53, 57, 58, 62)), 'Gm6': (43, (0, 3, 7, 9), (52, 57, 58, 62)),
      'Em7b5': (40, (0, 3, 6, 10), (50, 55, 58, 62)), 'A7b9': (33, (0, 4, 7, 10), (49, 55, 58, 64)), 'A7alt': (33, (0, 4, 8, 10), (49, 55, 60, 65)), 'Bb13': (34, (0, 4, 7, 10), (50, 56, 60, 67)), 'C13': (36, (0, 4, 7, 10), (52, 58, 62, 69)),
      'Fmaj9': (41, (0, 4, 7, 11), (52, 57, 60, 67)), 'Bbmaj9': (34, (0, 4, 7, 11), (50, 57, 60, 65))}
FORM = {'A': 'Dm69|DmM|Gm9|Gm6|Em7b5|A7b9|Dm69 Bb13|Em7b5 A7alt', 'B': 'Gm9|C13|Fmaj9|Bbmaj9|Em7b5|A7b9|Bb13|A7alt', 'C': 'Dm9|DmM|Dm9|Dm69|Bbmaj9|Gm9|Em7b5|A7b9', 'I': '|'.join(['Dm69', 'Bb13 A7alt'] * 4)}
# a piece: its form, how the rhythm goes, and who plays what:  note/beats   -/beats = silence   ! = leaned on
T = {
 'i1': ('I', 'riff', dict(
    vibes='-/4 | -/4 | -/2 A5/.5 F5/.5 D5/1 | -/4 | -/2 A5/.5 C6/.5 B5/1 | -/4 | -/1 F5/.5 A5/.5 D6/2 | -/4',
    trumpet='-/4 | -/4 | -/4 | -/2 E4/.5 G4/.5 C#5/1 | D5/3 -/1 | -/2 F5/.5 E5/.5 C#5/1 | A4/3 -/1 | -/4')),
 'i2': ('I', 'tiptoe', dict(
    bsst='D3/.5 -/.5 F3/.5 -/.5 A3/.5 -/.5 G#3/.5 A3/.5 | Bb3/.5 -/.5 F3/.5 -/.5 A3/.5 -/.5 C#3/.5 -/.5 | D3/.5 -/.5 F3/.5 -/.5 A3/.5 -/.5 G#3/.5 A3/.5 | Bb3/.5 -/.5 F3/.5 -/.5 A3/.5 -/.5 C#3/.5 -/.5 | D3/.5 -/.5 F3/.5 -/.5 A3/.5 -/.5 D4/.5 C#4/.5 | C4/.5 -/.5 Ab3/.5 -/.5 G3/.5 -/.5 E3/.5 C#3/.5 | D3/.5 -/.5 F3/.5 -/.5 A3/.5 -/.5 G#3/.5 A3/.5 | Bb3/.5 -/.5 F3/.5 -/.5 E3/.5 -/.5 A2/.5 -/.5',
    clar='-/4 | -/4 | -/1 A4/1! D5/.5 F5/.5 E5/1 | D5/.5 C5/.5 Ab4/1 G4/2 | -/4 | -/2 E4/.5 F4/.5 G4/.5 C#5/.5 | D5/1.5! A4/.5 F4/2 | -/1 D4/.5 F4/.5 E4/1 C#4/1',
    glock='-/4 | -/4 | -/4 | -/3 E6/.5 C#6/.5 | D6/1 -/3 | -/4 | -/2 A5/1 D6/1 | -/4')),
 'a1': ('A', 'two', dict(
    trumpet='-/1 A4/1 D5/1.5! F5/.5 | C#5/3 -/1 | D5/1 E5/.5 F5/.5 Bb4/2 | A4/3 -/1 | -/1 G4/.5 Bb4/.5 D5/1 G5/1 | E5/1.5! D5/.5 C#5/1 Bb4/1 | A4/3 -/1 | -/2 E4/.5 G4/.5 Bb4/.5 C#5/.5',
    vibes='-/4 | -/2 A5/.5 E5/.5 C#5/1 | -/4 | -/2 G5/.5 Bb5/.5 E6/1 | -/4 | -/4 | -/2 F5/.5 Ab5/.5 G5/1 | -/4')),
 'a2': ('A', 'two', dict(
    sax='D4/1.5 F4/.5 A4/2! | G#4/.5 A4/.5 F4/1 C#4/2 | D4/.5 F4/.5 Bb4/1! A4/1 F4/1 | G4/3 -/1 | -/.5 G4/.5 F4/.5 E4/.5 D4/1 Bb3/1 | C#4/1 E4/1 G4/1 Bb4/1! | A4/1.5 F4/.5 D4/2 | -/4',
    vibes='-/4 | -/4 | -/4 | -/2 E5/.5 G5/.5 Bb5/1 | -/4 | -/4 | -/3 D6/.5 C6/.5 | Bb5/.5 G5/.5 E5/1 F5/.5 E5/.5 C#5/1')),
 'a3': ('A', 'two', dict(
    trumpet='-/1 A4/1 D5/1 E5/.5 F5/.5 | G#5/.5 A5/1.5! F5/1 C#5/1 | D5/1 E5/.5 F5/.5 Bb4/1 D5/1 | A4/2 -/1 D5/1 | G5/1.5! E5/.5 D5/1 Bb4/1 | A4/1 C#5/1 E5/.5 D5/.5 C#5/1 | D5/4 | -/4',
    sax='-/2 F4/2 | E4/2 A4/2 | Bb4/2 F4/2 | E4/3 -/1 | D4/2 E4/2 | G4/2 E4/2 | F4/2 Ab4/2 | G4/1 F4/.5 E4/.5 C#4/2')),
 'a4': ('A', 'two', dict(
    clar='-/1 A3/1 D4/1.5! F4/.5 | C#4/3 -/1 | D4/1 E4/.5 F4/.5 Bb3/2 | A3/3 -/1 | -/1 G3/.5 Bb3/.5 D4/1 G4/1 | E4/1.5! D4/.5 C#4/1 Bb3/1 | A3/3 -/1 | -/4',
    trumpet='-/4 | -/3 A4/.5 C5/.5 | -/4 | -/2 E5/.5 F5/.5 E5/1 | -/4 | -/4 | -/1.5 D5/.5 F5/.5 Ab5/1.5! | G5/.5 A5/.5 F5/.5 D5/.5 C#5/2')),
 'b1': ('B', 'two', dict(
    sax='-/1 Bb3/.5 D4/.5 F4/1 A4/1! | G4/2 E4/1 -/1 | -/1 A3/.5 C4/.5 E4/1 G4/1! | F4/2.5 D4/.5 C4/1 | Bb3/1 D4/1 G4/1 Bb4/1! | A4/1 G4/.5 E4/.5 C#4/2 | D4/1 F4/1 Ab4/1.5 G4/.5 | F4/.5 E4/.5 C#4/1 A3/2',
    violin='-/4 | -/4 | C5/4 | C5/2 D5/2 | D5/4 | C#5/4 | C5/4 | C#5/3 -/1', viola='-/4 | -/4 | G4/4 | F4/4 | Bb4/4 | G4/4 | Ab4/4 | G4/3 -/1')),
 'b2': ('B', 'two', dict(
    clar='D4/1 F4/1 A4/2! | Bb4/1 A4/.5 G4/.5 E4/2 | -/4 | -/4 | G4/1 Bb4/1 D5/2! | C#5/1 A4/1 G4/1 E4/1 | -/4 | -/4',
    trumpet='-/4 | -/4 | A4/1 C5/1 E5/2! | F5/1 D5/.5 C5/.5 A4/2 | -/4 | -/4 | F5/2! D5/1 Ab4/1 | A4/3 -/1',
    violin='A4/4 | Bb4/4 | -/4 | -/4 | D5/4 | C#5/4 | -/4 | -/4', cello='Bb3/4 | G3/4 | C4/4 | A3/4 | G3/4 | G3/4 | Ab3/4 | G3/3 -/1')),
 's1': ('A', 'walk', dict(
    sax='-/.5 D4/.5 F4/.5 G4/.5 A4/1 D5/1! | B4/.5 A4/.5 F4/.5 D4/.5 E4/1 -/1 | G4/.5 Bb4/.5 D5/1! C5/.5 Bb4/.5 A4/1 | G4/1.5 E4/.5 D4/1 -/1 | -/.5 E4/.5 G4/.5 Bb4/.5 D5/1.5! Bb4/.5 | C#5/.5 Bb4/.5 G4/.5 E4/.5 F4/.5 E4/.5 C#4/1 | D4/2 -/.5 F4/.5 Ab4/.5 A4/.5 | G4/1! F4/.5 E4/.5 C#4/1 A3/1')),
 's2': ('B', 'walk', dict(
    sax='Bb3/.5 D4/.5 F4/.5 A4/.5 G4/2! | -/.5 E4/.5 G4/.5 Bb4/.5 D5/1! C5/1 | A4/1.5 G4/.5 E4/.5 C4/.5 A3/1 | D4/1 F4/.5 A4/.5 C5/2! | Bb4/.5 G4/.5 E4/.5 D4/.5 Bb3/1 D4/1 | C#4/.5 E4/.5 G4/.5 Bb4/.5 A4/1 G4/1 | Ab4/1! G4/.5 F4/.5 D4/1 C4/1 | Bb3/.5 C#4/.5 E4/.5 F4/.5 E4/1 -/1',
    vibes='-/4 | -/4 | -/4 | -/4 | -/4 | -/4 | -/4 | -/3 Bb5/.5 C#6/.5')),
 't1': ('A', 'walk', dict(
    trumpet='-/2 A4/.5 C5/.5 D5/1 | F5/3! E5/1 | D5/.5 Bb4/.5 -/1 D5/.5 F5/.5 G5/1! | E5/3 -/1 | -/1 G4/.5 Bb4/.5 D5/.5 E5/.5 G5/1 | E5/2! C#5/1 Bb4/1 | A4/1 D5/1 C5/.5 Ab4/.5 F4/1 | E4/1.5 G4/.5 C#5/1 E5/1')),
 'v1': ('A', 'walk', dict(
    vibes='D5/.5 F5/.5 A5/.5 C6/.5 B5/1! A5/1 | F5/.5 E5/.5 C#5/.5 A4/.5 B4/1 D5/1 | -/.5 G5/.5 Bb5/.5 D6/.5 F6/1! D6/1 | Bb5/.5 A5/.5 G5/.5 E5/.5 G5/2 | -/1 G5/.5 Bb5/.5 D6/.5 Bb5/.5 G5/.5 E5/.5 | F5/.5 E5/.5 C#5/.5 Bb4/.5 C#5/1 E5/1 | F5/1 A5/1! Ab5/.5 G5/.5 F5/.5 D5/.5 | E5/1 G5/1 C#5/.5 E5/.5 Bb5/.5 A5/.5')),
 'p1': ('A', 'walk', dict(
    piano='A4/.5 D5/.5 F5/.5 E5/.5 C#5/1 D5/1 | -/.5 F5/.5 G5/.5 G#5/.5 A5/1.5! F5/.5 | Bb5/.5 A5/.5 F5/.5 D5/.5 Bb4/1 D5/1 | G5/.5 F5/.5 E5/.5 D5/.5 Bb4/2 | -/1 E5/.5 G5/.5 Bb5/1 D6/1! | C#6/.5 Bb5/.5 G5/.5 E5/.5 C#5/.5 Bb4/.5 G4/.5 E4/.5 | F4/1 A4/.5 D5/.5 Ab4/.5 D5/.5 F5/1! | E5/1 D5/.5 Bb4/.5 C#5/2')),
 'p2': ('B', 'walk', dict(
    piano='D5/1 F5/.5 A5/.5 G5/2! | E5/.5 G5/.5 Bb5/.5 A5/.5 G5/1 E5/1 | C5/.5 E5/.5 G5/1 A5/1 C6/1! | A5/.5 F5/.5 D5/.5 C5/.5 A4/2 | Bb4/.5 D5/.5 E5/.5 G5/.5 Bb5/1! A5/1 | G5/.5 E5/.5 C#5/.5 Bb4/.5 A4/1 C#5/1 | D5/.5 F5/.5 Ab5/1! G5/.5 F5/.5 D5/1 | C#5/1 E5/1 F5/2')),
 'c1': ('A', 'two', dict(
    clar='D3/1 F3/1 A3/1 D4/1! | C#4/3 A3/1 | Bb3/1 A3/.5 G3/.5 D3/2 | E3/.5 G3/.5 Bb3/1 A3/2 | -/1 G3/.5 Bb3/.5 D4/1 G4/1! | E4/1 C#4/1 Bb3/1 G3/1 | F3/1.5 E3/.5 D3/2 | -/1 E3/.5 G3/.5 Bb3/.5 A3/.5 C#4/1',
    vibes='-/4 | -/2 E5/1 A5/1 | -/4 | -/2 Bb5/.5 A5/.5 G5/1 | -/4 | -/4 | -/2 Ab5/.5 G5/.5 F5/1 | -/4')),
 'd1': ('A', 'solo', dict(
    bass='D3/1.5! F3/.5 A3/1 G3/.5 F3/.5 | D3/1 C#3/.5 A2/.5 C#3/1 D3/1 | G2/1 Bb2/.5 D3/.5 F3/1! D3/1 | E3/.5 D3/.5 Bb2/1 G2/2 | E2/1 G2/.5 Bb2/.5 D3/1 E3/1 | G3/.5! E3/.5 C#3/.5 Bb2/.5 A2/2 | D3/.5 F3/.5 A3/1! Ab3/.5 G3/.5 F3/1 | E3/1 Bb2/1 A2/1 C#3/1')),
 'k1': ('C', 'pedal', dict(
    cello='D3/4 | C#3/4 | C3/4 | B2/4 | Bb2/4 | G2/4 | E3/4 | C#3/3 -/1', viola='F4/4 | F4/4 | F4/4 | F4/4 | F4/4 | D4/4 | D4/4 | C#4/3 -/1', violin='-/4 | -/4 | A4/4 | A4/4 | A4/4 | Bb4/4 | Bb4/4 | G4/3 -/1',
    horn='-/4 | D3/1! A3/1 Bb3/1 C#4/1 | D4/3! -/1 | -/4 | -/4 | -/4 | -/4 | -/4', harp='D3/.5 A3/.5 C4/.5 E4/.5 F4/.5 A4/.5 C5/1 | -/4 | -/4 | -/4 | Bb2/.5 F3/.5 A3/.5 C4/.5 D4/.5 F4/.5 A4/1 | -/4 | -/4 | -/4',
    vibes='-/4 | -/4 | -/4 | -/2 B5/1 E6/1 | -/4 | -/2 D6/.5 Bb5/.5 A5/1 | -/4 | -/1 E5/.5 G5/.5 Bb5/.5 C#6/.5 E6/1'))}
LEAD = dict(i1='trumpet', i2='clar', a1='trumpet', a2='sax', a3='trumpet', a4='clar', b1='sax', b2='trumpet clar', s1='sax', s2='sax', t1='trumpet', v1='vibes', p1='piano', p2='piano', c1='clar', d1='bass', k1='horn cello')
LV = dict(bass=-19.5, piano=-25.5, brush=-28.5, drums=-30.5, vibes=-27.5, bowed=-33, sax=-22.0, trumpet=-22.0, clar=-23.0, cello=-26, viola=-29, violin=-30, harp=-27, horn=-25, bsst=-25, glock=-33, orch=-30, bongo=-31, snap=-31)
FLOOR = dict(vibes=-24.0, piano=-22.5, bass=-18.0)          # when they lead
WHO = {'snap': 'brush', 'bongo': 'brush', 'drums': 'brush', 'bsst': 'bsn'}


def swing(b):
    q, f = divmod(b, 1.0); return q + (f if min(abs(f - 1 / 3), abs(f - 2 / 3)) < .02 else f * 1.26 if f <= .5 else .63 + (f - .5) * .74)


def parse(s, who):
    o, t = [], 0.
    for k, bar in enumerate(s.split('|')):
        assert abs(t - 4 * k) < 1e-6, (who, k, t)
        for q in bar.split():
            n, d = q.rstrip('!').split('/'); d = float(d)
            if n != '-': o.append((t, mid(n), d, int(q.endswith('!'))))
            t += d
    assert abs(t - 4 * BARS) < 1e-6, (who, t); return o


def chords(f): return [[(k * 4 + (4 / len(c)) * i, 4 / len(c), n) for i, n in enumerate(c)] for k, c in ((k, b.split()) for k, b in enumerate(FORM[f].split('|')))]


def piece(k):
    from band import Part, SR, K, V, C, rnd; import stage
    form, feel, voices = T[k]; seed = sum(map(ord, k)) * 7; rnd.seed(seed); r = np.random.default_rng(seed); X = {}; P = lambda n: X.setdefault(n, Part('bsst' if n == 'bsst' else n, DUR)); DR = K + 'karoryfer.swirly-drums/Samples/'
    ph = r.uniform(0, 6.28, 3); dr = lambda t: .008 * float(np.sin(t * .8 + ph[0]) + .6 * np.sin(t * 2.0 + ph[1]) + .4 * np.sin(t * 4.1 + ph[2])); LATE = dict(bass=-5, brush=4, drums=5, piano=11, vibes=9, sax=22, trumpet=17, clar=15, bsst=6, horn=20, bongo=3)
    at = lambda b, n: PRE + swing(b) * B + dr(b * B) + LATE.get(n, 8) / 1000; H = chords(form); F = [c for h in H for c in h]
    # ---- the bass
    if 'bass' not in voices:
        b = P('bass'); near = lambda pc, x, lo=28, hi=48: min((m for m in range(lo, hi + 1) if m % 12 == pc % 12), key=lambda m: abs(m - x)); last = 38
        if feel == 'riff':
            for q in range(0, 32, 8):
                for p, n, d, v in ((0, 38, 1.4, .62), (1.5, 45, .45, .46), (2, 48, .95, .52), (3, 47, .9, .48), (4, 46, 1.4, .60), (5.5, 41, .45, .44), (6, 45, .95, .55), (7, 37, .9, .50)): b.note(at(q + p, 'bass'), n, d * B, v, rel=.09)
        elif feel == 'tiptoe': [b.note(at(q, 'bass'), n, .55 * B, .46, rel=.06) for q in range(0, 32, 2) for n in [near([c for c in F if c[0] <= q][-1][2] and CH[[c for c in F if c[0] <= q][-1][2]][0] + (7 if q % 4 == 2 and len(H[q // 4]) == 1 else 0), 40)]]
        else:
            for i, (q, d, n) in enumerate(F):
                root, st, _ = CH[n]; nx = CH[F[(i + 1) % len(F)][2]][0]; a = near(root, last if i else 38); steps = [near(root + s, a, 28, 50) for s in st[1:]]; to = near(nx, a)
                if feel == 'pedal': b.note(at(q, 'bass'), near(38 if q < 16 else root, 38), d * B * .98, .44, rel=.3); continue
                if feel == 'two' or d < 3 and feel != 'walk':
                    b.note(at(q, 'bass'), a, min(d, 2) * B * .98, .60, rel=.1)
                    if d > 2: m = near(root + st[2], a, 28, 50); b.note(at(q + 2, 'bass'), m, 1.94 * B, .52, rel=.1); last = m
                    else: last = a
                    if r.random() < .5: b.note(at(q + d - .5, 'bass'), to + (1 if r.random() < .5 else -1), .32 * B, .30, rel=.05)
                else:
                    app = to + int(r.choice([-1, 1, 2 if r.random() < .3 else -1])); w = [a, app] if d < 3 else [a, int(r.choice(steps[:2])), steps[1] if r.random() < .5 else steps[2], app]
                    if len(w) == 4 and w[2] == w[1]: w[2] = near(root + 12 if a < 38 else root, w[1] + 3, 28, 50)
                    for j, m in enumerate(w): b.note(at(q + j, 'bass'), int(m), 1.0 * B, (.62, .50, .56, .50)[j], rel=.08); last = int(m)
                    if r.random() < .22: b.note(at(q + d - .5, 'bass'), w[-1], .25 * B, .26, rel=.04)
    # ---- the brushes, the cymbals
    br, dm = P('brush'), P('drums'); quiet = feel in ('pedal', 'solo', 'tiptoe')
    for q in range(32):
        t = at(q, 'brush')
        if feel == 'riff' and q < 8: pass
        elif not (feel == 'pedal' and q % 2) and feel != 'tiptoe': br.hit(t, DR + f'snare_stir/stir_dl{1 + q % 4}_rr*.wav', .9, .28 if q % 2 else .40, d=B * (2.05 if feel == 'pedal' else 1.05), off=.8 + .7 * ((q * 3 + seed) % 5), at=.08, rel=.16)
        if q % 2 and feel not in ('pedal', 'tiptoe') and not (feel == 'riff' and q < 4): br.hit(t, DR + 'snare_main/snare_hit_vl*_top.wav', .16 if quiet else .20, .34 if quiet else .42, cut=5200); dm.hit(at(q, 'drums'), DR + 'hat_foot/hh_foot_*.wav', .30, .5, cut=7000)
        if q % 2 and feel in ('two', 'walk', 'riff') and r.random() < .5: br.hit(at(q + .5, 'brush'), DR + 'snare_main/snare_hit_vl*_top.wav', .08, .24, cut=4200)
        if feel == 'walk':
            dm.hit(at(q, 'drums'), DR + 'ride/ride_*.wav', .16 if q % 2 else .12, .40, d=1.4, rel=.5, cut=7500)
            if q % 2: dm.hit(at(q + .5, 'drums'), DR + 'ride/ride_*.wav', .08, .26, d=1.0, rel=.4, cut=6500)
    if feel in ('two', 'walk'): [br.hit(at(30.5 + .5 * j, 'brush') - (.10 if j == 2 else 0), DR + 'snare_main/snare_hit_vl*_top.wav', .12 + .05 * j, .38, cut=4800) for j in range(3)]
    if feel == 'tiptoe':
        bo = P('bongo')
        for q in range(32):
            if q % 2: snap(P('snap'), at(q, 'bongo'), r)
            if q % 4 == 3: bo.hit(at(q + .5, 'bongo'), DR + 'lbongo/lbongo_*.wav', .3, .7)
            if q % 8 == 6: bo.hit(at(q, 'bongo'), DR + 'hbongo/hbongo_*.wav', .3, .6); bo.hit(at(q + .5, 'bongo'), DR + 'hbongo/hbongo_*.wav', .22, .5)
            q % 2 and dm.hit(at(q, 'drums'), DR + 'hat_foot/hh_foot_*.wav', .3, .4, cut=7000)
    if k in ('a1', 'k1', 'b2', 's1', 'a4'): P('orch').hit(at(0, 'drums'), DR + 'crash/crash_vl*.wav', .22, .4, d=2.6, rel=1.0, cut=6000)
    # ---- the piano's hand under the others
    if feel not in ('pedal',):
        p = P('piano'); solo = 'piano' in voices
        for h in H:
            for q, d, n in h:
                v = CH[n][2]; v = v[:2] if solo else v
                L = ([(0, .5)] if d < 3 else [(0, .8), (2.5, .4)][:1 + (r.random() < .5)]) if solo else [(0, 1.7)] if d < 3 else [[(0, 3.2)], [(0, .35), (1.5, 2.0)], [(1.5, 1.2)], [(.5, .3), (2, 1.6)], [(0, 1.2), (2.5, 1.1)]][int(r.integers(5))]
                if feel == 'solo': L = [(1.0, .25)] if r.random() < .6 else []
                if feel == 'riff': L = [(1.0, .3), (2.5, .3)] if d > 3 else [(.5, .8)]
                if feel == 'tiptoe': L = [(1.5, .2)] if d > 3 else []
                for a, l in L: p.chord(at(q + a, 'piano'), list(v), l * B, (.30 if solo else .36) * (.92 + .16 * r.random()), .012, rel=.22)
    # ---- the tunes
    for n, s in voices.items():
        N = parse(s, f'{k}:{n}'); x = P(n); lead = n in LEAD[k].split()
        if n in ('sax', 'trumpet', 'clar', 'cello', 'viola', 'violin', 'horn'):
            soft = n in ('cello', 'viola', 'violin') and not lead; g, cur = [], []
            for a in N:
                if cur and a[0] - (cur[-1][0] + cur[-1][2]) > .01: g.append(cur); cur = []
                cur.append(a)
            cur and g.append(cur)
            for c in g:
                L = [(at(a, n), m, ((swing(a + d) - swing(a)) * B) * (1.0 if j < len(c) - 1 else .93), acc) for j, (a, m, d, acc) in enumerate(c)]
                if soft or n in ('cello', 'horn'): x.line(L, .42 if soft else .52, breath=0, scoop=.1, slur=.16, vib=16, rel=.4)
                else: x.line(L, dict(sax=.58, trumpet=.50, clar=.50)[n] * (1 if lead else .85), breath=dict(sax=1.1, trumpet=.9, clar=.7)[n], scoop=dict(sax=.7, trumpet=.8, clar=.4)[n], vib=26 if n != 'clar' else 14, fall=.25 if n == 'sax' and r.random() < .3 else 0)
        elif n == 'bass':
            for a, m, d, acc in N: x.note(at(a, n), m, d * B * .98, .60 + .10 * acc, bend=-.4 if d >= 1 and r.random() < .3 else 0, vib=10 if d >= 1.5 else 0, rel=.10)
        elif n == 'piano':
            for j, (a, m, d, acc) in enumerate(N): x.note(at(a, n), m, d * B * (1.02 if d < 1 else .95), .48 + .14 * acc + .05 * r.standard_normal(), rel=.18); (acc and d >= 1) and x.note(at(a, n) - .055, m - 1, .07, .28, rel=.05)
        else:
            for a, m, d, acc in N: x.note(at(a, n), m, max(d, .9) * B * (1.5 if n in ('vibes', 'glock', 'harp') else .5), .44 + .12 * acc, rel=.5 if n != 'bsst' else .05)
    if feel in ('two', 'pedal') and 'vibes' not in LEAD[k]:          # one long bowed note over every other chord
        bw = P('bowed'); [bw.note(at(q, 'vibes'), m, 7.6 * B, .4, at=.6, rel=1.0) for q, m in ((8, 81 if form == 'A' else 79), (24, 81))]
    N_ = int(DUR * SR); dry, far = np.zeros((N_, 2)), np.zeros((N_, 2)); db = lambda x: 10 ** (x / 20)
    for n, p in X.items():
        x = p.y.astype(np.float64)[:N_]; e = np.sqrt((x[:N_ // 4800 * 4800] ** 2).mean(1).reshape(-1, 4800).mean(1)); on = e[e > max(e.max() * .10, 1e-9)]
        if not len(on): continue
        lv = FLOOR.get(n, LV[n]) if n in LEAD[k].split() else LV[n] - (1.5 if n in ('sax', 'trumpet') else 0); x = x * db(lv) / np.sqrt((on ** 2).mean()); a, b_, f = stage.place(x, WHO.get(n, n)); dry += a + .60 * b_; far += f
    y = dry + .58 * stage.tail(far, (2.0, 1.6, .75), seed=5); t = np.arange(N_) / SR
    y = np.tanh(y * .56 * 1.2) / 1.2; y *= np.clip((DUR - .02 - t) / 1.2, 0, 1)[:, None] ** 1.5; return y, SR, sorted(X)


def snap(P, t, r):
    """two fingers"""
    from band import SR; from scipy.signal import butter, sosfilt
    n = int(.09 * SR); u = np.arange(n) / SR; x = r.standard_normal(n); y = sosfilt(butter(2, [1500, 2900], 'band', fs=SR, output='sos'), x) * np.exp(-u / .008) + .5 * sosfilt(butter(2, [900, 1500], 'band', fs=SR, output='sos'), x) * np.exp(-u / .022); P.add(t, np.stack([y, y], 1).astype(np.float32) * .5)


def lufs(p, extra=()): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', *extra, '-i', str(p), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])


if __name__ == '__main__':
    import soundfile as sf
    if sys.argv[1:2] == ['encode']: import suite_encode
    else:
        for k in sys.argv[1:] or T: y, SR, who = piece(k); sf.write(O / f'{k}.wav', y, SR, subtype='FLOAT'); print(k, who, 'peak', round(float(np.abs(y).max()), 2), 'LUFS', lufs(O / f'{k}.wav', ('-ss', str(PRE), '-t', str(BARS * BR))), flush=True)
