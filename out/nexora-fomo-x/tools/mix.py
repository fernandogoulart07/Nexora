#!/usr/bin/env python3
"""Mix for the 16 s NEXORA x FOMO spot: voice (Brittney), the site's DEEP HOUSE station and the site's own SFX.
Writes out/mix_raw.wav (float) and out/captions.srt. Loudness normalisation is done afterwards with ffmpeg."""
import json, os, sys
import numpy as np
import scipy.io.wavfile as wav
from scipy.signal import butter, sosfilt, sosfilt_zi

X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SR, DUR = 48000, 16.0
N = int(SR * DUR)
out = np.zeros((N, 2))
tt = np.arange(N) / SR


def seg(t, a, b):
    return np.clip((t - a) / (b - a), 0, 1)


def smooth(u):
    return u * u * (3 - 2 * u)


def db(x):
    return 10 ** (x / 20)


def load_f32(name):
    return np.fromfile(os.path.join(X, 'audio', name), dtype='<f4').reshape(-1, 2).astype(np.float64)


def place(sig, t0, gain=1.0):
    i0 = int(round(t0 * SR))
    a, b = max(0, i0), min(N, i0 + len(sig))
    if b > a:
        out[a:b] += sig[a - i0:b - i0] * gain


# ---------------- music: site DEEP HOUSE, video 0 = file 0.918 s (t = 7.0 lands on a downbeat)
mus = load_f32('deephouse.f32')
s0 = int(0.918 * SR)
m = mus[s0:s0 + N].copy()
# gain automation (dB)
g = np.full(N, -5.5)
g += (0 - -5.5) * smooth(seg(tt, 6.6, 8.2))       # opens with the cut into the market
g += 3.0 * smooth(seg(tt, 8.6, 9.6))              # grows during the rise
duck = smooth(seg(tt, 7.32, 7.42)) * (1 - smooth(seg(tt, 9.05, 9.2)))
g -= 4.0 * duck                                   # under "Then the market woke up."
gl = db(g)
gl *= seg(tt, 0, 0.03)                             # click-free start
cut = 10.867
gl *= 1 - seg(tt, cut - 0.012, cut)               # hard cut, last line stays clean
m *= gl[:, None]
# time-varying low-pass: 650 Hz until 6.6 s, opens to 18 kHz by 8.2 s
fc = np.exp(np.log(650) + (np.log(18000) - np.log(650)) * smooth(seg(tt, 6.6, 8.2)))
B = 256
zi = None
for i in range(0, N, B):
    f = fc[i]
    if f >= 17999:
        if i >= int(8.25 * SR):
            break
    sos = butter(2, min(f, 20000) / (SR / 2), btype='low', output='sos')
    if zi is None:
        zi = np.stack([sosfilt_zi(sos) * m[0, c] for c in range(2)], axis=-1)  # (sections, 2, ch)
    blk = m[i:i + B]
    y = np.empty_like(blk)
    for c in range(2):
        y[:, c], zi[..., c] = sosfilt(sos, blk[:, c], zi=zi[..., c])
    m[i:i + B] = y
out += m

# ---------------- voice
def load_wav(p):
    sr, a = wav.read(p)
    assert sr == SR, sr
    if a.dtype == np.int32:
        a = a / 2 ** 31
    elif a.dtype == np.int16:
        a = a / 2 ** 15
    a = a.astype(np.float64)
    return a if a.ndim == 1 else a.mean(1)


VG = db(8.0)
voice = np.zeros((N, 2))
VO = os.path.join(X, 'audio', 'takes')
lines = [('vo1_a', 0.22), ('vo2_a', 3.30), ('vo3_a', 7.40), ('vo4_b', 10.88)]
trim = {'vo4_b': (1.66, 1.76)}   # shortens the pause between the two sentences of the last line
for name, t0 in lines:
    v = load_wav(os.path.join(VO, name + '.wav'))
    if name in trim:
        a, b = (int(x * SR) for x in trim[name])
        xf = int(0.012 * SR)
        r = np.linspace(0, 1, xf)
        mid = v[a - xf:a] * (1 - r) + v[b - xf:b] * r
        v = np.concatenate([v[:a - xf], mid, v[b:]])
    i0 = int(round(t0 * SR)); vs = np.stack([v, v], 1) * VG
    voice[i0:i0 + len(vs)] += vs[:N - i0]

# ---------------- site SFX at their own levels
def sfx(name, t0, gain_db=0.0, length=None):
    s = load_f32('sfx/' + name + '.f32')
    if length:
        n = int(length * SR)
        s = s[:n].copy()
        f = int(0.06 * SR)
        s[-f:] *= np.linspace(1, 0, f)[:, None]
    place(s, t0, db(gain_db))


sfx('metal', 0.42); sfx('swoosh', 0.42)                 # chip click, map refocuses
for t0 in (1.40, 1.58, 1.76):
    sfx('wallet', t0, 0, 0.28)                          # three short pulses
sfx('metal', 2.80)                                      # click on the token
sfx('swoosh', 5.10, -8)                                 # camera travels up to the wallet line
sfx('pulse', 7.00, -3)                                  # match cut through the golden dot
ORD = [7.95, 8.17, 8.35, 8.49, 8.61, 8.72, 8.82, 8.91, 9.00, 9.12, 9.26, 9.40, 9.53, 9.68, 9.84, 9.99, 10.14, 10.29, 10.43]
for t0 in ORD:
    sfx('blip', t0)                                     # each simulated order row
sfx('rev', cut - 0.43)                                  # leads into the cut
sfx('metal', cut + 0.24)                                # menu click "04 MANDY FOMO"
sfx('swoosh', 12.50, -6)                                # trade sheet slides up
sw = load_f32('sfx/swell.f32')[int(1.6 * SR):].copy()        # lift under the end card
i0 = int(14.50 * SR)
n = min(len(sw), N - i0)
sw = sw[:n] * db(-5)
sw *= seg(np.arange(n) / SR, 0, 0.2)[:, None]
sw *= (1 - seg((np.arange(n) / SR) + 14.50, 15.55, DUR))[:, None]
out[i0:i0 + n] += sw

out *= seg(tt, 0, 0.01)[:, None]
os.makedirs(os.path.join(X, 'out'), exist_ok=True)
wav.write(os.path.join(X, 'out', 'bed.wav'), SR, out.astype(np.float32))
wav.write(os.path.join(X, 'out', 'voice.wav'), SR, voice.astype(np.float32))
out += voice
wav.write(os.path.join(X, 'out', 'mix_raw.wav'), SR, out.astype(np.float32))
print('peak', 20 * np.log10(np.abs(out).max()))

# ---------------- SRT (spoken timing)
def ts(x):
    ms = int(round(x * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


cues = [(0.22, 2.95, 'Three top-ranked wallets found the same token.'),
        (3.30, 6.02, 'Nexora showed me who got in, and when.'),
        (7.40, 9.14, 'Then the market woke up.'),
        (10.88, 12.48, "I'll use Nexora to find the trades."),
        (12.66, 14.80, 'On FOMO, you can see how they turn out.')]
with open(os.path.join(X, 'out', 'captions.srt'), 'w') as f:
    for i, (a, b, s) in enumerate(cues, 1):
        f.write('%d\n%s --> %s\n%s\n\n' % (i, ts(a), ts(b), s))
print('ok')
