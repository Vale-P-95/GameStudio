"""La stoffa cade: 02_cade.py <capo> riposo | <capo> <forma correttiva>... -> ve/<capo>_riposo.npz, ve/pose/<capo>_<forma>.npz"""
from stoffa import *;import pose,time
capo,cosa=sys.argv[1],sys.argv[2:];ca=capo=='calzoni';z=np.load(f've/{capo}_forma.npz');x0,f0=z['v'],z['f'];P,f=suddividi(f0,len(x0));x=P@x0;os.makedirs('ve/pose',exist_ok=True)
AV=u(G['polso']-G['gomito'])
def lungo(p):return np.einsum('ij,j->i',np.c_[np.abs(p[:,0]),p[:,1:]]-G['gomito'],A1)
MA=np.random.default_rng(21);MA=[(u(MA.normal(size=3)*[1,1,1.3])*2*np.pi/MA.uniform(.13,.24),MA.uniform(0,6.3)) for _ in range(7)]
def macchie(m):
    """la stoffa in piu' si raccoglie a chiazze: qualche piega marcata, tratti quasi lisci in mezzo"""
    return np.clip(.75+.62*sum(np.cos(m@k+p) for k,p in MA)/np.sqrt(3.5),.05,2.2)
def allunga(m,d):
    if ca:
        a=np.interp(m[:,2],[.11,.16,.24,.40,.52,.58,.64,.70],[.02,.035,.035,.055,.095,.075,.03,.0])*macchie(m);ax=np.tile([0,0,1.],(len(m),1))
        gi=np.interp(m[:,2],[.98,1.02],[.0,.0])
    else:
        l=lungo(m);br=np.abs(m[:,0])>.20;a=np.where(br,np.interp(l,[-.22,-.14,-.05,.03,.07],[.01,.06,.12,.13,.04])*(.45+.55*macchie(m)),0);ax=A1*np.c_[np.sign(m[:,0]),np.ones(len(m)),np.ones(len(m))]
    c=np.abs((d*ax).sum(1))/np.maximum(np.linalg.norm(d,axis=1),1e-9);return np.sqrt((c*(1+a))**2+1-c**2)
S=Stoffa(x,f,allunga,piega=.9 if ca else .22,margine=.0035 if ca else .003,mu=.45 if ca else .25,larga=.8 if ca else .05,schiaccia=.35 if ca else .9)
an=ancora(x0,norm(x0,f0));W0,K0=trasporta(x0,f0,an)
if not ca:   # l'orlo della camicia pende dal bacino: la coscia lo spinge, non lo trascina
    co=col('DEF-thigh','DEF-glute','DEF-shin','DEF-knee');t_=W0[:,co]*.85;W0[:,co]-=t_;W0[:,B.index('DEF-hips')]+=t_.sum(1)
    ak=[i for i,k in enumerate(NK) if k.startswith('anca')];K0[:,ak]*=.15
Wf=P@W0;anf=ancora(x,norm(x,f))
extra=None
if not ca:   # sotto la vita la camicia sta sopra i calzoni
    c=np.load('ve/calzoni_riposo.npz')['x'];d=cKDTree(c).query(V)[0];extra=np.where((V[:,2]<1.06)&(braccio<.3),np.minimum(d+.003,.030),0);e_=extra.copy();L=sp.identity(len(V))-lap(F,len(V))
    for _ in range(20):extra=np.maximum(L@extra,e_*(V[:,2]<1.03))
Lm=sp.identity(len(x))-.5*lap(f,len(x));S.prepara(x,anf,extra);z_=x[:,2]
if ca:
    sopra=z_>1.0;sotto=z_<.125;stretta=(z_>.395)&(z_<.435);anc=np.where(sopra|sotto|stretta)[0];ka=np.where(sopra[anc],.35,np.where(stretta[anc],.010,.12))   # a meta polpaccio la stringe lo stivale
else:
    l=(np.c_[np.abs(x[:,0]),x[:,1:]]-G['gomito'])@AV;pol=(np.abs(x[:,0])>.24)&(l>.040);col_=z_>1.466;anc=np.where(pol|col_)[0];ka=np.where(pol[anc],.10+.25*ls((l[anc]-.040)/.022),.10)   # sotto il risvolto la manica e' tenuta: se si arriccia lo buca
S.presa=.05 if ca else .08;S.appendi(sopra if ca else z_>1.455)
sub=iu if not ca else iu[braccio[iu]<.3]
t0=time.time()
if cosa==['riposo']:
    # le pieghe nascono gia' con passo, verso e ampiezza della stoffa vera: onde oblique lungo la gamba e la manica, larghe e verticali sul busto
    rng=np.random.default_rng(4);nx=norm(x,f);nx*=np.sign((nx*n_[anf]).sum())
    def onde(asse,passo,obliquo,quante=9):
        r=np.zeros(len(x))
        for _ in range(quante):d=asse+rng.normal(size=(len(x) if 0 else 1,3))*obliquo;d=d/np.linalg.norm(d,axis=1)[:,None];r+=np.cos((x*d).sum(1)*2*np.pi/rng.uniform(*passo)+rng.uniform(0,6.3))
        return r/r.std()
    if ca:
        a=np.interp(z_,[.11,.16,.24,.40,.52,.60,.68,.80,.98,1.02],[0,.0060,.0080,.0100,.0125,.0090,.0030,.0010,.0010,0])*macchie(x)**.6;r=onde(np.array([[0,0,1.]]),(.10,.18),.75)*a+a*.8;tieni=ls((.80-z_)/.10)*.5
    else:
        br=ls((np.abs(x[:,0])-.19)/.05);l_=lungo(x);am=np.interp(l_,[-.25,-.16,-.05,.04,.075],[.0008,.003,.0055,.0055,0]);ab_=np.interp(z_,[.885,1.10,1.25,1.38,1.44],[.0065,.0050,.0030,.0012,0]);ax_=A1*np.c_[np.sign(x[:,0]),np.ones((len(x),2))]
        r=(onde(ax_,(.050,.085),.50)*am+am*.8)*br+(onde(np.array([[1.,.6,.12]]),(.065,.120),.16)*ab_+ab_*.5)*(1-br);tieni=br*.4
    y=S.cade(x+nx*r[:,None],[(V,lambda q:q,x[anc])],anc,ka,None,110,16,sub,tieni=(x,tieni[:,None],Lm))
    if ca:   # lana spessa: via le increspature sotto i 3 cm, piu' forti le pieghe larghe
        q=ls((.80-z_)/.16)[:,None];a=y.copy()
        for _ in range(9):a=Lm@a
        b=a.copy()
        for _ in range(70):b=Lm@b
        y=y*(1-q)+q*(a+.75*(a-b))
        q2=(ls((.075-np.abs(x[:,0]))/.03)*ls((.875-z_)/.03)*ls((z_-.64)/.06))[:,None]   # interno coscia: niente fossette vicino al cavallo
        for _ in range(25):y=y+q2*(Lm@y-y)
        for _ in range(4):
            c=S.contatto(y,V,n_,cKDTree(V[S.sub]));s=((y-c[0])*c[1]).sum(1)-c[2];y-=np.where(c[3]&(s<0),s,0)[:,None]*c[1]
            y=y*(1-.3*q)+.3*q*(Lm@y)
    else:   # via il dente di sega dei quadrati sulle creste
        fe=np.zeros(len(x),bool);fe[anc]=1;fe|=S.bo
        for _ in range(2):y=np.where(fe[:,None],y,Lm@y)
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
