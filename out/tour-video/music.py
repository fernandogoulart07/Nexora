#!/usr/bin/env python3
"""The sound of the tour. python3 music.py → audio/tour.wav (48 kHz) and data/eq.json (the bars of the radio). b = beats of half a second, as in tour.js.
An original tune in D minor that ends in F, played by FluidSynth (MuseScore General, MIT). On the stop of the radio: the stations of the site themselves (render_station.js, the engine of the site). On MANDY FILES: the sound of its
own opening (out/mandy-intro) and the band of the site. Her voice: lines already recorded for the site. Effects: only the ones of the site (render_sfx.js)."""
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
        o.name = name; o.end = float(re.search(r'END = ([\d.]+)', open(f'{HERE}/{name}.js').read())[1]) * .5; o.N = int((o.end + 6) * SR); o.P = {}; o.fx = np.zeros((o.N, 2)); o.vo = np.zeros(o.N); o.r = np.random.default_rng(5); o.lvl = {}; o.ext = []
    def n(o, ins, b, p, d, v, hum=1.):                                              # one note or a chord: at beat b, d beats long, v = how strong
        for i, q in enumerate(p if isinstance(p, (list, tuple)) else [p]): o.P.setdefault(ins, []).append((max(0, b * .5 + hum * (o.r.normal(0, .005) + .008 * i)), q, max(.05, d * .5), int(np.clip(v + o.r.normal(0, 2.2) * hum, 6, 124))))
    def line(o, ins, b, s, v, step=1., d=None, up=0):                               # 'D5:2 E5:1 -:1' → notes one after the other, lengths in steps
        for q in s.split(): p, _, l = q.partition(':'); l = float(l or 1); (p != '-') and o.n(ins, b, [m(x) + up for x in p.split('+')], l * step * (d or .96), v); b += l * step
        return b
    def sfx(o, b, name, g=1.): x = np.fromfile(f'{A}/sfx/{name}.f32', np.float32).reshape(-1, 2) * g; i = int(b * .5 * SR); k = min(len(x), o.N - i); o.fx[i:i + k] += x[:k]
    def voice(o, b, text, g=1., cut=None):                                                    # a line that Mandy has already recorded for the site; → what the film needs to write it as she says it
        h = 0x811c9dc5
        for c in text: h = ((h ^ ord(c)) * 0x01000193) & 0xffffffff
        f = f'{HERE}/../../assets/vo/en/{h:08x}.bt1.mp3'; w = tempfile.mktemp('.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', str(SR), w], check=True); x, _ = sf.read(w); os.remove(w); x = x if cut is None else x[:int(cut * SR)] * np.minimum(1, np.maximum(0, cut * SR - np.arange(min(len(x), int(cut * SR)))) / (.03 * SR)); i = int(b * .5 * SR); o.vo[i:i + len(x)] += x * g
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
        z = filt(dry + rev * wet, 'high', 30) + o.fx * .5; ref = z[int(20 * .5 * SR):int(43 * .5 * SR)]; ref = np.sqrt((ref ** 2).mean())                  # how loud the band plays on the first stops: the radio and MANDY FILES are set by it
        for b, x, g in o.ext: i = int(b * .5 * SR); k = min(len(x), o.N - i); y = x[:k]; act = np.abs(y).max(1) > 1e-3; z[i:i + k] += y * (g * ref / np.sqrt((y[act] ** 2).mean()))
        if o.vo.any():                                                              # under her voice the music steps back, like on the site
            on = (np.convolve(np.abs(o.vo[::480]), np.ones(40) / 40, 'same') > .004).astype(float); on = np.convolve(on, np.hanning(46) / np.hanning(46).sum(), 'same'); d = np.interp(np.arange(o.N), np.arange(len(on)) * 480, on); lev = np.sqrt((z[np.abs(z).max(1) > 1e-3] ** 2).mean()); v = filt(o.vo, 'high', 90); v *= lev * 1.75 / np.sqrt((v[np.abs(v) > 1e-3] ** 2).mean()); z = z * (1 - .58 * d)[:, None] + v[:, None]
        z = z[:int(o.end * SR)]; f = int(fade * SR); z[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; k = int(.01 * SR); z[:k] *= np.linspace(0, 1, k)[:, None]; z *= .7 / np.abs(z).max(); p = f'{A}/_{o.name}.wav'; sf.write(p, z, SR, 'PCM_24')
        def meas(q): e = subprocess.run(['ffmpeg', '-hide_banner', '-i', q, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[1]; return [float(e.split(k)[1].split()[0]) for k in ('I:', 'Peak:')]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f'volume={lufs - meas(p)[0]}dB,alimiter=limit=0.85:attack=6:release=180:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', f'{A}/{o.name}.wav'], check=True); os.remove(p); print(o.name, f'{len(z) / SR:.2f}s', meas(f'{A}/{o.name}.wav'))

W = os.environ.get('NXV_WORK', tempfile.gettempdir()); load = lambda f, a=(): np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
def edge(x, a=.01, z=.05): x = x.copy(); i, j = int(a * SR), int(z * SR); x[:i] *= np.linspace(0, 1, i)[:, None]; x[-j:] *= np.linspace(1, 0, j)[:, None]; return x


def tour():
    o = Band('tour'); H = dict(Dm=('D3', 'A3 D4 F4'), Bb=('Bb2', 'F3 Bb3 D4'), F=('F3', 'A3 C4 F4'), C=('C3', 'G3 C4 E4'), Gm=('G2', 'Bb3 D4 G4'), Am=('A2', 'A3 C4 E4'), A7=('A2', 'G3 C#4 E4'), Eb=('Eb3', 'G3 Bb3 Eb4'))
    TA = 'A4:1.5 G4:.5 F4:1 D4:1 F4:1.5 G4:.5 A4:1 F4:1 C5:1.5 A4:.5 G4:1 F4:1 G4:2 E4:1 G4:1'                       # the walk: sixteen beats, Dm Bb F C
    TB = 'D5:1 C5:.5 A4:.5 F4:1 A4:1 D5:1.5 C5:.5 Bb4:1 F4:1 A4:1 C5:.5 F5:.5 E5:1 C5:1 D5:1 C5:1 G4:2'
    def cut(s, n):                                                                    # the first n beats of a tune
        r, t = [], 0.
        for q in s.split(): p, l = q.split(':'); l = min(float(l), n - t); l > 0 and r.append(f'{p}:{l}'); t += l
        return ' '.join(r)
    def bass(b0, cs, v, step=4, ins='bass', eighth=1):
        for i, c in enumerate(cs):
            r = m(H[c][0]); r = r if r < 47 else r - 12
            for q in np.arange(0, step, .5 if eighth else 1): o.n(ins, b0 + step * i + q, r + (12 if eighth and q % 2 == 1.5 else 0), .42 if eighth else .9, v - (0 if q % 2 == 0 else 9))
    def pad(b0, cs, v, step=4, ins='str'): [(o.n(ins, b0 + step * i, ms(H[c][1]), step - .1, v), o.n('cello', b0 + step * i, m(H[c][0]), step - .1, v + 2)) for i, c in enumerate(cs)]
    def arp(b0, cs, v, step=4, ins='marimba', up=12, d=.25):
        for i, c in enumerate(cs):
            h = [q + up for q in ms(H[c][1])]; P = [h[0], h[1], h[2], h[1], h[0] + 12, h[2], h[1], h[2]]
            for j in range(int(step / d)): o.n(ins, b0 + step * i + d * j, P[j % 8], d * .9, v + (10 if j % 8 == 0 else 3 if j % 2 == 0 else -5))
    def kit(b0, b1, k=0, s=0, h=0, o4=0):
        for b in np.arange(b0, b1 - 1e-6, 1):
            if k: o.n('kit.25', b, 36, .3, k)
            if s and round(b - b0) % 2 == 1: o.n('kit.25', b, 39, .3, s); o.n('kit.25', b, 38, .3, s - 22)
            if h: [o.n('kit.25', b + j * .25, 42, .1, h + (0, -12, 6, -14)[j]) for j in range(4)]
            if o4: o.n('kit.25', b + .5, 46, .2, o4)
    crash = lambda b, v=64: o.n('kit', b, 49, 3, v); run = lambda b, p, ins='harp', d=.1, v=48: [o.n(ins, b + d * i, q, 1.6, v + 2 * i) for i, q in enumerate(ms(p))]
    roll = lambda b0, b1, v0=30, v1=84: [o.n('kit', b0 + i * .125, 38, .1, v0 + (v1 - v0) * i / ((b1 - b0) * 8)) for i in range(int((b1 - b0) * 8))]
    # 0 her voice; under it only a heartbeat of marimba and long strings
    o.voice(.5, "Hey, I'm Mandy. Want to start with a wallet, a token, or take a walk with me around NEXORA? Pick a path and I'll show you where everything is.", cut=5.02)
    pad(0, ('Dm', 'Bb', 'F'), 44); arp(0, ('Dm', 'Bb'), 38, d=.5); arp(8, ('F',), 44, d=.5); o.n('piano', 0, ms('D3 A3 D4'), 4, 54); o.sfx(3, 'wallet', .6); o.sfx(5.4, 'token', .6); [o.sfx(6.8 + .32 * i, 'tick', .8) for i in range(4)]; run(10.6, 'F3 A3 C4 F4 A4 C5 F5', d=.17, v=44)
    # 12 the door: one low note, the click, and everything comes in
    o.n('slow', 12, ms('D2 D3 A3'), 5.4, 50); o.n('timp', 12, m('D2'), 2, 64); o.sfx(14, 'tick', 1.4); o.sfx(14, 'swell', 1.); o.sfx(14.6, 'rise', .8); o.n('trem', 14.4, ms('A3 D4 E4'), 5.4, 50); roll(17, 20, 18, 70); run(18.4, 'A3 C4 D4 E4 G4 A4 C5 D5 E5 G5', d=.15, v=50); o.n('cello', 16, m('A2'), 4, 58)
    # 20 stop 1. The groove; the walk on strings and glockenspiel
    crash(20); o.n('timp', 20, m('D2'), 2, 84); kit(20, 34, 92, 62, 44, 0); bass(20, ('Dm', 'Bb', 'F'), 74); bass(32, ('C',), 74, step=2); arp(20, ('Dm', 'Bb', 'F'), 50); arp(32, ('C',), 50, step=2); pad(20, ('Dm', 'Bb', 'F'), 50); pad(32, ('C',), 50, step=2)
    o.line('pizz', 20, cut(TA, 14), 76, up=12); o.line('glock', 20, cut(TA, 14), 52, up=24); o.voice(24.3, 'Click a wallet sphere to open the tokens it holds.'); o.sfx(27, 'wallet', 1.); o.sfx(24, 'pulse', .35); [o.sfx(20.2 + .2 * i, 'tick', .5) for i in range(8)]
    # 34 stop 2
    crash(34, 50); o.sfx(34, 'swoosh', .9); kit(34, 43, 92, 64, 46, 38); bass(34, ('Dm', 'Bb'), 76); bass(42, ('C',), 76, step=1); arp(34, ('Dm', 'Bb'), 52); arp(42, ('C',), 52, step=1); pad(34, ('Dm', 'Bb'), 52); o.line('str', 34, cut(TB, 9), 74); o.line('celesta', 34, cut(TB, 9), 70, up=12); o.voice(34.4, 'Here are the tokens.'); o.sfx(38, 'swoosh', .8); o.sfx(36.1, 'token', .8)
    # 43 stop 3: the drums step back; he is being looked at. 49 the answer
    o.sfx(43, 'swoosh', .9); o.n('timp', 43, m('G2'), 2, 66); bass(43, ('Gm',), 66, step=6, eighth=0); arp(43, ('Gm',), 44, step=6, d=.5, ins='pizz'); o.n('trem', 43, ms('Bb3 D4 G4'), 5.8, 44); [o.n('kit', 43 + j * .5, 77 if j % 2 else 76, .1, 48 + j) for j in range(12)]; o.voice(43.7, "Let me check this dev's wallet."); roll(48, 49, 20, 60)
    o.sfx(49, 'chime', .9); crash(49, 46); kit(49, 56, 90, 60, 42, 0); bass(49, ('F', 'C'), 74, step=3.5); arp(49, ('F', 'C'), 52, step=3.5); pad(49, ('F', 'C'), 56, step=3.5); o.line('horn', 49, 'C4:1.5 A3:.5 F4:1.5 G4:1.5 E4:1.5', 60); o.line('glock', 49, 'C6:1 A5:.5 F6:1 E6:1 G5:1.5', 50)
    # 56 stop 4: red. The bottom falls out
    o.n('timp', 56, m('Eb2'), 3, 88); o.n('trem', 56, ms('G3 Bb3 Eb4'), 4, 56); o.n('cello', 56, m('Eb2'), 4, 66); o.n('bass', 56, m('Eb2'), 3.6, 80); o.voice(57, 'The dev sold. This token is out.'); [o.n('kit', 56 + j, 35, .3, 74) for j in range(4)]; roll(59.4, 60.6, 24, 86); o.sfx(60.7, 'pulse', 1.4); o.sfx(60.7, 'rev', 1.); o.n('timp', 60.7, m('A2'), 3, 100); o.n('brass', 60.7, ms('A2 E3 A3 C#4'), 1.6, 84); crash(60.7, 70); o.n('slow', 60.7, ms('A2 E3 G3 C#4'), 3.2, 54); run(62.4, 'A3 C#4 E4 G4 A4 C#5 E5', d=.2, v=48)
    # 64 stop 5. 71 five at a time: a note for each screen
    crash(64, 54); o.sfx(64, 'swoosh', .9); kit(64, 78, 92, 64, 46, 0); bass(64, ('Dm', 'Bb', 'F'), 76); bass(76, ('C',), 76, step=2); arp(64, ('Dm', 'Bb', 'F'), 52); arp(76, ('C',), 52, step=2); pad(64, ('Dm', 'Bb', 'F'), 52); pad(76, ('C',), 52, step=2); o.line('clar', 64, cut(TA, 7), 74, up=12); [o.sfx(64.4 + .12 * i, 'tick', .7) for i in range(8)]; o.sfx(66.4, 'swell', .7)
    for i, p in enumerate(ms('F5 A5 C6 E6 F6')): o.n('celesta', 71.4 + .5 * i, p, 1.4, 82); o.n('glock', 71.4 + .5 * i, p, 1.2, 58); o.sfx(71.4 + .5 * i, 'blip', 1.2)
    o.line('str', 74, 'A5:1 G5:.5 F5:.5 G5:1 E5:1', 76)
    # 78 stop 6: lighter, a conversation of pizzicato and clarinet
    o.sfx(78, 'swoosh', .8); bass(78, ('Bb', 'Dm'), 66, step=5, eighth=0); arp(78, ('Bb', 'Dm'), 48, step=5, d=.5, ins='pizz'); pad(78, ('Bb', 'Dm'), 46, step=5); kit(78, 88, 0, 50, 38, 0); o.voice(78.5, "I'm right here, listening. Ask me anything about the network.", cut=1.36); [o.n('marimba', 81.2 - .9 + .11 * i, m('D5') + (0, 3, 5, 7)[i % 4], .1, 44) for i in range(8)]; o.sfx(81, 'blip', 1.4); o.line('clar', 82, 'F5:.5 G5:.5 A5:1 D5:1 F5:1 E5:.5 C5:.5 D5:1', 72); roll(86.6, 88, 20, 64); o.sfx(84.5, 'swoosh', .8); o.sfx(84.7, 'wallet', .7)
    # 88 stop 7: the radio. The page, then four stations with their own music, and the noise between them
    fm = np.fromfile(W + '/st/fm.f32', np.float32).astype(float).reshape(-1, 2); o.ext.append((88, edge(fm[int(.05 * SR):int(.05 * SR) + int(1.5 * SR)]), 1.0)); o.voice(88.7, 'Turn it up!'); o.sfx(88, 'swoosh', .8); eq = {}
    r = np.random.default_rng(3); wh = filt(filt(r.normal(size=(SR, 2)), 'high', 700), 'low', 6000)
    for k, a, z in (('lofi', 91, 93.5), ('synth', 93.5, 96.5), ('metal', 96.5, 99), ('aku', 99, 102)):
        x = np.fromfile(f'{W}/st/{k}.f32', np.float32).astype(float).reshape(-1, 2); off = {'metal': int((.05 + 4 * 1.6 if False else .05) * SR)}.get(k, int(.05 * SR)); n = int((z - a) * .5 * SR); y = edge(x[off:off + n], .012, .06); o.ext.append((a, y, 1.22 if k != 'lofi' else 1.1)); o.ext.append((a - .16, wh[:int(.17 * SR)] * (np.hanning(int(.17 * SR)) ** .6)[:, None], .62))
        F = np.fft.rfftfreq(4096, 1 / SR); E = np.geomspace(55, 9000, 25); mo = np.vstack([x, np.zeros((8192, 2))]).mean(1); fr = []
        for i in range(int((z - a) * 30) + 8): s = np.abs(np.fft.rfft(mo[off + i * 800:off + i * 800 + 4096] * np.hanning(4096))); fr.append([np.sqrt((s[(F >= p) & (F < max(q, p + 12))] ** 2).mean()) for p, q in zip(E, E[1:])])
        fr = np.array(fr); fr = np.nan_to_num(20 * np.log10(fr / fr.max() + 1e-6)) + np.linspace(0, 14, 24); fr = np.clip((fr + 46) / 46, 0, 1.); eq[k] = np.round(fr / np.percentile(fr, 99.5), 3).clip(0, 1).tolist()
    json.dump(eq, open(HERE + '/data/eq.json', 'w'), separators=(',', ':'))
    # 102 the white page: a piano that breathes
    o.n('piano', 102, ms('Bb2 F3 Bb3 D4'), 4, 58); o.line('piano', 102.1, 'F5:1 D5:.5 F5:.5 Bb5:2', 66, d=1.6); o.n('piano', 106, ms('C3 G3 C4 E4'), 4, 60); o.line('piano', 106, 'G5:.9 E5:.6 G5:.5 C6:2', 70, d=1.6); o.n('slow', 102, ms('F3 Bb3 D4'), 4, 40); o.n('slow', 106, ms('G3 C4 E4'), 3.8, 44); [o.n('kit', 102 + j, 76 if j % 2 == 0 else 77, .2, 48) for j in range(8)]; o.sfx(106.9, 'chime', .55)
    # 110 MANDY FILES: the sound of the film of the lamp, then the band goes on from the same bar
    lamp = load(HERE + '/../mandy-intro/MANDY-FILES-Opening-1-The-Lamp.mp4'); i1 = load([HERE + '/../../assets/band/' + f for f in sorted(os.listdir(HERE + '/../../assets/band')) if f.startswith('i1.') and f.endswith('.mp3')][0]); a = int(1.6 * SR); n = int(8.6 * SR); L = lamp[a:a + n].copy(); w = int(1.2 * SR); L[-w:] *= np.cos(np.linspace(0, np.pi / 2, w))[:, None]
    p0 = 1.6 + 8.6 - 1.2 - 2.25; j = int(p0 * SR); t1 = 145.2; B2 = i1[j:j + int((t1 - 110) * .5 * SR) - (n - w)].copy(); g = np.sqrt((lamp[int(7.5 * SR):int(9.5 * SR)] ** 2).mean() / (i1[int((7.5 - 2.25) * SR):int((9.5 - 2.25) * SR)] ** 2).mean()); B2 *= g; B2[:w] *= np.sin(np.linspace(0, np.pi / 2, w))[:, None]; q = int(1.1 * SR); B2[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None] ** 1.5
    J = np.zeros((n - w + len(B2), 2)); J[:n] += L; J[n - w:] += B2; o.ext.append((110, J, 1.12)); o.sfx(130, 'swoosh', .8); o.sfx(132, 'swoosh', .8); o.sfx(134, 'pulse', .8); o.voice(141.2, 'He burned everything he kept.'); o.sfx(141, 'swell', .9)
    # 145 the price: a note for each buy, going up; 152 a stop; 155.5 the fire; 160.6 one more
    o.n('slow', 145, ms('D3 A3 D4'), 3, 46); o.n('cello', 145, m('D2'), 3, 56); o.voice(145.7, 'And he kept buying after the launch.'); o.sfx(145.6, 'token', .8); o.n('celesta', 145.6, m('D5'), 1.6, 70); pad(148, ('Bb',), 52); o.n('bass', 148, m('Bb1'), 3.8, 66)
    for i, p in enumerate(ms('F5 G5 A5 Bb5 C6 D6 F6')): b = 148 + .42 * i; o.n('celesta', b, p, 1.4, 72 + 2 * i); o.n('pizz', b, p - 12, .4, 62); o.sfx(b, 'token', .7)
    o.n('timp', 152.05, m('A2'), 2, 74); o.n('slow', 152, ms('A2 E3 A3'), 3.4, 46); o.voice(152.2, 'The dev never sold. Not one cent.'); o.sfx(152.35, 'tick', 1.2); o.n('trem', 153.6, ms('A3 C#4 E4'), 2, 48); o.sfx(153.6, 'rise', .7)
    o.n('timp', 155.6, m('D2'), 4, 104); o.sfx(155.6, 'pulse', 1.6); o.n('brass', 155.6, ms('D2 A2 D3 F3'), 2.4, 74); crash(155.6, 74); o.n('slow', 155.6, ms('D3 A3 D4 F4'), 4.8, 58); o.n('cello', 155.6, m('D2'), 4.8, 66); o.n('choir', 155.8, ms('D4 F4 A4'), 4.4, 54); o.line('violin', 156.5, 'A5:1.5 F5:1 D5:1.4', 70)
    o.n('piano', 160.55, ms('Bb2 F3 D4'), 3, 60); o.line('piano', 160.6, 'D5:.5 F5:.5 A5:1.4', 74, d=1.6); o.sfx(160.7, 'token', .9); o.n('slow', 160.5, ms('F3 Bb3 D4'), 2.6, 48)
    # 163 the line goes down with it; 171 the bars go up, one drum more on each day
    o.n('timp', 163, m('G2'), 2, 66); o.n('slow', 163, ms('G2 D3 Bb3'), 4, 48); o.n('slow', 167, ms('A2 E3 C#4'), 3.9, 48); o.sfx(164.1, 'rev', .8)
    for i, p in enumerate(ms('G5 A5 Bb5 A5 G5 F5 D5 E5 D5 C5 Bb4 A4 G4 F4 E4 D4 C#4 A3')): o.n('marimba', 164.2 + .3 * i, p, .3, 66 - i); o.n('clar', 164.2 + .3 * i, p, .28, 54 - i)
    [o.n('kit', 163 + j, 76 if j % 2 == 0 else 77, .2, 50) for j in range(8)]; roll(169.6, 171, 20, 78); run(169.8, 'A3 C#4 E4 G4 A4 C#5 E5 G5', d=.14, v=50)
    crash(171.05, 72); o.n('timp', 171.05, m('D2'), 2, 92); kit(171, 181, 94, 0, 0, 0); kit(173, 181, 0, 66, 0, 0); kit(175, 181, 0, 0, 48, 0); kit(177, 181, 0, 0, 0, 44); bass(171, ('Dm', 'Bb'), 78); bass(179, ('C',), 78, step=2); pad(171, ('Dm', 'Bb'), 58); pad(179, ('C',), 62, step=2); arp(175, ('Bb',), 56); arp(179, ('C',), 58, step=2)
    for i, p in enumerate(ms('D5 E5 F5 G5 A5 Bb5 C6 D6 E6')): b = 171.6 + .62 * i; v = (18, 5, 5, 5, 36, 12, 24, 34, 12)[i]; o.n('glock', b, p, 1.2, 54 + v * .6); o.n('celesta', b, p, 1.2, 64 + v * .6); o.n('horn', b, p - 24, .6, 54 + v * .5); o.sfx(b, 'token', .45 + v / 60)
    o.line('str', 177.4, 'C5:.6 D5:.6 E5:.6 F5:.6 G5:1.1', 80); roll(179.4, 181, 24, 90)
    # 181 the white page: two words, two chords, and air
    o.n('timp', 181.05, m('F2'), 1, 96); [o.n(k, 181.05, ms(p), .9, v) for k, p, v in (('str', 'F3 A3 C4 F4', 84), ('brass', 'F2 C3 F3 A3', 74), ('piano', 'F2 C3 A3 F4', 84))]; crash(181.05, 60); o.n('timp', 182.05, m('C2'), 2, 100); [o.n(k, 182.05, ms(p), 2.4, v) for k, p, v in (('str', 'G3 C4 E4 G4', 86), ('brass', 'C2 G2 C3 E3', 76), ('piano', 'C2 G2 E3 C4 G4', 86))]; crash(182.05, 66); run(184.2, 'G3 C4 E4 G4 C5 E5 G5 C6', d=.2, v=52)
    # 186 the end, in F: the walk in major
    crash(186, 70); o.n('timp', 186, m('F2'), 2, 92); kit(186, 196, 92, 62, 44, 0); bass(186, ('F', 'Bb'), 76); bass(194, ('F',), 72, step=2); pad(186, ('F', 'Bb'), 60); arp(186, ('F', 'Bb'), 54); arp(194, ('F',), 50, step=2); TF = 'C5:1.5 A4:.5 F4:1 A4:1 D5:1.5 C5:.5 Bb4:1 G4:1 A4:1 G4:1 F4:4'
    o.line('str', 186, TF, 82, up=12); o.line('celesta', 186, TF, 74, up=12); o.line('horn', 186, 'F4:4 D4:4 C4:2 A3:4', 58); o.sfx(188, 'chime', .8); o.sfx(188, 'wallet', .8); o.n('str', 196, ms('A3 C4 F4'), 3.8, 56); o.n('cello', 196, m('F2'), 3.8, 60); o.n('bells', 196, m('F4'), 4, 56); run(196, 'F3 C4 F4 A4 C5 F5 A5 C6', d=.14, v=50); o.voice(196.3, 'See you soon. Switch me off at the top whenever you want quiet.', cut=.76)
    o.mix({**dict(celesta=(.060, -.2, .35), harp=(.044, .35, .4), glock=(.026, .3, .5), slow=(.048, 0, .7, 3800), str=(.058, -.1, .55, 6500), violin=(.046, -.15, .5, 6000), cello=(.046, .3, .5, 3000), pizz=(.058, -.3, .32), marimba=(.052, .32, .26), bass=(.070, 0, .06), timp=(.056, .1, .55), horn=(.044, .35, .7, 3600), brass=(.050, .2, .6, 4200), bells=(.034, -.3, .8), clar=(.048, .25, .4), trem=(.042, .1, .6, 5000), choir=(.040, 0, .8, 4500), piano=(.064, -.05, .38, 7500), kit=(.034, .12, .22)), 'kit.25': (.082, 0, .08)}, room=1.5, wet=.26, fade=1.6)


if __name__ == '__main__': tour()
