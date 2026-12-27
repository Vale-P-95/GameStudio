"""Mappa per texel (4096) del vestito: posizione di riposo, normale, tangente UV; per costruire le stoffe nello spazio del modello."""
import numpy as np,sys
from numba import njit
nm=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 4096; d=np.load(nm+'.npz'); v,f,u=d['v'].astype('f4'),d['f'],d['u'].astype('f4')
q,inv=np.unique(np.round(v,6),axis=0,return_inverse=True); F=inv.ravel()[f]; fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); vn=np.zeros_like(q)
for k in range(3): np.add.at(vn,F[:,k],fn)
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-20
@njit
def ras(q,vn,F,u,N):
    P=np.zeros((N,N,3),np.float32); M=np.zeros((N,N,3),np.float32); I=np.full((N,N),-1,np.int32)
    for t in range(len(F)):
        a,b,c=u[t]*N-.5
        x0=max(0,int(np.floor(min(a[0],b[0],c[0])))-1); x1=min(N-1,int(np.ceil(max(a[0],b[0],c[0])))+1); y0=max(0,int(np.floor(min(a[1],b[1],c[1])))-1); y1=min(N-1,int(np.ceil(max(a[1],b[1],c[1])))+1)
        D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                w1=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/D; w2=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/D; w0=1-w1-w2; m=min(w0,w1,w2)
                if m<-.001 and (m<-.6 or I[y,x]>=0): continue
                I[y,x]=t
                for k in range(3): P[y,x,k]=w0*q[F[t,0],k]+w1*q[F[t,1],k]+w2*q[F[t,2],k]; M[y,x,k]=w0*vn[F[t,0],k]+w1*vn[F[t,1],k]+w2*vn[F[t,2],k]
    return P,M,I
P,M,I=ras(q.astype('f4'),vn.astype('f4'),F,u,N); np.savez('tex/'+nm.split('/')[-1]+'_texel.npz',P=P,M=M,I=I); print((I>=0).mean())
