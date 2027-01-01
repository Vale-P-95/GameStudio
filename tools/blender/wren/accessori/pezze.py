"""Parti comuni a stivali, bracciale e cintura: superfici a griglia con misure in metri, cordoni, fogli di texture, maglia per il gioco."""
import sys,os,numpy as np,cv2
Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.join(os.path.dirname(Q),'vestiti'),os.path.join(os.path.dirname(Q),'corpo-nuovo')]
from scipy.spatial import cKDTree
mm=.001;ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));u_=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
lin=lambda v:np.where(v<=.04045,v/12.92,((np.maximum(v,0)+.055)/1.055)**2.4);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
def normali(P,salda=True):
    """normali di una griglia (righe, colonne, 3); i punti che coincidono (giunzioni, punte) hanno la stessa"""
    a,b=P[:-1,:-1],P[1:,1:];c,d=P[:-1,1:],P[1:,:-1];f=np.cross(b-a,d-c);n=np.zeros_like(P);n[:-1,:-1]+=f;n[1:,1:]+=f;n[:-1,1:]+=f;n[1:,:-1]+=f
    if salda:
        k=np.unique((P.reshape(-1,3)*2e5).round().astype(np.int64),axis=0,return_inverse=True)[1].ravel();s=np.zeros((k.max()+1,3));np.add.at(s,k,n.reshape(-1,3));n=s[k].reshape(P.shape)
    return u_(n)
def ricampiona(P,t):
    """punti di una linea alle distanze t (frazioni della lunghezza)"""
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return np.stack([np.interp(np.asarray(t)*s[-1],s,P[:,i]) for i in range(P.shape[1])],1)
def curva(P,n):
    from scipy.interpolate import PchipInterpolator,CubicSpline
    P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return ricampiona(CubicSpline(s,P)(np.linspace(0,s[-1],n*6)),np.linspace(0,1,n))
def cordone(P,r,k=8,chiuso=False,piatto=1.,su=None):
    """tubo lungo la linea P; r numero o per punto. Le punte si chiudono"""
    P=np.asarray(P,float);n=len(P);r=np.broadcast_to(r,(n,)).astype(float).copy()
    t=u_(np.roll(P,-1,0)-np.roll(P,1,0)) if chiuso else u_(np.gradient(P,axis=0))
    if su is None:
        a=np.zeros((n,3));q=np.cross(t[0],[0.3,.5,.8]);q=u_(q);a[0]=q
        for i in range(1,n):q=q-t[i]*(q@t[i]);q=u_(q);a[i]=q
    else:a=u_(su-t*(su*t).sum(1)[:,None])
    b=np.cross(t,a);w=np.linspace(0,2*np.pi,k+1);R=P[:,None]+(np.cos(w)[None,:,None]*a[:,None]*piatto+np.sin(w)[None,:,None]*b[:,None])*r[:,None,None]
    if chiuso:R=np.concatenate([R,R[:1]]);
    else:
        pa,pb=P[0]-t[0]*r[0]*.5,P[-1]+t[-1]*r[-1]*.5;R=np.concatenate([np.repeat(pa[None,None],k+1,1),R,np.repeat(pb[None,None],k+1,1)])
    R[:,-1]=R[:,0];return R
class Pezza:
    """P: griglia fitta (righe v, colonne u, 3). passo: una riga/colonna ogni quante va nel gioco. disegno(S): riempie S.H (m), S.filo, S.usura, S.sporco"""
    def __init__(s,nome,P,pezzo,base,strato=2,passo=(1,1),disegno=None,verso=None,metallo=0.,ruv=.62,scala=1.,pesi=None,righe=None,colonne=None,n=None):
        s.nome,s.P,s.pezzo,s.base,s.strato,s.disegno,s.metallo,s.ruv,s.scala,s.pesi=nome,np.asarray(P,float),pezzo,np.array(base,float),strato,disegno,metallo,ruv,scala,pesi
        h,w=s.P.shape[:2];s.ir=np.unique(np.r_[np.arange(0,h,passo[0]),h-1]) if righe is None else np.asarray(righe);s.ic=np.unique(np.r_[np.arange(0,w,passo[1]),w-1]) if colonne is None else np.asarray(colonne)
        s.N=normali(s.P) if n is None else n
        if verso is None:c=s.P.mean(1,keepdims=True);f=np.sign((s.N*(s.P-c)).sum())
        else:f=np.sign((s.N*np.asarray(verso)).sum())
        s.N*=f;s.f=f;s.su=np.linalg.norm(np.diff(s.P,axis=1),axis=2);s.sv=np.linalg.norm(np.diff(s.P,axis=0),axis=2)
        s.lu=np.percentile(s.su.sum(1),80);s.lv=np.percentile(s.sv.sum(0),80);s.Nb=normali(s.P[np.ix_(s.ir,s.ic)])*f
        s.U=np.c_[np.zeros(h),np.cumsum(s.su,1)];s.V=np.r_[np.zeros((1,w)),np.cumsum(s.sv,0)]
class Foglio:
    def __init__(s,nome,pezze,lato_px=2048,seme=3):s.nome,s.p,s.R,s.rng=nome,pezze,lato_px,np.random.default_rng(seme);s.disponi()
    def disponi(s):
        """scaffali; cerca la scala piu' grande che ci sta tutta"""
        R=s.R;M=5
        def prova(k):
            o={};x=y=M;h=0
            for i in sorted(range(len(s.p)),key=lambda i:-min(s.p[i].lu,s.p[i].lv)*s.p[i].scala):
                q=s.p[i];w,l=int(np.ceil(q.lu*q.scala*k))+2,int(np.ceil(q.lv*q.scala*k))+2;g=l>w   # lunghe per il largo
                if g:w,l=l,w
                if w>R-2*M:w=R-2*M
                if x+w+M>R:x=M;y+=h+M;h=0
                if y+l+M>R:return None
                o[i]=(x,y,w,l,g);x+=w+M;h=max(h,l)
            return o
        a,b=50.,60000.
        for _ in range(40):
            m=(a+b)/2
            if prova(m):a=m
            else:b=m
        s.pos=prova(a);s.k=a;print(s.nome,'mm per pixel',round(1000/a,3))
    def rum(s,h,w,sx,sy=None):
        """rumore morbido che si richiude in orizzontale; le macchie larghe si fanno in piccolo e si ingrandiscono"""
        sy=sy or sx;f=max(1,int(min(sx,sy)/4));a,b=h//f+2,w//f+2;m=min(b,int(4*sx/f)+2);r=np.pad(s.rng.normal(size=(a,b)).astype('f'),((0,0),(m,m)),'wrap');r=cv2.GaussianBlur(r,(0,0),max(sx/f,.3),sigmaY=max(sy/f,.3))[:,m:m+b]
        if f>1:r=cv2.resize(np.c_[r,r[:,:1]],(w,h),interpolation=cv2.INTER_CUBIC)
        else:r=r[:h,:w]
        return r/max(r.std(),1e-9)
    def rum3(s,S,k):
        """come rum, ma steso sulla forma vera da tre lati: non si strizza sulla punta del piede ne' nelle pieghe"""
        if not hasattr(S,'tre'):
            w=np.abs(S.N)**4;w/=w.sum(2,keepdims=True);q=(S.P-S.P.reshape(-1,3).min(0))*k+2;S.lato3=int(q.max())+4;S.tre=[(q[:,:,a].astype('f'),q[:,:,b].astype('f'),w[:,:,c]) for a,b,c in((1,2,0),(0,2,1),(0,1,2))]   # il rumore non si ripete: dove ricomincia si vedrebbe una riga
        def r(mmx,mmy=None):
            n=s.rum(S.lato3,S.lato3,mmx*mm*k,(mmy or mmx)*mm*k);o=0;q=0
            for a,b,w in S.tre:o=o+w*cv2.remap(n,a,b,cv2.INTER_LINEAR);q=q+w*w
            return o/np.sqrt(q)
        return r
    def dipingi(s,filo_col,cartella):
        R=s.R;C=np.zeros((R,R,3),'f');NO=np.full((R,R,2),.5,'f');OR=np.zeros((R,R,3),'f');LU=np.ones((R,R),'f')
        for i,q in enumerate(s.p):
            x,y,w,l,g=s.pos[i]
            if g:w,l=l,w
            e=4;jx=(np.arange(-e,w+e)+.5)/w;jy=(np.arange(-e,l+e)+.5)/l;jx,jy=np.clip(jx,0,1),np.clip(jy,0,1);h_,w_=q.P.shape[:2];mx,my=np.meshgrid((jx*(w_-1)).astype('f'),(jy*(h_-1)).astype('f'))
            cam=lambda a:np.dstack([cv2.remap(a[:,:,j].astype('f'),mx,my,cv2.INTER_LINEAR) for j in range(a.shape[2])]) if a.ndim==3 else cv2.remap(a.astype('f'),mx,my,cv2.INTER_LINEAR)
            bx=np.interp(jx*(w_-1),q.ic,np.arange(len(q.ic)));by=np.interp(jy*(h_-1),q.ir,np.arange(len(q.ir)));gx,gy=np.meshgrid(bx.astype('f'),by.astype('f'));bas=lambda a:np.dstack([cv2.remap(a[:,:,j].astype('f'),gx,gy,cv2.INTER_LINEAR) for j in range(3)])
            S=type('S',(),{})();S.P=cam(q.P);N=u_(cam(q.N));S.N=N;S.U=cam(q.U);S.V=cam(q.V);S.LU=cam(np.repeat(q.U[:,-1:],w_,1));S.LV=cam(np.repeat(q.V[-1:],h_,0));S.a,S.b=np.meshgrid(jx,jy);S.f=s;S.q=q;h,ww=S.a.shape
            S.H=np.zeros((h,ww),'f');S.filo=np.zeros((h,ww),'f');S.usura=np.zeros((h,ww),'f');S.sporco=np.zeros((h,ww),'f');S.luce=np.ones((h,ww),'f');S.tinta=np.ones((h,ww,3),'f');S.ruv=np.full((h,ww),q.ruv,'f')
            k=s.k*q.scala;S.r=lambda mmx,mmy=None:s.rum(h,ww,mmx*mm*k,(mmy or mmx)*mm*k)
            if getattr(q,'tre',0):S.r=s.rum3(S,k)
            if hasattr(q,'P0'):S.P0=cam(q.P0);S.Pb=bas(q.P[np.ix_(q.ir,q.ic)])   # Pb: dove il punto finisce davvero sulla griglia di gioco
            if q.disegno:q.disegno(S)
            # cavita' dalla griglia fitta: fondo delle pieghe scuro, creste consumate
            if min(q.P.shape[:2])>40:
                d=q.P;ch=np.abs(d[:,0]-d[:,-1]).max()<1e-6;b_=24 if ch else 0;sf=lambda g_:np.dstack([cv2.GaussianBlur(np.pad(d[:,:-1,j],((0,0),(b_,b_+1)),'wrap') if ch else d[:,:,j],(0,0),g_)[:,b_:b_+w_] for j in range(3)]);m1,m2=sf(3),sf(7);c1=cam(((d-m1)*q.N).sum(2))/.0016;c2=cam(((d-m2)*q.N).sum(2))/.0040;cav=np.clip(.5*np.clip(c1,-1,1)+.6*np.clip(c2,-1,1),-1,1)*getattr(q,'forza_cav',1.)
            else:cav=np.zeros((h,ww),'f')
            S.cav=cav
            if not q.metallo and q.strato<6:
                vene=np.exp(-((S.r(5)+.5*S.r(1.8))/.06)**2)*np.clip(.2+S.r(18),0,1);grana=S.r(1.5)+.6*S.r(3);S.H+=(5e-5*S.r(.9)+6e-5*grana+1.4e-4*S.r(6)+2.2e-4*S.r(16)-1.0e-4*vene)*getattr(q,'grana',1.)
                # cuoio ingrassato: il colore non e' mai uno solo
                br=np.clip(.34+.17*S.r(40)+.17*S.r(13)+.17*S.r(4.5)+.10*grana-.40*np.minimum(cav,0),0,.95);B=lin(q.base/255);c=np.ones((h,ww,3))*B*(1+.05*S.r(.8)+.05*S.r(2.5))[:,:,None];c=c*(1-br[:,:,None]*.62)+lin(q.base*[.62,.58,.56]/255)*(br*.62)[:,:,None]
                gr=np.clip(np.maximum(S.r(.5,7),S.r(7,.5))-2.5,0,1);ch=np.clip(.34*np.clip(cav,0,1)*np.clip(1+.5*S.r(5)+.2*grana,0,2)+.07*np.clip(S.r(8)+.4*grana-.5,0,2)+.50*np.clip(S.usura,0,1)*np.clip(.75+.35*S.r(4)+.15*grana,0,1.5)+.34*vene+.46*gr,0,.8);c=c*(1-ch[:,:,None])+lin(np.minimum(q.base*[1.50,1.47,1.42],255)/255)*ch[:,:,None];S.ruv=S.ruv-.10*ch+.05*br
                c=c*(1+.75*np.minimum(S.usura,0))[:,:,None];sp=np.clip(S.sporco*(1+.35*S.r(7)+.25*S.r(25)),0,.85);c=c*(1-sp[:,:,None])+lin(np.array([104,90,72.])/255)*sp[:,:,None];S.ruv=S.ruv+.18*sp
            else:c=np.ones((h,ww,3))*lin(q.base/255)*(1+.75*np.minimum(S.usura,0)+.6*np.maximum(S.usura,0))[:,:,None]
            c=c*S.tinta;F=cv2.GaussianBlur(S.filo,(0,0),.45)[:,:,None]*.85;c=c*(1-F)+lin(np.array(filo_col)/255)*F;S.luce*=1-.55*np.clip(-cav,0,1)
            # rilievo: normale della griglia fitta vista da quella di gioco, piu' l'altezza
            Nb=u_(bas(q.Nb));Tu=np.gradient(S.P,axis=1);Tv=np.gradient(S.P,axis=0);du,dv=np.maximum(np.linalg.norm(Tu,axis=2),.05/k),np.maximum(np.linalg.norm(Tv,axis=2),.05/k);T=u_(Tu-Nb*(Tu*Nb).sum(2)[:,:,None]);B_=np.cross(Nb,T)*q.f
            Hx=np.gradient(S.H,axis=1)/du;Hy=np.gradient(S.H,axis=0)/dv;nx,ny,nz=(N*T).sum(2),(N*B_).sum(2),np.maximum((N*Nb).sum(2),.3)
            if g:pass
            a,b=nx/nz-Hx,ny/nz-Hy;
            # lungo v la UV sale con la riga: in glTF (v in giu') la bitangente e' -v, in Godot la mappa vuole +v in su
            r=np.sqrt(a*a+b*b+1);a,b=np.clip(a/r,-.95,.95),np.clip(b/r,-.95,.95);n2=np.dstack([a,b])
            out=(c,n2,np.dstack([np.ones((h,ww)),np.clip(S.ruv-.0*S.H,.05,1),np.full((h,ww),q.metallo)]),S.luce)
            if g:out=(c.transpose(1,0,2),np.dstack([b,a]).transpose(1,0,2),out[2].transpose(1,0,2),S.luce.T)
            X0,Y0=x-e,y-e;hh,wh=out[0].shape[:2];sy,sx=slice(Y0,Y0+hh),slice(X0,X0+wh);C[sy,sx]=out[0];NO[sy,sx]=out[1]*[.5,.5]+.5;OR[sy,sx]=out[2];LU[sy,sx]=out[3]
        sal=lambda n,i:cv2.imwrite(f'{cartella}/{s.nome}_{n}.png',(np.clip(i,0,1)*255+.5).astype('u1')[:,:,::-1])
        sal('colore',srgb(C));sal('normale',np.dstack([NO[:,:,0],1-NO[:,:,1],np.ones((R,R))]));sal('orm',OR);sal('luce',np.repeat(LU[:,:,None],3,2))
    def maglia(s):
        """pezzo -> x, n, ta, uv (glTF, v in giu'), uv2 in metri, i, strato, pezza"""
        o={}
        for i,q in enumerate(s.p):
            x0,y0,w,l,g=s.pos[i];P=q.P[np.ix_(q.ir,q.ic)];h,c=P.shape[:2];a,b=np.meshgrid(q.ic/(q.P.shape[1]-1),q.ir/(q.P.shape[0]-1))
            uv=np.dstack([x0+a*w,y0+b*l] if not g else [x0+b*w,y0+a*l])/s.R;m2=np.dstack([(q.U2 if hasattr(q,'U2') else q.U)[np.ix_(q.ir,q.ic)],q.V[np.ix_(q.ir,q.ic)]])
            if g:m2=m2[:,:,::-1]
            k=np.arange(h*c).reshape(h,c);A,B,D,E=k[:-1,:-1].ravel(),k[:-1,1:].ravel(),k[1:,1:].ravel(),k[1:,:-1].ravel();X=P.reshape(-1,3);N=q.Nb.reshape(-1,3);t=np.r_[np.c_[A,B,D],np.c_[A,D,E]];ar=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);ok=np.linalg.norm(ar,axis=1)>1e-12;t,ar=t[ok],ar[ok];gi=(ar*N[t].sum(1)).sum(1)<0;t[gi]=t[gi][:,::-1]
            Tu=np.gradient(P,axis=1 if not g else 0).reshape(-1,3);Tv=np.gradient(P,axis=0 if not g else 1).reshape(-1,3);T=Tu-N*(Tu*N).sum(1)[:,None];ba=np.linalg.norm(T,axis=1)<1e-9;T[ba]=np.cross(Tv[ba],N[ba]);z=np.linalg.norm(T,axis=1)<1e-9;T[z]=np.cross(N[z],[.3,.5,.8]);T=u_(T)
            # +bitangente = verso l'alto dell'immagine = -v
            sg=np.where((np.cross(N,T)*-Tv).sum(1)>=0,1.,-1.);sg[:]=1. if np.median(sg)>=0 else -1.
            d=dict(x=X,n=N,ta=np.c_[T,sg],uv=uv.reshape(-1,2),uv2=m2.reshape(-1,2),i=t,strato=np.full(len(X),q.strato),pez=np.full(len(X),i))
            o.setdefault(q.pezzo,[]).append(d)
        r={}
        for n,L in o.items():
            b=np.cumsum([0]+[len(d['x']) for d in L]);r[n]={k:np.concatenate([d[k] for d in L]) for k in L[0] if k!='i'};r[n]['i']=np.concatenate([d['i']+b[j] for j,d in enumerate(L)])
        return r
def punti(S,d,lungo,passo=4.2,r=.55,prof=.45,su=.45,dove=True,pieno=.64):
    """fila di punti cuciti: d distanza dalla riga (m), lungo la riga (m)"""
    t=np.mod(lungo/(passo*mm),1);m=np.exp(-(d/(r*mm))**2)*ls(t/.13)*(1-ls((t-pieno)/.13))*dove;S.H-=prof*mm*np.exp(-(d/(1.3*mm))**2)*dove;S.H+=su*mm*m;S.filo=np.maximum(S.filo,m.astype('f'));S.usura-=(.35*np.exp(-(d/(1.1*mm))**2)*(1-m)*dove).astype('f')
def solco(S,d,prof=.8,largo=.8,dove=True,scuro=.5):
    S.H-=prof*mm*np.exp(-(d/(largo*mm))**2)*dove;S.usura-=(scuro*np.exp(-(d/(largo*1.1*mm))**2)*dove).astype('f')
def lembo(S,d,alto=1.,dove=True):
    """d<0 sotto, d>0 sopra: un pezzo di cuoio che sta sopra l'altro"""
    S.H+=(alto*mm*ls((d+.4*mm)/(.9*mm))*dove).astype('f');S.usura-=(.55*np.exp(-((d+.7*mm)/(.8*mm))**2)*dove).astype('f');S.usura+=(.5*np.exp(-((d-.9*mm)/(1.1*mm))**2)*dove).astype('f')
def foro(S,d,r=1.6):S.H-=1.5*mm*(1-ls((d/mm-r+.5)/.8));S.H+=.35*mm*np.exp(-((d/mm-r-.7)/.6)**2);S.usura-=(.95*(1-ls((d/mm-r+.3)/.7))).astype('f')
def pannello(P,N,sp,lab=.010,lati='udsg'):
    """foglio di cuoio con il suo spessore: bordo arrotondato e un labbro che rientra sotto. u d = prima e ultima colonna, s g = prima e ultima riga"""
    def ext(P,N,a=0,b=0):   # prolunga oltre l'ultima colonna
        e=P[:,-1];n=N[:,-1];t=u_(e-P[:,-2]);t=u_(t-n*(t*n).sum(1)[:,None])
        if not a and not b and len(t)>40:t[:8]=t[8];t[-8:]=t[-9]   # dove l'angolo e' smussato il labbro non segue lo smusso
        if a:t[:a]=t[a]   # negli angoli il labbro prende la direzione del foglio, non quella del bordo gia' piegato
        if b:t[-b:]=t[-b-1]
        D=np.zeros(len(e))
        if a:D[:5]=[1,1,.88,.5,.12]
        if b:D[-5:]=[.12,.5,.88,1,1]
        A=[e+t*f-n*sp*np.maximum(k-D,0)[:,None] for f,k in((sp*.30,.12),(sp*.42,.5),(sp*.30,.88),(0,1),(-lab,1))];return np.concatenate([P,np.stack(A,1)],1),np.concatenate([N,np.repeat(n[:,None],5,1)],1)
    f=lambda a,ax:np.flip(a,ax)
    if 'd' in lati:P,N=ext(P,N)
    if 'u' in lati:P,N=ext(f(P,1),f(N,1));P,N=f(P,1),f(N,1)
    T=lambda a:a.transpose(1,0,2)
    k=(5*('u' in lati),5*('d' in lati))
    if 'g' in lati:P,N=ext(T(P),T(N),*k);P,N=T(P),T(N)
    if 's' in lati:P,N=ext(f(T(P),1),f(T(N),1),*k);P,N=T(f(P,1)),T(f(N,1))
    # negli angoli i due bordi si incontrano: tondi, non a punta
    ng,ns=5*('g' in lati),5*('s' in lati)
    for ri,ro,va in((ns,slice(0,ns),ns),(P.shape[0]-1-ng,slice(P.shape[0]-ng,P.shape[0]),ng)):
        for ci_,co,vb in((k[0],slice(0,k[0]),k[0]),(P.shape[1]-1-k[1],slice(P.shape[1]-k[1],P.shape[1]),k[1])):
            if not va or not vb:continue
            c=P[ri,ci_];n=u_(N[ri,ci_]);d=P[ro,co]-c;o=(d@n)[:,:,None];t=d-o*n;l=np.linalg.norm(t,axis=2,keepdims=True);P=P.copy();P[ro,co]=c+t*np.minimum(1,sp*.85/np.maximum(l,1e-9))+n*np.clip(o,-sp*1.05,0)
    return P,N
def scelta(n,passo,lati):
    """righe da tenere nel gioco: il dentro a passi, i cinque punti del bordo quasi tutti"""
    a=5 if lati[0] else 0;b=n-(5 if lati[1] else 0);q=np.unique(np.r_[np.arange(a,b,passo),b-1]);r=[] if not lati[0] else [0,1,3];t=[] if not lati[1] else [n-4,n-2,n-1];return np.array(sorted(r+q.tolist()+t))
