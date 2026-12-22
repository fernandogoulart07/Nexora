"""Fala da Mandy no vídeo, montada SÓ com gravações que já existem no site (assets/vo; a ElevenLabs está sem créditos até
03/01/2027). Cada fala = pedaços [arquivo, de, até, texto]; o corte vai para o ponto mais baixo a até 50 ms do tempo pedido e as
emendas têm 10 ms de fade. Tempos das palavras achados com faster-whisper. Uso: python3 voice.py en|pt
→ audio/vo_<idioma>.f32 (mono, 48 kHz) e cues_<idioma>.json (textos, tempo de cada palavra e a altura da voz a 60 por segundo)."""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(D, '..', '..', 'assets', 'vo'); SR = 48000; DUR = 52.0
S = {
    'pt': [
        (0.7, [('743ae30e', 0, 3.05, 'Oi, eu sou a Mandy, sua guia na NEXORA.')]),
        (4.4, [('1792da44', 2.12, 3.72, 'A rede está agitada hoje'), ('b9101e57', 1.06, 1.72, 'na Base,'), ('1792da44', 3.72, 4.98, 'e eu estou adorando.')]),
        (11.2, [('336e0ba3', 0, 9, 'Aqui estão os tokens'), ('f38c1edd', 5.86, 6.6, 'da Base.')]),
        (13.6, [('e09fb74f', 0, 9, 'Só dev limpo entra na lista da NEXORA.')]),
        (16.9, [('763cd80f', 0, 9, 'O dev nunca vendeu. Nem um centavo.')]),
        (19.9, [('dd14fb88', 0, 9, 'Ele queimou tudo o que tinha.')]),
        (23.2, [('21fa4412', 0, 2.06, 'Aqui estão as carteiras inteligentes'), ('f38c1edd', 5.86, 6.6, 'da Base.')]),
        (26.5, [('9c73c404', 0, 4.4, 'Cada esfera é uma carteira inteligente, e o tamanho dela é o score.')]),
        (31.3, [('aa9bf918', 0, 9, 'Dá uma olhada nos números dessa carteira na tela.')]),
        (36.2, [('9658030d', 0, 3.15, 'As carteiras e as operações são reais e públicas.')]),
        (39.5, [('9658030d', 3.27, 5.1, 'Os scores são estimativas,')]),
        (41.4, [('9658030d', 5.36, 9, 'então use como um mapa, não como uma promessa.')]),
        (45.2, [('e32f2561', 0, 4.6, 'Pronto. Quando quiser, abre um token, volta pro mapa ou me chama no terminal.')]),
    ],
    'en': [
        (0.7, [('ea65d395', 0, 2.5, "Hi, I'm Mandy, your NEXORA guide.")]),
        (4.4, [('ad727bfe', 1.8, 2.76, 'The network is busy'), ('bf28443d', 0.57, 1.15, 'on Base'), ('ad727bfe', 2.76, 3.2, 'today,'), ('ad727bfe', 3.45, 4.8, "and I'm loving it.")]),
        (11.2, [('cb62474e', 0, 9, 'Here are the tokens'), ('bf28443d', 0.57, 1.2, 'on Base.')]),
        (13.6, [('23b540f6', 0, 9, 'Only clean devs make the NEXORA list.')]),
        (16.9, [('d54c0ecc', 0, 9, 'The dev never sold. Not one cent.')]),
        (19.9, [('9e722b90', 0, 9, 'He burned everything he kept.')]),
        (23.2, [('c8b29da1', 0, 1.18, 'Here are the smart wallets'), ('bf28443d', 0.57, 1.2, 'on Base.')]),
        (26.5, [('4c476355', 0, 3.3, 'Each sphere is a smart wallet, and its size is the score.')]),
        (31.3, [('ab2d37f4', 0, 9, "Take a look at this wallet's numbers on the screen.")]),
        (36.2, [('3cb1a1ae', 0, 2.5, 'The wallets and trades are real and public.')]),
        (39.5, [('3cb1a1ae', 2.9, 4.2, 'The scores are estimates,')]),
        (41.4, [('3cb1a1ae', 4.38, 9, 'so use them as a map, not as a promise.')]),
        (45.2, [('b76b8759', 0, 4.62, 'All set. Whenever you want, open a token, go back to the map or call me in the terminal.')]),
    ]}
TAG = {'pt': 'js3', 'en': 'bt1'}


def load(l, h):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(V, l, f'{h}.{TAG[l]}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)


def snapcut(x, t, edge):
    if t <= 0: return 0
    if t * SR >= len(x): return len(x)
    c, w, h = int(t * SR), int(.05 * SR), int(.004 * SR)
    ks = range(max(h, c - w), min(len(x) - h, c + w), h)
    return min(ks, key=lambda k: np.sum(x[k - h:k + h] ** 2))


def main(l):
    y = np.zeros(int(DUR * SR)); cues = []; f = int(.01 * SR)
    for t0, parts in S[l]:
        t = t0; words = []; rms0 = None
        for i, (h, a, b, txt) in enumerate(parts):
            x = load(l, h); i0, i1 = snapcut(x, a, 0), snapcut(x, b, 1); s = x[i0:i1].copy()
            s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
            act = np.where(np.abs(s) > .006)[0]; r = np.sqrt(np.mean(s[act[0]:act[-1]] ** 2))
            if len(parts) > 1: s = s[max(0, act[0] - f) if i else 0: min(len(s), act[-1] + int(.03 * SR)) if i < len(parts) - 1 else len(s)]
            rms0 = rms0 or r; s *= np.clip(rms0 / r, .7, 1.4)
            k = int(t * SR); y[k:k + len(s)] += s; act = np.where(np.abs(s) > .006)[0]
            ws = txt.split(); st, en = t + act[0] / SR, t + act[-1] / SR; tot = sum(len(w) + 1.5 for w in ws); c = 0
            for w in ws:
                words.append([w, round(st + (en - st) * c / tot, 3)]); c += len(w) + 1.5
            t = t + len(s) / SR + (0.02 if not txt.endswith(',') else .12)
        cues.append({'t0': t0, 't1': round(en, 3), 'words': words})
        print(f'{t0:5.1f}–{en:5.2f} ', ' '.join(w for w, _ in words))
    for a, b in zip(cues, cues[1:]): assert a['t1'] < b['t0'], (a, b)
    os.makedirs(os.path.join(D, 'audio'), exist_ok=True); y.astype(np.float32).tofile(os.path.join(D, 'audio', f'vo_{l}.f32'))
    env = [float(np.sqrt(np.mean(y[max(0, int((i / 60 - .02) * SR)):int((i / 60 + .02) * SR)] ** 2))) for i in range(int(DUR * 60))]
    m = np.percentile([e for e in env if e > .01], 92)
    json.dump({'cues': cues, 'env': [round(min(1, e / m), 3) for e in env]}, open(os.path.join(D, f'cues_{l}.json'), 'w'), ensure_ascii=False)


if __name__ == '__main__': main(sys.argv[1])
