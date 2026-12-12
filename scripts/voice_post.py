"""Acabamento das gravações da Mandy (usado pelo mandy_tts.py; ver a voz em português no CLAUDE.md, Fase N).

A voz em português nasce da Raquel (texto → fala) e vira o timbre da Jessica (fala → fala). A conversão mantém o ritmo
da Raquel, que é rápido e com pausas longas no meio da frase (até 1 s), e saía uns 4 dB mais alta que a voz em inglês,
com picos de 0,8: somada à música, a saída passava do limite e estalava. Este acabamento:
  1. encurta as pausas internas longas (> 0,34 s viram 0,30 s);
  2. desacelera só as falas rápidas (acima de 17,5 caracteres por segundo, no máximo 10%);
  3. iguala a altura à da voz em inglês (−25,5 LUFS) e limita os picos em 0,5.

Uso direto (teste): python3 scripts/voice_post.py ENTRADA.mp3 SAIDA.mp3 "texto da fala"
"""
import os
import re
import subprocess
import sys

import numpy as np

SR = 24000
TARGET_LUFS = -25.5      # mediana da voz em inglês (Brittney) nas falas da NEXORA FM
PEAK = 0.5               # pico máximo depois do acabamento
MAX_CPS = 17.5           # acima disso a fala é desacelerada
MIN_TEMPO = 0.90         # no máximo 10% mais lenta
GAP_MAX, GAP_TO = 0.34, 0.30


def _dec(raw):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       input=raw, capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def _speech_bounds(x, fr):
    n = len(x) // fr
    e = 20 * np.log10(np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12))
    return e, e > e.max() - 40


def _cap_gaps(x):
    """Encurta silêncios internos longos, com emenda suave de 12 ms."""
    fr = int(SR * .01)
    e, v = _speech_bounds(x, fr)
    idx = np.where(v)[0]
    if len(idx) < 2:
        return x
    a, b = idx[0], idx[-1]
    cut = []                                  # (início, fim) em amostras a remover
    k = a
    while k <= b:
        if not v[k]:
            s = k
            while k <= b and not v[k]:
                k += 1
            dur = (k - s) * .01
            if dur > GAP_MAX:
                keep = int(GAP_TO / 2 * SR)
                cut.append((s * fr + keep, k * fr - keep))
        k += 1
    if not cut:
        return x
    xf = int(SR * .012)
    out, pos = [], 0
    for s, t in cut:
        seg = x[pos:s].copy()
        if out and len(seg) > xf:              # emenda com o pedaço anterior
            prev = out[-1]
            r = np.linspace(0, 1, xf, dtype=np.float32)
            prev[-xf:] = prev[-xf:] * (1 - r) + seg[:xf] * r
            seg = seg[xf:]
        out.append(seg)
        pos = t
    tail = x[pos:].copy()
    if out and len(tail) > xf:
        r = np.linspace(0, 1, xf, dtype=np.float32)
        out[-1][-xf:] = out[-1][-xf:] * (1 - r) + tail[:xf] * r
        tail = tail[xf:]
    out.append(tail)
    return np.concatenate(out)


def _speech_dur(x):
    fr = int(SR * .02)
    _, v = _speech_bounds(x, fr)
    idx = np.where(v)[0]
    return (idx[-1] - idx[0] + 1) * .02 if len(idx) else len(x) / SR


def _lufs(path_or_bytes):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                        '-af', 'ebur128', '-f', 'null', '-'], input=path_or_bytes, capture_output=True, text=False)
    m = re.findall(rb'I:\s+(-?[\d.]+) LUFS', p.stderr)
    return float(m[-1]) if m else None


def post(raw, text):
    """raw = mp3 (bytes) → mp3 24 kHz mono 48 kbps (bytes), com o acabamento acima."""
    x = _cap_gaps(_dec(raw))
    cps = len(' '.join(text.split())) / max(.3, _speech_dur(x))
    tempo = max(MIN_TEMPO, min(1.0, MAX_CPS / cps))
    if tempo < .995:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                            '-af', f'atempo={tempo:.4f}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                           input=x.tobytes(), capture_output=True, check=True)
        x = np.frombuffer(p.stdout, np.float32).copy()
    lu = _lufs(x.tobytes())
    if lu is not None and lu > -70:
        x *= 10 ** ((TARGET_LUFS - lu) / 20)
    pk = float(np.abs(x).max()) or 1.0
    if pk > PEAK:                                 # limitador simples: comprime só os picos acima de 70% do teto
        th = PEAK * .7
        ax = np.abs(x)
        over = ax > th
        x[over] = np.sign(x[over]) * (th + (PEAK - th) * np.tanh((ax[over] - th) / (PEAK - th)))
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                        '-ac', '1', '-ar', str(SR), '-b:a', '48k', '-f', 'mp3', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return p.stdout


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    src, dst, txt = sys.argv[1:]
    with open(dst, 'wb') as f:
        f.write(post(open(src, 'rb').read(), txt))
    print('ok', os.path.getsize(dst), 'bytes')
