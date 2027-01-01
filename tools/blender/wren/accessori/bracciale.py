"""Bracciale di cuoio sull'avambraccio sinistro: un foglio solo avvolto, sei paia di occhielli e un laccio incrociato."""
from pezze import *;import gioco;from ossa import G;from scipy.spatial import ConvexHull;from stivale import campiona
CUOIO=[80,63,53];LACCIO=[124,92,62];SP=.0030
g=gioco.Gioco();V=g.V;A=u_(G['polso']-G['gomito']);O=G['gomito'];_t=(V-O)@A;_k=(V[:,0]>.22)&(_t>.05)&(_t<.27)&(np.linalg.norm(V-O-_t[:,None]*A,axis=1)<.07);_f=g.F[_k[g.F].all(1)];C=campiona(V,np.r_[_f[:,:3],_f[:,[0,2,3]]],250000);tc=(C-O)@A
E1=np.array([.80,-.60,0]);E1=u_(E1-A*(E1@A));E2=np.cross(A,E1)   # E1: dove si allaccia, sopra e un po' davanti
T0,T1=.096,.217;VANO=.0024
NU,NV=161,61
def giro(t,cr):
    t=min(t,.214);q=C[np.abs(tc-t)<.003]-O;p=np.c_[q@E1,q@E2];h=p[ConvexHull(p).vertices];a=np.linspace(0,2*np.pi,721);d=np.c_[np.cos(a),np.sin(a)];r=(ricampiona(np.r_[h,h[:1]],np.linspace(0,1,900))@d.T).max(0)+cr;r=cv2.GaussianBlur(np.tile(r[:-1],3)[None],(0,0),22)[0][720:1441];dr=np.gradient(np.r_[r[-2:-1],r,r[1:2]])[1:-1]/(a[1]-a[0]);return r[:,None]*d+dr[:,None]*np.c_[-np.sin(a),np.cos(a)]
def foglio():
    R=[]
    for t in np.linspace(T0,T1,NV):
        cr=.0022+SP;p=giro(t,cr);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];j=np.linspace(VANO,s[-1]-VANO,NU);R.append(O+t*A+np.interp(j,s,p[:,0])[:,None]*E1+np.interp(j,s,p[:,1])[:,None]*E2)
    P=np.array(R);P=np.dstack([cv2.GaussianBlur(P[:,:,i],(1,0),1e-6,sigmaY=3,borderType=cv2.BORDER_REFLECT) if 0 else P[:,:,i] for i in range(3)])
    # gli angoli del foglio sono smussati
    for j in range(6):
        k=.0050-np.sqrt(max(.0050**2-max(.0050-j*.00142,0)**2,0))
        for c in(j,NU-1-j):P[:,c]-=A*(np.linspace(1,-1,NV)**9*-k)[:,None]
    N=normali(P);c=P.mean(1,keepdims=True);N*=np.sign((N*(P-c)).sum());r=np.random.default_rng(5);P=P+N*(cv2.GaussianBlur(r.normal(size=(NV,NU)),(0,0),14,sigmaY=9)*.012)[:,:,None];return P,N
FILE=np.linspace(.085,.915,6);OCC=.0095
def dis(S):
    u=S.q.du(S);v=S.q.dv(S);L=S.q.dw(S);d=np.minimum(np.minimum(u,L-u),np.minimum(v,S.q.LVv-v));lungo=np.where(np.minimum(u,L-u)<np.minimum(v,S.q.LVv-v),v,u);so=S.a*0+(d>-.0005)
    S.H+=.55*mm*(1-ls((d-2.2*mm)/(1.0*mm)))*so;punti(S,d-4.6*mm,lungo,4.3,.55,.45,.5,so>0);S.usura+=(.75*np.exp(-(d/(2.2*mm))**2)*so).astype('f')
    for f in FILE:
        for e in(u,L-u):foro(S,np.hypot(e-OCC,v-f*S.q.LVv),1.7)
    S.usura+=(.12*np.clip(S.r(12),0,1.5)).astype('f');S.luce*=np.where(d<-.0005,.45,1);S.luce*=1-.35*ls((.010-v)/.010)
def pezze():
    P,N=foglio();P2,N2=pannello(P,N,SP);q=Pezza('bracciale',P2,'bracciale',CUOIO,1,disegno=dis,righe=scelta(P2.shape[0],8,(1,1)),colonne=scelta(P2.shape[1],5,(1,1)),ruv=.58,verso=N2)
    u0=q.U[:,5:6];v0=q.V[5:6];q.LUu=float(np.median(q.U[:,-6]-q.U[:,5]));q.LVv=float(np.median(q.V[-6]-q.V[5]));cu=q.U-u0;cv=q.V-v0
    wl=np.repeat((q.U[:,-6]-q.U[:,5])[:,None],P2.shape[1],1)
    rem=lambda a:(lambda S:cv2.remap(a.astype('f'),(S.a*(a.shape[1]-1)).astype('f'),(S.b*(a.shape[0]-1)).astype('f'),cv2.INTER_LINEAR));q.du,q.dv,q.dw=rem(cu),rem(cv),rem(wl)
    sP=np.linalg.norm(np.diff(P,axis=1),axis=2);U=np.c_[np.zeros(NV),np.cumsum(sP,1)]
    def su(e,f,h):
        """punto sopra il cuoio: e metri dal bordo (segno = lato, 0 = mezzo del vano), f lungo il bracciale"""
        i=f*(NV-1);a=min(int(i),NV-2);w=i-a;L=[]
        for r in(a,a+1):
            s=U[r]
            g_=lambda M,x:np.array([np.interp(x,s,M[r][:,k]) for k in range(3)])
            if abs(e)>=VANO:x=abs(e)-VANO;x=x if e>0 else s[-1]-x;p,n=g_(P,x),u_(g_(N,x))
            else:p0,n0,p1,n1=P[r][-1],N[r][-1],P[r][0],N[r][0];k=(e+VANO)/(2*VANO);p,n=p0*(1-k)+p1*k,u_(n0*(1-k)+n1*k)
            L.append(p+n*h)
        return L[0]*(1-w)+L[1]*w
    r=.0014;o=OCC+VANO;pz=[q];lun=T1-T0
    def laccio(pt,nome,n=17):return Pezza(nome,cordone(curva([su(*p) for p in pt],n),r,6),'bracciale',LACCIO,6,disegno=corda,passo=(1,1),ruv=.7,scala=1.0)
    df=.0030/lun
    for j in range(5):
        a,b=FILE[j],FILE[j+1]
        for sg,h in((1,.0013),(-1,.0036)):
            if j%2:h=.0049-h
            pz.append(laccio([(sg*o,a,-.0022),(sg*(o-.0016),a+df*.6,.0010),(sg*o*.5,a+(b-a)*.27,.0013+.3*(h-.0013)),(0,(a+b)/2,h),(-sg*o*.5,a+(b-a)*.73,.0013+.3*(h-.0013)),(-sg*(o-.0016),b-df*.6,.0010),(-sg*o,b,-.0022)],f'x{j}{sg}'))
    f=FILE[-1];pz.append(laccio([(o,f,-.0022),(o-.002,f,.0011),(0,f,.0016),(-o+.002,f,.0011),(-o,f,-.0022)],'barra',9))
    # in alto il laccio e' annodato: nodo piatto e due capi corti
    f=FILE[0];nodo=[(.0035,f-df*.9,.0016),(-.0032,f-df*.3,.0030),(-.0030,f+df*.7,.0045),(.0030,f+df*.5,.0052),(.0034,f-df*.5,.0040),(-.0018,f-df*1.0,.0024)]
    pz.append(laccio([(o,f,-.0022),(o-.002,f,.0011),(.0035,f,.0022),(-.0035,f,.0024),(-o+.002,f,.0011),(-o,f,-.0022)],'barra2',10));pz.append(laccio(nodo,'nodo',18))
    for sg in(1,-1):pz.append(laccio([(sg*.0015,f,.0034),(sg*.0050,f+df*.9,.0042),(sg*.0062,f+df*3.0,.0016),(sg*.0050,f+df*5.6,.0014)],f'capo{sg}',9))
    return pz
def corda(S):
    """laccio di cuoio tondo, appena ritorto"""
    S.H+=(1.2e-4*np.sin(S.a*2*np.pi*2+S.V/.0022)).astype('f');S.usura+=(.35*np.sin(S.a*2*np.pi*2+S.V/.0022)*.5+.12*S.r(3)).astype('f')
