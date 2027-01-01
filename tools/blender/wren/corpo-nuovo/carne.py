"""Carne elastica attorno alle ossa: reticolo di tetraedri, rigidezza + volume conservato, appoggio pelle contro pelle.
Serve solo a trovare la forma giusta delle pieghe; nel gioco vanno pesi e correzioni, non la simulazione."""
import numpy as np,scipy.sparse as sp
from scipy.sparse.linalg import splu
def rod(asse,ang):
    u=np.asarray(asse,float);u=u/np.linalg.norm(u);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+np.sin(ang)*K+(1-np.cos(ang))*K@K
def dentro(V,F,P):
    import bpy;from mathutils.bvhtree import BVHTree;from mathutils import Vector
    B=BVHTree.FromPolygons(V.tolist(),F.tolist());r=np.zeros(len(P));
    for i,p in enumerate(P):
        q,n,_,d=B.find_nearest(Vector(p));r[i]=-d if (Vector(p)-q).dot(n)<0 else d
    return r
class Carne:
    def __init__(s,V,F,scelta,h):
        """V superficie intera, scelta: funzione punti->bool della regione"""
        lo=V[scelta(V)].min(0)-h*1.5;hi=V[scelta(V)].max(0)+h*1.5;n=np.ceil((hi-lo)/h).astype(int);I=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);C=lo+(I+.5)*h
        ok=scelta(C);I,C=I[ok],C[ok];d=dentro(V,F,C);k=d<h*.62;vc=set(map(tuple,np.floor((V[scelta(V)]-lo)/h).astype(int).tolist()));k|=np.array([tuple(a) in vc for a in I.tolist()]);I=I[k];s.h=h;s.lo=lo
        co=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]);g=(I[:,None]+co).reshape(-1,3);q,ix=np.unique(g,axis=0,return_inverse=True);s.X=lo+q*h;s.cub=ix.reshape(-1,8);s.I=I
        # 6 tetraedri per cubo lungo la diagonale
        te=np.array([[0,1,2,6],[0,2,3,6],[0,3,7,6],[0,7,4,6],[0,4,5,6],[0,5,1,6]]);T=s.cub[:,te].reshape(-1,4);X=s.X;D=np.stack([X[T[:,i]]-X[T[:,0]] for i in(1,2,3)],2);s.Di=np.linalg.inv(D);s.T=T;m=len(T);N=len(X)
        g=np.concatenate([-s.Di.sum(1)[:,None],s.Di],1)  # m,4,3
        r=np.arange(m);s.G=[sp.csr_matrix((g[:,:,a].ravel(),(np.repeat(r,4),T.ravel())),(m,N)) for a in range(3)];s.d=dentro(V,F,s.X)
        # superficie -> reticolo, trilineare
        vi=np.where(scelta(V))[0];c=((V[vi]-lo)/h);f=np.floor(c).astype(int);f=np.minimum(f,n-1);chi={tuple(a):i for i,a in enumerate(I.tolist())};j=np.array([chi.get(tuple(a),-1) for a in f.tolist()]);b=j>=0;vi,c,f,j=vi[b],c[b]-f[b],f[b],j[b]
        w=np.stack([np.prod(np.where(o,c,1-c),1) for o in co],1);s.vi=vi;s.P=sp.csr_matrix((w.ravel(),(np.repeat(np.arange(len(vi)),8),s.cub[j].ravel())),(len(vi),N));print('celle',len(I),'nodi',N,'vertici',len(vi))
    def normali(s,x):
        # bordo del reticolo: direzione verso fuori, portata dalla distanza a riposo e girata con la cella
        if not hasattr(s,'n0'):
            g=np.stack([G@s.d for G in s.G],1);A=abs(s.G[0]).T.tocsr();A.data[:]=1;s.A=A;s.k=np.maximum(np.asarray(A.sum(1)).ravel(),1);s.gr=g
        F=np.stack([G@x for G in s.G],2);c=np.einsum('mij,mj->mi',F,s.gr);n=s.A@c;return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-9)
    def risolvi(s,anc,bers,wa,piani=(),mu=1.,lam=3.,giri=150,parti=None,wc=30.,coppie=None):
        """anc: nodi fermi alle ossa, bers: dove vanno; piani: (nodi, punto, normale) -> (x-p)·n>=0"""
        N=len(s.X);m=len(s.T);M=sum(G.T@G for G in s.G)*(mu+lam);da=np.zeros(N);da[anc]=wa;scala=np.median(M.diagonal());A=M+sp.diags(da*scala)
        for no,_,_ in piani:q=np.zeros(N);q[no]=wc/30*scala;A=A+sp.diags(q)
        if coppie:
            ca,cb=coppie;q=np.zeros(N);q[ca]=wc/30*scala;q[cb]=wc/30*scala;A=A+sp.diags(q)
        lu=splu((A+1e-9*scala*sp.identity(N)).tocsc());x=parti.copy() if parti is not None else s.X.copy();B0=np.zeros((N,3));B0[anc]=(bers*(da[anc]*scala)[:,None])
        for g in range(giri):
            Fm=np.stack([G@x for G in s.G],2)  # m,3(x),3(rif)
            U,S,Vt=np.linalg.svd(Fm);dt=np.sign(np.linalg.det(U@Vt));U[:,:,2]*=dt[:,None];S[:,2]*=dt
            R=U@Vt
            # volume: valori singolari portati a prodotto 1 (pochi passi di Newton)
            d=np.zeros_like(S)
            for _ in range(4):
                q=S+d;c=q.prod(1)-1;gr=np.stack([q[:,1]*q[:,2],q[:,0]*q[:,2],q[:,0]*q[:,1]],1);d=((gr*d).sum(1)-c)[:,None]/np.maximum((gr**2).sum(1),1e-6)[:,None]*gr
            Q=(U*np.clip(S+d,.15,4)[:,None])@Vt;Pz=mu*R+lam*Q;B=B0.copy()
            for a in range(3):B+=s.G[a].T@Pz[:,:,a]
            for no,p,n in piani:
                y=x[no];e=np.minimum((y-p)@n,0);B[no]+=wc/30*scala*(y-e[:,None]*n)
            if coppie:
                if g%4==0:
                    from scipy.spatial import cKDTree
                    nn=s.normali(x);ta=cKDTree(x[cb]).query(x[ca],workers=1)[1];tb=cKDTree(x[ca]).query(x[cb],workers=1)[1]
                for io,tu in((ca,cb[ta]),(cb,ca[tb])):
                    n=nn[tu]-nn[io];n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-9);dd=x[io]-x[tu];prof=(dd*n).sum(1)-s.spess[io]-s.spess[tu];vic=np.linalg.norm(dd-(dd*n).sum(1)[:,None]*n,axis=1)<.02
                    e=np.where(vic&(prof<0)&(prof>-.06)&((nn[tu]*nn[io]).sum(1)<.2),prof,0);B[io]+=wc/30*scala*(x[io]-.5*e[:,None]*n)
            nx=lu.solve(B);v=np.abs(nx-x).max();x=nx
            if v<2e-5:break
        s.fine=(g,v);return x
