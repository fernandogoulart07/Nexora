"""The pictures of the cases of MANDY FILES: runs mandy_case_art.js (Playwright) and writes assets/mfc/<id>.<hash>.webp (1280 × 720, the
bill of the office and the top of the case) and assets/mfc/<id>-s.<hash>.webp (480 × 270, the strip of the home page).
  python3 scripts/mandy_case_art.py [001 009 …]       (no id: all of them). The build only looks for the files (mandy_files.art)."""
import glob
import hashlib
import os
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/mfc'


def main(ids):
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True, check=True).stdout.strip()}
        subprocess.run(['node', str(ROOT / 'scripts/mandy_case_art.js'), tmp, *ids], check=True, env=env)
        for f in sorted(glob.glob(tmp + '/*.png')):
            im = Image.open(f).convert('RGB')
            for name, img, q in ((Path(f).stem, im, 74), (Path(f).stem + '-s', im.resize((480, 270), Image.LANCZOS), 76)):
                b = BytesIO()
                img.save(b, 'WEBP', quality=q, method=6)
                out = OUT / f'{name}.{hashlib.sha1(b.getvalue()).hexdigest()[:8]}.webp'
                for old in glob.glob(str(OUT / f'{name}.*.webp')):
                    if Path(old) != out:
                        Path(old).unlink()
                out.write_bytes(b.getvalue())
                print(out.name, len(b.getvalue()) // 1024, 'KB')


main(sys.argv[1:])
