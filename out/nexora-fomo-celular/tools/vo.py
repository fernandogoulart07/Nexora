"""Falas do vídeo Mandy mostra o FOMO na voz da Mandy em inglês (Brittney, ElevenLabs), com o tempo de cada caractere.
A chave é injetada pelo proxy do ambiente (o cabeçalho leva um valor falso). Uso: python3 vo.py [n ...] [--speed=1.0] [--tag=a]"""
import base64, json, os, subprocess, sys, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'vo'); os.makedirs(OUT, exist_ok=True)
LINES = {1: "This is FOMO, where traders follow traders.",
         2: "You see what the best are buying, in real time.",
         3: "Over four million people already trade here.",
         4: "Soon, I'll post my Nexora signals on FOMO.",
         5: "Follow along, and see every trade: wins and losses."}
VOICE = 'kPzsL2i3teMYv0FxEYQ6'
args = [a for a in sys.argv[1:] if not a.startswith('--')]; opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--'))
speed = float(opts.get('speed', 1.0)); tag = opts.get('tag', 'a'); seed = int(opts.get('seed', 0))
for n in ([int(a) for a in args] or LINES):
    body = dict(text=LINES[n], model_id='eleven_multilingual_v2', seed=seed + 8200 + n,
                voice_settings=dict(stability=0.5, similarity_boost=0.8, style=0.12, use_speaker_boost=True, speed=speed))
    if n > 1: body['previous_text'] = LINES[n - 1]
    if n < 5: body['next_text'] = LINES[n + 1]
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_192',
                                 data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'xi-api-key': 'proxy-injected'})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    base = os.path.join(OUT, f'vo{n}_{tag}')
    open(base + '.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '.mp3', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s24le', base + '.wav'], check=True)
    al = r.get('alignment') or r.get('normalized_alignment')
    ws, cur, s0, last = [], '', None, 0
    for c, s, e in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if c.isspace():
            if cur: ws.append([cur, s0, last])
            cur, s0 = '', None; continue
        if s0 is None: s0 = s
        cur += c; last = e
    if cur: ws.append([cur, s0, last])
    json.dump(dict(n=n, text=LINES[n], speed=speed, words=ws), open(base + '.json', 'w'), indent=1)
    print(n, tag, f'speed {speed}: {ws[0][1]:.2f}–{ws[-1][2]:.2f} = {ws[-1][2] - ws[0][1]:.2f}s', ' '.join(f'{w}@{a:.2f}' for w, a, b in ws))
