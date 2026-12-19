"""Legendas do Sinal 001: inglês (pela fala, palavra a palavra) e português (tradução, distribuída no tempo de cada cena)."""
import json, re
from pathlib import Path
D = Path(__file__).parent
R = {s['id']: s for s in json.load(open(D / 'roteiro.json'))['scenes']}
TL = json.load(open(D / 'timeline.json'))
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
def chunks_en(words):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        if re.search(r'[.?!:;]$', w['w']) or (w['w'].endswith(',') and len(cur) >= 4) or len(cur) >= 9 or i == len(words) - 1:
            out.append((cur[0]['a'], cur[-1]['b'] + .25, ' '.join(x['w'] for x in cur))); cur = []
    return out
def chunks_pt(text, a, b):
    parts = [p.strip() for p in re.split(r'(?<=[.?!:,;])\s+', text) if p.strip()]
    lines, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) > 70: lines.append(cur); cur = p
        else: cur = (cur + ' ' + p).strip()
    if cur: lines.append(cur)
    n = sum(len(l) for l in lines); out, t = [], a
    for l in lines:
        d = (b - a) * len(l) / n; out.append((t, t + d, l)); t += d
    return out
en, pt = [], []
for s in TL['scenes']:
    en += chunks_en(s['words']); pt += chunks_pt(R[s['id']]['pt'], s['start'], s['end'] + .3)
for name, rows in (('NEXORA-Sinal-001-VELOUR.en.srt', en), ('NEXORA-Sinal-001-VELOUR.pt.srt', pt)):
    (D / name).write_text('\n'.join(f"{i + 1}\n{ts(a)} --> {ts(min(b, rows[i + 1][0] - .02) if i + 1 < len(rows) else b)}\n{txt}\n" for i, (a, b, txt) in enumerate(rows)))
    print(name, len(rows))
