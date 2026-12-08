"""Grava as 9 falas da Mandy (Brittney, eleven_multilingual_v2) com tempos por caractere.
Uso: python3 vo.py [cena ...] [--speed=1.0] [--tag=a]
A chave da ElevenLabs é injetada pelo proxy do ambiente (o cabeçalho abaixo leva um valor falso)."""
import base64, json, os, sys, urllib.request
from script import SCENES, VOICE

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, 'audio', 'takes')
os.makedirs(OUT, exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
speed = float(opts.get('speed', 1.0))
tag = opts.get('tag', 'a')
only = {int(a) for a in args}

SETTINGS = dict(stability=0.55, similarity_boost=0.8, style=0.08, use_speaker_boost=True, speed=speed)


def words_from_alignment(al):
    chars, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    words, cur, s0 = [], '', None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur:
                words.append([cur, s0, last])
            cur, s0 = '', None
            continue
        if s0 is None:
            s0 = s
        cur += c; last = e
    if cur:
        words.append([cur, s0, last])
    return words


for i, sc in enumerate(SCENES):
    if only and sc['n'] not in only:
        continue
    prev_t = SCENES[i - 1]['say'] if i else None
    next_t = SCENES[i + 1]['say'] if i + 1 < len(SCENES) else None
    body = dict(text=sc['say'], model_id=VOICE['model'], voice_settings=SETTINGS, seed=4100 + sc['n'])
    if prev_t: body['previous_text'] = prev_t
    if next_t: body['next_text'] = next_t
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE['id']}/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'xi-api-key': 'proxy-injected'})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    base = os.path.join(OUT, f'vo{sc["n"]}_{tag}')
    open(base + '.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
    al = r.get('alignment') or r.get('normalized_alignment')
    w = words_from_alignment(al)
    json.dump(dict(scene=sc['n'], text=sc['say'], settings=SETTINGS, alignment=al, words=w), open(base + '.json', 'w'), indent=1)
    dur = w[-1][2] - w[0][1]
    win = sc['vo'][1] - sc['vo'][0]
    n_words = len(sc['say'].split())
    print(f"cena {sc['n']}: fala {dur:.2f}s / janela {win:.2f}s  {'OK' if dur <= win else 'LONGA'}  "
          f"{60 * n_words / dur:.0f} ppm  início {w[0][1]:.2f}s")
