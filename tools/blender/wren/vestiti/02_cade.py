"""La stoffa cade: 02_cade.py <capo> riposo | <capo> <forma correttiva>... -> ve/<capo>_riposo.npz, ve/pose/<capo>_<forma>.npz"""
from stoffa import *;import pose,time
capo,cosa=sys.argv[1],sys.argv[2:];ca=capo=='calzoni';z=np.load(f've/{capo}_forma.npz');x0,f0=z['v'],z['f'];P,f=suddividi(f0,len(x0));x=P@x0;os.makedirs('ve/pose',exist_ok=True)
AV=u(G['polso']-G['gomito'])
def lungo(p):return np.einsum('ij,j->i',np.c_[np.abs(p[:,0]),p[:,1:]]-G['gomito'],A1)
def allunga(m,d):
    if ca:
        a=np.interp(m[:,2],[.11,.16,.24,.40,.45,.52,.60,.70,.80],[.02,.08,.11,.11,.14,.17,.15,.08,.01]);ax=np.tile([0,0,1.],(len(m),1))
        gi=np.interp(m[:,2],[.98,1.02],[.0,.0])
    else:
        l=lungo(m);br=np.abs(m[:,0])>.20;a=np.where(br,np.interp(l,[-.22,-.14,-.05,.03,.07],[0,.07,.16,.17,.05]),0);ax=A1*np.c_[np.sign(m[:,0]),np.ones(len(m)),np.ones(len(m))]
    c=np.abs((d*ax).sum(1))/np.maximum(np.linalg.norm(d,axis=1),1e-9);return np.sqrt((c*(1+a))**2+1-c**2)
S=Stoffa(x,f,allunga,piega=.22 if ca else .05,margine=.0035 if ca else .003,mu=.45 if ca else .25)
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
    l=(np.c_[np.abs(x[:,0]),x[:,1:]]-G['gomito'])@AV;pol=(np.abs(x[:,0])>.24)&(l>.064);col_=z_>1.466;anc=np.where(pol|col_)[0];ka=np.where(pol[anc],.35,.10)
S.presa=.05 if ca else .08;S.appendi(sopra if ca else z_>1.455)
sub=iu if not ca else iu[braccio[iu]<.3]
t0=time.time()
if cosa==['riposo']:
    rng=np.random.default_rng(4);r=rng.normal(size=(len(x),3));La=sp.identity(len(x))-lap(f,len(x))
    for _ in range(14):r=La@r
    y=S.cade(x+r/r.std()*.0012,[(V,lambda q:q,x[anc])],anc,ka,None,110,16,sub)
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
    for _ in range(2):d=.5*d+.5*(Lm@d)
    np.savez(f've/pose/{capo}_{nome}.npz',y=y,d=d.astype('f'));print(capo,nome,'s',round(time.time()-t0,1),'luce mm',(np.percentile(S.luce,[0,1,50])*1e3).round(1),'scarto max mm',(np.linalg.norm(d,axis=1).max()*1e3).round(0),flush=True)
