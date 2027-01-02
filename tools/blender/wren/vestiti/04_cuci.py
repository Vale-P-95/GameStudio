"""Capo finito per il gioco: bordi con spessore, risvolti, lacci, UV in pezze come un cartamodello, texture. 04_cuci.py <capo> -> ve/<capo>_gioco.pkl, texture/<capo>_*.png"""
from capo import *;import cv2,bpy,pickle,importlib
from numba import njit
n_c=sys.argv[1];ca=n_c=='calzoni';fa_=n_c=='farsetto';gia=n_c=='giacca';FM=.100 if gia else .082;c=Capo(n_c);z=np.load(f've/{n_c}_forma.npz');Y=z['v'];f0=z['f'];n0=len(Y);X=c.X;f=c.f;R=2048;HO=Y[:,2].min();ZL=np.linspace(1.315,HO+.034,round((1.281-HO)/.0346)+1);rng=np.random.default_rng(2)
AV=u(G['polso']-G['gomito']);ab=lambda p:np.c_[np.abs(p[:,0]),p[:,1:]]
SP=.0026 if ca else .0060 if fa_ else .0030 if gia else .0016;MAT=5 if ca else 3 if fa_ else 0 if gia else 4   # strato del materiale: lana, panno, cuoio, lino
def nor(x):return norm(x,f)*SgN
SgN=1. if (norm(X,f)*n_[ancora(X,norm(X,f))]).sum()>0 else -1.
# --- pezze: fronte e retro, cuciture ai fianchi e sotto le maniche
cen=Y[f0].mean(1)
def centro(p,val,lo,hi,m=40):
    b=np.linspace(lo,hi,m);i=np.clip(np.digitize(val,b),1,m-1);o=np.array([.5*(p[i==k].min()+p[i==k].max()) if (i==k).any() else np.nan for k in range(1,m)]);ok=np.isfinite(o);h=.5*(b[1:]+b[:-1]);o=np.convolve(np.pad(np.interp(h,h[ok],o[ok]),3,'edge'),np.ones(7)/7,'valid');return lambda v:np.interp(v,h,o)
if ca:
    yc=centro(Y[:,1],Y[:,2],.1,1.05);fianco=lambda p:p[:,1]-yc(p[:,2]);pez=(cen[:,0]>0)*2+(fianco(cen)>0);taglio_=lambda p:np.zeros(len(p),bool)
else:
    DS=u(np.array([.965,0,-.26]));giro=lambda p:np.where((p[:,2]<1.255)&(np.abs(p[:,0])<.19),-.05,(ab(p)-[.200,.05,1.40])@DS)   # sotto l'ascella il fianco e' busto, anche se il piano del giro manica lo taglia
    man=giro(Y)>(9 if fa_ else 0);tor=~man;yc=centro(Y[tor,1],Y[tor,2],.88,1.53);fianco=lambda p:p[:,1]-yc(p[:,2])
if not(ca or fa_):
    la_=(ab(Y)-G['gomito'])@A1;ym=centro(Y[man,1],la_[man],la_[man].min(),.09,16);lsott=lambda p:p[:,1]-ym((ab(p)-G['gomito'])@A1);NS=np.array([-.87,0,-.49])
    zm=centro(ab(Y[man])@NS,la_[man],la_[man].min(),.09,16);basso=lambda p:ab(p)@NS-zm((ab(p)-G['gomito'])@A1)
if not ca:
    mf=giro(cen)>(9 if fa_ else 0);pez=np.where(mf,2+(cen[:,0]>0),fianco(cen)>0)
e,ie=lati(f0);ie=ie.reshape(-1,4);fa=[[] for _ in e]
for k,q in enumerate(ie):
    for a in q:fa[a].append(k)
if not(ca or fa_):   # niente ritagli isolati: un gruppetto di quadrati dalla parte sbagliata della cucitura passa alla pezza che lo circonda
    import scipy.sparse.csgraph as cg
    du=np.array([a for a in fa if len(a)==2])
    for _ in range(6):
        ug=du[pez[du[:,0]]==pez[du[:,1]]];gc=cg.connected_components(sp.coo_matrix((np.ones(len(ug)),ug.T),(len(f0),)*2))[1];pic=np.where(np.bincount(gc)<120)[0]
        if not len(pic):break
        for k in pic:
            v_=np.r_[du[(gc[du[:,0]]==k)&(gc[du[:,1]]!=k)][:,1],du[(gc[du[:,1]]==k)&(gc[du[:,0]]!=k)][:,0]];pez[gc==k]=np.bincount(pez[v_].astype(int)).argmax()
    mf=pez>1
cuc=np.array([len(a)==2 and pez[a[0]]!=pez[a[1]] for a in fa])
if not(ca or fa_):
    s2=lsott(cen)>0;em=Y[e].mean(1);cuc|=np.array([len(a)==2 and mf[a[0]] and mf[a[1]] and s2[a[0]]!=s2[a[1]] for a in fa])&(basso(em)>0)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('m');me.from_pydata(Y.tolist(),e.tolist(),f0.tolist());o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
idx={tuple(a):i for i,a in enumerate(e.tolist())}
for q in me.edges:q.use_seam=bool(cuc[idx[tuple(sorted(q.vertices))]])
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',margin=.01);bpy.ops.object.mode_set(mode='OBJECT')
uv=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,4,2);lv=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);assert (lv.reshape(-1,4)==f0).all()
import scipy.sparse.csgraph as cg
u_,cu=np.unique(np.c_[f0.ravel(),uv.reshape(-1,2).round(6)],axis=0,return_inverse=True);cu=cu.reshape(-1,4);nu=len(u_);vu=u_[:,0].astype(int);co=u_[:,1:].copy()
isl=cg.connected_components(sp.coo_matrix((np.ones(len(cu)*4),(cu.ravel(),np.roll(cu,-1,1).ravel())),(nu,nu)))[1];box=[]
for k in range(isl.max()+1):
    m=isl==k;ff=cu[isl[cu[:,0]]==k];p=co[m];a3=np.linalg.norm(np.cross(Y[vu[ff[:,2]]]-Y[vu[ff[:,0]]],Y[vu[ff[:,3]]]-Y[vu[ff[:,1]]]),axis=1).sum();d1,d2=co[ff[:,2]]-co[ff[:,0]],co[ff[:,3]]-co[ff[:,1]];a2=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum();p=p*np.sqrt(a3/a2)
    alt=Y[vu[m],2] if ca or giro(Y[vu[m]]).mean()<0 else -(ab(Y[vu[m]])@A1);g_=np.linalg.lstsq(np.c_[p,np.ones(len(p))],alt,rcond=None)[0][:2];t=u(g_);p=p@np.array([[t[1],t[0]],[-t[0],t[1]]])
    if np.sign((d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum())<0:print('isola specchiata',k)
    p-=p.min(0);co[m]=p;box.append((p.max(0),k))
UVm=co.copy()   # metri, per la trama
# disposizione a scaffali
LA=1.36 if ca else 1.17;M_=.012;xx=yy=M_;rig=0;pos={}
for (w,h),k in sorted(box,key=lambda b:-b[0][1]):
    if xx+w>LA:xx=M_;yy+=rig+M_;rig=0
    pos[k]=(xx,yy);co[isl==k]+=[xx,yy];xx+=w+M_;rig=max(rig,h)
fondo=yy+rig+M_;LATO=max(LA+(.07 if gia else 0),fondo+(.20 if gia else .10 if ca or fa_ else .19));print('pezze',len(box),'lato foglio m',round(LATO,2),'mm per pixel',round(LATO/R*1e3,2),[b[0].round(2).tolist() for b in box])
# --- parti aggiunte, tutte calcolate dalla stoffa: la stessa regola vale a riposo e in ogni forma
be=e[np.array([len(a)==1 for a in fa])];vic={}
for a,b in be:vic.setdefault(a,[]).append(b);vic.setdefault(b,[]).append(a)
giri=[];vis=set()
for s in vic:
    if s in vis:continue
    l=[s];vis.add(s);a=s
    while True:
        q=[t for t in vic[a] if t not in vis]
        if not q:break
        a=q[0];vis.add(a);l.append(a)
    giri.append(np.array(l))
AG=[];tro=cKDTree(X)
def lega(p,k=14,s=.007):
    d,i=tro.query(p,k=k);w=np.exp(-(d/s)**2)+1e-9;return sp.csr_matrix((( w/w.sum(1)[:,None]).ravel(),(np.repeat(np.arange(len(p)),k),i.ravel())),(len(p),len(X)))
dent=sp.identity(n0)-lap(f0,n0)
for l in giri:
    m=len(l);tg=Y[np.roll(l,-1)]-Y[np.roll(l,1)];print('bordo',m,Y[l].mean(0).round(2))
    verso=1.;xi=X[:n0];w=np.cross(tg,nor(X)[l]);int_=(dent@xi)[l]-xi[l]
    if (w*int_).sum()>0:verso=-1.
    a=np.arange(m);b=np.roll(a,-1);q=np.concatenate([np.c_[a+m*j,b+m*j,b+m*(j+1),a+m*(j+1)] for j in range(3)]);s=np.r_[0,np.cumsum(np.linalg.norm(Y[l]-Y[np.roll(l,-1)],axis=1))]
    AG.append(dict(f=q,l=l,verso=verso,lembo=np.where((np.abs(Y[l,0])<.012)&(Y[l,2]>1.3)&(Y[l,2]<1.42)&(Y[l,1]<.03),.003,np.where((Y[l,2]>1.42)&(Y[l,1]<.02),.0025,.012 if fa_ else .011)),s=s,righe=[0,.002,.004,.015],tipo='bordo',osso=np.tile(l,4),strato=4 if gia and abs(Y[l,0].mean())>.2 else MAT))
def fn_bordo(a,x,nn):
    l,ve=a['l'],a['verso'];p,q=x[l],nn[l];t=x[np.roll(l,-1)]-x[np.roll(l,1)];w=np.cross(t,q);w/=np.maximum(np.linalg.norm(w,axis=1)[:,None],1e-9);w=w*ve
    for _ in range(3):w=.5*w+.25*(np.roll(w,1,0)+np.roll(w,-1,0))
    w/=np.maximum(np.linalg.norm(w,axis=1)[:,None],1e-9)
    r=[(p,q+w*.25),(p+w*SP*.45-q*SP*.5,w),(p-q*SP,-q*.7+w*.5),(p-q*SP-w*a['lembo'][:,None],-q)];return np.concatenate([i for i,_ in r]),np.concatenate([i for _,i in r])
if gia:   # fodera di lino: una seconda pelle interna solo dove la giacca aperta la lascia vedere
    bl=np.concatenate([l for l in giri if abs(Y[l,0].mean())<.2]);df=cKDTree(Y[bl]).query(Y)[0];qf=(df[f0].min(1)<.045)&~mf;ug,ig=np.unique(cu[qf],return_inverse=True);ig=ig.reshape(-1,4);uf=UVm[ug]*.14;xf=0.
    for k in np.unique(isl[ug]):m=isl[ug]==k;uf[m]-=uf[m].min(0);uf[m]+=[xf,0];xf=uf[m,0].max()+.006
    AG.append(dict(tipo='fodera',f=ig,l=vu[ug],uv=uf,um=UVm[ug],osso=vu[ug],strato=4))
def fn_lega(a,x,nn):
    N_=a['P']@nn;N_/=np.linalg.norm(N_,axis=1)[:,None];return a['P']@x+a['h'][:,None]*N_+a['o'],None
if not(ca or fa_):
    for l in giri:
        if abs(Y[l,0].mean())<.2:continue
        sg=np.sign(Y[l,0].mean());ax=AV*[sg,1,1];p=Y[l];cc=p.mean(0);e1=u(np.cross(ax,[0,1,0]));e2=np.cross(ax,e1);th=np.arctan2((p-cc)@e2,(p-cc)@e1);r=np.linalg.norm((p-cc)-((p-cc)@ax)[:,None]*ax,axis=1);o_=np.argsort(th);m=52;t=np.linspace(-np.pi,np.pi,m,endpoint=False);rr=np.interp(t,th[o_],r[o_],period=2*np.pi)
        pr=np.array([(.006,-.0008),(-.0005,-.0004),(-.0026,.0016),(-.0022,.0045),(.003,.0064),(.012,.0070),(.0195,.0066),(.0215,.0050),(.0235,.0062),(.032,.0070),(.041,.0064),(.0445,.0046),(.0440,.0022),(.040,.0008)])*([.95,1.10] if gia else 1);S_,H=pr[:,0]-(.010 if gia else 0),pr[:,1];k=len(pr);ond=np.stack([np.interp(t,np.linspace(-np.pi,np.pi,15),np.r_[q:=rng.normal(size=14),q[:1]]) for _ in range(k)]);ond=cv2.GaussianBlur(np.tile(ond,(1,3)),(0,0),1.2)[:,m:2*m]
        sc=np.maximum(S_,.004);P0=(cc+np.cos(t)[None,:,None]*rr[None,:,None]*e1+np.sin(t)[None,:,None]*rr[None,:,None]*e2-sc[:,None,None]*ax).reshape(-1,3);h=(H[:,None]+.0016*(H[:,None]>.003)+ond*.0011*(H[:,None]>.003)).ravel();of=(-(S_-sc)[:,None]-.0018*np.roll(ond,3,1)*(H[:,None]>.003)).reshape(-1,1)*ax
        a=np.arange(m);b=np.roll(a,-1);q=np.concatenate([np.c_[a+m*j,b+m*j,b+m*(j+1),a+m*(j+1)] for j in range(k-1)]);s=np.r_[t+np.pi,2*np.pi]*rr.mean()
        PL=lega(P0,90,.017);AG.append(dict(f=q,P=PL,h=h,o=of,s=s,righe=np.r_[0,np.cumsum(np.hypot(np.diff(S_),np.diff(H)))],tipo='risvolto',osso=cKDTree(X[:n0]).query(P0)[1],strato=4,m=m))
if ca or fa_ or gia:
    def cordone(pt,r=.0017,lati_=6,dietro=False):
        """pt: x, z, altezza sulla stoffa davanti"""
        pt=np.array(pt,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt*[1,1,1],axis=0),axis=1))];k=max(4,int(s[-1]/.004));t=np.linspace(0,s[-1],k);from_=__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(s,pt);q=from_(t);dav=np.where(nor(X)[:,1]>.2 if dietro else nor(X)[:,1]<-.2)[0];RF=c.P@Y if fa_ or gia else X;i=dav[cKDTree(RF[dav][:,[0,2]]).query(q[:,:2])[1]];P0=X[i].copy();P0[:,0]+=q[:,0]-RF[i,0];P0[:,2]+=q[:,1]-RF[i,2]
        AG.append(dict(tipo='cordone',P=lega(P0,24,.008),h=q[:,2],o=np.zeros((k,3)),r=r,n=lati_,s=t,strato=6,osso=np.repeat(cKDTree(X[:n0]).query(P0)[1],lati_),f=np.concatenate([np.c_[np.arange(lati_)+lati_*j,np.roll(np.arange(lati_),-1)+lati_*j,np.roll(np.arange(lati_),-1)+lati_*(j+1),np.arange(lati_)+lati_*(j+1)] for j in range(k-1)]),fine=(P0,)))
        P1=(AG[-1]['P']@X);AG[-1]['o']=np.c_[P0[:,0]-P1[:,0],np.zeros(k),P0[:,2]-P1[:,2]]
    LX=lambda z:.092+.026*np.clip((1.32-z)/.40,0,1)   # riga dei lacci del farsetto, sul fianco sinistro di Wren
    if fa_:   # incroci ogni 35 mm, fino a 34 mm dall'orlo
        zl=ZL
        for j in range(len(zl)-1):
            a,b=zl[j]-.004,zl[j+1]+.004;xa,xb=LX(a),LX(b)
            for sg in((1,-1) if j%2==0 else (1,-1)):cordone([(xa-.0105*sg,a,-.0015),(xa-.0088*sg,a-.0026,.0032),((xa+xb)/2,(a+b)/2,.0034+.0026*(sg>0)),(xb+.0088*sg,b+.0026,.0032),(xb+.0105*sg,b,-.0015)],.0015)
    PUNTI=np.linspace(1.584,1.128,21)
    for zz in PUNTI if gia else ():   # punti grossi di laccio a cavallo della cucitura in mezzo alla schiena
        d_=rng.uniform(-.0012,.0012);cordone([(-.0118,zz-d_,-.0022),(-.0100,zz-d_,.0020),(0,zz,.0046),(.0100,zz+d_,.0020),(.0118,zz+d_,-.0022)],.0022,5,True)
    zt=0 if gia else Y[(np.abs(Y[:,0])<.02)&(Y[:,1]<0),2].max();zb=zt-.017
    for j in range(0 if fa_ or gia else 5):   # lacci incrociati
        a,b=zt-.045-.021*j,zt-.045-.021*(j+1)
        for sg in(1,-1):cordone([(-.0085*sg,a,-.001),(-.006*sg,a-.002,.0026),(0,(a+b)/2,.0026+.0022*(sg>0)),(.006*sg,b+.002,.0026),(.0085*sg,b,-.001)],.0013)
    for sg in(1,-1) if ca else ():
        cordone([(.013*sg,zb,-.001),(.010*sg,zb,.003),(.003*sg,zb-.001,.0052),(0,zb-.002,.0055)])
        cordone([(0,zb-.002,.0058),(.012*sg,zb+.008,.0075),(.030*sg,zb+.010,.0055),(.041*sg,zb-.001,.0042),(.034*sg,zb-.012,.0042),(.014*sg,zb-.008,.0062),(0,zb-.002,.0070)])
        cordone([(0,zb-.003,.0055),(.009*sg,zb-.022,.0050),(.015*sg,zb-.045,.0040),(.018*sg-.003,zb-.074,.0032)])
    if ca:cordone([(-.0045,zb+.003,.0055),(-.001,zb+.0035,.0092),(.003,zb-.002,.0098),(.0015,zb-.007,.0085),(-.0035,zb-.006,.0060)],.0022)
def fn_cord(a,x,nn):
    p,_=fn_lega(a,x,nn);N_=a['P']@nn;t=np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-9);b=np.cross(t,N_);b/=np.maximum(np.linalg.norm(b,axis=1)[:,None],1e-9);q=np.cross(b,t);w=np.linspace(0,2*np.pi,a['n'],endpoint=False);d=(np.cos(w)[None,:,None]*b[:,None]+np.sin(w)[None,:,None]*q[:,None]);rr=np.full(len(p),a['r']);return (p[:,None]+d*rr[:,None,None]).reshape(-1,3),d.reshape(-1,3)
RIENTRA=np.zeros(len(X))
if not(ca or fa_):   # sotto il risvolto la manica si ritira, cosi' le sue pieghe non lo attraversano
    s_=FM-(ab(c.P@Y)-G['gomito'])@AV;RIENTRA=.0022*(1-ls((s_-.032)/.012))*ls((c.W[:,col('DEF-forearm','DEF-elbow')].sum(1)-.3)/.3)
if ca:   # sotto la camicia i calzoni stanno 10 mm piu' dentro (la pelle li' e' tolta): piegando l'anca non la bucano. Non davanti, dove poggiano i lacci
    orlo_f=np.load('ve/farsetto_riposo.npz')['x'][:,2].min() if os.path.exists('ve/farsetto_riposo.npz') else 0;alto_=max(.925,orlo_f+.030)   # si comincia sotto l'orlo del farsetto: piu' in basso il fianco farebbe un gradino a vista
    RIENTRA=.010*ls((X[:,2]-max(.855,orlo_f-.008))/(alto_-max(.855,orlo_f-.008)))*(1-ls((X[:,2]-.985)/.025))*(1-(X[:,1]<0)*(1-ls((np.abs(X[:,0])-.045)/.03)))
LIS=np.zeros_like(X)
if not ca:   # il bordo di colletto e scollo e' una linea pulita: si toglie lo zigzag dei quadrati
    for l in giri:
        if Y[l,2].mean()>(1.2 if fa_ or gia else 1.4):
            q=X[l].copy()
            for _ in range(20 if fa_ and Y[l,2].mean()<1.45 else 6):q=.5*q+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
            LIS[l]=np.clip(q-X[l],-(.014 if fa_ else .006),.014 if fa_ else .006)
    fe=np.abs(LIS).sum(1)>0;q=LIS.copy();Ld=sp.identity(len(X))-.9*lap(f,len(X))
    for _ in range(14):q=.97*(Ld@q);q[fe]=LIS[fe]   # la stoffa accanto segue il bordo, altrimenti all'angolo del colletto lo supera
    LIS=q
def calcola(x):
    x=x+LIS
    nn=nor(x);P_,N_=[(x-nn*RIENTRA[:,None])[:n0][vu]],[nn[:n0][vu]]
    for a in AG:
        if a['tipo']=='bordo':p,q=fn_bordo(a,x,nn)
        elif a['tipo']=='cordone':p,q=fn_cord(a,x,nn)
        elif a['tipo']=='fodera':p,q=x[a['l']]-nn[a['l']]*SP*.75,-nn[a['l']]
        else:
            p,_=fn_lega(a,x,nn);q=norm(p,a['f'])*a.setdefault('sg',np.sign((norm(p,a['f'])[a['m']*5:a['m']*6]*(a['P']@nn)[a['m']*5:a['m']*6]).sum()))
        P_.append(p);N_.append(q)
    p,q=np.concatenate(P_),np.concatenate(N_);return p,q/np.maximum(np.linalg.norm(q,axis=1)[:,None],1e-9)
p0,q0=calcola(X);base=nu;FQ=[cu];UVA=[co];UVM=[UVm];OS=[vu];ST=[np.where((ab(Y[vu])-G['gomito'])@AV*(np.abs(Y[vu,0])>.24)>FM-.028,4,MAT) if gia else np.full(nu,MAT)];xb=M_;yb=fondo+.004;off=nu;CU=[];hb=0
# strisce: bordi, risvolti, cordini. Le strisce chiuse finiscono sul primo punto: la ripetizione della trama e' coperta da un punto doppio
pd,add=[np.arange(nu)],[]
for a in AG:
    q=a['f'];nv=len(a['osso'])
    if a['tipo']=='cordone':k,l_=len(a['s']),a['n'];s=np.repeat(a['s'],l_);rg=np.tile(np.arange(l_)*.0018,k);ori=np.arange(nv)
    elif a['tipo']=='fodera':s,rg=a['uv'].T;q=q.copy();ori=np.arange(nv)
    else:
        m=len(a['osso'])//len(a['righe']);k=len(a['righe']);ori=np.concatenate([np.r_[np.arange(m),0]+m*j for j in range(k)]);s=np.tile(a['s'],k);rg=np.repeat(a['righe'],m+1);A_=np.arange(m);q=np.concatenate([np.c_[A_+(m+1)*j,A_+1+(m+1)*j,A_+1+(m+1)*(j+1),A_+(m+1)*(j+1)] for j in range(k-1)])
        if a['tipo']=='bordo' :pass
    w,h=s.max(),rg.max()
    if a['tipo']=='fodera':   # sta nello spazio libero accanto alla prima fila di pezze
        xr=max(co[isl==k_,0].max() for k_,p_ in pos.items() if p_[1]==M_)+M_;assert xr+w<LATO,(xr,w);UVA.append(a['uv']+[xr,M_]);UVM.append(a['um']);pd.append(ori+base);base+=nv;OS.append(a['osso']);ST.append(np.full(nv,a['strato']));FQ.append(q+off);off+=nv;continue
    t=np.c_[s,rg];
    if w>LATO-2*M_:t[:,0]*=(LATO-2*M_)/w;w=LATO-2*M_
    if xb+w>LATO-M_:xb=M_;yb+=hb+.004;hb=0
    UVA.append(t+[xb,yb]);UVM.append(np.c_[s,rg]);xb+=w+.006;hb=max(hb,h);pd.append(ori+base);base+=nv;OS.append(a['osso'][ori]);ST.append(np.full(len(ori),a['strato']));FQ.append(q+off);off+=len(ori)
assert yb+hb<LATO,(yb+hb,LATO)
pd=np.concatenate(pd);FQ=np.concatenate(FQ);UVA=np.concatenate(UVA)/LATO;UVM=np.concatenate(UVM);OS=np.concatenate(OS);ST=np.concatenate(ST);x,nn=p0[pd],q0[pd]
# verso delle facce come le normali
gn=np.cross(x[FQ[:,2]]-x[FQ[:,0]],x[FQ[:,3]]-x[FQ[:,1]]);gir=(gn*nn[FQ].sum(1)).sum(1)<0;FQ[gir]=FQ[gir][:,::-1]
# diagonale piu' corta
d1=np.linalg.norm(x[FQ[:,0]]-x[FQ[:,2]],axis=1);d2=np.linalg.norm(x[FQ[:,1]]-x[FQ[:,3]],axis=1);TR=np.concatenate([np.where((d1<=d2)[:,None],FQ[:,[0,1,2]],FQ[:,[0,1,3]]),np.where((d1<=d2)[:,None],FQ[:,[0,2,3]],FQ[:,[1,2,3]])])
# tangenti
def tang(x,nn):
    a,b,c_=[TR[:,i] for i in range(3)];e1,e2=x[b]-x[a],x[c_]-x[a];s1,s2=UVA[b]-UVA[a],UVA[c_]-UVA[a];d=s1[:,0]*s2[:,1]-s2[:,0]*s1[:,1];d=np.where(np.abs(d)<1e-14,1e-14,d)[:,None];tu=(e1*s2[:,1:]-e2*s1[:,1:])/d;tv=(e2*s1[:,:1]-e1*s2[:,:1])/d;A_=np.linalg.norm(np.cross(e1,e2),axis=1)[:,None]
    T=np.zeros_like(x);Bv=np.zeros_like(x)
    for i in range(3):np.add.at(T,TR[:,i],tu*A_);np.add.at(Bv,TR[:,i],tv*A_)
    T-=nn*(T*nn).sum(1)[:,None];T/=np.maximum(np.linalg.norm(T,axis=1)[:,None],1e-12);return T,np.where((np.cross(nn,T)*Bv).sum(1)>=0,1.,-1.)
T,wt=tang(x,nn);FO={}
morb=np.concatenate([np.zeros(nu,bool)]+[np.full(len(a['osso']),a['tipo']=='risvolto') for a in AG])[pd]
def normali_vere(k):
    """la normale a riposo che, girata dalle ossa nella posa della forma, da' quella vera: dove i pesi schiacciano la stoffa (spalla a braccio alzato) girare quella a riposo la fa guardare dalla parte sbagliata, e il cuoio liscio si macchia di scuro"""
    global LIS
    p=pose.di_forma(k);A=ossa(p,p);tieni,LIS=LIS,LIS*0;_,q=calcola(c.posa(p,p));LIS=tieni;M=np.einsum('vb,bij->vij',c.W0[OS],A)[:,:,:3];q=torna(M,q[pd],.12);return q/np.maximum(np.linalg.norm(q,axis=1)[:,None],1e-9)
for k,d in c.D.items():
    nv_=normali_vere(k) if gia and k.startswith(('spalla','gomito')) else None
    for L_,l in(('L',c.lato),('R',1-c.lato)):
        dd=d*l[:,None]
        if np.abs(dd).max()<5e-4:continue
        p,q=calcola(X+dd);q=q[pd]
        if nv_ is not None:q=np.where(morb[:,None],q,nn+(nv_-nn)*l[OS][:,None])
        FO[f'{k}_{L_}']=((p[pd]-x).astype('f'),(q-nn).astype('f'))
W_=c.W0[OS]
# --- texture
@njit
def stendi(uv,val,R,out,pieno):
    for k in range(len(uv)):
        a,b,c=uv[k]*R-.5;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12:continue
        x0=max(0,int(np.floor(min(a[0],b[0],c[0]))));x1=min(R-1,int(np.ceil(max(a[0],b[0],c[0]))));y0=max(0,int(np.floor(min(a[1],b[1],c[1]))));y1=min(R-1,int(np.ceil(max(a[1],b[1],c[1]))))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                w1=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d;w2=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2
                if w0>-.03 and w1>-.03 and w2>-.03:
                    for q in range(val.shape[2]):out[y,x,q]=w0*val[k,0,q]+w1*val[k,1,q]+w2*val[k,2,q]
                    pieno[y,x]=1
def riempi(o,p):
    _,l=cv2.distanceTransformWithLabels(1-p,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);y,xq=np.where(p>0);m=np.zeros(l.max()+1,int);m[l[y,xq]]=np.arange(len(y));i=m[l];return o[y[i],xq[i]]
k=len(x);gr=np.zeros((R,R,16),'f');pi=np.zeros((R,R),'u1');fod=np.zeros(k);fod[nu:]=1;fod[nu:]+=np.concatenate([np.zeros(len(a['osso'])) if a['tipo'] in('cordone','fodera') else (.35 if gia and a['tipo']=='bordo' else 1)* np.repeat(np.arange(len(a['righe']))<3 if a['tipo']=='risvolto' else np.arange(len(a['righe']))>1,len(a['osso'])//len(a['righe'])+1).astype(float) for a in AG]);Yv=np.r_[Y[vu],x[nu:]];stendi(UVA[TR],np.c_[Yv,nn,T,wt,ST/8.,fod,x,np.ones(k)][TR],R,gr,pi)
# normale fine della stoffa: la maglia suddivisa porta le pieghe che quella di gioco non ha
cc_=co[cu]/LATO;mv=.5*(cc_+np.roll(cc_,-1,1));me_=cc_.mean(1);fu=np.stack([cc_,mv,np.repeat(me_[:,None],4,1),np.roll(mv,1,1)],2).reshape(-1,4,2);NF=nor(X);con=X.copy();Lf=sp.identity(len(X))-.6*lap(f,len(X));av=[]
for g_ in(3,10,30):
    q=X.copy()
    for _ in range(g_):q=Lf@q
    av.append(((X-q)*NF).sum(1))
fine=np.zeros((R,R,6),'f');pf=np.zeros((R,R),'u1');val=np.c_[NF,np.stack(av,1)];stendi(np.r_[fu[:,[0,1,2]],fu[:,[0,2,3]]],val[np.r_[f[:,[0,1,2]],f[:,[0,2,3]]]],R,fine,pf)
pf&=(gr[:,:,11]<.01).astype('u1');P3,N3,T3,w3=gr[:,:,:3],gr[:,:,3:6],gr[:,:,6:9],gr[:,:,9:10];un_=lambda a:a/np.maximum(np.linalg.norm(a,axis=2)[:,:,None],1e-6);N3,T3=un_(N3),un_(T3);B3=np.cross(N3,T3)*np.sign(w3);Nf=np.where((pf>0)[:,:,None],un_(fine[:,:,:3]),N3)
nx,ny=(Nf*T3).sum(2),(Nf*B3).sum(2)
# altezza di cuciture, orli e punti, in metri
mm=.001;lino_=(np.abs(gr[:,:,10]-.5)<.01)&gia;q=P3.reshape(-1,3);H=np.zeros(R*R,'f');filo=np.zeros(R*R,'f');usu=np.zeros(R*R,'f');sul=(gr[:,:,11].ravel()<.01)&(pi.ravel()>0)
def cucitura(d,lungo,dove,prof=.8,ribatti=5*mm,punto=3.4*mm,due=False):
    """solco, lembo ripiegato da un lato e punti a vista"""
    global H,filo;d=np.where(dove,d,1.);H-=prof*mm*np.exp(-(d/(.9*mm))**2);H+=.55*mm*prof*ls((d+.5*mm)/(1.2*mm))*(1-ls((d-ribatti-2*mm)/(1.5*mm)))
    for r in((ribatti,-ribatti) if due else (ribatti,)):
        t=np.mod(lungo/punto,1);m_=np.exp(-((d-r)/(.55*mm))**2)*ls(t/.12)*(1-ls((t-.62)/.12));H-=.35*mm*np.exp(-((d-r)/(1.3*mm))**2);H+=.5*mm*m_;filo=np.maximum(filo,m_)
def orlo(d,lungo,dove,alto):   # orlo ripiegato: piu' spesso fino alla riga di punti
    global H,filo;d=np.where(dove,d,1.);H+=.7*mm*(1-ls((d-alto)/(1.2*mm)));t=np.mod(lungo/(3.8*mm),1);m_=np.exp(-((d-alto+2.5*mm)/(.55*mm))**2)*ls(t/.12)*(1-ls((t-.62)/.12));H-=.3*mm*np.exp(-((d-alto+2.5*mm)/(1.4*mm))**2);H+=.45*mm*m_;filo=np.maximum(filo,m_)
px,py,pz=q.T
if ca:
    zt=Y[:,2].max();ztop=1.045-.02*ls((-py+.02)/.15);fi=fianco(q);cucitura(fi,pz,sul&(np.abs(px)>.03)&(pz<ztop-.036),.9);cucitura(px,np.where(pz>.86,pz,py),sul&(np.abs(px)<.03)&(pz>.80)&(pz<ztop-.036)&(~((py<0)&(pz>.905))),.9)
    cucitura(ztop-.034-pz,np.arctan2(px,-py)*.15,sul&(pz>.9),.7,4*mm);orlo(pz-.105,np.arctan2(px-np.sign(px)*.145,py-.05)*.055,sul&(pz<.2),22*mm)
    an_=np.arctan2(px,-py);r_=np.interp(an_,np.linspace(-np.pi,np.pi,200),cv2.GaussianBlur(rng.normal(size=(1,200)).astype('f'),(0,0),1.0)[0]*2.0);r_=1.5*np.tanh(r_/1.5);cas=sul&(pz>ztop-.075);H+=np.where(cas,2.8*mm*r_*np.exp(-((ztop-.030-pz)/.022)**2),0)   # arricciatura del laccio
    pat=sul&(py<0)&(np.abs(px)<.05)&(pz>.89)&(pz<ztop-.034);H-=np.where(pat,1.2*mm*np.exp(-(px/(1.1*mm))**2),0);cucitura(np.abs(px)-.017,pz,pat,.5,2*mm)
    for j in range(6):
        for sg in(1,-1):
            zz=Y[(np.abs(Y[:,0])<.02)&(Y[:,1]<0),2].max()-.045-.021*j;d=np.where(pat,np.hypot(px-sg*.0085,pz-zz),1);H+=.5*mm*np.exp(-((d-2.2*mm)/(.8*mm))**2);H-=1.*mm*np.exp(-(d/(1.3*mm))**2);usu-=.9*np.exp(-(d/(1.2*mm))**2)
    usu+=.45*np.exp(-((pz-.545)/.07)**2)*ls((-fi-.01)/.04)+.25*np.exp(-((pz-.86)/.09)**2)*ls((fi-.02)/.05);spo=.55*(1-ls((pz-.10)/.20))
    BASE=np.array([57,46,40.]);FILO=np.array([78,66,57.])
elif fa_:
    PASSO=.0275;fi=fianco(q);cucitura(fi,pz,sul&(np.abs(px)>.1)&(pz<1.30),.8,4*mm)
    # coordinata della trapunta: larghezza misurata sulla stoffa stesa, zero in mezzo al petto e alla schiena
    cu_=np.zeros((R,R,1),'f');cp=np.zeros((R,R),'u1');uq=UVm[:,0].copy()
    for k_ in range(isl.max()+1):
        m=isl==k_;mz=m&(np.abs(Y[vu,0])<.012);rt=np.polyfit(Y[vu[mz],2],uq[mz],1);uq[m]=(uq[m]-np.polyval(rt,Y[vu[m],2]))*np.sign((uq[m]-uq[m].mean())@Y[vu[m],0])
    stendi(np.r_[cc_[:,[0,1,2]],cc_[:,[0,2,3]]] if 0 else np.r_[(co[cu]/LATO)[:,[0,1,2]],(co[cu]/LATO)[:,[0,2,3]]],uq[np.r_[cu[:,[0,1,2]],cu[:,[0,2,3]]]][:,:,None],R,cu_,cp);U_=cu_[:,:,0].ravel()
    colb=1.551+.42*(py-.03)-.041;tr_=sul&(pz<colb);w_=U_/PASSO-.5*(py>0);w_=w_+.05*np.sin(pz*23+np.floor(w_)*1.7)*0;f_=np.abs(w_-np.round(w_))*2;gonf=np.sqrt(np.clip(1-(1-f_)**2.6,0,1));H+=np.where(tr_,4.6*mm*gonf,3.4*mm);dq=(w_-np.round(w_))*PASSO;t_=np.mod(pz/(4.2*mm),1);m_=np.exp(-(dq/(.75*mm))**2)*ls(t_/.14)*(1-ls((t_-.66)/.14))*tr_;H+=.7*mm*m_;filo=np.maximum(filo,m_*.5);usu-=np.where(tr_,.50*np.exp(-(dq/(2.2*mm))**2),0)
    # grinze di traverso fra una cucitura e l'altra, dove l'imbottitura si accorcia
    H+=np.where(tr_,.55*mm*gonf*np.sin(pz*2*np.pi/.017+2.2*np.sin(pz*31+np.round(w_-.5)*2.1)+np.round(w_-.5)*1.9)*np.clip(.5+np.sin(pz*19+np.round(w_-.5)*4.3),0,1),0)
    an_=np.arctan2(px,-(py-.03))*.08;cucitura(pz-colb,an_,sul&(np.abs(px)<.17)&(pz>1.38),1.3,4*mm)
    cen=sul&(py<0)&(np.abs(px)<.03)&(pz>HO+.006)&(pz<1.462);cucitura(px,pz,cen,2.2,6*mm,4.2*mm,due=True);usu-=np.where(cen,.55*np.exp(-(px/(1.6*mm))**2),0)   # cucitura in mezzo al petto, fino alla piccola V
    bd_=np.where((pi.ravel()>0)&sul,1,0).reshape(R,R).astype('u1');db=(cv2.distanceTransform(bd_,cv2.DIST_L2,5)*LATO/R).ravel();vicb=sul&~((np.abs(fi)<.018)&(pz<1.25)&(np.abs(px)>.1));db=np.where(vicb,db,1);H+=1.6*mm*(1-ls((db-9*mm)/(1.5*mm)))*(db<.5);cucitura(db-1*mm,np.where(pz<HO+.034,np.arctan2(px,-py)*.17,pz),vicb&(db<.03),.1,8*mm,3.8*mm)
    LXv=.092+.026*np.clip((1.32-pz)/.40,0,1);fl=sul&(py<0)&(pz>HO+.006)&(pz<1.338);fv=ls((1.338-pz)/.016)*ls((pz-HO-.006)/.012);dl=np.where(fl,np.abs(px-LXv),1);H-=np.where(fl,fv*3.5*mm*np.exp(-(dl/(3.2*mm))**2),0);usu-=.75*fv*np.exp(-(dl/(3.0*mm))**2);H+=np.where(fl,fv*1.5*mm*(ls((dl-4*mm)/(1.5*mm))*(1-ls((dl-15*mm)/(1.5*mm)))),0);cucitura(dl-13*mm,pz,fl,.05,0,3.6*mm)
    for zz in np.r_[ZL[:-1]-.004,ZL[1:]+.004]:
        for sg in(1,-1):d=np.where(fl,np.hypot(px-LXv-sg*.0105,pz-zz),1);H+=.6*mm*np.exp(-((d-2.6*mm)/(.9*mm))**2);H-=1.2*mm*np.exp(-(d/(1.5*mm))**2);usu-=.9*np.exp(-(d/(1.4*mm))**2)
    usu+=.35*np.exp(-((pz-1.40)/.05)**2)*ls((np.abs(px)-.09)/.05);spo=.30*(1-ls((pz-HO)/.05))+.16*np.exp(-((colb+.04-pz)/.014)**2)*(np.abs(px)<.12);BASE=np.array([82,75,59.]);FILO=np.array([120,110,84.])
elif gia:
    gm=giro(q);fi=fianco(q);ma=gm>0;bm=basso(q);ls_=lsott(q);ct=1.562+.36*(py-.03);col_=sul&(np.abs(px)<.17)&(pz>1.44);an_=np.arctan2(px,-(py-.03))*.09
    bd_=np.concatenate([np.stack([Y[l]*(1-t)+np.roll(Y[l],-1,0)*t for t in np.linspace(0,1,12,endpoint=False)],1).reshape(-1,3) for l in giri if abs(Y[l,0].mean())<.2]);ss_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bd_,axis=0),axis=1))];db=np.full(R*R,1.);sb=np.zeros(R*R);iq=np.where(sul&(gm<.02))[0];d_,i_=cKDTree(bd_).query(q[iq],workers=4,distance_upper_bound=.05);ok=np.isfinite(d_);db[iq[ok]]=d_[ok];sb[iq[ok]]=ss_[i_[ok]]
    cucitura(gm,np.where(pz>1.33,py,pz),sul&(np.abs(px)>.12)&(np.abs(gm)<.03)&(pz>1.262),1.2,5*mm)
    cucitura(fi,pz,sul&~ma&(np.abs(px)>.1)&(pz<1.29),.9,5*mm)
    cucitura(ls_,ab(q)@A1,sul&ma&(bm>0),.7,4*mm);cucitura(ls_-.016,ab(q)@A1,sul&ma&(bm<0),1.0,4.5*mm)   # manica in due pezzi, come nei cartamodelli veri
    spr=np.where(fi>0,pz-1.452-.10*np.maximum(np.abs(px)-.10,0),pz-(1.508-.62*(np.abs(px)-.065)));cucitura(spr,np.abs(px),sul&~ma&(np.abs(px)>.008)&(pz>1.40)&(pz<ct-.048),1.5,5.5*mm,due=True);H+=np.where(sul&~ma&(pz>1.38)&(pz<ct-.046),1.3*mm*np.exp(-((spr-2.2*mm)/(1.8*mm))**2),0)   # sprone con il cordoncino
    cucitura(pz-(ct-.045),an_,col_,1.5,4*mm)
    H+=1.5*mm*(1-ls((db-4.5*mm)/(1.8*mm)));cucitura(db-1.*mm,sb,db<.04,.1,5.5*mm,3.9*mm);cucitura(db-1.*mm,sb,(db<.04)&(pz<1.50),.1,19*mm,3.9*mm)
    sch=sul&(fi>0)&(np.abs(px)<.03)&~ma;H+=np.where(sch,1.7*mm*(np.exp(-((np.abs(px)-2.3*mm)/(1.6*mm))**2)),0);cucitura(np.abs(px)-1*mm,pz,sch,.5,4.6*mm,3.8*mm);usu-=np.where(sch,.6*np.exp(-(px/(1.1*mm))**2),0)
    for zz in PUNTI:d=np.where(sch,np.hypot(np.abs(px)-.0114,pz-zz),1);H+=.5*mm*np.exp(-((d-2.6*mm)/(.9*mm))**2)-1.2*mm*np.exp(-(d/(1.4*mm))**2);usu-=.9*np.exp(-(d/(1.3*mm))**2)
    la=(ab(q)-G['gomito'])@A1;usu+=.55*np.exp(-(np.minimum(db,.05)/(6*mm))**2)+.45*ma*np.exp(-((la-.0)/.06)**2)*ls((-bm)/.03)+.35*np.exp(-((pz-1.47)/.04)**2)*ls((np.abs(px)-.09)/.05)
    spo=.25*(1-ls((pz-1.112)/.05))+.30*np.exp(-((ct-pz)/.016)**2)*(np.abs(px)<.14)+.45*ls((pz-1.40)/.07)*ls((fi+.075)/.11)*(1-.5*ma)+.30*ma*ls((la+.10)/.10);BASE=np.array([110,74,45.]);FILO=np.array([150,113,76.])
else:
    gm=giro(q);fi=fianco(q);ma=gm>0;cucitura(gm,np.where(pz>1.33,py,pz),sul&(np.abs(px)>.12)&(np.abs(gm)<.03)&(pz>1.315),.8,4.5*mm);cucitura(fi,pz,sul&~ma&(np.abs(px)>.1)&(pz<1.235),.7,4*mm);cucitura(-fi+.006,np.abs(px),sul&~ma&(np.abs(px)>.05)&(pz>1.38),.8,4.5*mm)
    bm=basso(q);cucitura(lsott(q),ab(q)@A1,sul&ma&(bm>.0),.6,4*mm);ct=1.532+.35*(py-.03)
    an_=np.arctan2(px,-(py-.03))*.075;cucitura(pz-(ct-.036),an_,sul&(np.abs(px)<.16)&(pz>1.40),1.1,3*mm);cucitura(ct-pz-.001,an_,sul&(np.abs(px)<.12)&(pz>1.43),.1,4*mm)
    wf=.0036+.019*ls((pz-1.375)/.15)**.8;sc=sul&(py<.03)&(pz>1.366)&(np.abs(px)<.06);rin=np.hypot(np.maximum(np.abs(px)-wf,0),np.maximum(1.376-pz,0)*.8);dr=np.where(pz>1.376,np.abs(px)-wf,rin);sr=sc&(pz<ct-.034);H+=np.where(sr,.9*mm*(1-ls((dr-10*mm)/(1.2*mm))),0);cucitura(dr-.5*mm,np.where(pz>1.376,pz,np.arctan2(px,1.376-pz)*.012),sr,.3,7.0*mm,4.2*mm);tr_=np.mod(np.where(pz>1.376,pz,np.arctan2(px,1.376-pz)*.012)/(4.2*mm),1);usu-=np.where(sr,.28*np.exp(-((dr-7.5*mm)/(.9*mm))**2)*ls(tr_/.12)*(1-ls((tr_-.62)/.12))+.16*np.exp(-((dr-11.3*mm)/(.9*mm))**2),0);orlo(pz-.885,np.arctan2(px,-py)*.17,sul&(pz<.95),18*mm)
    spo=.22*(1-ls((pz-.885)/.06))+.18*np.exp(-((ct-pz)/.014)**2)*(np.abs(px)<.12);BASE=np.array([156,139,119.]);FILO=np.array([133,115,93.])
m_=LATO/R;TESS=(pi>0)&(np.abs(gr[:,:,10]-.75)>.01)
def rum(s,sy=None):r=cv2.GaussianBlur(rng.normal(size=(R,R)).astype('f'),(0,0),s,sigmaY=sy or s);return r/r.std()
def fibre(gradi,lungo,largo=.6):
    """peli corti tutti quasi nello stesso verso"""
    k=int(lungo*3)|1;y,x=np.mgrid[:k,:k]-k//2;t=np.radians(gradi);a=x*np.cos(t)+y*np.sin(t);b=-x*np.sin(t)+y*np.cos(t);w=np.exp(-(a/lungo)**2-(b/largo)**2).astype('f');r=cv2.filter2D(rng.normal(size=(R,R)).astype('f'),-1,w);return r/r.std()
if fa_:   # panno di lana follato, trapuntato: peli corti in ogni verso
    TR_=.30*rum(.7)+.24*rum(1.8)+.22*fibre(20,4)+.22*fibre(110,4)+.20*rum(5);PELI=np.clip(np.maximum(fibre(35,4,.5),fibre(-50,4,.5))-.9,0,1.4)*.8;HT=(TR_*1.3+PELI*.6)*8e-5+4e-4*rum(20,10)+3e-4*rum(9,26)
elif ca:   # lana: saia in diagonale, peli chiari sparsi, feltro irregolare
    TR_=.34*fibre(50,3)+.24*fibre(70,2.4)+.16*rum(.6)+.16*rum(3.2);PELI=np.clip(fibre(55,2.2,.5)-.75,0,1.4)*(.5+.4*np.clip(rum(28),-1,1.5));HT=(TR_*1.1+PELI*.7)*8e-5;vg=(.3+.7*ls((.74-pz)/.16)*ls((pz-.10)/.1)).reshape(R,R);HT=HT+(3.2e-4*rum(30,15)+4.5e-4*np.abs(rum(24,11)+.4*rum(8)))*vg-1.6e-3*np.clip(-fine[:,:,4]/.0022,0,1)**2*(pf>0)   # lana portata: ammaccature larghe un dito, e il fondo delle pieghe piu' stretto della cresta
else:    # lino: fili di grossezza diversa nei due versi, qualche nodo
    nodi=np.clip(rum(7,.75)-2.0,0,1.5)+np.clip(rum(.75,7)-2.0,0,1.5);TR_=.30*rum(13,.7)+.27*rum(.7,13)+.15*rum(30,1.1)+.15*rum(1.1,30)+.34*rum(.6);HT=(TR_+nodi*.9)*4.5e-5
if gia:   # cuoio grasso portato: grana fine, rughe sottili, graffi; il lino resta su fodera e risvolti
    vene=np.exp(-((rum(7)+.5*rum(2.5))/.055)**2)*np.clip(.3+rum(25),0,1);graffi=np.clip(np.maximum.reduce([fibre(g_,11,.5) for g_ in(15,75,140)])-2.3,0,1.2);TL,HL=TR_,HT;TR_=np.where(lino_,TL,.45*rum(.7)+.35*rum(1.6)+.35*rum(4));grana=rum(2.2)+.6*rum(4.5);HT=np.where(lino_,HL,3.6e-5*rum(.8)+8e-5*rum(1.8)+1.0e-4*grana+2.0e-4*rum(9)+4.5e-4*rum(20,45)-1.3e-4*vene-7e-5*graffi)
Hi=riempi((H.reshape(R,R)+HT*TESS)[:,:,None],pi)[:,:,0];gx=cv2.Sobel(Hi,cv2.CV_32F,1,0,ksize=3)/8/m_;gy=cv2.Sobel(Hi,cv2.CV_32F,0,1,ksize=3)/8/m_;bd=cv2.erode(pi,np.ones((3,3),'u1'));gx*=bd;gy*=bd
def combina(a,b):return a/np.sqrt(np.maximum(1-np.minimum(nx**2+ny**2,.8),.2))+b
a_,b_=combina(nx,-gx),combina(ny,-gy);l=np.sqrt(a_**2+b_**2+1);NO=np.dstack([a_/l,b_/l])
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
a1,a2,a3=[np.where(pf>0,fine[:,:,3+i],0) for i in range(3)];cav=np.clip(a1/.0012,-1,1)*.35+np.clip(a2/.003,-1,1)*.4+np.clip(a3/.006,-1,1)*.25   # creste + , fondo delle pieghe -
U3=usu.reshape(R,R);S3=(spo*1.).reshape(R,R) if np.ndim(spo) else np.zeros((R,R));chi=1+.014*rum(60)+.014*rum(18)+.018*rum(5)+(.15*TR_*TESS if ca else .16*TR_*TESS if fa_ else np.where(lino_,.105,.050)*TR_*TESS if gia else (.105*TR_+.07*nodi)*TESS)+np.clip(cav,-1,1)*(.20 if ca else .08)+(.20 if ca else .1)*np.maximum(U3,0)+.7*np.minimum(U3,0)
C=(np.where(lino_[:,:,None],lin(np.array([146,128,105.])/255),lin(BASE/255)) if gia else lin(BASE/255)[None,None])*np.clip(chi,.15,1.6)[:,:,None]
if gia:   # il colore del cuoio non e' mai uno solo: macchie piu' brune, creste e bordi schiariti dall'uso
    cu_=~lino_;die_=(ls((fi+.03)/.07)*(1-ls(gm/.05))).reshape(R,R);br_=np.clip(.38+.20*rum(60)+.20*rum(18)+.24*rum(6)+.17*grana+.22*die_,0,.95)*cu_;C=C*(1-.14*die_*cu_)[:,:,None];C=C*(1-br_[:,:,None]*.7)+lin(np.array([84,54,35.])/255)*(br_*.7)[:,:,None];ch_=np.clip(.36*np.clip(cav,0,1)*np.clip(1+.5*rum(7)+.25*grana,0,2)+.08*np.clip(rum(11)+.5*grana-.5,0,2)+.38*np.clip(U3,0,1)*(.6+.4*rum(8))+.30*vene+.35*graffi,0,.75)*cu_*(pf>0);C=C*(1-ch_[:,:,None])+lin(np.array([158,112,70.])/255)*ch_[:,:,None]
cor=(np.abs(gr[:,:,10]-.75)<.01);C=np.where(cor[:,:,None],lin(np.array([128,98,66.])/255)*np.clip(chi,.5,1.5)[:,:,None],C);C=C*(1-.22*(PELI*(pf>0))[:,:,None])+lin(np.array([104,86,70.] if ca else [150,140,112.])/255)*.22*(PELI*(pf>0))[:,:,None] if ca or fa_ else C;F_=cv2.GaussianBlur(filo.reshape(R,R),(0,0),.5)[:,:,None]*.75;C=C*(1-F_)+lin(FILO/255)*F_
ASC=1-ls(2.1-np.linalg.norm(np.c_[np.abs(px),py,pz]-[.172,.03,1.285],axis=1)/.05).reshape(R,R) if not(ca or fa_ or gia) else 1.   # l'ascella a riposo e' una piega, a braccio alzato si apre: niente ombra ne' sporco cotti li', si vedrebbero come una macchia
S3=S3*ASC;S3=np.clip(S3*((1+.14*rum(9)+.30*rum(50)) if gia else (1+.45*rum(14)+.25*rum(40))),0,.8)*(pf>0);C=C*(1-S3[:,:,None])+lin((np.array([84,70,56.]) if ca else np.array([96,84,62.]) if fa_ else np.array([78,49,33.]) if gia else np.array([122,104,82.]))/255)*S3[:,:,None]
LU=np.clip((1-.45*np.clip(-U3,0,1) if fa_ else 1)+np.minimum(a2/.004,0)*.42+np.minimum(a3/.008,0)*(.5 if ca else .22)+np.minimum(a1/.0015,0)*(.25 if ca else .15),.28,1);LU=1-(1-LU)*ASC;LU=cv2.GaussianBlur((LU*(1-.72*np.clip(gr[:,:,11]-1,0,1))).astype('f'),(0,0),1.0);   # l'interno di polsi e orli sta in ombra
ru=np.clip((.93 if ca or fa_ else np.where(lino_,.90,.76+.05*rum(12)) if gia else .88)-.05*np.maximum(cav,0)-.10*np.maximum(U3,0),0,1)
if ca:
    av_=(np.exp(-((ztop-.030-pz)/.022)**2)*np.clip(r_,-1.5,1.5)*cas).reshape(R,R)[:,:,None];C=C*np.clip(1+.16*av_,.6,1.3)
salva=lambda n,i:cv2.imwrite(f'texture/{n_c}_{n}.png',(np.clip(riempi(i if i.ndim==3 else i[:,:,None],pi)[::-1],0,1)*255+.5).astype('u1')[:,:,::-1])
salva('colore',srgb(C).astype('f'));salva('normale',np.dstack([NO*.5+.5,np.ones((R,R))]).astype('f'));salva('orm',np.dstack([np.ones((R,R)),ru,np.zeros((R,R))]).astype('f'));salva('luce',np.repeat(LU[:,:,None],3,2))
pickle.dump(dict(x=x,n=nn,ta=np.c_[T,wt],uv=UVA,uv2=UVM,w=W_,i=TR,strato=ST,forme=FO,osso=OS,B=B),open(f've/{n_c}_gioco.pkl','wb'));print(n_c,'punti',len(x),'triangoli',len(TR),'forme',len(FO))
