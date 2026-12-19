"""Find · Check · Buy (14,5 s) · trilha original + efeitos do site → audio/mix.wav. Sem voz.

Trilha composta aqui, 120 BPM (batida 0,5 s, compasso 2 s), Lá menor → Dó maior no fim: Lá é o centro dos efeitos do site
(pulse e rise em 55 Hz, metal em Lá), o chime é Dó maior e o swell é um Dó com sétima maior, por isso o fim resolve em Dó.
Todos os cortes do filme caem na grade (1,0 · 2,0 · 3,5 · 4,5 · 6,5 · 8,0 · 10,0 · 10,5 · 12,0).
  0–1     intro: pad filtrado entrando e arpejo subindo até o corte do logo
  1–6,5   groove: bumbo 4/4, chimbal no contratempo, baixo pulsando, riff de pluck (Am · F · C · G, um por compasso);
          uma nota subindo em cada ✓ da checagem (5,0–6,25)
  6,5–7,75 carimbo e subida: o bumbo sai, rufo de caixa acelerando, filtro abrindo
  7,75–8  silêncio (só o swoosh do site)
  8–12    drop no telefone: bumbo, palmas, chimbal em semicolcheias, baixo, acordes largos com pump e o tema do lead
          (Am · F · C · G, um a cada 2 batidas)
  12–14,5 lockup: acorde de Dó maior com 9ª, notas de sino no FIND. CHECK. BUY. e fade
Efeitos: só os do site (../f5-filter/sfx/audio/sfx/NOME.f32, gravados com o master do site), no volume relativo real à
música (a trilha fica no nível da rádio do site, RMS ~MUS_REF no drop). Nada de efeito sintetizado.
Saídas: audio/mix.wav (−14 LUFS, pico verdadeiro ≤ −1 dBTP) e m_only / s_only.wav para conferir."""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import T, note, env, lp, hp, bp, pluck, sub, kick, hat, SR

TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
sy.init(DUR, seed=1412); N = sy.N; tt = sy.tt
TARGET = float(os.environ.get('LUFS', -14.0))
MUS_REF = float(os.environ.get('MUS', .022))     # RMS da música no drop (rádio do site: estação × 0,55 ≈ 0,011–0,027)

BPM = 120; beat = 60 / BPM; bar = 4 * beat; s16 = beat / 4
BUILD, DROP, END = E['stamp'], E['phone'][0], E['end'][0]     # 6,5 · 8,0 · 12,0
GAP = E['zoom3'][0]                                            # 7,75: silêncio até o drop

AM = (45, [57, 60, 64, 71]); FF = (41, [57, 60, 65, 67]); CC = (48, [55, 60, 64, 67]); GG = (43, [55, 59, 62, 69])
PROG = [AM, FF, CC, GG]
FINAL = (36, [48, 55, 60, 62, 64, 67, 71])


def chord_at(t):
    if t >= END - .01: return FINAL
    if t >= DROP: return PROG[int((t - DROP) / (2 * beat)) % 4]
    return PROG[int(t / bar) % 4]


def place(bus, sig, t, pan=0.0, gain=1.0):
    if gain > 1e-5: bus.add(sig, t, pan=pan, gain=gain)


def saw(f, s_t, ph=0.0): return 2 * ((f * s_t + ph) % 1.0) - 1


def supersaw(ms, d, a=.02, r=.25, voices=5, det=.28):
    s_t = T(d); s = np.zeros(len(s_t))
    for m in ms:
        f = note(m)
        for v in range(voices):
            dd = (v - (voices - 1) / 2) / ((voices - 1) / 2) * det / 100
            s += saw(f * (1 + dd), s_t, sy.rng.random()) * .22
        s += np.sin(2 * np.pi * f * s_t) * .3
    return s * env(len(s_t), a, r, 1.4)


def lead(m, d, glide_from=None):
    s_t = T(d); f = note(m)
    if glide_from is not None: f = note(glide_from) + (f - note(glide_from)) * (1 - np.exp(-s_t / .025))
    vib = 1 + .0045 * np.sin(2 * np.pi * 5.6 * s_t) * np.clip((s_t - .12) / .15, 0, 1)
    ph = np.cumsum(f * vib) / SR
    s = (2 * (ph % 1) - 1) * .5 + (2 * ((ph * 1.004 + .3) % 1) - 1) * .5 + .35 * np.sin(2 * np.pi * ph * .5)
    return lp(s, 4600) * env(len(s_t), .008, .07)


def spluck(m, d=.45, dec=7.0, nh=14, bright=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for h in range(1, nh + 1):
        if f * h > 15000: break
        s += np.sin(2 * np.pi * h * f * s_t + h * .7) / h ** (1.15 / bright) * np.exp(-s_t * dec * (1 + .32 * (h - 1) / bright))
    return s * env(len(s_t), .002, .03)


def clap():
    s_t = T(.3); n = bp(sy.rng.standard_normal(len(s_t)), 900, 5200); e = np.zeros(len(s_t))
    for k, o in enumerate((0, .011, .023)): e += np.exp(-np.clip(s_t - o, 0, None) / .006) * (s_t >= o) * (.8 if k < 2 else 1)
    e += np.exp(-np.clip(s_t - .023, 0, None) / .09) * (s_t >= .023) * .45
    return n * e


def ohat(): return hp(sy.rng.standard_normal(int(.25 * SR)), 7000) * np.exp(-T(.25) / .07)


def snare(g=1.0):
    s_t = T(.2)
    return (bp(sy.rng.standard_normal(len(s_t)), 1000, 7500) * np.exp(-s_t / .045) * .75
            + np.sin(2 * np.pi * 200 * s_t) * np.exp(-s_t / .025) * .5) * g


def bell(m, d=1.6, bright=1.0):
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t + 1.2 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / .18)) * np.exp(-s_t / .55)
    s += .25 * np.sin(2 * np.pi * 3 * f * s_t) * np.exp(-s_t / .09)
    return lp(s, 5200 * bright) * env(len(s_t), .002, .15)


def delay(bus, src_L, src_R, d=3 * s16 * 2, fb=.38, n=5, fc=3800, wet=.5):
    """eco em pingue-pongue (colcheia pontuada)"""
    m = lp((src_L + src_R) / 2, fc); k = int(d * SR)
    for i in range(1, n + 1):
        g = wet * fb ** (i - 1); sh = np.zeros(N); sh[k * i:] = m[:N - k * i]
        if i % 2: bus.L += sh * g
        else: bus.R += sh * g


music = sy.Bus(); pl = sy.Bus(); wide = sy.Bus()
kicks = []

# ---------------------------------------------------------------- pads (Am · F · C · G) com filtro abrindo
padsig = np.zeros(N)
t0 = 0.0
while t0 < END:
    t1 = min(END, (np.floor(t0 / bar) + 1) * bar) if t0 < DROP else min(END, t0 + 2 * beat)
    if t0 < DROP and t1 > DROP: t1 = DROP
    root, ms = chord_at(t0 + .01)
    s = sy.saw_pad(ms, t1 - t0 + .5, .6 if t0 < .1 else .03, .5, det=.08, saw=.22, sine=.5)
    i = int(t0 * SR); n = min(len(s), N - i); padsig[i:i + n] += s[:n]
    t0 = t1
s = sy.saw_pad(FINAL[1], DUR - END + .3, .03, 1.4, det=.07, saw=.18, sine=.6); i = int(END * SR); padsig[i:i + len(s[:N - i])] += s[:N - i]
dark, mid, bright = lp(padsig, 900), lp(padsig, 2400), lp(padsig, 6000)
x = sy.curve([(0, 0), (.95, .35), (1.0, .4), (6.5, .55), (7.7, 1), (7.75, 0), (8.0, .75), (11.9, .8), (12.0, 1), (DUR, .5)])
w_dark = np.clip(1 - 2 * x, 0, 1); w_bright = np.clip(2 * x - 1, 0, 1); w_mid = 1 - w_dark - w_bright
padmix = dark * w_dark + mid * w_mid + bright * w_bright
pg = sy.curve([(0, 0), (.35, .8), (.9, 1.0), (1.0, .55), (6.4, .6), (6.5, .8), (7.7, 1.1), (7.75, 0), (8.0, 0), (8.01, .35), (11.95, .4), (12.0, 1.3),
               (13.6, 1.1), (14.3, 0), (DUR, 0)])
music.addst(padmix * pg * .055, padmix * pg * .055)

# ---------------------------------------------------------------- intro: arpejo subindo até o corte do logo (0,25–1,0)
ARP_UP = [57, 60, 64, 69, 72, 76, 81]
for j, m in enumerate(ARP_UP):
    t = .25 + j * (.75 / len(ARP_UP))
    place(pl, spluck(m, .5, 8, bright=.8 + .6 * j / 6), t, pan=-.5 + j / 6, gain=.1 + .06 * j / 6)

# ---------------------------------------------------------------- bateria
def in_groove(t): return 1.0 - 1e-6 <= t < BUILD - 1e-6
def in_drop(t): return DROP - 1e-6 <= t < END - beat - 1e-6       # a última batida antes do fim vira virada


for b in range(0, int(DUR / beat) + 1):
    t = b * beat
    if in_groove(t) or in_drop(t):
        g = .42 if in_groove(t) else .52
        place(music, kick(.42, .13, 46, 80), t, gain=g); kicks.append(t)
    if in_drop(t) and b % 2 == 1: place(music, clap(), t, pan=.05, gain=.3)
    if in_groove(t) and b % 4 == 3: place(music, clap(), t, pan=.05, gain=.18)
# impacto no carimbo, no drop e no lockup (bumbo grave + sub)
for t, g in ((BUILD, .8), (DROP, 1.0), (END, .9), (E['wallet'][0], .45)):
    s_t = T(2.2); f = 50 * (1 + 1.4 * np.exp(-s_t / .04))
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / .6) * env(len(s_t), .002, .3)
    place(music, boom, t, gain=.34 * g); kicks.append(t)
# chimbal: contratempo no groove, semicolcheias no drop (com aberto no contratempo)
for q in range(0, int(DUR / s16) + 1):
    t = q * s16
    if in_groove(t) and t >= 1.0:
        if q % 4 == 2: place(music, hp(hat(.06, .016), 6500), t, pan=.25, gain=.15)
        elif q % 2 == 1 and t > 3.5: place(music, hp(hat(.04, .008), 8000), t, pan=-.2, gain=.06)
    if in_drop(t):
        if q % 4 == 2: place(music, ohat(), t, pan=.2, gain=.1)
        else: place(music, hp(hat(.04, .009), 7500), t, pan=-.25 if q % 2 else .1, gain=.08 * (1 if q % 2 == 0 else .6))
# subida: rufo de caixa acelerando do carimbo até o silêncio
q0 = int(BUILD / s16); q1 = int(GAP / s16)
for q in range(q0, q1):
    t = q * s16; f = (q - q0) / max(1, q1 - q0)
    if f < .4 and q % 2: continue
    place(music, snare(), t, pan=-.1, gain=.05 + .2 * f ** 1.6)
# virada no fim do drop (11,5–12,0)
for j in range(4):
    place(music, snare(), END - beat + j * s16, pan=.15 - j * .1, gain=.12 + .05 * j)

# ---------------------------------------------------------------- baixo pulsando no contratempo (colcheias)
for e8 in range(0, int(DUR / (beat / 2)) + 1):
    t = e8 * beat / 2
    if not (in_groove(t) or in_drop(t)): continue
    root = chord_at(t + .01)[0]
    if e8 % 2 == 1:
        place(music, sub(note(root), beat * .42, .1), t, gain=.25 if in_drop(t) else .19)
    elif in_drop(t) and e8 % 4 == 2:
        place(music, sub(note(root + 12), beat * .25, .05), t, gain=.12)
# baixo longo na subida (Sol subindo um tom até o Lá do drop)
s_t = T(GAP - BUILD); f = note(31) * 2 ** ((2 / 12) * (s_t / (GAP - BUILD)) ** 2)
bline = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(len(s_t), .05, .05)
place(music, bline, BUILD, gain=.1)

# ---------------------------------------------------------------- riff de pluck (groove), com eco
RIFF = [0, None, 2, None, 1, 3, None, 2, 0, None, 3, None, 2, None, 1, 3]
for q in range(int(1.0 / s16), int(BUILD / s16)):
    t = q * s16; step = q % 16; idx = RIFF[step]
    if idx is None: continue
    ms = chord_at(t + .01)[1]; m = ms[idx % len(ms)] + 12
    open_ = min(1, (t - 1.0) / 2.0)
    place(pl, spluck(m, .4, 10, bright=.55 + .7 * open_), t, pan=-.3 if step % 2 else .3, gain=.12 * (1.15 if step % 4 == 0 else .9))
# uma nota subindo em cada ✓ da checagem
for j, t in enumerate(E['checks']):
    place(pl, bell([81, 84, 86, 88, 91, 93][j], 1.0, 1.3), t, pan=-.4 + .16 * j, gain=.1)

# ---------------------------------------------------------------- drop: acordes largos com pump + tema do lead
for k in range(4):
    t = DROP + k * 2 * beat; root, ms = PROG[k]
    for sl in range(4):                                            # acorde em colcheias pontuadas e síncope
        tt0 = t + [0, .375, .75, .875][sl]
        if tt0 >= END - beat: break
        s = supersaw([m + 12 for m in ms[1:]] + [ms[0]], .32 if sl < 3 else .12, .004, .1)
        place(wide, lp(s, 7500), tt0, pan=0, gain=.085)
# tema: 2 compassos (16 batidas), lá menor pentatônica
THEME = [(0, 81, .375), (.375, 84, .375), (.75, 88, .25),           # Am
         (1.0, 86, .375), (1.375, 84, .375), (1.75, 81, .25),      # F
         (2.0, 84, .375), (2.375, 88, .25), (2.625, 91, .375),     # C
         (3.0, 88, .25), (3.25, 86, .25), (3.5, 84, .5)]           # G (termina na virada)
prev = None
for o, m, d in THEME:
    t = DROP + o
    place(music, lead(m, d * .95 + .06, prev), t, pan=.0, gain=.085)
    place(music, lead(m - 12, d * .95 + .06, None if prev is None else prev - 12), t, pan=0, gain=.025)
    prev = m
# notas de sino no "Buy confirmed" (10,5) e no FIND. CHECK. BUY. do lockup
for t, m in ((E['bought'], 96), (E['words'][0], 84), (E['words'][1], 88), (E['words'][2], 91), (E['words'][2] + .25, 96)):
    place(pl, bell(m, 2.0, 1.2), t, pan=.0, gain=.06)

# ---------------------------------------------------------------- pump (sidechain) nos acordes e no pad
pump = np.ones(N)
for t in sorted(kicks):
    i = int(t * SR); n = min(N - i, int(.45 * SR))
    if n > 0: pump[i:i + n] = np.minimum(pump[i:i + n], 1 - .7 * np.exp(-np.arange(n) / SR / .1))
wide.L *= pump; wide.R *= pump
delay(pl, pl.L, pl.R, d=.375, fb=.35, n=4, wet=.45)
delay(wide, wide.L, wide.R, d=.25, fb=.25, n=2, wet=.25)
for bus in (pl, wide): music.addst(bus.L, bus.R)
# silêncio seco antes do drop (só a cauda curta)
gap = np.ones(N); i0, i1 = int(GAP * SR), int(DROP * SR); gap[i0:i1] = np.exp(-np.arange(i1 - i0) / SR / .035)
music.L *= gap; music.R *= gap
sy.verb(music, .16, 1.8)
gap2 = np.ones(N); gap2[i0 + int(.06 * SR):i1] = .25; music.L *= gap2; music.R *= gap2

# nível da rádio do site no drop
ref = np.r_[int(8.05 * SR):int(11.45 * SR)]
mus_rms = np.sqrt(np.mean(((music.L + music.R) / 2)[ref] ** 2))
mL, mR = music.L * MUS_REF / mus_rms, music.R * MUS_REF / mus_rms

# ---------------------------------------------------------------- efeitos do site
SFXD = os.path.join(D, '..', 'f5-filter', 'sfx', 'audio', 'sfx')
sL, sR = np.zeros(N), np.zeros(N)
for e in TL['sfx']:
    x = np.fromfile(os.path.join(SFXD, e['k'] + '.f32'), np.float32).astype(np.float64).reshape(-1, 2)
    i0 = int(round(e['t'] * SR)); n = min(len(x), N - i0)
    sL[i0:i0 + n] += x[:n, 0]; sR[i0:i0 + n] += x[:n, 1]

# ---------------------------------------------------------------- soma e loudness
L = mL + sL; R = mR + sR
fo = np.clip((DUR - tt) / .35, 0, 1); L *= fo; R *= fo
A = os.path.join(D, 'audio'); os.makedirs(A, exist_ok=True); pre = os.path.join(A, 'mix_pre.wav')
pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
sy._wr(pre, L * sc, R * sc)
I0, _ = sy._meas(pre); gain = TARGET - I0
for nm, (l, r) in dict(m_only=(mL, mR), s_only=(sL, sR)).items():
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
for a, b, nm in ((0, 1, 'intro'), (1, 6.5, 'groove'), (6.5, 7.75, 'subida'), (8, 12, 'drop'), (12, 14.2, 'lockup')):
    print(f'{nm:7s} música RMS {db((mL[int(a*SR):int(b*SR)] + mR[int(a*SR):int(b*SR)]) / 2):6.1f} dBFS (antes do ganho final)')
for e in TL['sfx']:
    a, b = int(e['t'] * SR), int((e['t'] + .5) * SR)
    print(f"{e['k']:7s} {e['t']:6.2f}: efeito − música {db((sL[a:b] + sR[a:b]) / 2) - db((mL[a:b] + mR[a:b]) / 2):+5.1f} dB")
