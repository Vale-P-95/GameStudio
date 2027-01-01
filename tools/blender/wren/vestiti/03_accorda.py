"""Ogni piega lavora nella sua zona (anca sopra, ginocchio sotto; spalla sopra, gomito sotto), poi le forme si correggono insieme su pose singole e combinate finche' la pelle non buca. 03_accorda.py <capo> -> ve/<capo>_forme.npz"""
from capo import *;import time
n=sys.argv[1];giri=int(sys.argv[2]) if len(sys.argv)>2 else 14;c=Capo(n,crudo=True);ca=n=='calzoni';fa_=n=='farsetto';gia=n=='giacca';X=c.X
if ca:
    alto=ls((X[:,2]-.64)/.14);m={'anca':alto,'ginocchio':1-alto}
else:
    l=np.c_[np.abs(X[:,0]),X[:,1:]]@A1-G['gomito']@A1;giu=ls((l+.17)/.10)*ls((c.W[:,col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid')].sum(1)-.35)/.4);giu=giu*(not fa_);m={'spalla':1-giu,'gomito':giu,'anca':1-giu}
D={k:(d*m[k.split('_')[0]][:,None]).astype('f8') for k,d in c.D.items()};ks=list(D);c.D=D
if not ca:   # l'orlo spinto dalla coscia: onde larghe, non strappi
    Ls=sp.identity(len(X))-.7*lap(c.f,len(X))
    for k in ks:
        for _ in range({'anca':25,'spalla':70 if fa_ else 22 if gia else 9,'gomito':3}[k.split('_')[0]]):D[k]=Ls@D[k]
if gia:   # dove la manica e' arrotolata il cuoio e' doppio e rigido: segue l'avambraccio tutto intero e non si accartoccia nella piega del gomito
    rg=(ls((np.c_[np.abs(X[:,0]),X[:,1:]]@A1-G['gomito']@A1-.022)/.040)*(np.abs(X[:,0])>.24))[:,None]
    for k in ks:
        if k.startswith('gomito'):D[k]=D[k]*(1-rg)
def spallina(n):   # la spallina imbottita non si accartoccia: lo spostamento arriva dai bordi e si distende
    zs=(ls((np.abs(X[:,0])-.07)/.04)*ls((X[:,2]-1.31)/.06))[:,None]
    for k in ks:
        if k.startswith('spalla'):
            for _ in range(n):D[k]=D[k]+zs*(Ls@D[k]-D[k])
if fa_:spallina(300)
def ascella(giri_):   # all'ascella la stoffa si piega su se stessa: lì le forme restano larghe, senza facce rovesciate
    if ca:return
    a=ls((1.6 if fa_ else 1.75)-np.linalg.norm(ab_-[.168,.055,1.275 if fa_ else 1.292],axis=1)/.065)[:,None]
    for k in ks:
        if k.startswith('spalla'):
            for _ in range(giri_):D[k]=D[k]+a*(Ls@D[k]-D[k])
    fo=ls((1.20-X[:,2])/.14)[:,None]   # in basso le braccia sollevano la camicia tutta insieme: niente grinze che sembrano strappi
    for k in ks:
        for _ in range({'anca':10,'spalla':110,'gomito':0}[k.split('_')[0]]):D[k]=D[k]+fo*(Ls@D[k]-D[k])
ab_=np.c_[np.abs(X[:,0]),X[:,1:]];ascella(40)
an=ancora(X,norm(X,c.f));mar=3.0 if ca else 10.-6.*cavo(X) if gia else 2.5+1.8*ls((X[:,2]-1.43)/.03)
def pose_di(k):p=pose.di_forma(k);return p,p
un=lambda *a:{k:v for d in a for k,v in d.items()};rng=np.random.default_rng(5);C=[(k,pose_di(k)) for k in ks]+list(pose.P.items())
for q in range(16):
    if ca:z=lambda:un(anca(rng.uniform(-20,115),rng.uniform(0,18)),ginocchio(rng.uniform(5,138)))
    else:
        nn=list(SPALLE)
        def z():
            a,b=rng.choice(len(nn),2);t=rng.uniform(.2,.8);return un(spalla(u(np.array(SPALLE[nn[a]])*t+np.array(SPALLE[nn[b]])*(1-t)+1e-3)),gomito(rng.uniform(10,130)),anca(rng.uniform(0,100)))
    C.append((f'mista{q}',(z(),z())))
class Sotto:   # il farsetto poggia sui calzoni; vicino al giro manica deve lasciare passare anche la camicia, che li' si vede
    def __init__(s):s.c=[Capo('camicia'),Capo('calzoni')];s.X=np.r_[s.c[0].X,s.c[1].X];s.f=np.r_[s.c[0].f,s.c[1].f+len(s.c[0].X)]
    def posa(s,a,b):return np.r_[s.c[0].posa(a,b),s.c[1].posa(a,b)]
L=sp.identity(len(X))-lap(c.f,len(X));sub=iu[braccio[iu]<.3] if ca else iu[braccio[iu]<np.interp(V[iu,2],[1.27,1.35],[.3,.9])] if fa_ else iu;Sg=1 if (norm(V,F)*n_).sum()>0 else -1;dati={}
CZ=None if ca else Sotto() if fa_ else Capo('farsetto') if gia else Capo('calzoni')   # la camicia si appoggia anche ai calzoni veri, posa per posa
bas=X[:,2]<1.07
if not ca:SC=1 if (norm(CZ.X,CZ.f)*n_[ancora(CZ.X,norm(CZ.X,CZ.f))]).sum()>0 else -1
if fa_:
    e_,ie_=lati(c.f);bo_=np.unique(e_[np.bincount(ie_.ravel())==1]);bo_=bo_[(X[bo_,2]>1.0)&(np.abs(X[bo_,0])>.10)];vicino=cKDTree(X[bo_]).query(X)[0]<.045
ve=np.isin(np.arange(len(X)),np.where((X[:,2]<1.03)|(vicino if fa_ else False))[0])
if gia:dz_,iz_=cKDTree(CZ.X).query(X);orlo_=np.isin(np.arange(len(CZ.X)),orlo_di(CZ.f));ve=(dz_<.05)&~orlo_[iz_]   # la giacca poggia sul farsetto dappertutto, posa per posa
luc=.0045 if fa_ else .0070 if gia else .0065
W_=sp.csr_matrix(c.W)
for no,(a,b) in C:
    Vp=g.posa(a,b);A=ossa(a,b);M=(W_@A.reshape(len(B),12)).reshape(-1,3,4);wL={str(k):w for k,w in g.attiva(a).items() if str(k) in D and abs(w)>.02};wR={str(k):w for k,w in g.attiva(b).items() if str(k) in D and abs(w)>.02};Cp=None
    if not ca:q=CZ.posa(a,b);Cp=(q,norm(q,CZ.f)*SC,cKDTree(q))
    dati[no]=(Cp,Vp,norm(Vp,F)*Sg,cKDTree(Vp[sub]),M,wL,wR)
la=c.lato[:,None];ra=V[an]
def valuta(no,corr=True):
    Cp,Vp,Np,T,M,wL,wR=dati[no];x=X+sum((w*D[k]*la for k,w in wL.items()),np.zeros_like(X))+sum((w*D[k]*(1-la) for k,w in wR.items()),np.zeros_like(X));y=np.einsum('vij,vj->vi',M[:,:,:3],x)+M[:,:,3]
    d,i=T.query(y,k=10,workers=4);i=sub[i];o=np.linalg.norm(V[i]-ra[:,None],axis=2)<.11;j=o.argmax(1);r=np.arange(len(y));i=i[r,j];s=((y-Vp[i])*Np[i]).sum(1);s=np.where(o[r,j],s,.05)
    buca=np.maximum(mar*1e-3-s,0);buca=np.where(s<(-.03 if ca else -.012 if fa_ else -.012-.038*cavo(X)),0,np.minimum(buca,.006));Nq=Np[i].copy();s2=np.full(len(y),.05)
    if Cp:
        b_=np.where(ve)[0];d,h=Cp[2].query(y[b_],k=14,workers=4);o=np.linalg.norm(CZ.X[h]-X[b_][:,None],axis=2)<.09;jj=o.argmax(1);r=np.arange(len(b_));h=h[r,jj];ss=((y[b_]-Cp[0][h])*Cp[1][h]).sum(1);ok=o[r,jj]&(d[r,jj]<.06)&(~orlo_[h] if gia else True);s2[b_]=np.where(ok,ss,.05);p2=np.where(ok&(ss>-.05),np.clip(luc-ss,0,.011),0);m2=p2>buca[b_];buca[b_[m2]]=p2[m2];Nq[b_[m2]]=Cp[1][h[m2]]
    if corr and buca.max()>2e-4:
        q=Nq*buca[:,None];qs=q
        for _ in range(22 if fa_ else 12 if gia else 6):qs=L@qs;e=(qs*Nq).sum(1);qs=qs+Nq*np.maximum(buca-e,0)[:,None]
        qs=torna(M[:,:,:3],qs)
        for ww,l_ in((wL,la),(wR,1-la)):
            t=sum(w*w for w in ww.values())
            if t>.03:
                for k,w in ww.items():D[k]+=qs*l_*min(w/t,1.)*m[k.split('_')[0]][:,None]**.25
    return (s*1e3<0).mean()*100,(s*1e3).min(),(s*1e3<-2).mean()*100,(s2<0).mean()*100
if not ca:   # dove la camicia ricalca il corpo: fianco, dorsali, ascella e sopra la spalla; non davanti al petto e lungo la schiena, dove la stoffa tesa fa ponte, ne' vicino agli orli
    e1,ie1=lati(c.f);b1=np.unique(e1[np.bincount(ie1.ravel())==1]);b2=b1[(X[b1,2]>1.30)|(X[b1,2]<1)] if fa_ else b1;ax_=np.abs(X[:,0]);bw=c.W[:,col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid')].sum(1);b0=np.interp(X[:,2],[1.36,1.42],[.085,.05])
    ZA=ls((X[:,2]-1.03)/.14)*(1-ls((ab_@A1-G['gomito']@A1+.19)/.10)*ls((bw-.5)/.3))*ls((ax_-b0)/.055)*ls((cKDTree(X[b2]).query(X)[0]-.012)/.03);ZL=ZA*ls((cKDTree(X[b1]).query(X)[0]-.004)/.02)   # il giro manica del farsetto accosta anche lui, ma il bordo non si leviga: si ritirerebbe
lmin=.009 if fa_ else .014-.0095*cavo(X) if gia else .004-.001*cavo(X)
def aderisci(no,giri_=24,leviga=.35):
    """la stoffa attillata segue la pelle anche dove a riposo fa da ponte (ascella, dorsali): nella posa si tira verso il corpo fino alla luce che ha a riposo, si distende e si riporta nelle forme"""
    Cp,Vp,Np,T,M,wL,wR=dati[no]
    if not any(k.startswith('spalla') for k in (*wL,*wR)):return
    x=X+sum((w*D[k]*la for k,w in wL.items()),np.zeros_like(X))+sum((w*D[k]*(1-la) for k,w in wR.items()),np.zeros_like(X));y=np.einsum('vij,vj->vi',M[:,:,:3],x)+M[:,:,3];q=y.copy();za=ZL[:,None]
    for h in range(giri_):
        q=q+za*leviga*(L@q-q)
        d,i=T.query(q,k=8,workers=4);i=sub[i];o=np.linalg.norm(V[i]-ra[:,None],axis=2)<.16;j=o.argmax(1);r=np.arange(len(q));i=i[r,j];ok=o[r,j];s=((q-Vp[i])*Np[i]).sum(1)
        q=q-(ok*np.where(s>luceZ,.6*(s-luceZ),(ZA>0)*np.maximum(s-lmin,-.006)*(s<lmin)))[:,None]*Np[i]
    e=q-y
    for _ in range(12 if fa_ else 0):e=L@e   # si liscia lo spostamento, non la maglia: il bordo del giro manica resta una linea continua
    e=torna(M[:,:,:3],e)
    for ww,l_ in((wL,la),(wR,1-la)):
        sp_={k:w for k,w in ww.items() if k.startswith('spalla')};t=sum(w*w for w in sp_.values())
        if t>.03:
            for k,w in sp_.items():D[k]+=e*l_*min(w/t,1.)
    return s
d_,i_=cKDTree(V[sub]).query(X,k=8);luce0=np.clip(((X-V[sub[i_[:,0]]])*(norm(V,F)*Sg)[sub[i_[:,0]]]).sum(1),.010 if fa_ else .016 if gia else .005,.016 if fa_ else .036 if gia else .009);luce0=luce0 if fa_ else np.minimum(luce0,np.where(cavo(X)>0,luce0*(1-cavo(X))+(.0065 if gia else .0045)*cavo(X),luce0));luceZ=luce0+.045*(1-ZA)   # fuori zona la soglia cresce piano: con una maschera sullo spostamento i giri ripetuti farebbero uno scalino
t0=time.time()
if os.environ.get('RIPRENDI'):D.update({k:v.astype('f8') for k,v in np.load(f've/{n}_forme.npz').items()});giri=0   # solo l'ultima parte, dalle forme gia' accordate
for gi in range(giri):
    r=[valuta(no) for no,_ in C];print(gi,'media punti sotto la pelle %',np.mean([a[0] for a in r]).round(3),'peggiore %',max(a[0] for a in r).round(2),'s',round(time.time()-t0),flush=True)
ascella(12)
if fa_:   # le spinte ripetute increspano la spalla: si distende, poi pochi giri leggeri
    for _ in range(3):
        for k in ks:
            if k.startswith('spalla'):
                for _ in range(45):D[k]=Ls@D[k]
        spallina(80)
        for no,_ in C:valuta(no)
if not ca:
    for gi in range(4):
        for no,_ in C:aderisci(no)
        for no,_ in C:valuta(no)
    li=(ls((X[:,2]-1.03)/.14)*(1-ls((bw-.5)/.3))*ls(cKDTree(X[b1]).query(X)[0]/.03)*(1-.9*ls(1.9-np.linalg.norm(ab_-[.168,.03,1.275],axis=1)/.07)))[:,None]   # sul busto resta la curva del corpo, non il rilievo minuto della pelle
    for h in range(2):
        for k in ks:
            if k.startswith('spalla'):
                for _ in range(14):D[k]=D[k]+li*(Ls@D[k]-D[k])
        for no,_ in C:valuta(no)
    fo=ls((1.14-X[:,2])/.08)[:,None]   # l'orlo, spinto ogni volta dai calzoni, si increspa
    for k in ks:
        if not k.startswith('gomito'):
            for _ in range(12):D[k]=D[k]+fo*(Ls@D[k]-D[k])
if not ca:   # alzare una gamba non muove le spalle: nella caduta camicia e farsetto scivolavano un po' e a gamba alzata il giro manica si apriva
    for k in ks:
        if k.startswith('anca'):D[k]=D[k]*(1-ls((X[:,2]-1.16)/.16))[:,None]
if fa_:   # il bordo del giro manica: la spinta punto per punto lo seghetta, si liscia lungo il bordo e si accompagna la stoffa vicina
    eb=e1[np.bincount(ie1.ravel())==1];eb=eb[(X[eb[:,0],2]>1.0)&(np.hypot(X[eb[:,0],0],X[eb[:,0],1]-.035)>.11)];nb=np.unique(eb);dv,vi_=cKDTree(X[nb]).query(X);vi_=nb[vi_];pe=(1-ls(dv/.022))[:,None]
    Bo=sp.coo_matrix((np.ones(len(eb)*2),(np.r_[eb[:,0],eb[:,1]],np.r_[eb[:,1],eb[:,0]])),shape=(len(X),)*2).tocsr();Bo.data[:]=1;gr_=np.asarray(Bo.sum(1)).ravel();Bo=sp.diags(1/np.maximum(gr_,1))@Bo
    for k in ks:
        if k.startswith('spalla'):
            b_=D[k].copy()
            for _ in range(60):b_[nb]=.5*b_[nb]+.5*(Bo@b_)[nb]
            D[k]=D[k]+pe*(b_-D[k])[vi_]
if fa_ and os.path.exists('ve/camicia_forme.npz'):   # a braccia aperte la manica saliva sopra il bordo del farsetto e lo faceva sembrare strappato: vicino al bordo il farsetto sta sempre 8 mm sopra la camicia (3-4 se li prendono spessori e cuciture)
    from capo import Capo
    cm=Capo('camicia');nc=norm(cm.X,cm.f);vc=np.sign(((cm.X-[0,0,1.2])*nc)[np.abs(cm.X[:,0])<.2].sum());vn=dv<.045;pv=(1-ls((dv-.012)/.032));bi=np.where(vn)[0]
    for h in range(8):
        for no,(a_,b_) in C:
            Cp,Vp,Np,T,M,wL,wR=dati[no]
            if not any(k.startswith('spalla') for k in (*wL,*wR)):continue
            x=X+sum((w*D[k]*la for k,w in wL.items()),np.zeros_like(X))+sum((w*D[k]*(1-la) for k,w in wR.items()),np.zeros_like(X));y=np.einsum('vij,vj->vi',M[:,:,:3],x)+M[:,:,3];yc=cm.posa(a_,b_);Nc=norm(yc,cm.f)*vc
            d,i=cKDTree(yc).query(y[bi],k=10);o=np.linalg.norm(cm.X[i]-X[bi][:,None],axis=2)<.06;j=o.argmax(1);r=np.arange(len(bi));i=i[r,j];s=((y[bi]-yc[i])*Nc[i]).sum(1);p_=np.zeros(len(X));p_[bi]=np.where(o[r,j]&(d[r,j]<.04)&(s>-.03),np.clip(.008-s,0,.006),0);p_*=pv
            if h==7:print('bordo sotto la camicia',no,int((s<0).sum()),flush=True)
            Nq=np.zeros_like(X);Nq[bi]=Nc[i];q=Nq*p_[:,None];e=q
            for _ in range(10):
                e=L@e;e[nb]=.5*e[nb]+.5*(Bo@e)[nb];e=e+Nq*np.maximum(p_*.8-(e*Nq).sum(1),0)[:,None]*(h<6)
            e=torna(M[:,:,:3],e)
            for ww,l_ in((wL,la),(wR,1-la)):
                sp_={k:w for k,w in ww.items() if k.startswith('spalla')};t=sum(w*w for w in sp_.values())
                if t>.03:
                    for k,w in sp_.items():D[k]+=e*l_*min(w/t,1.)
if gia:   # davanti alla spalla la pelle fa una piega secca: il cuoio, spesso, ci passa sopra con una conca larga
    zs=(ls((np.abs(X[:,0])-.075)/.04)*ls((X[:,2]-1.27)/.05)*ls((.07-X[:,1])/.05)*(1-ls((bw-.75)/.25)))[:,None]
    for h in range(3):
        for k in ks:
            if k.startswith('spalla'):
                for _ in range(70):D[k]=D[k]+zs*(Ls@D[k]-D[k])
        if h<2:
            for no,_ in C:valuta(no)
if gia:   # il bordo davanti e l'orlo restano una linea continua anche a braccia alzate: lo spostamento si liscia lungo il bordo e la stoffa vicina lo accompagna
    eb=e1[np.bincount(ie1.ravel())==1];eb=eb[np.abs(X[eb[:,0],0])<.19];nb=np.unique(eb);dv,vi_=cKDTree(X[nb]).query(X);vi_=nb[vi_];pe=(1-ls(dv/.035))[:,None];Bo=sp.coo_matrix((np.ones(len(eb)*2),(np.r_[eb[:,0],eb[:,1]],np.r_[eb[:,1],eb[:,0]])),shape=(len(X),)*2).tocsr();Bo=sp.diags(1/np.maximum(np.asarray(Bo.sum(1)).ravel(),1))@Bo
    for k in ks:
        b_=D[k].copy()
        for _ in range(120):b_[nb]=.5*b_[nb]+.5*(Bo@b_)[nb]
        q=pe*(b_-D[k])[vi_]
        for _ in range(6):q=L@q;q[nb]=(b_-D[k])[nb]
        D[k]=D[k]+q
    # a braccia alzate l'onda viene dalle ossa, non solo dalla forma: si liscia lungo il bordo lo spostamento intero, nella posa, e si riporta nella forma
    for h in range(3):
        for k in ks:
            if not k.startswith('spalla'):continue
            M=dati[k][4];y=np.einsum('vij,vj->vi',M[:,:,:3],X+D[k])+M[:,:,3];b_=(y-X)[nb];B_=Bo[nb][:,nb]
            for _ in range(700):b_=.5*b_+.5*(B_@b_)
            e=np.zeros_like(X);e[nb]=b_-(y-X)[nb];q=ls(1.25-dv/.055)[:,None]*e[vi_]
            for _ in range(25):q=L@q;q[nb]=e[nb]
            D[k]=D[k]+torna(M[:,:,:3],q)
            if h in(0,2):print('bordo',k,'corretto di mm',(np.linalg.norm(e,axis=1).max()*1e3).round(1),flush=True)
        if h<2:
            for no,_ in C:valuta(no)
for no,_ in C:
    a=valuta(no,False)
    if os.environ.get('DOVE')==no:x_=X+sum((w*D[k]*la for k,w in dati[no][5].items()),0*X)+sum((w*D[k]*(1-la) for k,w in dati[no][6].items()),0*X);y_=np.einsum('vij,vj->vi',dati[no][4][:,:,:3],x_)+dati[no][4][:,:,3];i_=sub[dati[no][3].query(y_)[1]];s_=((y_-dati[no][1][i_])*dati[no][2][i_]).sum(1);print('dove',np.c_[X,s_*1e3][s_<-.002].round(3)[:30])
    if no in pose.P or a[2]>.3:print(f'{no:16s} sotto pelle {a[0]:.2f}%  oltre 2 mm {a[2]:.2f}%  minimo {a[1]:.1f} mm  calzoni che bucano {a[3]:.2f}%')
np.savez(f've/{n}_forme.npz',**{k:d.astype('f') for k,d in D.items()})
