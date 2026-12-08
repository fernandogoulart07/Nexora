"""Níveis por cena (voz, música, efeitos) e procura de estalos na música."""
import wave, json, numpy as np
SR = 48000
def rd(p):
    with wave.open(p) as f:
        n = f.getnframes(); ch = f.getnchannels(); sw = f.getsampwidth(); b = f.readframes(n)
    if sw == 3:
        a = np.frombuffer(b, np.uint8).reshape(-1, 3); x = (a[:, 0].astype(np.int32) | (a[:, 1].astype(np.int32) << 8) | (a[:, 2].astype(np.int32) << 16)); x = np.where(x >= 2**23, x - 2**24, x) / 2**23
    else: x = np.frombuffer(b, '<i2') / 32767
    return x.reshape(-1, ch).mean(1)
mus, sfx, vo = rd('audio/m_only.wav'), rd('audio/s_only.wav'), rd('audio/vo_track.wav')
pk = None
tl = json.load(open('tl.json'))
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
# a voz no pré-mix entra na mesma escala dos stems: vo/pk*.7 -> usa razão relativa com o mix_pre
pre = rd('audio/mix_pre.wav')
k = np.sqrt(np.mean(pre ** 2)) / np.sqrt(np.mean((mus + sfx) ** 2 + 1e-12))
print('cena  voz-música  voz-efeitos (dB)')
mixv = pre - mus - sfx  # voz (+sala) na escala do pré-mix
for s in tl['scenes']:
    a, b = [int(v * SR) for v in s['vo']]
    print(s['n'], round(db(mixv[a:b]) - db(mus[a:b]), 1), round(db(mixv[a:b]) - db(sfx[a:b]), 1))
d = np.abs(np.diff(mus)); thr = np.median(d) * 60
idx = np.where(d > thr)[0]
print('possíveis estalos na música:', len(idx), (idx[:10] / SR).round(3))
d = np.abs(np.diff(sfx)); idx = np.where(d > np.median(d) * 200 + 1e-4)[0]
print('picos nos efeitos:', len(idx), sorted(set((idx / SR).round(1)))[:20])
