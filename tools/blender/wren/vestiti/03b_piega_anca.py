"""Ultimo passo dopo 03 della camicia: da accosciato la stoffa finiva dentro la piega dell'anca e i calzoni la bucavano.
Nella posa la stoffa si distende a ponte sulla piega, poi ogni punto che sta dentro i calzoni esce lungo la propria normale
fino a superarli (raggio verso fuori: nella piega il punto piu' vicino inganna). Si fa dopo 03 della camicia e prima di 03 del farsetto.
"""
from capo import *
from mathutils.bvhtree import BVHTree
c,z=Capo('camicia'),Capo('calzoni');nv=len(c.X);e=np.concatenate([c.f[:,[0,1]],c.f[:,[1,2]],c.f[:,[2,0]]])
A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nv,nv)).tocsr();A.data[:]=1;L=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
VS=np.sign((norm(c.X,c.f)*(c.X-[0,0,1.2]))[np.abs(c.X[:,0])<.2].sum());zv=norm(z.X,z.f);ZS=np.sign((zv*(z.X-[0,0,.9]))[z.X[:,2]>.9][:,:2].sum())
zona=ls((1.13-c.X[:,2])/.07);POSE=('accosciata','anca90','affondo')
def dentro(y,bv,N,lim=.045):
    """quanto manca per uscire dai calzoni: il primo lato interno che il raggio incontra"""
    r=np.zeros(nv)
    for i in np.where(zona>.01)[0]:
        h,n_,_,d=bv.ray_cast(y[i].tolist(),N[i].tolist(),lim)
        if h is not None and np.dot(n_,N[i])*ZS>0.05:r[i]=d
    return r
for po in POSE:
    a,b=pose.P[po];y0=c.posa(a,b);q=z.posa(a,b);bv=BVHTree.FromPolygons(q.tolist(),z.f.tolist());y=y0.copy()
    N=norm(y,c.f)*VS;r0=dentro(y,bv,N);piega=ls(r0/.002)
    for _ in range(25):piega=np.maximum(L@piega,piega*.98)
    piega=ls(piega*3)*zona
    for g_ in range(40):
        for _ in range(10 if g_<34 else 3):y=y+(piega*.6)[:,None]*(L@y-y)
        N=norm(y,c.f)*VS
        for _ in range(12):N=L@N
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;r=dentro(y,bv,N);p_=np.where(r>0,np.minimum(r+.004,.006),0);s=p_   # a passi piccoli: la stoffa fa in tempo a distendersi e non si stira a ventaglio
        for _ in range(6):s=np.maximum(L@s,p_)
        y=y+N*s[:,None]
    print(po,'dentro i calzoni: prima',int((r0>0).sum()),'dopo',int((dentro(y,bv,norm(y,c.f)*VS)>0).sum()),'spostamento massimo mm',round(np.linalg.norm(y-y0,axis=1).max()*1e3,1))
    G_=ossa(a,b);o_=posa_punti(c.X,c.W,G_);B=np.stack([posa_punti(c.X+np.eye(3)[i],c.W,G_)-o_ for i in range(3)],2);e_=np.linalg.solve(B,(y-y0)[:,:,None])[:,:,0]
    for p,l in((a,c.lato),(b,1-c.lato)):
        at={str(k):w for k,w in g.attiva(p).items() if str(k) in c.D and str(k).startswith('anca') and w>1e-3};t=sum(w*w for w in at.values())
        if t>.03:
            for k,w in at.items():c.D[k]=c.D[k]+e_*l[:,None]*min(w/t,1.)
np.savez('ve/camicia_forme.npz',**{k:d.astype('f') for k,d in c.D.items()})
