"""Cintura sopra il farsetto: fibbia ad anello con ardiglione, passante, borsa con olivella e due pendenti per il fodero.
Tutto e' scritto in coordinate della cintura: s lungo il giro (0 davanti, + verso la sinistra di Wren), h in altezza, o distanza dal panno."""
from pezze import *;from scipy.spatial import ConvexHull
CUOIO=[65,47,35];BORSA=[79,57,43];FERRO=[128,121,113];LEGNO=[126,92,58];LACCIO=[128,95,64];PENDE=[88,63,47];Z0,HB,SP=1.030,.022,.0034
z_=np.load('ve/farsetto_riposo.npz');FX=z_['x'];_f=z_['f'];_c=FX[_f].mean(1);FP=np.r_[FX,_c,.5*(FX[_f[:,0]]+FX[_f[:,1]]),.5*(FX[_f[:,1]]+FX[_f[:,2]])]
M=1440;_a=np.linspace(0,2*np.pi,M+1);_d=np.c_[np.sin(_a),-np.cos(_a)]
def anello(z):
    p=FP[np.abs(FP[:,2]-z)<.006][:,:2]-[0,.02];r=(p[ConvexHull(p).vertices]@_d.T).max(0);r=cv2.GaussianBlur(np.tile(r[:-1],3)[None],(0,0),40)[0][M:2*M+1]+.0012;dr=np.gradient(np.r_[r[-2:-1],r,r[1:2]])[1:-1]/(_a[1]-_a[0]);return r[:,None]*_d+dr[:,None]*np.c_[np.cos(_a),np.sin(_a)]+[0,.02]
GA,GB=anello(Z0+HB),anello(Z0-HB);GM=(GA+GB)/2;SS=np.r_[0,np.cumsum(np.linalg.norm(np.diff(GM,axis=0),axis=1))];LC=SS[-1]
def q(s,h,o,piatto=None):
    """coordinate della cintura -> mondo. piatto=(centro, quota): il pezzo resta quasi rigido invece di seguire la curva del fianco"""
    s,h,o=np.broadcast_arrays(np.asarray(s,float),h,o);sh=s.shape;s,h,o=s.ravel(),h.ravel(),o.ravel()
    def c(s):
        x=np.mod(s,LC);g=lambda A:np.stack([np.interp(x,SS,A[:,i]) for i in(0,1)],1);n=np.stack([np.interp(x,SS,_d_[:,i]) for i in(0,1)],1);e=(g(GA)-g(GB))/(2*HB);return g(GM),n*(e*n).sum(1)[:,None],n
    m,pe,n=c(s);p=np.c_[m+pe*h[:,None]+n*o[:,None],Z0+h]
    if piatto:
        m,pe,n=c(np.array([piatto[0]]));t=np.array([-n[0,1],n[0,0]]);r=np.c_[m+t*(s-piatto[0])[:,None]+pe*h[:,None]+n*o[:,None],Z0+h];p=p*(1-piatto[1])+r*piatto[1]
    return p.reshape(sh+(3,))
_d_=u_(_d)
def striscia(c,w,sp,nv=9,pi=None,forma=None,lati='udsg',lab=.006,largo='s',n=None):
    """c: linea (s,h,o) della faccia esterna; w: mezza larghezza. largo: in che verso e' larga"""
    c=np.asarray(c,float);n=n or max(4,int(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()/.0022));c=curva(c,n) if len(c)>2 else ricampiona(c,np.linspace(0,1,n));w=np.full(n,w) if forma is None else forma(np.linspace(0,1,n))*w;v=np.linspace(-1,1,nv);e=v[None]*w[:,None]
    P=q(c[:,:1]+e,c[:,1:2],c[:,2:],pi) if largo=='s' else q(c[:,:1],c[:,1:2]+e,c[:,2:],pi);N=normali(P);M_=q(c[:,:1],c[:,1:2],c[:,2:]+.01,pi)-q(c[:,:1],c[:,1:2],c[:,2:],pi);return P,N,M_,c
def bordi(S):
    q_=S.q;u,v=q_.du(S),q_.dv(S);a=np.minimum(u,q_.LUu-u);b=np.minimum(v,q_.LVv-v);return u,v,a,b
def foglio(nome,P,N,sp,pezzo,col,dis,strato=2,passo=(3,2),lab=.006,lati='udsg',ruv=.58,cav=1.):
    P2,N2=pannello(P,N,sp,lab,lati);h,w=P.shape[:2];r=scelta(P2.shape[0],passo[0],('s' in lati,'g' in lati));c=scelta(P2.shape[1],passo[1],('u' in lati,'d' in lati));p=Pezza(nome,P2,pezzo,col,strato,disegno=dis,righe=r,colonne=c,ruv=ruv,verso=N2);p.forza_cav=cav
    i,j=5*('u' in lati),5*('s' in lati);a=p.U-p.U[:,i:i+1];b=p.V-p.V[j:j+1];p.LUu=float(np.median(a[:,i+w-1]));p.LVv=float(np.median(b[j+h-1]));p.Wl=(p.U[:,i+w-1]-p.U[:,i])
    rem=lambda m:(lambda S:cv2.remap(m.astype('f'),(S.a*(m.shape[1]-1)).astype('f'),(S.b*(m.shape[0]-1)).astype('f'),cv2.INTER_LINEAR));p.du,p.dv=rem(a),rem(b);p.dw=rem(np.repeat(p.Wl[:,None],P2.shape[1],1));return p
def orlo(S,pt=4.0,passo=4.2,fine=True,inizio=True):
    """filo di punti lungo il bordo, angoli consumati"""
    u,v=S.q.du(S),S.q.dv(S);L=S.q.dw(S);a=np.minimum(u,L-u);b=np.minimum(v if inizio else v*0+1,S.q.LVv-v if fine else v*0+1);d=np.minimum(a,b);l=np.where(a<b,v,u);so=d>-.0003;punti(S,d-pt*mm,l,passo,.5,.4,.45,so);S.H-=.25*mm*(1-ls((d-.8*mm)/(.9*mm)))*so;S.usura+=(.7*np.exp(-(d/(1.8*mm))**2)*so).astype('f');S.luce*=np.where(so,1,.5);return u,v,d
RA,RW=.0290,.0028;OF=SP+RW   # anello di ferro: raggio del filo e quota del suo centro
CODA=.100
def fibbia_o(s):return np.interp(s,[-.045,-.030,-.015,0,.015,.0265,.036,.046,.072,.084,.101],[0,0,.0008,.0040,.0082,OF+RW+.0004,OF+RW+.0002,.0076,.0074,.0038,.0037])
FORI=[-.011-.026*k for k in range(-2,5)]
def dis_cintura(S):
    s=S.q.s0-S.q.dv(S);u,v,d=orlo(S,3.6,4.4)
    for f in FORI:foro(S,np.hypot(s-f,u-HB),1.9)
    f0=FORI[2];S.H-=(.5*mm*np.exp(-((s-f0-.012)/.006)**2)*np.exp(-((u-HB)/.012)**4)).astype('f')
    for c in(-.0265,):S.usura-=(.35*np.exp(-((s-c)/(2.2*mm))**2)).astype('f');S.usura+=(.5*np.exp(-((s-c-4*mm)/(2.5*mm))**2)).astype('f')   # segno lasciato dal ferro
def dis_semplice(S):orlo(S,3.0,3.8)
def dis_nudo(S):orlo(S,200)
def dis_ferro(S):
    """ferro battuto: martellate larghe, puntini di ruggine, spigoli lucidi"""
    S.H+=(4.5e-5*S.r(1.8)+3e-5*S.r(.6)).astype('f');r=np.clip(S.r(1.4)+.6*S.r(4)-1.15,0,1);S.tinta*=(1+.10*S.r(2.5))[:,:,None];S.tinta=S.tinta*(1-r[:,:,None]*.55)+r[:,:,None]*.55*np.array([1.1,.62,.36]);S.ruv+=(.25*r+.05*S.r(2)).astype('f')
def dis_legno(S):S.H+=(1.2e-4*S.r(.35,4)).astype('f');S.usura+=(.22*S.r(.4,6)+.10*S.r(3)).astype('f')
def ferro(nome,pts,r,k=10,chiuso=False,pi=None,n=48,**a):
    pts=np.asarray(pts,float);P=q(pts[:,0],pts[:,1],pts[:,2],pi);P=P if chiuso else curva(P,n);return Pezza(nome,cordone(P,r,k,chiuso),'fibbie',FERRO,6,disegno=dis_ferro,metallo=.75,ruv=.46,scala=1.5,**a)
def pezze():
    o=[]
    # cinghia: dalla punta della coda, sopra l'anello, giro completo, fino all'anello da sotto
    sf=.0300-LC;s=np.r_[np.linspace(CODA,-.045,67),np.linspace(-.045,sf,int((LC-.075)/.004))[1:]];of=np.where(s>-.045,fibbia_o(s),0)+SP;t=CODA-s;w=np.where(t<.024,HB*(.34+.66*np.sqrt(np.clip(1-(1-np.clip(t/.024,0,1))**1.7,0,1))),HB);v=np.linspace(-1,1,13)
    P=q(s[:,None],v[None]*w[:,None],of[:,None]);N=normali(P);r=q(s[:,None],v[None]*0,of[:,None]+.01)-q(s[:,None],v[None]*0,of[:,None]);N*=np.sign((N*r).sum());p=foglio('cinghia',P,N,SP,'cintura',CUOIO,dis_cintura,1,(3,3));p.s0=CODA;r=p.ir;k=np.r_[r[r<80],r[r>=80][:-4:2],r[-4:]];p.ir=k;p.Nb=normali(p.P[np.ix_(p.ir,p.ic)])*p.f;o.append(p)
    c=[(.078,0,.0070),(.060,0,.0071),(.042,0,.0074),(.033,0,OF+RW+.0030),(.0265,0,OF+RW+SP*.9),(.0215,0,OF+RW*.6),(.0222,0,OF-RW*.6),(.028,0,SP)]
    P,N,M_,_=striscia(c,HB-.0006,.0030,9,largo='h');N*=np.sign((N*M_)[:12].sum());o.append(foglio('ripiego',P,N,.0028,'cintura',CUOIO,dis_semplice,1,(3,4)))
    a=np.linspace(0,2*np.pi,57)[:-1];o.append(ferro('anello',np.c_[RA*np.cos(a)*.985,RA*np.sin(a),OF+0*a],RW,10,True))
    o.append(ferro('ardiglione',[(.0262,0,OF+RW+.0016),(.0225,0,OF),(.012,0,.0050),(0,0,.0047),(-.0085,0,.0054),(-.0140,0,.0090),(-.020,0,OF+RW+.0024),(-.0285,0,OF+RW+.0019),(-.0335,0,OF+RW-.0002)],np.interp(np.linspace(0,1,26),[0,.3,.85,1],[.0019,.0021,.0021,.0015]),8,n=26))
    def giro_(s0,w,alto,sotto,nome,dis=dis_semplice,sp=.0022,pezzo='cintura',dietro=-.0004):
        """fascetta chiusa attorno alla cinghia"""
        b=HB+.0016;c=[(s0,-b+.010,dietro),(s0,-b,dietro+.0004),(s0,-b-.0016,alto*.5),(s0,-b+.0004,alto-.0006),(s0,-b*.5,alto),(s0,0,alto),(s0,b*.5,alto),(s0,b-.0004,alto-.0006),(s0,b+.0016,alto*.5),(s0,b,dietro+.0004),(s0,b-.010,dietro)];P,N,M_,_=striscia(c,w,sp,7,n=44);N*=np.sign((N*M_)[14:30].sum());return foglio(nome,P,N,sp,pezzo,CUOIO,dis,1,(3,3),.003)
    o.append(giro_(.0500,.0058,.0076+SP+.0026,0,'passante',lambda S:orlo(S,2.2,3.6)))
    for i,s0 in enumerate((.1235,.1600)):   # pendenti per il fodero: staffa, anello di ferro, linguetta
        al=SP+.0028;b=HB+.0016;c=[(s0,b-.012,-.0004),(s0,b,0),(s0,b+.0016,al*.5),(s0,b-.0004,al-.0005),(s0,b*.5,al),(s0,0,al),(s0,-b*.6,al),(s0,-b-.002,al),(s0,-b-.0090,al+.0006),(s0,-b-.0125,al-.0018),(s0,-b-.0095,al-.0044),(s0,-b-.002,al-.0052)]
        fo=lambda t:np.interp(t,[0,.60,.74,.84,1],[1,1,.74,.60,.66]);P,N,M_,cc=striscia(c,.0115,.0026,7,forma=fo,n=60);N*=np.sign((N*M_)[16:36].sum())
        def dst(S,sp=.0026):
            u,v,d=orlo(S,2.6,3.6);vv=v-.0745;[punti(S,vv-k*mm,u,3.2,.6,.5,.5,(u>.003)&(u<.020)) for k in(-2.2,2.2)]
        o.append(foglio(f'staffa{i}',P,N,.0026,'cintura',PENDE,dst,1,(3,3),.003));hr=-b-.0170;a=np.linspace(0,2*np.pi,29)[:-1];o.append(ferro(f'campanella{i}',np.c_[s0+.0100*np.sin(a),hr+.0092*np.cos(a),al-.0014+.0006*np.cos(a)],.00165,8,True))
        h1=hr-.0092;c=[(s0,h1-.018,.0001),(s0,h1-.004,.0003),(s0,h1+.0026,al-.0038),(s0,h1+.0036,al-.0008),(s0,h1+.0012,al+.0018),(s0,h1-.006,al+.0030),(s0,h1-.018,.0108),(s0,h1-.050,.0112),(s0,h1-.0800,.0104)]
        fo=lambda t:np.interp(t,[0,.10,.2,.3,.42],[.7,.66,.62,.72,1])*np.where(t>.88,np.sqrt(np.clip(1-((t-.88)/.12)**2,.0,1))*.62+.38,1);P,N,M_,cc=striscia(c,.0145,.0052,9,forma=fo,n=64);N*=np.sign((N*M_)[28:].sum())
        def dli(S):
            u,v,d=orlo(S,2.8,3.8,True,False);[punti(S,v-.0355-k*mm,u,3.2,.6,.5,.5,(u>.004)&(u<.019)) for k in(0,)]
        o.append(foglio(f'linguetta{i}',P,N,.0050,'cintura',PENDE,dli,1,(3,3),.004))
    return o+borsa()
SB=-.1480;PI=(SB,.55);HT=-HB-.0015   # borsa: centro lungo la cintura, quanto resta piatta, quota della bocca
AL=.106
def sacca(b):
    """mezza larghezza e profondita' a b metri sotto la bocca"""
    k=np.clip(b/AL,0,1);w=.0530+.0050*ls(k/.75);d=.022+.021*ls(k/.62)-.004*ls((k-.7)/.3);f=np.clip((b-.078)/(AL-.078),0,1);return w*(1-.30*f**2.0)*(1-f**7)**(1/2.6),d*(1-f**2.2)**(1/2.2)*1.,f
def davanti(a,b):
    w,d,f=sacca(b);x=np.clip(np.abs(a)/np.maximum(w,1e-4),0,.985);return BK+d*(.5+.5*(1-x**4.)**.25)
BK=.0016
def dis_borsa(S):
    """due pareti e un soffietto: cordoncino cucito sullo spigolo davanti"""
    a=S.a*2*np.pi;c=np.minimum(np.abs(S.a-.305),np.abs(S.a-.695))*S.LU;S.H+=(1.3*mm*np.exp(-(c/(1.5*mm))**2)).astype('f');S.usura+=(.6*np.exp(-(c/(1.4*mm))**2)).astype('f');fr=(S.a>.305)&(S.a<.695);punti(S,c-4.2*mm,S.V,4.2,.55,.45,.5,fr);solco(S,c-2.2*mm,.5,.6,fr,.5)
    S.sporco+=(.16*ls((S.b-.6)/.4)).astype('f');S.luce*=1-.75*ls((.30-S.b)/.12)*(S.a>.25)*(S.a<.75);S.usura+=(.3*np.exp(-((S.b-.86)/.08)**2)*fr).astype('f')
def borsa():
    o=[];n=97;a=np.linspace(0,2*np.pi,n);B=np.r_[np.linspace(0,.078,26),.078+(AL-.078)*np.sin(np.linspace(0,np.pi/2,20)[1:])];P=[q(SB+np.linspace(0,0,n),HT+.0,BK+.010,PI)];r=np.random.default_rng(8)
    for b in B:
        w,d,f=sacca(b);ca,sa=-np.cos(a),np.sin(a);x=np.sign(sa)*np.abs(sa)**.5*w;y=np.sign(ca)*np.abs(ca)**.5*d/2;m=ls(b/.02)*(1-f);y=y+np.where(ca>.3,.0016*np.sin(x*55+b*40)*m+.0012*np.sin(b*120+1)*m,0);P.append(q(SB-x,HT-b,BK+d/2+y,PI))
    P=np.array(P);o.append(Pezza('sacca',P,'cintura',BORSA,2,disegno=dis_borsa,passo=(3,3),ruv=.58))
    # patta: dal dietro, sopra la bocca, giu' davanti, orlo tondo
    L=.062;nb=44;t=np.linspace(0,1,nb);prof=np.array([(-.010,BK-.0008),(-.001,BK+.0002),(.0030,BK+.004),(.0036,BK+.011),(.0022,BK+.018),(-.004,0),(-.012,0)]);lun=np.linspace(0,L,34);v=np.linspace(-1,1,29);R=[]
    for h,oo in prof[:5]:R.append(q(SB-v*.0545,HT+h,oo+0*v,PI))
    for b in lun[2:]:
        k=np.clip((b-.034)/(L-.034),0,1);w=(.0552+.0035*ls(b/.05))*(1-k**3.2)**(1/2.6);w=max(w,.024);x=v*w;sol=.0027+.0015*ls((b-.045)/.02)*(1-(v*.9)**2);R.append(q(SB-x,HT-b,davanti(x,np.full(29,b))+sol,PI))
    P=np.array(R);P=np.concatenate([P[:5],P[5:]]);N=normali(P);M_=q(SB-v,HT-.03,.02+0*v,PI)-q(SB-v,HT-.03,.01+0*v,PI);N*=np.sign((N[20]*M_).sum());o.append(foglio('patta',P,N,.0024,'cintura',BORSA,lambda S:orlo(S,4.2,4.3,True,False),2,(3,3),.005))
    F=lambda b,al:(SB,HT-b,float(davanti(np.array([0.]),np.array([b]))[0])+al)   # olivella di legno e la sua asola
    c=[F(.032,.0056),F(.042,.0066),F(.051,.0070),F(.059,.0068),F(.0655,.0052),F(.072,.0036),F(.080,.0030)];P,N,M_,_=striscia(c,.0058,.0020,7,PI,forma=lambda t:np.interp(t,[0,.06,.94,1],[.8,1,1,.7]),n=26);N*=np.sign((N*M_).sum());o.append(foglio('asola',P,N,.0020,'cintura',CUOIO,lambda S:orlo(S,1.9,3.2),1,(3,3),.002))
    ob=F(.0695,.0078);x=np.linspace(-.0145,.0145,16);P=q(SB+x,ob[1]+x*.10,ob[2]+0*x,PI);o.append(Pezza('olivella',cordone(P,.0040*(1-.42*(np.abs(x)/.0145)**2.2),10),'cintura',LEGNO,6,disegno=dis_legno,ruv=.55,scala=1.5))
    a=np.linspace(0,2*np.pi,19)[:-1]
    for e in(-.0012,.0012):P=q(SB+e+0*a,ob[1]+.0052*np.cos(a),ob[2]-.0008+.0054*np.sin(a),PI);o.append(Pezza(f'legaccio{e}',cordone(P,.0011,6,True),'cintura',LACCIO,6,ruv=.7))
    for i,ds in enumerate((-.031,.031)):   # due passanti cuciti dietro la borsa, attorno alla cinghia
        al=SP+.0026;b=HB+.0016;s0=SB+ds;c=[(s0,-b-.016,BK+.0025),(s0,-b-.004,al-.0010),(s0,-b*.7,al),(s0,0,al),(s0,b*.7,al),(s0,b-.0004,al-.0006),(s0,b+.0016,al*.5),(s0,b,0),(s0,b-.010,-.0004)];P,N,M_,_=striscia(c,.0085,.0024,7,n=36);N*=np.sign((N*M_)[:20].sum());o.append(foglio(f'attacco{i}',P,N,.0024,'cintura',BORSA,lambda S:orlo(S,2.6,3.8,False,False),1,(3,3),.003))
    return o
