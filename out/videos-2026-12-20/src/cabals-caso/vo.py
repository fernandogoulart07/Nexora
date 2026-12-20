#!/usr/bin/env python3
"""Narração da Mandy em português (voz Jessica do site): Raquel (texto → fala, speed 0,9) → Jessica (fala → fala) →
acabamento do site (scripts/voice_post.py: pausas, ritmo, altura, picos), uma gravação por frase, em 44,1 kHz.

uso: python3 vo.py ROTEIRO.json SAIDA.wav FRASES.json [--dry]
ROTEIRO.json = [{"id": "p0", "text": "...", "gap": 0.4}, ...]  (gap = silêncio DEPOIS da frase, em segundos)
As gravações brutas ficam em work/vo/<hash>.raw.mp3 (refazer o vídeo não gasta crédito de novo).
FRASES.json = [{"id", "text", "t0", "t1", "words": [{"w", "t0", "t1"}]}]: tempo das palavras estimado por sílabas.
"""
import hashlib, json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, '/home/user/Nexora/scripts')
import mandy_tts as M  # noqa: E402
import voice_post as VP  # noqa: E402

VP.SR = 44100
SR = 44100
LEAD = 0.25                                  # silêncio antes da 1ª frase
V = M.VOICES['pt']


def raw_for(text, dry):
    h = hashlib.sha1(('rq1>js|' + text).encode()).hexdigest()[:12]
    p = os.path.join('work', 'vo', h + '.raw.mp3')
    if os.path.exists(p):
        return open(p, 'rb').read(), 0
    if dry:
        return None, len(text)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    key = os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected')
    base = M.tts(key, V['sts']['src_id'], V['model'], None, V['settings'], text)
    raw = M.speech_to_speech(key, V['id'], V['sts']['model'], base)
    open(p, 'wb').write(raw)
    return raw, len(text)


def finish(raw, text):
    """O mesmo acabamento do voice_post.post, mas devolve as amostras (44,1 kHz) e corta o silêncio das pontas."""
    x = VP._cap_gaps(VP._dec(raw))
    cps = len(' '.join(text.split())) / max(.3, VP._speech_dur(x))
    tempo = max(VP.MIN_TEMPO, min(1.0, VP.MAX_CPS / cps))
    if tempo < .995:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                            '-af', f'atempo={tempo:.4f}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                           input=x.tobytes(), capture_output=True, check=True)
        x = np.frombuffer(p.stdout, np.float32).copy()
    lu = VP._lufs(x.tobytes())
    if lu is not None and lu > -70:
        x *= 10 ** ((VP.TARGET_LUFS - lu) / 20)
    pk = float(np.abs(x).max()) or 1.0
    if pk > VP.PEAK:
        th = VP.PEAK * .7
        ax = np.abs(x); over = ax > th
        x[over] = np.sign(x[over]) * (th + (VP.PEAK - th) * np.tanh((ax[over] - th) / (VP.PEAK - th)))
    fr = int(SR * .01)
    e, v = VP._speech_bounds(x, fr)
    idx = np.where(v)[0]
    a, b = max(0, idx[0] * fr - int(.03 * SR)), min(len(x), (idx[-1] + 1) * fr + int(.06 * SR))
    y = x[a:b].copy()
    r = np.linspace(0, 1, int(.01 * SR), dtype=np.float32)
    y[:len(r)] *= r; y[-len(r):] *= r[::-1]
    return y, tempo


def syl(w):
    w = re.sub(r'[^a-zà-ú]', '', w.lower())
    return max(1, len(re.findall(r'[aeiouáéíóúâêôãõà]+', w))) if w else 0


def main():
    src, out, phr = sys.argv[1:4]
    dry = '--dry' in sys.argv
    lines = json.load(open(src))
    cost, parts, meta = 0, [], []
    t = LEAD
    for ln in lines:
        raw, c = raw_for(ln['text'], dry)
        cost += c
        if dry:
            continue
        y, tempo = finish(raw, ln['text'])
        d = len(y) / SR
        words = ln['text'].split()
        ss = [syl(w) or 1 for w in words]
        tot = sum(ss); acc = 0; wl = []
        for w, s in zip(words, ss):
            wl.append({'w': w, 't0': round(t + d * acc / tot, 3), 't1': round(t + d * (acc + s) / tot, 3)}); acc += s
        meta.append({'id': ln['id'], 'text': ln['text'], 't0': round(t, 3), 't1': round(t + d, 3), 'tempo': round(tempo, 3), 'words': wl})
        parts.append(np.zeros(int(round((t - sum(len(p) for p in parts) / SR) * SR)), np.float32))
        parts.append(y)
        t += d + ln.get('gap', .4)
    print('caracteres novos:', cost)
    if dry:
        return
    parts.append(np.zeros(int(.6 * SR), np.float32))
    x = np.concatenate(parts)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', out],
                   input=x.astype(np.float32).tobytes(), check=True)
    json.dump(meta, open(phr, 'w'), ensure_ascii=False, indent=1)
    for m in meta:
        print(f"{m['id']:>4} {m['t0']:6.2f}–{m['t1']:6.2f}  tempo {m['tempo']}  {m['text']}")
    print('duração', round(len(x) / SR, 2), 's')


if __name__ == '__main__':
    main()
