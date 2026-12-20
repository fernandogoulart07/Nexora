#!/usr/bin/env python3
"""Monta web/plan.js: frases (tempo da narração), envelope da voz, índice da Mandy, dados do caso e prints.
uso: python3 plan.py work/phrases.json voice.wav work/data.json work/shots.json   (ou --fake work/script.json no lugar dos dois 1ºs)"""
import json, subprocess, sys
import numpy as np
FPS = 30
a = sys.argv[1:]
if a[0] == '--fake':
    lines = json.load(open(a[1])); t = .25; ph = []
    for ln in lines:
        ws = ln['text'].split(); d = len(ws) / 2.7
        ph.append({'id': ln['id'], 'text': ln['text'], 't0': t, 't1': t + d,
                   'words': [{'w': w, 't0': round(t + d * k / len(ws), 3), 't1': round(t + d * (k + 1) / len(ws), 3)} for k, w in enumerate(ws)]})
        t += d + ln.get('gap', .4)
    dur = t + .6; env = [0.3 + 0.3 * abs(np.sin(k * .7)) for k in range(int(dur * FPS))]
else:
    ph = json.load(open(a[0]))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a[1], '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); n = 48000 // FPS; m = len(x) // n
    r = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)); r = r / (np.percentile(r, 98) + 1e-9)
    sm = np.zeros_like(r); v = 0
    for k, q in enumerate(r):
        v = max(q, v * .8); sm[k] = v
    env = [round(float(min(1, q)), 3) for q in sm]; dur = len(x) / 48000
data = json.load(open(a[2])); shots = json.load(open(a[3]))
mandy = json.load(open('work/mandy_index.json'))
open('web/plan.js', 'w').write('window.PLAN=' + json.dumps({'dur': round(dur, 3), 'phrases': ph, 'env': env, 'mandy': mandy, 'data': data, 'shots': shots}, ensure_ascii=False) + ';\n')
print('plan.js', round(dur, 2), 's,', int(round(dur * FPS)), 'quadros')
