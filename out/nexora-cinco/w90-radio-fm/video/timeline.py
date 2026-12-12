"""NEXORA RADIO FM · linha do tempo do vídeo (v1) → tl.json (lido pelo music.py, pelo fm.html e pelo rec.js).
Os blocos vêm do ../clips/edl_video.json (a camada da Mandy, montar.py --rgba-seq): cada estação dura o mesmo que a animação.
Trocas como no site (nxRSet, scripts/radio.py): o clique vem 0,46 s antes do bloco, o ganho cai (constante de .12 s), 380 ms
depois a estação nova recomeça do passo 0 (1ª nota em clique + .46 = início do bloco) e o ganho sobe (constante de .6 s).
Efeitos: só os do site (video/site_sfx.js, extraídos do index.html), nos mesmos momentos em que o site os toca:
swell = ligar (initialize), tick = passar o mouse/teclado (no botão da estação), blip = a Mandy começa a falar, rev = fechar.
Uso: python3 timeline.py"""
import json, os, subprocess
import importlib.util
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('script', os.path.join(D, 'script.py')); S = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S)
SR = 48000
EDL = json.load(open(os.path.join(D, '..', 'clips', 'edl_video.json')))
TEMA = {'00_vinheta': 'fm', '01_lofi': 'lofi', '02_synthwave': 'synth', '03_house': 'house', '04_techno': 'techno',
        '05_aku': 'aku', '06_metal': 'metal', '07_fm': 'fm'}
FALA = {'00_vinheta': 1, '01_lofi': 2, '02_synthwave': 3, '03_house': 4, '04_techno': 5, '05_aku': 6, '06_metal': 7, '07_fm': 8}
START = .46        # clique → 1ª nota da estação nova (site)


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def onoff(x):
    hop = 240; r = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, 'same'))[::hop]
    db = 20 * np.log10(r + 1e-9); thr = db.max() - 36
    return np.argmax(db > thr) * hop / SR, (len(db) - np.argmax(db[::-1] > thr)) * hop / SR


blocks, t = [], 0.0
for e in EDL['estacoes']:
    blocks.append(dict(id=e['id'], nome=e['nome'], bpm=e['bpm'], tema=TEMA[e['id']], t0=round(t, 4), t1=round(t + e['dur'], 4)))
    t += e['dur']
DUR = round(t, 4)

# estações tocando: [1ª nota, nome, clique]; a vinheta começa com a NEXORA FM já entrando (ligou o terminal)
ST = [[.25, blocks[0]['nome'], None]]
for b in blocks[1:]:
    ST.append([b['t0'], b['nome'], round(b['t0'] - START, 4)])

# falas: tomada escolhida, sem o silêncio da ponta. Abertura e encerramento: logo depois do início do bloco. Nomes das estações:
# como locutora, ela anuncia no instante da troca (a fala cobre a sintonia e termina quando a estação nova entra)
DELAY = {'00_vinheta': .60, '07_fm': .65}
VO, SFX = {}, [[0.0, 'swell']]
for b in blocks:
    n = FALA[b['id']]; tg = S.TAKES[n]
    x = load(os.path.join(D, 'audio', 'takes', f'vo{n}_{tg}.wav')); a, z = onoff(x)
    words = json.load(open(os.path.join(D, 'audio', 'takes', f'vo{n}_{tg}.json')))['words']
    t0 = b['t0'] + DELAY[b['id']] if b['id'] in DELAY else b['t0'] - .1 - (z - a) / 2
    VO[n] = dict(t0=float(round(t0, 4)), t1=float(round(t0 + (z - a), 4)), src=float(a), take=tg, text=next(s['say'] for s in S.SCENES if s['n'] == n),
                 words=[[w[0], round(t0 + w[1] - a, 4), round(t0 + w[2] - a, 4)] for w in words])
    SFX.append([float(round(t0 - .02, 4)), 'blip'])        # o site toca o blip quando a resposta com voz começa
for st in ST[1:]:
    SFX.append([round(st[2] - .35, 4), 'tick'])      # passa o mouse no botão da estação antes de clicar
END = dict(close=round(DUR - 1.5, 4), black=round(DUR - .35, 4))
SFX.append([END['close'], 'rev'])                    # o terminal fecha
SFX.sort()

tl = dict(fps=S.FPS, duration=DUR, frames=int(round(DUR * S.FPS)), blocks=blocks, ST=ST, VO=VO, sfx=SFX, end=END, start=START)
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(f"{b['t0']:6.2f}–{b['t1']:6.2f}  {b['nome']:13s} {b['bpm']:3d} BPM  {b['tema']}")
for n, v in VO.items(): print(f"fala {n}: {v['t0']:6.2f}–{v['t1']:6.2f}  {v['text']}")
print('efeitos:', SFX)
print('duração', DUR, 's,', tl['frames'], 'quadros')
