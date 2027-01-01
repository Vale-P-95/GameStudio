"""La stoffa cade: 02_cade.py <capo> riposo | <capo> <forma correttiva>... -> ve/<capo>_riposo.npz, ve/pose/<capo>_<forma>.npz"""
from stoffa import *;import pose,time
capo,cosa=sys.argv[1],sys.argv[2:];ca=capo=='calzoni';fa_=capo=='farsetto';gia=capo=='giacca';z=np.load(f've/{capo}_forma.npz');x0,f0=z['v'],z['f'];P,f=suddividi(f0,len(x0));x=P@x0;os.makedirs('ve/pose',exist_ok=True)
AV=u(G['polso']-G['gomito'])
def lungo(p):return np.einsum('ij,j->i',np.c_[np.abs(p[:,0]),p[:,1:]]-G['gomito'],A1)
MA=np.random.default_rng(21);MA=[(u(MA.normal(size=3)*[1,1,1.3])*2*np.pi/MA.uniform(.13,.24),MA.uniform(0,6.3)) for _ in range(7)]
def macchie(m):
    """la stoffa in piu' si raccoglie a chiazze: qualche piega marcata, tratti quasi lisci in mezzo"""
    return np.clip(.75+.62*sum(np.cos(m@k+p) for k,p in MA)/np.sqrt(3.5),.05,2.2)
def allunga(m,d):
    if ca:
        a=np.interp(m[:,2],[.11,.16,.38,.44,.50,.56,.62,.70,.78],[.01,.02,.045,.11,.135,.095,.045,.018,.0])*macchie(m)**.8;ax=np.tile([0,0,1.],(len(m),1))
        gi=np.interp(m[:,2],[.98,1.02],[.0,.0])
    else:
        l=lungo(m);br=(np.abs(m[:,0])>.20)&(not fa_);a=np.where(br,(np.interp(l,[-.24,-.16,-.08,.0,.05,.09],[.0,.045,.115,.175,.14,.04]) if gia else np.interp(l,[-.22,-.14,-.05,.03,.07],[.0,.012,.05,.06,.03]))*(.45+.55*macchie(m)),0);ax=A1*np.c_[np.sign(m[:,0]),np.ones(len(m)),np.ones(len(m))]
    c=np.abs((d*ax).sum(1))/np.maximum(np.linalg.norm(d,axis=1),1e-9);return np.sqrt((c*(1+a))**2+1-c**2)
S=Stoffa(x,f,allunga,piega=.9 if ca or fa_ else .38 if gia else .22,margine=.0035 if ca else .0075 if gia else .003,mu=.45 if ca or gia else .25,larga=.8 if ca or fa_ else .10 if gia else .05,schiaccia=.35 if ca else .9)
an=ancora(x0,norm(x0,f0));W0,K0=trasporta(x0,f0,an,140 if fa_ else 50 if gia else 25)
if not ca:   # l'orlo della camicia pende dal bacino: la coscia lo spinge, non lo trascina
    co=col('DEF-thigh','DEF-glute','DEF-shin','DEF-knee');t_=W0[:,co]*.85;W0[:,co]-=t_;W0[:,B.index('DEF-hips')]+=t_.sum(1)
    ak=[i for i,k in enumerate(NK) if k.startswith('anca')];K0[:,ak]*=.15
if fa_:   # imbottitura rigida: alla spalla segue il tronco piu' del braccio, che scorre dentro il giro manica
    co=col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid');t_=W0[:,co]*.6;W0[:,co]-=t_;cv=[B.index('DEF-shoulder.L'),B.index('DEF-shoulder.R')];W0[:,cv[0]]+=t_.sum(1)*(x0[:,0]>0);W0[:,cv[1]]+=t_.sum(1)*(x0[:,0]<=0);ak=[i for i,k in enumerate(NK) if k.startswith('spalla')];K0[:,ak]*=.5
if fa_ or gia:   # il gioco tiene quattro ossa per punto: tagliando di netto la quinta, dove cambia l'ordine la stoffa fa un gradino a braccia alzate. Si toglie a tutte il peso della quinta, e il passaggio e' continuo
    W0=np.maximum(W0-np.sort(W0,1)[:,-5][:,None],0);W0/=W0.sum(1)[:,None]
Wf=P@W0;anf=ancora(x,norm(x,f))
extra=None
if not ca:   # sotto la vita la camicia sta sopra i calzoni
    c=sotto_farsetto()[0] if fa_ else sotto_giacca()[0] if gia else np.load('ve/calzoni_riposo.npz')['x'];d=cKDTree(c).query(V)[0];extra=np.where((V[:,2]<(1.50 if fa_ else 1.58 if gia else 1.06))&(braccio<(.6 if gia else .3)),np.minimum(d+(.0045 if fa_ else 0 if gia else .003),.034 if gia else .030),0);e_=extra.copy();L=sp.identity(len(V))-lap(F,len(V))
    if gia:extra=np.maximum(extra,.0050*ls((braccio-.3)/.5))   # la manica resta staccata dal braccio come nel taglio
    for _ in range(20):extra=np.maximum(L@extra,e_*((V[:,2]<(1.47 if fa_ else 1.55 if gia else 1.03))|(gia&(braccio>.3))))
if not(ca or fa_):extra=extra*(1-cavo(V))-(.0030 if gia else .0005)*cavo(V)
Lm=sp.identity(len(x))-.5*lap(f,len(x));S.prepara(x,anf,extra);z_=x[:,2]
if ca:
    sopra=z_>1.0;sotto=z_<.125;stretta=(z_>.36)&(z_<.425);anc=np.where(sopra|sotto|stretta)[0];ka=np.where(sopra[anc],.35,np.where(stretta[anc],.012,.12))   # a meta polpaccio la stringe lo stivale
else:
    l=(np.c_[np.abs(x[:,0]),x[:,1:]]-G['gomito'])@AV;pol=(np.abs(x[:,0])>.24)&(l>(.068 if gia else .040))&(not fa_);nk_=(np.hypot(x[:,0],x[:,1]-.035)<.118)|(not fa_);col_=z_>1.466;anc=np.where(pol|col_)[0];da_=gia&(z_<1.47)&(x[:,1]<.03)&(np.abs(x[:,0])<LG(z_)+.02);anc=np.where(pol|col_|da_)[0];ka=np.where(pol[anc],.10+.25*ls((l[anc]-(.068 if gia else .040))/.022),np.where(da_[anc]&~col_[anc],.03,.10))   # sotto il risvolto la manica e' tenuta: se si arriccia lo buca
S.presa=.05 if ca else .08;S.appendi(sopra if ca else z_>1.455)
sub=iu if not(ca or fa_) else iu[braccio[iu]<(.3 if ca else np.interp(V[iu,2],[1.27,1.35],[.3,.9]))]
t0=time.time()
if cosa==['riposo']:
    # le pieghe nascono gia' con passo, verso e ampiezza della stoffa vera: onde oblique lungo la gamba e la manica, larghe e verticali sul busto
    rng=np.random.default_rng(4);nx=norm(x,f);nx*=np.sign((nx*n_[anf]).sum())
    def onde(asse,passo,obliquo,quante=9):
        r=np.zeros(len(x))
        for _ in range(quante):d=asse+rng.normal(size=(len(x) if 0 else 1,3))*obliquo;d=d/np.linalg.norm(d,axis=1)[:,None];r+=np.cos((x*d).sum(1)*2*np.pi/rng.uniform(*passo)+rng.uniform(0,6.3))
        return r/r.std()
    if ca:
        a=np.interp(z_,[.11,.16,.38,.44,.50,.58,.66,.80,.98,1.02],[0,.002,.004,.0085,.0095,.0070,.0035,.0,.0,0])*macchie(x)**.5;r=onde(np.array([[0,0,1.]]),(.10,.18),.75)*a+a*.8;tieni=ls((.80-z_)/.10)*.5
    else:
        br=ls((np.abs(x[:,0])-.19)/.05);l_=lungo(x);am=np.interp(l_,[-.25,-.16,-.06,.02,.05,.08],[.0,.0022,.0056,.0066,.0050,.0008]) if gia else np.interp(l_,[-.25,-.16,-.05,.04,.075],[.0,.0008,.0022,.0026,0]);ab_=np.interp(z_,[.885,1.10,1.25,1.38,1.44],[.0025,.0022,.0012,.0004,0]);ax_=A1*np.c_[np.sign(x[:,0]),np.ones((len(x),2))]
        if fa_ or gia:ab_=ab_*0
        if fa_:am=am*0
        r=(onde(ax_,(.030,.056) if gia else (.050,.085),.38 if gia else .50)*am+am*.8)*br+(onde(np.array([[1.,.6,.12]]),(.065,.120),.16)*ab_+ab_*.5)*(1-br);tieni=br*.4
    y=S.cade(x+nx*r[:,None],[(V,lambda q:q,x[anc])],anc,ka,None,110,16,sub,tieni=(x,tieni[:,None],Lm))
    if ca:   # lana spessa: via le increspature sotto i 3 cm, piu' forti le pieghe larghe
        q=ls((.80-z_)/.16)[:,None];a=y.copy()
        for _ in range(4):a=Lm@a
        b=a.copy()
        for _ in range(70):b=Lm@b
        y=y*(1-q)+q*(a+.3*(a-b))
        zm=z_+.05*(macchie(x)-.75);q3=(ls((zm-.54)/.20)**1.5*(1-ls((z_-.955)/.035)))[:,None]   # coscia e fianco: lana tesa, quasi liscia come nella tavola
        for _ in range(60):y=y+q3*(Lm@y-y)
        q4=(ls((.105-np.abs(x[:,0]))/.05)*ls((.965-z_)/.05)*ls((z_-.80)/.05)*(x[:,1]<.02))[:,None]   # davanti al cavallo la lana fa ponte: tesa sopra il corpo, non lo ricalca
        for _ in range(12):
            for _ in range(30):y=y+q4*(Lm@y-y)
            c=S.contatto(y,V,n_,cKDTree(V[S.sub]));s=((y-c[0])*c[1]).sum(1)-c[2];o_=np.where(c[3]&(s<0),-s,0);e_=o_.copy();[e_:=np.maximum(Lm@e_,o_) for _ in range(40)];y=y+q4*e_[:,None]*[0,-1,0]
        for _ in range(12):y=y+q4*(Lm@y-y)
        q2=(ls((.075-np.abs(x[:,0]))/.03)*ls((.875-z_)/.03)*ls((z_-.64)/.06))[:,None]   # interno coscia: niente fossette vicino al cavallo
        for _ in range(25):y=y+q2*(Lm@y-y)
        for _ in range(4):
            c=S.contatto(y,V,n_,cKDTree(V[S.sub]));s=((y-c[0])*c[1]).sum(1)-c[2];y-=np.where(c[3]&(s<0),s,0)[:,None]*c[1]
            y=y*(1-.3*q)+.3*q*(Lm@y)
    else:   # via il dente di sega dei quadrati sulle creste
        fe=np.zeros(len(x),bool);fe[anc]=1;fe|=S.bo&((not fa_)|((z_>1.45)&nk_))
        for _ in range(8 if fa_ else 2):y=np.where(fe[:,None],y,Lm@y)   # l'imbottitura non fa grinze fini
        if fa_:
            wk=ls((z_-1.33)/.13)[:,None];y=y*(1-wk)+x*wk   # imbottito: le spalle tengono la forma del taglio. Trattenute solo sopra 1,466 il giro manica fa un dente
            q5=(ls((np.abs(x[:,0])-.11)/.04)*ls((1.275-z_)/.02)*ls((z_-1.17)/.05))[:,None]   # sotto l'ascella il bordo accosta al fianco
            for _ in range(40):y=y+q5*(Lm@y-y)
            b_,m_=sotto_farsetto();Tb=cKDTree(b_)
            for _ in range(4):
                d_,i_=Tb.query(y);s_=((y-b_[i_])*m_[i_]).sum(1);o_=np.where((d_<.03)&(z_<1.44),np.clip(.0060-s_,0,.012),0);e_=o_.copy()
                for _ in range(12):e_=np.maximum(Lm@e_,o_)
                for _ in range(4):e_=Lm@e_
                nf=norm(y,f);nf*=np.sign((nf*n_[anf]).sum());y=y+nf*e_[:,None]
            q7=(ls((z_-1.41)/.03)*(1-ls((z_-1.50)/.03))*~S.bo)[:,None]   # dove comincia la parte tenuta al collo, niente gradino
            for _ in range(40):y=y+q7*(Lm@y-y)
            q6=(ls((z_-.93)/.04)*ls((1.11-z_)/.05))[:,None]   # alla vita, dove sotto finisce la camicia, niente gradino
            for _ in range(45):y=y+q6*(Lm@y-y)
            print('farsetto: luce minima su cio che copre, mm',(s_[d_<.03].min()*1e3).round(1))
    if gia:   # cuoio: il busto tiene la forma del taglio, le maniche fanno le pieghe; mai dentro il farsetto
        bw=Wf[:,col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid')].sum(1);wk=(ls((z_-1.33)/.13)*(1-ls((np.abs(x[:,0])-.245)/.14)))[:,None];y=y*(1-wk)+x*wk;b_,m_=sotto_giacca();bo_=np.isin(np.arange(len(b_)),orlo_di(np.load('ve/farsetto_riposo.npz')['f']));Tb=cKDTree(b_);li=((1-ls((np.abs(x[:,0])-.19)/.05))*~S.bo)[:,None]
        for _ in range(25):y=y+li*(Lm@y-y)
        for _ in range(5):
            d_,i_=Tb.query(y);s_=((y-b_[i_])*m_[i_]).sum(1);o_=np.where((d_<.03)&~bo_[i_],np.clip(.0070-s_,0,.012),0);e_=o_.copy()
            for _ in range(12):e_=np.maximum(Lm@e_,o_)
            for _ in range(4):e_=Lm@e_
            nf=norm(y,f);nf*=np.sign((nf*n_[anf]).sum());y=y+nf*e_[:,None]
            if _<4:   # dove si attacca la manica, davanti e sotto l'ascella, il cuoio fa una conca sola: le pieghe corte a zigzag spezzano la cucitura
                gm=(np.c_[np.abs(x[:,0]),x[:,1:]]-[.200,.05,1.40])@u(np.array([.965,0,-.26]));mk=(np.exp(-(gm/.030)**2)*ls((1.375-z_)/.05)*ls((z_-1.20)/.05)*ls((.075-x[:,1])/.04)*~S.bo)[:,None]
                for _ in range(30):y=y+mk*(Lm@y-y)
        ar=lambda q:np.linalg.norm(np.cross(q[f[:,2]]-q[f[:,0]],q[f[:,3]]-q[f[:,1]]),axis=1)
        for _ in range(6):   # una piega chiusa su se stessa si riapre a braccio teso e sembra un buco: si distende gia' a riposo
            k_=np.unique(f[(ar(y)/ar(x)<.38)&(np.abs(x[f].mean(1)[:,0])>.20)])
            if not len(k_):break
            mk=(1-ls((cKDTree(x[k_]).query(x)[0]-.006)/.022))*~S.bo
            for _ in range(12):y=y+.9*mk[:,None]*(Lm@y-y)
        print('giacca: quadrati chiusi rimasti',int((ar(y)/ar(x)<.3).sum()))
        print('giacca: luce minima sul farsetto, mm',(np.percentile(s_[(d_<.03)&~bo_[i_]],[0,1,50])*1e3).round(1))
    if not(ca or gia):   # sotto il giro manica camicia e farsetto accostano ai dorsali: se il farsetto fa ponte verso il braccio, a braccia aperte sporge come uno spigolo
        zb=ls((np.abs(x[:,0])-.10)/.05)*ls((z_-1.02)/.12)*(1-ls((z_-1.22)/.13))*(1-ls((Wf[:,col('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid')].sum(1)-.15)/.25)*(not fa_));Ts=cKDTree(V[S.sub]);nb=norm(V,F);nb=nb*np.sign((nb*n_).sum())
        for _ in range(30):
            y=y+.35*(zb*~S.bo)[:,None]*(Lm@y-y);d_,i_=Ts.query(y);i_=S.sub[i_];s_=((y-V[i_])*nb[i_]).sum(1);o_=(.012 if fa_ else .006)+.045*(1-zb);y=y-np.where((zb>0)&(s_>o_),.5*(s_-o_),0)[:,None]*nb[i_]
    if fa_ and os.path.exists('ve/camicia_riposo.npz'):   # il bordo del giro manica sta 8 mm sopra la camicia gia' a riposo, altrimenti la manica lo copre a tratti e sembra strappato
        c_=np.load('ve/camicia_riposo.npz');cx,cn=c_['x'],norm(c_['x'],c_['f']);cn=cn*np.sign(((cx-[0,0,1.2])*cn)[np.abs(cx[:,0])<.2].sum());q_=np.sort(np.stack([f,np.roll(f,-1,1)],2).reshape(-1,2),1);u_,k_=np.unique(q_,axis=0,return_counts=True);u_=u_[k_==1]
        u_=u_[(y[u_[:,0],2]>1.0)&(np.hypot(y[u_[:,0],0],y[u_[:,0],1]-.035)>.11)];nb=np.unique(u_);dv=cKDTree(y[nb]).query(y)[0];pv=1-ls((dv-.012)/.035);Ly=sp.identity(len(y))-lap(f,len(y))
        for _ in range(12):
            d_,i_=cKDTree(cx).query(y);s_=((y-cx[i_])*cn[i_]).sum(1);r_=np.where((d_<.03)&(pv>0),np.clip(.008-s_,0,.003),0)*pv;e_=cn[i_]*r_[:,None]
            for _ in range(8):e_=Ly@e_
            y=y+e_
        print('bordo sopra la camicia mm',(np.percentile(s_[nb],[0,5,50])*1e3).round(1))
    np.savez(f've/{capo}_riposo.npz',x=y,f=f,f0=f0,n0=len(x0),W0=W0,K0=K0,P=P.data,Pi=P.indices,Pp=P.indptr,anc=anc,extra=S.extra);print(capo,'riposo s',round(time.time()-t0,1),'moto residuo mm',(S.ultimo.mean()*1e3).round(3),'luce minima mm',(np.percentile(S.luce,[0,1,50])*1e3).round(1));sys.exit()
z=np.load(f've/{capo}_riposo.npz');X=z['x'];Kf=(P@K0.reshape(len(x0),-1)).reshape(len(x),-1,3)
def chiavi(p):
    a=g.attiva(p);return np.array([a.get(k,0) for k in g.K])
for nome in cosa:
    t0=time.time();p=pose.di_forma(nome) if nome not in pose.P else None;pL,pR=(p,p) if p is not None else pose.P[nome];N=60 if not ca and nome.startswith('anca') else 24;mo=[];prec=[np.c_[np.tile(np.eye(3)[None],(len(x),1,1)),np.zeros((len(x),3,1))],np.zeros_like(x)];lato=ls(.5+x[:,0]/.04)[:,None]
    for s in range(1,N+1):
        a,b=frazione(pL,s/N),frazione(pR,s/N);M=np.einsum('vb,bij->vij',Wf,ossa(a,b),optimize=True);k=np.einsum('vkj,k->vj',Kf,chiavi(a))*lato+np.einsum('vkj,k->vj',Kf,chiavi(b))*(1-lato)
        def tra(q,M0=prec[0],k0=prec[1],M=M,k=k):
            r=torna(M0[:,:,:3],q-M0[:,:,3])-k0+k;return np.einsum('vij,vj->vi',M[:,:,:3],r)+M[:,:,3]
        be=np.einsum('vij,vj->vi',M[anc][:,:,:3],X[anc]+k[anc])+M[anc][:,:,3];mo.append((g.posa(a,b),tra,be));prec=[M,k]
    y=S.cade(X,mo,anc,ka,None,45,14,sub);d=torna(M[:,:,:3],y-M[:,:,3]-np.einsum('vij,vj->vi',M[:,:,:3],X))
    for _ in range(9 if ca else 2):d=.5*d+.5*(Lm@d)
    np.savez(f've/pose/{capo}_{nome}.npz',y=y,d=d.astype('f'));print(capo,nome,'s',round(time.time()-t0,1),'luce mm',(np.percentile(S.luce,[0,1,50])*1e3).round(1),'scarto max mm',(np.linalg.norm(d,axis=1).max()*1e3).round(0),flush=True)
