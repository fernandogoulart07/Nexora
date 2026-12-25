#!/usr/bin/env python3
"""The music of the video: original and calm, 60 BPM (a step every two beats of the film, b = half a second). D major; soft piano, warm strings, a low sine, no drums.
The five notes of NEXORA (A D E F# A) open and close it. When the light of $OVRD goes out (44) the band leaves and one note stays.   python3 score.py → audio/mix.wav (48 kHz, -16 LUFS)
The small kit (buses, filters, FluidSynth player) is the one of out/scan-day-video/score.py."""
import os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = HERE + '/score.py'
src = open(HERE + '/../scan-day-video/score.py').read(); exec(src[:src.index("C = Q['cues']")])          # same kit; reads this folder's cues.json
pn_, st_, lo, fx = [], [], bus(), bus()
CH = {'D': (38, (57, 62, 66, 69), (74, 76)), 'D/F#': (42, (57, 62, 66, 69), (74, 78)), 'Bm': (35, (59, 62, 66, 69), (74, 78)), 'G': (43, (59, 62, 66, 69), (74, 78)), 'A': (45, (57, 62, 64, 69), (73, 76)), 'Em': (40, (59, 62, 66, 67), (71, 74)), 'Gm': (43, (58, 62, 65, 69), (74, 77))}
def note(b, m, d, v): pn_.append((b * B, m, d * B, v))
def low(b, m, d, g=.30):
    t = T(d * B); f = hz(m if m > 33 else m + 12); e = np.minimum(1, t / .35) * np.minimum(1, np.maximum(0, d * B - t) / .7); put(lo, b * B, (np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t)) * e, g)
def strings(b, name, d, v=46, up=0):
    r, ch, top = CH[name]
    for i, m in enumerate(ch): st_.append((b * B + .02 * i, m + up, d * B + .5, v))
def arp(b, name, d, v=50, dens=1.):          # broken chord, one note per beat of the film, leaning on the first
    r, ch, top = CH[name]; seq = [ch[0], ch[1], ch[2], ch[3], ch[2], ch[3], ch[1], ch[2]]; note(b, r + 12, d, v + 4); note(b, r + 19, d, v - 8)
    for k in range(int(d * dens)):
        q = k / dens
        if k: note(b + q + .012 * np.sin(k * 5), seq[k % 8], min(4, d - q + 1), v - 10 + (6 if k % 4 == 0 else 0) + int(3 * np.sin(k * 2.3)))
def motif(b, st=1., o=0, v=62, last=5):
    for i, m in enumerate((69, 74, 76, 78, 81)): note(b + i * st, m + o, last if i == 4 else st * 2, v + i * 2)
# 0 Mandy · the motif over one chord, from the first frame
strings(0, 'D', 8, 40); low(0, 38, 8, .22); motif(0, 1., 0, 64, 4); note(0, 50, 8, 52); note(0, 57, 8, 44)
for b, n in ((4, 'G'),): note(b, 43, 4, 48); note(b + 2, 59, 3, 40); note(b + 3, 62, 3, 40)
# 8 the list · 16 the best: it opens · 24 the worst: minor, softer
for b, n, d, v, s in ((8, 'Bm', 4, 50, 44), (12, 'G', 4, 50, 46), (16, 'D', 4, 54, 50), (20, 'G', 4, 54, 52), (24, 'Bm', 4, 48, 46), (28, 'Em', 4, 46, 44)): arp(b, n, d, v); strings(b, n, d, s); low(b, CH[n][0], d)
for b, m in ((8.0, 78), (10, 76), (12, 74), (14, 71)): note(b, m, 3, 58)
for i, b in enumerate((17.6, 18.7, 19.8)): note(b, (78, 81, 86)[i], 4, 62 + 3 * i)          # each of the best: a step up
for i, b in enumerate((25.2, 26.3, 27.4)): note(b, (78, 74, 71)[i], 4, 58 - 2 * i)          # each of the worst: a step down
for i in range(10): note(10 + i * .32, (74, 76, 78, 81, 83, 86, 88, 90, 93, 95)[i], 1.6, 34 + i)          # the ten light up
# 32 Overdrive: slow, few notes · 36 the X · 40 the website · 44 the light goes out
for b, n, d in ((32, 'G', 4), (36, 'Bm', 4), (40, 'Em', 4)): strings(b, n, d, 44); low(b, CH[n][0], d, .32); note(b, CH[n][0] + 12, 4, 50); note(b + 1, CH[n][1][1], 3, 40); note(b + 2, CH[n][1][2], 3, 42); note(b + 3, CH[n][1][3], 3, 40)
for b, m in ((32.6, 81), (34, 78), (36.2, 78), (37.8, 74), (40.2, 74), (41.8, 71)): note(b, m, 4, 58)
t = T(3.2); put(fx, 44 * B, np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t / .12)))) * np.exp(-t / .75) * np.minimum(1, t / .02), .42)          # one soft low breath
note(44.1, 47, 7, 46); note(44.1, 66, 7, 50); note(46, 62, 5, 40)
strings(48, 'Gm', 4, 38); low(48, 43, 4, .24); note(48.2, 74, 3, 54); note(49.7, 70, 3, 48); note(50.7, 69, 3, 46)
# 52 the flag · 60 from now on: it opens again · 68 NEXORA
for b, n, d, v, s in ((52, 'Bm', 4, 48, 46), (56, 'G', 4, 50, 48), (60, 'D/F#', 4, 54, 52), (64, 'G', 2, 54, 54), (66, 'A', 2, 54, 54)): arp(b, n, d, v); strings(b, n, d, s); low(b, CH[n][0], d)
for b, m in ((52.6, 78), (54.4, 74), (56.4, 76), (58, 74), (60.6, 78), (62.2, 81), (64, 83), (66, 81)): note(b, m, 3.5, 60)
strings(68, 'D', 11, 50); strings(68, 'D', 11, 34, 12); low(68, 38, 11, .30); note(68, 50, 11, 54); note(68, 57, 11, 46); motif(69, 1., 0, 62, 8); note(76, 86, 5, 44); note(76, 78, 5, 40)
piano = play(pn_, 0, .9); warm = play(st_, 48, .8); warm = filt(warm, 'low', 2600); piano = filt(piano, 'low', 7800)
n = int(4.2 * SR); t = np.arange(n) / SR; ir = rng.normal(size=(n, 2)) * np.exp(-t / .95)[:, None]; ir = filt(filt(ir, 'high', 220), 'low', 4800); ir[:int(.024 * SR)] *= 0; ir /= np.sqrt((ir ** 2).sum(0)).max()
rev = np.stack([fftconvolve(piano[:, c] * .55 + warm[:, c] * .4 + fx[:, c] * .3, ir[:, c])[:N] for c in (0, 1)], 1)
lv = lambda x: x / max(1e-9, np.sqrt((x ** 2).mean())); mix = lv(piano) * .095 + lv(warm) * .060 + lo * .16 + fx * .35 + lv(rev) * .050; mix = filt(mix, 'high', 32); mix = mix[:int(Q['end'] * B * SR)]
f = int(1.8 * SR); mix[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; f = int(.012 * SR); mix[:f] *= np.linspace(0, 1, f)[:, None]; mix *= .7 / np.abs(mix).max(); A = HERE + '/audio'; sf.write(A + '/pre.wav', mix, SR, 'PCM_24')
def meas(p): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; g = lambda k: float(e.split(k)[1].split()[0]); return g('I:'), g('Peak:')
g = -16 - meas(A + '/pre.wav')[0]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/pre.wav', '-af', f'volume={g}dB,alimiter=limit=0.84:attack=8:release=160:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); os.remove(A + '/pre.wav'); print(f'{len(mix) / SR:.2f}s', meas(A + '/mix.wav'))
