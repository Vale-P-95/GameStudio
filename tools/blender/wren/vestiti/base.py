"""Parti comuni ai vestiti: corpo, trasporto di pesi e correttive dal corpo, percorsi. Si lancia tutto dalla cartella di lavoro del corpo nuovo."""
import sys,os,numpy as np,scipy.sparse as sp
Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.join(os.path.dirname(Q),'corpo-nuovo')]
from scipy.spatial import cKDTree
import gioco;from ossa import *;from maglia import lap,norm,suddividi,lati
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
g=gioco.Gioco();V,F=g.V,g.F;n_=norm(V,F)
B=g.B;col=lambda *p:[i for i,b in enumerate(B) if b.startswith(p)]
us=np.zeros(len(V),bool);us[F.ravel()]=1;us&=V[:,2]<1.60
mano=g.W[:,col('DEF-hand','DEF-f_','DEF-thumb')].sum(1);us&=mano<.5
iu=np.where(us)[0];T_=cKDTree(V[iu])
if n_[iu][np.argmax(V[iu,2])]@[0,0,1]<-.5:n_=-n_
braccio=g.W[:,col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid')].sum(1)
K=np.stack([g.K[k]+g.K[k][g.mi]*[-1,1,1] for k in g.K],1).astype('f')   # le due parti insieme
NK=[str(k) for k in g.K]
def ancora(x,nx,k=24):
    """punto del corpo per ogni punto di stoffa: vicino e con la normale concorde"""
    d,i=T_.query(x,k=k,workers=-1);i=iu[i];c=d+.05*(1-np.einsum('ij,ikj->ik',nx,n_[i]));j=c.argmin(1);return i[np.arange(len(x)),j]
def trasporta(x,f,an,giri=25):
    """pesi e correttive del corpo sulla stoffa, sfumati lungo la stoffa"""
    L=sp.identity(len(x))-.7*lap(f,len(x));W=g.W[an];k=K[an].reshape(len(x),-1)
    for _ in range(giri):W=L@W;k=L@k
    return W/W.sum(1)[:,None],k.reshape(len(x),-1,3)
def ossa(pL,pR):
    SX=gioco.SX;M=dict(fk(pL));Mr={b:(SX@R@SX,SX@t) for b,(R,t) in fk(pR).items()};A=np.tile(np.eye(3,4),(len(B),1,1))
    for i,b in enumerate(B):
        d=Mr if b.endswith('.R') else M;q=d.get(b[:-1]+'L' if b.endswith('.R') else b,d['DEF-hand.L'] if b.startswith(('DEF-f_','DEF-thumb')) else None);A[i]=np.c_[q[0],q[1]]
    return A
def frazione(p,t):
    o={}
    for b,R in p.items():a,w=asse_ang(R);o[b]=rod(a,w*t)
    return o
def posa_punti(x,W,A):return np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',W,A,optimize=True),np.c_[x,np.ones(len(x))])
def torna(M,y,soglia=.30):
    """dalla posa al riposo; dove i pesi schiacciano la stoffa (inguine, ascella) l'inversa esplode e si limita"""
    U,S,Vt=np.linalg.svd(M);return np.einsum('vji,vj->vi',Vt,np.einsum('vji,vj->vi',U,y)*S/np.maximum(S,soglia)**2)
