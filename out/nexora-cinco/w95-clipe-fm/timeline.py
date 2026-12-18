"""NEXORA FM · videoclipe 1:1 (inglês) · linha do tempo.
Cada estação entra NA BATIDA (no 1º tempo de um compasso dela) e dura um número inteiro de compassos; a troca é a varredura
do sintonizador do site (chiado + música abafada), que ocupa o fim do compasso anterior. A Mandy troca de dança no começo
de um compasso, com o "soco" de câmera. Saída: tl.json (lido por music.py, mandy.py e clip.html).
Uso: python3 timeline.py"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
FPS, SIZE = 60, 1080
V1 = os.path.join(D, '..', 'w90-radio-fm', 'video', 'audio', 'takes')
TK = os.path.join(D, 'audio', 'takes')
sys.path.insert(0, os.path.join(D, '..', '..', '..', 'scripts'))
from radio_fm import TH                                       # cores e fundos de cada estação da NEXORA FM do site
BIG = {"NEXORA FM": ["NEXORA", "FM"], "LO-FI BEATS": ["LO-FI", "BEATS"], "SYNTHWAVE": ["SYNTHWAVE"], "DEEP HOUSE": ["DEEP", "HOUSE"],
       "TECHNO": ["TECHNO"], "RETRO 8-BIT": ["RETRO", "8-BIT"], "AKU AKU BEAT": ["AKU AKU", "BEAT"], "METAL": ["METAL"]}

# ordem do NXR.st do site (frequência = 88.1 + 1.1 · posição, como no sintonizador da NEXORA FM)
ORDER = ["NEXORA FM", "LO-FI BEATS", "SYNTHWAVE", "DEEP AMBIENT", "BOOM BAP", "CHILLHOP", "JAZZ LOUNGE", "DEEP HOUSE",
         "TECHNO", "DRUM & BASS", "TRAP", "CITY POP", "DOWNTEMPO", "RETRO 8-BIT", "SPACE DRIFT", "METAL", "AKU AKU BEAT",
         "ORCHESTRAL", "NY"]
BPM = {"NEXORA FM": 66, "LO-FI BEATS": 78, "SYNTHWAVE": 100, "DEEP HOUSE": 122, "TECHNO": 128, "RETRO 8-BIT": 120,
       "AKU AKU BEAT": 116, "METAL": 150}

# st = arquivo do render_station.js (audio/st/N.f32); o = compasso de onde a música começa (0 = 1º compasso)
# m = uma dança por compasso: (loop do site, velocidade); vo = tomada da voz no 1º tempo
SEG = [
    dict(name="NEXORA FM", th="fm", st=0, o=4, bars=1, m=[("sway", 1.0)], vo=("v1", "vo1_a", .30)),
    dict(name="LO-FI BEATS", th="lofi", st=1, o=4, bars=1, m=[("chill", 78 / 76)], vo=("v1", "vo2_a", .02)),
    dict(name="SYNTHWAVE", th="synth", st=2, o=4, bars=2, m=[("shades", 1.0), ("robot", 100 / 130.91)], vo=("v1", "vo3_a", .02)),
    dict(name="DEEP HOUSE", th="house", st=3, o=8, bars=2, m=[("house", 122 / 104), ("claps", 122 / 120)], vo=("v1", "vo4_a", .02)),
    dict(name="TECHNO", th="techno", st=4, o=8, bars=2, m=[("robot2", 128 / 126.32), ("robot3", 128 / 122.03)], vo=("v1", "vo5_a", .02)),
    dict(name="RETRO 8-BIT", th="chip", st=5, o=4, bars=2, m=[("pump", 120 / 127.43), ("pump2", 120 / 128.57)], vo=("new", "chip_a", .02)),
    dict(name="AKU AKU BEAT", th="aku", st=6, o=4, bars=2, m=[("aku", 116 / 125), ("aku", 116 / 125)], vo=("v1", "vo6_b", .02)),
    dict(name="METAL", th="metal", st=7, o=16, bars=3, m=[("metal", 150 / 140)] * 3, vo=("v1", "vo7_a", .02)),
    dict(name="NEXORA FM", th="fm", st=0, o=8, bars=2, m=[("party", 132 / 118.03), ("sway", 1.0)], vo=("v1", "vo8_a", .20), outro=1),
]
FIRST = 1.0          # 1º tempo da 1ª estação (antes: o monitor liga e o sintonizador chega em 88.1)
SWEEP = .40          # varredura entre estações (termina no 1º tempo da próxima)
TAIL = .85           # depois do último compasso: o monitor desliga (rev) e fica preto


def words(take_json):
    al = json.load(open(take_json))['alignment']
    ch, s, e = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out, cur, t0 = [], '', None
    for c, a, b in zip(ch, s, e):
        if c == ' ':
            if cur: out.append([cur, t0, last]); cur = ''
            continue
        if not cur: t0 = a
        cur += c; last = b
    if cur: out.append([cur, t0, last])
    return out


t = FIRST; segs = []
for k, s in enumerate(SEG):
    bar = 240 / BPM[s['name']]; beat = bar / 4
    src0 = .05 + s['o'] * bar                       # instante do arquivo da estação que cai no 1º tempo
    end = t + s['bars'] * bar
    where, take, dt = s['vo']
    tj = os.path.join(V1 if where == 'v1' else TK, take + '.json'); tm = tj[:-5] + '.mp3'
    w = words(tj); vo_t = t + dt
    dances = []
    for j, (loop, sp) in enumerate(s['m']):
        dances.append(dict(t0=round(t + j * bar, 5), t1=round(t + (j + 1) * bar, 5), loop=loop, speed=round(sp, 5)))
    segs.append(dict(k=k, name=s['name'], th=s['th'], st=s['st'], bpm=BPM[s['name']], bar=bar, beat=beat,
                     freq=round(88.1 + 1.1 * ORDER.index(s['name']), 1), t0=round(t, 5), t1=round(end, 5), src0=src0,
                     bars=s['bars'], dances=dances, outro=s.get('outro', 0), big=BIG[s['name']],
                     theme={k: TH[s['th']][k] for k in ('a', 'b', 'g', 'bg', 'm', 'set', 'te')},
                     vo=dict(t=round(vo_t, 5), mp3=os.path.relpath(tm, D), words=[[x, round(vo_t + a, 4), round(vo_t + b, 4)] for x, a, b in w],
                             text=' '.join(x for x, _, _ in w))))
    t = end
END = t; DUR = END + TAIL
beats = []
for s in segs:
    n = round(s['bars'] * 4)
    for i in range(n): beats.append([round(s['t0'] + i * s['beat'], 5), i % 4 == 0, s['k']])
tl = dict(order=ORDER, freqs=[round(88.1 + 1.1 * i, 1) for i in range(len(ORDER))], fps=FPS, size=SIZE, duration=round(DUR, 4), frames=int(round(DUR * FPS)), first=FIRST, sweep=SWEEP, end=round(END, 5),
          segs=segs, beats=beats)
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), indent=1)
for s in segs:
    print(f"{s['t0']:6.2f}–{s['t1']:6.2f}  {s['name']:13s} {s['freq']:5.1f} MHz  {s['bars']} × {s['bar']:.3f} s  "
          f"{' | '.join(d['loop'] + f' ×{d['speed']:.2f}' for d in s['dances'])}  “{s['vo']['text']}”")
print(f'fim {END:.2f} s · duração {DUR:.2f} s · {tl["frames"]} quadros')
