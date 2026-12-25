"""The pieces of suite.py → what the site plays: assets/band/<piece>.<hash>.webm (opus, for the browsers that read it) and .mp3 (Safari), and data/band.json.
All of them get the same gain (the quiet ones are quiet because they were written so), and a click at .10 s before the first beat: the page finds the first beat by it."""
import hashlib, json, subprocess
import numpy as np, soundfile as sf
import suite as S

OUT = S.ROOT / 'assets/band'; OUT.mkdir(exist_ok=True); keep, f = set(), {}
from scipy.signal import butter, sosfilt
def air(x): return x + .20 * sosfilt(butter(1, 2600, 'high', fs=48000, output='sos'), x, 0) - .13 * sosfilt(butter(1, 105, 'low', fs=48000, output='sos'), x, 0)      # the balance of the films, measured against three of them
W = {k: (air(x), sr) for k in S.T for x, sr in [sf.read(S.O / f'{k}.wav', dtype='float64')]}
top = max(np.abs(x).max() for x, _ in W.values()); G = .80 / top
for k, (x, sr) in W.items():
    assert sr == 48000 and len(x) == int(S.DUR * sr), k
    y = x * G; a = int((S.PRE - .06) * sr); y[:a] = 0; w = int(.02 * sr); y[a:a + w] *= np.linspace(0, 1, w)[:, None]
    i = int(S.MARK * sr); y[i - 24:i + 24] = (np.hanning(48) * .97)[:, None]
    f[k] = {}
    for ext, o in (('webm', ['-c:a', 'libopus', '-b:a', '56k', '-vbr', 'on', '-application', 'audio']), ('mp3', ['-c:a', 'libmp3lame', '-b:a', '96k', '-joint_stereo', '1'])):
        t = S.O / f'{k}.{ext}'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', *o, str(t)], input=y.astype(np.float32).tobytes(), check=True)
        b = t.read_bytes(); n = f'{k}.{hashlib.sha1(b).hexdigest()[:8]}.{ext}'; (OUT / n).write_bytes(b); keep.add(n); f[k][ext] = f'assets/band/{n}'
        z = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(t), '-f', 'f32le', '-ar', '48000', '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:, 0]
        m = int(np.argmax(np.abs(z[:14400]))); q = int((S.PRE + 3) * sr); d = m - i; c = [float((y[q:q + 48000, 0] * z[q + d + e:q + d + e + 48000]).sum()) for e in range(-6, 7)]; assert abs(int(np.argmax(c)) - 6) <= 4, (k, ext, 'the click does not say where the music is', int(np.argmax(c)) - 6)
for p in OUT.iterdir():
    if p.name not in keep: p.unlink()
(S.ROOT / 'data/band.json').write_text(json.dumps({'e': round(S.B / 4, 9), 'steps': S.BARS * 16, 'pre': round(S.PRE - S.MARK, 4), 'g': .68, 'f': f}, indent=1) + '\n')
s = {e: sum(p.stat().st_size for p in OUT.glob('*.' + e)) for e in ('webm', 'mp3')}; print({k: f'{v / 1e6:.2f} MB, {v / len(f) / 1e3:.0f} KB each' for k, v in s.items()}, 'gain', round(G, 3))
