"""Monta a faixa de voz final: tomadas escolhidas (WAV), mesmo volume, pausas ajustadas e posição nas janelas.
Uso: python3 ../common/vo_build.py PASTA_DO_FILME → audio/vo_track.wav (48 kHz mono) e audio/vo_words.json."""
import json, os, re, subprocess
import numpy as np
import importlib.util, sys
FD = os.path.abspath(sys.argv[1])
_sp = importlib.util.spec_from_file_location("script", os.path.join(FD, "script.py")); S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S)
SCENES, DURATION = S.SCENES, S.DURATION

D = FD
SR = 48000
TAKES = S.TAKES
SPEED = S.SPEEDS
# pausas extras (segundos) inseridas depois da palavra indicada
PAUSES = S.PAUSES
TARGET_LUFS = -20.0


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def lufs(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1])


def onset_offset(x):
    hop = 480
    r = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, 'same'))[::hop]
    db = 20 * np.log10(r + 1e-9); thr = db.max() - 38
    return np.argmax(db > thr) * hop / SR, (len(db) - np.argmax(db[::-1] > thr)) * hop / SR


track = np.zeros(int(DURATION * SR))
allw, info = [], []
for sc in SCENES:
    n, tg = sc['n'], TAKES[sc['n']]
    p = os.path.join(D, 'audio', 'takes', f'vo{n}_{tg}.wav')
    x = load(p)
    g = 10 ** ((TARGET_LUFS - lufs(p)) / 20)
    x = x * g
    words = [list(w) for w in json.load(open(p[:-4] + '.json'))['words']]
    # pausas: corta no meio do silêncio depois da palavra e insere silêncio
    for wtxt, extra in PAUSES.get(n, {}).items():
        k = next(i for i, w in enumerate(words) if w[0] == wtxt)
        cut = (words[k][2] + words[k + 1][1]) / 2
        ci = int(cut * SR)
        if extra < 0:   # encurta o silêncio entre as palavras (deixa pelo menos 0,2 s de respiro)
            gap = words[k + 1][1] - words[k][2]
            extra = -min(-extra, max(0.0, gap - 0.2))
            r = int(-extra * SR / 2)
            x = np.concatenate([x[:ci - r], x[ci + r:]])
        else:
            x = np.concatenate([x[:ci], np.zeros(int(extra * SR)), x[ci:]])
        for w in words[k + 1:]:
            w[1] += extra; w[2] += extra
    on, off = onset_offset(x)
    at = sc['vo'][0] - on
    i = int(round(at * SR))
    track[i:i + len(x)] += x[:len(track) - i]
    for w, s, e in words:
        allw.append(dict(scene=n, w=w, s=round(at + max(s, on), 3), e=round(at + min(e, off), 3)))
    info.append(dict(scene=n, take=f'vo{n}_{tg}', speed=SPEED[tg], gain_db=round(20 * np.log10(g), 2),
                     start=round(sc['vo'][0], 3), end=round(at + off, 3), window_end=sc['vo'][1],
                     fits=bool(at + off <= sc["vo"][1] + 0.02)))
    print(f"cena {n}: take vo{n}_{tg} (speed {SPEED[tg]}) fala {sc['vo'][0]:.2f}-{at + off:.2f} "
          f"janela até {sc['vo'][1]:.2f} {'OK' if at + off <= sc['vo'][1] + 0.02 else 'PASSA'} ganho {20*np.log10(g):+.1f} dB")

import wave
pcm = (np.clip(track, -1, 1) * 32767).astype('<i2')
with wave.open(os.path.join(D, 'audio', 'vo_track.wav'), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
json.dump(dict(words=allw, takes=info), open(os.path.join(D, 'audio', 'vo_words.json'), 'w'), indent=1)
print('ok', len(allw), 'palavras')
