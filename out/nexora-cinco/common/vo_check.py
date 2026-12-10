"""Confere a pronúncia das tomadas escolhidas com o Scribe (fala → texto).
Uso: python3 ../common/vo_check.py PASTA_DO_FILME vo1_b vo2_d ..."""
import json, os, sys, urllib.request, uuid
FD = os.path.abspath(sys.argv[1])
import importlib.util
_sp = importlib.util.spec_from_file_location('script', os.path.join(FD, 'script.py')); _S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_S)
LC0 = {'en': 'eng', 'pt': 'por'}[getattr(_S, 'LANG', 'en')]
BYN = {sc['n']: sc.get('lang', LC0) for sc in _S.SCENES}   # idioma de cada fala (sc['lang']), senão o do filme
for name in sys.argv[2:]:
    LC = BYN.get(int(name[2:].split('_')[0]), LC0)
    p = os.path.join(FD, 'audio', 'takes', name + '.mp3')
    b = '----nx' + uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n'
            + (f'--{b}\r\nContent-Disposition: form-data; name="language_code"\r\n\r\n{LC}\r\n' if not os.environ.get('AUTO') else '')
            + f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n').encode() \
        + open(p, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', data=body,
                                 headers={'Content-Type': f'multipart/form-data; boundary={b}', 'xi-api-key': 'proxy-injected'})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    print(f"{name} [{LC} → {r.get('language_code')} {r.get('language_probability', 0):.2f}]: {r.get('text')}")
