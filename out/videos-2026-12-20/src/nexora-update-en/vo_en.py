#!/usr/bin/env python3
"""Narração da Mandy em inglês (voz Brittney do site, tag bt1), uma gravação por frase, 44,1 kHz.
O tempo de cada palavra vem do próprio ElevenLabs (endpoint with-timestamps: início e fim de cada letra).

uso: python3 vo_en.py ROTEIRO.json SAIDA.wav FRASES.json [--dry]
ROTEIRO.json = [{"id": "p0", "text": "...", "gap": 0.4}, ...]  (gap = silêncio DEPOIS da frase, em segundos)
As gravações ficam em work/vo/<hash>.raw.mp3 + .align.json (refazer o vídeo não gasta crédito de novo).
"""
import base64, hashlib, json, os, subprocess, sys, urllib.request
import numpy as np

sys.path.insert(0, '/home/user/Nexora/scripts')
import mandy_tts as M  # noqa: E402
import voice_post as VP  # noqa: E402

VP.SR = 44100
SR = 44100
LEAD = 0.25
V = M.VOICES['en']


def raw_for(text, dry):
    h = hashlib.sha1(('bt1|' + text).encode()).hexdigest()[:12]
    p = os.path.join('work', 'vo', h + '.raw.mp3'); pa = p.replace('.raw.mp3', '.align.json')
    if os.path.exists(p) and os.path.exists(pa):
        return open(p, 'rb').read(), json.load(open(pa)), 0
    if dry:
        return None, None, len(text)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    key = os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected')
    b = {'text': text, 'model_id': V['model'], 'voice_settings': V['settings']}
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{V["id"]}/with-timestamps?output_format=mp3_44100_128',
                                 data=json.dumps(b).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json'})
    r = json.loads(M._post(req, f'"{text[:50]}"'))
    raw = base64.b64decode(r['audio_base64']); al = r['alignment']
    open(p, 'wb').write(raw); json.dump(al, open(pa, 'w'))
    return raw, al, len(text)


def finish(raw):
    """Altura igual à das falas do site, picos limitados e silêncio das pontas cortado. Devolve (amostras, início cortado em s)."""
    x = VP._dec(raw)
    lu = VP._lufs(x.tobytes())
    if lu is not None and lu > -70:
        x = x * 10 ** ((VP.TARGET_LUFS - lu) / 20)
    pk = float(np.abs(x).max()) or 1.0
    if pk > VP.PEAK:
        th = VP.PEAK * .7
        ax = np.abs(x); over = ax > th
        x[over] = np.sign(x[over]) * (th + (VP.PEAK - th) * np.tanh((ax[over] - th) / (VP.PEAK - th)))
    fr = int(SR * .01)
    e, v = VP._speech_bounds(x, fr)
    idx = np.where(v)[0]
    a, b = max(0, idx[0] * fr - int(.03 * SR)), min(len(x), (idx[-1] + 1) * fr + int(.06 * SR))
    y = x[a:b].astype(np.float32).copy()
    r = np.linspace(0, 1, int(.01 * SR), dtype=np.float32)
    y[:len(r)] *= r; y[-len(r):] *= r[::-1]
    return y, a / SR


def words_of(text, al, t, cut, d):
    st, en = al['character_start_times_seconds'], al['character_end_times_seconds']
    chars = ''.join(al['characters'])
    out, i = [], 0
    for w in text.split():
        j = chars.find(w, i)
        if j < 0:
            j = i
        k = min(len(st) - 1, j + len(w) - 1)
        t0 = min(d, max(0, st[min(j, len(st) - 1)] - cut)); t1 = min(d, max(t0, en[k] - cut))
        out.append({'w': w, 't0': round(t + t0, 3), 't1': round(t + t1, 3)})
        i = j + len(w)
    return out


def main():
    src, out, phr = sys.argv[1:4]
    dry = '--dry' in sys.argv
    lines = json.load(open(src))
    cost, parts, meta, t = 0, [], [], LEAD
    for ln in lines:
        raw, al, c = raw_for(ln['text'], dry)
        cost += c
        if dry:
            continue
        y, cut = finish(raw)
        d = len(y) / SR
        meta.append({'id': ln['id'], 'text': ln['text'], 't0': round(t, 3), 't1': round(t + d, 3), 'tempo': 1.0,
                     'words': words_of(ln['text'], al, t, cut, d)})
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
        print(f"{m['id']:>7} {m['t0']:6.2f}–{m['t1']:6.2f}  {m['text']}")
    print('duração', round(len(x) / SR, 2), 's')


if __name__ == '__main__':
    main()
