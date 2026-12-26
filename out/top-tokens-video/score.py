"""The music of the film, written here (nothing sampled): 120 BPM, A minor, kick on every beat from the drop. → audio/mix.wav
A two-bar break before the hero token (heartbeats, then a roll and a riser), and the biggest hit when it lands. The sections are the ones of cues.json, so the picture and the sound share one grid.   python3 score.py"""
import json, os, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(HERE + '/cues.json')); SR = 48000; B = 60 / C['bpm']; END = C['end'] * B; N = int((END + 1.5) * SR)
L = np.zeros(N); R = np.zeros(N); K = np.zeros(N); rng = np.random.default_rng(7)
def put(x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, N - i)]; L[i:i + len(x)] += x * g * (1 - max(0, pan)); R[i:i + len(x)] += x * g * (1 + min(0, pan))
ar = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(): t = ar(.32); return np.sin(2 * np.pi * (48 * t + 55 * .035 * (1 - np.exp(-t / .035)) * 1.9)) * np.exp(-t / .11) + .25 * np.exp(-t / .003) * np.sign(np.sin(900 * t))
def smooth(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def clap(): t = ar(.22); n = rng.standard_normal(len(t)); n = smooth(n, 3) - smooth(n, 40); e = np.exp(-t / .07) + .8 * (np.exp(-((t - .012) / .004) ** 2) + np.exp(-((t - .024) / .004) ** 2)); return n * e * .5
def hat(d=.035): t = ar(d * 5); n = rng.standard_normal(len(t)); return (n - smooth(n, 6)) * np.exp(-t / d) * .35
def tone(m, d, hs, dec, att=.004):
    t = ar(d); return sum(a * np.sin(2 * np.pi * hz(m) * (k + 1) * t + k) for k, a in enumerate(hs)) * np.minimum(1, t / att) * np.exp(-t / dec)
def pad(ms, d):
    t = ar(d); x = sum(np.sin(2 * np.pi * hz(m) * (1 + dt) * t + i) * a for i, m in enumerate(ms) for dt, a in ((-.003, .5), (.003, .5), (1.0, .12)))
    return x * np.minimum(1, t / .6) * np.minimum(1, (d - t) / .5) / len(ms)
def riser(d): t = ar(d); n = rng.standard_normal(len(t)); n = n - smooth(n, 12); return n * (t / d) ** 2.5 * .22 + np.sin(2 * np.pi * (200 * t + 300 * t * t / d)) * (t / d) ** 3 * .08
def crash(): t = ar(1.8); n = rng.standard_normal(len(t)); return (n - smooth(n, 5)) * np.exp(-t / .5) * .3
CH = [[57, 60, 64, 71], [53, 57, 60, 67], [48, 55, 60, 64], [55, 59, 62, 69]]; BASS = [33, 29, 36, 31]      # Am9 · Fmaj9 · C · G6, one bar each
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
S = C['s']; bars = int(C['end'] // 4); duck = np.ones(N)
for bar in range(bars):
    t0 = bar * 4 * B; b0 = bar * 4; ch = CH[bar % 4]; quiet = S['brk'] <= b0 < S['one']; drums = S['drop'] <= b0 < S['out'] and not quiet; soft = b0 < S['drop'] or quiet; big = S['one'] <= b0 < S['out']; fill = b0 + 4 == S['one']
    put(pad(ch, 4 * B + .4), t0, .16 if soft else .2)
    if b0 < S['out'] + 4:
        for k in range(8):                                          # eighth-note arpeggio, echoed
            if soft and k % 2: continue
            x = tone(ch[ARP[k]] + 12, .7, [1, .35, .12, .05], .16); g = .11 if soft else .15
            put(x, t0 + k * B / 2, g, (-.5 if k % 2 else .5)); put(x, t0 + k * B / 2 + .75 * B, g * .35, (.6 if k % 2 else -.6))
    if drums:
        for q in range(4):
            t = t0 + q * B
            if 1:
                i = int(t * SR); k = kick(); K[i:i + len(k)] += k * .95; e = ar(.3); duck[i:i + len(e)] *= 1 - .6 * np.exp(-e / .09)
                put(tone(BASS[bar % 4], B * .9, [1, .5, .2], .22, .02), t + B / 2, .42); put(tone(BASS[bar % 4] + 12, .2, [1, .3], .08), t + B / 2, .12)
            if q % 2: put(clap(), t, .5)
            put(hat(), t + B / 2, .45, .2)
            if big or bar % 2: put(hat(.02), t + B / 4, .2, -.3); put(hat(.02), t + 3 * B / 4, .2, .3)
    if fill:                                                         # the bar before the hero: no kick, a roll that grows with the number on the screen
        for k in range(16): put(clap(), t0 + k * B / 4 if k < 8 else t0 + 2 * B + (k - 8) * B / 4, .08 + .035 * k)
        for k in range(8): put(clap(), t0 + 3 * B + k * B / 8, .3 + .05 * k)
        put(riser(4 * B), t0, 1.5)
    if quiet and not fill:
        for q in (0, 2): put(kick(), t0 + q * B, .5)                 # two slow heartbeats under "One of them / did this."
    put(tone(ch[3] + 12, 1.6, [1, .5, .25, .1, .05], .5), t0, .13 if drums else .09)        # one bell on every downbeat: the cut of the picture
put(riser(4 * B), (S['drop'] - 4) * B, 1.0); put(crash(), S['drop'] * B, .8); put(crash(), S['one'] * B, 1.0); [put(crash(), S[k] * B, .55) for k in ('site', 'page', 'chk', 'close')]; put(crash(), S['out'] * B, .7)
sub = lambda: (lambda t: np.sin(2 * np.pi * (38 * t + 30 * .12 * (1 - np.exp(-t / .12)))) * np.exp(-t / .55))(ar(1.6))
put(sub(), S['one'] * B, .9); put(sub(), S['brk'] * B, .5)
for q in range(4): put(kick(), (S['drop'] - 4 + q) * B, .25 + .12 * q) if q else None                    # heartbeat into the drop
mus = np.stack([L, R]); mus[:, :] *= .5 + .5 * duck; mus += K * .9                                             # everything breathes with the kick
t = np.arange(N) / SR; mus *= np.minimum(1, t / .4) * np.clip((END + 1.2 - t) / 2.2, 0, 1)
mus = np.tanh(mus * 1.5) / 1.5; mus *= .89 / np.abs(mus).max()
w = wave.open(HERE + '/audio/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mus.T * 32767).astype('<i2').tobytes()); w.close()
print('mix.wav', round(END, 1), 's', 'rms', round(float(np.sqrt((mus ** 2).mean())), 3))
