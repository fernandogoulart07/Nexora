import glob, sys
from PIL import Image
L = sorted(glob.glob(f'work/prev/{sys.argv[1]}_*.jpg')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 4; w = 1960 // n; h = w * 9 // 16
o = Image.new('RGB', (w * n, h * ((len(L) + n - 1) // n)), (90, 90, 90))
for i, f in enumerate(L): o.paste(Image.open(f).resize((w - 4, h - 4), Image.LANCZOS), (i % n * w + 2, i // n * h + 2))
o.save(f'work/sheet_{sys.argv[1]}.jpg', quality=88)
