"""Legendas .srt do vídeo da FILA DO SCAN: as falas do roteiro (tl_<idioma>.json) e as falas do painel MANDY AO VIVO que o
mix.py põe no som (lvs_<idioma>.json, sem as que caem em cima de uma fala do roteiro). Fala longa vira mais de uma legenda, com o
tempo dividido pelo número de letras; cada legenda tem no máximo 2 linhas de ~42 letras.
Uso: python3 srt.py en → NEXORA-Scan-Queue-en.srt"""
import json, os, re, sys, textwrap
D = os.path.dirname(os.path.abspath(__file__)); LANG = sys.argv[1]
TL = json.load(open(os.path.join(D, f'tl_{LANG}.json')))
LV_TEXT = {  # scripts/scan_queue.py, LV_VOICE (o texto das falas gravadas que o painel toca)
    'devf': "Let me check this dev's wallet.", 'deep': "Scanning the dev's moves.", 'dclean': 'The dev never sold. Not one cent.',
    'dsold': 'Red flag: the dev sold.', 'side': 'The dev sold through a side wallet. Out.', 'sideok': "His side wallets didn't sell either.",
    'burn': 'He burned part of his tokens.', 'done': 'Done. Take a look at the screen.', 'wwatch': 'Wallet scanned. Worth watching, not following yet.',
}
say = [(e['t'], e['d'], e['text']) for e in TL['E'] if e['k'] == 'say']
for x in json.load(open(os.path.join(D, f'lvs_{LANG}.json'))):
    if not any(x['t'] < t + d + .1 and x['t'] + x['d'] > t - .1 for t, d, _ in say): say.append((x['t'], x['d'], LV_TEXT[x['k']]))
say.sort()


def parts(text, maxc=84):
    """frases inteiras enquanto couberem em 2 linhas; senão corta nas vírgulas/dois-pontos"""
    if len(text) <= maxc: return [text]
    bits = re.split(r'(?<=[.?!:,])\s+', text); out = ['']
    for b in bits:
        if out[-1] and len(out[-1]) + 1 + len(b) > maxc: out.append(b)
        else: out[-1] = (out[-1] + ' ' + b).strip()
    return out


def ts(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def wrap2(p):
    w = 42
    while len(textwrap.wrap(p, w)) > 2: w += 2
    return '\n'.join(textwrap.wrap(p, w))


cues = []
for t, d, text in say:
    ps = parts(text); tot = sum(len(p) for p in ps); a = t
    for p in ps:
        b = a + d * len(p) / tot; cues.append((a, b, wrap2(p))); a = b
out = os.path.join(D, f'NEXORA-Scan-Queue-{LANG}.srt')
with open(out, 'w') as f:
    for i, (a, b, txt) in enumerate(cues, 1):
        nxt = cues[i][0] - .02 if i < len(cues) else b + .25
        f.write(f'{i}\n{ts(a)} --> {ts(min(b + .25, nxt))}\n{txt}\n\n')
print(out, len(cues), 'legendas')
