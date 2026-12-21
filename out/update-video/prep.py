"""Recorta as telas (shots/*.png, 2x) nos painéis usados no vídeo → img/*.jpg. Caixas em px da tela 1600×1000."""
from PIL import Image
import os
D=os.path.dirname(os.path.abspath(__file__)); os.makedirs(D+'/img',exist_ok=True)
C={'home':('home',398,68,1412,690),'devmap':('devmap',168,58,1432,942),'queue':('queue',418,310,1178,690),'result':('result',418,200,1178,800),
   'tokens':('tokens',398,68,1412,690),'premium':('premium',520,320,1080,800),'intro':('intro',0,0,1600,1000),'full':('home',0,0,1600,1000)}
for n,(s,*b) in C.items():
    im=Image.open(f'{D}/shots/{s}.png').convert('RGB').crop([2*v for v in b]); im.thumbnail((2200,2200),Image.LANCZOS); im.save(f'{D}/img/{n}.jpg',quality=93); print(n,im.size)
im=Image.open(D+'/shots/radar.png').convert('RGB'); im=im.crop((0,124,im.width,1500)); im.save(D+'/img/radar.jpg',quality=93); print('radar',im.size)
im=Image.open(D+'/shots/rejected.png').convert('RGB'); im.save(D+'/img/rejected.jpg',quality=93); print('rejected',im.size)
