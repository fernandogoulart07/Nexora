"""The name as one line of light that is being drawn: the strokes of set.py, in the order a hand would write them."""
import math, numpy as np, cv2, functools
f32=np.float32; P=math.pi; arc=lambda cx,cy,rx,ry,a,b,n=28:[(cx+rx*math.cos(a+(b-a)*i/n),cy+ry*math.sin(a+(b-a)*i/n)) for i in range(n+1)]
ring=arc(.226,.54,.1385,.1365,P/2,P)+arc(.226,.159,.1385,.1365,P,2*P)+arc(.226,.54,.1385,.1365,0,P/2)
GL={'N':[[(.1055,.02),(.1055,.68),(.383,.02),(.383,.68)]],'E':[[(.383,.6765),(.1055,.6765),(.1055,.0235),(.383,.0235)],[(.1055,.3505),(.298,.3505)]],'X':[[(.075,.68),(.349,.02)],[(.349,.68),(.075,.02)]],'O':[ring],'R':[[(.1055,.02),(.1055,.6765),(.241,.6765)]+arc(.241,.5135,.1325,.163,P/2,-P/2)[1:]+[(.1055,.3505)],[(.262,.345),(.370,.02)]],'A':[[(.046,.02),(.195,.685),(.344,.02)],[(.082,.166),(.308,.166)]]}
ADV=dict(N=.488,E=.427,X=.423,O=.451,R=.436,A=.391); TRK=.20
def rounded(p,r,n=7):
    o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        a,b,c=map(np.array,(a,b,c)); u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); u,v=u/lu,v/lv; q=min(r,lu*.45,lv*.45); d=float(np.dot(u,v))
        if d<-.97: o.append(tuple(b)); continue
        s,e=b+u*q,b+v*q; o+=[tuple((1-k)**2*s+2*k*(1-k)*b+k*k*e) for k in np.linspace(0,1,n)]
    return np.array(o+[p[-1]])
class Name:
    """x, y: middle of the name and the line it stands on, px; em: its size, px"""
    def __init__(s,cx,y,em):
        s.em,s.y=em,y; w=(sum(ADV.values())+5*TRK)*em; x=cx-w/2; s.X=[]; s.S=[]                                     # strokes: letter, points, length
        for i,c in enumerate('NEXORA'):
            s.X.append(x)
            for q in GL[c]: p=rounded(q,.022); p=np.c_[x+p[:,0]*em,y-p[:,1]*em]; s.S.append((i,p,float(np.hypot(*np.diff(p,axis=0).T).sum())/em))
            x+=ADV[c]*em+TRK*em
        T=0; s.T=[]                                                                       # when each stroke is written: the pen goes along at one speed and lifts between two of them
        for k,(i,p,l) in enumerate(s.S): g=0 if not k else (.10 if s.S[k-1][0]==i else .20); T+=g; s.T.append((T,T+l)); T+=l
        s.T=[(a/T,b/T) for a,b in s.T]
    def head(s,u):                                                                        # where the pen is (u: 0 to 1), and whether it touches
        for (a,b),(i,p,l) in zip(s.T,s.S):
            if u<a: return p[0],0.
            if u<=b: return s.cut(p,(u-a)/(b-a))[-1],1.
        return s.S[-1][1][-1],0.
    @staticmethod
    def cut(p,k):
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=d[-1]*k; j=int(np.searchsorted(d,L)); return p if j>=len(p) else np.vstack([p[:max(1,j)],[np.interp(L,d,p[:,0]),np.interp(L,d,p[:,1])]])
    def draw(s,u,w,h,age=None):
        """what is written so far: the line (0..1, smooth), and how fresh every bit of it is (1 under the pen, 0 when it has cooled)"""
        m=np.zeros((h,w),f32); hot=np.zeros((h,w),f32); th=max(2,int(round(.030*s.em*16)))/16
        for (a,b),(i,p,l) in zip(s.T,s.S):
            if u<=a: continue
            q=s.cut(p,min(1,(u-a)/(b-a))); im=np.zeros((h,w),np.uint8); cv2.polylines(im,[(q*16).round().astype(np.int32)],False,255,max(1,round(th)),cv2.LINE_AA,4); m=np.maximum(m,im.astype(f32)/255)
            if u-b<.12:
                n=14; d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; L=max(1e-6,d[-1])
                for j in range(n):
                    e0,e1=L*(j/n),L*((j+1)/n); f=math.exp(-((u-a)-(b-a)*0-(min(u,b)-a)*((j+.5)/n))/.045)
                    if f<.03: continue
                    z=np.array([[np.interp(v,d,q[:,0]),np.interp(v,d,q[:,1])] for v in np.linspace(e0,e1,6)]); im[:]=0; cv2.polylines(im,[(z*16).round().astype(np.int32)],False,255,max(1,round(th)),cv2.LINE_AA,4); hot=np.maximum(hot,im.astype(f32)/255*f)
        return m,hot
