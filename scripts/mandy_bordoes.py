"""OS BORDÕES DA MANDY (25/12/2026). O dono: "Mesmo com as falas novas após novos créditos, mantenha os bordões da Mandy, percebi que em vários vídeos ela solta bordões
que são padrões, isso deve ser sagrado, tabelado e anotado"; "são importantes nos vídeos, no site nem tanto"; e, escolhendo um a um: "Alguns são mais usados nos vídeos, mais
prioridades pra esses, não precisa repetir todos pra não ficar chato".

A tabela é a escolha dele. O que vale:
  1. o texto e a gravação não mudam: não se grava de novo, nem com crédito novo na ElevenLabs, nem com outra voz (scripts/mandy_tts.py pula, e nunca apaga);
  2. todo filme novo da Mandy usa DOIS, no máximo três: pelo menos um da prioridade 1, e só onde a história pede. Os do último filme descansam no seguinte ('escolher' mostra);
  3. prioridade: 1 = os mais usados (3 ou 4 vídeos), 2 = 2 vídeos, 3 = de vez em quando;
  4. no site eles ficam entre as outras falas, sem prioridade;
  5. bordão novo só com o dono escolhendo, e nenhum sai sem ele pedir. Depois de um filme novo: o nome dele em FILMES (no fim) e em 'vezes', e trancar.
O build para (mandy_files.py → verify) se um deles sumir ou mudar: data/mandy_bordoes.json guarda a tabela e a impressão digital de cada gravação.

    python3 scripts/mandy_bordoes.py             a tabela
    python3 scripts/mandy_bordoes.py escolher    para o próximo filme: quais estão descansados, por prioridade
    python3 scripts/mandy_bordoes.py trancar     depois de acrescentar um bordão ou um filme
    python3 scripts/mandy_bordoes.py audios      refaz a pasta out/mandy-kit/bordoes/ (o som de cada um, pronto para o filme)

'grava' = a gravação de onde vem, quando ela diz mais do que o bordão; 'corte' = o pedaço (segundos). 'onde' = grupos de mandy_files_lines.py em que a gravação inteira entra na página
('mapa' = scripts/dev_lines.py, o mapa da CARTEIRA DO DEV). 'p' = poses, como em mandy_files_lines.py."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'data/mandy_bordoes.json'
TAG = {'en': 'bt1', 'pt': 'js3'}
# os filmes com a voz dela, do mais antigo ao mais novo
FILMES = ['Dev Wallet Map', 'Scan Queue', 'Eighteen Seconds', 'The Boss', 'The Music Box', 'The Suspect', 'Mandy Files', 'Clean Hands', 'The Repeat Offender', 'The Partner', 'Four Signatures', 'The Naughty List',
          'The Coin in the Bread', 'Case Still Open', 'Case Closed', 'One Pocket', 'Half of the Answer']
FOUND = dict(en="Here's what I found. The details are on the screen.", pt="Aqui está o que eu encontrei. Os detalhes estão na tela.")
CENT = dict(en="The dev never sold. Not one cent.", pt="O dev nunca vendeu. Nem um centavo.")
BACK = dict(en="Back already? Let's find something interesting.", pt="Voltou rápido! Bora achar alguma coisa interessante.")
MONEY = dict(en="Open one and follow the money.", pt="Abra uma e siga o dinheiro.")
BORDOES = [
    # prioridade 1: os mais usados
    dict(k='names', prio=1, en="Names can be faked. Addresses can't.", pt="Nomes podem ser falsificados. Endereços, não.", p=[[0, 5]],
         quando='nome copiado, token clonado, qualquer prova de endereço', onde=['clo_all', 'names'], vezes=['Eighteen Seconds', 'The Music Box', 'Four Signatures', 'The Naughty List', 'Case Closed']),
    dict(k='flag', prio=1, en="Red flag: the dev sold.", pt="Alerta: o dev vendeu.", p=[[0, 16]],
         quando='a prova da venda aparece', onde=['ser_mid', 'mapa'], vezes=['Dev Wallet Map', 'Eighteen Seconds', 'Mandy Files', 'Case Still Open', 'Half of the Answer']),
    dict(k='found', prio=1, en="Here's what I found.", pt="Aqui está o que eu encontrei.", grava=FOUND, corte=dict(en=(0, 1.30), pt=(0, 1.65)), p=[[0, 4]],
         quando='abrir ou fechar a investigação; sem "the details are on the screen"', onde=['closed', 'still'], vezes=['The Repeat Offender', 'The Coin in the Bread', 'Case Still Open', 'One Pocket']),
    dict(k='sold', prio=1, en="The dev never sold.", pt="O dev nunca vendeu.", mais='Not one cent.', grava=CENT, corte=dict(en=(0, 1.15)), p=[[0, 7]],
         quando='dev inocentado; "Not one cent." é opcional', onde=['cleared', 'mapa'], vezes=['Dev Wallet Map', 'Scan Queue', 'The Suspect']),
    # prioridade 2: já em dois vídeos
    dict(k='check', prio=2, en="Let me check this dev's wallet.", pt="Deixa eu ver a carteira desse dev.", p=[[0, 8]],
         quando='começar a olhar uma carteira', onde=['sus_look', 'mapa'], vezes=['Eighteen Seconds', 'The Suspect']),
    dict(k='side', prio=2, en="The dev sold through a side wallet. Out.", pt="O dev vendeu por uma carteira lateral. Tá fora.", p=[[0, 16]],
         quando='carteira abastecida pelo dev vendeu', onde=['mapa'], vezes=['Dev Wallet Map', 'Scan Queue']),
    dict(k='burned', prio=2, en="He burned everything he kept.", pt="Ele queimou tudo o que tinha.", p=[[0, 7]],
         quando='queima de tudo', onde=['mapa'], vezes=['Dev Wallet Map', 'The Suspect']),
    dict(k='low', prio=2, en="Low lights, slow bass, nothing to worry about.", pt="Luz baixa, baixo lento e nada pra se preocupar.", p=[[0, 4], [.5, 7]],
         quando='abertura calma, antes de tudo dar errado', onde=['mus'], vezes=['Eighteen Seconds', 'Clean Hands']),
    # prioridade 3: de vez em quando
    dict(k='hunt', prio=3, en="Happy hunting, detective.", pt="Boa investigação, detetive.", p=[[0, 7]],
         quando='despedida, no fim do filme', onde=['from_won', 'unlock'], vezes=['Eighteen Seconds', 'Case Closed']),
    dict(k='again', prio=3, en="Good to see you again, detective.", pt="Que bom te ver de novo, detetive.", p=[[0, 0]],
         quando='abertura, falando com quem assiste', onde=['again', 'hi_long'], vezes=['Mandy Files']),
    dict(k='open', prio=3, en="Open one and follow the money.", pt="Abra uma e siga o dinheiro.", p=[[0, 3]],
         quando='convite para abrir um caso', onde=['wait'], vezes=[]),
    dict(k='money', prio=3, en="Follow the money.", pt="Siga o dinheiro.", grava=MONEY, corte=dict(en=(.775, 1.80)), p=[[0, 3]],
         quando='o rastro do dinheiro começa', onde=[], vezes=['The Boss', 'One Pocket']),
    dict(k='back', prio=3, en="Back already?", pt="Já voltou?", grava=BACK, corte=dict(en=(0, .88)), p=[[0, 0]],
         quando='alguém que volta: a pessoa, ou o culpado', onde=[], vezes=['The Repeat Offender', 'Half of the Answer']),
    dict(k='find', prio=3, en="Let's find something interesting.", pt="Bora achar alguma coisa interessante.", grava=BACK, corte=dict(en=(.88, 2.60)), p=[[0, 7]],
         quando='antes de mexer nos arquivos', onde=[], vezes=['Mandy Files']),
]
# other recordings heard in the films (out/*/acting.py): not catchphrases, but without them a film cannot be made again. Never deleted.
FILMS = ('9ebc2089 3f2fd4d3 5aaeb96d cd605001 0708f80d 8a21f853 554c107e f7810d95 f0f3daf7 9e2bb91d da4a92af 8bdee6d6 3f4e8927 3cb1a1ae ae2de789 dd30e986 9af218b9 d0891e29 0506e3e5 8a9bd279 51ec4098 313e41af e7b9cb9d dec13456 '
         '5c793f73 0015474a dcf7e5f4 5961943d 7dbf2cd4 5a1dc0f1 be5b3362').split()


def full(b, lang):
    return b.get('grava', b)[lang]


def files(lang):
    """{key of the words: recording} of the catchphrases, whole"""
    from mandy_tts import vk
    return {vk(full(b, lang)): f'assets/vo/{lang}/{vk(full(b, lang))}.{TAG[lang]}.mp3' for b in BORDOES}


def keep(lang):
    return set(files(lang).values()) | ({f'assets/vo/en/{h}.bt1.mp3' for h in FILMS} if lang == 'en' else set())


def table():
    from mandy_tts import vk
    sha = lambda p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() if (ROOT / p).exists() else ''
    F = {l: files(l) for l in TAG}
    return [dict(b, som={l: [F[l][vk(full(b, l))], sha(F[l][vk(full(b, l))])] for l in TAG}) for b in BORDOES]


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
                bad += [f'{b["k"]}: não está mais no mapa do dev ({l})' for l in TAG if full(b, l) not in dl.texts(l)]
            elif g not in ml.LINES and g != 'names':
                bad.append(f'{b["k"]}: o grupo {g} não existe mais em mandy_files_lines.py')
    if bad:
        raise SystemExit('BORDÕES DA MANDY (sagrados, scripts/mandy_bordoes.py):\n  ' + '\n  '.join(bad))


def pack(L, lang):
    """puts the catchphrases in the groups of the page, next to the other lines"""
    F = files(lang)
    from mandy_tts import vk
    for b in reversed(BORDOES):
        w = full(b, lang)
        for g in b['onde']:
            if g != 'mapa':
                L[g] = [[w, F[vk(w)], b['p']]] + [x for x in L.get(g, []) if x[0] != w]
    return L


def audios():
    """out/mandy-kit/bordoes/<en|pt>/NN-words.mp3: the sound of each one, cut where the recording says more (in Portuguese only where the voice pauses: the films are in English)"""
    import re
    import shutil
    import subprocess
    import numpy as np
    from mandy_voice_cuts import SR, read
    name = lambda t: re.sub(r'[^A-Za-z0-9À-ÿ]+', '-', t.replace("'", '')).strip('-')
    for lang in TAG:
        d = ROOT / 'out/mandy-kit/bordoes' / lang
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob('*.mp3'):
            f.unlink()
        for i, b in enumerate(table(), 1):
            src, cut = ROOT / b['som'][lang][0], b.get('corte', {}).get(lang)
            if 'grava' not in b or b.get('mais'):
                shutil.copy(src, d / f'{i:02d}-{name(full(b, lang))}.mp3')
            if not cut:
                continue
            a, z = cut
            x = read(src)
            e = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, 'same'))[int(a * SR):int(z * SR)]
            on = np.where(e > max(e.max() * .035, .0025))[0]
            y = x[max(0, int(a * SR) + on[0] - int(.03 * SR)):min(int(z * SR) + int(.02 * SR), int(a * SR) + on[-1] + int(.09 * SR), len(x))].copy()
            f, g = int(.02 * SR), int(.05 * SR)
            y[:f] *= np.linspace(0, 1, f) ** 2
            y[-g:] *= np.linspace(1, 0, g) ** 1.5
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '64k', str(d / f'{i:02d}-{name(b[lang])}.mp3')],
                           input=y.astype(np.float32).tobytes(), check=True)


def choose():
    """for the next film: priority first, then the one that has been quiet for longer; the ones of the last film rest"""
    n = len(FILMES)
    ago = lambda b: n - max((FILMES.index(v) for v in b['vezes']), default=-1)
    for q in (1, 2, 3):
        print(f'prioridade {q}')
        for b in sorted((b for b in BORDOES if b['prio'] == q), key=lambda b: -ago(b)):
            g = ago(b)
            print(f"  {'DESCANSA   ' if g == 1 else 'pode entrar'}  {b['en']}{' (+ ' + b['mais'] + ')' if b.get('mais') else ''}  · {'no último filme' if g == 1 else f'há {g} filmes' if b['vezes'] else 'nenhum filme ainda'} · {b['quando']}")
    print('usar dois, no máximo três; pelo menos um da prioridade 1, e só onde a história pede')


def main():
    if 'audios' in sys.argv:
        return audios()
    if 'escolher' in sys.argv:
        return choose()
    T = table()
    assert all(v in FILMES for b in T for v in b['vezes']), 'filme fora de FILMES'
    if 'trancar' in sys.argv:
        miss = [f'{b["k"]} ({l})' for b in T for l in TAG if not b['som'][l][1]]
        assert not miss, f'sem gravação: {miss}'
        old = {b['k']: b for b in json.loads(LOCK.read_text())['b']} if LOCK.exists() else {}
        out = [k for k, o in old.items() if k not in {b['k'] for b in T}] + [b['k'] for b in T if b['k'] in old and any(old[b['k']][q] != b[q] for q in ('en', 'pt', 'som'))]
        assert not out or 'o-dono-pediu' in sys.argv, f'saiu ou mudou: {out}. Só a pedido do dono (trancar o-dono-pediu)'
        LOCK.write_text(json.dumps({'b': T}, ensure_ascii=False, indent=1) + '\n')
    for b in T:
        print(f"[{b['prio']}] {len(b['vezes'])}x  {b['en']}{' (+ ' + b['mais'] + ')' if b.get('mais') else ''}  |  {b['pt']}\n          {b['quando']} · {', '.join(b['vezes']) or 'nenhum filme ainda'}")


if __name__ == '__main__':
    main()
