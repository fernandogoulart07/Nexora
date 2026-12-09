"""Margem de cada efeito sobre a música: pico de RMS em 30 ms do efeito contra o RMS da música na janela do evento.
Uso: python3 common/sfxcheck.py PASTA_DO_FILME"""
import json, wave, sys, os, numpy as np
D = sys.argv[1]
def rd(p):
    with wave.open(p) as f:
        n = f.getnframes(); b = f.readframes(n); ch = f.getnchannels()
    a = np.frombuffer(b, np.uint8).reshape(-1, 3); x = (a[:, 0].astype(np.int32) | (a[:, 1].astype(np.int32) << 8) | (a[:, 2].astype(np.int32) << 16))
    x = np.where(x >= 2 ** 23, x - 2 ** 24, x); return x.reshape(-1, ch).mean(1) / 2 ** 23
m = rd(os.path.join(D, 'audio/m_only.wav')); s = rd(os.path.join(D, 'audio/s_only.wav')); SR = 48000
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
tl = json.load(open(os.path.join(D, 'tl.json'))); out = []
for e in tl['sfx']:
    t = e['t'] + e.get('lag', 0); i, j = int(t * SR), int((t + .8) * SR)
    w = int(.03 * SR); seg = s[i:j]
    pk = max(db(seg[k:k + w]) for k in range(0, max(1, len(seg) - w), w // 2))
    out.append(f"{e['k']}@{t:.1f}:{pk - db(m[i:j]):+.0f}")
print(' '.join(out))
