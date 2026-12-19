"""Fala curta da Mandy para os curtas (Brittney, mesma configuração do vo.py), com tempos por palavra.
Uso: python3 common/short_vo.py PASTA "texto" [--seed=N] [--speed=1.0] [--tag=a] → PASTA/audio/vo_TAG.wav + .json
A chave da ElevenLabs é injetada pelo proxy (o cabeçalho leva um valor falso)."""
import base64, json, os, subprocess, sys, urllib.request
FD = os.path.abspath(sys.argv[1]); TEXT = sys.argv[2]
opts = dict(a[2:].split('=', 1) for a in sys.argv[3:] if a.startswith('--') and '=' in a)
seed, speed, tag = int(opts.get('seed', 4101)), float(opts.get('speed', 1.0)), opts.get('tag', 'a')
VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', model='eleven_multilingual_v2')
SET = dict(stability=0.55, similarity_boost=0.8, style=0.08, use_speaker_boost=True, speed=speed)
body = dict(text=TEXT, model_id=VOICE['model'], voice_settings=SET, seed=seed)
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE['id']}/with-timestamps?output_format=mp3_44100_192",
                             data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'xi-api-key': 'proxy-injected'})
r = json.load(urllib.request.urlopen(req, timeout=120))
A = os.path.join(FD, 'audio'); os.makedirs(A, exist_ok=True); base = os.path.join(A, f'vo_{tag}')
open(base + '.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '.mp3', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s24le', base + '.wav'], check=True)
al = r.get('alignment') or r.get('normalized_alignment')
words, cur, s0, last = [], '', None, 0
for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
    if c.isspace():
        if cur: words.append([cur, s0, last])
        cur, s0 = '', None; continue
    if s0 is None: s0 = s
    cur += c; last = e
if cur: words.append([cur, s0, last])
json.dump(dict(text=TEXT, settings=SET, seed=seed, words=words), open(base + '.json', 'w'), indent=1)
print(f'{tag}: {words[0][1]:.2f}–{words[-1][2]:.2f} s ({words[-1][2] - words[0][1]:.2f} s), {len(TEXT)} caracteres')
