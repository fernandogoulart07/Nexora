"""The picture behind PRESS START (who comes by a link waits there for a touch: browsers give no sound before it): the film of the lamp at 1.25 s, just before the first letter.
python3 out/mandy-intro/wait.py → assets/noir/o-wait-w|t.<hash>.webp and `wait` in data/mandy_open.json. Run it again when the films are made again (site_pack.py keeps the old ones)."""
import glob, hashlib, json, os, subprocess, tempfile
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
F = f'{R}/data/mandy_open.json'
d = json.load(open(F)); out = {}
with tempfile.TemporaryDirectory() as T:
    for t, size in (('w', (1440, 810)), ('t', (720, 1440))):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f"{R}/{d['o']['one'][t]['avc']}", '-ss', '1.25', '-frames:v', '1', f'{T}/{t}.png'], check=True)
        Image.open(f'{T}/{t}.png').convert('RGB').resize(size, Image.LANCZOS).save(f'{T}/{t}.webp', quality=80, method=6)
        b = open(f'{T}/{t}.webp', 'rb').read(); u = f'assets/noir/o-wait-{t}.{hashlib.sha1(b).hexdigest()[:8]}.webp'
        for old in glob.glob(f'{R}/assets/noir/o-wait-{t}.*.webp'): os.remove(old)
        open(f'{R}/{u}', 'wb').write(b); out[t] = u; print(u, len(b) // 1024, 'KB')
d['wait'] = out
json.dump(d, open(F, 'w'), separators=(',', ':'))
