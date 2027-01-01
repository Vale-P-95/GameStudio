"""Stende la maglia sulla superficie di Tripo; simmetrica; lo spostamento e' liscio, cosi' vene, cuciture e pieghe dei pantaloncini non passano."""
import sys,numpy as np,scipy.sparse as sp,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from maglia import *
from scipy.sparse.linalg import splu;from scipy.spatial import cKDTree
z=np.load('posa.npz');Y=z['v'];F=z['f'];X0=z['X0'];n=len(Y);t=np.load('tr.npz');tv,tt=t['v'],t['t'].astype(int)
c=np.cross(tv[tt[:,1]]-tv[tt[:,0]],tv[tt[:,2]]-tv[tt[:,0]]);tn=np.stack([np.bincount(tt.ravel(),np.repeat(c[:,a],3),len(tv)) for a in range(3)],1);tn/=np.maximum(np.linalg.norm(tn,axis=1)[:,None],1e-12)
K=cKDTree(tv);d,mi=cKDTree(X0).query(X0*[-1,1,1]);print('specchio',d.max());sx=np.array([-1,1,1])
# dentro bocca, orbite, narici e la testa intera restano come sono: la testa vera arriva dopo
import mh
nomi=mh.carica()['nomi'];vt=[i for i,b in enumerate(nomi) if b.startswith(('head','jaw','orbic','levat','oris','tongue','oculi','eye','ris','temp','special'))];testa=np.clip(z['W'][:,vt].sum(1)*1.6,0,1)
def passo(Y,F,mi,ws,lim,cosm,rif,testa,giri,wp=.05,nvic=12):
    n=len(Y);L=lap(F,n)
    LL=(L.T@L).tocsc()
    for g in range(giri):
        N=norm(Y,F);d,j=K.query(Y,k=nvic,workers=4);co=np.einsum('vka,va->vk',tn[j],N);c=d+.06*(1-co);b=c.argmin(1);a=np.arange(n);j=j[a,b]
        # media morbida dei vicini concordi
        w=((co[a,b]>cosm)&(d[a,b]<lim)).astype(float)*(1-testa);q=tv[j];nn=tn[j]
        # distanza lungo la normale del bersaglio + un po' verso il punto
        D=sp.diags(w);rows=[]
        A=sp.bmat([[sp.diags(w*nn[:,r]*nn[:,s]+(wp*w if r==s else 0)) for s in range(3)] for r in range(3)])+sp.block_diag([ws*LL+1e-5*sp.identity(n)]*3)
        k=w*((q-Y)*nn).sum(1);B=np.concatenate([k*nn[:,r]+wp*w*(q-Y)[:,r]-ws*(LL@(Y-rif)[:,r]) for r in range(3)])
        dx=splu(A.tocsc()).solve(B).reshape(3,n).T;Y=Y+dx;Y=(Y+Y[mi]*sx)/2
    e=np.abs(((q-Y)*nn).sum(1))[w>.5]*1000;print('ws',ws,'agganciati',int(w.sum()),'/',n,'scarto mm 50/90',np.percentile(e,[50,90]).round(2));return Y
t0=time.time();rif=Y.copy()
for ws,lim in((30,.05),(10,.04),(3,.035)):Y=passo(Y,F,mi,ws,lim,.4,rif,testa,3)
np.savez('avv0.npz',v=Y,f=F)
S,F1=suddividi(F,n);X1=S@X0;Y1=S@Y;m1=cKDTree(X1).query(X1*sx)[1]
# la forma piena conserva il volume: la suddivisione stringe, quindi si riaggancia
Y1=passo(Y1,F1,m1,8,.03,.4,S@Y,S@testa,2);print(time.time()-t0)
np.savez('avv1.npz',v=Y1,f=F1)
