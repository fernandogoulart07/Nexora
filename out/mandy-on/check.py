# python3 check.py FILE cut,cut,… (beats): does every hard cut fall on its frame, does the sound hit there, is any picture frozen or black?
import subprocess, sys, numpy as np
f, C = sys.argv[1], [float(x) for x in sys.argv[2].split(',')]; run = lambda c: subprocess.run(c, capture_output=True).stdout
v = np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=96:54:flags=fast_bilinear,format=gray', '-f', 'rawvideo', '-']), np.uint8).reshape(-1, 54, 96).astype(float); a = np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-']), '<f4')
print('frames', len(v), 'sound %.3f s' % (len(a) / 48000)); d = np.abs(np.diff(v, axis=0, prepend=v[:1])).mean((1, 2)); e = np.sqrt(np.convolve(a ** 2, np.ones(240) / 240, 'same'))
for b in C: k = round(b * 30); j = int(np.argmax(d[k - 12:k + 12]) + k - 12); i = int(b * 24000); g = np.diff(e[max(0, i - 3600):i + 3600:48]); print(f'beat {b}: cut at frame {j} (expected {k}), sound {(int(np.argmax(g)) * 48 - min(i, 3600)) / 48:+.0f} ms')
s = np.abs(np.diff(v, axis=0)).max((1, 2)) == 0; r = m = 0
for i, q in enumerate(s): r = r + 1 if q else 0; m = max(m, r)
print('longest still', m, 'frames; black frames', int((v.max((1, 2)) < 18).sum()), 'first frame mean', round(v[0].mean(), 1))
