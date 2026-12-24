"""The pictures of the links of MANDY FILES: runs mandy_share_cards.js (Playwright) and writes assets/mfc/og-<id>.<hash>.jpg (1200 × 630).
  python3 scripts/mandy_share_cards.py [office 009 …]      (no id: all of them)
The name of the file comes from the texts and from the drawing: the build says when a case changed and its picture is the old one.
mandy_files.share() finds them and writes wallet-rainbow/files.json, which the deploy turns into the pages /files and /files/<id>."""
import glob
import json
import os
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import mandy_files as mf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/mfc'


def main(ids):
    items = []
    for s in mf.share_texts():
        i = s['id']
        if ids and i not in ids:
            continue
        pic = 'assets/noir/' + Path(glob.glob(str(ROOT / 'assets/noir/m4.*.webp'))[0]).name if i == 'office' else s['pic']
        x, fade = (560, 1) if i == 'office' else (215, 40) if s['film'] else (320, 34)
        items.append({'id': i, 'img': pic, 'x': x, 'f': fade,
                      'top': 'THE CASE ARCHIVE' if i == 'office' else f'MANDY FILES · CASE {i}', 'name': s['name'], 'line': s['line'], 'url': 'nexorapons.app/files' + ('' if i == 'office' else '/' + i)})
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'in.json').write_text(json.dumps(items))
        env = {**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True, check=True).stdout.strip()}
        subprocess.run(['node', str(ROOT / 'scripts/mandy_share_cards.js'), tmp + '/in.json', tmp], check=True, env=env)
        for s in items:
            b = BytesIO()
            Image.open(f"{tmp}/{s['id']}.png").convert('RGB').save(b, 'JPEG', quality=84, optimize=True, progressive=True)
            out = OUT / f"og-{s['id']}.{mf.card_key(s['id'], s['name'], s['line'])}.jpg"
            for old in glob.glob(str(OUT / f"og-{s['id']}.*.jpg")):
                if Path(old) != out:
                    Path(old).unlink()
            out.write_bytes(b.getvalue())
            print(out.name, len(b.getvalue()) // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1:])
