"""Il capo come lo calcola il gioco: pesi e forme correttive proprie, accese dagli stessi angoli del corpo."""
from base import *;import pose
class Capo:
    def __init__(s,n,cartella='ve',crudo=False):
        z=np.load(f'{cartella}/{n}_riposo.npz');s.X,s.f,s.f0,s.n0=z['x'],z['f'],z['f0'],int(z['n0']);s.P=sp.csr_matrix((z['P'],z['Pi'],z['Pp']),(len(s.X),s.n0));W=z['W0'];o=np.argsort(-W,1)[:,4:];W=W.copy();np.put_along_axis(W,o,0,1);s.W0=W/W.sum(1)[:,None];s.W=s.P@s.W0;s.nome=n
        s.lato=ls(.5+s.X[:,0]/.11);s.D={}
        if os.path.exists(f'{cartella}/{n}_forme.npz') and not crudo:z=np.load(f'{cartella}/{n}_forme.npz');s.D={k:z[k] for k in z.files}
        else:
          for k in NK:
              p=f'{cartella}/pose/{n}_{k}.npz'
              if os.path.exists(p):s.D[k]=np.load(p)['d']
    def posa(s,pL,pR,senza=()):
        x=s.X.copy()
        for p,l in((pL,s.lato),(pR,1-s.lato)):
            for k,w in g.attiva(p).items():
                k=str(k)
                if k in s.D and abs(w)>1e-4 and k not in senza:x+=w*s.D[k]*l[:,None]
        return posa_punti(x,s.W,ossa(pL,pR))
def sotto(x,Vp,an,zona=.11,sub=iu,rif=None):
    """distanza con segno dal corpo (mm) per ogni punto di stoffa"""
    Np=norm(Vp,F)*(1 if (norm(V,F)*n_).sum()>0 else -1);T=cKDTree(Vp[sub]);d,i=T.query(x,k=10,workers=-1);i=sub[i];o=np.linalg.norm(V[i]-V[an][:,None],axis=2)<zona;j=o.argmax(1);r=np.arange(len(x));i=i[r,j];return np.where(o[r,j],((x-Vp[i])*Np[i]).sum(1),.05)*1e3
