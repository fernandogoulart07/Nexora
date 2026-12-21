"""Voz em inglês do vídeo da FILA DO SCAN: Brittney (a mesma voz da Mandy no site, mesmas configurações do mandy_tts.py).
Uso: python3 vo.py  → vo/<chave>.mp3 e lines.json ({chave: {t, f, d}}). Fala já gravada com o mesmo texto não é gravada de novo.
A chave da ElevenLabs vem do proxy do ambiente (cabeçalho xi-api-key com valor qualquer)."""
import json, os, subprocess, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
VID, MODEL = 'kPzsL2i3teMYv0FxEYQ6', 'eleven_multilingual_v2'
SET = dict(stability=0.45, similarity_boost=0.8, style=0.15, use_speaker_boost=True)
LINES = {
    'intro': "New on NEXORA: the scan queue.",
    'paste': "Paste any token or wallet from Robinhood Chain into my terminal.",
    'reply': "I put it in line, and tell you your spot and when the result comes.",
    'queue': "This is the scan queue. One analysis at a time, first come, first served. Each one takes up to about ten minutes.",
    'below': "Someone else sends a wallet? It goes below yours.",
    'hrgl': "Hourglass is done. Rejected: a wallet the dev funded sold.",
    'turn': "Now it's your turn.",
    'token': "For a token, I read the market, check the contract for honeypots and taxes, see who really sells, find the dev, and follow the dev's ETH to every wallet they funded.",
    'ready': "Your analysis is ready.",
    'ovrd': "Overdrive passed every check. The dev never sold, and no linked wallet sold.",
    'quar': "Even so, the best result is quarantine. Nothing is ever approved automatically.",
    'wallet': "For a wallet, I read thirty days of trades and work out the NEXORA score.",
    'wres': "This one scored eighty-two point three, with eleven wins in fourteen closed trades. Wallets like this become candidates for the map.",
    'fast': "And bad tokens fail fast. Office Noun took under twenty seconds: the dev controls the liquidity.",
    'outro': "Paste any address. I'll check it on-chain.",
}
out = {}
old = json.load(open(os.path.join(D, 'lines.json'))) if os.path.exists(os.path.join(D, 'lines.json')) else {}
chars = 0
for k, t in LINES.items():
    f = os.path.join(D, 'vo', k + '.mp3')
    if not (old.get(k, {}).get('t') == t and os.path.exists(f)):
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128',
                                     data=json.dumps({'text': t, 'model_id': MODEL, 'voice_settings': SET}).encode(),
                                     headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
        open(f, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); chars += len(t)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
    out[k] = {'t': t, 'f': 'vo/' + k + '.mp3', 'd': round(d, 3)}
    print(f'{k:7s} {d:5.2f}s  {t}')
json.dump(out, open(os.path.join(D, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
print('caracteres gravados agora:', chars, ' total falado', round(sum(v['d'] for v in out.values()), 1), 's')
