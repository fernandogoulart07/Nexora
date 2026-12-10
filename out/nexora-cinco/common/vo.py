"""Grava as falas da Mandy com tempos por caractere, uma tomada por fala (inglês: Brittney; português: Raquel convertida para a Jessica).
Uso: python3 ../common/vo.py PASTA_DO_FILME [cena ...] [--speed=1.0] [--tag=a] [--seed=0]
A chave da ElevenLabs é injetada pelo proxy do ambiente (o cabeçalho abaixo leva um valor falso)."""
import base64, importlib.util, json, os, subprocess, sys, urllib.request, uuid

FD = os.path.abspath(sys.argv[1])
spec = importlib.util.spec_from_file_location('script', os.path.join(FD, 'script.py'))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
SCENES, VOICE = S.SCENES, S.VOICE
VOICES = getattr(S, 'VOICES', {})   # voz por cena (sc['v']); sem isso, a mesma voz em todas
OUT = os.path.join(FD, 'audio', 'takes')
os.makedirs(OUT, exist_ok=True)
args = [a for a in sys.argv[2:] if not a.startswith('--')]
opts = dict(a[2:].split('=', 1) for a in sys.argv[2:] if a.startswith('--') and '=' in a)
speed = float(opts.get('speed', 1.0)); tag = opts.get('tag', 'a'); seed0 = int(opts.get('seed', 0))
only = {int(a) for a in args}
BASE = dict(stability=0.55, similarity_boost=0.8, style=0.08, use_speaker_boost=True, speed=speed)


def sts(audio, VOICE, STS):
    bd = uuid.uuid4().hex
    vs = json.dumps(dict(stability=0.5, similarity_boost=0.9, style=0.0, use_speaker_boost=True))
    body = (f'--{bd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\n{STS["model"]}\r\n'
            f'--{bd}\r\nContent-Disposition: form-data; name="voice_settings"\r\n\r\n{vs}\r\n'
            f'--{bd}\r\nContent-Disposition: form-data; name="audio"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'
            ).encode() + audio + f'\r\n--{bd}--\r\n'.encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/speech-to-speech/{VOICE['id']}?output_format=mp3_44100_192", data=body,
                                 headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'multipart/form-data; boundary=' + bd})
    return urllib.request.urlopen(req, timeout=180).read()


def words_from_alignment(al):
    chars, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    words, cur, s0, last = [], '', None, 0
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur: words.append([cur, s0, last])
            cur, s0 = '', None
            continue
        if s0 is None: s0 = s
        cur += c; last = e
    if cur: words.append([cur, s0, last])
    return words


for i, sc in enumerate(SCENES):
    if only and sc['n'] not in only:
        continue
    VOICE = VOICES.get(sc.get('v'), S.VOICE); STS = VOICE.get('sts')
    SETTINGS = dict(BASE, **(STS.get('settings', {}) if STS else {}))
    body = dict(text=sc['say'], model_id=VOICE['model'], voice_settings=SETTINGS, seed=seed0 + 4100 + sc['n'])
    same = lambda o: o.get('v') == sc.get('v') and o.get('lang') == sc.get('lang')   # contexto só da mesma voz e língua
    if 'prev' in sc: body['previous_text'] = sc['prev']   # continuação de uma frase dita em outra voz
    if 'ctx' in sc: body['next_text'] = sc['ctx']    # fala curta em outra língua: uma frase nessa língua guia a pronúncia
    elif 'prev' in sc: pass
    else:
        if i and same(SCENES[i - 1]): body['previous_text'] = SCENES[i - 1]['say']
        if i + 1 < len(SCENES) and same(SCENES[i + 1]): body['next_text'] = SCENES[i + 1]['say']
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{STS['src_id'] if STS else VOICE['id']}/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'xi-api-key': 'proxy-injected'})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    base = os.path.join(OUT, f'vo{sc["n"]}_{tag}')
    audio = base64.b64decode(r['audio_base64'])
    if STS:   # pronúncia da voz de origem (brasileira), timbre da voz final; os tempos são os da origem
        open(base + '.src.mp3', 'wb').write(audio)
        audio = sts(audio, VOICE, STS)
    open(base + '.mp3', 'wb').write(audio)
    # uma tomada WAV por fala (48 kHz, mono)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '.mp3', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s24le', base + '.wav'], check=True)
    al = r.get('alignment') or r.get('normalized_alignment')
    w = words_from_alignment(al)
    json.dump(dict(scene=sc['n'], text=sc['say'], settings=SETTINGS, alignment=al, words=w), open(base + '.json', 'w'), indent=1)
    dur = w[-1][2] - w[0][1]; win = sc['vo'][1] - sc['vo'][0]
    print(f"cena {sc['n']} ({tag}, speed {speed}): fala {dur:.2f}s / janela {win:.2f}s  {'OK' if dur <= win else 'LONGA'}  "
          f"{60 * len(sc['say'].split()) / dur:.0f} ppm")
