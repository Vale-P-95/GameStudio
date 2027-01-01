"""Correzione del gomito piegato: la pelle posata sull'unione morbida di braccio e avambraccio (implicit skinning, fatto fuori dal gioco)."""
from monta import *
from scipy.ndimage import map_coordinates
def campo(r,P,da,a,cappa,davanti=1.0,dietro=1.0,tendine=0.):
    """distanza circa (mm) da un tronco del braccio scolpito, da..a, con le punte tonde lunghe cappa"""
    t=P[:,0]; tc=np.clip(t,da,a); C=S.centro(tc); q=P[:,1:]-C; an=np.arctan2(q[:,1],q[:,0])%(2*np.pi); n=np.hypot(*q.T)
    R_=map_coordinates(r,[(tc-S.T[0])/3.,an/(2*np.pi)*S.NA],order=1,mode='grid-wrap')
    if davanti!=1: R_=R_*(1-(1-davanti)*sf(-.1,.9,np.cos(an)))
    if dietro!=1: R_=R_*(1-(1-dietro)*sf(.1,.9,-np.cos(an)))
    if tendine: R_=R_+tendine*sf(.0,.85,-np.cos(an))*sf(-135,-50,t)*(1-sf(-30,15,t))   # il tendine del tricipite si tende: niente conca sopra il gomito
    e=np.abs(t-tc)/cappa; z=np.sqrt((n/R_)**2+e*e); return (z-1)*np.where(e>0,np.minimum(R_,cappa*1.0+0*R_),R_)*1.0
def smin(f,k): f=np.array(f); m=f.min(0); return m-k*np.log(np.exp(-(f-m)/k).sum(0))
def corretto(L,G,X,w,r,f,piega,giro=-90.,k=1.0,giri=36,prima=0.):
    """punti in posa, corretti. Il giro resta quello di riposo: la correzione vale per tutti"""
    B=posa_nodi(L,piega,giro); Y=deforma(X+prima,w,B); b=np.radians(piega); y0=Y.copy()
    FU,FE,FG=L.Fo,L.rot_piega(b/2)@L.Fo,L.rot_piega(b-L.beta)@L.Fa
    sp=B[4][:3,:3]@L.go+B[4][:3,3]
    gr=lambda P:(lambda c,s:np.c_[P[:,0],P[:,1]*c-P[:,2]*s,P[:,1]*s+P[:,2]*c])(*(fn(np.radians(-giro*PARTE(P[:,0]))) for fn in(np.cos,np.sin)))
    def F(Y):
        u=(Y-L.go)@FU*1000; e=(Y-sp)@FE*1000; g_=gr((Y-L.go)@FG*1000)
        return smin([campo(r,u,-260,-14,40,tendine=11*min(piega/60,1)),campo(r,g_,8,300,31),campo(r,e,-6,6,34,.72,.86)],k)
    near=sf(-145,-100,G[:,0])*(1-sf(70,110,G[:,0]))
    lati=np.unique(np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1),axis=0); cnt=np.bincount(lati.ravel(),minlength=len(X))[:,None]
    def lap(Y): a=np.zeros_like(Y); np.add.at(a,lati[:,0],Y[lati[:,1]]); np.add.at(a,lati[:,1],Y[lati[:,0]]); return a/cnt-Y
    off=(k*np.log(1)+0)
    for i in range(giri):
        v=F(Y); h=.0005; gr_=np.stack([(F(Y+d)-F(Y-d)) for d in np.eye(3)*h],1); n=gr_/np.maximum(np.linalg.norm(gr_,axis=1),1e-9)[:,None]; pend=np.maximum(np.linalg.norm(gr_,axis=1)/(2*h*1000),.5)
        Y=Y-n*(np.clip(v/pend,-6,6)*near/1000*.7)[:,None]
        l=lap(Y); l-=n*(l*n).sum(1)[:,None]*.6; Y=Y+l*(near*.35*(1 if i<giri-4 else .5))[:,None]
    for _ in range(14): Y=Y+lap(Y)*(near*.5)[:,None]; Y=Y-lap(Y)*(near*.48)[:,None]   # Taubin: toglie le righe, tiene il volume
    return y0,Y,B
def torna(Y,w,B):  # dalla posa al riposo (inverso dello skinning)
    M=np.einsum('vb,bij->vij',w,B); return np.einsum('vij,vj->vi',np.linalg.inv(M[:,:3,:3]),Y-M[:,:3,3])
