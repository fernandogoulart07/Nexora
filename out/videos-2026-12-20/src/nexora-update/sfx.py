#!/usr/bin/env python3
"""Faixa de efeitos com os sons reais do site (audio/sfx/NOME.f32, estéreo 48 kHz, renderizados por render_sfx.js).
uso: python3 sfx.py work/events.json DURAÇÃO sfx.wav   (cada evento: {"n": nome, "t": segundo, "g": ganho})"""
import json, sys, wave
import numpy as np
SR = 48000
ev, dur, out = json.load(open(sys.argv[1])), float(sys.argv[2]), sys.argv[3]
x = np.zeros((int(dur * SR) + SR, 2), np.float32)
for e in ev:
    s = np.fromfile(f'audio/sfx/{e["n"]}.f32', np.float32).reshape(-1, 2) * e.get('g', 1)
    a = int(e["t"] * SR); b = min(len(x), a + len(s))
    if b > a: x[a:b] += s[:b - a]
x = x[:int(dur * SR)]
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
print(out, len(ev), 'efeitos, pico', round(float(np.abs(x).max()), 3))
