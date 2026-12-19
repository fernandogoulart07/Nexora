"""Grava a narração do vídeo Sinal 001 (voz Brittney da Mandy, ElevenLabs) com tempo de cada caractere.
Uso: python3 tts.py [ids...]   (sem ids grava as cenas que faltam). Saída: audio/<id>.mp3 e audio/<id>.json."""
import json, sys, base64, urllib.request
from pathlib import Path
D = Path(__file__).parent
R = json.loads((D / 'roteiro.json').read_text())
scenes = R['scenes']
want = sys.argv[1:] or [s['id'] for s in scenes if not (D / 'audio' / (s['id'] + '.json')).exists()]
for i, s in enumerate(scenes):
    if s['id'] not in want:
        continue
    body = {'text': s['en'], 'model_id': R['model'], 'voice_settings': R['settings'],
            'previous_text': scenes[i - 1]['en'] if i else None, 'next_text': scenes[i + 1]['en'] if i + 1 < len(scenes) else None}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{R['voice']}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={'content-type': 'application/json', 'xi-api-key': 'dummy'})
    out = json.load(urllib.request.urlopen(req, timeout=180))
    (D / 'audio' / (s['id'] + '.mp3')).write_bytes(base64.b64decode(out['audio_base64']))
    (D / 'audio' / (s['id'] + '.json')).write_text(json.dumps(out.get('alignment')))
    a = out['alignment']; print(s['id'], len(s['en']), 'chars', round(a['character_end_times_seconds'][-1], 2), 's')
