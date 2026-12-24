# python3 sheet.py FILM b,b,b COLS → prev/FILM.jpg
import sys
from PIL import Image
f,b,c=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]); w=1920//c; h=w*9//16; s=Image.new('RGB',(w*c,h*((len(b)+c-1)//c)))
for i,x in enumerate(b): s.paste(Image.open(f'prev/{f}_{x}.jpg').resize((w-4,h-4)),(i%c*w,i//c*h))
s.save(f'prev/{f}.jpg',quality=90)
