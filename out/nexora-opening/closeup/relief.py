"""The fine relief of her face: normals read (Metric3D) on the picture made finer (f2.png, 255 geo px wide), integrated at 4 points per geo px and tied to the coarse relief at the edges -> hd.npz   (python relief.py, in S/hd; needs ../m/m3d.onnx and 9 GB of memory)"""
import numpy as np,cv2,sys,time,pyamg,os
from scipy.sparse import coo_matrix,diags
X0,Y0,WW=346.5,112.5,255.; Q=4; n_=int(WW*Q)
im=cv2.imread('f2.png')[...,::-1]
if not os.path.exists('n_face.npy') or len(sys.argv)>1:
    import onnxruntime as ort; so=ort.SessionOptions(); so.intra_op_num_threads=4; s=ort.InferenceSession('../m/m3d.onnx',so,providers=['CPUExecutionProvider']); W=980
    p=cv2.resize(im,(W,W),interpolation=cv2.INTER_AREA).astype(np.float32); o=s.run(None,{s.get_inputs()[0].name:p.transpose(2,0,1)[None]}); o={q.name:v for q,v in zip(s.get_outputs(),o)}; np.save('n_face.npy',o['predicted_normal'][0].transpose(1,2,0)); print('normals',flush=True)
n=cv2.resize(np.load('n_face.npy'),(n_,n_),interpolation=cv2.INTER_CUBIC); n/=np.linalg.norm(n,axis=2,keepdims=True)
G=np.load('../m/geo.npz'); Z=G['z']; yy,xx=np.mgrid[0:n_,0:n_].astype(np.float32); mx,my=X0+(xx+.5)/Q-.5,Y0+(yy+.5)/Q-.5; Zc=cv2.remap(Z,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC); Zc=cv2.GaussianBlur(Zc,(0,0),2.5)
nz=np.minimum(n[...,2],-.15); gx,gy=np.clip(-n[...,0]/nz,-5,5)/Q,np.clip(-n[...,1]/nz,-5,5)/Q
# the slopes of the coarse relief in the large, those of the new one in the small: the two readings never fight over the shape of the head
cx,cy=np.gradient(Zc,axis=1),np.gradient(Zc,axis=0); lo=lambda a:cv2.GaussianBlur(a,(0,0),46); gx=gx-lo(gx)+lo(cx); gy=gy-lo(gy)+lo(cy)
e=np.minimum.reduce([xx,yy,n_-1-xx,n_-1-yy])/60.; w=np.clip(1-e,0,1)**2*.05+1e-5
I=np.arange(n_*n_).reshape(n_,n_); a=np.r_[I[:,:-1].ravel(),I[:-1].ravel()]; b=np.r_[I[:,1:].ravel(),I[1:].ravel()]; g=np.r_[((gx[:,:-1]+gx[:,1:])/2).ravel(),((gy[:-1]+gy[1:])/2).ravel()]; E=len(a); D=coo_matrix((np.r_[-np.ones(E),np.ones(E)],(np.r_[np.arange(E),np.arange(E)],np.r_[a,b])),(E,n_*n_)).tocsr()
t=time.time(); A=D.T@D+diags(w.ravel()); z=pyamg.ruge_stuben_solver(A.tocsr()).solve(D.T@g+w.ravel()*Zc.ravel(),x0=Zc.ravel(),tol=1e-6,accel='cg',maxiter=40).reshape(n_,n_).astype(np.float32); print('solved',round(time.time()-t),'s',z.min(),z.max(),'moved',np.abs(z-Zc).mean())
np.savez('hd.npz',z=z,zc=Zc.astype(np.float32),x0=X0,y0=Y0,q=Q)
gx,gy=np.gradient(z,axis=1)*Q,np.gradient(z,axis=0)*Q; N=np.dstack([gx,gy,-np.ones_like(gx)]); N/=np.linalg.norm(N,axis=2,keepdims=True); L=np.array([-.5,-.45,-.74]); s=np.clip(N@L,0,1); cv2.imwrite('hd.jpg',(s*255).astype(np.uint8))
