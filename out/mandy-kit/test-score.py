"""The screen test of the band: two bars played the old way (every note on its own, one room for everybody) and the same two bars the new way (band.Part.line, stage.py), then the rest of the piece.
80 to the minute, a bar = 3 s: slow, D minor, brushes.   NXV_WORK=… python3 test-score.py → $NXV_WORK/test.wav
Seconds: 0-6 old way · 6-12 new way · 12-18 the model, before and after · 18-24 the magnifying glass · 24-30 a finger on her lips (at 25.5 everybody stops; at 27, the last chord)"""
import os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]
from band import Part, SR, K, V, W, rnd, room; import stage
from scipy.signal import butter, sosfilt, sosfiltfilt
DUR = 30.6; B = .75; BR = 3.0; N = int(DUR * SR); P = lambda n, **o: Part(n, DUR, **o); DR = K + 'karoryfer.swirly-drums/Samples/'; db = lambda x: 10 ** (x / 20)
# the band breathes together: this slow drift is the same for all; and each has a place of his own around the beat (thousandths of a second)
r0 = np.random.default_rng(8); PH = r0.uniform(0, 6.28, 5); drift = lambda t: .009 * float(np.sin(t * .9 + PH[0]) + .6 * np.sin(t * 2.1 + PH[1]) + .4 * np.sin(t * 4.3 + PH[2])); LATE = dict(bass=-5, brush=4, piano=11, vibes=9, sax=24, trumpet=18, clar=16)
TUNE = [[(.5, 57, .5), (1, 62, 1.5, 1), (2.5, 60, .5), (3, 58, .5), (3.5, 57, .5)], [(4, 55, 1.5), (5.5, 58, .5, 1), (6, 57, .5), (6.5, 52, .5), (7, 53, 1.0)]]
CH = [(38, 45, [53, 57, 59, 64]), (33, 40, [55, 58, 61, 65]), (43, 38, [53, 58, 62, 64]), (33, 39, [55, 59, 61, 65]), (34, 41, [53, 57, 62, 64]), (33, 40, [55, 58, 61, 67]), (38, 45, [53, 57, 61, 64])]
WALK = [(38, 41, 45, 40), (33, 37, 40, 37), (43, 41, 38, 34), (33, 35, 37, 40), (34, 38, 41, 38), (33, 40, 37, 33), (38, 45, 38, 38)]


def rhythm(S, bar, k, new, v=.5, fill=1):
    t0 = bar * BR; w = lambda t, n: t + (drift(t) + LATE[n] / 1000 if new else 0); b, p, br, vb = S['bass'], S['piano'], S['brush'], S['vibes']
    for q, n in enumerate(WALK[k]):
        t = t0 + q * B; b.note(w(t, 'bass'), n, B * (1.02 if new else .92), v * (1.12, .92, 1.04, .88)[q], rel=.09)
        if new and q == 3 and fill: b.note(w(t + B * .66, 'bass'), n + (1 if WALK[(k + 1) % 7][0] > n else -1), B * .3, v * .5, rel=.06)                         # the ghost note that leads to the next bar
        br.hit(w(t, 'brush'), DR + f'snare_stir/stir_dl{1 + q % 4}_rr*.wav', .9, (.30 if q % 2 else .42), d=B * (1.05 if new else .85), off=.8 + .7 * ((q + bar) % 5), at=.08, rel=.16)
        if q % 2: br.hit(w(t, 'brush'), DR + 'snare_main/snare_hit_vl*_top.wav', .20 if new else .28, .42, cut=5200)
        if q % 2: br.hit(w(t + B * (.64 if new else .5), 'brush'), DR + 'snare_main/snare_hit_vl*_top.wav', .10, .26, cut=4200)
    ns = CH[k][2]
    for q, d, g in ((1.0, .9, .40), (2.64 if new else 2.5, 1.1, .34)): p.chord(w(t0 + q * B, 'piano'), ns, d * B, v * g * 2 * (1 if q < 2 else .9), .012 if new else 0, rel=.25)
    vb.note(w(t0 + 3 * B, 'vibes'), ns[-1] + 12, 1.1, .26, rel=.5)


def tune(p, bar, k, new, tr=0, v=.62, **o):
    L = [(bar * BR + (q - 4 * k) * B, n + tr, l * B, (a or [0])[0]) for q, n, l, *a in TUNE[k]] if isinstance(k, int) else [(bar * BR + q * B, n + tr, l * B, (a or [0])[0]) for q, n, l, *a in k]
    if new: p.line([(t + drift(t), n, d, a) for t, n, d, a in L], v, late=LATE[p.n] / 1000, **o)
    else: [p.note(t, n, d * .97, v, bend=.5 if i == 0 else 0, vib=22 if d > .5 else 0, at=.03, rel=.12) for i, (t, n, d, a) in enumerate(L)]


NM = ('bass', 'piano', 'brush', 'vibes', 'sax', 'trumpet', 'clar', 'cello', 'viola', 'harp', 'orch'); PAN = dict(bass=-.1, piano=-.2, vibes=.28, sax=-.15, trumpet=.12, clar=-.12, cello=-.22, viola=.1, harp=-.3); LV = dict(bass=-18.0, piano=-24.5, brush=-27.5, vibes=-27, sax=-20.5, trumpet=-21.5, clar=-23, cello=-24.5, viola=-26, harp=-24, orch=-23)
O, S = ({n: P(n, pan=PAN.get(n, 0) if old else 0) for n in NM} for old in (1, 0))
for bar in (0, 1): rhythm(O, bar, bar, 0); tune(O['sax'], bar, bar, 0)
for bar in (2, 3): rhythm(S, bar, bar - 2, 1)
tune(S['sax'], 2, TUNE[0] + TUNE[1], 1, breath=1.3, scoop=.8, fall=.3)
# bar 4-5 · the model, before and after, a picture every two beats: the trumpet and the sax hand each other the phrase, and the strings come in under them
for i, k in ((4, 4), (5, 5)): rhythm(S, i, k, 1, .56)
tune(S['trumpet'], 4, [(.25, 65, .3), (.55, 67, .3), (.85, 70, 1.6, 1), (2.45, 69, .55), (3.0, 65, .9)], 1, 0, .54, breath=1, scoop=1.0, vib=28)
tune(S['sax'], 5, [(-.4, 57, .4), (0, 61, .9, 1), (.9, 64, .6), (1.5, 62, .5), (2, 58, .5), (2.5, 57, .5), (3, 55, .95)], 1, 0, .64, breath=1.1, scoop=.7, vib=26)
[S[a].line([(12 + drift(12), n0, 3.0, 0), (15, n1, 3.0, 0), (18, n2, 3.0, 0), (21, n3, 3.0, 0)], .42, breath=0, scoop=0, slur=.22, vib=16, rel=.6) for a, n0, n1, n2, n3 in (('cello', 46, 45, 43, 45), ('viola', 58, 55, 58, 55))]
# bar 6-7 · the glass goes up: the clarinet looks for something, one step at a time, from one side to the other; the harp when she winks
for i, k in ((6, 2), (7, 3)): rhythm(S, i, k, 1, .44)
tune(S['clar'], 6, [(.5, 62, .5), (1.0, 58, .5), (1.5, 62, .5), (2.0, 65, 1.1, 1), (3.1, 64, .4), (3.5, 62, .5)], 1, 0, .46, breath=.7, scoop=.4); tune(S['clar'], 7, [(0, 61, .5), (.5, 58, .5), (1, 57, .5), (1.5, 55, .5), (2, 52, .35)], 1, 0, .44, breath=.6, scoop=.3)
wk = 18 + 4.78; [S['vibes'].note(wk + .012 * i, n, 1.2, .5, rel=.4) for i, n in enumerate((67, 73, 76, 81))]; [S['harp'].note(wk + .03 * i, n, .9, .36, rel=.3, hum=.001) for i, n in enumerate((61, 64, 67, 70, 73, 76, 82))]
# bar 8 · two beats, and then her finger is on her lips: nobody plays. On the first beat of bar 9 she lets go: one chord, and the room keeps it
b8 = 24.0; [S['bass'].note(b8 + q * B - .005, n, d, .60, rel=.05) for q, n, d in ((0, 38, .72), (1, 41, .70))]; S['piano'].chord(b8 + B, CH[0][2], .55, .42, .010, rel=.10); [S['brush'].hit(b8 + q * B, DR + f'snare_stir/stir_dl{1 + q}_rr*.wav', .9, .34, d=.70, off=.9, at=.06, rel=.05) for q in (0, 1)]; S['brush'].hit(b8 + B, DR + 'snare_main/snare_hit_vl*_top.wav', .22, .42, cut=5200)
tune(S['sax'], 8, [(0, 57, .5), (.5, 60, .45), (1, 62, .82, 1)], 1, 0, .60, breath=1.1, scoop=.6, rel=.07)
e = 27.0; S['bass'].note(e, 38, 2.9, .62, rel=.4); S['bass'].note(e + .02, 26, 2.9, .42, rel=.4); S['piano'].chord(e + .012, [38, 45] + CH[6][2] + [69, 73], 2.6, .50, .022, rel=.6); S['vibes'].note(e + .34, 81, 2.0, .30, rel=.6); S['vibes'].note(e + .72, 88, 1.8, .24, rel=.6); S['orch'].hit(e, DR + 'crash/crash_vl*.wav', .40, .5, d=2.6, rel=.8)
tune(S['sax'], 9, [(0, 57, .30), (.35, 61, .35), (.75, 64, 2.6, 1)], 1, 0, .46, breath=1.0, scoop=.5, vib=26, fall=.3); S['cello'].line([(e, 50, 2.8, 0)], .40, breath=0, scoop=0, vib=16, rel=.6); S['viola'].line([(e, 57, 2.8, 0)], .40, breath=0, scoop=0, vib=16, rel=.6)

def level(X):
    o = {}
    for n in NM:
        x = X[n].y.astype(np.float64)[:N]; b = np.sqrt((x[:N // 4800 * 4800] ** 2).mean(1).reshape(-1, 4800).mean(1)); on = b[b > max(b.max() * .10, 1e-9)]; o[n] = x * db(LV[n]) / np.sqrt((on ** 2).mean()) if len(on) else x
    return o


o, s = level(O), level(S); old = sum(o.values()); snd = sum(o[n] * dict(bass=.05, piano=.26, brush=.18, vibes=.42, sax=.38).get(n, .3) for n in NM); old = old + .75 * room(snd, 1.15) + .5 * room(snd, 2.3, seed=9)
dry, far = np.zeros((N, 2)), np.zeros((N, 2))
for n in NM:
    a, e, f = stage.place(s[n], n); dry += a + .62 * e; far += f
new = dry + .62 * stage.tail(far, (2.1, 1.7, .75)); LO = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean())); print('old', round(LO(old, .2, 5.8), 1), 'new', round(LO(new, 6.2, 11.8), 1))
old *= db(-23 - LO(old, .2, 5.8)); new *= db(-23 - LO(new, 6.2, 11.8)); t = np.arange(N) / SR; mu = old * np.clip((6.0 - t) / .03, 0, 1)[:, None] + new * np.clip((t - 5.72) / .02, 0, 1)[:, None]
mu = np.tanh(mu * 1.5) / 1.42
# her two lines, the takes of acting.py
from acting import VO; from scipy.signal import fftconvolve
vo = np.zeros(N); duck = np.zeros(N)
def deess(x, r=.36): h = sosfiltfilt(butter(2, [5500, 14000], 'band', fs=SR, output='sos'), x); q = lambda y, n: np.sqrt(np.convolve(y ** 2, np.ones(n) / n, 'same')); e = q(h, 192); v = q(x - h, 960); L = r * np.sqrt((v[v > v.max() * .15] ** 2).mean()); g = sosfiltfilt(butter(1, 90, fs=SR, output='sos'), np.minimum(1, L / np.maximum(e, 1e-9))); return x - h * (1 - np.clip(g, 0, 1))        # as in mix.py
for h, a, shift, (p0, p1), g in (('danger', 0, 62, VO['danger'][3], .8), ('danger', 6, 62, VO['danger'][3], .8), ('found', 18, 0, VO['found'][3], 1.4)):
    f, _, sh, _ = VO[h]; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/../../assets/vo/en/{f}.bt1.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64); x = np.concatenate([np.zeros(SR), x])[int((1 + p0 - .015) * SR):int((1 + p1 + .06) * SR)].copy(); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-3 * k:] *= np.linspace(1, 0, 3 * k)
    x = sosfilt(butter(2, 85, 'high', fs=SR, output='sos'), x); x += .22 * sosfilt(butter(2, 3000, 'high', fs=SR, output='sos'), x); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')) + 1e-6; x *= (np.maximum(e, .012) / .08) ** -.38; x = deess(x); x *= db(-17.5 + g) / np.sqrt((x[e > e.max() * .15] ** 2).mean()); i = int((a + sh - shift + p0 - .015) * SR); vo[i:i + len(x)] += x; duck[max(0, i - 4800):i + len(x)] = 1
# the "shh": her own, found in four recorded words and held longer (the mean of its spectrum, new phases)
A = 0
for f, a, z in (('3b6aa960', 2.895, 3.045), ('ded8c4be', 9.168, 9.286), ('579ddd04', 1.400, 1.512), ('4b658be2', .622, .733)):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/../../assets/vo/en/{f}.bt1.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)[int(a * SR):int(z * SR)]
    for j in range(0, len(x) - 1024, 256): q = np.abs(np.fft.rfft(x[j:j + 1024] * np.hanning(1024))); A = A + q / np.sqrt((q ** 2).sum())
n = int(.74 * SR); y = np.zeros(n + 2048); r = np.random.default_rng(4)
for j in range(0, n, 256): y[j:j + 1024] += np.fft.irfft(A * r.rayleigh(1, len(A)) * np.exp(1j * r.uniform(0, 6.28, len(A)))) * np.hanning(1024)
u = np.arange(n) / n; y = y[512:512 + n] * np.clip(u / .16, 0, 1) ** 1.4 * np.clip((1 - u) / .55, 0, 1) ** 1.2; y *= db(-25) / np.sqrt((y[n // 5:n // 2] ** 2).mean()); i = int(25.60 * SR); vo[i:i + n] += y
g = sosfiltfilt(butter(1, 3.2, fs=SR, output='sos'), duck); mu *= db(-6 * np.clip(g, 0, 1.3))[:, None]; vs = np.stack([vo, vo], 1); x = mu + vs + .10 * room(vs, .7, seed=5); x *= np.clip((DUR - .1 - t) / 1.6, 0, 1)[:, None] ** 1.5; x *= .7 / np.abs(x).max()
sf = __import__('soundfile'); sf.write(W + '/test-pre.wav', x, SR, subtype='FLOAT'); sf.write(W + '/test-old.wav', old[:int(6 * SR)], SR); sf.write(W + '/test-new.wav', new[int(5.7 * SR):], SR)
m = lambda p: float(__import__('re').findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1]); G = -14 - m(W + '/test-pre.wav')
for _ in range(4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/test-pre.wav', '-af', f'volume={G:.2f}dB,acompressor=threshold=0.35:ratio=2:attack=12:release=160:makeup=1,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', W + '/test.wav'], check=True); I = m(W + '/test.wav'); G += -14 - I
    if abs(I + 14) < .15: break
print(I, 'LUFS')
