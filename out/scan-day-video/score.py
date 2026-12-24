#!/usr/bin/env python3
"""The music of the video: original, minimal, 120 BPM (a beat = 0.5 s), every hit on the grid of cues.json. The five notes of NEXORA (A D E F A) open and close it.
   python3 score.py → audio/mix.wav (48 kHz, −14 LUFS). Everything is synthesised here, but the piano and the soft mallets (MuseScore General, MIT) and the site's own tick/blip/chime."""
import json, os, subprocess, tempfile, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR, B = 48000, .5; HERE = os.path.dirname(os.path.abspath(__file__)); Q = json.load(open(HERE + '/cues.json')); END = Q['end'] * B + 1.5; N = int(END * SR); rng = np.random.default_rng(7)
A = os.path.join(HERE, 'audio'); os.makedirs(A, exist_ok=True)
def bus(): return np.zeros((N, 2))
def put(b, t, x, g=1., pan=0.):
    i = int(round(t * SR)); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: b[i:i + n] += x[:n] * g
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def T(d): return np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(d=.42, f0=165, f1=46, k=1.): t = T(d); ph = 2 * np.pi * (f1 * t + (f0 - f1) * .030 * (1 - np.exp(-t / .030))); return np.tanh(1.5 * np.sin(ph) * np.exp(-t / .15)) * k + filt(rng.normal(size=len(t)), 'high', 3000) * np.exp(-t / .003) * .10
def snap(): t = T(.22); n = filt(filt(rng.normal(size=len(t)), 'high', 1300), 'low', 5200); e = sum(np.where(t >= o, np.exp(-np.maximum(0, t - o) / w), 0) * a for o, w, a in ((0, .003, .5), (.009, .003, .6), (.019, .028, 1.))); return n * e * .62
def clap(): t = T(.30); n = filt(filt(rng.normal(size=len(t)), 'high', 900), 'low', 7500); e = sum(np.where(t >= o, np.exp(-np.maximum(0, t - o) / w), 0) * a for o, w, a in ((0, .006, .7), (.011, .006, .7), (.023, .06, 1.))); return n * e * .5
def hat(d=.035): t = T(d * 5); return filt(rng.normal(size=len(t)), 'high', 8500, 4) * np.exp(-t / d) * .5
def shaker(): t = T(.08); return filt(rng.normal(size=len(t)), 'band', (5200, 11000)) * np.minimum(1, t / .012) * np.exp(-t / .022) * .5
def tom(f=70, d=.9): t = T(d); return np.sin(2 * np.pi * (f * t + f * .9 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / (d * .28))
def boom(f=38, d=2.6): t = T(d); return np.tanh(1.7 * np.sin(2 * np.pi * (f * t + f * 1.6 * .09 * (1 - np.exp(-t / .09)))) * np.exp(-t / (d * .27))) + filt(rng.normal(size=len(t)), 'low', 420) * np.exp(-t / .10) * .8
def pluck(m, d=.5, br=1.): t = T(d); f = hz(m); return np.sin(2 * np.pi * f * t + br * 1.9 * np.exp(-t / .045) * np.sin(2 * np.pi * 2 * f * t) + .5 * br * np.exp(-t / .012) * np.sin(2 * np.pi * 7 * f * t)) * np.minimum(1, t / .0015) * np.exp(-t / (d * .30)) * np.minimum(1, (d - t) / .02)
def bass(m, d): t = T(d); f = hz(m); e = np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, d - t) / .03) * (.55 + .45 * np.exp(-t / .12)); return np.tanh(1.25 * (np.sin(2 * np.pi * f * t) + .30 * np.sin(4 * np.pi * f * t) + .10 * np.sin(6 * np.pi * f * t))) * e
def pad(ms, d, lo=300, hi=1500, at=.4, rl=.6):
    t = T(d + rl); o = np.zeros((len(t), 2))
    for m in ms:
        for k, c in enumerate((-9, -4, 0, 5, 8)):
            f = hz(m) * 2 ** (c / 1200); s = 2 * ((f * t + rng.random()) % 1) - 1; p = (k - 2) / 2.6; o[:, 0] += s * (1 - p) * .5; o[:, 1] += s * (1 + p) * .5
    a, b = filt(o, 'low', lo, 2), filt(o, 'low', hi, 2); w = np.clip(t / d, 0, 1)[:, None] ** 1.4; e = (np.clip(t / at, 0, 1) * np.clip((d + rl - t) / rl, 0, 1))[:, None]; return (a * (1 - w) + b * w) * e / (len(ms) * 2.4)
def noise(d, up=True, f=(500, 9000)):
    n = rng.normal(size=(int(d * SR), 2)); t = np.linspace(0, 1, len(n)); o = np.zeros_like(n); K = 14
    for i in range(K): c = f[0] * (f[1] / f[0]) ** ((i + .5) / K); w = np.exp(-(((t if up else 1 - t) - (i + .5) / K) * K / 1.5) ** 2); o += filt(n, 'band', (c * .75, min(c * 1.33, 22000))) * w[:, None]
    e = t ** 2.2 if up else np.minimum(1, t / .06) * (1 - t) ** 2; return o * e[:, None]
# ---- played by hand: piano and mallets through FluidSynth
def play(notes, prog, gain=.8):
    import struct
    ev = [];
    for t, m, d, v in notes: ev += [(t, 1, m, v), (t + d, 0, m, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); tk = 960; vl = lambda n: bytes([(n >> 7 & 127) | 128, n & 127]) if n > 127 and n < 16384 else bytes([n]) if n < 128 else bytes([(n >> 14 & 127) | 128, (n >> 7 & 127) | 128, n & 127])
    d = b'\x00\xc0' + bytes([prog]) + b'\x00\xb0\x5b\x00' + b'\x00\xb0\x5d\x00'; last = 0
    for t, on, m, v in ev: k = int(round(t * 2 * tk)); d += vl(k - last) + bytes([0x90 if on else 0x80, m, v]); last = k
    d += b'\x00\xff\x2f\x00'; mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tk) + b'MTrk' + struct.pack('>I', len(d) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + d
    f = tempfile.mktemp('.mid'); open(f, 'wb').write(mid); w = f + '.wav'; subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', str(gain), '-r', str(SR), '-F', w, '/usr/share/sounds/sf3/MuseScore_General.sf3' if os.path.exists('/usr/share/sounds/sf3/MuseScore_General.sf3') else '/usr/share/sounds/sf3/MuseScore_General_Lite.sf3', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(w); os.remove(f); os.remove(w); o = bus(); n = min(N, len(x)); o[:n] = x[:n]; return o
C = Q['cues']; dr, bs, mu, pn, fx, wet = bus(), bus(), bus(), bus(), bus(), bus()
CH = {'Dm': (38, (62, 65, 69, 72, 76)), 'Bb': (34, (62, 65, 69, 70, 77)), 'F': (41, (60, 64, 67, 69, 77)), 'C': (36, (60, 62, 64, 67, 76)), 'Gm': (31, (62, 65, 70, 74, 77)), 'A': (33, (61, 64, 67, 69, 76))}
PR = ['Dm', 'Bb', 'F', 'C']; duck = np.ones(N)
def K(b, g=1.): put(dr, b * B, kick(), .66 * g); i = int(b * B * SR); n = int(.24 * SR); e = 1 - .62 * g * (1 - np.linspace(0, 1, n) ** .7); j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], e[:j - i])
def groove(b0, b1, lv, prog=PR, off=0):          # lv: 1 plucks + soft kick, 2 + bass and snaps, 3 + hats, 4 + claps and stabs
    for b in np.arange(b0, b1, 1.):
        bar = int((b - b0 + off) // 4); r, ch = CH[prog[bar % len(prog)]]; k = int((b - b0) % 4)
        K(b, .62 if lv == 1 else 1.)
        if k in (1, 3): x = snap(); put(dr, b * B, x, .52 if lv < 4 else .42); put(wet, b * B, x, .20); lv >= 4 and (put(dr, b * B, clap(), .46), put(wet, b * B, clap(), .16))
        if lv >= 2:
            for o, d, g in ((.5, .42, 1.), (1.0, .0, 0)) if k != 3 else ((.5, .20, 1.), (.75, .20, .8)): d and put(bs, (b + o) * B, bass(r, d * B), .52 * g)
            if k == 0: put(bs, b * B, bass(r, .40 * B), .36)
        if lv >= 3:
            for o in (0, .25, .5, .75): put(dr, (b + o) * B + (.006 if o in (.25, .75) else 0), shaker(), .20 if o != .5 else .34, .3)
            put(dr, (b + .5) * B, hat(.030), .16, -.2)
        PT = (0, 2, 4, 1, 3, 2, 4, 1); s = int((b - b0) * 2)
        for h in (0, 1):
            m = ch[PT[(s + h) % 8]] + (12 if (s + h) % 8 in (2, 6) else 0); x = pluck(m, .55, .7 if lv < 3 else 1.); p = .5 * (-1) ** (s + h); put(mu, (b + h * .5) * B, x, .185, p); put(wet, (b + h * .5) * B, x, .085, -p); put(mu, (b + h * .5 + .75) * B, x, .030, -p)
        if lv >= 4 and k in (0, 2): put(mu, (b + (.75 if k == 2 else 0)) * B, pad(ch, .16, 900, 3200, .004, .12), .34)
        if k == 0: L = min(4, b1 - b); put(mu, b * B, pad(ch[:4], L * B, 260, 620 + 260 * lv, .25, .5), .40 + .06 * lv)
def hit(b, g=1., big=False): put(fx, b * B, boom(40 if big else 46, 2.8 if big else 1.6), .62 * g); put(wet, b * B, boom(46, 1.), .10 * g); x = clap(); put(fx, b * B, x, .30 * g); put(wet, b * B, x, .34 * g)
def rise(b0, b1, g=.10): put(fx, b0 * B, noise((b1 - b0) * B), g)
def whoosh(b, g=.10, d=.8): put(fx, (b - .10) * B, noise(d * B, False, (300, 6500)), g)
def sfx(n, b, g): x = np.fromfile(f'{A}/sfx/{n}.f32', '<f4').reshape(-1, 2); put(fx, b * B, x, g)
piano, mal = [], []
def th(b, st=.5, o=0, v=72, last=2.5, to=None):
    for i, m in enumerate((69, 74, 76, 77, 81)): (to if to is not None else piano).append(((b + i * st) * B, m + o, (last if i == 4 else st * 1.6) * B, min(127, v + i * 4)))
def chord(b, name, d=4, v=58, lo=True):
    r, ch = CH[name]; lo and piano.append((b * B, r + 12, d * B, v)); [piano.append((b * B + i * .012, m, d * B, v - 6 + i)) for i, m in enumerate(ch[:4])]
exec(open(HERE + '/arrange.py').read())
pn += play(piano, 0, .9) * 1.0; M = play(mal, 12, .8) if mal else 0; pn = pn + M
# ---- room, bus, level
n = int(2.4 * SR); t = np.arange(n) / SR; ir = rng.normal(size=(n, 2)) * np.exp(-t / .42)[:, None]; ir = filt(filt(ir, 'high', 260), 'low', 6800); ir[:int(.012 * SR)] *= 0; ir /= np.sqrt((ir ** 2).sum(0)).max()
rev = np.stack([fftconvolve(wet[:, c] + pn[:, c] * .30 + mu[:, c] * .10, ir[:, c])[:N] for c in (0, 1)], 1)
d2 = duck[:, None]; mix = dr * .95 + bs * d2 + mu * (.35 + .65 * d2) + pn * (.6 + .4 * d2) + fx + rev * (.5 + .5 * d2) * .9; mix = filt(mix, 'high', 26)
end = int(Q['end'] * B * SR); mix[end:] *= np.linspace(1, 0, N - end)[:, None] ** 2; mix = mix[:int((Q['end'] * B) * SR)]; f = int(.35 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
mix = np.tanh(mix * 1.1 / max(1e-9, np.percentile(np.abs(mix), 99.95)) * .92)
sf.write(A + '/raw.wav', mix, SR, 'PCM_24')
# phones: less low end, the melody and the air in front
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/raw.wav', '-af', 'bass=g=-3.5:f=110:w=0.6,equalizer=f=1400:t=q:w=0.7:g=2,treble=g=6:f=5200:w=0.6', '-c:a', 'pcm_s24le', A + '/pre.wav'], check=True); os.remove(A + '/raw.wav')
def meas(p): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; g = lambda k: float(e.split(k)[1].split()[0]); return g('I:'), g('Peak:')
g = -14 - meas(A + '/pre.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/pre.wav', '-af', f'volume={g}dB,alimiter=limit=0.84:attack=3:release=80:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + '/mix.wav'], check=True); I, P = meas(A + '/mix.wav')
    if abs(I + 14) < .2: break
    g += -14 - I
os.remove(A + '/pre.wav'); print(f'{len(mix)/SR:.2f}s  {I:.1f} LUFS  peak {P:.1f} dB')
