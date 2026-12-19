"""Mistura a trilha do Sinal 001: voz (Brittney) + estação DEEP HOUSE do rádio do site + efeitos reais do site.
A música abaixa quando a Mandy fala, como no site (0,55 → 0,2). Saída: audio/mix.wav (48 kHz, estéreo), normalizada depois."""
import json, numpy as np
from pathlib import Path
D = Path(__file__).parent; SR = 48000
TL = json.load(open(D / 'triggers.json')); T = TL['triggers']; total = TL['total']
S = {s['id']: s for s in json.load(open(D / 'timeline.json'))['scenes']}
n = int(total * SR)
voice = np.fromfile(D / 'audio/voice.f32', '<f4')[:n]; voice = np.pad(voice, (0, n - len(voice)))
music = np.fromfile(D / 'audio/music.f32', '<f4').reshape(-1, 2)[:n]; music = np.pad(music, ((0, n - len(music)), (0, 0)))
# ducking from the voice level (50 ms windows), attack 0.12 s, release 0.6 s
hop = SR // 20; lev = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, n, hop)])
speak = (lev > 0.008).astype(float); g = np.ones_like(speak); cur = 1.0
for i, s in enumerate(speak):
    tgt = 0.2 / 0.55 if s else 1.0; k = 0.05 / (0.12 if tgt < cur else 0.6); cur += (tgt - cur) * min(1, k); g[i] = cur
gain = np.interp(np.arange(n), np.arange(len(g)) * hop + hop / 2, g)
t = np.arange(n) / SR
fade = np.clip(t / 1.5, 0, 1) * np.clip((total - t) / 3.0, 0, 1)
mix = music * (gain * fade)[:, None] * 1.0
mix += np.stack([voice, voice], 1) * 1.0
sfx = lambda name: np.fromfile(D / 'audiotools/audio/sfx' / (name + '.f32'), '<f4').reshape(-1, 2)
EV = [('swell', .05, 1), ('chime', T['climbed'] - .1, 1), ('token', S['s2']['start'] - .4, 1), ('wallet', T['tracks'], .8), ('wallet', T['hold126'], .8),
      ('rise', S['s4']['start'] - 1.4, .7), ('pulse', T['never'] - .12, .9), ('token', T['buyback'] - .1, .8), ('swell', S['s9']['start'] - .6, 1), ('rev', total - 2.2, 1)]
for sid in ['s3', 's5', 's6', 's7', 's8']:
    EV.append(('swoosh', S[sid]['start'] - .45, 1))
for name, at, vol in EV:
    a = sfx(name); i = int(at * SR); j = min(n, i + len(a)); mix[i:j] += a[:j - i] * vol
peak = np.abs(mix).max(); print('peak before norm', round(float(peak), 3), 'events', len(EV))
import wave
pcm = (np.clip(mix / max(1.0, peak * 1.05), -1, 1) * 32767).astype('<i2')
with wave.open(str(D / 'audio/mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', total)
