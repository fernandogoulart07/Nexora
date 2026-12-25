#!/usr/bin/env python3
"""OS BORDÕES DA MANDY (25/12/2026). O dono: "Mesmo com as falas novas após novos créditos, mantenha os bordões da Mandy, percebi que em vários vídeos ela solta bordões
que são padrões, isso deve ser sagrado, tabelado e anotado"; e depois: "são importantes nos vídeos, no site nem tanto".

São as frases que ela repete de um vídeo para o outro. Esta é a tabela. O que vale para cada uma:
  1. o texto e a gravação não mudam: não se grava de novo, nem com crédito novo na ElevenLabs, nem com outra voz (scripts/mandy_tts.py pula, e nunca apaga);
  2. o lugar deles são os VÍDEOS: todo filme novo da Mandy usa pelo menos dois ('vezes' diz em quais já foi ouvido: acrescentar o filme novo). Prontos para o filme, com nome, em
     out/mandy-kit/bordoes/ (en e pt; os pedaços que os filmes usam sozinhos também);
  3. no site eles continuam entre as outras falas, sem prioridade; fala nova não tira nenhum da lista;
  4. bordão novo entra no fim da tabela; nenhum sai sem o dono pedir.
O build para (mandy_files.py → verify) se um deles sumir, mudar de texto ou de som: data/mandy_bordoes.json guarda a tabela e a impressão digital de cada gravação.

    python3 scripts/mandy_bordoes.py             a tabela
    python3 scripts/mandy_bordoes.py trancar     depois de acrescentar um bordão ou um filme (o que já está trancado não muda)
    python3 scripts/mandy_bordoes.py audios      refaz a pasta out/mandy-kit/bordoes/

'onde' = grupos de mandy_files_lines.py em que ele entra na página ('mapa' = scripts/dev_lines.py, o mapa da CARTEIRA DO DEV). 'p' = poses, como em mandy_files_lines.py."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'data/mandy_bordoes.json'
TAG = {'en': 'bt1', 'pt': 'js3'}
BORDOES = [
    dict(k='names', en="Names can be faked. Addresses can't.", pt="Nomes podem ser falsificados. Endereços, não.", p=[[0, 5]],
         quando='nome copiado, token clonado, qualquer prova de endereço', onde=['clo_all', 'names'], vezes=['Eighteen Seconds', 'The Music Box', 'The Naughty List', 'Four Signatures']),
    dict(k='flag', en="Red flag: the dev sold.", pt="Alerta: o dev vendeu.", p=[[0, 16]],
         quando='a prova da venda aparece', onde=['ser_mid', 'mapa'], vezes=['Dev Wallet Map', 'Eighteen Seconds', 'Mandy Files', 'Case Still Open']),
    dict(k='found', en="Here's what I found. The details are on the screen.", pt="Aqui está o que eu encontrei. Os detalhes estão na tela.", p=[[0, 4]],
         quando='abrir ou fechar a investigação (nos filmes, só "Here\'s what I found.")', onde=['closed', 'still'], vezes=['The Repeat Offender', 'The Coin in the Bread', 'Case Still Open']),
    dict(k='cent', en="The dev never sold. Not one cent.", pt="O dev nunca vendeu. Nem um centavo.", p=[[0, 7]],
         quando='dev inocentado', onde=['cleared', 'mapa'], vezes=['Dev Wallet Map', 'Scan Queue', 'The Suspect']),
    dict(k='list', en="Only clean devs make the NEXORA list.", pt="Só dev limpo entra na lista da NEXORA.", p=[[0, 7]],
         quando='fechar com a regra da casa', onde=['cleared', 'see_watch', 'mapa'], vezes=['Dev Wallet Map', 'Scan Queue', 'The Naughty List']),
    dict(k='check', en="Let me check this dev's wallet.", pt="Deixa eu ver a carteira desse dev.", p=[[0, 8]],
         quando='começar a olhar uma carteira', onde=['sus_look', 'mapa'], vezes=['Eighteen Seconds', 'The Suspect']),
    dict(k='side', en="The dev sold through a side wallet. Out.", pt="O dev vendeu por uma carteira lateral. Tá fora.", p=[[0, 16]],
         quando='carteira abastecida pelo dev vendeu', onde=['mapa'], vezes=['Dev Wallet Map', 'Scan Queue']),
    dict(k='good', en="Good news: the dev never sold.", pt="Boa notícia: o dev nunca vendeu.", p=[[0, 7]],
         quando='dev limpo; ou a isca antes da virada, como em Clean Hands', onde=['mapa'], vezes=['Dev Wallet Map', 'Clean Hands']),
    dict(k='spread', en="He spread tokens to other wallets, and they sold.", pt="Ele espalhou tokens em outras carteiras, e elas venderam.", p=[[0, 8]],
         quando='o dev distribuiu e os outros venderam', onde=['spr_all', 'mapa'], vezes=['Dev Wallet Map', 'Clean Hands']),
    dict(k='burned', en="He burned everything he kept.", pt="Ele queimou tudo o que tinha.", p=[[0, 7]],
         quando='queima de tudo', onde=['mapa'], vezes=['Dev Wallet Map', 'The Suspect']),
    dict(k='back', en="Back already? Let's find something interesting.", pt="Voltou rápido! Bora achar alguma coisa interessante.", p=[[0, 0], [.5, 7]],
         quando='receber de volta (nos filmes, também uma metade só)', onde=['again'], vezes=['The Repeat Offender', 'Mandy Files']),
    dict(k='low', en="Low lights, slow bass, nothing to worry about.", pt="Luz baixa, baixo lento e nada pra se preocupar.", p=[[0, 4], [.5, 7]],
         quando='abertura calma, antes de tudo dar errado; a música da página', onde=['mus'], vezes=['Eighteen Seconds', 'Clean Hands']),
    dict(k='there', en="There you are.", pt="Olha você aí.", p=[[0, 8]],
         quando='achou quem procurava; ou a pessoa voltou', onde=['back', 'hi_long'], vezes=['Clean Hands', 'The Naughty List']),
    # ouvidos em um vídeo só, mas são dela: a frase com que ela abre o mapa do dev e a assinatura de detetive
    dict(k='scan', en="Scanning the dev's moves.", pt="Vasculhando os movimentos do dev.", p=[[0, 8]],
         quando='começar a leitura', onde=['mapa'], vezes=['Scan Queue']),
    dict(k='hunt', en="Happy hunting, detective.", pt="Boa investigação, detetive.", p=[[0, 7]],
         quando='despedida; mandar a pessoa para o próximo caso', onde=['from_won', 'unlock'], vezes=['Eighteen Seconds']),
    dict(k='again', en="Good to see you again, detective.", pt="Que bom te ver de novo, detetive.", p=[[0, 0]],
         quando='receber quem já esteve aqui', onde=['again', 'hi_long'], vezes=['Mandy Files']),
    dict(k='money', en="Open one and follow the money.", pt="Abra uma e siga o dinheiro.", p=[[0, 3]],
         quando='convite para abrir um caso (em The Boss, só "Follow the money.")', onde=['wait'], vezes=['The Boss']),
]
# other recordings heard in the films (out/*/acting.py): not catchphrases, but without them a film cannot be made again. Never deleted.
FILMS = ('9ebc2089 3f2fd4d3 5aaeb96d cd605001 0708f80d 8a21f853 554c107e f7810d95 f0f3daf7 9e2bb91d da4a92af 8bdee6d6 3f4e8927 3cb1a1ae ae2de789 dd30e986 9af218b9 d0891e29 0506e3e5 8a9bd279 51ec4098 313e41af e7b9cb9d dec13456 '
         '5c793f73 0015474a dcf7e5f4 5961943d 7dbf2cd4 5a1dc0f1 be5b3362').split()


def files(lang):
    """{key of the words: recording} of the catchphrases"""
    from mandy_tts import vk
    return {vk(b[lang]): f'assets/vo/{lang}/{vk(b[lang])}.{TAG[lang]}.mp3' for b in BORDOES}


def keep(lang):
    return set(files(lang).values()) | ({f'assets/vo/en/{h}.bt1.mp3' for h in FILMS} if lang == 'en' else set())


def table():
    from mandy_tts import vk
    sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() if (ROOT / p).exists() else ''
    F = {l: files(l) for l in TAG}
    return [dict(b, som={l: [F[l][vk(b[l])], sha(F[l][vk(b[l])])] for l in TAG}) for b in BORDOES]


def verify():
    """stops the build if a catchphrase is gone or is not the same any more"""
    import dev_lines as dl
    import mandy_files_lines as ml
    old, now, bad = json.loads(LOCK.read_text())['b'], {b['k']: b for b in table()}, []
    for o in old:
        n = now.get(o['k'])
        if not n:
            bad.append(f'{o["k"]}: saiu da tabela'); continue
        bad += [f'{o["k"]}: mudou o texto ({l})' for l in TAG if n[l] != o[l]] + [f'{o["k"]}: a gravação sumiu ou mudou ({l}: {o["som"][l][0]})' for l in TAG if n['som'][l] != o['som'][l]]
        bad += [f'{o["k"]}: não ouvido mais em {v}' for v in o['vezes'] if v not in n['vezes']]
    L = {b['k'] for b in old}
    bad += [f'{k}: fora do cadeado (python3 scripts/mandy_bordoes.py trancar)' for k in now if k not in L]
    for b in now.values():
        for g in b['onde']:
            if g == 'mapa':
                bad += [f'{b["k"]}: não está mais no mapa do dev ({l})' for l in TAG if b[l] not in dl.texts(l)]
            elif g not in ml.LINES and g != 'names':
                bad.append(f'{b["k"]}: o grupo {g} não existe mais em mandy_files_lines.py')
    if bad:
        raise SystemExit('BORDÕES DA MANDY (sagrados, scripts/mandy_bordoes.py):\n  ' + '\n  '.join(bad))


def pack(L, lang):
    """puts the catchphrases in the groups of the page, next to the other lines"""
    F = files(lang)
    from mandy_tts import vk
    for b in reversed(BORDOES):
        for g in b['onde']:
            if g != 'mapa':
                L[g] = [[b[lang], F[vk(b[lang])], b['p']]] + [x for x in L.get(g, []) if x[0] != b[lang]]
    return L


# pieces that the films use alone: the words, the catchphrase they come from and where (seconds)
PIECES = [("Here's what I found.", 'found', 0, 1.30), ("Back already?", 'back', 0, .88), ("Let's find something interesting.", 'back', .88, 2.60), ("Follow the money.", 'money', .775, 1.80)]


def audios():
    import re
    import shutil
    import subprocess
    import numpy as np
    from mandy_voice_cuts import SR, read
    O = ROOT / 'out/mandy-kit/bordoes'
    name = lambda t: re.sub(r'[^A-Za-z0-9À-ÿ]+', '-', t.replace("'", '')).strip('-')
    for lang in TAG:
        d = O / lang
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob('*.mp3'):
            f.unlink()
        for i, b in enumerate(BORDOES, 1):
            shutil.copy(ROOT / table()[i - 1]['som'][lang][0], d / f'{i:02d}-{name(b[lang])}.mp3')
    for w, k, a, z in PIECES:
        i = [b['k'] for b in BORDOES].index(k)
        x = read(ROOT / table()[i]['som']['en'][0])
        e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, 'same'))[int(a * SR):int(z * SR)]
        on = np.where(e > max(e.max() * .035, .0025))[0]
        y = x[max(0, int(a * SR) + on[0] - int(.03 * SR)):min(len(x), int(a * SR) + on[-1] + int(.09 * SR))].copy()
        f, g = int(.02 * SR), int(.07 * SR)
        y[:f] *= np.linspace(0, 1, f) ** 2
        y[-g:] *= np.linspace(1, 0, g) ** 1.5
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', str(O / 'en' / f'{i + 1:02d}b-{name(w)}.mp3')], input=y.astype(np.float32).tobytes(), check=True)
        print(w, round(len(y) / SR, 2), 's')


def main():
    if 'audios' in sys.argv:
        return audios()
    T = table()
    if 'trancar' in sys.argv:
        old = {b['k']: b for b in json.loads(LOCK.read_text())['b']} if LOCK.exists() else {}
        miss = [f'{b["k"]} ({l})' for b in T for l in TAG if not b['som'][l][1]]
        assert not miss, f'sem gravação: {miss}'
        for b in T:
            o = old.get(b['k'])
            assert not o or all(o[q] == b[q] for q in ('en', 'pt', 'som')), f'{b["k"]} já está trancado e mudou'
        assert set(old) <= {b['k'] for b in T}, 'um bordão saiu da tabela'
        LOCK.write_text(json.dumps({'b': T}, ensure_ascii=False, indent=1) + '\n')
    for b in T:
        print(f"{len(b['vezes'])}x  {b['en']}  |  {b['pt']}\n      {b['quando']} · {', '.join(b['vezes'])}{'' if all(b['som'][l][1] for l in TAG) else ' · SEM GRAVAÇÃO'}")


if __name__ == '__main__':
    main()
