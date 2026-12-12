import sys,glob,os
from PIL import Image,ImageDraw
key=sys.argv[1];ts=sys.argv[2].split(',');out=sys.argv[3]
ims=[Image.open(f"prev/{key}_{t.replace('.','_')}.jpg").resize((640,360)) for t in ts]
cols=2;rows=(len(ims)+1)//2
W=Image.new('RGB',(cols*640+10,rows*370),(30,30,30))
for i,im in enumerate(ims):
    x,y=(i%cols)*650,(i//cols)*370;W.paste(im,(x,y));ImageDraw.Draw(W).text((x+8,y+6),ts[i],fill=(255,255,0))
W.save(out)
