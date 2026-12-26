"""Her photograph turned into a relief: the normals read by Metric3D, integrated into a surface (weak pull to the metric depth), the edges of the figure rolled back as a body does. px = 1/1.5 of a pixel of the site picture"""
import numpy as np, cv2, sys
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import cg
import pyamg,time
K=1.5
B=np.load('bust.npz'); W,H=930,round(B['rgb'].shape[0]*.375); rgb=B['rgb'].astype(np.float32)/255; al=cv2.resize(B['a'].astype(np.float32)/255,(W,H),interpolation=cv2.INTER_AREA); col=cv2.resize(rgb,(W,H),interpolation=cv2.INTER_AREA)
rd=lambda f:np.load(f)
F=rd('n_full.npz'); n=cv2.resize(F['predicted_normal'][0].transpose(1,2,0),(W,H),interpolation=cv2.INTER_CUBIC); d=cv2.resize(F['predicted_depth'][0],(W,H),interpolation=cv2.INTER_LINEAR)
def put(f,box,fe):
    global n
    q=rd(f)['predicted_normal'][0].transpose(1,2,0); x0,y0,x1,y1=[round(v*K/4) for v in box]; q=cv2.resize(q,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC); h,w=q.shape[:2]; yy,xx=np.mgrid[0:h,0:w]
    m=np.minimum.reduce([(xx+1)/fe,(w-xx)/fe,(h-yy)/fe,np.ones_like(xx,float)]).clip(0,1)[...,None]; m=m*m*(3-2*m); n[y0:y1,x0:x1]=n[y0:y1,x0:x1]*(1-m)+q*m
import os
for f_,b_,e_ in (('top',(250,0,2230,1980),90),('head',(500,0,1980,1320),70)):
    f_=f'n_{f_}.npz'; os.path.exists(f_) and put(f_,b_,e_)
n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9; nz=np.minimum(n[...,2],-.12); gx,gy=-n[...,0]/nz,-n[...,1]/nz                                     # dz/dx, dz/dy (z grows away from the lens)
M=al>.5; idx=np.full((H,W),-1); idx[M]=np.arange(M.sum()); N=M.sum(); print('points',N)
hx=M[:,:-1]&M[:,1:]; hy=M[:-1]&M[1:]; ax,bx=idx[:,:-1][hx],idx[:,1:][hx]; ay,by=idx[:-1][hy],idx[1:][hy]; Gx=((gx[:,:-1]+gx[:,1:])/2)[hx]; Gy=((gy[:-1]+gy[1:])/2)[hy]
a=np.r_[ax,ay]; b=np.r_[bx,by]; g=np.clip(np.r_[Gx,Gy],-6,6); E=len(a); D=coo_matrix((np.r_[-np.ones(E),np.ones(E)],(np.r_[np.arange(E)]*1 if 0 else np.r_[np.arange(E),np.arange(E)],np.r_[a,b])),(E,N)).tocsr()
c=np.minimum(np.r_[-nz[:,:-1][hx],-nz[:-1][hy]],np.r_[-nz[:,1:][hx],-nz[1:][hy]])**1.0; w=c.copy(); dm=d[M]; dm=dm-dm.mean(); z=dm*900; pr=z.copy(); lam=2e-5
for it in range(4):
    A=D.T@diags(w)@D+diags(np.full(N,max(lam,1e-7))); r=D.T@(w*g)+(lam*pr if lam else 0); t=time.time(); z=pyamg.ruge_stuben_solver(A.tocsr()).solve(r,x0=z,tol=1e-6,accel='cg',maxiter=60); info=round(time.time()-t,1); e=D@z-g; w=c/(1+(e/.9)**2)
    k=np.polyfit(dm,z-z.mean(),1); pr=k[0]*dm+z.mean(); lam=2e-5; print(it,info,'scale %.1f'%k[0],'err %.3f'%np.abs(e).mean(),flush=True)
Z=np.zeros((H,W),np.float32); Z[M]=z-np.median(z)
np.savez('geo.npz',z=Z,n=n.astype(np.float32),a=al,col=col); s=np.where(M,Z,np.nan); print('z',np.nanpercentile(s,[0,2,50,98,100]))
v=(Z-np.percentile(z-np.median(z),1))/(np.percentile(z,99)-np.percentile(z,1)); cv2.imwrite('z.jpg',cv2.resize((np.where(M,1-v,0)*255).clip(0,255).astype(np.uint8),(620,893)))
