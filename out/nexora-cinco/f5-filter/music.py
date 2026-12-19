"""The Filter · 39 of 482 · trilha original + efeitos do site + voz → audio/mix.wav.

Trilha (composta aqui, 88 BPM, Lá menor → Dó maior): Lá é o centro dos efeitos do site (rise e pulse em 55 Hz, metal em
Lá, o swell é um Dó com sétima maior = Lá menor com nona), e o chime em Dó maior marca a virada dourada. A grade de tempo
começa em G0 para a virada dourada (43,6 s) cair numa batida; 13,55 s (varredura), 39,56 s (corte) e 53,1 s (logo) também caem.
  0–6     pad Am9 + bordão + bolhas (notas soltas da pentatônica), o swell do site por cima
  6–13,5  pulso grave em colcheias; bumbo leve depois de "We"
  13,5–22 tensão: bumbo, semicolcheias, arpejo, filtro abrindo (Am9 · Fmaj7 · Dm9 · E7)
  22,5–28,5 inspeção: só bordão, batida de coração e tons de vidro
  28,5–34,5 o pulso volta mais leve
  34,5–39,6 crescendo; corte seco, "out." no silêncio; impacto grave logo depois da palavra e no "Forever."
  43,55–53 Dó maior: pads quentes, arpejo, bumbo macio; 53,1+ acorde final (Cmaj9) e fade
Efeitos: só os do site (sfx/render_sfx.js → sfx/audio/sfx/NOME.f32, com o master do site), no volume relativo real à
música (a trilha fica no nível da rádio do site: RMS ~0,022 nos trechos cheios). Nada de efeito sintetizado.
Voz: audio/vo_track.wav (vo_build.py). Enquanto ela fala a música abaixa como no site (0,55 → 0,2, constante de 0,25 s).
Saídas: audio/mix.wav (−15 LUFS, pico verdadeiro ≤ −1 dBTP) e m_only / s_only / v_only.wav para conferir."""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import T, note, env, lp, hp, bp, saw_pad, pluck, sub, kick, hat, glass, SR

TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
sy.init(DUR, seed=4820); N = sy.N; tt = sy.tt
TARGET = float(os.environ.get('LUFS', -15.0))
MUS_REF = .022                                   # RMS da rádio do site (estação × 0,55: ~0,011–0,027) nos trechos cheios
VOICE_DB = float(os.environ.get('VOZ', 5.0))     # voz falada acima da música cheia (sem abaixar)

BPM = 88; beat = 60 / BPM; bar = 4 * beat
G0 = E['gold6'][0] - 64 * beat                 # grade: a virada dourada cai na batida 64 (o corte em 39,56 cai na 58)
b2t = lambda b: G0 + b * beat
t2b = lambda t: (t - G0) / beat
END = E['lockup'][0]

# acordes por compasso (compasso k começa em G0 + k·bar)
MINOR = [(45, [57, 60, 64, 67, 71]), (41, [57, 60, 64, 65]), (38, [57, 60, 62, 65, 64 + 12]), (40, [56, 59, 62, 64])]
MAJOR = [(48, [55, 60, 62, 64, 67]), (47, [55, 59, 62, 67]), (45, [55, 57, 60, 64]), (41, [57, 60, 64, 65, 69])]
FINAL = (36, [48, 55, 59, 62, 64, 67, 71])
K_GOLD = int(round(t2b(E['gold6'][0]) / 4))      # compasso da virada dourada (16)


def chord_at(t):
    k = int(np.floor(t2b(t) / 4))
    if t >= END - .02: return FINAL
    return MAJOR[(k - K_GOLD) % 4] if k >= K_GOLD else MINOR[k % 4]


def place(bus, sig, t, pan=0.0, gain=1.0):
    if gain > 1e-5: bus.add(sig, t, pan=pan, gain=gain)


def ep(m, d=1.4, bright=1.0):
    """piano elétrico/sino macio"""
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t + 1.1 * np.sin(2 * np.pi * f * s_t) * np.exp(-s_t / .22)) * np.exp(-s_t / .8)
    s += .2 * np.sin(2 * np.pi * 4 * f * s_t) * np.exp(-s_t / .07)
    return lp(s, 3400 * bright) * env(len(s_t), .003, .2)


def snare(g=1.0):
    s_t = T(.22)
    return (bp(sy.rng.standard_normal(len(s_t)), 900, 7000) * np.exp(-s_t / .05) * .7
            + np.sin(2 * np.pi * 190 * s_t) * np.exp(-s_t / .03) * .5) * g


music = sy.Bus(); pads = sy.Bus()
gold0 = b2t(K_GOLD * 4)

# ---------------------------------------------------------------- pads (escuro e claro cruzados = filtro abrindo)
dark, bright = np.zeros(N), np.zeros(N)
k = 0
while b2t(4 * k) < END:
    t0 = max(0.0, b2t(4 * k)); t1 = min(END, b2t(4 * k + 4))
    if t1 > t0 + .05:
        root, ms = chord_at(t0 + .01)
        s = saw_pad(ms, t1 - t0 + 1.8, .9 if t0 > .1 else 2.2, 1.8, det=.07, saw=.2, sine=.6)
        i = int(t0 * SR); n = min(len(s), N - i); dark[i:i + n] += s[:n]
    k += 1
# acorde final (do logo ao fim)
s = saw_pad(FINAL[1], DUR - END + .2, .25, 3.2, det=.06, saw=.16, sine=.7); i = int(END * SR); dark[i:i + len(s[:N - i])] += s[:N - i]
bright = lp(dark, 3200); dark = lp(dark, 750)
xf = sy.curve([(0, 0), (13.5, 0), (20.0, .85), (22.3, .2), (28.4, .1), (34.5, .3), (39.4, 1), (39.6, 0), (43.5, 0), (43.8, .7), (53.1, .6),
               (56, .3), (DUR, .2)])
pg = sy.curve([(0, 0), (2.2, .55), (5.8, .6), (6.0, .7), (13.5, .8), (20.2, 1), (21.0, .5), (22.5, .35), (28.3, .35), (28.6, .6), (34.5, .7),
               (39.45, 1), (39.6, 0), (40.45, 0), (40.5, .5), (43.4, .35), (43.6, 1), (53.0, .9), (53.15, 1.7), (55.5, 1.4), (57.7, 0), (DUR, 0)])
music.addst(dark * (1 - xf) * pg * .06, dark * (1 - xf) * pg * .06)
music.addst(bright * xf * pg * .06, bright * xf * pg * .06)

# ---------------------------------------------------------------- bordão grave (Lá + Mi), escuro, nas partes de espera
s_t = sy.tt
drone = (np.sin(2 * np.pi * 55 * s_t) + .5 * np.sin(2 * np.pi * 82.41 * s_t + .3) + .15 * np.sin(2 * np.pi * 110 * s_t)) \
    * (1 + .15 * np.sin(2 * np.pi * .23 * s_t))
dg = sy.curve([(0, 0), (1.5, .8), (6.0, .8), (6.6, .3), (13.5, .2), (20.4, .2), (22.5, 1), (28.4, 1), (29.0, .2), (39.55, .3), (39.6, 0),
               (40.45, 0), (40.5, 1), (43.5, .8), (43.7, 0), (DUR, 0)])
music.addst(drone * dg * .05, drone * dg * .05)

# ---------------------------------------------------------------- bolhas subindo (cena 1): notas soltas da pentatônica
PENTA = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91]
x = .6
while x < 6.0:
    m = PENTA[int(sy.rng.integers(0, len(PENTA)))]
    place(music, pluck(note(m), .9, 6.0, .08), x, pan=float(sy.rng.uniform(-.7, .7)), gain=.05 * min(1, x / 2.5) * (1 - max(0, x - 5.4) / .6))
    x += float(sy.rng.uniform(.18, .42)) * (1.3 - .6 * min(1, x / 5))

# ---------------------------------------------------------------- grave pulsante (colcheias) e baixo
bass_g = sy.gfun([(0, 0), (5.99, 0), (6.0, .55), (9.9, .75), (13.5, 1), (20.3, 1), (20.43, 0), (28.45, 0), (28.5, .6), (34.4, .7), (39.5, 1),
                  (39.56, 0), (45.55, 0), (45.6, .55), (52.9, .6), (53.0, 0), (99, 0)])
for b in range(int(np.ceil(t2b(6.0) * 2)), int(t2b(END) * 2) + 1):
    t = b2t(b / 2); g = bass_g(t)
    if g < .01: continue
    root = chord_at(t + .01)[0]
    oct_ = 12 if (b % 4 == 3 and 13.5 < t < 20.4) else 0
    place(music, sub(note(root + oct_), beat * .48, .12), t, gain=.32 * g * (1 if b % 2 == 0 else .7))

# ---------------------------------------------------------------- bateria
kick_g = sy.gfun([(0, 0), (10.1, 0), (10.15, .5), (13.5, .9), (20.3, 1), (20.43, 0), (28.5, 0), (31.3, 0), (31.4, .5), (34.4, .7), (39.5, 1),
                  (39.56, 0), (45.55, 0), (45.6, .55), (52.9, .55), (53.0, 0), (99, 0)])
for b in range(0, int(t2b(END)) + 1):
    t = b2t(b); g = kick_g(t)
    if g < .01 or t < 0: continue
    if t >= gold0 and b % 2: continue                          # parte dourada: só nos tempos 1 e 3
    place(music, kick(.4, .12, 46, 70), t, gain=.55 * g)
# crescendo: bumbo em colcheias e caixa em rufo do "sold," até o corte
for b in range(int(np.ceil(t2b(E['sold6']) * 2)), int(t2b(E['c2mg']) * 2)):
    t = b2t(b / 2)
    if b % 2: place(music, kick(.3, .09, 50, 70), t, gain=.35)
nroll = int(np.ceil(t2b(E['sold6'] + .6) * 4)); nend = int(t2b(E['c2mg']) * 4)
for q in range(nroll, nend):
    t = b2t(q / 4); f = (q - nroll) / max(1, nend - nroll)
    place(music, snare(), t, pan=-.15, gain=.05 + .25 * f ** 2)
# chimbal: colcheias no contratempo (cena 2), semicolcheias (cena 3), colcheias (cena 5), colcheias macias (parte dourada)
hat_g = sy.gfun([(0, 0), (10.1, 0), (10.15, .5), (13.5, .55), (20.3, .8), (20.43, 0), (28.5, 0), (28.55, .4), (34.4, .5), (39.5, .8), (39.56, 0),
                 (45.55, 0), (45.6, .35), (52.9, .35), (53.0, 0), (99, 0)])
for q in range(0, int(t2b(END) * 4) + 1):
    t = b2t(q / 4); g = hat_g(t)
    if g < .01 or t < 0: continue
    dense = 13.5 < t < 20.4 or 37.8 < t < 39.56
    if not dense and q % 2: continue
    if 6 < t < 13.5 and q % 4 != 2: continue
    acc = 1.0 if q % 4 == 2 else .55
    place(music, hp(hat(.06, .014), 6500), t, pan=.3 if q % 2 else -.1, gain=.09 * g * acc)

# ---------------------------------------------------------------- arpejo (cena 3, cena 5 e parte dourada)
arp_g = sy.gfun([(0, 0), (13.5, 0), (14.2, .4), (20.3, .8), (20.43, 0), (28.5, 0), (29.3, .35), (34.4, .45), (39.5, .7), (39.56, 0),
                 (43.55, 0), (44.0, .6), (52.9, .7), (53.0, 0), (99, 0)])
PAT = [0, 2, 1, 3, 2, 4, 3, 1]
for q in range(0, int(t2b(END) * 4) + 1):
    t = b2t(q / 4); g = arp_g(t)
    if g < .01 or t < 0: continue
    if t >= gold0 and q % 2: continue                          # dourado: colcheias
    if 28.5 < t < 34.5 and q % 2: continue
    ms = chord_at(t + .01)[1]; m = ms[PAT[(q // (2 if t >= gold0 else 1)) % len(PAT)] % len(ms)] + 12
    place(music, ep(m, .9, .8 if t < gold0 else 1.1), t, pan=-.35 if q % 2 else .35, gain=.05 * g)

# ---------------------------------------------------------------- inspeção (22,5–28,5): batida de coração e vidro
for b in range(int(np.ceil(t2b(22.6))), int(t2b(28.3)) + 1):
    t = b2t(b)
    if b % 2 == 0:
        place(music, kick(.3, .1, 42, 40), t, gain=.32); place(music, kick(.3, .08, 44, 30), t + .22, gain=.18)
for t, m in ((23.0, 81), (25.2, 84), (27.0, 79)):
    place(music, glass(note(m), 3.0, .7), t, pan=-.3 + .3 * (m % 3), gain=.035)

# ---------------------------------------------------------------- impacto grave no "out." e no "Forever." (música, não efeito)
for t, g in ((E['out6'], 1.0), (E['forever6'], .6)):
    s_t = T(3.2); f = 55 * (1 + .9 * np.exp(-s_t / .05))
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / 1.1) * env(len(s_t), .004, .4)
    place(music, boom, t, gain=.42 * g)
    root, ms = MINOR[0] if g == 1 else (41, [53, 57, 60, 64])
    hit = saw_pad([root] + ms[:3], 3.0, .01, 2.5, det=.08, saw=.3, sine=.5)
    place(music, lp(hit, 900) * np.exp(-T(3.0) / 1.2), t, gain=.05 * g)

# ---------------------------------------------------------------- notas do logo (sino em Dó maior)
for i, m in enumerate((72, 79, 84, 88, 91)):
    place(music, ep(m, 2.6, 1.2), END + .35 + .18 * i, pan=-.4 + .2 * i, gain=.05)

sy.verb(music, .22, 2.6)

# nível da rádio do site: RMS ~MUS_REF nos trechos cheios
ref = np.concatenate([np.r_[int(14 * SR):int(20 * SR)], np.r_[int(46 * SR):int(52.5 * SR)]])
mus_rms = np.sqrt(np.mean(((music.L + music.R) / 2)[ref] ** 2))
mL, mR = music.L * MUS_REF / mus_rms, music.R * MUS_REF / mus_rms

# ---------------------------------------------------------------- abaixar com a fala (como o site: .55 → .2)
W = TL['words']
spans = []
for w in W:
    a, b = w['s'], w['e']
    if spans and a - spans[-1][1] < .45: spans[-1][1] = b
    else: spans.append([a, b])
ev = sorted([(a - .05, .2 / .55) for a, b in spans] + [(b + .15, 1.0) for a, b in spans])
gb = np.empty(N); v = 1.0; kk = 0; cur = None; blk = 64
for i in range(0, N, blk):
    t = i / SR
    while kk < len(ev) and ev[kk][0] <= t: cur = ev[kk]; kk += 1
    if cur: v = cur[1] + (v - cur[1]) * np.exp(-(blk / SR) / .25)
    gb[i:i + blk] = v
mL *= gb; mR *= gb

# ---------------------------------------------------------------- efeitos do site
SFXD = os.path.join(D, 'sfx', 'audio', 'sfx')
sL, sR = np.zeros(N), np.zeros(N)
for e in TL['sfx']:
    x = np.fromfile(os.path.join(SFXD, e['k'] + '.f32'), np.float32).astype(np.float64).reshape(-1, 2)
    if e['k'] == 'hum':                                           # no site o zumbido fica ligado; aqui sai no corte da cena 2
        x = x[:int((E['in2'][0] - e['t']) * SR)] * np.linspace(1, 0, int((E['in2'][0] - e['t']) * SR))[:, None] ** .5
    i0 = int(round(e['t'] * SR)); n = min(len(x), N - i0)
    sL[i0:i0 + n] += x[:n, 0]; sR[i0:i0 + n] += x[:n, 1]

# ---------------------------------------------------------------- voz
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'audio', 'vo_track.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                     capture_output=True, check=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo = hp(vo, 80)
on = np.zeros(N, bool)
for a, b in spans: on[int(a * SR):int(b * SR)] = True
vo *= MUS_REF * 10 ** (VOICE_DB / 20) / np.sqrt(np.mean(vo[on] ** 2))

# ---------------------------------------------------------------- soma e loudness
L = mL + sL + vo; R = mR + sR + vo
fo = np.clip((DUR - tt) / .3, 0, 1); L *= fo; R *= fo
A = os.path.join(D, 'audio'); pre = os.path.join(A, 'mix_pre.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
for nm, (l, r) in dict(m_only=(mL, mR), s_only=(sL, sR), v_only=(vo, vo)).items():
    gg = sc * 10 ** (gain / 20); sy._wr(os.path.join(A, nm + '.wav'), np.clip(l * gg, -1, 1), np.clip(r * gg, -1, 1))
out = os.path.join(A, 'mix.wav')
for it in range(6):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = sy._meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico verdadeiro {TP:.2f} dBTP')
    if abs(I - TARGET) < .15 and TP <= -1.0: break
    gain += TARGET - I

db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for s in TL['scenes']:
    a, b = int(s['vo'][0] * SR), int(s['vo'][1] * SR)
    print(f"cena {s['n']}: voz − música {db(vo[a:b]) - db((mL[a:b] + mR[a:b]) / 2):+.1f} dB · voz − efeitos {db(vo[a:b]) - db((sL[a:b] + sR[a:b]) / 2):+.1f} dB")
for e in TL['sfx']:
    a, b = int(e['t'] * SR), int((e['t'] + .5) * SR)
    print(f"{e['k']:7s} {e['t']:6.2f}: efeito − música {db((sL[a:b] + sR[a:b]) / 2) - db((mL[a:b] + mR[a:b]) / 2):+5.1f} dB · "
          f"voz no trecho {'sim' if on[a:b].any() else 'não'}")
