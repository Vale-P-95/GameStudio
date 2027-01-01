"""Dal braccio scolpito (teso, pollice avanti) al riposo di Wren, e le pose di prova."""
from misura import *
import scolpisci as S
from scipy.interpolate import PchipInterpolator
sf=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
NG=6                                           # ossa nuove che si dividono il giro: 1/6, 2/6 ... 1
NODI=('su1','su2','su3','su4','elbow','cuff')+tuple(f'g{k+1}' for k in range(NG)); NN=len(NODI)
PARTE=PchipInterpolator([-320,0,35,80,125,165,205,280],[0,0,.07,.28,.52,.78,1,1])
RIPOSO=90.                                     # a riposo il palmo guarda indietro: 90 gradi dal pollice avanti
class Lato:
    def __init__(s,m,l):
        s.l=l; s.si=si=1 if l=='L' else -1; s.sp,s.go,s.po=(m.testa(f'DEF-{n}.{l}') for n in('upper_arm','forearm','hand'))
        n=lambda v:v/np.linalg.norm(v); s.xo,s.xa=n(s.go-s.sp),n(s.po-s.go); dv=np.array([.15*si,.26,.95])
        s.h=n(np.cross(n(s.xo+s.xa),dv)); s.h*=si*np.sign(s.h[0]); s.fr=lambda x:np.stack([x,n(np.cross(s.h,x)*np.sign(np.cross(s.h,x)@dv)),s.h],1)
        s.Fo,s.Fa=s.fr(s.xo),s.fr(s.xa)        # colonne: lungo, davanti, esterno
        for F in(s.Fo,s.Fa): F[:,2]-=F[:,0]*(F[:,2]@F[:,0]); F[:,2]/=np.linalg.norm(F[:,2])
        s.beta=np.arccos(np.clip(s.Fo[:,0]@s.Fa[:,0],-1,1)); s.verso=np.sign(np.cross(s.Fo[:,0],s.Fo[:,1])@s.Fo[:,2])
        s.lo=np.linalg.norm(s.go-s.sp)*1000
    def giro(s,F,deg):                         # supinazione positiva: il pollice va verso fuori
        return R.from_rotvec(F[:,0]*np.radians(deg)*s.verso).as_matrix()
    def rot_piega(s,rad): return R.from_rotvec(s.h*s.segno*rad).as_matrix()
    @property
    def segno(s): return np.sign(np.cross(s.Fo[:,0],s.Fo[:,1])@s.h)
def pesi_nudi(P):
    """P in quote del braccio scolpito: lungo, davanti, esterno (mm)"""
    t=P[:,0]; d=P[:,1]; die=sf(4,-26,d) if False else 1-sf(-26,4,d)
    fro=sf(5,40,d); lar=34*(1-fro)+24*fro; a=-lar*(1-die)-52*die; b=-2*(1-die)-14*die; c=lar*(1-die)+6*die
    w=np.zeros((len(P),NN)); giu=sf(0,1,(t-b)/(c-b)); mez=sf(0,1,(t-a)/(b-a))*(1-giu); su=1-giu-mez
    x=np.clip((t+245)/56,0,3)   # il quarto osso e' l'omero: sotto -77 mm la pelle non sente il suo giro
    for k in range(4): w[:,k]=su*np.clip(1-abs(x-k),0,1)
    w[:,4]=mez; q=PARTE(t); i=np.clip((q*NG).astype(int),0,NG-1); u=q*NG-i
    # B-spline quadratica: nessuno spigolo dove un osso passa all'altro
    y=q*NG; j=np.rint(y).astype(int); v=y-j
    for dj,pe in((-1,.5*(.5-v)**2),(0,.75-v*v),(1,.5*(.5+v)**2)): np.add.at(w,(np.arange(len(P)),5+np.clip(j+dj,0,NG)),giu*pe)
    return w
def posa_nodi(L,piega,giro,rest=True):
    """Matrici dal riposo alla posa: piega in gradi dal braccio teso, giro dal pollice avanti (+ supina)"""
    B=np.tile(np.eye(4),(NN,1,1)); b=np.radians(piega)-L.beta; g0=L.go
    def M(Rm,o,sp=0): x=np.eye(4); x[:3,:3]=Rm; x[:3,3]=o-Rm@o+sp; return x
    h=L.rot_piega(b/2); fuori=-(L.Fo[:,1]+L.rot_piega(b)@L.Fa[:,1]); fuori/=np.linalg.norm(fuori)
    B[4]=M(h,g0,-h@((L.Fa[:,1]))*-0+fuori*.006*(1-np.cos(b))); f=L.rot_piega(b); B[5]=M(f,g0)
    for k,q in ((5+x,x/NG) for x in range(1,NG+1)): B[k]=M(f@L.giro(L.Fa,(giro+RIPOSO)*q),g0)
    return B
def a_riposo(L,P):
    """quote scolpite -> punti nel riposo di Wren"""
    w=pesi_nudi(P); p=P/1000; su=w[:,:4].sum(1)[:,None]; me=w[:,4:5]; gi=w[:,5:].sum(1)[:,None]
    gr=-RIPOSO*PARTE(P[:,0]); c,s_=np.cos(np.radians(gr)),np.sin(np.radians(gr))
    # il pollice davanti (D) che supina va verso l'esterno (E)
    q=np.c_[p[:,0],p[:,1]*c-p[:,2]*s_,p[:,1]*s_+p[:,2]*c]
    Fm=np.stack([L.rot_piega(L.beta/2)@L.Fo[:,k] for k in range(3)],1)
    return L.go+su*(q@L.Fo.T)+me*(q@Fm.T)+gi*(q@L.Fa.T)
def da_riposo(L,X,it=30):
    """inverso numerico per i punti dell'avambraccio (t>~45 mm esatto, sotto per iterazione)"""
    P=(X-L.go)@L.Fa*1000; gr=RIPOSO*PARTE(P[:,0]); c,s_=np.cos(np.radians(gr)),np.sin(np.radians(gr)); P=np.c_[P[:,0],P[:,1]*c-P[:,2]*s_,P[:,1]*s_+P[:,2]*c]
    for _ in range(it): 
        e=(X-a_riposo(L,P))@L.Fa*1000; gr=RIPOSO*PARTE(P[:,0]); c,s_=np.cos(np.radians(gr)),np.sin(np.radians(gr)); P=P+np.c_[e[:,0],e[:,1]*c-e[:,2]*s_,e[:,1]*s_+e[:,2]*c]*.8
    return P
def raggio_mano(L,V,F):
    """superficie della mano vera nelle quote scolpite: raggio(t,a) per t>=150"""
    P=da_riposo(L,V); C=S.centro(S.T); r=np.full((len(S.T),S.NA),np.nan)
    for i,t in enumerate(S.T):
        if 120<=t<=252:
            q=taglio(P,F,np.array([t,0,0.]),np.array([1.,0,0]),90)[:,1:]-C[i]; a=np.arctan2(q[:,1],q[:,0])%(2*np.pi); n=np.hypot(*q.T)
            b=np.full(S.NA,-1.); np.maximum.at(b,np.rint(a/(2*np.pi)*S.NA).astype(int)%S.NA,n); ok=b>0; x=np.nonzero(ok)[0]; r[i]=np.interp(np.arange(S.NA),np.r_[x-S.NA,x,x+S.NA],np.tile(b[ok],3))
    return P,r
def unisci(r,rm):
    k=sf(192,228,S.T)[:,None]; return np.where(np.isnan(rm),r,r*(1-k)+np.nan_to_num(rm)*k)
