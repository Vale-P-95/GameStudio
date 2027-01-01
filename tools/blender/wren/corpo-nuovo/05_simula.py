"""05_simula.py zona posa... : forma della carne per ogni posa (sinistra), scritta in sim/zona_posa.npz"""
import bpy,sys,os,numpy as np,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from carne import *;from ossa import *;import ossa as O
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
z=np.load('vol.npz');V,F=z['v'],z['f'];W=z['W'];import mh;N=mh.carica()['nomi'];pr=lambda *s:W[:,[i for i,b in enumerate(N) if b.startswith(s) and not b.endswith('.R')]].sum(1)
zona=sys.argv[1];E,S,P,A,K,C_=[G[k] for k in('gomito','spalla','polso','anca','ginocchio','caviglia')];a1,a2=u(E-S),u(P-E);av=J0['gomito_avanti'];lat=J0['gomito_asse']
def seg(X,a,b):
    a,b=np.array(a,float),np.array(b,float);t=np.clip((X-a)@(b-a)/((b-a)@(b-a)+1e-12),0,1);return np.linalg.norm(X-a-t[:,None]*(b-a),axis=1)
dis={'gomito':('forearm',),'ginocchio':('shin',),'spalla':('upper_arm','shoulder'),'anca':('thigh',)}
if zona=='gomito':
    reg=lambda X:(((X-S)@a1)>.11)&(((X-P)@a2)<-.02)&(X[:,0]>.19);h=.0075
    vicino=pr('lowerarm','wrist','finger','metac');per=lambda w:{'forearm':w};c0=E
elif zona=='ginocchio':
    reg=lambda X:(X[:,0]>.012)&(X[:,2]>.20)&(X[:,2]<.80);h=.0105;vicino=pr('lowerleg','foot','toe')
elif zona=='spalla':
    reg=lambda X:(X[:,0]>-.012)&(X[:,2]>1.10)&(X[:,2]<1.56)&((((X-E)@a1)<-.03)|(X[:,0]<.2));h=.0125;vicino=pr('upperarm','lowerarm','wrist','finger','metac')
elif zona=='anca':
    reg=lambda X:(X[:,0]>-.010)&(X[:,2]>.62)&(X[:,2]<1.16)&~((X[:,0]>.24)|((X[:,0]>.19)&(X[:,2]>1.0)));h=.0125;vicino=pr('upperleg','lowerleg','foot','toe')
if zona=='polso':
    M3=MAN['f_middle'][0];a3=u(M3-P);reg=lambda X:(((X-P)@a2)>-.085)&(((X-P)@a3)<.06)&(X[:,0]>.33)&(X[:,2]<1.2);h=.005;vicino=pr('wrist','finger','metac')
C=Carne(V,F,reg,h);X=C.X;d=C.d;osso=np.full(len(X),'',object)
def metti(m,b):osso[m&(osso=='')]=b
if zona=='gomito':
    metti((seg(X,S,E-a1*.02)<.012)|(seg(X,E-lat*.026,E+lat*.026)<.009)|(((X-S)@a1)<.125),'DEF-upper_arm.L')
    metti((seg(X,E+a2*.02,P)<.012)|(seg(X,E-av*.024-a2*.008,E-av*.018+a2*.05)<.009)|(((X-P)@a2)>-.035),'DEF-forearm.L')
elif zona=='polso':
    lt=u(np.cross(a2,np.cross(PAL,a2)))
    metti((seg(X,P-a2*.10+PAL*.014,P-a2*.008+PAL*.016)<.007)|(seg(X,P-a2*.10-PAL*.014,P-a2*.010-PAL*.016)<.007)|(((X-P)@a2)<-.075),'DEF-forearm.L')
    hm=np.zeros(len(X),bool)
    for q in('f_index','f_middle','f_ring','f_pinky'):hm|=seg(X,P+a3*.012+(MAN[q][0]-M3)*.35,MAN[q][0])<.006
    metti(hm|(seg(X,P+a3*.010-PAL*.014,P+a3*.010+PAL*.014)<.006)|(((X-P)@a3)>.05),'DEF-hand.L')
elif zona=='ginocchio':
    b1,b2=u(K-A),u(C_-K);metti((seg(X,A,K-b1*.03)<.015)|(seg(X,K-X_*.030,K+X_*.030)<.021)|(X[:,2]>.785),'DEF-thigh.L')
    metti((seg(X,K+b2*.045+[0,-.012,0],C_+[0,-.01,0])<.015)|(seg(X,K+b2*.032-X_*.028,K+b2*.032+X_*.028)<.013)|(seg(X,K+b2*.06+[0,-.036,0],K+b2*.085+[0,-.034,0])<.009)|(X[:,2]<.215),'DEF-shin.L')
    metti(seg(X,K+[-.014,-.050,.022],K+[.014,-.050,.022])<.014,'rotula')
elif zona=='spalla':
    metti((seg(X,S,S+a1*.03)<.023)|(seg(X,S,E)<.013)|((((X-E)@a1)>-.045)&(X[:,0]>.2)),'DEF-upper_arm.L')
    metti((seg(X,G['clavicola']+[.02,-.012,-.004],S+[-.01,-.008,.036])<.009)|(seg(X,S+[-.005,0,.036],(.085,.105,1.40))<.010),'DEF-shoulder.L')
    e_=lambda k,d:float(os.environ.get(k,d));a_=S+a1*.25*np.linalg.norm(E-S)
    metti((seg(X,S+a1*e_('OI',.05),E)<e_('OR',.042)),'DEF-upper_arm.L')      # la massa dei muscoli del braccio gira con l'osso
    metti((d<-e_('TD',.010))&(X[:,0]<e_('TX',.165))&(X[:,2]<e_('TZ',1.34)),'DEF-spine.003')   # il fianco resta al torace: la pelle scorre
    metti((X[:,0]<.008)|(X[:,2]<1.12)|(X[:,2]>1.535)|((d<-.034)&(X[:,0]<.135)&(X[:,2]<1.42)),'DEF-spine.003')
elif zona=='anca':
    b1=u(K-A);metti((seg(X,A,A)<.023)|(seg(X,A,A+[.045,.006,-.022])<.014)|(seg(X,A+[.045,.006,-.022],K)<.016)|(X[:,2]<.645),'DEF-thigh.L')
    metti((X[:,0]<.007)|(X[:,2]>1.13)|((d<-.045)&(X[:,2]>.95))|(seg(X,(.055,.055,.87),(.045,.05,.93))<.014)|(seg(X,(.02,-.045,.925),(.055,-.02,.935))<.010),'DEF-hips')
anc=np.where(osso!='')[0];print(zona,{b:int((osso==b).sum()) for b in set(osso[anc])})
from scipy.spatial import cKDTree
kd,ki=cKDTree(V).query(X,k=24);wv=np.exp(-(kd/.02)**2)+1e-9;wn=(wv*vicino[ki]).sum(1)/wv.sum(1)
L=sum(abs(g).T@abs(g) for g in C.G);L.data[:]=1;L=sp.diags(1/np.asarray(L.sum(1)).ravel())@L
for _ in range(6):wn=L@wn
pelle=(d>-.6*h)
os.makedirs('sim',exist_ok=True)
for nome in sys.argv[2:]:
    t=time.time();
    if zona=='spalla':p=spalla(SPALLE[nome.split('+')[0]],*[float(q) for q in nome.split('+')[1:]])
    elif zona=='anca':q=[float(a) for a in nome.split('+')];p=anca(*q)
    elif zona=='polso':p=polso(float(nome))
    else:p={'gomito':gomito,'ginocchio':ginocchio}[zona](float(nome))
    M=fk(p);b=X[anc].copy();Os=osso[anc]
    for o in set(Os):
        k=Os==o
        if o=='rotula':Rr=rod(X_,np.radians(float(nome))*.66);b[k]=(b[k]-K)@Rr.T+K;continue
        b[k]=b[k]@M[o][0].T+M[o][1]
    # partenza: giro graduale attorno alla giuntura
    jo={'polso':'DEF-hand.L','gomito':'DEF-forearm.L','ginocchio':'DEF-shin.L','spalla':'DEF-upper_arm.L','anca':'DEF-thigh.L'}[zona];ce=G[TE[jo]];ax,an=asse_ang(p[jo]);x=np.stack([rod(ax,an*q)@(y-ce)+ce for q,y in zip(wn,X)])
    if zona=='spalla':
        sh=ls((X[:,0]-.01)/.12)*ls((X[:,2]-1.15)/.25);sh=np.maximum(sh,wn);ax2,an2=asse_ang(p['DEF-shoulder.L']);c2=G['clavicola'];x=np.stack([rod(ax2,an2*q)@(y-c2)+c2 for q,y in zip(sh,x)])
    kw={}
    if zona in('gomito','ginocchio'):
        y=u(G[{'gomito':'polso','ginocchio':'caviglia'}[zona]]-ce);pa=u(ce-(S if zona=='gomito' else A));n=u(-pa-p[jo]@y);li=lambda m:np.where(m&(osso=='')&(d>-.022))[0];pz=((X-ce)@u(pa+y))<0;piani=[(li(pz),ce,n),(li(~pz),ce,-n)]
        kw=dict(piani=piani)
    if zona in('spalla','anca'):
        if not hasattr(C,'spess'):C.spess=np.maximum(-d,-h*.6)*1.;C.spess=np.where(pelle,-d,0)*1.
        # gruppi di pelle che si possono toccare
        g1=np.where(pelle&(osso=='')&(wn>.55))[0];g2=np.where(pelle&(osso=='')&(wn<.45))[0];kw=dict(coppie=(g1,g2))
    x=C.risolvi(anc,b,20,parti=x,giri=int(os.environ.get('GIRI',70)),**kw);Y=V.copy();Y[C.vi]=V[C.vi]+C.P@(x-X);np.savez(f'{os.environ.get("DOVE","sim")}/{zona}_{nome}.npz',d=Y[C.vi],vi=C.vi);print(nome,C.fine,round(time.time()-t,1),flush=True)
