import numpy as np,scipy.sparse as sp
def lati(F):
    e=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1);return np.unique(e,axis=0,return_inverse=True)
def lap(F,n):
    e,_=lati(F);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();return sp.identity(n)-sp.diags(1/np.asarray(A.sum(1)).ravel())@A
def norm(x,F):
    c=np.cross(x[F[:,2]]-x[F[:,0]],x[F[:,3]]-x[F[:,1]]);n=np.stack([np.bincount(F.ravel(),np.repeat(c[:,a],4),len(x)) for a in range(3)],1);return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
def suddividi(F,n):
    """Catmull-Clark: matrice (nuovi x vecchi) e facce nuove"""
    e,ie=lati(F);ie=ie.reshape(-1,4);ne,nf=len(e),len(F);Pf=sp.csr_matrix((np.full(nf*4,.25),(np.repeat(np.arange(nf),4),F.ravel())),(nf,n))
    cf=sp.csr_matrix((np.ones(nf*4),(ie.ravel(),np.repeat(np.arange(nf),4))),(ne,nf));k=np.asarray(cf.sum(1)).ravel();Em=sp.csr_matrix((np.full(ne*2,.5),(np.repeat(np.arange(ne),2),e.ravel())),(ne,n))
    b=k<2;Pe=sp.diags(np.where(b,1,.5))@Em+sp.diags(np.where(b,0,.5))@(sp.diags(1/k)@cf)@Pf
    vf=sp.csr_matrix((np.ones(nf*4),(F.ravel(),np.repeat(np.arange(nf),4))),(n,nf));nfv=np.asarray(vf.sum(1)).ravel()
    ve=sp.csr_matrix((np.ones(ne*2),(e.ravel(),np.repeat(np.arange(ne),2))),(n,ne));nev=np.asarray(ve.sum(1)).ravel()
    Pv=sp.diags(1/nfv**2)@vf@Pf+sp.diags(2/(nfv*nev))@ve@Em+sp.diags((nfv-3)/nfv)
    vb=np.zeros(n,bool);vb[e[b].ravel()]=1
    if vb.any():
        vbe=ve@sp.diags(b.astype(float));nb=np.maximum(np.asarray(vbe.sum(1)).ravel(),1);Pb=.5*sp.identity(n)+.5*sp.diags(1/nb)@vbe@Em;Pv=sp.diags((~vb).astype(float))@Pv+sp.diags(vb.astype(float))@Pb
    G=np.stack([F,n+ie,np.repeat(n+ne+np.arange(nf),4).reshape(-1,4),n+np.roll(ie,1,1)],2).reshape(-1,4)
    return sp.vstack([Pv,Pe,Pf]).tocsr(),G
