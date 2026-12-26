"""From the frames of the films to the files of the site.  python site_pack.py enc FILM  (frames of $NXO/v/FILM, 60 a second → AV1 and H.264, 30 a second, with the sound of $NXO/snd)  |  python site_pack.py pack  (assets/open/ and data/site_open.json)
python site_pack.py show FILM  (the film to watch, 60 a second → NEXORA-Opening-N-….mp4 here)
Two frames of 60 make one of 30: the shutter stays open as long as in a film camera, so what moves fast has the right blur."""
import sys, os, json, glob, hashlib, subprocess, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; D = os.environ['NXO']; E = f'{D}/enc'; FILMS = ('lamp', 'search', 'eyes', 'puddle'); os.makedirs(E, exist_ok=True)
run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
COL = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']
if sys.argv[1] == 'enc':
    n = sys.argv[2]; f = n[:-1] if n not in FILMS else n; i = ['-framerate', 60, '-i', f'{D}/v/{n}/%04d.png', '-i', f'{D}/snd/{f}.wav']; vf = 'tmix=frames=2:weights=1 1,fps=30:round=down,scale=out_color_matrix=bt709:out_range=tv'; au = ['-c:a', 'aac', '-b:a', '160k', '-ac', 2, '-shortest']
    crf = dict(zip(FILMS, (27, 27, 27, 27)))[f]
    run(*i, '-vf', vf + ',format=yuv420p10le', '-c:v', 'libsvtav1', '-preset', 4, '-crf', crf, '-g', 300, '-svtav1-params', 'tune=0:enable-variance-boost=1:variance-boost-strength=2:film-grain=6:film-grain-denoise=0:lp=3', *COL, *au, '-movflags', '+faststart', f'{E}/{n}.av1.mp4')
    run(*i, '-vf', vf + ',format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-level', '4.0', '-crf', 23, '-aq-mode', 3, '-g', 90, '-maxrate', '6M', '-bufsize', '9M', *COL, *au, '-movflags', '+faststart', f'{E}/{n}.avc.mp4')
    print(n, *(f'{c} {os.path.getsize(f"{E}/{n}.{c}.mp4") // 1024} KB' for c in ('av1', 'avc')))
elif sys.argv[1] == 'show':
    f = sys.argv[2]; t = dict(lamp='1-The-Lamp', search='2-The-Search', eyes='3-The-Eyes', puddle='4-The-Puddle')[f]; p = Path(__file__).with_name(f'NEXORA-Opening-{t}.mp4')
    run('-framerate', 60, '-i', f'{D}/v/{f}/%04d.png', '-i', f'{D}/snd/{f}.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', 18, '-maxrate', '14M', '-bufsize', '20M', *COL, '-c:a', 'aac', '-b:a', '224k', '-shortest', '-movflags', '+faststart', p); print(p.name, os.path.getsize(p) // 1024, 'KB')
else:
    N = json.load(open(Path(__file__).with_name('names.json'))); A = ROOT / 'assets/open'; A.mkdir(exist_ok=True); keep = set(); o = {}; FACE = dict(lamp=(.36, .64), search=(.6, .87), eyes=(.36, .64), puddle=(.4, .6)); TALL = dict(eyes=((.06, .89), (.10, .75)))                 # top and height of what is never cut; in THE EYES the name is written low and rises
    for f in FILMS:
        if not all(os.path.exists(f'{E}/{f}{v}.{c}.mp4') for v in ('', 'v') for c in ('av1', 'avc')): print('missing', f); continue
        o[f] = {'L': {}}
        for v, u in (('', 'w'), ('v', 't')):
            o[f][u] = {}; L = N[f + v]; r = L['em'] * (1080 / 1920 if u == 'w' else 1800 / 900); a, b = L['x'][0] + .1055 * r - .016, L['x'][5] + .391 * r + .010; a, b = min(a, FACE[f][0] if u == 'w' else .1), max(b, FACE[f][1] if u == 'w' else .9)
            o[f]['L'][u] = dict(L, s=[round(a, 4), (q := TALL.get(f, ((.05, .64), (.10, .62)))[u == 't'])[0], round(min(1, b) - a, 4), q[1]])          # s: what is never cut, the whole name and her face
            for c in ('av1', 'avc'): b = open(f'{E}/{f}{v}.{c}.mp4', 'rb').read(); p = A / f'{f}-{u}-{c}.{hashlib.sha1(b).hexdigest()[:8]}.mp4'; p.write_bytes(b); keep.add(p.name); o[f][u][c] = f'assets/open/{p.name}'
    for p in A.iterdir(): p.name in keep or p.unlink()
    (ROOT / 'data/site_open.json').write_text(json.dumps(dict(o=o), indent=1) + '\n'); print({k: sum(os.path.getsize(ROOT / o[k][u][c]) for u in 'wt' for c in ('av1', 'avc')) // 1024 for k in o})
