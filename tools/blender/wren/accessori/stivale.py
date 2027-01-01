"""Stivale sinistro di Wren attorno al piede e al polpaccio nuovi. Il destro e' il suo specchio. Lancio dalla cartella di lavoro: stivale.py -> ve/stivale.npz (griglie)"""
from pezze import *;from numba import njit;from scipy.spatial import ConvexHull
import gioco;from ossa import G
TERRA=-.010   # il piede scalzo poggia a 0: la suola sta sotto, cosi' Wren e' alto 1,80 con la suola (D-080)
SUOLA,TACCO=.0070,.0190
g=gioco.Gioco();V=g.V;gam=(V[:,0]>.02)&(V[:,2]<.56);
def campiona(V,F,n=500000):
    """punti fitti sulla superficie: i vertici da soli sono troppo radi per le sezioni"""
    r=np.random.default_rng(0);a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);k=r.choice(len(F),n,p=a/a.sum());b=r.dirichlet((1,1,1),n);return np.einsum('nk,nkj->nj',b,V[F[k]])
_f=g.F[gam[g.F].all(1)];V=campiona(V,np.r_[_f[:,:3],_f[:,[0,2,3]]])
NU=128;AN=np.linspace(0,2*np.pi,NU+1)   # 0 = davanti (collo del piede), pi = dietro (tallone, suola)
def soletta(y):
    """quota su cui poggia il piede: tacco dietro, punta che si alza un poco"""
    return TERRA+SUOLA+(TACCO-.002)*ls((y+.030)/.075)+.007*ls((-y-.125)/.07)**1.5
def sezione(o,e1,e2,sp=.0035,cresc=.006):
    """contorno convesso del corpo nel piano (o,e1,e2), allargato di cresc: raggio per ogni angolo da un centro"""
    n=np.cross(e1,e2);d=(V-o)@n;q=V[np.abs(d)<sp];p=np.c_[(q-o)@e1,(q-o)@e2];h=p[ConvexHull(p).vertices];c=.5*(h.min(0)+h.max(0));t=ricampiona(np.r_[h,h[:1]],np.linspace(0,1,721))[:-1]-c
    d_=np.stack([np.sin(AN),np.cos(AN)],1)   # u=0 lungo e2
    r=(t@d_.T).max(0)+cresc   # funzione di supporto
    dr=np.gradient(np.r_[r[-3:-1],r,r[1:3]])[2:-2]/(AN[1]-AN[0]);P=r[:,None]*d_+dr[:,None]*np.stack([np.cos(AN),-np.sin(AN)],1)
    return P+c
def forma(cresc_alto,cresc_cav,cresc_piede):
    """righe dall'alto del gambale alla punta: gambale orizzontale, ventaglio attorno al collo del piede, avampiede"""
    R=[];PV=np.array([-.075,.205]);tipo=[]
    for z in np.arange(.452,PV[1],-.0028):
        a=ls((z-.17)/.16);R.append((np.array([.14,.05,z]),np.array([1.,0,0]),np.array([0,-1.,0]),cresc_cav*(1-a)+cresc_alto*a));tipo.append(z)
    for t in np.linspace(0,np.pi/2,84)[1:]:
        e2=np.array([0,-np.cos(t),np.sin(t)]);o=np.array([.15,PV[0],PV[1]])-e2*.14;a=ls(np.degrees(t)/42);R.append((o,np.array([1.,0,0]),e2,cresc_cav*(1-a)+cresc_piede*a));tipo.append(-np.degrees(t))
    S=[]
    for o,e1,e2,c in R:
        p=sezione(o,e1,e2,cresc=c);S.append(o+p[:,:1]*e1+p[:,1:]*e2)
    S=np.array(S)
    # avampiede: forma da calzolaio, non le dita; parte dal contorno del piede e va alla punta tonda
    Y=np.r_[np.linspace(PV[0],-.150,34)[1:],-.150-(.192-.150)*np.sin(np.linspace(0,np.pi/2,22)[1:])];A=[];q=S[-1];zq=soletta(np.array(PV[0]));h0=q[:,2].max()-zq;w0=np.ptp(q[:,0])/2;c0=q[:,0].min()+w0;y0,yt=-.095,-.192
    for y in Y:
        t=np.clip((y-y0)/(yt-y0),0,1);k=(1-min(t,1)**2.7)**(1/2.3);hw=np.interp(-y,[.075,.095,.19],[w0,.0570,.0545])*k;xc=np.interp(-y,[.075,.095,.14,.19],[c0,.1675,.160,.152]);h=np.interp(-y,[.075,.10,.13,.16,.19],[h0,.0670,.0535,.0450,.0385]);kh=(1-min(t,1)**3.6)**(1/2.3);zi=soletta(np.array(y))
        ca,sa=np.cos(AN),np.sin(AN);cx=np.sign(sa)*np.abs(sa)**np.where(ca>0,.80,.80-.45*ls(-ca/.5))*hw;zz=np.where(ca>0,np.abs(ca)**1.15,-np.abs(ca)**.6*.28);zz=(zz+.28)/1.28*(h+.002)-.002;zz=np.where(zz>.013,.013+(zz-.013)*kh,zz)
        cx=cx-.010*ls((zz-.02)/.05)*k   # il colmo sta verso l'alluce
        A.append(np.stack([xc+cx,np.full(NU+1,y),zi+zz],1))
    A=np.array(A);m=22
    for j in range(m):w=ls(np.array((j+1)/(m+1)));A[j]=A[j]*[w,1,w]+(1-w)*(q*[1,0,1]+[0,0,(A[j,:,2].max()-A[0,:,2].max())]*ls((q[:,2:]-zq)/.05))
    S=np.concatenate([S,A]);tipo=np.r_[tipo,-91-np.arange(len(A))]
    zi=soletta(S[:,:,1]);b=S[:,:,2]<.05;S[:,:,2]=np.where(b,np.maximum(S[:,:,2],zi-.0005),S[:,:,2])
    return S,tipo
def liscia(S,n,righe):
    for _ in range(n):
        q=S.copy();q[1:-1]=.5*S[1:-1]+.25*(S[2:]+S[:-2]);c=np.concatenate([q[:,-2:-1],q[:,:-1],q[:,:1]],1);d=.5*c[:,1:-1]+.25*(c[:,2:]+c[:,:-2]);d=np.concatenate([d,d[:,:1]],1);S=np.where(righe[:,None,None],d,S)
    return S
@njit(cache=True)
def rilassa(x,x0,dentro,rc,lv,lu,ld,mob,giri,kb,rb,mr):
    """cuoio che si accorcia: lunghezze lungo la gamba maggiori dello spazio, giro fisso, piega rigida; non entra nella gamba"""
    h,w=x.shape[0],x.shape[1];v=np.zeros_like(x)
    def lega(a,b,c,d,L,kt,kc):
        dx=x[c,d]-x[a,b];l=np.sqrt((dx*dx).sum())+1e-12;e=l-L;k=(kt if e>0 else kc)*.5*e/l;ma,mb=mob[a],mob[c];s=ma+mb
        if s>0:x[a,b]+=dx*k*2*ma/s;x[c,d]-=dx*k*2*mb/s
    for g in range(giri):
        xp=x.copy();x+=v*.92
        for r in range(6):
            for i in range(h):
                for j in range(w):
                    j1=(j+1)%w
                    lega(i,j,i,j1,lu[i,j],1.,.9)
                    if i+1<h:
                        lega(i,j,i+1,j,lv[i,j],1.,1.);lega(i,j,i+1,j1,ld[i,j,0],.35,.35);lega(i,j1,i+1,j,ld[i,j,1],.35,.35)
                    if i+rb<h:
                        s=0.
                        for q in range(rb):s+=lv[i+q,j]
                        lega(i,j,i+rb,j,s*.965,0.,kb)
                    s=0.
                    for q in range(mr):s+=lu[i,(j+q)%w]
                    lega(i,j,i,(j+mr)%w,s*.955,0.,kb*.6)
            for i in range(h):
                if mob[i]>0:
                    for j in range(w):
                        d=x[i,j]-dentro[i,j];n=rc[i,j];s=(d*n).sum()
                        if s<0:x[i,j]-=s*n
                        d=x[i,j]-x0[i,j];s=(d*n).sum()
                        if s>.0055:x[i,j]-=(s-.0055)*.3*n
        v=x-xp
        for i in range(h):
            for j in range(w):
                l=np.sqrt((v[i,j]**2).sum())
                if l>.002:v[i,j]*=.002/l
    return x
def costruisci():
    S,tipo=forma(.0070,.0240,.0055);fi=tipo>-90;S=liscia(S,10,np.r_[fi[:-8],np.zeros(len(S)-len(fi[:-8]),bool)]);S=liscia(S,4,(tipo<-60)&(tipo>-122))
    b=S[:,:,2]<.05;S[:,:,2]=np.where(b,np.maximum(S[:,:,2],soletta(S[:,:,1])-.0005),S[:,:,2])
    I,_=forma(.0042,.0165,.0042);I=liscia(I,10,fi|True);N=normali(S);c=S.mean(1,keepdims=True);N*=np.sign((N*(S-c)).sum())
    # pieghe: fra mezzo polpaccio e il rinforzo del tallone
    i0=int(np.where(tipo<.285)[0][0]);i1=int(np.where(tipo<-46)[0][0]);X=S[i0:i1,:-1].copy();z=X[:,:,2];lv=np.linalg.norm(np.diff(X,axis=0),axis=2);lu=np.linalg.norm(np.roll(X,-1,1)-X,axis=2);t=np.linspace(0,1,len(lv));ecc=1+.165*ls(t/.50)*ls((1-t)/.16);a0=np.arange(NU)/NU*2*np.pi
    irr=cv2.GaussianBlur(np.tile(np.random.default_rng(5).normal(size=(len(t),NU)),(1,3)),(0,0),11,sigmaY=5)[:,NU:2*NU];irr/=irr.std()   # il cuoio non cede uguale dappertutto: le pieghe non sono anelli
    ecc=ecc[:,None]*(1+(.030*np.sin(a0*2+1.0+9*t[:,None])+.045*irr)*ls(t/.2)[:,None]);ecc=np.maximum(ecc,1);davanti=.5+.5*np.cos(a0);lv=lv*np.where(True,ecc,1);j1=np.roll(np.arange(NU),-1);d0=np.linalg.norm(X[1:][:,j1]-X[:-1],axis=2);d1=np.linalg.norm(X[1:]-X[:-1][:,j1],axis=2);m=.5*(lv/ np.linalg.norm(np.diff(X,axis=0),axis=2));e=m*2;ld=np.stack([np.sqrt(np.maximum(d0**2+(e**2-1)*(lv/e)**2,1e-12)),np.sqrt(np.maximum(d1**2+(e**2-1)*(lv/e)**2,1e-12))],2);lv=np.r_[lv,lv[-1:]]
    rng=np.random.default_rng(11);ru=cv2.GaussianBlur(np.tile(rng.normal(size=(len(X),NU)),(1,3)),(0,0),5,sigmaY=2)[:,NU:2*NU];ru/=ru.std();Nx=N[i0:i1,:-1];mob=np.ones(len(X));mob[:3]=0;mob[-3:]=0;x=X+Nx*(ru*.0022*mob[:,None])[:,:,None]
    x=rilassa(x,X,np.ascontiguousarray(I[i0:i1,:-1]),np.ascontiguousarray(Nx),lv,lu,ld,mob,220,.10,5,7);S2=S.copy();S2[i0:i1,:-1]=x;S2[:,-1]=S2[:,0];S2=liscia(S2,2,np.ones(len(S2),bool))
    # il cuoio montato scende dritto fino alla suola: niente vuoto sotto il bordo
    c=contorno(S2.reshape(-1,3),.016,.0);ct=cKDTree(ricampiona(c,np.linspace(0,1,1500)));q=S2.reshape(-1,3);h=q[:,2]-soletta(q[:,1]);d,i=ct.query(q[:,:2]);S2=(q+np.c_[(ct.data[i]-q[:,:2])*(ls((.018-h)/.012)*ls((.020-d)/.008)*(q[:,2]<.06))[:,None],np.zeros(len(q))]).reshape(S2.shape)
    h=S2[:,:,2]-soletta(S2[:,:,1]);k=(h<.018)&(S2[:,:,2]<.06)&(h>0);S2[:,:,2]-=np.where(k,h*(1-(h/.018)**2)*.85,0)
    print('pieghe mm',np.percentile(((x-X)*Nx).sum(2)*1e3,[2,25,50,75,98]).round(1));np.savez('ve/stivale.npz',S=S,S2=S2,tipo=tipo,i0=i0,i1=i1);return S,S2,tipo
CUOIO=[82,62,49];SCURO=[66,50,40]
def anello(S2,tipo,z):
    """giro orizzontale del gambale a quota z, teso"""
    i=np.interp(-z,-tipo[tipo>0],np.arange((tipo>0).sum()));a=int(i);w=i-a;return S2[a]*(1-w)+S2[min(a+1,len(S2)-1)]*w
def risvolto(S2,tipo):
    """il gambale gira in fuori e scende: un solo pezzo di cuoio, con il suo spessore"""
    ZA,ZB=.446,.362;A=anello(S2,tipo,.425);c=A.mean(0);n=u_((A-c)*[1,1,0]);r=np.random.default_rng(4);on=lambda s,a:np.array(sum(a*np.cos(k*AN+p)/k for k,p in zip((2,3,4,5),r.uniform(0,6.28,4))));o1,o2=on(0,.0013),on(0,.0016)
    pr=[(.0-.0030,.400),(-.0030,.420),(-.0030,.436)]+[(.0025-.0055*np.cos(t),.4405+.0055*np.sin(t)) for t in np.linspace(0,np.pi,9)]+[(.0080+.0075*ls(t)**.8+.0016*np.sin(t*np.pi),.4405-(.4405-ZB)*t) for t in np.linspace(0,1,20)[1:]]
    e,z=pr[-1];pr+=[(e-.0004,z-.0012),(e-.0016,z-.0018),(e-.0028,z-.0010),(e-.0031,z+.002),(e-.0038,z+.014)];P=[]
    for d,z in pr:
        B=anello(S2,tipo,min(z,.445));B=.35*B+.65*(A+(B.mean(0)-c));g_=ls((.44-z)/.06)*(d>.004);P.append(np.c_[(B+n*(d+.0015+o1[:,None]*g_*1.+0))[:,:2],np.full(NU+1,z)+o2*g_])
    return np.array(P),len(pr)
def contorno(P,da,allarga,n=160):
    """orlo della suola visto da sopra"""
    q=P[P[:,2]<soletta(P[:,1])+da];k=4000;o=np.array([.0,-.25]);I=np.zeros((1800,1100),'u1');p=((q[:,:2]-o)*k).round().astype(int);I[p[:,1],p[:,0]]=255;I=cv2.morphologyEx(I,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(161,161)));r=int(2*allarga*k)|1;I=cv2.dilate(I,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r)));c=max(cv2.findContours(I,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float);m=len(c);c=np.stack([cv2.GaussianBlur(np.tile(c[:,i],3)[None],(0,0),22)[0][m:2*m] for i in(0,1)],1)/k+o
    i=np.argmax(c[:,1]);c=np.roll(c,-i,0);c=np.r_[c,c[:1]];c=ricampiona(c,np.linspace(0,1,n+1));a=(c[:-1,0]*c[1:,1]-c[1:,0]*c[:-1,1]).sum();return c if a>0 else c[::-1]
def suola(S2):
    c=contorno(S2.reshape(-1,3),.016,.0042);y=c[:,1];t=u_(np.gradient(np.r_[c[-3:-1],c,c[1:3]],axis=0)[2:-2]);n=np.stack([t[:,1],-t[:,0]],1);me=np.array([0,0]);xs=np.linspace(-.18,.12,40);cx=np.array([.5*(c[np.abs(y-v)<.006,0].min()+c[np.abs(y-v)<.006,0].max()) for v in xs]);asse=np.c_[np.interp(np.clip(y,-.15,.09),xs,cx),np.clip(y,-.15,.09)]
    zt=soletta(y)+.0006;zb=soletta(y)-SUOLA;R=[(-.011,zt+.0010),(-.0012,zt+.0004),(-.0004,zt-.0002),(0,zt-.0012),(0,zt-.0030),(-.0008,zt-.0036),(-.0008,zt-.0042),(-.0001,zt-.0048),(-.0002,zb+.0010),(-.0010,zb),(-.006,zb)];P=[np.c_[c+n*d,z] for d,z in R]
    P+=[np.c_[(c+n*-.006)*(1-w)+asse*w,zb*(1-w)+w*(soletta(asse[:,1])-SUOLA)] for w in(.5,1.)];return np.array(P),c,n
def tacco(c,n):
    """blocco di strati di cuoio inchiodati sotto la suola"""
    YF=.046;k=c[:,1]>YF;i=np.where(k)[0];q=(c+n*-.0012)
    j=np.where(~k)[0];a=q[j[-1]+1:] if k[-1] else q[:0];b=q[:j[0]];arco=np.r_[a,b[1:]];p0,p1=arco[-1],arco[0];fr=np.array([p0*(1-w)+p1*w+[0,.0035*np.sin(w*np.pi)] for w in np.linspace(0,1,22)[1:]]);p=np.r_[arco,fr];p=np.r_[p[:1],p[1:]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    p=ricampiona(p,np.linspace(0,1,97));p[-1]=p[0];m=p.mean(0);z0=TERRA+TACCO-.0010;v=p-m;P=[np.c_[m+v*f,np.full(len(p),z)] for f,z in((.90,z0),(1,z0),(1.0,z0-.004),(1.0,TERRA+.0045),(1.005,TERRA+.0009),(.985,TERRA),(.5,TERRA),(0.,TERRA))];return np.array(P)
# ---------------------------------------------------------------- disegno del cuoio
def dis_tomaia(S):
    x,y,z=S.P[:,:,0],S.P[:,:,1],S.P[:,:,2];a=S.a*2*np.pi;gz=ls((z-.10)/.02)
    y0,z0=S.P0[:,:,1],S.P0[:,:,2];an=np.mod(S.a+.5,1);LU=S.LU   # le cuciture si tracciano sulla forma tesa: le pieghe le portano con se'
    yb,zb_=S.Pb[:,:,1],S.Pb[:,:,2];d1=z_lin(yb)-zb_;yv=.030-.22*(zb_-.02)-.25*np.maximum(.02-zb_,0);d2=(yb-yv)   # l'orlo del piede si traccia sulla forma vera: le pieghe del gambale ci finiscono sotto
    for c0 in(.262,.745):   # cuciture dei due fianchi del gambale
        d=(an-c0-.006*np.sin(z0*16))*LU;dv=d1<-.001;solco(S,d,1.0,.9,dv,.55);S.H+=.35*mm*np.exp(-((np.abs(d)-2.6*mm)/(1.6*mm))**2)*dv
        for r in(-2.9,2.9):punti(S,d-r*mm,S.V,3.6,.5,.35,.40,dv)
    d=(S.a-.5)*LU;dv=d1<-.001;solco(S,d,.9,.9,dv,.5);S.H+=.3*mm*np.exp(-((np.abs(d)-2.4*mm)/(1.5*mm))**2)*dv   # cucitura davanti, al rovescio
    ok=(z0<.16);lembo(S,d1,1.25,ok);l=np.hypot(1,.5)*np.where(y0>.09,S.P0[:,:,0],y0);punti(S,d1-3.0*mm,l,3.8,.5,.4,.45,ok)   # il piede sopra il gambale
    da=(y0<.030);solco(S,d1-12.5*mm,.9,.8,ok&da&(d2<-.0015),.5);punti(S,d1-15.5*mm,l,3.8,.5,.35,.4,ok&da&(d2<-.004))   # listino sul collo del piede
    o2=(d1>.0)&(z0<.09);lembo(S,d2,1.25,o2);punti(S,d2-3.0*mm,z,3.8,.5,.4,.45,o2)   # rinforzo del tallone sopra la tomaia
    d3=np.minimum(S.a,1-S.a);dd=d3*S.LU;solco(S,dd,.9,.8,(d1>0)&(y>.06)&(z>.02),.5)
    # grinze dove il piede piega
    w=np.zeros_like(x);r=S.f.rng
    for k in range(8):   # poche pieghe larghe e morbide, non vene
        yk=-.044-.0100*k+r.normal()*.0015;am=r.uniform(.5,1.2)*np.exp(-((k-3.6)/2.8)**2);c=r.uniform(-.014,.014);la=r.uniform(.026,.050);d=y-yk-1.1*(x-.165-c)**2+.0011*np.sin(x*75+k*2)+.05*(x-.165)*np.sin(k*3.);f=np.exp(-((x-.165-c)/la)**4)*ls((z-.018)/.02);w+=-am*1.0*mm*np.exp(-(d/(2.0*mm))**2)*f+.75*am*mm*np.exp(-((d-4.6*mm)/(3.0*mm))**2)*f
        S.usura-=(.30*am*np.exp(-(d/(1.5*mm))**2)*f).astype('f');S.usura+=(.22*am*np.exp(-((d-4.4*mm)/(2.4*mm))**2)*f).astype('f')
    S.H+=(w*(y<-.02)).astype('f')
    S.usura+=(.75*ls((-y-.155)/.03)*ls((.055-z)/.03)+.5*ls((y-.105)/.02)*ls((.06-z)/.03)).astype('f')
    S.sporco+=(.50*ls((.032-(z-soletta(y)))/.03)+.12*ls((.16-z)/.1)).astype('f');S.luce*=1-.55*np.exp(-np.maximum(z-soletta(y),0)/.004);S.luce*=1-.6*ls((z-.352)/.012)
z_lin=lambda y:np.interp(y,[-.06,-.02,.0,.03,.06,.10,.14],[.137,.122,.108,.087,.078,.081,.084])
def dis_risvolto(n):
    def f(S):
        b=S.b*(n-1);z=S.P[:,:,2];l=S.a*S.LU;fu=b>11;zb=.362;d=np.where(fu&(b<30.5),z-zb,1.);S.H+=.5*mm*(1-ls((d-5*mm)/(1.5*mm)));punti(S,d-6.5*mm,l,4.4,.6,.45,.5,d<.03);S.usura+=(.9*np.exp(-(d/(3.5*mm))**2)+.55*np.exp(-((b-7.5)/2.6)**2)+.10*fu).astype('f')
        q=(S.a-.5)*S.LU;q2=np.where(fu,q+.0*z,1.);solco(S,q2,1.1,.9,fu,.6);S.H+=.5*mm*np.exp(-((np.abs(q2)-2.8*mm)/(1.6*mm))**2);[punti(S,q2-r*mm,z,3.8,.5,.35,.4,fu) for r in(-3.2,3.2)];S.luce*=np.where(b<6,.25+.12*b,1);S.luce*=np.where(b>31.5,.25,1);S.tinta*=np.where(b<5,.6,1.05)[:,:,None]
    return f
def dis_suola(S):
    b=S.b*12;l=S.a*S.LU;k=np.exp(-((b-1.05)/.55)**2)
    d=np.where(b<3,(b-.75)*S.LV/12*0+(S.V-(.0068)),1.);punti(S,d,l,5.0,.75,.5,.6,b<1.6);S.tinta*=np.where(b>8.5,.62,np.where(b>4.6,.86,1.))[:,:,None];S.usura+=(.55*np.exp(-((b-3)/.7)**2)+.25*(b>9)*np.clip(S.r(9),0,1)).astype('f');S.usura-=(.7*np.exp(-((b-5.5)/.5)**2)).astype('f');S.sporco+=(.35+.3*(b>6)).astype('f');S.luce*=np.where(b<.5,.35,np.where(b<1,.35+.65*(b-.5)*2,1));S.luce*=np.where(b>9.5,.6,1);S.H+=(1.2e-4*S.r(6,.4)*(b>2)*(b<9)).astype('f')
def dis_tacco(S):
    b=S.b*7;z=S.P[:,:,2]-TERRA;l=S.a*S.LU;t=z/.0052;d=(t-np.round(t))*.0052;f=(b>1)&(b<4.2);solco(S,d,.45,.5,f&(z>.002),.5);S.tinta*=(1+.10*np.sin(np.floor(t+.5)*2.4))[:,:,None]*.88;S.H+=(1.0e-4*S.r(8,.4)).astype('f');S.usura+=(.5*np.exp(-((b-4)/.35)**2)).astype('f');S.sporco+=(.35+.35*ls((.008-z)/.008)).astype('f');S.tinta*=np.where(b>5,.55,1)[:,:,None]
    for y0 in np.linspace(.060,.115,5):
        for s_ in(-1,1):
            xx=S.P[:,:,0]-(.149+s_*.022*(1-.35*ls((y0-.08)/.035)));r=np.hypot(xx,S.P[:,:,1]-y0)/mm;m_=(b>5)*(1-ls((r-1.3)/.5));S.tinta*=(1-.35*m_)[:,:,None];S.H+=(.3*mm*m_).astype('f')
def pezze():
    z=np.load('ve/stivale.npz');S2,tipo=z['S2'],z['tipo'];i=int(np.where(tipo<.440)[0][0]);gi=lambda a:np.concatenate([a[:,NU//2:-1],a[:,:NU//2+1]],1);T=gi(S2[i:]);T0=gi(z['S'][i:]);tt=tipo[i:];nr=len(T);N=normali(T)
    # righe per il gioco: fitte nelle pieghe, rade sul gambale teso
    r=[];k=0
    while k<nr-1:r.append(k);k+=7 if tt[k]>.35 else 3 if tt[k]>-50 else 5 if tt[k]>-95 else 4 if tt[k]>-125 else 2
    r.append(nr-1);P1,n=risvolto(S2,tipo);P2,c,nn=suola(S2);P3=tacco(c,nn)
    to=Pezza('tomaia',T,'stivali',CUOIO,2,disegno=dis_tomaia,righe=r,passo=(1,3),ruv=.60);to.tre=1;to.P0=T0;m_=NU//2;w=ls((-T[:,:,1]-.155)/.03)*(tt<-60)[:,None];to.U2=(to.U-to.U[:,m_:m_+1])*(1-w)+(T[:,:,0]-.16)*w   # sulla punta il dettaglio si stende dall'alto
    return [to,Pezza('risvolto',P1,'stivali',CUOIO,2,disegno=dis_risvolto(n),righe=np.r_[0,2,3,5,7,9,11,np.arange(14,30,5),30,31,32,33,35],passo=(1,3),ruv=.62,verso=u_(np.gradient(P1,axis=0)@np.diag([0,0,0])+bordo_verso(P1))),Pezza('suola',P2,'stivali',SCURO,2,disegno=dis_suola,righe=[0,1,3,6,8,9,10,12],passo=(1,3),ruv=.7,verso=suola_verso(P2)),Pezza('tacco',P3,'stivali',SCURO,2,disegno=dis_tacco,righe=[1,3,4,5,7],passo=(1,4),ruv=.72,verso=suola_verso(P3))]
def bordo_verso(P):
    """fuori = a sinistra di chi scorre il profilo: dentro il gambale guarda la gamba, fuori guarda il mondo"""
    c=P.mean(1,keepdims=True);r=u_((P-c)*[1,1,0]);t=np.gradient(P,axis=0);d=(t*r).sum(2,keepdims=True);z=t[:,:,2:];return u_(r*-z+np.array([0,0,1.])*d)
def suola_verso(P):
    c=P.mean((0,1));return u_(P-c)
if __name__=='__main__':
    import time;t=time.time();S,S2,tipo=costruisci();print(S.shape,round(time.time()-t,1),'s',S2.reshape(-1,3).min(0).round(3),S2.reshape(-1,3).max(0).round(3))
