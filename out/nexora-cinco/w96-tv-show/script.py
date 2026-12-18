"""NEXORA LIVE · a Mandy apresenta um programa de TV synthwave (16:9, inglês).
Prévia de conceito com DADOS SIMULADOS: as carteiras (W-01…), o token ($DEMO), os sinais e o gráfico são de mentira e
aparecem marcados na tela; as telas do site que passam nos telões do estúdio são capturas reais.
Uso: python3 script.py [falas…]   → audio/takes/voN.mp3 + voN.json (ElevenLabs com tempos de cada letra; Brittney)"""
import base64, json, os, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, 'audio', 'takes')
VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SETTINGS = dict(stability=.45, similarity_boost=.8, style=.22, use_speaker_boost=True, speed=1.0)

# pose = loop da Mandy do site (idle, listening e wave mexem a boca; point não)
LINES = [
    dict(n=1, pose='wave', say="Good evening, and welcome to NEXORA, live! I'm Mandy."),
    dict(n=2, pose='idle', say="Tonight, we're following the smart wallets."),
    dict(n=3, pose='point', say="Look at this! Three of my top wallets just bought the same brand-new token, minutes apart."),
    dict(n=4, pose='idle', say="Liquidity checks out, and the contract looks clean. That's a signal."),
    dict(n=5, pose='listening', say="Sending it to Altcoinist and FOMO... Done!"),
    dict(n=6, pose='idle', say="And there it goes! Up over a thousand percent since the signal!"),
    dict(n=7, pose='wave', say="That's NEXORA. Follow the wallets. See you on chain!"),
]


def words(al):
    out, cur, t0, last = [], '', None, None
    for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if c == ' ':
            if cur: out.append([cur, t0, last]); cur = ''
            continue
        if not cur: t0 = a
        cur += c; last = b
    if cur: out.append([cur, t0, last])
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = {int(x) for x in sys.argv[1:]}
    for i, L in enumerate(LINES):
        if only and L['n'] not in only: continue
        body = dict(text=L['say'], model_id=VOICE['model'], voice_settings=SETTINGS, seed=96000 + L['n'])
        if i: body['previous_text'] = LINES[i - 1]['say']
        if i + 1 < len(LINES): body['next_text'] = LINES[i + 1]['say']
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE['id']}/with-timestamps?output_format=mp3_44100_192",
                                     data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'xi-api-key': 'proxy-injected'})
        r = json.load(urllib.request.urlopen(req, timeout=120))
        base = os.path.join(OUT, f"vo{L['n']}")
        open(base + '.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
        w = words(r['alignment'])
        json.dump(dict(n=L['n'], text=L['say'], settings=SETTINGS, words=w), open(base + '.json', 'w'), indent=1)
        print(f"fala {L['n']}: {w[-1][2]:.2f} s  “{L['say']}”")
