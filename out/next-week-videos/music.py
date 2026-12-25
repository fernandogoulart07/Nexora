#!/usr/bin/env python3
"""The music of the five films. python3 music.py v1 … → audio/v1.wav (48 kHz). b = beats of half a second, as in vN.js.
Melodies: old carols whose authors died long ago (Leontovych's bells, 1916; Tchaikovsky's Sugar Plum Fairy, 1892; God Rest Ye Merry; Auld Lang Syne), arranged here; v5 is original.
Played by FluidSynth (MuseScore General, MIT). The only effects are the ones of the site, at their own volume (render_sfx.js)."""
import hashlib, json, os, re, struct, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/audio'; os.makedirs(A, exist_ok=True); CACHE = os.path.join(os.environ.get('NXV_WORK', tempfile.gettempdir()), 'stems'); os.makedirs(CACHE, exist_ok=True)
PROG = dict(piano=0, celesta=8, glock=9, box=10, vibes=11, marimba=12, bells=14, bass=32, violin=40, cello=42, trem=44, pizz=45, harp=46, timp=47, str=48, slow=49, choir=52, horn=60, brass=61, oboe=68, clar=71, flute=73, mute=59, upright=32, tenor=66)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda d: np.arange(int(d * SR)) / SR
filt = lambda x, kind, f, o=2: sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])} | {'Db': 1, 'Eb': 3, 'Gb': 6, 'Ab': 8, 'Bb': 10}
def m(s): r = re.match(r'([A-G][#b]?)(-?\d)$', s); return NOTE[r[1]] + 12 * (int(r[2]) + 1)
def ms(s): return [m(q) for q in s.split()]
class Band:
    def __init__(o, name):
        o.name = name; o.end = float(re.search(r'END = ([\d.]+)', open(f'{HERE}/{name}.js').read())[1]) * .5; o.N = int((o.end + 6) * SR); o.P = {}; o.fx = np.zeros((o.N, 2)); o.vo = np.zeros(o.N); o.r = np.random.default_rng(5); o.lvl = {}
    def n(o, ins, b, p, d, v, hum=1.):                                              # one note or a chord: at beat b, d beats long, v = how strong
        for i, q in enumerate(p if isinstance(p, (list, tuple)) else [p]): o.P.setdefault(ins, []).append((max(0, b * .5 + hum * (o.r.normal(0, .005) + .008 * i)), q, max(.05, d * .5), int(np.clip(v + o.r.normal(0, 2.2) * hum, 6, 124))))
    def line(o, ins, b, s, v, step=1., d=None, up=0):                               # 'D5:2 E5:1 -:1' → notes one after the other, lengths in steps
        for q in s.split(): p, _, l = q.partition(':'); l = float(l or 1); (p != '-') and o.n(ins, b, [m(x) + up for x in p.split('+')], l * step * (d or .96), v); b += l * step
        return b
    def sfx(o, b, name, g=1.): x = np.fromfile(f'{A}/sfx/{name}.f32', np.float32).reshape(-1, 2) * g; i = int(b * .5 * SR); k = min(len(x), o.N - i); o.fx[i:i + k] += x[:k]
    def voice(o, b, text, g=1.):                                                    # a line that Mandy has already recorded for the site; → what the film needs to write it as she says it
        h = 0x811c9dc5
        for c in text: h = ((h ^ ord(c)) * 0x01000193) & 0xffffffff
        f = f'{HERE}/../../assets/vo/en/{h:08x}.bt1.mp3'; w = tempfile.mktemp('.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', str(SR), w], check=True); x, _ = sf.read(w); os.remove(w); i = int(b * .5 * SR); o.vo[i:i + len(x)] += x * g
        e = [float(np.sqrt((x[k:k + 1600] ** 2).mean())) for k in range(0, len(x), 1600)]; t = max(e); return dict(s=text, b=b, d=len(x) / SR * 2, e=[round(min(1, v / t), 3) for v in e])
    def low(o, b, p, d, g=.3): t = T(d * .5); f = hz(p); e = np.minimum(1, t / .25) * np.minimum(1, np.maximum(0, d * .5 - t) / .6); x = (np.sin(2 * np.pi * f * t) + .2 * np.sin(4 * np.pi * f * t)) * e * g; i = int(b * .5 * SR); k = min(len(x), o.N - i); o.fx[i:i + k] += x[:k, None] * .30
    def play(o, ins, notes):
        dr = ins.startswith('kit'); prog = (int(ins[4:]) if '.' in ins else 48) if dr else PROG[ins.split('.')[0]]; c = 9 if dr else 0; ev = []
        for t, p, d, v in notes: ev += [(t, 1, p, v), (t + d, 0, p, 0)]
        ev.sort(key=lambda e: (e[0], e[1])); tk = 960; vl = lambda n: bytes([n]) if n < 128 else bytes([(n >> 7) | 128, n & 127]) if n < 16384 else bytes([(n >> 14) | 128, (n >> 7 & 127) | 128, n & 127])
        D = b'\x00' + bytes([0xC0 | c, prog]) + b'\x00' + bytes([0xB0 | c, 91, 0]) + b'\x00' + bytes([0xB0 | c, 93, 0]); last = 0
        for t, on, p, v in ev: k = int(round(t * 2 * tk)); D += vl(k - last) + bytes([(0x90 if on else 0x80) | c, p, v]); last = k
        D += b'\x00\xff\x2f\x00'; mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tk) + b'MTrk' + struct.pack('>I', len(D) + 7) + b'\x00\xff\x51\x03' + (500000).to_bytes(3, 'big') + D
        key = f'{CACHE}/{hashlib.md5(mid).hexdigest()}.npy'                        # an instrument that did not change is not played again
        if os.path.exists(key): x = np.load(key); y = np.zeros((o.N, 2)); k = min(o.N, len(x)); y[:k] = x[:k]; return y
        f = tempfile.mktemp('.mid'); open(f, 'wb').write(mid); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-F', f + '.wav', '/usr/share/sounds/sf3/MuseScore_General.sf3', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x, _ = sf.read(f + '.wav'); os.remove(f); os.remove(f + '.wav'); np.save(key, x.astype(np.float32)); y = np.zeros((o.N, 2)); k = min(o.N, len(x)); y[:k] = x[:k]; return y
    def mix(o, lv, lufs=-15., fade=2.2, room=1.9, wet=.34):                          # lv: {instrument: (level, pan −1…1, how far, [low-pass])}
        dry = np.zeros((o.N, 2)); send = np.zeros((o.N, 2))
        with ThreadPoolExecutor(4) as ex: snd = dict(zip(o.P, ex.map(lambda q: o.play(*q), list(o.P.items()))))   # the instruments side by side
        for ins, notes in o.P.items():
            g, pan, far, *lp = lv[ins]; x = snd.pop(ins); x = filt(x, 'low', lp[0]) if lp else x; act = np.abs(x).max(1) > 1e-4; x *= g / max(1e-9, np.sqrt((x[act] ** 2).mean())); mid = x.mean(1); x = .35 * x + .65 * np.stack([mid * np.cos((pan + 1) * np.pi / 4), mid * np.sin((pan + 1) * np.pi / 4)], 1) * 1.41; dry += x * (1 - .45 * far); send += x * (.35 + far)
        n = int(room * 2.2 * SR); t = np.arange(n) / SR; ir = o.r.normal(size=(n, 2)) * np.exp(-t / (room * .36))[:, None]; ir = filt(filt(ir, 'high', 240), 'low', 5600); ir[:int(.022 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)).max(); rev = np.stack([fftconvolve(send[:, c], ir[:, c])[:o.N] for c in (0, 1)], 1)
        z = filt(dry + rev * wet, 'high', 30) + o.fx * .5
        if o.vo.any():                                                              # under her voice the music steps back, like on the site
            on = (np.convolve(np.abs(o.vo[::480]), np.ones(40) / 40, 'same') > .004).astype(float); on = np.convolve(on, np.hanning(46) / np.hanning(46).sum(), 'same'); d = np.interp(np.arange(o.N), np.arange(len(on)) * 480, on); lev = np.sqrt((z[np.abs(z).max(1) > 1e-3] ** 2).mean()); v = filt(o.vo, 'high', 90); v *= lev * 1.75 / np.sqrt((v[np.abs(v) > 1e-3] ** 2).mean()); z = z * (1 - .58 * d)[:, None] + v[:, None]
        z = z[:int(o.end * SR)]; f = int(fade * SR); z[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; k = int(.01 * SR); z[:k] *= np.linspace(0, 1, k)[:, None]; z *= .7 / np.abs(z).max(); p = f'{A}/_{o.name}.wav'; sf.write(p, z, SR, 'PCM_24')
        def meas(q): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; return [float(e.split(k)[1].split()[0]) for k in ('I:', 'Peak:')]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'volume={lufs - meas(p)[0]}dB,alimiter=limit=0.85:attack=6:release=180:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', f'{A}/{o.name}.wav'], check=True); os.remove(p); print(o.name, f'{len(z) / SR:.2f}s', meas(f'{A}/{o.name}.wav'))


# ---- 1 · Leontovych's bells. A bar is two beats of the film (three quarters). When the pyramid turns, the four notes are played upside down; when the dev is verified, in major
def v1():
    o = Band('v1'); Q = 2 / 3; bell = lambda b, ins, v, ps='Bb5 A5 Bb5 G5', up=0, d=1.: [o.n(ins, b + a * Q, p + up, l * Q * d, v + k) for p, a, l, k in zip(ms(ps), (0, 1, 1.5, 2), (1, .5, .5, 1), (6, 0, -4, 1))]
    MIN = ms('G2 F2 Eb2 D2'); CH = {'Gm': 'G3 Bb3 D4 G4', 'F': 'A3 C4 F4 A4', 'Eb': 'G3 Bb3 Eb4 G4', 'D': 'A3 D4 F#4 A4', 'Cm': 'G3 C4 Eb4 G4', 'Bb': 'F3 Bb3 D4 F4', 'G': 'G3 B3 D4 G4', 'Dm': 'A3 D4 F4 A4', 'D/F#': 'A3 D4 F#4 A4', 'Em': 'G3 B3 E4 G4', 'C': 'G3 C4 E4 G4'}
    for k in range(4): bell(2 * k, 'celesta', 58 + 3 * k)                             # 0 Mandy
    o.n('slow', 0, ms('G3 D4'), 8, 34); o.n('harp', 0, m('G2'), 6, 50); o.n('glock', 6, m('D6'), 2, 34)
    for k in range(4, 8):                                                             # 8 the pyramid builds
        b = 2 * k; bell(b, 'celesta', 66); bell(b, 'harp', 48, up=-12); o.n('pizz', b, MIN[k % 4] + 12, 1, 62); o.n('slow', b, ms(CH[['Gm', 'F', 'Eb', 'D'][k % 4]])[:3], 2, 42)
    o.n('timp', 14.6, m('D3'), .6, 30); o.n('timp', 15.2, m('D3'), .8, 40)
    for k in range(8, 12):                                                            # 16 it turns: upside down
        b = 2 * k; bell(b, 'celesta', 68, 'G5 A5 G5 Bb5'); bell(b, 'harp', 56, 'G4 A4 G4 Bb4'); o.n('cello', b, ms('G2 A2 Bb2 C3')[k % 4], 2, 60); o.n('slow', b, ms(CH[['Gm', 'Dm', 'Bb', 'Cm'][k % 4]])[:3], 2, 46)
    o.n('glock', 16, m('G6'), 2, 44); o.n('glock', 18.6, m('D6'), 3, 48)
    for k in range(12, 33):                                                           # 24 the dev · 38 the tokens · 50 the wallets: each one wider
        b = 2 * k; j = (k - 12) % 4; c = ['Gm', 'F', 'Eb', 'D'][j]; s = 0 if b < 38 else 1 if b < 50 else 2; bell(b, 'celesta', 64 + 4 * s); s and bell(b, 'glock', 38 + 6 * s, up=12 if s == 2 else 0); bell(b, 'pizz', 48 + 7 * s, up=-12); o.n('str', b, ms(CH[c]), 2, 44 + 9 * s); o.n('cello', b, MIN[j], 2, 58 + 6 * s); s and o.n('bass', b, MIN[j], 1.6, 60)
        if s: [o.n('kit', b + q * Q, 83, .3, (54, 34, 40)[q] + 8 * s) for q in range(3)]
        if s == 2: o.n('timp', b, MIN[j] + (12 if MIN[j] < 40 else 0), 1.6, 50 + (k - 25) * 3); o.n('choir', b, [x + 12 for x in ms(CH[c])[:3]], 2, 44)
    for b0, s, v in ((30, 'D5:1.5 D5:.5 C5:1 Bb4:3 C5:1.5 C5:.5 Bb4:1 A4:3', 56), (38, 'G4:3 Bb4:3 D5:3 C5:3 Bb4:3 A4:3', 60), (50, 'G5:3 F5:3 Eb5:3 D5:3 D5:1.5 D5:.5 C5:1 Bb4:3 C5:1.5 C5:.5 Bb4:1 A4:3', 72)): o.line('horn', b0, s, v, Q); b0 == 50 and o.line('str', b0, s, v + 4, Q, up=12)
    o.sfx(54, 'tick', 1.)
    # 66 one new layer: almost nothing · 71 the star · 72 the same four notes, in major
    o.n('bells', 66, m('G4'), 5, 60); o.n('slow', 66, ms('G3 D4'), 5, 34); [o.n('celesta', 67 + i * 1.0, p, 2, 46) for i, p in enumerate(ms('Bb5 A5 Bb5 G5'))]
    for i, p in enumerate(ms('D5 G5 A5 B5 D6 G6 B6')): o.n('harp', 71 + i * .14, p, 3, 46 + 3 * i)
    o.n('bells', 72, m('G4'), 6, 82); o.n('timp', 72, m('G2'), 3, 66); o.n('choir', 72, ms('G4 B4 D5 G5'), 4, 60)
    MJ = [('G', 'G2'), ('D/F#', 'F#2'), ('Em', 'E2'), ('C', 'C3')]
    for k in range(36, 43): b = 2 * k; c, l = MJ[k % 4]; bell(b, 'celesta', 70, 'B5 A5 B5 G5'); bell(b, 'harp', 52, 'B4 A4 B4 G4'); o.n('str', b, ms(CH[c]), 2, 58); o.n('cello', b, m(l), 2, 62); o.n('pizz', b, m(l) + 12, 1, 54)
    o.line('horn', 74, 'D5:3 B4:3 G4:3 A4:3 B4:3 D5:3', 60, Q)
    for i, b in enumerate((80, 80.7, 81.4)): o.n('glock', b, ms('D6 G6 B6')[i], 2, 56)                  # the three checks
    # 86 no public dev: minor, few notes · 90 the mark
    for k, (c, l) in enumerate([('Gm', 'G2'), ('Eb', 'Eb2'), ('Gm', 'G2'), ('Cm', 'C3'), ('Eb', 'Eb2'), ('D', 'D2')]): b = 86 + 2 * k; o.n('slow', b, ms(CH[c])[:3], 2, 40); o.n('cello', b, m(l), 2, 50); o.n('celesta', b, m('Bb5'), 1, 48); o.n('celesta', b + 4 / 3, m('G5'), 1, 42)
    o.n('timp', 90, m('G2'), 2, 88); o.n('bells', 90, m('G3'), 5, 66); o.n('pizz', 90, ms('G2 G3'), 1, 80)
    # 98 the tree · 100 its star · 106 the end
    for k in range(49, 57): b = 2 * k; c, l = MJ[(k - 49) % 4]; v = 6 if b < 106 else -4; bell(b, 'celesta', 72 + v, 'B5 A5 B5 G5'); bell(b, 'glock', 46 + v, 'B5 A5 B5 G5'); bell(b, 'pizz', 54 + v, 'B4 A4 B4 G4'); o.n('str', b, ms(CH[c]), 2, 62 + v); o.n('cello', b, m(l), 2, 64 + v); o.n('choir', b, [x + 12 for x in ms(CH[c])[:3]], 2, 50 + v); [o.n('kit', b + q * Q, 83, .3, (58, 38, 44)[q] + v) for q in range(3)]
    o.line('horn', 98, 'D5:3 E5:3 G5:3 A5:3 B5:6', 74, Q); o.n('timp', 98, m('G2'), 2, 70); o.n('timp', 100, m('G2'), 3, 84); o.n('bells', 100, m('G4'), 6, 84); o.n('bells', 106, m('D5'), 6, 58)
    for a, p in zip((0, .8, 1.3, 1.9), ms('B5 A5 B5 G5')): o.n('celesta', 114 + a, p, 4, 58 - 3 * a)
    o.n('str', 114, ms('G3 D4 G4 B4'), 5, 44); o.n('harp', 114, ms('G2 D3 G3 B3 D4 G4'), 5, 50); o.n('cello', 114, m('G2'), 5, 48)
    o.mix(dict(celesta=(.060, -.25, .35), harp=(.050, .35, .4), glock=(.026, .3, .6), slow=(.055, 0, .7, 3800), str=(.080, -.1, .6, 6500), cello=(.060, .3, .5, 3000), pizz=(.060, -.35, .5), bass=(.050, .1, .2), timp=(.070, .1, .7), choir=(.045, 0, .9, 4200), horn=(.060, .35, .8, 3600), bells=(.045, -.3, .8), kit=(.024, .15, .6)))


# ---- 2 · the Sugar Plum Fairy, at her own step: a bar is four beats of the film. The three lids open on 38, 40 and 42
def v2():
    o = Band('v2'); H = dict(Em=('E2 B2', 'G3 B3 E4'), G=('G2 D3', 'G3 B3 D4'), A=('A2 E3', 'A3 C#4 E4'), Am=('A2 E3', 'A3 C4 E4'), EB=('B2 E3', 'G3 B3 E4'), B7=('B2 F#3', 'A3 B3 D#4'), C=('C3 G3', 'G3 C4 E4'), D=('D3 A3', 'F#3 A3 D4'), Bm=('B2 F#3', 'F#3 B3 D4'), E=('E2 B2', 'G#3 B3 E4'))
    P1 = '-:1 G6:.5 E6:.5 G6:1 F#6:1 D#6:1 E6:1 D6:.5 D6:.5 D6:1 C#6:.5 C#6:.5 C#6:1 C6:.5 C6:.5 C6:1 B5:.5 E6:.5 C6:.5 E6:.5 B5:1'; P2 = '-:1 G5:.5 E5:.5 G5:1 F#5:1 C6:1 B5:1 G6:.5 G6:.5 G6:1 F#6:.5 F#6:.5 F#6:1 E6:.5 E6:.5 E6:1 D#6:.5 F#6:.5 E6:.5 F#6:.5 D#6:1'
    T1 = '-:1 B5:.5 G5:.5 B5:1 A5:1 A5:1 G5:1 B5:.5 B5:.5 B5:1 A5:.5 A5:.5 A5:1 A5:.5 A5:.5 A5:1 G5:.5 B5:.5 A5:.5 B5:.5 G5:1'; T2 = '-:1 B4:.5 B4:.5 B4:1 A4:1 E5:1 E5:1 B5:.5 B5:.5 B5:1 A5:.5 A5:.5 A5:1 G5:.5 G5:.5 G5:1 F#5:.5 A5:.5 G5:.5 A5:.5 F#5:1'
    C1 = 'Em Em Em G A Am EB B7'.split(); C2 = 'Em Em Am Em B7 C B7 B7'.split()
    def pit(b, cs, v=54, st=0):
        for i, c in enumerate(cs): lo, hi = H[c]; q = b + 2 * i; o.n('pizz', q, m(lo.split()[0]), .8, v + 8); o.n('pizz', q + 1, ms(hi), .6, v); st and o.n('str', q, ms(hi), 2.05, st); st and o.n('cello', q, m(lo.split()[0]), 2, st + 6)
    pit(0, ['Em', 'Em', 'Em', 'Em'], 46); o.n('slow', 0, ms('E3 B3'), 8, 30); o.n('glock', 0, m('B6'), 2, 30); o.n('glock', 4, m('E6'), 2, 32)
    pit(8, C1, 48); o.line('celesta', 8, P1, 68); o.line('celesta', 8, T1, 48)
    for i, p in enumerate(ms('B3 A3 G3 F#3 E3')): o.n('clar', 23.25 + i * .15, p, .5, 58)
    pit(24, C2, 54, 30); o.line('celesta', 24, P2, 72); o.line('celesta', 24, T2, 52); o.line('flute', 24, P2, 40, up=0)
    for j, b in enumerate((38, 40, 42)): [o.n('harp', b - .36 + i * .09, p, 2.4, 50 + 3 * i) for i, p in enumerate(ms(('B4 D#5 F#5 A5 B5', 'D5 G5 B5 D6 G6', 'E5 A5 C6 E6 A6')[j]))]; o.n('glock', b, ms('B6 D7 E7')[j], 2, 62); o.n('timp', b, ms('B2 G2 A2')[j], 1, 46)
    # 40 a warm turn to major, while the three parts of the site come out of the boxes
    B = 'G D Em C G D C'.split(); pit(40, B, 50, 50); o.line('str', 40, 'B4:1.5 D5:.5 G5:2 F#5:1.5 E5:.5 D5:2 E5:1.5 F#5:.5 G5:1.5 B5:.5 A5:1.5 G5:.5 E5:2 D5:2 B4:1.5 D5:.5 E5:1.5 F#5:.5', 66); o.line('horn', 40, 'D4:4 A3:4 B3:4 C4:4 B3:4 A3:4', 46); [o.n('celesta', 41 + 2 * i + .5 * k, p + 12 * (k > 1), .5, 42) for i, c in enumerate(B[:7]) for k, p in enumerate(ms(H[c][1])[:2])]; o.n('bass', 40, m('G2'), 2, 50)
    # 54 the map, 66 the phone: the theme walks, one instrument after the other
    pit(54, C1, 60, 44); o.line('celesta', 54, P1, 74); o.line('celesta', 54, T1, 54); o.line('glock', 54, P1, 40); o.line('pizz', 54, T1, 46)
    for i, p in enumerate(ms('B3 A3 G3 F#3 E3')): o.n('clar', 69.25 + i * .15, p, .5, 64)
    pit(70, ['Am', 'Em', 'B7', 'B7'], 60, 46); o.line('flute', 70, '-:1 A5:.5 C6:.5 E6:1 D#6:.5 E6:.5 G6:1 F#6:.5 E6:.5 D#6:2', 62); o.line('clar', 70, 'C4:2 B3:2 A3:2', 50); [o.n('celesta', 74 + i * .5, p, .6, 48 + 3 * i) for i, p in enumerate(ms('B4 D#5 F#5 A5 B5 D#6 F#6 A6'))]; [o.n('timp', 76 + i * .25, m('B2'), .3, 30 + 6 * i) for i in range(8)]
    # 78 the white page: everybody
    pit(78, C1[:7] + ['EB'], 68, 66); o.line('celesta', 78, P1, 84); o.line('glock', 78, P1, 56); o.line('str', 78, P1, 74); o.line('str', 78, T1, 62); o.line('flute', 78, P1, 56, up=0); [o.n('horn', 78 + 2 * i, ms(H[c][1])[:2], 2, 50) for i, c in enumerate(C1[:7])]; o.n('timp', 78, m('E2'), 2, 84); o.n('kit', 78, 49, 3, 46); [o.n('kit', 78 + i, 81, .4, 40 if i % 2 else 54) for i in range(14)]
    o.n('timp', 92, m('E2'), 2, 70); o.n('bells', 92, m('E5'), 6, 60)
    # 94 the end: in major
    o.n('str', 94, ms('G#3 B3 E4 G#4'), 9, 46); o.n('cello', 94, ms('E2 B2'), 9, 48); [o.n('harp', 94 + i * .25, p, 5, 58 - i) for i, p in enumerate(ms('E3 B3 E4 G#4 B4 E5 G#5 B5'))]; o.line('celesta', 97, 'G#6:.5 E6:.5 G#6:1 F#6:1 B5:1 E6:4', 60, d=1.5); o.n('glock', 101, m('E7'), 3, 40)
    o.mix(dict(celesta=(.070, -.2, .35), harp=(.050, .35, .4), glock=(.026, .3, .6), slow=(.050, 0, .7, 3800), str=(.070, -.1, .6, 6500), cello=(.055, .3, .5, 3000), pizz=(.066, -.1, .45), bass=(.040, .1, .2), timp=(.060, .1, .7), horn=(.045, .35, .8, 3600), bells=(.038, -.3, .8), kit=(.018, .15, .6), flute=(.040, -.3, .5), clar=(.055, .35, .4)))


# ---- 3 · God Rest Ye Merry, Gentlemen, for a small band in a dark room: a walking bass, brushes, vibraphone, a trumpet with its mute
def v3():
    o = Band('v3'); W = 2 / 3
    L = [o.voice(b, s) for b, s in ((9., 'Welcome back. Where were we?'), (12.9, "Let me check this dev's wallet."), (16.4, 'The dev never sold. Not one cent.'), (20.9, 'Nice. Keep them coming.'))]; os.makedirs(HERE + '/data', exist_ok=True); json.dump(L, open(HERE + '/data/v3.json', 'w'))
    CH = {'Em6': ('E', 'G3 B3 C#4 F#4'), 'Em': ('E', 'G3 B3 D4 F#4'), 'C7': ('C', 'G3 Bb3 D4 E4'), 'Am7': ('A', 'G3 B3 C4 E4'), 'B7': ('B', 'A3 C4 D#4 F#4'), 'D7': ('D', 'F#3 A3 C4 E4'), 'G6': ('G', 'F#3 B3 D4 E4'), 'E7': ('E', 'G#3 B3 D4 F4'), 'F#7': ('F#', 'A#3 C4 E4 G4'), 'C': ('C', 'G3 B3 D4 E4')}
    F = dict(E=(0, 7, 3), C=(0, 7, 4), A=(0, 7, 3), B=(0, 6, 4), D=(0, 7, 4), G=(0, 7, 4)); F['F#'] = (0, 6, 4); R0 = lambda c: (lambda q: q if q >= 28 else q + 12)(NOTE[CH[c][0]] + 24)
    A_ = 'Em6 Em6 Em C7 Am7 B7 Em6 B7'.split(); C_ = 'Am7 D7 G6 B7 Em C7 F#7 B7'.split(); D_ = 'G6 E7 C B7 Em E7 Am7 D7 G6 C Em B7'.split()
    def walk(b, cs, nx, v=70):
        for i, c in enumerate(cs):
            r = R0(c); n = R0(cs[i + 1] if i + 1 < len(cs) else nx); q = b + 2 * i; f = F[CH[c][0]]; second = n + (1 if i % 3 else -1) if i % 2 else r + f[1] if n != r else r + f[2]; o.n('upright', q, r, .95, v + 6); o.n('upright', q + 1, second, .9, v); i % 4 == 3 and o.n('upright', q + 1 + W, second - 1 if second > n else second + 1, .3, v - 12)
    def comp(b, cs, v=46, ins='piano'):
        for i, c in enumerate(cs): p = ms(CH[c][1]); q = b + 2 * i; [o.n(ins, q + a, p, l, v + d) for a, l, d in (((W, .5, 4), (1 + W, .3, -4)) if i % 3 == 0 else ((1, .4, 0),) if i % 3 == 1 else ((W, .3, 0), (1.0 + W, .7, 5)))]
    def brush(b0, b1, v=44):
        for k in range(int(b0), int(b1)): o.n('kit.40', k, 40 if k % 2 == 0 else 38, .9, v + (6 if k % 2 else -4)); o.n('kit.40', k, 51, .4, v - 6); k % 2 and (o.n('kit.40', k + W, 51, .3, v - 14), o.n('kit.40', k, 44, .3, v - 4))
    M1 = 'E4:1 E4:1 B4:1 B4:1 A4:1 G4:1 F#4:1 E4:1 D4:1 E4:1 F#4:1 G4:1 A4:1 B4:3'; M2 = 'B4:1 C5:1 A4:1 B4:1 C5:1 D5:1 E5:1 B4:1 A4:1 G4:1 E4:1 F#4:1 G4:1 A4:2'; M3 = 'G4:1 A4:1 B4:2 C5:1 B4:1 B4:1 A4:1 G4:1 F#4:1 E4:2 G4:.67 F#4:.33 E4:1 A4:2 G4:1 A4:1 B4:1 C5:1 D5:1 E5:1 B4:1 A4:1 G4:1 F#4:1 E4:3'
    [o.n('upright', q, R0('Em') + d, .9, 74) for q, d in ((0, 0), (1, 7), (2, 10), (3, 7), (4, 5), (5, 3), (6, 1), (7, -1))]; o.n('vibes', 0, ms('E4 B4 F#5'), 4, 52); o.n('vibes', 3 + W, ms('G4 C#5'), 3, 44); o.n('kit.40', 0, 49, 3, 34); brush(2, 24, 40)
    walk(8, A_, 'Em', 62); comp(8, A_, 38); o.line('vibes', 7, M1, 52, d=1.5); walk(24, A_, 'Am7', 70); comp(24, A_, 46); o.line('mute', 23, M1, 74); brush(24, 40, 46); o.line('vibes', 26 + W, 'B5:.33 G5:.67 -:2 F#5:.33 E5:.67', 48); o.line('vibes', 36 + W, 'D#5:.33 F#5:.67 B5:1.5', 50)
    # 38.4 the tear · 41 the letters fall: the band opens up
    walk(40, C_[:4], 'Em', 80); comp(40, C_[:4], 58); walk(48, C_[4:], 'G6', 78); comp(48, C_[4:], 54); o.line('mute', 39, M2, 88); o.line('tenor', 39, M2, 62, up=-12); brush(40, 56, 54); o.n('kit.40', 41, 49, 4, 66); o.n('kit.40', 40.33, 38, .3, 50); o.n('kit.40', 40.67, 38, .3, 60); o.n('timp', 41, m('A2'), 3, 60); [o.n('glock', 42 + i * .12, p, 2, 44) for i, p in enumerate(ms('E6 G6 B6 E7'))]
    # 54 refrain: photographs, the thread
    walk(56, D_, 'Em6', 80); comp(56, D_, 56); o.line('mute', 54, M3, 84); o.line('vibes', 54, M3, 50, up=12, d=1.3); brush(56, 80, 54); [o.n('vibes', q, ms(p), 1.5, 56) for q, p in ((60, 'E5 B5'), (64, 'G5 D6'), (67, 'A5 E6'))]
    # 70 her model: the tenor asks, the vibraphone answers · 86 the first tune again
    walk(80, 'Em6 C7 Am7 B7'.split(), 'Em6', 74); comp(80, 'Em6 C7 Am7 B7'.split(), 50); brush(80, 88, 48); o.line('tenor', 80 + W, 'G4:.33 B4:1 E5:.67 D5:.33 B4:1 Bb4:1.67 A4:.33 C5:.67 E5:.33 D#5:2', 72); o.line('vibes', 84 + W, 'F#5:.33 A5:.67 C6:.33 B5:2', 54)
    walk(88, 'G6 C Em B7'.split(), 'Em6', 84); comp(88, 'G6 C Em B7'.split(), 60); brush(88, 96, 56); o.line('mute', 86, 'G4:1 A4:1 B4:1 C5:1 D5:1 E5:1 B4:1 A4:1 G4:1 F#4:1 E4:1.9', 92); o.line('tenor', 86, 'E4:1 F#4:1 G4:1 A4:1 B4:1 C5:1 G4:1 F#4:1 E4:1 D#4:1 B3:1.9', 66)
    o.n('kit.40', 96, 49, 4, 58); o.n('piano', 96, ms('E2 B2 G3 C#4 F#4'), 5, 70); o.line('vibes', 96 + W, 'E5:.33 G5:.67 B5:.33 C#6:.67 F#6:2.5', 58); [o.n('upright', 96 + i, p, .95, 70 - 3 * i) for i, p in enumerate(ms('E2 D2 C2 B1'))]; [o.n('upright', 100 + i, p, .95, 60) for i, p in enumerate(ms('A1 B1'))]; o.n('upright', 102, m('E2'), 5, 70); o.n('piano', 102, ms('G3 C#4 F#4 B4'), 5, 50); o.n('vibes', 102 + W, ms('E5 B5 F#6'), 5, 46); o.n('kit.40', 102, 49, 4, 36); brush(97, 102, 40)
    o.mix(dict(upright=(.085, 0, .12), piano=(.040, -.35, .35, 5200), vibes=(.050, .35, .45), mute=(.058, -.12, .45, 6500), tenor=(.040, .3, .45, 4200), timp=(.040, .1, .7), glock=(.016, .3, .7), **{'kit.40': (.030, .1, .3)}), room=1.4, wet=.30)


# ---- 4 · Auld Lang Syne: a music box alone, then the cello, then everybody. A bar is four beats; the lamps of the tree are lit on 9, from 12.4 and from 18.6
def v4():
    o = Band('v4'); H = dict(F=('F2 C3', 'A3 C4 F4'), C7=('C3 G2', 'G3 Bb3 C4 E4'), F7=('F2 C3', 'A3 Eb4 F4'), Bb=('Bb2 F2', 'Bb3 D4 F4'), Dm=('D3 A2', 'A3 D4 F4'), Am=('A2 E3', 'A3 C4 E4'), Gm=('G2 D3', 'G3 Bb3 D4'))
    V = 'C4:1 F4:1.5 E4:.5 F4:1 A4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 F4:.5 A4:1 C5:1 D5:3 D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3'; R = 'D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 D5:1 C5:1.5 A4:.5 A4:1 C5:1 D5:3 D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3'
    CV = 'F Dm C7 C7 F F7 Bb Bb F Am C7 C7 Bb C7 F Dm'.split(); CR = 'F Am C7 C7 F F7 Bb Gm F Am C7 C7 Bb C7 F F'.split()
    def arp(b, cs, ins, v, up=0, g=1.): [o.n(ins, b + 2 * i + j * .5, ([m(H[c][0].split()[0])] + ms(H[c][1])[:3])[j] + up * (j > 0), .9, v + (5 if j == 0 else 0)) for i, c in enumerate(cs) for j in range(4)]
    def bed(b, cs, v, ins='str'): [(o.n(ins, b + 2 * i, ms(H[c][1])[:3], 2.1, v), o.n('cello', b + 2 * i, m(H[c][0].split()[0]), 2, v + 6)) for i, c in enumerate(cs)]
    arp(0, ['F', 'Dm', 'Bb', 'C7'], 'harp', 50); o.n('slow', 0, ms('F3 C4'), 8, 32); o.line('box', 2, 'F5:1 A5:1 C6:2 D6:1 C6:1', 52, d=1.6)
    o.line('box', 7, V, 66, up=12, d=1.5); arp(8, CV[:8], 'harp', 42); [o.n('slow', 8 + 4 * i, ms(H[c][1])[:2], 4.2, 30) for i, c in enumerate(('F', 'C7', 'F', 'Bb'))]
    o.n('glock', 9, m('C7'), 3, 52); [o.n('glock', 12.6 + .75 * i, p, 2, 34 + 2 * i) for i, p in enumerate(ms('F6 A6 G6 C7 A6 D7 C7 F7'))]                                    # one lamp, nine more
    bed(24, CV[8:], 50); arp(24, CV[8:], 'harp', 54); o.line('str', 23, 'D5:1 C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:3', 66); [o.n('harp', 18.8 + i * .2, p, 2, 36 + 2 * i) for i, p in enumerate(ms('C5 F5 A5 C6 D6 F6 A6 C7'))]; o.n('timp', 24, m('F2'), 2, 60); o.n('choir', 24, ms('A4 C5 F5'), 4, 48); o.n('bells', 25, m('F5'), 5, 60)
    # 38 use, 50 learn, 62 share, 74 shape: each verse has one voice more
    bed(40, CR, 44); arp(40, CR, 'pizz', 52); o.line('clar', 39, R, 74); o.line('box', 39, R, 40, up=12)
    bed(72, CR, 54); arp(72, CR, 'harp', 54); arp(72, CR, 'pizz', 46); o.line('str', 71, R, 74, up=0); o.line('horn', 71, R, 60, up=-12); o.line('box', 71, R, 46, up=12); [o.n('timp', 72 + 8 * i, m('F2'), 2, 56) for i in range(3)]; [o.n('choir', 80 + 2 * i, [x + 12 for x in ms(H[c][1])[:3]], 2, 40) for i, c in enumerate(CR[4:])]
    for q in (38, 50, 62, 74): o.n('glock', q + .9, ms('C7 D7 F7 A7')[(q - 38) // 12], 2, 46)
    # 100 the last long chord, the box says the first line again
    o.n('timp', 100, m('F2'), 3, 58); o.n('bells', 100, m('F5'), 6, 58); o.n('str', 104, ms('F3 C4 A4'), 5.5, 46); o.n('cello', 104, m('F2'), 5.5, 48); o.line('box', 103, 'C5:1 F5:1.5 E5:.5 F5:1 A5:3', 56, d=1.6)
    o.mix(dict(box=(.066, -.15, .4), harp=(.050, .35, .4), glock=(.020, .3, .65), slow=(.046, 0, .7, 3800), str=(.076, -.1, .6, 6500), cello=(.056, .3, .5, 3000), pizz=(.050, -.35, .5), timp=(.050, .1, .7), choir=(.034, 0, .9, 4200), horn=(.050, .35, .8, 3600), bells=(.036, -.3, .8), clar=(.056, .2, .45)))


# ---- 5 · original: a small waltz. Three notes are asked by the piano; each thing that is given takes them up and stays (the harp remembers, the flute speaks, the pizzicato touches, the celesta mirrors, the clarinet smiles, the timpani beat)
def v5pt():
    o = Band('v5pt'); v5(o)
def v5(o):
    C = {'D': ('D3', 'F#3 A3 E4'), 'Bm': ('B2', 'F#3 A3 D4'), 'G': ('G2', 'F#3 B3 D4'), 'A': ('A2', 'E3 B3 C#4'), 'Em': ('E3', 'G3 B3 D4'), 'F#m': ('F#2', 'E3 A3 C#4'), 'D/F#': ('F#2', 'A3 D4 E4'), 'D/A': ('A2', 'F#3 A3 D4'), 'A7': ('A2', 'E3 G3 C#4')}
    LOOP = [('D', 'Bm', 'G', 'A'), ('Em', 'A', 'F#m', 'Bm'), ('G', 'A', 'D/F#', 'G'), ('Bm', 'F#m', 'G', 'D/A'), ('Em', 'G', 'A', 'A7'), ('Bm', 'G', 'D', 'A7')]
    ASK = 'A4:1 D5:1 E5:1 F#5:2 E5:1 D5:1 B4:2 C#5:3'; T = ['A4:1 D5:1 E5:1 F#5:2 E5:1 D5:1 B4:2 C#5:3', 'B4:1 E5:1 F#5:1 G5:2 F#5:1 E5:1 C#5:2 D5:3', 'D5:1 G5:1 A5:1 B5:2 A5:1 F#5:1 D5:2 E5:3', 'F#5:1 B5:1 C#6:1 A5:2 F#5:1 D5:1 G5:2 F#5:3', 'G5:1 E5:1 F#5:1 G5:2 B5:1 A5:1 E5:2 G5:3', 'F#5:1 B5:1 D6:1 B5:2 G5:1 F#5:1 D5:2 E5:3']
    INV = 'F#5:1 C#5:1 B4:1 C#5:2 E5:1 F#5:1 A5:2 G5:3'
    o.n('piano', 0, ms('D3 A3'), 5, 48); o.line('piano', 1, 'A4:1 D5:1 E5:1 F#5:4', 62, d=1.5); o.n('slow', 2, ms('D3 A3 F#4'), 7, 30); o.n('glock', 5.6, m('F#6'), 3, 30)
    for i, c in enumerate(('G', 'A', 'Bm', 'A')): b = 8 + 3 * i; o.n('piano', b, m(C[c][0]), 2.8, 52); o.n('piano', b + 1, ms(C[c][1]), 1.6, 40); o.n('slow', b, ms(C[c][1]), 3, 34)
    o.line('piano', 8, ASK, 64, d=1.4)
    for k in range(6):
        b0 = 20 + 12 * k; v = 3 * k
        for i, c in enumerate(LOOP[k]):
            b = b0 + 3 * i; r = m(C[c][0]); h = ms(C[c][1]); o.n('cello', b, r, 2.9, 46 + v); o.n('slow' if k < 2 else 'str', b, h, 3, 38 + v); o.n('piano', b, r, 1, 50); [o.n('piano', b + 1 + j, h, .7, 36) for j in (0, 1)]
            [o.n('harp', b + .5 * j, ([r + 12] + [q + 12 for q in h] + [h[1] + 12, h[0] + 12])[j], .9, 44 + (4 if j == 0 else 0) + v // 2) for j in range(6)]
            if k >= 2: o.n('pizz', b, r, .8, 58); [o.n('pizz', b + 1 + j, h[:2], .5, 46) for j in (0, 1)]
            if k == 5: [o.n('timp', b + q, m('A2') if c == 'A7' else r if r >= 40 else r + 12, .4, w) for q, w in ((0, 62), (.42, 44), (2, 58), (2.42, 40))]
        lead = ['piano', 'flute', 'pizz', 'piano', 'clar', 'horn'][k]; o.line(lead, b0, T[k], [66, 74, 78, 64, 74, 66][k], up=-12 if lead == 'horn' else 0, d=1.3 if lead == 'piano' else .96)
        if k == 2: o.line('flute', b0 + 3, 'B5:3 A5:3 G5:3', 50)
        if k == 3: o.line('celesta', b0, INV, 66, up=12); o.line('celesta', b0, T[3], 44)
        if k == 4: o.line('glock', b0, T[4], 46, up=12); o.line('celesta', b0, T[4], 52)
        if k == 5: o.line('str', b0, T[5], 60); o.line('celesta', b0, T[5], 46)
        o.n('glock', b0 + .5, m('A6') + (0, 2, 5, 0, 2, 5)[k], 2, 34); [o.n('harp', b0 - .7 + .1 * j, p, 1.5, 34 + 2 * j) for j, p in enumerate(ms('D4 F#4 A4 B4 D5 E5 F#5'))]
    # 92 the tree: all of it together · 98.4 its star · 104 only the piano, and the question is answered
    for i, c in enumerate(('G', 'A', 'D', 'D')):
        b = 92 + 3 * i; r = m(C[c][0]); h = ms(C[c][1]); o.n('cello', b, r, 3, 70); o.n('str', b, h + [h[1] + 12], 3, 66); o.n('choir', b, [q + 12 for q in h], 3, 48); o.n('timp', b, r if r >= 40 else r + 12, 2, 64); o.n('pizz', b, r, .8, 64); [o.n('harp', b + .5 * j, ([r + 12] + [q + 12 for q in h] + [h[1] + 24, h[2] + 24])[j], 1.2, 56) for j in range(6)]
    o.line('str', 92, 'D5:1 G5:1 A5:1 B5:2 C#6:1 D6:6', 76); o.line('horn', 92, 'B4:3 C#5:3 D5:6', 66); o.line('flute', 92, 'D5:1 G5:1 A5:1 B5:2 C#6:1 D6:6', 60); [o.n('glock', 95 + .55 * i, p, 2, 48) for i, p in enumerate(ms('D6 E6 F#6 A6 B6 D7'))]; o.n('bells', 98.4, m('D5'), 6, 72); o.n('glock', 98.4, m('F#7'), 3, 50)
    o.n('piano', 104, ms('D3 A3'), 5, 52); o.line('piano', 104, 'A4:1 D5:1 E5:1 F#5:3', 60, d=1.5); o.n('piano', 110, ms('G2 D3 B3'), 3, 44); o.line('piano', 110, 'E5:1 D5:1.6', 54, d=1.6); o.n('piano', 112.6, ms('D3 A3 D4 F#4'), 5, 46); o.n('slow', 104, ms('F#3 A3 D4'), 8.6, 34); o.n('slow', 112.6, ms('F#3 A3 D4'), 5, 36); o.n('celesta', 113, m('A6'), 3, 40)
    o.mix(dict(piano=(.064, -.05, .35, 7000), slow=(.046, 0, .7, 3800), str=(.064, -.1, .6, 6000), cello=(.050, .3, .5, 3000), harp=(.044, .35, .4), pizz=(.050, -.35, .45), flute=(.044, -.25, .5), clar=(.050, .25, .45), celesta=(.042, .3, .4), glock=(.018, .3, .7), timp=(.044, .1, .6), horn=(.044, .35, .8, 3600), choir=(.032, 0, .9, 4200), bells=(.032, -.3, .8)), room=2.1, wet=.38)

# ---- 6 · Deck the Halls (Welsh, before 1800), at 160: a bar is three beats of the film, so every one of the six things is one line of the song. It steps up a tone on the white page
def v6():
    o = Band('v6'); Q = .75
    A = 'C5:1.5 Bb4:.5 A4:1 G4:1 F4:1 G4:1 A4:1 F4:1 G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 F4:1 E4:1 F4:2'; B = 'G4:1.5 A4:.5 Bb4:1 G4:1 A4:1.5 Bb4:.5 C5:1 G4:1 A4:.5 B4:.5 C5:1 D5:.5 E5:.5 F5:1 E5:1 D5:1 C5:2'; Z = 'C5:1.5 Bb4:.5 A4:1 G4:1 F4:1 G4:1 A4:1 F4:1 D5:.5 D5:.5 D5:.5 D5:.5 C5:1.5 Bb4:.5 A4:1 G4:1 F4:2'
    H = dict(F=('F2', 'A3 C4 F4'), C7=('C3', 'G3 Bb3 E4'), Bb=('Bb2', 'F3 Bb3 D4'), C=('C3', 'G3 C4 E4'), Dm=('D3', 'A3 D4 F4'), Am=('A2', 'A3 C4 E4'), G7=('G2', 'G3 B3 F4'), Fa=('A2', 'A3 C4 F4'))
    CA = 'F F Dm F C7 F C7 F'.split(); CB = 'C7 C7 F C Am Dm G7 C'.split(); CZ = 'F F Dm Fa Bb F C7 F'.split()
    def bed(b0, cs, up, v, ins='pizz', st=0, bass=1):                                 # two quarters of the song to a chord
        for i, c in enumerate(cs): b = b0 + 2 * Q * i; r = m(H[c][0]) + up; h = [q + up for q in ms(H[c][1])]; bass and o.n('bass', b, r, 1.3, v + 4); o.n(ins, b, r + 12, .6, v); o.n(ins, b + Q, h, .5, v - 6); st and o.n('str', b, h, 1.55, st); st and o.n('cello', b, r + (12 if r < 38 else 0), 1.5, st + 4)
    def kit(b0, n, k=0, c=0, h=0, s=0):                                                # n bars: feet, hands, shaker, sleigh bells
        for i in range(n):
            b = b0 + 4 * Q * i
            if k: [o.n('kit.25', b + q * Q, 36, .3, k + w) for q, w in ((0, 0), (1.5, -14), (2, -4))]
            if c: [o.n('kit.25', b + q * Q, 39, .3, c) for q in (1, 3)]
            if h: [o.n('kit.25', b + j * Q / 2, 70, .1, h + (8 if j % 2 else -4)) for j in range(8)]
            if s: [o.n('kit', b + q * Q, 83, .3, s + (6 if q == 0 else -6)) for q in range(4)]
    run = lambda b, p, ins='harp', d=.09, v=44: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    # 0 Mandy: the first bar, slowly, on a celesta
    o.line('celesta', 0, 'C5:3 Bb4:1 A4:2 G4:2 F4:4', 58, Q, d=2.2); o.n('slow', 0, ms('F3 C4'), 9, 34); o.n('harp', 0, ms('F2 C3'), 5, 50); o.n('glock', 2.25, m('F6'), 2, 38); [o.n('pizz', b, m(p), .6, 40) for b, p in ((6, 'F3'), (6.75, 'A3'), (7.5, 'C4'), (8.25, 'E4'))]; o.sfx(0, 'swell', .8)
    # 9 three blinks: dev, tokens, wallets
    for i, (l, h) in enumerate((('D2', 'D3 A3 F4'), ('Bb2', 'F3 Bb3 D4'), ('C3', 'G3 Bb3 E4'))): b = 9 + 3 * i; o.n('cello', b, m(l), 2.9, 52); o.n('slow', b, ms(h), 3, 40 + 4 * i); [o.n('marimba', b + j * Q / 2, m(p) + 12, .4, 44 + (8 if j % 4 == 0 else 0)) for j, p in enumerate((h + ' ' + h.split()[1]).split() * 2)]; o.n('glock', b + .3, m(('A5', 'D6', 'E6')[i]), 2, 42); o.n('timp', b, m(l) + (12 if m(l) < 40 else 0), 1.2, 44); o.sfx(b, 'tick', .8)
    kit(9, 3, h=26)
    # 18 six balls fall into place, one note each; the hands say: go
    for i, p in enumerate(ms('C5 D5 E5 F5 G5 A5')): b = 18.375 + i * .375; o.n('celesta', b + .28, p, 1.6, 62 + 3 * i); o.n('glock', b + .28, p + 12, 1.6, 42 + 3 * i); o.n('pizz', b + .28, p - 12, .5, 50)
    o.n('slow', 18, ms('G3 Bb3 E4'), 6, 42); o.n('cello', 18, m('C3'), 5.8, 52); [o.n('timp', 21 + i * .375, m('C3'), .3, 34 + 7 * i) for i in range(8)]; [o.n('kit.25', 21 + q * Q, 39, .3, w) for q, w in ((1, 52), (3, 62), (3.5, 66))]; o.sfx(22.4, 'rise', .7)
    # 24 it remembers
    bed(24, CA, 0, 54); o.line('celesta', 24, A, 74, Q); o.line('glock', 24, A, 36, Q, up=12); kit(24, 4, k=74, h=30); [o.n('marimba', 28.875 + c * .375, m('F5') + (0, 4, 7, 12, 7, 4, 0, 4, 7, 12)[c], .4, 46) for c in range(10)]; o.n('timp', 33, m('C3'), 1.2, 56)
    # 36 it speaks: the phone rings on the bars
    bed(36, CA, 0, 56, 'marimba', 36); o.line('flute', 36, A, 70, Q, up=12); o.line('celesta', 36, A, 52, Q); kit(36, 4, k=80, c=54, h=34)
    for b in (39, 42, 45): o.sfx(b, 'chime', .9); o.n('glock', b, ms('C6 F6'), 2, 60)
    # 48 it tests: the way in is open, the way out is not
    bed(48, CB[:6], 0, 62, 'pizz', 0); o.line('pizz', 48, B[:B.index(' E5:1 D5:1')], 84, Q); o.line('clar', 48, B[:B.index(' E5:1 D5:1')], 60, Q); kit(48, 3, k=82, c=58, h=36); o.n('glock', 49.5, m('G5'), 1.5, 50); o.n('glock', 51, ms('C6 E6'), 2, 58); o.n('glock', 55.5, m('G5'), 1.5, 50)
    o.n('timp', 57, m('G2'), 2.4, 96); o.n('kit', 57, 36, 1, 78); o.n('cello', 57, ms('G2 Db3'), 2.2, 74); o.n('trem', 57, ms('G3 Bb3 Db4 E4'), 2.1, 56); o.line('celesta', 58.125, 'E5:.5 D5:.5 C5:1', 54, Q)
    # 60 it reads: strings, and then yours
    bed(60, CZ, 0, 58, 'pizz', 52); o.line('str', 60, Z, 72, Q); o.line('horn', 60, 'A4:4 F4:4 Bb4:2 A4:2 G4:2 F4:2', 54, Q, up=-12); kit(60, 4, k=82, c=58, h=36); run(65.4, 'F4 A4 C5 F5 A5 C6'); [o.n('glock', b, ms(p), 1.6, 50) for b, p in ((68, 'A5'), (68.4, 'C6'), (69, 'D6'))]; run(71.2, 'D4 F#4 A4 C5 D5 F#5 A5', v=48)
    # 72 the white page, a tone higher: everything opens
    bed(72, CA, 2, 62, 'marimba', 58); o.line('glock', 72, A, 58, Q, up=14); o.line('celesta', 72, A, 80, Q, up=2); o.line('pizz', 72, A, 60, Q, up=2); o.line('flute', 72, A, 58, Q, up=14); kit(72, 4, k=86, c=66, h=40, s=40); o.sfx(76.35, 'swoosh', .8); o.sfx(78, 'blip', 1.); o.sfx(81, 'blip', 1.)
    # 84 it has a pulse: two beats of a heart in every bar
    bed(84, CB, 2, 58, 'pizz', 56); o.line('str', 84, B, 74, Q, up=2); o.line('horn', 84, B, 56, Q, up=-10); kit(84, 4, c=54, h=34)
    for i in range(4): b = 84 + 3 * i; [o.n('kit.25', b + q, 36, .3, w) for q, w in ((0, 96), (.75, 76))]; [o.n('timp', b + q, m('G2'), .5, w) for q, w in ((0, 64), (.75, 48))]
    o.n('glock', 93, ms('G5 D6'), 2, 58); [o.n('timp', 94.5 + i * .1875, m('A2'), .2, 34 + 6 * i) for i in range(8)]; run(95.3, 'E4 A4 C#5 E5 A5 C#6 E6', v=52)
    # 96 all six: everybody, one more step up
    bed(96, CZ, 4, 70, 'pizz', 70); o.line('str', 96, Z, 88, Q, up=4); o.line('str', 96, Z, 74, Q, up=16); o.line('glock', 96, Z, 60, Q, up=16); o.line('celesta', 96, Z, 78, Q, up=4); o.line('horn', 96, Z, 74, Q, up=-8); o.line('flute', 96, Z, 56, Q, up=16); kit(96, 4, k=92, c=72, h=44, s=54); o.n('kit', 96, 49, 3, 54); [o.n('timp', 96 + 3 * i, m(p), 1.4, 74) for i, p in enumerate(('A2', 'F#2', 'D3', 'E2'))]; [o.n('choir', 96 + 1.5 * i, [q + 16 for q in ms(H[c][1])], 1.5, 48) for i, c in enumerate(CZ)]
    # 108 the end: the last bar once more, slowly
    o.n('timp', 108, m('A2'), 2, 72); o.n('bells', 108, m('A4'), 6, 64); o.n('str', 108, ms('C#4 E4 A4'), 10, 46); o.n('cello', 108, ms('A2 E3'), 10, 50); run(108.1, 'A3 C#4 E4 A4 C#5 E5 A5', d=.2, v=48); o.line('celesta', 111, 'E5:2 D5:1 C#5:1 B4:2 A4:4', 60, Q, d=2.); o.n('glock', 115.5, m('A6'), 3, 40); o.n('harp', 114, ms('A2 E3 C#4'), 4, 44)
    o.mix({**dict(celesta=(.066, -.2, .35), harp=(.044, .35, .4), glock=(.022, .3, .55), slow=(.050, 0, .7, 3800), str=(.068, -.1, .55, 6500), cello=(.050, .3, .5, 3000), pizz=(.064, -.3, .4), marimba=(.056, .3, .35), bass=(.056, 0, .1), timp=(.056, .1, .6), horn=(.048, .35, .75, 3600), choir=(.034, 0, .9, 4200), bells=(.034, -.3, .8), flute=(.044, -.25, .5), clar=(.044, .25, .4), trem=(.050, .1, .6, 5000), kit=(.030, .15, .5)), 'kit.25': (.075, 0, .12)}, room=1.6, wet=.28)


# ---- 7 · Jingle Bells (Pierpont, 1857), at 120: a beat of the song is a beat of the film. The three equal notes of the refrain are the three lights of "we are working on it", every time that it is said
def v7():
    o = Band('v7')
    H = dict(G=('G2', 'B3 D4 G4'), C=('C3', 'C4 E4 G4'), Am=('A2', 'A3 C4 E4'), A7=('A2', 'A3 C#4 G4'), D7=('D3', 'A3 C4 F#4'), Em=('E3', 'G3 B3 E4'), Bm=('B2', 'F#3 B3 D4'), Cm=('C3', 'C4 Eb4 G4'), B7=('B2', 'A3 B3 D#4'))
    R1 = 'B4:1 B4:1 B4:2 B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:4'; R2 = 'C5:1 C5:1 C5:1.5 C5:.5 C5:1 B4:1 B4:1 B4:.5 B4:.5 B4:1 A4:1 A4:1 B4:1 A4:2 D5:2'; R4 = 'C5:1 C5:1 C5:1.5 C5:.5 C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4'
    V1 = 'D4:1 B4:1 A4:1 G4:1 D4:3 D4:.5 D4:.5'; V2 = 'E4:1 C5:1 B4:1 A4:1 F#4:4 D5:1 D5:1 C5:1 A4:1 B4:4'
    def bed(b0, cs, v, ins='pizz', st=0, bass=1, step=4):                            # oom-pah: the bass on one, the chord on two, bass on three, chord on four
        for i, c in enumerate(cs):
            b = b0 + step * i; r = m(H[c][0]); h = ms(H[c][1]); f = r + 7 if r < 43 else r - 5
            for q in range(0, step, 2): bass and o.n('bass', b + q, r if q % 4 == 0 else f, .9, v + 4); o.n(ins, b + q, (r if q % 4 == 0 else f) + 12, .5, v - 4); o.n(ins, b + q + 1, h, .4, v - 8)
            st and o.n('str', b, h, step - .1, st); st and o.n('cello', b, r + (12 if r < 40 else 0), step - .1, st + 4)
    def bells(b0, n, v): [o.n('kit', b0 + i * .5, 83, .2, v + (10 if i % 2 == 0 else -8)) for i in range(n * 2)]
    def kit(b0, n, k=0, c=0, h=0):
        for b in range(b0, b0 + n):
            if k and (b - b0) % 2 == 0: o.n('kit.25', b, 36, .3, k)
            if c and (b - b0) % 2 == 1: o.n('kit.25', b, 39, .3, c)
            if h: [o.n('kit.25', b + j * .25, 70, .1, h + (8 if j % 2 else -4)) for j in range(4)]
    run = lambda b, p, ins='harp', d=.09, v=44: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    def three(b, p='B5', v=76, low='B4'): [(o.n('glock', b + i, m(p), 1.4, v), o.n('celesta', b + i, ms(low + ' ' + p), 1.2, v + 4)) for i in range(3)]; o.sfx(b, 'tick', .7); o.sfx(b + 1, 'tick', .7); o.sfx(b + 2, 'tick', .7)
    # 0 what comes next? A music box looks for the song
    o.sfx(0, 'swell', .8); o.n('slow', 0, ms('G3 D4'), 8, 32); o.n('harp', 0, ms('G2 D3'), 5, 48); o.line('box', 0, 'D5:1 B5:1 A5:1 G5:1 D5:2', 60, d=1.8); [o.n('celesta', 5.2 + i * .8, m('D6'), .8, 34 + 4 * i) for i in range(3)]
    # 8 who made this token? in minor; then the three lights
    o.n('slow', 8, ms('E3 G3 B3'), 8, 42); o.n('cello', 8, m('E3') - 12 + 12, 7.8, 50); o.n('timp', 8, m('E3') - 0, 1.6, 48); [o.n('marimba', 8 + .5 * i, ms('E4 B4 G4 B4')[i % 4], .4, 40 + (8 if i % 4 == 0 else 0)) for i in range(8)]; three(12); o.n('pizz', 12, ms('E3 G3 B3'), .5, 52); o.n('pizz', 13, ms('G3 B3 E4'), .5, 54); o.n('pizz', 14, ms('A3 C4 F#4'), .5, 58); run(14.9, 'D4 F#4 A4 C5 D5 F#5 A5', v=50)
    # 16 the dev, verified: the refrain, everybody
    o.sfx(16, 'chime', 1.); o.n('timp', 16, m('G2'), 2, 76); o.n('bells', 16, m('G4'), 5, 58); bed(16, ['G'] * 4, 62, st=58); o.line('celesta', 16, R1, 76); o.line('glock', 16, R1, 54, up=12); o.line('str', 16, R1, 74, up=0); o.line('horn', 20, 'D4:4 G4:2 F#4:2 G4:4', 52); kit(16, 16, k=84, c=60, h=34); bells(16, 16, 44)
    for i in range(3): o.sfx(24 + i * .7, 'blip', .8)
    # 32 no public dev: the same song in the dark, and the mark falls on 36
    for i, (l, h) in enumerate((('E3', 'G3 B3 E4'), ('C3', 'G3 C4 Eb4'), ('B2', 'F#3 B3 D4'), ('D3', 'F#3 A3 C4'))): o.n('slow', 32 + 4 * i, ms(h), 4, 46); o.n('cello', 32 + 4 * i, m(l), 3.9, 56)
    o.line('clar', 32, 'B4:1 B4:1 B4:2', 66); o.n('timp', 36, m('C3'), 2.6, 92); o.n('kit', 36, 36, 1, 74); o.n('trem', 36, ms('G3 C4 Eb4'), 3, 50); o.sfx(36, 'pulse', 1.); [o.n('marimba', 37.5 + .5 * i, ms('G4 Eb4 C4 G4 Eb4')[i], .4, 40) for i in range(5)]; o.line('clar', 40, 'B4:1 D5:1 G4:1.5 A4:.5 B4:3', 58); o.line('celesta', 40, 'B4:1 D5:1 G4:1.5 A4:.5 B4:3', 46, up=12)
    # 48 which wallets are really good?
    o.n('slow', 48, ms('E3 G3 B3'), 4, 44); o.n('slow', 52, ms('D3 F#3 C4'), 4, 46); o.n('cello', 48, m('E3'), 3.9, 50); o.n('cello', 52, m('D3'), 3.9, 50); [o.n('marimba', 48 + .5 * i, ms('E4 B4 G4 B4')[i % 4], .4, 42 + (8 if i % 4 == 0 else 0)) for i in range(8)]; three(52); [o.n('pizz', 52 + i, ms(p), .5, 54 + 3 * i) for i, p in enumerate(('E3 G3 B3', 'G3 B3 E4', 'A3 C4 F#4'))]; [o.n('kit.25', 55 + .25 * i, 39, .2, 40 + 7 * i) for i in range(4)]
    # 56 the dev, the tokens, the wallets: the verse walks, one voice more at every step
    bed(56, ('G', 'G'), 58); o.line('clar', 56, V1, 74); o.line('pizz', 56, V1, 66, up=12); kit(56, 8, k=78, h=30); [o.n('timp', 56 + 2 * i, m('G2') + (0, 5, 7)[i], 1.2, 54 + 5 * i) for i in range(3)]; [o.sfx(56 + 2 * i, 'token', .8) for i in range(3)]
    # 64 the map: fewer (the weak ones fall, a harp runs down), and better
    bed(64, ('Am', 'D7', 'D7', 'G'), 60, 'pizz', 54); o.line('clar', 64, V2, 62); o.line('str', 64, V2, 72); o.line('flute', 64, V2, 52, up=12); kit(64, 15, k=82, c=54, h=34)
    [o.n('harp', 68.1 + .11 * i, p, 1.4, 56 - i) for i, p in enumerate(ms('F#6 D6 C6 A5 F#5 D5 C5 A4 F#4 D4 C4 A3'))]; o.sfx(68, 'rev', .7); run(72, 'D4 F#4 A4 C5 D5 F#5 A5 C6', v=52); o.sfx(72, 'rise', .8); [o.n('glock', 73 + .5 * i, p, 1.4, 48 + 2 * i) for i, p in enumerate(ms('A5 D6 F#6 A6'))]; o.n('bells', 76, m('G4'), 4, 54)
    # 80 can it open faster? The question is the song itself
    three(80, v=82); [o.n('pizz', 80 + i, ms('G3 B3 D4'), .5, 58) for i in range(3)]; o.n('slow', 78.6, ms('G3 D4'), 5, 36); bells(80, 4, 40); run(83.2, 'G4 A4 B4 D5 G5 B5', v=50)
    bed(84, ('G', 'G', 'G'), 66, st=54); o.line('celesta', 84, 'B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:2', 80); o.line('glock', 84, 'B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:2', 56, up=12); o.line('pizz', 84, 'B4:1 B4:1 B4:2 B4:1 D5:1 G4:1.5 A4:.5 B4:2', 70); kit(84, 11, k=88, c=66, h=44); bells(84, 11, 46); [o.n('harp', 84 + .25 * i, ms('G4 B4 D5 G5')[i % 4], .5, 44) for i in range(40)]; o.sfx(84, 'swoosh', .8); o.sfx(90, 'swoosh', .7)
    # 96 can Mandy do more?
    three(96, 'C6', 82, 'C5'); [o.n('pizz', 96 + i, ms('C4 E4 G4'), .5, 58) for i in range(3)]; o.n('slow', 94.6, ms('G3 C4'), 5, 36); bells(96, 4, 40); run(99.2, 'C5 E5 G5 C6 E6', v=50)
    bed(100, ('G', 'D7', 'G'), 68, st=62); o.line('str', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 82); o.line('str', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 62, up=12); o.line('celesta', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 76); o.line('horn', 100, 'G4:4 F#4:4 D4:4', 58); o.line('glock', 100, 'C5:1 B4:1 B4:1 B4:.5 B4:.5 D5:1 D5:1 C5:1 A4:1 G4:4', 54, up=12); kit(100, 11, k=90, c=70, h=44); bells(100, 11, 50); [o.sfx(q, 'tick', .8) for q in (100, 104, 108)]; o.n('timp', 108, m('G2'), 2, 76); o.n('kit', 108, 49, 2, 44)
    # 112 the white page: it is quiet, and it asks
    o.n('slow', 112, ms('C4 E4 G4'), 4, 40); o.n('slow', 116, ms('B3 D4 G4'), 4, 36); o.line('piano', 112, 'E5:1 E5:1 E5:2 D5:1 D5:1 D5:2', 58, d=1.6); o.n('piano', 112, ms('C3 G3'), 4, 46); o.n('piano', 116, ms('G2 D3'), 4, 44); [o.n('box', 116 + i, m('B5'), 1.2, 40) for i in range(3)]
    # 120 a day off? Everybody waits; the three lights; the last little step of the song
    o.line('bassoon', 120, 'D3:1 B3:1 A3:1 G3:1', 74) if 'bassoon' in PROG else o.line('clar', 120, 'D4:1 B4:1 A4:1 G4:1', 76, up=-12); [o.n('pizz', 120 + i, m(p), .4, 58) for i, p in enumerate(('G2', 'D3', 'G2', 'D3'))]
    three(124, v=86); [o.n('pizz', 124 + i, ms('G3 B3 D4'), .5, 62) for i in range(3)]; o.n('pizz', 127, m('D4'), .4, 64); o.n('pizz', 127.5, m('D4') + 2, .4, 60)
    # 128 the end
    o.n('timp', 128, m('G2'), 2, 74); o.n('bells', 128, m('G4'), 6, 62); bed(128, ('D7',), 58, st=56); o.line('str', 128, 'D5:1 D5:1 C5:1 A4:1 G4:6', 76, d=1.); o.line('celesta', 128, 'D5:1 D5:1 C5:1 A4:1 G4:6', 74, d=1.6); o.line('glock', 128, 'D5:1 D5:1 C5:1 A4:1 G4:6', 48, up=12); bells(128, 5, 44); o.n('str', 132, ms('G3 B3 D4'), 5.5, 54); o.n('cello', 132, m('G2') + 0, 5.5, 58); run(132, 'G3 B3 D4 G4 B4 D5 G5 B5', d=.14, v=50); [o.n('glock', 134.4 + i * .8, m('B6'), 1.6, 40 - 4 * i) for i in range(3)]
    o.mix({**dict(celesta=(.064, -.2, .35), box=(.050, -.1, .45), harp=(.044, .35, .4), glock=(.024, .3, .55), slow=(.048, 0, .7, 3800), str=(.066, -.1, .55, 6500), cello=(.050, .3, .5, 3000), pizz=(.062, -.3, .4), marimba=(.050, .3, .35), bass=(.054, 0, .1), timp=(.056, .1, .6), horn=(.046, .35, .75, 3600), bells=(.034, -.3, .8), flute=(.040, -.25, .5), clar=(.054, .25, .4), trem=(.046, .1, .6, 5000), piano=(.058, -.05, .4, 7000), kit=(.032, .15, .5)), 'kit.25': (.070, 0, .12)}, room=1.6, wet=.28)



# ---- 8 · an original piece for a clock (D major). Tick and tock are the two beats of everything; flash is played in sixteenths, fast in eighths, patient in long notes, and the hour strikes when its hand comes round
def v8():
    o = Band('v8')
    H = dict(D=('D3', 'A3 D4 F#4'), G=('G2', 'B3 D4 G4'), A=('A2', 'A3 C#4 E4'), Bm=('B2', 'F#3 B3 D4'), Em=('E3', 'G3 B3 E4'), A7=('A2', 'G3 C#4 E4'), F=('F#2', 'A3 C#4 F#4'), Gm=('G2', 'Bb3 D4 G4'))
    T1 = 'D5:1 A4:.5 B4:.5 D5:1 E5:1 F#5:1.5 E5:.5 D5:2'; T2 = 'E5:1 B4:.5 C#5:.5 E5:1 F#5:1 G5:1.5 F#5:.5 E5:2'; T3 = 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 B5:1.5 A5:.5 F#5:2'; T4 = 'G5:1 F#5:.5 E5:.5 D5:1 C#5:1 D5:4'
    def clock(b0, b1, v=54, step=1.):                                               # tick, tock: a small block of wood and a plucked string
        for i in range(int(round((b1 - b0) / step))): b = b0 + i * step; o.n('kit', b, 76 if i % 2 == 0 else 77, .2, v - 7 * (i % 2)); o.n('pizz', b, m('D4') if i % 2 == 0 else m('A3'), .3, v - 10)
    def bed(b0, cs, v, st=0, step=4, ins='pizz'):
        for i, c in enumerate(cs):
            b = b0 + step * i; r = m(H[c][0]); h = ms(H[c][1]); f = r + 7 if r < 43 else r - 5
            for q in range(0, step, 2): o.n('bass', b + q, (r if r < 45 else r - 12) if q % 4 == 0 else (f if f < 45 else f - 12), .9, v + 4); o.n(ins, b + q, (r if q % 4 == 0 else f) + 12, .5, v - 4); o.n(ins, b + q + 1, h, .4, v - 8)
            st and o.n('str', b, h, step - .1, st); st and o.n('cello', b, r, step - .1, st + 4)
    def kit(b0, n, k=0, c=0, h=0):
        for b in range(b0, b0 + n):
            if k and (b - b0) % 2 == 0: o.n('kit.25', b, 36, .3, k)
            if c and (b - b0) % 2 == 1: o.n('kit.25', b, 39, .3, c)
            if h: [o.n('kit.25', b + j * .25, 70, .1, h + (8 if j % 2 else -4)) for j in range(4)]
    run = lambda b, p, ins='harp', d=.09, v=44: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    # 0 a wallet buys: the clock, and four notes. 6 it left: the clock stops
    o.sfx(0, 'swell', .8); clock(0, 6, 60); o.n('slow', 0, ms('D3 A3'), 6, 36); o.line('celesta', 1.5, 'D5:.5 F#5:.5 A5:1', 64, d=1.6); o.sfx(2.4, 'token', .8); o.line('celesta', 4, 'G5:.5 F#5:.5 E5:1', 56, d=1.6); o.sfx(6, 'rev', .7); o.n('timp', 6, m('B2'), 2, 62); o.n('slow', 6, ms('B2 F#3 D4'), 2.4, 46)
    # 8 we tested our own: every word on its beat, low
    for b, c, l in ((8, 'Bm', 1), (9, 'Bm', 1), (10, 'G', 1), (11, 'A7', 1.6)): r = m(H[c][0]); o.n('pizz', b, [r, r + 12], .6, 74); o.n('str', b, ms(H[c][1]), l * .9, 62); o.n('cello', b, r, l * .9, 66); o.n('kit', b, 76 if b % 2 == 0 else 77, .2, 58)
    o.n('timp', 11, m('A2'), 1.4, 64); run(12.2, 'A3 C#4 E4 G4 A4 C#5 E5', v=46)
    # 13 the map fills · 17 the ones that go, one block of wood for each group · 21 the others come closer · 23 the tune
    o.n('bells', 13, m('D4'), 5, 60); o.n('timp', 13, m('D3'), 2, 70); o.n('slow', 13, ms('D3 A3 D4 F#4'), 4, 50); [o.n('harp', 13 + .14 * i, p, 1.6, 44 + i) for i, p in enumerate(ms('D3 A3 D4 F#4 A4 D5 E5 F#5 A5 B5 D6 F#6'))]; clock(15, 17, 56)
    [o.n('kit', 17 + .2 * i, 77 if i % 2 else 76, .1, 62 - i) for i in range(18)]; [o.n('marimba', 17 + .2 * i, p, .25, 66 - i) for i, p in enumerate(ms('F#6 E6 D6 B5 A5 F#5 E5 D5 B4 A4 F#4 E4 D4 B3 A3 F#3 E3 D3'))]; o.n('trem', 17, ms('B3 D4 F#4'), 3.7, 46); o.n('cello', 17, m('B2'), 3.6, 52); o.sfx(17, 'rev', .5)
    o.n('slow', 20.8, ms('G3 B3 E4'), 2.2, 46); run(21.1, 'E4 G4 B4 C#5 E5 G5 A5 B5', d=.2, v=48); o.sfx(22, 'rise', .8); kit(23, 5, k=84, c=60, h=40); bed(23, ('D',), 66, 62); o.line('str', 23, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 D5:1', 74); o.line('celesta', 23, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 D5:1', 74); o.line('horn', 23, 'D4:2 A4:2', 54); o.n('timp', 23, m('D3'), 1.6, 72)
    # 28 the white page: only the clock and a piano
    clock(28, 32, 52); o.n('piano', 28, ms('D3 A3'), 4, 46); o.line('piano', 28, 'D5:1 F#5:.5 A5:.5 G5:.5 E5:1', 62, d=1.5)
    # 32 flash: sixteenths; three times in, three times out
    kit(32, 8, k=88, c=64, h=52); [o.n('marimba', 32 + .25 * i, ms('D5 A4 F#5 A4 E5 A4 F#5 D5')[i % 8], .22, 54 + (12 if i % 4 == 0 else 0)) for i in range(31)]
    for i, c in enumerate(('Bm', 'A')): r = m(H[c][0]); [o.n('bass', 32 + 4 * i + .5 * j, r, .4, 68 - 8 * (j % 2)) for j in range(8)]; o.n('str', 32 + 4 * i, ms(H[c][1]), 3.8, 44)
    for a, z in ((32.6, 33.6), (34.6, 35.4), (36.4, 37.6)): o.sfx(a, 'token', .7); [o.n('glock', a + j * (z - a) / 4, p, .4, 52 + 3 * j) for j, p in enumerate(ms('A5 B5 D6 E6'))]; o.sfx(z, 'swoosh', .7)
    # 40 fast: eighths; it walks, and leaves
    kit(40, 8, k=82, c=58, h=36); clock(40, 48, 58, .5); [o.n('bass', 40 + j, m('G2') if j < 4 else m('A2'), .8, 66) for j in range(8)]; o.line('clar', 40, T1, 70); o.line('pizz', 40, T1, 62, up=12); o.n('str', 40, ms('B3 D4 G4'), 3.9, 46); o.n('str', 44, ms('A3 C#4 E4'), 3.9, 46); o.sfx(40.6, 'token', .7); o.sfx(45, 'swoosh', .7); run(47.2, 'A4 C#5 E5 G5', d=.2, v=46)
    # 48 patient: long notes, one tick for two beats; at 52.6 the hour strikes
    clock(48, 58, 50, 2.); o.n('timp', 48, m('D3'), 2, 58); o.sfx(48.6, 'token', .7)
    for b, c, d in ((48, 'D', 4), (52, 'G', 2.6), (54.6, 'A7', 3.4)): o.n('slow', b, ms(H[c][1]), d + .2, 56); o.n('cello', b, m(H[c][0]), d, 60)
    o.line('violin', 48.6, 'A4:2 D5:2 F#5:3 E5:1 D5:1.4', 74); o.line('horn', 49, 'D4:3.6 G4:2 C#4:3', 50); [o.n('harp', 48 + .5 * i, p, 1.8, 42) for i, p in enumerate(ms('D3 A3 D4 F#4 A4 F#4 D4 A3 G2 D3 G3 B3 D4 B3 G3 D3 A2 E3 G3'))]; o.n('bells', 52.6, m('D4'), 6, 84); o.n('bells', 52.6, m('D3'), 6, 66); o.n('glock', 52.6, m('D6'), 2, 50)
    # 58 the site: the tune, everybody. 62 one tap
    bed(58, ('D', 'Bm', 'D'), 68, 60); kit(58, 12, k=88, c=66, h=44); clock(58, 70, 44); o.line('str', 58, T1, 80); o.line('celesta', 58, T1, 74); o.line('glock', 58, T1, 48, up=12); o.line('str', 66, 'G5:1 F#5:.5 E5:.5 D5:1 C#5:.8', 78); o.line('celesta', 66, 'G5:1 F#5:.5 E5:.5 D5:1 C#5:.8', 72); o.line('horn', 58, 'D4:4 F#4:4 G4:2 A4:2', 54); o.n('timp', 58, m('D3'), 2, 74); o.sfx(58, 'swoosh', .8); o.sfx(62, 'tick', 1.); run(62, 'D5 F#5 A5 D6 F#6', d=.12, v=52)
    # 70 six: a note for each · 76 five go, a note less each time, and the clock is alone · 81 one is still in
    o.n('slow', 70, ms('D3 A3 D4'), 6, 48); o.n('cello', 70, m('D3'), 6, 54); clock(70, 80, 46)
    for i, p in enumerate(ms('D5 E5 F#5 A5 B5 D6')): o.n('celesta', 70.6 + .5 * i, p, 1.6, 66 + 2 * i); o.n('pizz', 70.6 + .5 * i, p - 12, .4, 58); o.sfx(70.6 + .5 * i, 'token', .55)
    for j, (p, c) in enumerate(zip(ms('B5 A5 F#5 E5 D5'), (ms('B3 D4 F#4 B4'), ms('A3 D4 F#4'), ms('G3 B3 D4'), ms('G3 B3'), ms('G3')))): b = 76 + .8 * j; o.n('marimba', b, p, .5, 68 - 3 * j); o.n('kit', b, 77, .2, 64); o.n('str', b, c, .76, 52 - 5 * j); o.sfx(b, 'tick', .6)
    o.n('timp', 81, m('D3'), 3, 66); o.n('bells', 81, m('D4'), 5, 58); o.n('slow', 81, ms('D3 A3 D4 F#4'), 5.2, 58); o.n('cello', 81, m('D3'), 5, 62); o.line('violin', 81, 'F#5:1.5 E5:.5 D5:1 A5:2', 78); run(81, 'D4 F#4 A4 D5 F#5 A5', d=.1, v=48); [o.n('celesta', 81 + i, m('A5'), 1, 54 - 4 * i) for i in range(4)]
    # 86 the page of the token: quiet, walking
    bed(86, ('Em', 'A'), 60, 50); clock(86, 94, 46); kit(86, 8, k=70, h=32); o.line('clar', 86, T2, 68); o.line('celesta', 86, T2, 58, up=12); o.sfx(86, 'swoosh', .7); [o.sfx(87 + .5 * i, 'blip', .5) for i in range(2)]
    # 94 nine bought, all left: in minor. 100 we say it: the major comes back
    for i, c in enumerate(('Bm', 'Gm')): b = 94 + 3 * i; o.n('slow', b, ms(H[c][1]), 3, 50); o.n('cello', b, m(H[c][0]), 2.9, 56)
    clock(94, 97, 50); o.line('clar', 94.2, 'F#5:1 D5:1 B4:1.6', 62); o.sfx(97.6, 'tick', .9); o.n('celesta', 97.6, ms('Bb4 G5'), 2, 54); o.n('timp', 96.1, m('B2'), 1.4, 60)
    o.n('timp', 100, m('D3'), 2.4, 80); o.n('bells', 100, m('D4'), 5, 66); bed(100, ('D',), 66, 64); o.line('horn', 100, 'D4:1 F#4:1 A4:2', 66); o.line('str', 100, 'D5:1 F#5:1 A5:2', 76); kit(100, 4, k=84, c=62, h=40); run(103.1, 'A4 C#5 E5 G5 A5', v=48)
    # 104 ask Mandy: keys, and the answer
    bed(104, ('G', 'D'), 62, 46); o.n('bass', 112, m('A2'), .9, 64); o.n('pizz', 112, ms('A3 C#4 E4'), .4, 56); o.n('pizz', 113, ms('A3 C#4 G4'), .4, 58); kit(104, 10, k=76, c=52, h=36); [o.n('marimba', 104.9 + .17 * i, m('D5') + (0, 2, 4, 7)[i % 4], .15, 50 + 6 * (i % 3 == 0)) for i in range(14)]; o.sfx(104, 'swoosh', .7); o.sfx(107.4, 'blip', 1.); o.line('clar', 108, 'A5:1 F#5:.5 G5:.5 A5:1 F#5:1 E5:2', 66); o.line('pizz', 108, 'A5:1 F#5:.5 G5:.5 A5:1 F#5:1 E5:2', 58)
    # 114 the white page: three lines, three answers of a piano
    clock(114, 122, 46); [(o.line('piano', 114.2 + 2 * i, s, 64, d=1.5), o.n('piano', 114.2 + 2 * i, ms(l), 2.4, 46)) for i, (s, l) in enumerate((('D5:.5 E5:.5 F#5:1', 'D3 A3'), ('E5:.5 F#5:.5 G5:1', 'E3 B3'), ('F#5:.5 A5:.5 B5:1', 'G2 D3')))]; o.n('slow', 118.2, ms('G3 B3 D4'), 3.8, 42); o.n('piano', 120.2, ms('A2 E3 G3 C#4'), 2, 44); run(121.2, 'A3 C#4 E4 G4 A4 C#5 E5', v=46)
    # 122 the end: the tune once more, and the clock goes on alone
    o.n('timp', 122, m('D3'), 2, 78); o.n('bells', 122, m('D4'), 6, 66); bed(122, ('D', 'G'), 66, 62); kit(122, 7, k=84, c=60, h=40); o.line('str', 122, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 G5:1 E5:1 D5:5', 80); o.line('celesta', 122, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 G5:1 E5:1 D5:4', 74); o.line('glock', 122, 'F#5:1 D5:.5 E5:.5 F#5:1 A5:1 G5:1 E5:1 D5:4', 48, up=12); o.line('horn', 122, 'D4:4 B3:2 A3:4', 56); o.n('str', 128, ms('A3 D4 F#4'), 5.6, 54); o.n('cello', 128, m('D3'), 5.6, 58); run(128, 'D3 A3 D4 F#4 A4 D5 F#5 A5', d=.14, v=50); clock(128, 133, 54); o.n('bells', 128, m('D3'), 5, 50)
    o.mix({**dict(celesta=(.064, -.2, .35), harp=(.044, .35, .4), glock=(.024, .3, .55), slow=(.050, 0, .7, 3800), str=(.064, -.1, .55, 6500), violin=(.048, -.15, .5, 6000), cello=(.050, .3, .5, 3000), pizz=(.060, -.3, .35), marimba=(.054, .3, .3), bass=(.054, 0, .1), timp=(.056, .1, .6), horn=(.046, .35, .75, 3600), bells=(.036, -.3, .8), clar=(.052, .25, .4), trem=(.044, .1, .6, 5000), piano=(.060, -.05, .4, 7000), kit=(.034, .12, .22)), 'kit.25': (.066, 0, .12)}, room=1.6, wet=.28)


if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()
