"""model.py [shut]: puts together what hero.py needs: colour of the skin without the studio's light, fine relief with real eyeballs, masks, lashes and brows -> model.npz, lash.npz"""
import numpy as np, cv2, sys, os, json
SH=len(sys.argv)>1; Q,TQ=4,8; RX0,RY0,RW,RH=300.,0.,352,372; f=np.float32; G=np.load('../m/geo.npz'); B=np.load('../m/bust.npz')['rgb'].astype(f)/255; rn=np.random.default_rng(4)
def grid(q): y,x=np.mgrid[0:RH*q,0:RW*q].astype(f); return RX0+(x+.5)/q-.5,RY0+(y+.5)/q-.5
def rm(a,mx,my,fl=cv2.INTER_CUBIC,bv=0): return cv2.remap(a.astype(f),mx.astype(f),my.astype(f),fl,borderMode=cv2.BORDER_CONSTANT,borderValue=bv)
FX,FY,FW=346.5,112.5,255.                                                                # where the fine picture of the face lies, geo px
X,Y=grid(TQ); fp=lambda im:rm(im,(X-FX+.5)*im.shape[1]/FW-.5,(Y-FY+.5)*im.shape[0]/FW-.5); bu=lambda:rm(B,(X+.5)*8/3-.5,(Y+.5)*8/3-.5)
rd=lambda p:cv2.imread(p)[...,::-1].astype(f)/255
face=rd('face2k.png'); eyes=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'eyes.json'))); toG=lambda p:np.asarray(p,float)*FW/2048-.5+[FX,FY]                       # eyes.json: the edges of the lids, by hand, px of face2k
E=[{k:toG(v) if k!='r' else v*FW/2048 for k,v in e.items()} for e in eyes]
if SH:
    s=rd('shut2k.png'); yy,xx=np.mgrid[0:2048,0:2048].astype(f); w=np.zeros((2048,2048),f)
    for e in eyes: a=np.array(e['up']+e['low']); c=(a.min(0)+a.max(0))/2; r=(a.max(0)-a.min(0))/2; w=np.maximum(w,np.clip((1.30-np.hypot((xx-c[0])/(r[0]*1.10+22),(yy-c[1]+16)/(r[1]+58)))/.34,0,1))
    w=(w*w*(3-2*w))[...,None]; lo=lambda a:cv2.GaussianBlur(a,(0,0),60); face=face*(1-w)+s*w
e_=np.minimum.reduce([X-FX,Y-FY,FX+FW-X,FY+FW-Y]); w=np.clip((e_-3)/16,0,1); w=(w*w*(3-2*w))[...,None]; tex=np.clip(bu()*(1-w)+fp(face)*w,0,1); al=rm(G['a'],X,Y,cv2.INTER_LINEAR)
hm=np.load('strands_hd.npz')['m'].astype(f); HM=np.clip((cv2.GaussianBlur(rm(hm,X,Y,cv2.INTER_LINEAR),(0,0),2.0*TQ)-.5)/.16+.5,0,1); sm=lambda k:k*k*(3-2*k)
blue=np.clip((tex[...,2]-np.maximum(tex[...,0],tex[...,1])*1.6)/.12,0,1); blue=cv2.GaussianBlur(cv2.morphologyEx(blue,cv2.MORPH_CLOSE,np.ones((9,9))),(0,0),3); neu=np.clip(1-(tex.max(2)-tex.min(2))/.16,0,1)*(Y>285); neu=cv2.GaussianBlur(cv2.morphologyEx(neu,cv2.MORPH_OPEN,np.ones((9,9))),(0,0),3)
skin=np.clip(1-HM-blue-neu,0,1)*(al>.6)*np.clip((tex[...,0]-tex[...,2]-.05)/.08,0,1); skin=cv2.GaussianBlur(cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((25,25))),(0,0),3)*(1-HM)


gaussian=lambda v:(lambda q:q/q.std())(np.convolve(np.r_[v[-3:],v,v[:3]],[.1,.25,.3,.25,.1],'same')[3:-3])
# the edges of the eyes, the ball behind them
def poly(e,X,q,g=0.): m=np.zeros(X.shape,np.uint8); a=np.vstack([e['up'],e['low'][::-1]]); cv2.fillPoly(m,[(((a-[RX0,RY0]+.5)*q-.5)*16).round().astype(np.int32)],255,cv2.LINE_AA,4); return cv2.GaussianBlur(m.astype(f)/255,(0,0),g) if g else m.astype(f)/255
ap=np.zeros(X.shape,f) if SH else np.maximum(*[poly(e,X,TQ,1.5) for e in E])
# the light of the studio comes off the skin: the large shades nearly all, the small ones some; the painted glints of the eyes go
lin=np.where(tex<=.04045,tex/12.92,((tex+.055)/1.055)**2.4).astype(f); lum=lin@np.array([.3,.59,.11],f); L=np.log(lum+.01); wk=skin*(1-ap)*np.clip((lum-.05)/.08,0,1)+1e-4
def mb(a,s): k=8; q=lambda v:cv2.GaussianBlur(cv2.resize(v,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA),(0,0),s*TQ/k); return cv2.resize(q(a*wk)/q(wk),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
l1,l2=mb(L,30),mb(L,9); ref=float((L*wk).sum()/wk.sum()); corr=np.exp(-(.80*(l1-ref)+.42*(l2-l1)))*skin+(1-skin); lin=lin*np.clip(corr,.6,2.4)[...,None]; lm=np.load('../m/f07/raw/open26.npy')*600/1024+[964,247]; lm=lm*.375; bm=np.zeros(X.shape,np.uint8)
for o in (145,165): cv2.fillPoly(bm,[((lm[o:o+20]-[RX0,RY0]+.5)*TQ).round().astype(np.int32)],255)
bm=cv2.GaussianBlur(cv2.dilate(bm,np.ones((21,21))).astype(f)/255,(0,0),6); dk=np.clip((.16-lum)/.11,0,1)*bm*(1-HM); lin=lin*(1-dk*.10)[...,None]+np.array([.30,.155,.095],f)*(dk*.10)[...,None]
gr=lin.mean(2,keepdims=True); sk=skin[...,None]; lin=lin*(1-.05*sk)+gr*.05*sk
if not SH:
    for e in E:
        cx,cy=e['c']; r=np.hypot(X-cx,Y-cy)/e['r']; m=(r<1.04)&(ap>.3); th=np.arctan2(Y-cy,X-cx); fib=np.interp((th+np.pi)*130.,np.arange(820),gaussian(np.random.default_rng(int(cx)).normal(size=820))); fib=np.clip(1+.27*fib*np.clip((r-.36)/.2,0,1),.35,2.2)*np.interp(r,(0,.42,.52,.80,.97,1.06),(1,.9,1.45,1.0,.40,.2)).astype(f)*np.clip(1+.45*(Y-cy)/e['r'],.5,1.5); w=((r<1.06)&(ap>.2)&(r>.40)).astype(f); w=cv2.GaussianBlur(w,(0,0),2)[...,None]*.72; lin=lin*(1-w)+w*np.array([.062,.030,.016],f)*fib[...,None]; hot=np.clip((lin.min(2)-.10)/.10,0,1)*(r<.92)*(ap>.3); hot=cv2.GaussianBlur(cv2.dilate(hot,np.ones((13,13))),(0,0),4)[...,None]; fill=np.where((r<.42)[...,None],np.array([.004,.003,.003],f),np.array([.105,.046,.022],f)*fib[...,None]); lin=lin*(1-hot)+fill*hot
        w=(ap*np.clip((r-1.02)/.1,0,1)*(r<3.2))[...,None]; lin=lin*(1-w)+w*(lin*.55+np.array([.42,.37,.35],f)*.45*np.clip(1.1-.9*np.clip((r-1)/1.8,0,1)**2,0,1)[...,None])      # the white of the eye, whiter; darker towards the corners
if not SH:
    dn=np.roll(lin,-int(2.4*TQ),0)
    for e in E: cx,cy=e['c']; r=np.hypot(X-cx,Y-cy)/e['r']; w=cv2.GaussianBlur(((1-poly(e,X,TQ))*(r<1.16)*(Y>cy+.5*e['r'])).astype(f),(0,0),1.6)[...,None]; w=np.clip(w*1.5,0,1)*(1-ap[...,None]); lin=lin*(1-w)+dn*w
hue=np.array([.0028,.0036,.34],f); s=np.clip(tex[...,2]/.62,.3,1.25)**.6; b3=blue[...,None]; lin=lin*(1-b3)+hue*s[...,None]*b3; lin=lin*(1-HM[...,None])+np.array([.0030,.0027,.0027],f)*HM[...,None]; bgm=np.clip(1-skin-blue-neu-HM-ap,0,1)*(Y>215)*cv2.GaussianBlur((al<.97).astype(f),(0,0),20); bgm=np.clip(bgm*3,0,1)[...,None]; lin=lin*(1-bgm)+.004*bgm; lum2=lin@np.array([.3,.59,.11],f)
out=np.clip(np.where(lin<=.0031308,lin*12.92,1.055*np.maximum(lin,1e-6)**(1/2.4)-.055),0,1)
po_=np.random.default_rng(8).normal(size=X.shape).astype(f); po_=cv2.GaussianBlur(po_,(0,0),1.3)-cv2.GaussianBlur(po_,(0,0),3.2); po_/=po_.std(); fine=(-.045*np.clip(po_-.7,0,3)+.018*po_)*skin*(1-ap)*(1-bm); lin=lin*(1+fine)[...,None]; out=np.clip(np.where(lin<=.0031308,lin*12.92,1.055*np.maximum(lin,1e-6)**(1/2.4)-.055),0,1)      # pores: small, dark, everywhere on the skin
det=np.clip((cv2.GaussianBlur(lum,(0,0),1.)-cv2.GaussianBlur(lum,(0,0),9))/(cv2.GaussianBlur(lum,(0,0),9)+.02)*1.4+.5,0,1); det=(det-.5+1.5*fine)*skin*(1-ap)*(1-bm)+.5
lm=np.load('../m/f07/raw/open26.npy')*600/1024+[964,247]; lm=lm*.375; lp=np.zeros(X.shape,np.uint8); cv2.fillPoly(lp,[(((lm[48:84]-[RX0,RY0]+.5)*TQ)).round().astype(np.int32)],255); red=np.clip((tex[...,0]-tex[...,1]*1.35)/.1,0,1); lips=cv2.GaussianBlur(cv2.morphologyEx(cv2.dilate(lp,np.ones((9,9))).astype(f)/255*red,cv2.MORPH_CLOSE,np.ones((31,31))),(0,0),5); det=(det-.5)*(1-.7*lips)+.5
g=lambda cx,cy,rx,ry:np.exp(-((X-cx)/rx)**2-((Y-cy)/ry)**2); oil=np.clip(g(469,205,9,20)+.8*g(469,150,34,14)+.5*g(469,258,14,9)+.35*g(436,196,14,9)+.35*g(504,196,14,9),0,1)*skin
wet=np.zeros(X.shape,f)
if not SH:
    for e in E:
        m=np.zeros(X.shape,np.uint8); cv2.polylines(m,[(((e['low']-[RX0,RY0]+.5)*TQ-.5+[0,1])*16).round().astype(np.int32)],False,255,7,cv2.LINE_AA,4); wet=np.maximum(wet,cv2.GaussianBlur(m.astype(f)/255,(0,0),2)); cc=e['cc']; wet=np.maximum(wet,np.exp(-((X-cc[0])**2+(Y-cc[1])**2)/2.2))


# the relief
x,y=grid(Q); from scipy.ndimage import distance_transform_edt as edt; i_=edt(cv2.erode((G['a']>.95).astype(np.uint8),np.ones((3,3),np.uint8))==0,return_distances=False,return_indices=True); gz=G['z'][i_[0],i_[1]]; Z=rm(cv2.GaussianBlur(gz,(0,0),.8),x,y,cv2.INTER_LINEAR)                       # beyond her edge the relief goes on as it was: nothing of the empty air gets into it; h=dict(np.load('hd.npz')); h['z']=cv2.GaussianBlur(h['z'],(0,0),3.2); n=h['z'].shape[0]; zh=rm(h['z']-h['zc'],(x-FX+.5)*n/FW-.5,(y-FY+.5)*n/FW-.5); rr_=np.hypot((x-469)/79,(y-203)/np.where(y<203,72,66)); wb=np.clip((1.16-rr_)/.12,0,1); Z=Z*(1-wb)+cv2.GaussianBlur(Z,(0,0),1.8*Q)*wb; w=np.clip((1.0-rr_)/.24,0,1); w=w*w*(3-2*w); hq=cv2.GaussianBlur(rm(hm,x,y,cv2.INTER_LINEAR),(0,0),1.5*Q); zf=rm(h['z'],(x-FX+.5)*n/FW-.5,(y-FY+.5)*n/FW-.5); d=np.median((Z-zf)[w>.9]); print('relief moves by',d); lo=cv2.GaussianBlur((Z-zf-d)*w,(0,0),14*Q)/(cv2.GaussianBlur(w,(0,0),14*Q)+1e-3); Z=Z*(1-w)+w*(zf+d+lo*.8); away=cv2.distanceTransform((cv2.resize(skin,(RW*Q,RH*Q),interpolation=cv2.INTER_AREA)<.5).astype(np.uint8),cv2.DIST_L2,5)/Q; Z=Z+hq*(2.8+9*np.clip((away-5)/12,0,1)*(y>60))
R=14.8; api=[poly(e,x,Q) for e in E]; info=[]
for e,a in zip(E,api):
    cx,cy=e['c']; rr=np.hypot(x-cx,y-cy); ed=np.vstack([e['up'],e['low']]); ze=np.array([Z[int((p[1]-RY0+.5)*Q),int((p[0]-RX0+.5)*Q)] for p in ed]); re=np.hypot(ed[:,0]-cx,ed[:,1]-cy); d=np.sqrt(np.maximum(R*R-np.minimum(re,R*.97)**2,0)); zc=float(np.median(ze+d))+1.3; near=rr<R*.985
    ball=np.where(near,zc-np.sqrt(np.maximum(R*R-rr**2,0)),1e4); k=rr/e['r']; cor=1.55*np.clip(1-k*k,0,1)**.9; ball=ball-cor; hull=np.where(near,zc-np.sqrt(np.maximum(R*R-rr**2,0)),1e4)
    dist=cv2.distanceTransform((a<.5).astype(np.uint8),cv2.DIST_L2,5)/Q
    lid=np.minimum(Z,hull-1.15-1.2*np.exp(-((dist-1.6)/2.2)**2)*0)                              # the lids lie on the ball, 1 mm thick
    if SH: up=cv2.GaussianBlur(np.minimum(Z,hull-1.7),(0,0),.7*Q); Z=np.where(near,up,Z)
    else: Z=np.where(a>.5,np.minimum(ball,cv2.GaussianBlur(Z,(0,0),Q)+2.0),np.where(near,lid,Z)); info.append((cx,cy,zc))
sl=np.hypot(np.gradient(Z,axis=0),np.gradient(Z,axis=1))*Q; k=cv2.GaussianBlur(cv2.dilate(np.clip((sl-3.5)/3,0,1).astype(f),np.ones((9,9))),(0,0),Q)*(y>225); Z=(Z*(1-k)+cv2.GaussianBlur(Z,(0,0),1.3*Q)*k).astype(f)                    # under the jaw the relief falls away: no torn faces there
m=(rm(G['a'],x,y,cv2.INTER_LINEAR)>.5); z0=float(np.median(G['z'][130:200,410:470])); u8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
np.savez('model_shut.npz' if SH else 'model.npz',z=Z.astype(f),tex=u8(out),mk=np.dstack([cv2.resize(u8(v),(RW*Q,RH*Q),interpolation=cv2.INTER_AREA) if i not in (3,) else cv2.resize(u8(v),(RW*Q,RH*Q),interpolation=cv2.INTER_AREA) for i,v in enumerate((blue,lips,ap,det,oil,wet,np.maximum(HM,bgm[...,0]),blue*0,blue*0))]),skin=cv2.resize(skin*(1-ap),(RW*Q,RH*Q),interpolation=cv2.INTER_AREA),q=Q,x0=RX0,y0=RY0,m=m,z0=z0)


# lashes: in little bunches, down and forward first, then up; brows along the way hers grow
zat=lambda px,py:Z[np.clip(((py-RY0+.5)*Q).astype(int),0,RH*Q-1),np.clip(((px-RX0+.5)*Q).astype(int),0,RW*Q-1)]
def along(c,s): d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; s=s*d[-1]; return np.stack([np.interp(s,d,c[:,0]),np.interp(s,d,c[:,1])],-1)
U,LO=[],[]; ru,rl=[],[]; t=np.linspace(0,1,14)
for side,e in zip((-1,1),E):                                                             # out: -1 for the eye on the left of the picture
    up,low=e['up'],e['low']; up=up if side>0 else up[::-1]; low=low if side>0 else low[::-1]                                # from the nose outwards
    if SH: up=e['shut'] if side>0 else e['shut'][::-1]
    nb=46
    for j in range(nb):
        s0=.10+.90*(j+rn.random()*.7)/nb; tip=rn.normal(size=2)*.5; Lb=(4.6+5.4*np.sin(np.clip(s0*.88+.06,0,1)*np.pi)**.8*(.55+.55*s0))*(.86+.28*rn.random())
        for i in range(3+(rn.random()<.6)):
            s=np.clip(s0+rn.normal()*.010,0,1); p=along(up,np.array([s]))[0]; q=(s-.45); L=Lb*(.8+.3*rn.random()); fan=side*(.62*q+.10)*1.15; dx=fan*L*t+tip[0]*t**2; dy=(-(.95*t**1.7)+.20*t*(1-t))*L*.95+tip[1]*t**2 if not SH else (.62*t-.38*t**2.4)*L; dz=-(1.15*t-.42*t**2)*L*.72
            zz=float(zat(np.array([p[0]]),np.array([p[1]-.9 if not SH else p[1]]))[0])-.15; U.append(np.c_[p[0]+dx+rn.normal()*.12,p[1]-.25+dy+rn.normal()*.12,zz+dz]); ru.append(.000040*(.8+.4*rn.random()))
    if not SH:
        for j in range(44):
            s=.12+.86*(j+rn.random())/44; p=along(low,np.array([s]))[0]; q=s-.45; L=(2.0+1.9*rn.random())*(.8+.4*s); zz=float(zat(np.array([p[0]]),np.array([p[1]+1.1]))[0])-.1; LO.append(np.c_[p[0]+side*(.75*q+.1)*L*t+rn.normal()*.4*t**2,p[1]+.55+(.80*t-.15*t**2)*L,zz-(.9*t-.35*t**2)*L*.7]); rl.append(.000023*(.8+.4*rn.random()))
BR,rb=[],[]
for side,(a,b) in ((-1,(145,155)),(1,(175,165))):
    o=145 if side<0 else 165; ring=lm[o:o+20]; top=ring[:11] if side<0 else ring[:11][::-1]; bt=np.vstack([ring[10:],ring[:1]]) if side<0 else np.vstack([ring[10:],ring[:1]])[::-1]
    if side<0: top,bt=top[::-1],bt                                                                                        # both from the nose outwards
    else: top,bt=top[::-1],bt
    if np.hypot(*(bt[0]-top[0]))>np.hypot(*(bt[-1]-top[0])): bt=bt[::-1]
    for i in range(760):
        s,v=rn.random()**.9,rn.random(); p=along(top,np.array([s]))[0]*(1-v)+along(bt,np.array([s]))[0]*v; w=.10+.80*min(1,(1-s)*3.5); p=p*w+(along(top,np.array([s]))[0]+along(bt,np.array([s]))[0])/2*(1-w)
        an=np.interp(s,(0,.16,.5,1),(1.35,.85,.38,-.30))+rn.normal()*.13+(.5-v)*-.35; L=(3.6+2.6*rn.random())*np.interp(s,(0,.2,.8,1),(.8,1.1,1.,.7)); dx=side*np.cos(an)*L*t; dy=-np.sin(an)*L*t+(.22*L*t**2); zz=zat(p[0]+dx,p[1]+dy); zz=np.minimum(zz,np.linspace(zz[0],zz[0]-.3,len(t)))-.12-.55*t*(1-t)*2; BR.append(np.c_[p[0]+dx,p[1]+dy,zz]); rb.append(.000026*(.6+.8*rn.random()))
np.savez('lash_shut.npz' if SH else 'lash.npz',up=np.array(U,f),up_r=np.array(ru,f),low=np.array(LO or [U[0]],f),low_r=np.array(rl or [1e-7],f),brow=np.array(BR,f),brow_r=np.array(rb,f)); print('model',Z.shape,m.mean(),info,len(U),len(LO),len(BR))
cv2.imwrite('model.jpg',u8(np.hstack([cv2.resize(out,(RW*3,RH*3),interpolation=cv2.INTER_AREA)[...,::-1],np.dstack([cv2.resize(v,(RW*3,RH*3),interpolation=cv2.INTER_AREA) for v in (blue+wet,lips+oil*.5,skin*.4+ap)])])))
