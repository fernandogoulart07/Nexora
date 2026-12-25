# blue.py : an even grain, 64 x 64 (void and cluster), two layers → blue.js. No two near points have a near value, so what is left of the noise is finer than the eye and the grain of the film hide
import numpy as np, base64
n=64;yy,xx=np.mgrid[0:n,0:n];d=np.minimum(xx,n-xx)**2+np.minimum(yy,n-yy)**2;K=np.exp(-d/(2*1.9**2));FK=np.fft.rfft2(K)
def layer(seed):
    r=np.random.default_rng(seed);b=np.zeros((n,n));b.flat[r.choice(n*n,n*n//10,replace=False)]=1
    E=lambda b:np.fft.irfft2(np.fft.rfft2(b)*FK,s=(n,n)); roll=lambda i:np.roll(np.roll(K,i//n,0),i%n,1)
    e=E(b)
    while 1:                                   # even out the first points
        c=np.argmax(np.where(b>0,e,-9));b.flat[c]=0;e-=roll(c);v=np.argmin(np.where(b>0,9e9,e))
        if v==c: b.flat[c]=1;e+=roll(c);break
        b.flat[v]=1;e+=roll(v)
    R=np.zeros(n*n);p=b.copy();q=e.copy();m=int(b.sum())
    for k in range(m-1,-1,-1): c=np.argmax(np.where(p>0,q,-9));p.flat[c]=0;q-=roll(c);R[c]=k
    p=b.copy();q=e.copy()
    for k in range(m,n*n): v=np.argmin(np.where(p>0,9e9,q));p.flat[v]=1;q+=roll(v);R[v]=k
    return R.reshape(n,n)
A,B=layer(1),layer(2);o=np.zeros((n,n,2),np.uint8);o[...,0]=(A*256/(n*n)).astype(int);o[...,1]=(B*256/(n*n)).astype(int)
open('blue.js','w').write('// made by blue.py: an even grain, 64 x 64, two layers\nexport const BLUE = Uint8Array.from(atob(\''+base64.b64encode(o.tobytes()).decode()+"'), c => c.charCodeAt(0));\n")
f=np.abs(np.fft.fft2(A-A.mean()));print('low',f[1:4,1:4].mean(),'high',f[28:32,28:32].mean())
