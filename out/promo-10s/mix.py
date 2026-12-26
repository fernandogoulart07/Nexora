"""The sound of the three films of 10 s: one station of the radio of the site at 120 to the minute (../base-video/render_station.js, the engine of the
site) and the effects of the site at their real volume (../base-video/render_sfx.js). Nothing synthesised here; only filter and gain on the station.
   NXV_WORK=FOLDER python3 mix.py tg|alt|fomo → $NXV_WORK/mix_<name>.wav (−14 LUFS, true peak ≤ −1 dB)"""
import os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
V = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__)); BV = D + '/../base-video'; W = os.environ['NXV_WORK']; SR = 48000; LEN = 10.0; N = int(LEN * SR); t = np.arange(N) / SR
ST = {'tg': 'DEEP HOUSE', 'alt': 'TECHNO', 'fomo': 'SYNTHWAVE'}[V]
# each effect at the second of the picture (anim.js)
FX = {'tg': [(0, 'swell', 1), (.5, 'swoosh', 1), (2, 'pulse', 1), (2.5, 'tick', 1), (3, 'tick', 1), (3.5, 'tick', 1), (5.22, 'chime', .8), (6, 'swoosh', 1), (6.5, 'token', 1), (8, 'blip', 1.2), (8.25, 'chime', .7)],
      'alt': [(0, 'swell', 1), (.25, 'token', 1), (2.5, 'swoosh', 1), (3, 'tick', 1.3), (4, 'tick', 1.3), (4, 'chime', .8), (4.5, 'pulse', 1), (6.5, 'token', 1), (7, 'token', 1), (7.5, 'token', 1), (8.5, 'swoosh', 1), (8.75, 'chime', .7)],
      'fomo': [(0, 'swell', 1), (.5, 'pulse', 1), (2, 'swoosh', 1), (2.5, 'tick', 1), (3.5, 'tick', 1), (4.5, 'tick', 1), (6, 'swoosh', 1), (6.5, 'wallet', 1), (8, 'blip', 1.2), (8.25, 'chime', .8)]}[V]
os.makedirs(W + '/audio', exist_ok=True); mf = f'{W}/audio/{V}.f32'
if not os.path.exists(mf): subprocess.run(['node', BV + '/render_station.js', ST, '16', mf, '13'], check=True, env={**os.environ, 'BPM': '120'})
names = sorted({n for _a, n, _g in FX}); missing = [n for n in names if not os.path.exists(f'{BV}/audio/sfx/{n}.f32')]
if missing: subprocess.run(['node', BV + '/render_sfx.js', *missing], check=True)
f32 = lambda p: np.fromfile(p, np.float32).astype(np.float64).reshape(-1, 2)
m = f32(mf)[int((.05 + 2.0) * SR):][:N].copy(); assert len(m) == N        # from the second bar on: the station is already whole; the first note falls on 0
lp = sosfilt(butter(2, 500, 'lowpass', fs=SR, output='sos'), m, axis=0); k = np.clip(t / .5, 0, 1)[:, None]; m = lp * (1 - k) + m * k    # it opens in the first beat
m *= (np.clip((LEN - .03 - t) / .35, 0, 1) ** 1.3)[:, None]
s = np.zeros((N, 2))
for at, n, g in FX:
    x = f32(f'{BV}/audio/sfx/{n}.f32'); i = int(at * SR); k = min(len(x), N - i); s[i:i + k] += x[:k] * g
s *= (np.clip((LEN - .03 - t) / .35, 0, 1))[:, None]
x = m + s; x *= .7 / np.abs(x).max(); pre, out = f'{W}/pre_{V}.wav', f'{W}/mix_{V}.wav'; sf.write(pre, x, SR, subtype='FLOAT')
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1])
G = -14 - meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
os.remove(pre); print(V, ST, f'{I:.2f} LUFS, peak {P:.2f} dB')
