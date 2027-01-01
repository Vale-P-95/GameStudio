"""Stoffa che cade sul corpo: lati, tagli in diagonale e piega, appoggio sulla pelle con attrito, stoffa contro stoffa."""
from base import *;from numba import njit
@njit(cache=True,fastmath=True)
def vincoli(x,w,I,J,L,kt,kc,giri,anc,bers,ka,pc,nc,mc,att,xp,mu,auto,lp,ll):
    for g in range(giri):
        for q in range(len(I)):
            i,j=I[q],J[q];d0=x[j,0]-x[i,0];d1=x[j,1]-x[i,1];d2=x[j,2]-x[i,2];l=np.sqrt(d0*d0+d1*d1+d2*d2)+1e-12;e=l-L[q];s=(kt[q] if e>0 else kc[q])*e/l*.5
            x[i,0]+=s*d0;x[i,1]+=s*d1;x[i,2]+=s*d2;x[j,0]-=s*d0;x[j,1]-=s*d1;x[j,2]-=s*d2
        if g%2==0:
            for i in range(len(x)):   # nessun punto si allontana dal suo appiglio piu' della stoffa che c'e' in mezzo
                j=lp[i]
                if j>=0 and j!=i:
                    d0=x[i,0]-x[j,0];d1=x[i,1]-x[j,1];d2=x[i,2]-x[j,2];l=np.sqrt(d0*d0+d1*d1+d2*d2)
                    if l>ll[i]:s=(ll[i]-l)/l*.7;x[i,0]+=s*d0;x[i,1]+=s*d1;x[i,2]+=s*d2
        for q in range(len(anc)):
            i=anc[q]
            for a in range(3):x[i,a]+=ka[q]*(bers[q,a]-x[i,a])
        for q in range(len(auto)):
            i,j=auto[q,0],auto[q,1];d0=x[j,0]-x[i,0];d1=x[j,1]-x[i,1];d2=x[j,2]-x[i,2];l=np.sqrt(d0*d0+d1*d1+d2*d2)+1e-9
            if l<.0052:
                s=.25*(l-.0052)/l;x[i,0]+=s*d0;x[i,1]+=s*d1;x[i,2]+=s*d2;x[j,0]-=s*d0;x[j,1]-=s*d1;x[j,2]-=s*d2
        for i in range(len(x)):
            s=(x[i,0]-pc[i,0])*nc[i,0]+(x[i,1]-pc[i,1])*nc[i,1]+(x[i,2]-pc[i,2])*nc[i,2]-mc[i]
            if s<0 and att[i]:
                for a in range(3):x[i,a]-=s*nc[i,a]
                t0=x[i,0]-xp[i,0];t1=x[i,1]-xp[i,1];t2=x[i,2]-xp[i,2];t=t0*nc[i,0]+t1*nc[i,1]+t2*nc[i,2]
                x[i,0]-=mu*(t0-t*nc[i,0]);x[i,1]-=mu*(t1-t*nc[i,1]);x[i,2]-=mu*(t2-t*nc[i,2])
class Stoffa:
    def __init__(s,x,f,allunga,piega=.06,margine=.003,mu=.25,taglio=.35,larga=.0,schiaccia=.9):
        """allunga: punti medi, direzioni -> lunghezza moltiplicata; x forma cucita"""
        n=len(x);e,ie=lati(f);d=np.r_[f[:,[0,2]],f[:,[1,3]]];vic=[[] for _ in range(n)];fs=[set() for _ in range(n)]
        for a,b in e:vic[a].append(b);vic[b].append(a)
        for k,q in enumerate(f):
            for a in q:fs[a].add(k)
        bo=np.zeros(n,bool);bo[e[np.bincount(ie.ravel())==1].ravel()]=1;p=[]
        for v in range(n):
            if len(vic[v])==4:
                a=vic[v]
                for j in(1,2,3):
                    if not(fs[a[0]]&fs[a[j]]&fs[v]):o=[a[k] for k in(1,2,3) if k!=j];p+=[(a[0],a[j],v),(o[0],o[1],v)];break
            elif bo[v]:
                a=[q for q in vic[v] if bo[q]]
                if len(a)==2:p.append((a[0],a[1],v))
        p=np.array(p);s.bo=bo;dritto={}
        for a,b,v in p.tolist():dritto[a,v]=b;dritto[b,v]=a
        p2=[]   # anche su quattro lati: la stoffa spessa fa pieghe larghe, non increspature
        for a,b,v in p.tolist():
            a2,b2=dritto.get((v,a)),dritto.get((v,b))
            if a2 is not None and b2 is not None:p2.append((a2,b2,a,v,b))
        p2=np.array(p2);l=lambda a,b:np.linalg.norm(x[a]-x[b],axis=1)*allunga((x[a]+x[b])/2,x[b]-x[a])
        I=np.r_[e[:,0],d[:,0],p[:,0],p2[:,0]];J=np.r_[e[:,1],d[:,1],p[:,1],p2[:,1]];L=np.r_[l(e[:,0],e[:,1]),l(d[:,0],d[:,1]),(l(p[:,0],p[:,2])+l(p[:,2],p[:,1]))*.995,(l(p2[:,0],p2[:,2])+l(p2[:,2],p2[:,3])+l(p2[:,3],p2[:,4])+l(p2[:,4],p2[:,1]))*.97]
        kt=np.r_[np.full(len(e),1.),np.full(len(d),taglio),np.full(len(p)+len(p2),0.)];kc=np.r_[np.full(len(e),schiaccia),np.full(len(d),taglio),np.full(len(p),piega),np.full(len(p2),larga)]
        r=np.random.default_rng(1).permutation(len(I));s.I,s.J,s.L,s.kt,s.kc=I[r],J[r],L[r],kt[r],kc[r];s.n,s.f,s.mar,s.mu=n,f,margine,mu;s.e=e;s.g=2.0e-4;m=len(e)+len(d);s.gr=sp.coo_matrix((L[:m],(I[:m],J[:m])),(n,n)).tocsr();s.lp=np.full(n,-1);s.ll=np.ones(n)
    def prepara(s,x0,an,extra=None,zona=.11):
        s.x0=x0;s.ra=V[an];s.extra=np.zeros(len(V)) if extra is None else extra;s.zona=zona;s.presa=.05
    def appendi(s,da):
        from scipy.sparse.csgraph import dijkstra
        d,_,o=dijkstra(s.gr,directed=False,indices=np.where(da)[0],min_only=True,return_predecessors=True);s.lp=np.where(np.isfinite(d),o,-1).astype(np.int64);s.ll=np.where(np.isfinite(d),d,1)*1.004
    def contatto(s,x,Vp,Np,T):
        d,i=T.query(x,k=10,workers=1);i=s.sub[i];o=np.linalg.norm(V[i]-s.ra[:,None],axis=2)<s.zona;j=o.argmax(1);r=np.arange(len(x));i=i[r,j];return Vp[i],Np[i],s.mar+s.extra[i],o[r,j]&(d[r,j]<s.presa)
    def coppie(s,x):
        c=cKDTree(x).query_pairs(.007,output_type='ndarray');return c[np.linalg.norm(s.x0[c[:,0]]-s.x0[c[:,1]],axis=1)>.0125].astype(np.int64)
    def cade(s,x,mosse,anc,ka,bers,passi_fermi=50,giri=14,sub=None,tieni=None):
        """mosse: lista di (Vp, trasforma(x), bersagli); l'ultima resta ferma"""
        s.sub=iu if sub is None else sub;v=np.zeros_like(x);x=x.copy();anc=anc.astype(np.int64)
        for k in range(len(mosse)+passi_fermi):
            if k<len(mosse):
                Vp,tra,be=mosse[k];Np=norm(Vp,F);Np=Np*s_norm;T=cKDTree(Vp[s.sub]);x=tra(x);v*=.5
            if tieni is not None:   # l'attrito regge la stoffa dov'e': senza, le pieghe scivolano tutte in fondo
                q=tieni[0]-x
                for _ in range(8):q=tieni[2]@q
                x=x+q*tieni[1]
            xp=x.copy();x=x+v+[0,0,-s.g];c=s.contatto(x,Vp,Np,T)
            vincoli(x,s.n*0+np.ones(1),s.I,s.J,s.L,s.kt,s.kc,giri,anc,be,ka,c[0],c[1],c[2],c[3],xp,s.mu,s.coppie(x),s.lp,s.ll);v=(x-xp)*.9;l=np.linalg.norm(v,axis=1);v*=np.minimum(1,.006/np.maximum(l,1e-9))[:,None]
        s.ultimo=np.linalg.norm(v,axis=1);c=s.contatto(x,Vp,Np,T);s.luce=((x-c[0])*c[1]).sum(1)[c[3]];return x
s_norm=1. if (norm(V,F)*n_).sum()>0 else -1.
