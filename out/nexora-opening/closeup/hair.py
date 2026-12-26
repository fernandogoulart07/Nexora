"""Her bob for the close-up, hair by hair: locks inside locks that draw together towards their ends, a fringe that opens where hers opens, loose hairs across it and round the head -> strands_hd.npz (geo px)"""
import numpy as np, cv2, sys
from scipy.ndimage import gaussian_filter1d, label, map_coordinates
G=np.load('../m/geo.npz'); Z,al,col=G['z'],G['a'],G['col']; H,W=Z.shape; rng=np.random.default_rng(11); NF=int(sys.argv[1]) if len(sys.argv)>1 else 70000
lum=col.max(2); ch=col.max(2)-col.min(2); m=(al>.5)&(lum<.30)&(ch<.12); m[290:]=0; big=lambda m:(lambda L:L==np.bincount(L[L>0]).argmax())(label(m)[0]); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=big(m); m=big(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool)); m[143:170,398:549]=False; m0=m.copy()
# the gaps of the fringe: middle, half width at the bottom, where they begin and end
FB=144.; GAPS=[(447.,.0,6.4,97.,143.),(484.,-.04,7.2,96.,143.),(526.,.05,2.6,118.,144.),(419.,-.03,1.6,124.,144.)]
f=m.copy(); r=f[60:142,398:548]; f[60:142,398:548]=True; m=f                              # the forehead under the fringe is covered; the gaps are opened by pushing the hair aside
rows=np.flatnonzero(m.any(1)); y0,y1=rows[0],rows[-1]; xl=np.array([np.flatnonzero(m[y])[0] for y in range(y0,y1+1)],float); xr=np.array([np.flatnonzero(m[y])[-1] for y in range(y0,y1+1)],float)
cx0=float(int((m[y0:y0+14]*np.arange(W)).sum()/m[y0:y0+14].sum())); cx=np.linspace(cx0,(xl+xr)[-60:].mean()/2,len(xl)); wl=gaussian_filter1d(cx-xl,3); wr=gaussian_filter1d(xr-cx,3); j=len(wl)-26; q=np.arange(len(wl)-j)/26; wl[j:]=wl[j]*(1-.05*q**2); wr[j:]=wr[j]*(1-.05*q**2)
bot=np.array([(np.flatnonzero(m[:,x])[-1] if m[:,x].any() else 0) for x in range(W)],float); bot=gaussian_filter1d(np.where(bot<y1-30,y1-1,bot),4); e=np.array([.30,.62,.82,.93]); wl=np.r_[wl[0]*e,wl]; wr=np.r_[wr[0]*e,wr]; cx=np.r_[[cx[0]]*4,cx]; y0-=1
Y=np.r_[np.linspace(y0-.6,y0+.8,4),np.arange(y0+1,y1+1)].astype(float); fl=lambda y,s:np.where(s<0,np.interp(y,Y,wl),np.interp(y,Y,wr)); fc=lambda y:np.interp(y,Y,cx)
from scipy.ndimage import distance_transform_edt as edt; i_=edt(cv2.erode((al>.95).astype(np.uint8),np.ones((3,3),np.uint8))==0,return_distances=False,return_indices=True); Z=Z[i_[0],i_[1]]; a=np.where(m0,Z,0).astype(np.float32); w=m0.astype(np.float32); zf=np.zeros_like(a); done=np.zeros_like(w)
for s in (2,5,12,30): b=cv2.GaussianBlur(a,(0,0),s)/(cv2.GaussianBlur(w,(0,0),s)+1e-6); g=cv2.GaussianBlur(w,(0,0),s)>.02; q=g&(done==0); zf[q]=b[q]; done[q]=1
zf=np.where(m0,Z,zf); fz=cv2.GaussianBlur(np.minimum(zf,cv2.GaussianBlur(Z,(0,0),3)),(0,0),2.5); fr=cv2.GaussianBlur(np.pad(np.ones((60,130),np.float32),((85,H-145),(408,W-538))),(0,0),7); zf=(zf*(1-fr)+(fz-1.2)*fr).astype(np.float32); mo=m.copy()
for y in range(H): q=np.flatnonzero(m[y]); mo[y,:q[0] if len(q) else W]=True; mo[y,(q[-1] if len(q) else 0):]=True                # only the face stops a hair, never the air beside her
mo[y1-4:]=True; mf=cv2.GaussianBlur(mo.astype(np.float32),(0,0),1.)
at=lambda A,x,y:map_coordinates(A,[y,x],order=1,mode='nearest'); NP=36; out,rad,rnd=[],[],[]
def part(x,y,k):                                                                         # the fringe opens
    for c,sl,h,ya,yb in GAPS:
        o=np.clip((y-ya)/(yb-ya),0,1.15)**.8*h*k; d=x-(c+sl*(y-yb)); R=22.; g=1. if d[-1]>=0 else -1.; q=np.maximum(0,g*d); x=np.where(np.abs(d)<R,c+sl*(y-yb)+g*(o+q*(1-o/R)),x)*np.minimum(1,o*.55)+x*(1-np.minimum(1,o*.55))
    return x
t=np.linspace(0,1,NP); tf=np.linspace(0,1,200)
def strand(u,lift,seed,back=0.,rb=1.,wig=1.,fly=0.,lock=0.,k=1.,cut=0.,edge=0.):
    s=np.sign(u) or 1; yt=y0-.4+1.4*rng.random(); xe=fc(y1)+u*fl(np.array([y1]),np.array([s]))[0]; ye=(bot[int(np.clip(xe,0,W-1))] if back==0 else y1-3)+1.8*rng.normal()-(13*rng.random()**2 if rng.random()<.25 else 0); y=yt+(ye-yt)*t**1.55; X=lambda y,t:fc(y)+(u+lock*t**2)*fl(y,np.full(len(y),s))+wig*(.8*np.sin(t*5+seed*40)+.45*np.sin(t*11+seed*90))*t
    x=X(y,t); fx=fly*rng.normal()*15
    if back==0:
        yf=yt+(ye-yt)*tf; xf=np.interp(yf,y,x); q=at(mf,np.clip(xf,0,W-1),yf); bad=np.flatnonzero((q<.30)&(tf>.10))
        if len(bad):
            e=bad[0]
            if yf[e]<y0+40: return
            inn=398<xf[e]<548 and yf[e]<150; ye2=(FB if inn else yf[e-1])+rng.normal()*(1.2 if inn else 2.)+cut*1.5+(1.5 if inn else 0)-(14*rng.random()**1.5 if rng.random()<.42 else 0)-(4.5*abs(edge)**2 if inn else 0)+(3.5*rng.random() if inn and rng.random()<.06 else 0); y=yt+(ye2-yt)*t**1.35; x=X(y,t)
        x=part(x+fx*t**2,y,k)
        if ((at(mf,np.clip(x,0,W-1),y)<.35)&(y>151)&(t>.2)).any(): return                      # a loose hair across the cheek reads as a scratch
        z=at(zf,np.clip(x,0,W-1),y)-lift*np.minimum(1,t*5)-1.5*fly*np.abs(rng.normal())*6*t**2-4.6*np.sin(np.pi*np.clip((y-62)/96,0,1))**1.5
    else: x=x+fx*t**2; z=at(zf,np.clip(fc(y)+np.sign(u)*.93*fl(y,np.full(NP,s)),0,W-1),y)+back
    out.append(np.c_[x,y,z]); rad.append(rb); rnd.append(seed)
def split(n): v=np.cumsum(.35+rng.random(n+1)**1.5); return (v-v[0])/(v[-1]-v[0])             # locks of every width
A,B=[split(30) for _ in (0,1)],[split(150) for _ in (0,1)]; ha,hb=rng.random((2,31)),rng.random((2,151)); la=(rng.random((2,31))-.5); lb=(rng.random((2,151))-.5); cb=rng.normal(size=(2,151))*1.7
for i in range(NF):
    s=np.sign(rng.random()-.5) or 1; k=int(s>0); u=rng.random()**.86; i1=min(29,np.searchsorted(A[k],u)-1); i2=min(149,np.searchsorted(B[k],u)-1); i1,i2=max(0,i1),max(0,i2); wa,wb=A[k][i1+1]-A[k][i1],B[k][i2+1]-B[k][i2]; a_=(u-A[k][i1])/wa-.5; b_=(u-B[k][i2])/wb-.5
    strand(s*min(.995,u),2.2*rng.random()**1.4+1.9*ha[k,i1]*(1-4*a_*a_)+1.5*hb[k,i2]*(1-4*b_*b_)-.3,rng.random(),rb=.75+.5*rng.random(),wig=.6+.7*hb[k,i2],lock=s*(-a_*wa*.42-b_*wb*.95+la[k,i1]*.010+lb[k,i2]*.006),k=.85+.3*rng.random() if rng.random()>.035 else .15*rng.random(),cut=cb[k,i2],edge=2*b_)
D=190.
for i in range(26000): th=np.pi/2*rng.random()**1.25; s=np.sign(rng.random()-.5); strand(s*(np.cos(th)*1.0+.004*rng.normal()+.006),0,rng.random(),back=D*np.sin(th)*(.9+.1*rng.random()))
for i in range(1500): strand(np.sign(rng.random()-.5)*(.05+.97*rng.random()),2.5+4.5*rng.random(),rng.random(),rb=.6,wig=2.6,fly=.7*rng.random(),back=0 if rng.random()<.7 else 60*rng.random(),k=rng.random())
P=np.array(out,np.float32); P[...,1]-=4.5*np.clip(1-((P[...,0]-cx0)/62)**2,0,1)*np.exp(-np.maximum(0,P[...,1]-y0)/9); print(P.shape); np.savez('strands_hd.npz',p=P,r=np.array(rad,np.float32),s=np.array(rnd,np.float32),m=m0)
v=np.zeros((430*4,480*4,3),np.uint8); f2=cv2.imread('f2.png'); w_=1020; v[int(112.5*4):int(112.5*4)+w_,int((346.5-230)*4):int((346.5-230)*4)+w_]=cv2.resize(f2,(w_,w_))//2; o=np.argsort(-P[:,-1,2])
for q in P[o][::4]: g=int(90+120*rng.random()); cv2.polylines(v,[((q[:,:2]-[230,0])*4*8).astype(np.int32)],False,(g,g,g),1,cv2.LINE_AA,3)
cv2.imwrite('hair.jpg',v[:1100,250:1650])
