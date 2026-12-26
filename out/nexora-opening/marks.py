import numpy as np, json, os, sys
W=os.environ['NXV_WORK']; q=np.load(f'{W}/q.npy'); k=np.linspace(0,1,10)
def eye(o,brow):
    up=q[o:o+13]; lo=np.r_[q[o:o+1],q[o+13:o+24][::-1],q[o+12:o+13]]; up=up[np.argsort(up[:,0])]; lo=lo[np.argsort(lo[:,0])]; b=q[brow]; b=b[np.argsort(b[:,0])]; x=np.linspace(up[0,0],up[-1,0],10); u,l=np.interp(x,up[:,0],up[:,1]),np.interp(x,lo[:,0],lo[:,1]); l=np.maximum(l,u+.8); return [[round(float(v),1) for v in r] for r in np.c_[x,u-.5,l,np.interp(x,b[:,0],b[:,1])]]
E=dict(l=eye(0,list(range(155,165))+[145]),r=eye(24,[165]+list(range(174,185)))); d=np.linalg.norm(q[197]-q[198]); R=20.1*d/212
P=dict(eye=E,iris=dict(l=[*q[197].tolist(),R,[q[197][0]+1,q[197][1]-5]],r=[*q[198].tolist(),R,[q[198][0]-2,q[198][1]-5]]),pt=[q[197].tolist(),q[198].tolist(),q[201].tolist(),q[48].tolist(),q[66].tolist()]); json.dump(P,open(f'{W}/marks.json','w')); print(P['pt'],R)
