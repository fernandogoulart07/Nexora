"""Her bob, strand by strand, following the photograph: every strand keeps its share of the width of the head from the parting to the cut; the fringe stops at the forehead.  → strands.npz (geo px)"""
import numpy as np, cv2, os
from scipy.ndimage import gaussian_filter1d, label, map_coordinates
G=np.load('geo.npz'); Z,al,col=G['z'],G['a'],G['col']; H,W=Z.shape; rng=np.random.default_rng(7)
lum=col.max(2); ch=col.max(2)-col.min(2); m=(al>.5)&(lum<.30)&(ch<.12); m[290:]=0; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); L,k=label(m); m=L==np.bincount(L[L>0]).argmax(); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool); L,k=label(m); m=L==np.bincount(L[L>0]).argmax()
rows=np.flatnonzero(m.any(1)); y0,y1=rows[0],rows[-1]; print('hair rows',y0,y1); xl=np.array([np.flatnonzero(m[y])[0] for y in range(y0,y1+1)],float); xr=np.array([np.flatnonzero(m[y])[-1] for y in range(y0,y1+1)],float)
top=int((m[y0:y0+14]*np.arange(W)).sum()/m[y0:y0+14].sum()); cx0=float(top); print('parting',cx0)
cx=np.linspace(cx0,(xl+xr)[-60:].mean()/2,len(xl)); wl=gaussian_filter1d(cx-xl,3); wr=gaussian_filter1d(xr-cx,3); 
j=len(wl)-26; q=np.arange(len(wl)-j)/26; wl[j:]=wl[j]*(1-.045*q**2); wr[j:]=wr[j]*(1-.045*q**2)                      # the cut turns in under the jaw a little
bot=np.array([(np.flatnonzero(m[:,x])[-1] if m[:,x].any() else 0) for x in range(W)],float); bot=gaussian_filter1d(np.where(bot<y1-30,y1-1,bot),4)
e=np.array([.30,.62,.82,.93]); wl=np.r_[wl[0]*e,wl]; wr=np.r_[wr[0]*e,wr]; cx=np.r_[[cx[0]]*4,cx]; y0-=1; Y0=y0-3
Y=np.r_[np.linspace(y0-.6,y0+.8,4),np.arange(y0+1,y1+1)].astype(float); fl=lambda y,s:np.where(s<0,np.interp(y,Y,wl),np.interp(y,Y,wr)); fc=lambda y:np.interp(y,Y,cx)
ext=cv2.inpaint((np.clip((Z+120)/400,0,1)*255).astype(np.uint8),(~m).astype(np.uint8),9,cv2.INPAINT_TELEA); sm=np.where(m,Z,np.nan)
# the surface of the hair, continued a little under the face so that a strand never jumps
a=np.where(m,Z,0).astype(np.float32); w=m.astype(np.float32); zf=np.zeros_like(a); done=np.zeros_like(w)
for s in (2,5,12,30): b=cv2.GaussianBlur(a,(0,0),s)/(cv2.GaussianBlur(w,(0,0),s)+1e-6); g=cv2.GaussianBlur(w,(0,0),s)>.02; f=g&(done==0); zf[f]=b[f]; done[f]=1
zf=np.where(m,Z,zf); mf=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.)
def at(A,x,y): return map_coordinates(A,[y,x],order=1,mode='nearest')
NP=30; out=[]; rad=[]; rnd=[]
def strand(u,lift,seed,back=0.,rb=.0,yb=None,wig=1.,fly=0.,lock=0.):
    s=np.sign(u) or 1; t=np.linspace(0,1,NP); yt=y0-.4+1.2*rng.random(); xe=fc(y1)+u*fl(np.array([y1]),np.array([s]))[0]; ye=(bot[int(np.clip(xe,0,W-1))] if back==0 else y1-3)+1.6*rng.normal()-(9*rng.random()**2 if rng.random()<.2 else 0); y=yt+(ye-yt)*t**1.55; x=fc(y)+u*fl(y,np.full(NP,s))
    x=x+wig*(.9*np.sin(t*5+seed*40)+.5*np.sin(t*11+seed*90))*t+fly*(rng.normal()*14*t**2); i=np.arange(NP)
    if back==0:
        tf=np.linspace(0,1,160); yf=yt+(ye-yt)*tf; xf=np.interp(yf,y,x); q=at(mf,np.clip(xf,0,W-1),yf); bad=np.flatnonzero((q<.30)&(tf>.10))
        if len(bad):
            e=bad[0]
            if yf[e]<y0+40: return
            ye2=yf[e-1]+rng.normal()*2.0+.5; y=yt+(ye2-yt)*t**1.35; x=fc(y)+(u+lock*t**2)*fl(y,np.full(NP,s))+wig*(.8*np.sin(t*5+seed*40))*t
        z=at(zf,np.clip(x,0,W-1),y)-lift*np.minimum(1,t*5)-1.5*fly*np.abs(rng.normal())*6*t**2
    else: z=at(zf,np.clip(fc(y)+np.sign(u)*.93*fl(y,np.full(NP,s)),0,W-1),y)+back
    out.append(np.c_[x,y,z]); rad.append(rb); rnd.append(seed)
NL=34; lh=rng.random((2,NL+1)); lc=(rng.random((2,NL+1))-.5)*.5
for i in range(52000):                                                             # hair hangs in locks: each stands out a little more or less than the next, and draws together towards its end
    s=np.sign(rng.random()-.5) or 1; u=rng.random()**.86; q=u*NL; j=int(q); w=q-j-.5; h=lh[int(s>0),j]; strand(s*min(.995,(j+.5+w)/NL),2.9*rng.random()**1.4*(.55+.9*h)+2.2*h*(1-4*w*w)-.4,rng.random(),rb=1,lock=(-w*.55+lc[int(s>0),j]*.35)/NL*s)
D=190.                                                                              # how deep the head is, px (15.5 cm)
for i in range(26000): th=np.pi/2*rng.random()**1.25; s=np.sign(rng.random()-.5); strand(s*(np.cos(th)*1.0+.004*rng.normal()+.006),0,rng.random(),back=D*np.sin(th)*(.9+.1*rng.random()),rb=1)
for i in range(750): strand(np.sign(rng.random()-.5)*(.55+.47*rng.random()),3+5*rng.random(),rng.random(),rb=.7,wig=3,fly=.8,back=0 if rng.random()<.5 else 60*rng.random())
P=np.array(out,np.float32); P[...,1]-=4.5*np.clip(1-((P[...,0]-cx0)/62)**2,0,1)*np.exp(-np.maximum(0,P[...,1]-y0)/9)                  # the crown is round
print(P.shape); np.savez('strands.npz',p=P,r=np.array(rad,np.float32),s=np.array(rnd,np.float32),m=m)
v=(col[:420,150:730]*255*.5).astype(np.uint8)[...,::-1].copy(); v=cv2.resize(v,None,fx=2,fy=2)
for q in P[::60]: cv2.polylines(v,[((q[:,:2]-[150,0])*2*8).astype(np.int32)],False,(200,220,255),1,cv2.LINE_AA,3)
cv2.imwrite('strands.jpg',v)
