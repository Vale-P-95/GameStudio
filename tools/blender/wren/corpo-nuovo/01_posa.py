"""Porta il corpo MakeHuman nella posa e nelle lunghezze del modello Tripo (Gauss-Newton su rotazioni e scale delle ossa, simmetrico)."""
import sys,numpy as np,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));import mh
from scipy.spatial import cKDTree
m=mh.carica(.55);X=m['X'];k=1.775/np.ptp(X[:,2]);z0=X[:,2].min();po=lambda a:(a-[0,0,z0])*k
X=po(X);H=po(m['H']);T=po(m['T']);N=m['nomi'];P=m['P'];W=m['W'];F=m['F']
z=np.load('tr.npz');tv=z['v'];tt=z['t'].astype(int)
def norm(x,f):
    if f.shape[1]==3:c=np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]])
    else:c=np.cross(x[f[:,2]]-x[f[:,0]],x[f[:,3]]-x[f[:,1]])
    n=np.stack([np.bincount(f.ravel(),np.repeat(c[:,a],f.shape[1]),len(x)) for a in range(3)],1);return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
tn=norm(tv,tt);KT=cKDTree(tv)
ordine=[];
while len(ordine)<len(N):ordine+=[i for i in range(len(N)) if i not in ordine and (P[i]<0 or P[i] in ordine)]
lib=[b for b in N if b.endswith('.L') and b.startswith(('clavicle','shoulder01','upperarm01','lowerarm01','wrist','finger','metacarpal','pelvis','upperleg01','lowerleg01','foot'))]+[b for b in N if b in('spine05','spine04','spine03','spine02','spine01','neck01','head')]
# parametri: rotazione 3, lunghezza 1, grossezza 1 ; piu' traslazione (y,z) e scala del tutto
L=np.linalg.norm(T-H,axis=1);ax=(T-H)/np.maximum(L,1e-9)[:,None]
def rod(r):
    a=np.linalg.norm(r);
    if a<1e-9:return np.eye(3)
    u=r/a;K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
sp=np.array([1,-1,-1.])
comp={'upperarm01':'upperarm02','lowerarm01':'lowerarm02','upperleg01':'upperleg02','lowerleg01':'lowerleg02'}
def fk(p):
    q=p[3:].reshape(-1,5);par={b:q[i] for i,b in enumerate(lib)};R=[None]*len(N);h=np.zeros((len(N),3));A=np.zeros((len(N),3,3))
    for i in ordine:
        b=N[i];s=b.endswith('.R');c=b[:-2]+'.L' if s else b;x=par.get(c)
        if x is None:
            r=np.zeros(3);sc=None
            for u,v in comp.items():
                if c==v+'.L':sc=par[u+'.L'][3:]
            sc=np.zeros(2) if sc is None else sc
        else:r=x[:3];sc=x[3:]
        if b[-2:] not in('.L','.R'):r=r*[1,0,0]
        if s:r=r*sp
        r=rod(r)
        if P[i]<0:h[i]=H[i]+[0,p[0],p[1]];R[i]=r
        else:j=P[i];h[i]=h[j]+A[j]@(H[i]-H[j]);R[i]=R[j]@r
        a=ax[i];A[i]=R[i]@(np.eye(3)*np.exp(sc[1])+np.outer(a,a)*(np.exp(sc[0])-np.exp(sc[1])))
    return A,h
def pelle(p,ix):
    A,h=fk(p);w=W[ix];B=h-np.einsum('bij,bj->bi',A,H);return np.einsum('vb,bij,vj->vi',w,A,X[ix],optimize=True)+w@B
# punti della mano letti sul modello Tripo (sinistra): punte e nocche
PT=[('finger1-3',1,(.458,-.065,.872)),('finger2-3',1,(.5396,-.048,.826)),('finger3-3',1,(.564,-.031,.826)),('finger4-3',1,(.575,-.019,.847)),('finger5-3',1,(.577,-.001,.879)),
    ('finger2-1',0,(.490,-.037,.919)),('finger3-1',0,(.514,-.015,.933)),('finger4-1',0,(.521,.006,.937)),('finger5-1',0,(.525,.026,.940))]
def punti(p):
    A,h=fk(p);return np.array([(h[i]+A[i]@(T[i]-H[i]) if c else h[i])-q for b,c,q in PT for i in [N.index(b+'.L')]]).ravel()
corpo=np.array([not(n.startswith(('orbic','levat','oris','tongue','oculi','eye','jaw','ris','temp','special'))) for n in N])
amm=(W[:,corpo].sum(1)>.5)&(X[:,2]<1.6)
rng=np.random.default_rng(0);p=np.zeros(3+5*len(lib));iw=[N.index(b) for b in N if b.startswith(('finger','metac','wrist'))];mano=W[:,iw].sum(1)>.5
i0=np.where(amm)[0];tz=tv[:,2]<1.53;jt=np.where(tz)[0]
reg=np.tile([.02,.02,.02,.06,.06],len(lib));
for a,b in enumerate(lib):
    if b.startswith(('finger','metac')):reg[a*5:a*5+5]=[.04,.04,.04,.2,.2]
    if b.startswith('metac') or b.startswith(('spine','clav','pelvis','shoulder')):reg[a*5:a*5+5]*=3
reg=np.r_[.01,.01,1,reg]
t0=time.time()
for it in range(45):
    ii=np.r_[rng.choice(i0[~mano[i0]],1500,replace=False),rng.choice(i0[mano[i0]],900,replace=False)]
    Y=pelle(p,np.arange(len(X)));nY=norm(Y,F);d,j=KT.query(Y[ii],k=6)
    # fra i vicini scegli quello con la normale concorde
    c=d+.08*(1-np.einsum('vka,va->vk',tn[j],nY[ii]));b=c.argmin(1);j=j[np.arange(len(ii)),b];ok=(np.einsum('va,va->v',tn[j],nY[ii])>.3);lim=.15*(.93**it)+.012
    ok&=np.linalg.norm(tv[j]-Y[ii],axis=1)<lim
    # al contrario: punti di Tripo verso il corpo
    jj=rng.choice(jt,2500,replace=False);KY=cKDTree(Y[i0]);d2,k2=KY.query(tv[jj]);v2=i0[k2];ok2=(np.einsum('va,va->v',tn[jj],nY[v2])>.3)&(d2<lim)
    vi=np.r_[ii[ok],v2[ok2]];bers=np.r_[tv[j[ok]],tv[jj[ok2]]];nn=np.r_[tn[j[ok]],tn[jj[ok2]]]
    def res(p):
        e=pelle(p,vi)-bers;return np.r_[(e*nn).sum(1),(.25*e).ravel(),punti(p)*(12 if it<20 else 5)]
    r=res(p);J=np.zeros((len(r),len(p)));e=1e-4
    for a in range(len(p)):
        if a==2:continue
        q=p.copy();q[a]+=e;J[:,a]=(res(q)-r)/e
    w=1/(1+(np.abs(r)/.02)**2);w[-27:]=1;n=len(vi);lam=reg**2*n*(1. if it<20 else .3)*.02
    p=p-np.linalg.solve(J.T@(J*w[:,None])+np.diag(lam+1e-6),J.T@(w*r)+lam*p)
    if it%6==0 or it==44:print(it,'mm mediana',np.median(np.linalg.norm(pelle(p,vi)-bers,axis=1)*1000).round(2),'piano',np.median(np.abs(r[:n]))*1000,len(vi),round(time.time()-t0,1))
A,h=fk(p);Y=pelle(p,np.arange(len(X)));te=h+np.einsum('bij,bj->bi',A,T-H)
np.savez('posa.npz',v=Y,f=F,W=W,H=h,T=te,X0=X);print({b:h[N.index(b)].round(3).tolist() for b in('upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','neck01')})
