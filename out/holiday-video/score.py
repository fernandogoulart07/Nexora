#!/usr/bin/env python3
"""The music of the three films: three original pieces, written here note by note (music/scan.py, gift.py, tree.py) on the beats of the pictures.
   python3 score.py scan|gift|tree → audio/FILM.wav (48 kHz, −14 LUFS).
   scan = a swing band in F, 120 BPM · gift = a noir jazz trio in D minor with muted trumpet, 100 BPM · tree = an orchestral waltz in G minor, 180 BPM (a bar = 1 second).
   Played by FluidSynth with MuseScore General (MIT); the low hits, the wind and the room are made here."""
import json, os, struct, subprocess, sys, tempfile, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
film = sys.argv[1]; SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); Q = json.load(open(HERE + '/cues.json'))[film]; B = 60 / Q['bpm']; END = Q['end'] * B; N = int((END + 2) * SR); rng = np.random.default_rng(12); os.makedirs(HERE + '/audio', exist_ok=True)
SF = next(p for p in ('/usr/share/sounds/sf3/MuseScore_General.sf3', '/usr/share/sounds/sf3/MuseScore_General_Lite.sf3') if os.path.exists(p))
def bus(): return np.zeros((N, 2))
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def T(d): return np.arange(int(d * SR)) / SR
def put(b, t, x, g=1., pan=0.):
    i = int(round(t * SR)); x = x if x.ndim == 2 else np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: b[i:i + n] += x[:n] * g
def boom(f=38, d=2.6): t = T(d); return np.tanh(1.7 * np.sin(2 * np.pi * (f * t + f * 1.6 * .09 * (1 - np.exp(-t / .09)))) * np.exp(-t / (d * .27))) + filt(rng.normal(size=len(t)), 'low', 420) * np.exp(-t / .10) * .6
def noise(d, up=True, f=(500, 9000)):
    n = rng.normal(size=(int(d * SR), 2)); t = np.linspace(0, 1, len(n)); o = np.zeros_like(n); K = 14
    for i in range(K): c = f[0] * (f[1] / f[0]) ** ((i + .5) / K); w = np.exp(-(((t if up else 1 - t) - (i + .5) / K) * K / 1.5) ** 2); o += filt(n, 'band', (c * .75, min(c * 1.33, 22000))) * w[:, None]
    return o * (t ** 2.2 if up else np.minimum(1, t / .06) * (1 - t) ** 2)[:, None]
def swell(m, d, lo=300, hi=1600):                     # a soft synthetic floor under the band
    t = T(d); o = np.zeros((len(t), 2))
    for q in m:
        for k, c in enumerate((-7, 0, 6)): f = 440 * 2 ** ((q - 69) / 12) * 2 ** (c / 1200); s = 2 * ((f * t + rng.random()) % 1) - 1; o[:, 0] += s * (.8 - .3 * k); o[:, 1] += s * (.2 + .3 * k)
    return filt(filt(o, 'low', hi), 'high', lo) * (np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7)[:, None] / len(m) / 3
# ---- the players
def play(notes, prog, drums=False, gain=.8):
    if not notes: return bus()
    ev = []; ch = 9 if drums else 0
    for t, m, d, v in notes: t = max(0, t); ev += [(t, 1, m, int(max(1, min(127, v)))), (t + d, 0, m, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); tk = 960; vl = lambda n: bytes([n]) if n < 128 else bytes([(n >> 7) | 128, n & 127]) if n < 16384 else bytes([(n >> 14) | 128, (n >> 7 & 127) | 128, n & 127])
    d = bytes([0, 0xc0 | ch, prog, 0, 0xb0 | ch, 0x5b, 0, 0, 0xb0 | ch, 0x5d, 0]); last = 0
    for t, on, m, v in ev: k = int(round(t * 2 * tk)); d += vl(k - last) + bytes([(0x90 if on else 0x80) | ch, m, v]); last = k
    d += b'\x00\xff\x2f\x00'; mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tk) + b'MTrk' + struct.pack('>I', len(d) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + d
    f = tempfile.mktemp('.mid'); open(f, 'wb').write(mid); w = f + '.wav'; subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', str(gain), '-r', str(SR), '-F', w, SF, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(w); os.remove(f); os.remove(w); o = bus(); n = min(N, len(x)); o[:n] = x[:n]; return o
TR = {}                                              # name → [program, gain, room, pan, drums, notes]
def part(name, prog, gain=1., room=.3, pan=0., drums=False): TR[name] = [prog, gain, room, pan, drums, []]
SW = .5                                              # where the second eighth falls (.5 straight, .62 swing)
def sw(b): i = np.floor(b + 1e-6); f = b - i; return i + (f / .5 * SW if f <= .5 else SW + (f - .5) / .5 * (1 - SW))
def n(name, b, m, d=1., v=80, hum=.0035):            # one note or a chord; b and d in beats
    for i, q in enumerate(m if isinstance(m, (list, tuple)) else (m,)): TR[name][5].append((sw(b) * B + rng.normal() * hum, q, d * B, v + rng.normal() * 3))
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def p(s): k = NOTE[s[0]]; i = 1; k += {'#': 1, 'b': -1}.get(s[1], 0); i += s[1] in '#b'; return 12 * (int(s[i:]) + 1) + k
def line(name, b, s, v=84, o=0, leg=.92):            # "A4:1 D5:.5 -:.5" = notes with their lengths, one after the other
    for w in s.split():
        q, d = w.split(':'); d = float(d)
        if q != '-': n(name, b, [p(x) + o for x in q.split('+')], d * leg, v)
        b += d
    return b
fx, wet = bus(), bus()
def hit(b, g=.6, f=42, d=2.2): g *= .62; put(fx, b * B, boom(f, d), g); put(wet, b * B, boom(f + 6, 1.), .10 * g)
def rise(b0, b1, g=.09, f=(500, 9000)): put(fx, b0 * B, noise((b1 - b0) * B, True, f), g); put(wet, b0 * B, noise((b1 - b0) * B, True, f), g * .4)
def whoosh(b, g=.09, d=.8, f=(300, 6500)): put(fx, b * B, noise(d * B, False, f), g); put(wet, b * B, noise(d * B, False, f), g * .5)
def loud(x):                                          # how loud a player is while playing (BS.1770, near enough), so that each one can be given a place
    k = filt(x, 'high', 60); k = k + .58 * filt(k, 'high', 1700); w = int(.4 * SR); e = np.array([(k[i:i + w] ** 2).mean(0).sum() for i in range(0, len(k) - w, w // 4)]) + 1e-12; e = e[e > 1e-7]; e = e[e > e.mean() * .1]; return -.7 + 10 * np.log10(e.mean())
ROOM = [1.7, .34, 1.]                                 # length, decay, level
exec(open(f'{HERE}/music/{film}.py').read())
mix = bus()
for k, (prog, g, room, pan, dr, notes) in TR.items():
    x = play(notes, prog, dr); g = 10 ** ((LEV[k] - loud(x)) / 20); x *= g
    if pan: x = np.stack([x[:, 0] * min(1, 1 - pan) + x[:, 1] * max(0, -pan) * .4, x[:, 1] * min(1, 1 + pan) + x[:, 0] * max(0, pan) * .4], 1)
    mix += x; wet += x * room; print(f'  {k:8s} {len(notes):4d} notes  gain {g:.2f}  level {LEV[k]}')
m = int(ROOM[0] * 1.6 * SR); t = np.arange(m) / SR; ir = rng.normal(size=(m, 2)) * np.exp(-t / ROOM[1])[:, None]; ir = filt(filt(ir, 'high', 240), 'low', 7200); ir[:int(.018 * SR)] *= 0; ir /= np.sqrt((ir ** 2).sum(0)).max()
mix += fx + np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * ROOM[2]; mix = filt(mix, 'high', 28)[:int(END * SR)]; f = int(.45 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.3
mix = np.tanh(mix * 1.05 / max(1e-9, np.percentile(np.abs(mix), 99.9)) * .8); A = HERE + '/audio/'; sf.write(A + film + '-raw.wav', mix, SR, 'PCM_24')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + film + '-raw.wav', '-af', EQ, '-c:a', 'pcm_s24le', A + film + '-pre.wav'], check=True); os.remove(A + film + '-raw.wav')
def meas(q): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; g = lambda k: float(e.split(k)[1].split()[0]); return g('I:'), g('LRA:'), g('Peak:')
g = -14 - meas(A + film + '-pre.wav')[0]
for _ in range(4):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + film + '-pre.wav', '-af', f'volume={g}dB,alimiter=limit=0.84:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', A + film + '.wav'], check=True); I, L, P = meas(A + film + '.wav')
    if abs(I + 14) < .15: break
    g += -14 - I
os.remove(A + film + '-pre.wav'); print(f'{film}: {len(mix) / SR:.2f}s  {I:.1f} LUFS  range {L}  peak {P:.1f} dB')
