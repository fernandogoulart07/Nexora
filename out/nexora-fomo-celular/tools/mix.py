#!/usr/bin/env python3
"""Mix for the 19 s 'Mandy shows FOMO' spot: voice (Brittney), the site's DEEP HOUSE station and the site's own SFX
at their own levels. Writes out/bed.wav, out/voice.wav and out/captions.srt; loudness is done afterwards with ffmpeg."""
import json, os
import numpy as np
import scipy.io.wavfile as wav
from scipy.signal import butter, sosfilt, sosfilt_zi

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
XA = os.path.join(HERE, '..', 'x', 'audio')          # site audio rendered for the previous spot (station + SFX)
SR, DUR = 48000, 19.0
N = int(SR * DUR)
tt = np.arange(N) / SR
seg = lambda t, a, b: np.clip((t - a) / (b - a), 0, 1)
smooth = lambda u: u * u * (3 - 2 * u)
db = lambda x: 10 ** (x / 20)
load_f32 = lambda p: np.fromfile(p, dtype='<f4').reshape(-1, 2).astype(np.float64)
bed = np.zeros((N, 2))

def place(sig, t0, gain=1.0):
    i0 = int(round(t0 * SR)); a, b = max(0, i0), min(N, i0 + len(sig))
    if b > a: bed[a:b] += sig[a - i0:b - i0] * gain

VO = [('vo1_a', 0.60), ('vo2_a', 3.35), ('vo3_a', 6.25), ('vo4_s23', 9.35), ('vo5_a', 12.25)]
END = 16.05
spans = []
for name, t0 in VO:
    d = json.load(open(os.path.join(HERE, 'audio', 'vo', name + '.json')))
    spans.append((t0, t0 + d['words'][-1][2], d))

# ---------------- music: DEEP HOUSE (122 BPM, bar 1.9672 s); file offset puts the end card (16.05 s) on a downbeat
mus = load_f32(os.path.join(XA, 'deephouse.f32'))
f0 = 0.0492 + 9 * 1.9672 - END
m = mus[int(f0 * SR):int(f0 * SR) + N].copy()
g = np.full(N, -3.0)
duck = np.zeros(N)
for a, b, _ in spans:
    duck = np.maximum(duck, smooth(seg(tt, a - .12, a)) * (1 - smooth(seg(tt, b + .05, b + .35))))
g -= 4.0 * duck
g += 4.0 * smooth(seg(tt, END - .25, END + .35))           # opens up for the end card
gl = db(g) * smooth(seg(tt, 0, .5)) * (1 - smooth(seg(tt, 17.9, DUR)))
m *= gl[:, None]
# low-pass opens as the phone comes up (700 Hz -> 18 kHz between 0.1 and 1.3 s)
fc = np.exp(np.log(700) + (np.log(18000) - np.log(700)) * smooth(seg(tt, 0.1, 1.3)))
B, zi = 256, None
for i in range(0, int(1.35 * SR), B):
    sos = butter(2, min(fc[i], 20000) / (SR / 2), btype='low', output='sos')
    if zi is None:
        zi = np.stack([sosfilt_zi(sos) * m[0, c] for c in range(2)], axis=-1)
    blk = m[i:i + B]; y = np.empty_like(blk)
    for c in range(2):
        y[:, c], zi[..., c] = sosfilt(sos, blk[:, c], zi=zi[..., c])
    m[i:i + B] = y
bed += m

# ---------------- site SFX, real levels
def sfx(name, t0, gain_db=0.0, length=None):
    s = load_f32(os.path.join(XA, 'sfx', name + '.f32'))
    if length:
        s = s[:int(length * SR)].copy(); f = int(.06 * SR); s[-f:] *= np.linspace(1, 0, f)[:, None]
    place(s, t0, db(gain_db))

sfx('swoosh', 0.10)                         # phone comes up
for t0 in (3.35, 6.25, 12.25):
    sfx('tick', t0)                         # title changes
sfx('metal', 8.57)                          # thumb tap
sfx('swoosh', 8.78, -3)                     # app switch
sfx('token', 10.30)                         # signal rows light up
sfx('wallet', 13.05, 0, .3)                 # MANDY ON FOMO highlighted
sw = load_f32(os.path.join(XA, 'sfx', 'swell.f32'))[int(1.6 * SR):].copy()
i0 = int(15.0 * SR); n = min(len(sw), N - i0); sw = sw[:n] * db(-5)
ts_ = np.arange(n) / SR + 15.0
sw *= seg(ts_, 15.0, 15.25)[:, None] * (1 - seg(ts_, 17.6, 18.8))[:, None]
bed[i0:i0 + n] += sw
sfx('chime', END + .35, -3)                 # end card
bed *= seg(tt, 0, .01)[:, None]

# ---------------- voice
def load_wav(p):
    sr, a = wav.read(p); assert sr == SR, sr
    a = a / 2 ** 31 if a.dtype == np.int32 else a / 2 ** 15 if a.dtype == np.int16 else a
    a = a.astype(np.float64); return a if a.ndim == 1 else a.mean(1)
voice = np.zeros((N, 2))
for name, t0 in VO:
    v = load_wav(os.path.join(HERE, 'audio', 'vo', name + '.wav')) * db(8.0)
    i0 = int(round(t0 * SR)); voice[i0:i0 + len(v)] += np.stack([v, v], 1)[:N - i0]

os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wav.write(os.path.join(HERE, 'out', 'bed.wav'), SR, bed.astype(np.float32))
wav.write(os.path.join(HERE, 'out', 'voice.wav'), SR, voice.astype(np.float32))
print('peak bed', 20 * np.log10(np.abs(bed).max()), 'voice', 20 * np.log10(np.abs(voice).max()))

def ts(x):
    ms = int(round(x * 1000)); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
with open(os.path.join(HERE, 'out', 'captions.srt'), 'w') as f:
    for i, (a, b, d) in enumerate(spans, 1):
        f.write('%d\n%s --> %s\n%s\n\n' % (i, ts(a - .05), ts(b + .1), d['text']))
print('ok')
