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

def cavo(p):
    """1 nel cavo dell'ascella (quella del corpo e' a 1,311 m), 0 fuori: li' la stoffa si schiaccia fra braccio e fianco, e ogni millimetro di aria in piu' la abbassa di tre"""
    return ls((.080-np.hypot(np.abs(p[:,0])-.180,p[:,2]-1.300))/.045)
def orlo_di(f):
    """i punti di bordo: oltre il bordo di un capo la sua normale non dice piu' se si e' dentro o fuori"""
    e,ie=lati(f);return np.unique(e[np.bincount(ie.ravel())==1])
def sotto_giacca():
    """i punti su cui poggia la giacca e il loro verso: il farsetto intero, colletto compreso. Le maniche della camicia sotto non si vedono: la' conta il braccio"""
    z=np.load('ve/farsetto_riposo.npz');y=z['x'];n=norm(y,z['f']);return y,n*np.sign((n*n_[ancora(y,n)]).sum())
LG=lambda z:np.interp(z,[1.10,1.20,1.30,1.40,1.47,1.52,1.58],[.112,.104,.090,.073,.063,.060,.064])   # mezza apertura davanti
def sotto_farsetto():
    """i punti su cui poggia il farsetto e il loro verso: la camicia fino alla vita, poi direttamente i calzoni (li' la camicia si spegne). Alla spalla arriva all'attaccatura della manica, sotto l'ascella no"""
    q=np.load('ve/camicia_riposo.npz');y=q['x'];n=norm(y,q['f']);w=(sp.csr_matrix((q['P'],q['Pi'],q['Pp']))@q['W0'])[:,col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid')].sum(1);ok=(w<np.interp(y[:,2],[1.27,1.35],[.20,.97]))&(y[:,2]>1.01);z=np.load('ve/calzoni_riposo.npz');c=z['x'];m=norm(c,z['f']);k=(c[:,2]<1.03)&(c[:,2]>.80)
    s=lambda p,a:a*np.sign((a*n_[ancora(p,a)]).sum());return np.r_[y[ok],c[k]],np.r_[s(y,n)[ok],s(c,m)[k]]
