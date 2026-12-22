"""Dita: livelli di distanza geodetica dal polso -> punte e linee centrali."""
import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
from paes import *; from scipy.sparse.csgraph import dijkstra,connected_components
CP=dict(pim=((.268,-.07,.505),(.20,-.005,.625)),uomo=((.398,-.045,.80),(.355,.055,.98)),donna=((.315,-.07,.89),(.25,.012,1.08)))
def mano(n,s,vis=False):
    d=carica(n,'2');P,F=d['P'],d['F']; w,e=(np.array(q)*[s,1,1] for q in CP[n]); ax=(w-e)/np.linalg.norm(w-e); H=P[:,2].max()
    k=((P-w)@ax>-.02*H)&(np.linalg.norm(P-w,axis=1)<.16*H)&(P[:,0]*s>.7*abs(w[0])); f=F[k[F].all(1)]; # salda i vertici doppi
    q=np.round(P*20000).astype(int); _,iv=np.unique(q,axis=0,return_inverse=True); iv=iv.ravel(); f=iv[f]; Q=np.zeros((iv.max()+1,3)); Q[iv]=P
    ed=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]]; L=np.linalg.norm(Q[ed[:,0]]-Q[ed[:,1]],axis=1); G=coo_matrix((L,(ed[:,0],ed[:,1])),(len(Q),)*2).tocsr(); G=G.maximum(G.T)
    us=np.unique(ed); _,l=connected_components(G,False); big=np.bincount(l[us]).argmax(); us=us[l[us]==big]; start=us[abs((Q[us]-w)@ax)<.008*H]
    D=dijkstra(G,indices=start,min_only=True); D[~np.isfinite(D)]=-1
    A=(G>0); tips=[]
    for u in us[np.argsort(-D[us])]:
        if all(np.linalg.norm(Q[u]-Q[t])>.016*H for t in tips):
            nb=us[np.linalg.norm(Q[us]-Q[u],axis=1)<.011*H]
            if D[u]>=D[nb].max() and D[u]>.03*H: tips.append(u)
    return Q,G,us,D,tips,w,ax,H,f
if __name__=='__main__':
    for n in CP:
        for s in(1,-1):
            Q,G,us,D,tips,w,ax,H,f=mano(n,s); print(n,s,len(us),[(Q[t].round(3).tolist(),D[t].round(3)) for t in tips])
