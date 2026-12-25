"""The openings → the page: assets/noir/o-*.mp4 (AV1 10 bits and H.264, lying down 1920×1080 and standing up 900×1800), the last picture in layers (room, her) and data/mandy_open.json.
NXV_WORK=… python3 site_pack.py film one 0 (one, two, four × 0, 1) · python3 site_pack.py data   (after site.js part/plate and site_sound.py)"""
import glob, hashlib, json, os, subprocess, sys
from PIL import Image
W = os.environ['NXV_WORK']; D = os.path.dirname(os.path.abspath(__file__)); R = os.path.realpath(f'{D}/../..'); N = ('one', 'two', 'four'); T = 'wt'
run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
def keep(src, name, ext):
    b = open(src, 'rb').read(); u = f'assets/noir/{name}.{hashlib.sha1(b).hexdigest()[:8]}.{ext}'; [os.remove(o) for o in glob.glob(f'{R}/assets/noir/{name}.????????.{ext}')]; open(f'{R}/{u}', 'wb').write(b); return u
if sys.argv[1] == 'film':
    n, v = sys.argv[2], int(sys.argv[3]); P = f'{W}/site-{n}{v}'; open(P + '/l.txt', 'w').write('\n'.join(f"file '{P}/{j}.mkv'" for j in range(4))); vf = ['-vf', 'scale=900:1800:flags=lanczos'] if v else []; col = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']; i = ['-f', 'concat', '-safe', 0, '-i', P + '/l.txt', '-an']
    run(*i, *vf, '-pix_fmt', 'yuv420p10le', '-c:v', 'libsvtav1', '-preset', 4, '-crf', {'one': 26, 'two': 25, 'four': 34}[n], '-g', 300, '-svtav1-params', 'tune=0:enable-variance-boost=1:variance-boost-strength=2:lp=2', *col, '-movflags', '+faststart', P + '/av1.mp4')
    run(*i, *vf, '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-level', '4.0', '-crf', {'one': 21, 'two': 22, 'four': 25}[n], '-aq-mode', 3, '-g', 90, '-threads', 2, '-maxrate', '6M', '-bufsize', '9M', *col, '-movflags', '+faststart', P + '/avc.mp4'); print(n, v, *(f'{os.path.getsize(f"{P}/{c}.mp4") // 1024} KB' for c in ('av1', 'avc')))
else:
    o, l = {}, {}; i = lambda n, v: json.load(open(f'{W}/site-{n}{v}/info.json'))
    for n in N:
        q = i(n, 0); t = (q['frames'] - .5) / q['fps'] - .30; B = 60 / 76; s = t - 7 * B + 5.02 if n == 'four' else t; c, m = ('match', 240) if n == 'two' else ('open', 222); f = min(m - 1, max(0, round(s * 30 - .5)))          # her picture in the last frame (stage.js: her)
        a = Image.open(f'{W}/clips/{c}/{f:04d}.webp').convert('RGBA'); a = a.resize((1460, 1100), Image.LANCZOS); a.save(f'{W}/her-{n}.webp', quality=84, method=6, alpha_quality=92); e = o[n] = {'s': round(q['frames'] / q['fps'], 3), 'her': keep(f'{W}/her-{n}.webp', f'o-{n}-her', 'webp')}
        for v in (0, 1):
            P = f'{W}/site-{n}{v}'; r = Image.open(P + '/room.png').convert('RGB'); r.resize((960, 540) if not v else (540, 1080), Image.LANCZOS).save(P + '/room.webp', quality=80, method=6); k = i(n, v)
            e[T[v]] = {'av1': keep(P + '/av1.mp4', f'o-{n}-{T[v]}-1', 'mp4'), 'avc': keep(P + '/avc.mp4', f'o-{n}-{T[v]}-4', 'mp4'), 'room': keep(P + '/room.webp', f'o-{n}-{T[v]}', 'webp'), 'box': [round(x, 2) for x in k['box']]}
            l[T[v]] = {'w': k['W'], 'h': k['H'], 'size': k['size'], 'asc': round(k['asc'], 4), 'sh': k['sh'], 'let': [[a, round(x, 2), round(y, 2)] for a, x, y in k['let']], 'safe': [130, 20, 1660, 1000] if not v else [50, 330, 980, 1330]}      # safe: what has to be on the screen whatever its shape
    was = json.load(open(f'{R}/data/mandy_open.json')); json.dump({'pre': .30, 'o': o, 'l': l, 's': {**was['s'], **json.load(open(f'{W}/site-sound.json'))}, 'x': was['x'], 'wait': was['wait']}, open(f'{R}/data/mandy_open.json', 'w'), separators=(',', ':')); print({n: {t: [os.path.getsize(f'{R}/{u}') // 1024 for u in (o[n][t]['av1'], o[n][t]['avc'], o[n][t]['room'])] for t in T} | {'her': os.path.getsize(f"{R}/{o[n]['her']}") // 1024} for n in N})
