#!/usr/bin/env python3
"""Grava as falas fixas da Mandy com vozes da ElevenLabs (Fase N do CLAUDE.md).

Uso:
  python3 scripts/mandy_tts.py en         grava as falas em inglês (voz da Brittney)
  python3 scripts/mandy_tts.py pt         grava as falas em português (Jessica com pronúncia brasileira)
  python3 scripts/mandy_tts.py pt --dry   só mostra quantas falas e caracteres faltam

As falas vêm de scripts/i18n/pt.py (SAY: chave = inglês, valor = português) e das falas da locutora da
NEXORA FM (scripts/radio_fm_lines.py, Fase D9), que vão para a chave 'fm' do manifesto (o site só baixa ao abrir a FM), e
do cartão MANDY NO FOMO (scripts/fomo_lines.py), na chave 'fo', e do ROADMAP (scripts/roadmap_lines.py: visita guiada), na chave
'rm' (todas as variantes do roteiro, para o build poder ligar e desligar partes sem gravar de novo), e as falas do
terminal quando a pessoa cola um token ou uma carteira (scripts/scan_lines.py: já está no site / vai para a fila), na chave 'sq'.
Cada arquivo se chama assets/vo/<idioma>/<hash>.<voz>.mp3, onde <hash> é o mesmo hash FNV que o site usa
(vk) para achar a gravação de uma frase. Trocar de voz muda <voz> no nome, então o cache imutável dos
navegadores não toca a voz antiga. Saída em MP3 mono 24 kHz 48 kbps (mesmo formato das gravações antigas).
A chave fica em ELEVENLABS_API_KEY; no ambiente do Claude, o proxy injeta a chave sozinho.
Manifesto: data/voice_lines.json (lido por scripts/i18n_site.py).
"""
import json, os, subprocess, sys, urllib.request, urllib.error, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'i18n'))
import pt  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import radio_fm_lines  # noqa: E402
import fomo_lines  # noqa: E402
import roadmap_lines  # noqa: E402
import dev_lines  # noqa: E402
import premium_lines  # noqa: E402
import mandy_bordoes  # noqa: E402
import mandy_files_lines  # noqa: E402
import scan_lines  # noqa: E402
import voice_post  # noqa: E402

MANIFEST = os.path.join(ROOT, 'data', 'voice_lines.json')
VOICES = {
    # tag curta entra no nome do arquivo; trocar a voz = trocar a tag
    'en': dict(tag='bt1', name='Brittney', id='kPzsL2i3teMYv0FxEYQ6', model='eleven_multilingual_v2',
               settings=dict(stability=0.45, similarity_boost=0.8, style=0.15, use_speaker_boost=True)),
    # PT: Jessica (escolha do dono) com sotaque BRASILEIRO garantido: a fala é gravada primeiro pela Raquel (voz nativa
    # brasileira, tag rq1) e convertida para o timbre da Jessica (speech-to-speech): a pronúncia vem da falante
    # brasileira. Regra do dono: nunca português de Portugal.
    # Acabamento (scripts/voice_post.py, 12/12/2026): a conversão herdava o ritmo apressado da Raquel, pausas de até 1 s
    # no meio da frase e 4 dB a mais que o inglês (picos de 0,8: somada à música, a saída estalava). js3 = as mesmas
    # gravações da js2 com acabamento (reuse: não gasta crédito); falas novas: Raquel um pouco mais lenta → Jessica → acabamento.
    'pt': dict(tag='js3', name='Jessica', id='cgSgspJ2msm6clMCkdW9', model='eleven_multilingual_v2', lc=None,
               sts=dict(src_tag='rq1', src_id='GDzHdQOi6jjf8zaXhCYD', model='eleven_multilingual_sts_v2'),
               post=True, reuse='js2',
               settings=dict(stability=0.5, similarity_boost=0.8, style=0.1, use_speaker_boost=True, speed=0.9)),
}


def vk(s):
    """Mesmo hash do site: FNV-1a 32 bits sobre as unidades UTF-16 do texto normalizado."""
    s = ' '.join(s.split())
    b = s.encode('utf-16-le')
    t = 2166136261
    for i in range(0, len(b), 2):
        t = ((t ^ int.from_bytes(b[i:i + 2], 'little')) * 16777619) & 0xffffffff
    return '%08x' % t


def _post(req, what):
    try:
        return urllib.request.urlopen(req, timeout=180).read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f'erro {e.code} em {what}: {e.read()[:200]}')


def tts(key, vid, model, lc, settings, text):
    b = {'text': text, 'model_id': model, 'voice_settings': settings}
    if lc:
        b['language_code'] = lc
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128',
                                 data=json.dumps(b).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json'})
    return _post(req, f'"{text[:50]}"')


def speech_to_speech(key, vid, model, audio):
    bd = uuid.uuid4().hex
    vs = json.dumps(dict(stability=0.5, similarity_boost=0.9, style=0.0, use_speaker_boost=True))
    body = (f'--{bd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\n{model}\r\n'
            f'--{bd}\r\nContent-Disposition: form-data; name="voice_settings"\r\n\r\n{vs}\r\n'
            f'--{bd}\r\nContent-Disposition: form-data; name="audio"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'
            ).encode() + audio + f'\r\n--{bd}--\r\n'.encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/speech-to-speech/{vid}?output_format=mp3_44100_128',
                                 data=body, headers={'xi-api-key': key, 'Content-Type': 'multipart/form-data; boundary=' + bd})
    return _post(req, 'speech-to-speech')


def lines(lang):
    return sorted(set(pt.SAY.keys() if lang == 'en' else pt.SAY.values()))


def fm_lines(lang):
    return sorted(set(radio_fm_lines.texts(lang)))


def fo_lines(lang):
    return sorted(set(fomo_lines.texts(lang)))


def rm_lines(lang):
    return sorted(set(roadmap_lines.texts(lang)))


def dv_lines(lang):
    return sorted(set(dev_lines.texts(lang)))


def pr_lines(lang):
    return sorted(set(premium_lines.texts(lang)))


def mf_lines(lang):
    return sorted(set(mandy_files_lines.texts(lang)))


def sq_lines(lang):
    return sorted(set(scan_lines.texts(lang)))


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else ''
    if lang not in VOICES:
        raise SystemExit(__doc__)
    v = VOICES[lang]
    out_dir = os.path.join(ROOT, 'assets', 'vo', lang)
    os.makedirs(out_dir, exist_ok=True)
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    files, fm, fo, rm, dv, pr, sq, mf = {}, {}, {}, {}, {}, {}, {}, {}
    bd = mandy_bordoes.files(lang)                               # her catchphrases: never recorded again, never deleted (the owner, 25/12/2026)
    lost = [rel for rel in bd.values() if not os.path.exists(os.path.join(ROOT, rel))]
    if lost:
        raise SystemExit(f'bordão sem gravação (scripts/mandy_bordoes.py): {lost}. Traga de volta do histórico do git; não grave de novo.')
    todo = []
    for group, src in ((files, lines(lang)), (fm, fm_lines(lang)), (fo, fo_lines(lang)), (rm, rm_lines(lang)), (dv, dv_lines(lang)), (pr, pr_lines(lang)), (sq, sq_lines(lang)), (mf, mf_lines(lang))):
        for text in src:
            k = vk(text)
            rel = f'assets/vo/{lang}/{k}.{v["tag"]}.mp3'
            group[k] = rel
            if not os.path.exists(os.path.join(ROOT, rel)) and (text, rel) not in todo:
                todo.append((text, rel))
    reuse = lambda rel: v.get('reuse') and os.path.join(ROOT, rel.replace('.' + v['tag'] + '.', '.' + v['reuse'] + '.'))
    old = [t for t, rel in todo if reuse(rel) and os.path.exists(reuse(rel))]
    print(f'{lang}: {len(files)} falas + {len(fm)} da NEXORA FM + {len(fo)} do FOMO + {len(rm)} do ROADMAP + {len(dv)} da CARTEIRA DO DEV + {len(pr)} do PREMIUM + {len(sq)} do terminal (token/carteira colados) + {len(mf)} do MANDY FILES, faltam {len(todo)}: {len(old)} reaproveitadas da {v.get("reuse")} (sem custo), '
          f'{len(todo) - len(old)} novas ({sum(len(t) for t, rel in todo if t not in old)} caracteres), voz {v["name"]}')
    if '--dry' in sys.argv:
        return
    key = os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected')
    for i, (text, rel) in enumerate(todo, 1):
        sts = v.get('sts')
        dst = os.path.join(ROOT, rel)
        if reuse(rel) and os.path.exists(reuse(rel)):          # mesma fala já gravada com a tag anterior: só o acabamento
            with open(dst, 'wb') as f:
                f.write(voice_post.post(open(reuse(rel), 'rb').read(), text))
            print(f'  [{i}/{len(todo)}] {rel} (acabamento)')
            continue
        if sts:
            src = os.path.join(ROOT, rel.replace('.' + v['tag'] + '.', '.' + sts['src_tag'] + '.'))
            base = open(src, 'rb').read() if os.path.exists(src) else tts(key, sts['src_id'], v['model'], None, v['settings'], text)
            raw = speech_to_speech(key, v['id'], sts['model'], base)
        else:
            raw = tts(key, v['id'], v['model'], v.get('lc', lang), v['settings'], text)
        if v.get('post'):
            with open(dst, 'wb') as f:
                f.write(voice_post.post(raw, text))
        else:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '-', '-ac', '1', '-ar', '24000', '-b:a', '48k', dst],
                           input=raw, check=True)
        print(f'  [{i}/{len(todo)}] {rel}')
    mf.update(bd)
    # remove gravações velhas desta língua (voz antiga ou frase que saiu); nunca um bordão, nem o que se ouve nos filmes
    keep = set(files.values()) | set(fm.values()) | set(fo.values()) | set(rm.values()) | set(dv.values()) | set(pr.values()) | set(sq.values()) | set(mf.values()) | mandy_bordoes.keep(lang)
    for fn in os.listdir(out_dir):
        if f'assets/vo/{lang}/{fn}' not in keep:
            os.remove(os.path.join(out_dir, fn))
    man[lang] = {'voice': v['name'], 'voice_id': v['id'], 'model': v['model'], 'files': files, 'fm': fm, 'fo': fo, 'rm': rm, 'dv': dv, 'pr': pr, 'sq': sq, 'mf': mf}
    json.dump(man, open(MANIFEST, 'w'), indent=1, sort_keys=True)
    print('manifesto:', os.path.relpath(MANIFEST, ROOT))


if __name__ == '__main__':
    main()
