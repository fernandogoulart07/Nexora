"""Legendas do vídeo (inglês e português) a partir das falas da tl.json → NEXORA-Radio-FM.en.srt / .pt.srt"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(D, 'tl.json')))
PT = {1: 'Você está ouvindo a Nexora FM.', 2: 'Lo-fi beats.', 3: 'Synthwave!', 4: 'Deep house!', 5: 'Techno!', 6: 'Aku Aku Beat!',
      7: 'Metal!', 8: 'Nexora FM. Dezenove estações, todas originais, criadas ao vivo no seu navegador.'}
ts = lambda s: f'{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)) % 1000:03d}'
for lang in ('en', 'pt'):
    out = []
    for i, (n, v) in enumerate(sorted(TL['VO'].items(), key=lambda x: x[1]['t0']), 1):
        out.append(f"{i}\n{ts(v['t0'] - .05)} --> {ts(v['t1'] + .5)}\n{v['text'] if lang == 'en' else PT[int(n)]}\n")
    open(os.path.join(D, f'NEXORA-Radio-FM.{lang}.srt'), 'w').write('\n'.join(out))
    print(lang, len(out), 'legendas')
