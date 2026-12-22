"""The music of EIGHTEEN SECONDS: the tune of MANDY FILES (scripts/mandy_files_sound.js, D minor, original) written again for a real band:
upright bass, brushes, piano, vibraphone, harmon mute trumpet, tenor sax, strings and brass. 120 to the minute, so that every second of the
clock is two beats. Sampled instruments: MuseScore_General (MIT licence), played by FluidSynth. Each part is a stem; mix.py puts them together.
    NXV_MODELS=… NXV_WORK=… python3 score.py"""
import os, random, subprocess, sys
import mido
M, W = os.environ['NXV_MODELS'], os.environ['NXV_WORK'] + '/stems'; os.makedirs(W, exist_ok=True)
B, TPB = .5, 960; rnd = random.Random(18)
T = {}                                                                      # part -> events (second, order, message)
PROG = {'bass': (0, 32), 'piano': (0, 0), 'vibes': (0, 11), 'horn': (0, 59), 'sax': (0, 66), 'pizz': (0, 45), 'trem': (0, 44), 'str': (0, 48), 'brass': (0, 61), 'bones': (0, 57), 'timp': (0, 47),
        'brush': (128, 40), 'jazz': (128, 32), 'orch': (128, 48)}


def ev(p, t, *m): T.setdefault(p, []).append((max(0, t), len(T.get(p, [])), mido.Message(*m[:1], channel=9 if PROG[p][0] == 128 else 0, **m[1])))
def note(p, beat, n, ln, v, hum=.007):
    t = beat * B + rnd.gauss(0, hum); v = int(max(1, min(127, v + rnd.gauss(0, 4))))
    ev(p, t, 'note_on', dict(note=n, velocity=v)); ev(p, t + ln * B, 'note_off', dict(note=n, velocity=0))
sw = lambda b: int(b) + (.655 if abs(b % 1 - .5) < .01 else b % 1)              # swung eighths
def chord(p, beat, ns, ln, v, roll=.0):
    for i, n in enumerate(ns): note(p, beat + i * roll, n, ln - i * roll, v, .004)


def line(p, bar, P, v=88, scoop=0, vib=1, sub=16):
    """P: (sixteenth, note, length in sixteenths). A wind player: leans into the note, swells, and lets the vibrato come late."""
    for i, (k, n, l) in enumerate(P):
        b = bar * 4 + sw(k / 4); t = b * B + rnd.gauss(0, .006) + .012; d = l / 4 * B * .97
        if scoop:
            for j in range(9): ev(p, t - .012 + j * .012, 'pitchwheel', dict(pitch=int(-scoop * (1 - j / 8) ** 1.6)))
        for j in range(int(d / .03) + 1):
            x = j * .03 / max(d, .06); swell = .74 + .34 * min(1, x * 2.6) - .30 * max(0, x - .55) / .45
            ev(p, t + j * .03, 'control_change', dict(control=11, value=int(max(20, min(127, 118 * swell)))))
            if vib and d > .4: ev(p, t + j * .03, 'control_change', dict(control=1, value=int(62 * vib * max(0, min(1, (j * .03 - .24) / .35)))))
        ev(p, t, 'note_on', dict(note=n, velocity=int(v + rnd.gauss(0, 3)))); ev(p, t + d, 'note_off', dict(note=n, velocity=0)); ev(p, t + d, 'control_change', dict(control=1, value=0))


def walk(bar, ns, v=92, ghost=.25):
    for i, n in enumerate(ns):
        note('bass', bar * 4 + i - .012, n, .93, v + (6 if i % 2 == 0 else 0))
        if rnd.random() < ghost: note('bass', bar * 4 + i + .655, n if rnd.random() < .6 else n - 12 if n > 45 else n, .22, v - 38)
def brushes(bar, v=70, hat=1, ride=0):
    for q in range(4):
        b = bar * 4 + q
        note('brush', b, 40, .9, v * (.72 if q % 2 == 0 else .86)); q % 2 and note('brush', b, 38, .3, v * .8)
        q % 2 and note('brush', b + .655, 38, .2, v * .38)
        if hat and q % 2: note('brush', b, 44, .2, v * .7)
        if ride: note('brush', b, 51, .8, v * .62); q % 2 and note('brush', b + .655, 51, .5, v * .46)
def ride(bar, v=78):
    for q in range(4):
        b = bar * 4 + q; note('jazz', b, 51, .9, v * (1 if q % 2 else .82)); q % 2 and note('jazz', b + .655, 51, .5, v * .66)
        q % 2 and note('jazz', b, 44, .2, v * .8); note('jazz', b, 36, .3, v * .38); q % 2 and note('jazz', b, 38, .3, v * .5)


# voicings (left hand on the bass player, the piano plays the colours)
Dm9, DmM, Gm9, C13, Bb, Em, A7, Dm69 = [53, 57, 60, 64], [53, 57, 61, 64], [53, 57, 58, 62], [52, 57, 58, 62], [50, 53, 57, 60], [50, 55, 58, 62], [49, 55, 58, 65], [53, 59, 64, 69]

# 0-4 s · LOW LIGHTS, SLOW BASS: the bass alone, a lamp of a chord, the brush going round
chord('piano', 0, [26, 38, 50, 57, 61, 64], 7.5, 46, .035); note('bass', 0, 38, 2.6, 84); note('bass', 3, 41, .9, 70); note('bass', 3.655, 40, .4, 58)
note('bass', 4, 33, 2.4, 88); note('bass', 6.655, 36, .35, 60); note('bass', 7, 37, .9, 84); chord('vibes', 4, [57, 61, 64, 69], 3.8, 38, .06)
for q in range(8): note('brush', q, 40, .95, 34 + q * 2.4)
[note('brush', 7 + k / 3, 38, .2, 44 + 18 * k) for k in range(3)]; note('orch', 5.4, 49, 3, 26)
chord('trem', 4, [50, 57, 61], 4, 44)

# 4-8 s · the title: the whole band, and the tune
for b, v in ((8, 116), (10.655, 84), (14.655, 100)): chord('brass', b, [50, 53, 57, 59, 64] if b < 14 else [49, 55, 58, 61, 65], .5 if b > 8 else 1.6, v); chord('bones', b, [38, 45], .5 if b > 8 else 1.6, v - 10)
note('jazz', 8, 49, 5, 104); note('jazz', 8, 36, .5, 120); note('timp', 8, 38, 2, 104); note('jazz', 14.655, 49, 2, 84); note('jazz', 14.655, 36, .4, 100)
walk(2, [38, 45, 48, 45], 100); walk(3, [38, 41, 45, 44], 100); ride(2); ride(3); chord('piano', 8, Dm9, 2, 78); chord('piano', 10.655, Dm9, .4, 66); chord('piano', 12, DmM, 1.4, 66)
line('horn', 2, [(4, 69, 3), (8, 72, 5), (14, 71, 2)], 104, 2600); line('horn', 3, [(0, 69, 9)], 100, 1400)
[note('jazz', 15 + k / 3, [48, 45, 41][k], .3, 78 + 8 * k) for k in range(3)]

# 8-12 s · she opens the file: bass and brushes, the typewriter keeps time (mix.py), the vibes answer the tune
walk(4, [43, 46, 50, 46], 86); walk(5, [36, 40, 43, 37], 88); brushes(4, 66); brushes(5, 74)
chord('piano', 16, Gm9, 1.6, 50); chord('piano', 18.655, Gm9, .35, 44); chord('piano', 20, C13, 1.2, 52); chord('piano', 22.655, [49, 55, 58, 64], .5, 58)
for k, n, l in ((4, 67, 3), (8, 70, 5), (14, 69, 2)): note('vibes', 16 + sw(k / 4), n + 12, l / 4 + 1, 42)
for k, n, l in ((0, 64, 8), (10, 62, 2), (12, 60, 3)): note('vibes', 20 + sw(k / 4), n + 12, l / 4 + 1, 60)

# 12-30 s · the eighteen seconds. One figure turns like the hand of the clock; every two bars someone else comes in.
FIG = [(0, 38), (.655, 50), (1, 41), (1.655, 50), (2, 44), (2.655, 50), (3, 41), (3.655, 49)]
for bar in range(6, 13):
    up = {6: 0, 7: 0, 8: 0, 9: 5, 10: -4, 11: 0, 12: 2}[bar]; pw = {6: 58, 7: 64, 8: 72, 9: 74, 10: 60, 11: 86, 12: 98}[bar]
    if bar != 10:
        for k, n in FIG: note('pizz', bar * 4 + k, n + 12 + up, .3, pw * (1 if k % 1 == 0 else .72))
    for q in (0, 2): note('bass', bar * 4 + q, [38, 41][q // 2] + up - (12 if up > 4 else 0), 1.5, 82 + (bar - 6) * 3) if bar < 10 else None
    if bar in (7, 8, 9): brushes(bar, 50 + 6 * (bar - 7), 1, bar > 7)
chord('piano', 24, [26, 38], 3.6, 62); chord('piano', 28, [26, 38, 44], 3.6, 58)
# the coins: forty-seven of a hundred turn over, one run of the vibes
for i in range(16): note('vibes', 30 + i * .125, [62, 65, 69, 73, 76, 77, 81, 85][i % 8] + (12 if i > 7 else 0) - 12, 1.2, 34 + i * 2)
chord('trem', 32, [50, 57, 62], 4, 50); chord('trem', 36, [50, 55, 62, 67], 4, 58); chord('piano', 32, [38, 53, 57, 61], 3, 56); chord('piano', 36, [43, 53, 58, 62], 3, 60)
line('horn', 9, [(4, 81, 3), (8, 82, 6), (14, 81, 2)], 70, 1800)
# the neon: for two bars it is almost a love song
walk(10, [46, 45, 43, 41], 78, .1); brushes(10, 60); chord('piano', 40, [50, 53, 57, 60, 64], 3.4, 60, .03); chord('vibes', 40.1, [65, 69, 72, 76], 3.6, 46, .1)
line('sax', 10, [(0, 65, 3), (3, 69, 2), (5, 72, 5), (10, 76, 3), (13, 74, 3)], 84, 1500)
# reach for the wallet: everything climbs by half steps
for q in range(8): note('bass', 44 + q, 38 + q, .9, 88 + q * 4); chord('trem', 44 + q, [50 + q, 56 + q, 62 + q], 1, 56 + q * 7); note('jazz', 44 + q, 41 if q % 2 else 45, .3, 48 + q * 7); note('jazz', 44 + q + .655, 45, .2, 34 + q * 6)
for q in range(2, 8): note('jazz', 44 + q, 51, .8, 40 + q * 8)
line('horn', 11, [(8, 74, 7)], 66, 900); line('horn', 12, [(0, 77, 7), (8, 80, 7)], 88, 900)
for k in range(4): note('orch', 48 + k, 49, 2, 22 + k * 14)
# 26-29.9: nothing but the clock and a heart
for b in (52, 54, 56, 58): note('timp', b + .02, 38, .8, 46); note('timp', b + .36, 38, .6, 32)
chord('trem', 52, [76, 77], 7.7, 34)
S = 59.8                                                                    # the sale: 17.9 s after the launch
chord('brass', S, [38, 44, 50, 53, 56, 61], 2.2, 124); chord('bones', S, [26, 32, 38, 44], 2.6, 122); note('timp', S, 38, 3, 124); note('orch', S, 49, 8, 118); note('orch', S, 36, 2, 124); note('jazz', S, 36, 1, 124)
chord('piano', S, [21, 26, 32, 38, 44, 50, 56], 7, 112); chord('str', S, [50, 56, 62, 68], 3, 100)

# 30-34 s · what is left: a low string and the bass coming back
chord('trem', 61.5, [38, 45], 6.4, 46); note('bass', 64, 38, 1.8, 74); note('bass', 66, 44, .9, 80); note('bass', 67, 45, .5, 88); note('bass', 67.655, 37, .3, 84)
chord('piano', 64, [50, 56, 61, 65], 3, 48, .05); [note('jazz', 66 + k / 3, [38, 38, 38, 48, 45, 41][k], .3, 52 + 11 * k) for k in range(6)]

# 34-40 s · the name again and again: the band swings
walk(17, [38, 41, 45, 48], 108); walk(18, [43, 46, 50, 46], 108); walk(19, [40, 43, 45, 37], 110)
for b in (17, 18, 19): ride(b, 92)
line('horn', 17, [(4, 69, 3), (8, 72, 5), (14, 71, 2)], 114, 2600); line('horn', 18, [(0, 69, 3), (4, 67, 3), (8, 70, 5), (14, 69, 2)], 112, 1800); line('horn', 19, [(0, 70, 3), (4, 74, 3), (8, 73, 3), (12, 69, 4)], 116, 2000)
line('sax', 17, [(4, 65, 3), (8, 69, 5), (14, 67, 2)], 86, 900, .6); line('sax', 18, [(0, 65, 3), (4, 62, 3), (8, 67, 5), (14, 65, 2)], 86, 900, .6); line('sax', 19, [(0, 67, 3), (4, 70, 3), (8, 70, 3), (12, 65, 4)], 90, 900, .6)
for b, c, v in ((68, [50, 53, 57, 59, 64], 112), (69.655, [50, 53, 57, 60, 64], 90), (72, [50, 53, 58, 62, 65], 108), (73.655, [50, 53, 58, 62, 65], 90), (76, [50, 55, 58, 64], 108), (77.655, [50, 55, 58, 64], 92), (78, [49, 55, 58, 61, 65], 104), (79.655, [49, 55, 58, 61, 67], 112)):
    chord('brass', b, c, .42, v); chord('piano', b, [n for n in c if n < 65], .5, v - 24); note('jazz', b, 38, .3, v - 22)
for b in (68, 72, 76): note('jazz', b, 49, 3, 88); note('jazz', b, 36, .4, 108); chord('bones', b, [38 if b == 68 else 43 if b == 72 else 40], .8, 100)

# 40-46 s · she tells you what to look at: half the speed, a warm chord under the voice
note('jazz', 80, 49, 4, 62); note('bass', 80, 46, 3.2, 84); note('bass', 83.655, 46, .3, 60); note('bass', 84, 45, 2.4, 82); note('bass', 86.655, 43, .3, 66); note('bass', 87, 37, .9, 80)
chord('piano', 80, [50, 53, 57, 60, 64], 3.6, 54, .05); chord('piano', 84, [49, 55, 58, 61, 65], 3.4, 54, .05); chord('str', 80, [53, 57, 62, 65], 4, 46); chord('str', 84, [55, 58, 61, 65], 4, 48)
for q in range(8, 24): note('brush', 72 + q, 40, .95, 44); (q % 2) and note('brush', 72 + q, 38, .2, 30)
line('horn', 21, [(8, 76, 3), (11, 74, 2), (13, 73, 3)], 78, 1500)
note('bass', 88, 38, 2.4, 84); note('bass', 90.655, 45, .3, 60); note('bass', 91, 41, .9, 76); chord('piano', 88, Dm69, 3.2, 50, .06); chord('str', 88, [53, 57, 59, 64], 4, 42)
# 46-50 s · the wink, the hat comes down, the light goes out
chord('vibes', 92.6, [76, 81, 88], 3, 62, .09); note('bass', 92, 43, .9, 78); note('bass', 93, 41, .9, 76); note('bass', 94, 40, .9, 78); note('bass', 95, 37, .9, 82)
line('horn', 23, [(6, 69, 2), (8, 68, 2), (10, 65, 2), (12, 64, 2), (14, 61, 2)], 82, 900)
chord('piano', 96, [26, 38, 53, 59, 64, 69], 6, 60, .06); note('bass', 96, 38, 4, 92); chord('vibes', 96.3, [65, 69, 76, 83], 5, 46, .12); line('horn', 24, [(0, 62, 9)], 76, 1600); chord('brass', 96, [50, 57, 59, 64], .3, 50); note('brush', 96, 49, 4, 52); note('brush', 96, 36, .5, 80)

for p, E in T.items():
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000)); ch = 9 if PROG[p][0] == 128 else 0
    if ch == 0: tr.append(mido.Message('control_change', channel=0, control=0, value=PROG[p][0]))
    tr.append(mido.Message('program_change', channel=ch, program=PROG[p][1])); last = 0
    for t, _, m in sorted(E, key=lambda e: (e[0], e[1])): k = int(round(t * 2 * TPB)); m.time = k - last; last = k; tr.append(m)
    tr.append(mido.MetaMessage('end_of_track', time=TPB * 6)); mid.save(f'{W}/{p}.mid')
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.7', '-R', '0', '-C', '0', '-r', '48000', '-O', 'float', '-T', 'wav', '-F', f'{W}/{p}.wav', '-o', 'synth.dynamic-sample-loading=1', '-o', 'synth.polyphony=512', f'{M}/MuseScore_General.sf3', f'{W}/{p}.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print({p: len(E) for p, E in T.items()})
