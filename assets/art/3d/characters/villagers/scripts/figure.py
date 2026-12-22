"""figure.py nome... : dalle tre basi agli otto paesani. Corporatura, volto, colori, capi e oggetti.
Scrive fig/<nome>.pkl (parti con pesi e giunti) e fig/<nome>_{testa,corpo,extra}.png"""
import sys,os,pickle;sys.path[:0]=['/home/user/work','/home/user/work/s']
from scheletro import *; from parti import *
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter,gaussian_filter1d
from mathutils.bvhtree import BVHTree; from mathutils import Vector
os.makedirs(W+'fig',exist_ok=True); O=OSSA.index; NB=len(OSSA)
ZN=dict(pim=['pelle','capelli','tunica','calzoni'],uomo=['pelle','capelli','camicia','gilet','calzoni','cintura','stivali'],donna=['pelle','capelli','camicia','corpetto','gonna','stivali'])
lab=lambda c:cv2.cvtColor(np.clip(c,0,255).astype('f').reshape(1,-1,3)/255,cv2.COLOR_RGB2LAB)[0]
rgb=lambda c:cv2.cvtColor(c.astype('f').reshape(1,-1,3),cv2.COLOR_LAB2RGB)[0]*255
def peso1(o,n): w=np.zeros((n,NB)); w[:,O(o)]=1; return w
class Fig:
    def __init__(s,nome,base,seme=1):
        s.nome,s.base,s.rg=nome,base,RNG(seme); d=carica(base,'2'); s.P,s.F,s.UV,s.T,s.chi=d['P'].astype(float),d['F'],d['UV'],d['testa'],d['chi']; s.V=np.load(f'{W}base/{base}_W.npy').astype(float); s.R=giunti(base)
        s.img={k:np.asarray(Image.open(f'{W}base/{base}_{k}_BC2.png')).astype('f') for k in('testa','corpo')}; s.Z={k:np.asarray(Image.open(f'{W}base/{base}_{k}_zone.png')) for k in s.img}
        s.N={k:np.asarray(Image.open(f'{W}base/{base}_{k}_N2.png').convert('RGB')) for k in s.img}; s.tav=json.load(open(f'{W}base/{base}_zone.json')); s.P0=s.P.copy(); s.polpastrelli() if base!='uomo' else None; s.pz=pickle.load(open(f'{W}base/{base}_pezzi.pkl','rb')); s.attrezzo=[]
        for q in s.pz: q['W']=peso1('DEF-head',len(q['P'])); q['UV']=np.asarray(q['UV'],float)
        s.tex={}
        for k in s.img:
            mm=s.T if k=='testa' else ~s.T; m=raster(s.UV[mm],s.img[k].shape[0]); jj,ii,t,p=posiz(s.UV[mm],s.P0,s.F[mm],m); s.tex[k]=(m,jj,ii,p)
        if base=='donna':                                # orlo blu delle calze rimasto sotto la gonna: torna pelle
            m,jj,ii,p=s.tex['corpo']; im=s.img['corpo']; a=s.R['DEF-shin.L']; r=np.hypot(abs(p[:,0])-.100,p[:,1]-.024); g=r<.085; pel=g&(p[:,2]>.19)&(p[:,2]<.235); q=g&(p[:,2]>.245)&(p[:,2]<.42); im[jj[q],ii[q]]=np.median(im[jj[pel],ii[pel]],0)*np.clip(1-(p[q][:,2]-.25)*6,.5,1)[:,None]; s.Z['corpo']=s.Z['corpo'].copy(); s.Z['corpo'][jj[q],ii[q]]=ZN['donna'].index('pelle')
            i_=ZN['donna'].index; q=~(r<.1)&(p[:,2]>.262)&(p[:,2]<.60)&(abs(p[:,0])<.30)&(s.Z['corpo'][jj,ii]!=i_('gonna')); gn=(p[:,2]<.5)&(s.Z['corpo'][jj,ii]==i_('gonna')); im[jj[q],ii[q]]=np.median(im[jj[gn],ii[gn]],0)*.85; s.Z['corpo'][jj[q],ii[q]]=i_('gonna')     # fodera
    def polpastrelli(s):
        """arrotonda la punta delle dita, tagliata piatta nelle basi"""
        for l in 'LR':
            for f in('f_index','f_middle','f_ring','f_pinky','thumb'):
                o=f'DEF-{f}.03.{l}'; a,b=s.R[o]; ax=(b-a)/np.linalg.norm(b-a); q=np.nonzero(s.V[:,O(o)]>.25)[0]
                if len(q)<12: continue
                u=s.P[q]@ax; m=u.max(); c=s.P[q][u>m-.004].mean(0); d=s.P[q]-c; e=d@ax; lat=d-np.outer(e,ax); R=max(np.percentile(np.linalg.norm(lat,axis=1),85),.004); t=np.clip((u-(m-R))/R,0,1); k=np.sqrt(1-.80*t**2.2); s.P[q]=c+np.outer(e,ax)+lat*k[:,None]
    # ---- colore (sulle posizioni della base)
    def tinta(s,z,col=None,k=1.,disegno=None,tav=True):
        """zona -> colore medio col (hex) mantenendo ombre e grana; senza col si porta al colore della tavola"""
        if z in s.tav: c0=np.array(s.tav[z][1]); c1=lab(hexc(col))[0] if col else np.array(s.tav[z][0])*.5+c0*.5; c1=np.array([max(c1[0],c0[0])+(4 if z=='pelle' and s.base!='pim' else 0),*c1[1:]]) if not col else c1
        zi=ZN[s.base].index(z)
        for n,im in s.img.items():
            m,jj,ii,p=s.tex[n]; M=(s.Z[n]==zi).astype('f'); 
            if M.sum()<50: continue
            M=cv2.GaussianBlur(cv2.dilate(M,np.ones((3,3))),(0,0),im.shape[0]/1600)[jj,ii]; q=M>.02; L=lab(im[jj[q],ii[q]]); new=c1+(L-c0)*np.array([k,k*.8,k*.8]); 
            new[:,0]=np.where(new[:,0]>92,92+(new[:,0]-92)*.2,np.maximum(new[:,0],3)); r=rgb(new)
            if disegno is not None: r=disegno(p[q],r)
            im[jj[q],ii[q]]=im[jj[q],ii[q]]*(1-M[q,None])+r.clip(0,255)*M[q,None]
        if z=='pelle':
            for q in s.pz:
                if q.get('gruppo')=='pelle': L=lab(q['img']); q['img']=rgb(c1+(L-c0)).reshape(q['img'].shape).clip(0,255)
        if z=='capelli':
            for q in s.pz:
                if q.get('gruppo')=='sopracciglia': g=q['img']; L=lab(g); m0=L.mean(0); t=c1*np.array([.85,1,1]) if c1[0]<60 else c1*np.array([.9,1,1]); q['img']=rgb(t+(L-m0)*1.1).reshape(g.shape).clip(0,255)
    def velo(s,c,r,col,f,k='testa',zona=0):
        """macchia sfumata di colore (gote, naso)"""
        m,jj,ii,p=s.tex[k]; 
        for sx in((1,-1) if abs(c[0])>.004 else (1,)):
            d=(((p-np.array(c)*[sx,1,1])/np.array(r))**2).sum(1); q=(d<6)&(s.Z[k][jj,ii]==zona); w=(np.exp(-d[q])*f)[:,None]; s.img[k][jj[q],ii[q]]=s.img[k][jj[q],ii[q]]*(1-w)+hexc(col)*w
    def rughe(s,L,largo=.0011,forza=.45,col='#5A3018'):
        """linee sottili dipinte sulla pelle: L = liste di punti (x,z) in vista frontale, specchiate; spessore affusolato"""
        m,jj,ii,p=s.tex['testa']; q=np.nonzero((p[:,1]<-.02)&(s.Z['testa'][jj,ii]==0))[0]
        for a in L:
            for sx in(1,-1):
                c=spline(np.array([(sx*u,0,v) for u,v in a]),40)[:,[0,2]]; dd,k=cKDTree(c).query(p[q][:,[0,2]],distance_upper_bound=largo*3); g=np.isfinite(dd); t=k[g]/39; w=(np.exp(-(dd[g]/(largo*(.25+.75*np.sin(np.pi*t))))**2)*forza)[:,None]; h=q[g]; s.img['testa'][jj[h],ii[h]]=s.img['testa'][jj[h],ii[h]]*(1-w)+hexc(col)*w
    def liscia(s,quanto,zmin,zmax):
        """pelle piu' giovane: attenua rughe dipinte e rilievo nella fascia di quota"""
        m,jj,ii,p=s.tex['testa']; q=(p[:,2]>zmin)&(p[:,2]<zmax)&(p[:,1]<-.02)&(s.Z['testa'][jj,ii]==0); M=np.zeros(m.shape,'f'); M[jj[q],ii[q]]=1; M=cv2.erode(M,np.ones((9,9))); im=s.img['testa']; b=cv2.GaussianBlur(im*M[...,None],(0,0),22)/np.maximum(cv2.GaussianBlur(M,(0,0),22),1e-3)[...,None]; w=(cv2.GaussianBlur(M,(0,0),10)*M*quanto)[...,None]; s.img['testa']=im*(1-w)+b*w
        n=s.N['testa']; w=cv2.resize(w[...,0],n.shape[1::-1])[...,None]; s.N['testa']=(n*(1-w)+np.array([128,128,255])*w).astype(np.uint8)
    def iride(s,col):
        for q in s.pz:
            if 'Occhio' in q['nome']:
                g=q['img'].copy(); S=g.shape[0]; y,x=np.mgrid[0:S,0:S]; r=np.hypot((x+.5)/S*2-1,(y+.5)/S*2-1)*2.1; M=(r<1.04)&(g.min(2)<200); L=lab(g[M]); c=lab(hexc(col))[0]; e=L[:,0]>14; m0=np.median(L[e],0); L[e]=c+(L[e]-m0)*[1,.7,.7]; g[M]=rgb(L).clip(0,255); q['img']=g
    # ---- forma
    def volto(s,G):
        """G: (centro, raggi, spostamento, scala) gaussiane specchiate, solo sulla testa"""
        ht=s.V[:,O('DEF-head')]; D=np.zeros_like(s.P)
        def camp(P):
            D=np.zeros_like(P)
            for c,r,t,k in G:
                for sx in((1,-1) if abs(c[0])>.004 else (1,)):
                    m=np.array([sx,1,1]); d=P-np.array(c)*m; w=np.exp(-((d/np.array(r))**2).sum(1))[:,None]; D+=w*(np.array(t)*m+d*(np.array(k)-1))
            return D
        s.P+=camp(s.P)*ht[:,None]
        for q in s.pz:
            if 'Occhio' in q['nome'] or 'Palpebra' in q['nome']: 
                sx=np.sign(q['P'][:,0].mean()); c=min(({'pim':(.065,-.121,1.039),'uomo':(.048,-.119,1.544),'donna':(.044,-.096,1.609)}[s.base],),key=len); c=np.array(c)*[sx,1,1]; e=np.eye(3)*.004; g=np.mean([((camp((c+a)[None])-camp((c-a)[None]))[0]@a)/(2*a@a) for a in e]); q['P']=q['P']+camp(c[None])+(q['P']-c)*g
            else: q['P']=q['P']+camp(q['P'])
    def barba(s,lung,largo=1.,avanti=0.,bocca=None,cima=None):
        """allunga (o accorcia) la barba scolpita: la zona capelli sotto la bocca si stira verso il basso"""
        zo=s.zona_vert(); q=(zo==1)&(s.P[:,2]<bocca)&(s.V[:,O('DEF-head')]>.4)&(s.P[:,1]<.03); A=vicini(s.F,len(s.P)); w=q.astype(float)
        for _ in range(6): w=np.where(q,A@w,w*0+(A@w)*.6)
        t=sm(-s.P[:,2],-bocca,-cima)*w*sm(-s.P[:,1],-.03,.06); c=s.P[q].mean(0); s.P[:,2]-=lung*t**1.4; s.P[:,0]*=1+(largo-1)*t; s.P[:,1]-=avanti*t; s.V[(t>.02)]=peso1('DEF-head',1)
    def zona_vert(s):
        zo=np.full(len(s.P),255)
        for n,m in(('corpo',~s.T),('testa',s.T)):
            Z=s.Z[n];S=Z.shape[0];c=s.UV[m].mean(1); l=Z[((1-c[:,1])*S).astype(int).clip(0,S-1),(c[:,0]*S).astype(int).clip(0,S-1)]
            for k in range(3): zo[s.F[m][:,k]]=l
        return zo
    def corpo(s,**K):
        """corporatura: scala per osso (lungo, laterale x, profondo y); i figli seguono il padre"""
        S=np.repeat(np.eye(3)[None],NB,0); U=K.pop('tutto',1.)
        fam=dict(busto=('spine',),anche=('hips',),braccia=('arm',),spalle=('shoulder',),mani=('hand','f_','thumb'),cosce=('thigh',),gambe=('shin',),piedi=('foot','toe'),collo=('neck',),testa=('head',))
        for f,v in K.items():
            for i,o in enumerate(OSSA):
                if any(('DEF-'+k) in o for k in fam[f]):
                    if f in('braccia','cosce','gambe'): a,b=s.R[o]; d=(b-a)/np.linalg.norm(b-a); L=np.outer(d,d); S[i]=v[0]*L+v[1]*(np.eye(3)-L)
                    else: S[i]=np.diag([v[1],v[2],v[0]] if len(v)==3 else [v[1],v[1],v[0]])
        J=np.array([s.R[o][0] for o in OSSA]); C=np.array([s.R[o][1] for o in OSSA]); J2=J.copy()
        for i,p in enumerate(PADRE):
            if p>=0: J2[i]=J2[p]+S[p]@(J[i]-J[p])
        C2=np.stack([J2[i]+S[i]@(C[i]-J[i]) for i in range(NB)])
        def f(P,V):
            Y=np.zeros_like(P)
            for b in range(NB):
                k=V[:,b]>1e-4
                if k.any(): Y[k]+=V[k,b,None]*((P[k]-J[b])@S[b].T+J2[b])
            return Y
        s.applica(f,J2,C2); z0=min(s.P[:,2].min(),9); J2=(J2-[0,0,z0])*U; C2=(C2-[0,0,z0])*U; J2[0]=0; C2[0]=(0,-.1,0); s.applica(lambda P,V:(P-[0,0,z0])*U,J2,C2)
    def applica(s,f,J2,C2):
        s.P=f(s.P,s.V)
        for q in s.pz: q['P']=f(q['P'],q['W'])
        s.R={o:np.array([J2[i],C2[i]]) for i,o in enumerate(OSSA)}
    def curva(s,ang):
        """postura: rotazioni in gradi attorno a X (avanti positivo) per osso, cotte nella forma"""
        A={o:np.eye(3) for o in OSSA}; 
        for o,g in ang.items(): g=np.radians(g); A[o]=np.array([[1,0,0],[0,np.cos(g),-np.sin(g)],[0,np.sin(g),np.cos(g)]])
        J=np.array([s.R[o][0] for o in OSSA]); C=np.array([s.R[o][1] for o in OSSA]); M=np.zeros((NB,3,3)); J2=J.copy()
        for i,p in enumerate(PADRE):
            if p<0: M[i]=A[OSSA[i]]; continue
            M[i]=M[p]@A[OSSA[i]]; J2[i]=J2[p]+M[p]@(J[i]-J[p])
            if any(k in OSSA[i] for k in('upper_arm',)): M[i]=np.eye(3)      # le braccia restano verticali
        C2=np.stack([J2[i]+M[i]@(C[i]-J[i]) for i in range(NB)])
        def f(P,V):
            Y=np.zeros_like(P)
            for b in range(NB):
                k=V[:,b]>1e-4
                if k.any(): Y[k]+=V[k,b,None]*((P[k]-J[b])@M[b].T+J2[b])
            return Y
        s.applica(f,J2,C2)
    # ---- capi: gusci appoggiati al corpo con raggi dall'esterno
    def bvh(s,sel=None,extra=()):
        F=s.F if sel is None else s.F[sel[s.F].all(1)]; Pp=[s.P];Ff=[F];b=len(s.P)
        for q in extra: Pp.append(q['P']);Ff.append(q['F']+b);b+=len(q['P'])
        return BVHTree.FromPolygons([tuple(p) for p in np.concatenate(Pp)],[tuple(map(int,f)) for f in np.concatenate(Ff)])
    def raggi(s,bv,C,D,fuori=1.2):
        r=np.full(len(C),np.nan)
        for i,(c,d) in enumerate(zip(C,D)):
            h=bv.ray_cast(Vector(c+d*fuori),Vector(-d),fuori)
            if h[0] is not None: r[i]=(np.array(h[0])-c)@d
        return r
    def guscio(s,bv,C,D,off,liscio=(1,2),mx=3,minimo=.02,chiuso=True):
        """C,D (nv,nu,3): origini e direzioni; raggio esterno regolarizzato + off"""
        nv,nu=C.shape[:2]; r=s.raggi(bv,C.reshape(-1,3),D.reshape(-1,3)).reshape(nv,nu)
        for _ in range(200):
            k=np.isnan(r); 
            if not k.any(): break
            q=np.pad(r,1,mode='edge'); 
            if chiuso: q[:,0],q[:,-1]=q[:,-3],q[:,2]
            v=np.stack([q[1:-1,:-2],q[1:-1,2:],q[:-2,1:-1],q[2:,1:-1]]); 
            import warnings
            with warnings.catch_warnings(): warnings.simplefilter('ignore'); a=np.nanmean(v,0)
            r=np.where(k,a,r)
        r=np.nan_to_num(r,nan=minimo); md='wrap' if chiuso else 'nearest'
        r=maximum_filter(r,mx,mode=('nearest',md)); r=gaussian_filter(r,liscio,mode=('nearest',md))
        if chiuso: r[:,-1]=r[:,0]=(r[:,0]+r[:,-1])/2
        return np.maximum(r,minimo)+off
    def pesi_vicini(s,P,k=10,sel=None,vieta=()):
        S=np.arange(len(s.P)) if sel is None else np.nonzero(sel)[0]; d,i=cKDTree(s.P[S]).query(P,k=k); w=1/(d+.006)**2; V=(s.V[S[i]]*w[...,None]).sum(1); 
        for o in vieta: 
            for j,n in enumerate(OSSA):
                if o in n: V[:,j]=0
        q=np.argsort(-V,1)[:,4:]; np.put_along_axis(V,q,0,1); return V/V.sum(1,keepdims=True)
    def capo(s,nome,P,F,uv,img,H=None,W_=None,attrezzo=False,**k):
        q=pezzo(nome,P,F,uv,img,H); q['W']=W_ if W_ is not None else s.pesi_vicini(q['P']); q.update(k); (s.attrezzo if attrezzo else s.pz).append(q); return q
    def pesi_telo(s,P,anche=.25,ginocchio=0.):
        """grembiuli: simmetrici, seguono le due cosce insieme"""
        zh=s.R['DEF-thigh.L'][0][2]; zk=s.R['DEF-shin.L'][0][2]; w=np.zeros((len(P),NB)); h=1-(1-anche)*sm(-P[:,2],-(zh+.06),-(zh-.16)); x=sm(P[:,0],-.13,.13); k=ginocchio*sm(-P[:,2],-(zk+.13),-(zk-.13)); w[:,O('DEF-hips')]=h
        for l,p in(('L',x),('R',1-x)): w[:,O('DEF-thigh.'+l)]=p*(1-h)*(1-k); w[:,O('DEF-shin.'+l)]=p*(1-h)*k
        return w
    def rigido(s,nome,L,osso,attrezzo=False):
        """L: lista di (P,F,uv,img)"""
        for i,(P,F,uv,im) in enumerate(L): s.capo(f'{nome}_{i}',P,F,uv,im,W_=peso1(osso,len(P)),attrezzo=attrezzo)
    def vesti(s,nome,P,img,H=None,giro=True,doppio=.004,rip=(1,1),**k):
        """telo (nv,nu,3) con spessore: faccia esterna, interna e bordo"""
        nv,nu=P.shape[:2]; F=griglia(nu,nv); Q=P.reshape(-1,3); n=np.zeros_like(Q); f=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); 
        for j in range(3): np.add.at(n,F[:,j],f)
        n=n.reshape(nv,nu,3); 
        if giro: n[:,0]=n[:,-1]=n[:,0]+n[:,-1]
        n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12; c=k.pop('centro',Q.mean(0)); 
        if ((P-c)*n).sum()<0: n=-n; F=F[:,::-1]
        I=P-n*doppio; uv=quad_uv(nu,nv)*np.array(rip); uv[:,1]=rip[1]-uv[:,1]; N=nv*nu; bordo=[]
        def orla(a): 
            for i,j in zip(a,a[1:]): bordo.extend([(i,j,j+N),(i,j+N,i+N)])
        id_=np.arange(N).reshape(nv,nu); orla(id_[-1]); orla(id_[0][::-1])
        if not giro: orla(id_[::-1,-1]); orla(id_[:,0])
        A=np.r_[Q,I.reshape(-1,3)]; B=np.array(bordo); fb=np.cross(A[B[:,1]]-A[B[:,0]],A[B[:,2]]-A[B[:,0]]); 
        FF=np.r_[F,F[:,::-1]+N,B,B[:,::-1]][:len(F)*2+len(B)*2]; ww=k.pop('W_',None); 
        q=s.capo(nome,A,FF,np.r_[uv,uv],img,H,W_=np.r_[ww,ww] if ww is not None else None,**k); return q
    def materia(s,K=dict(pelle=(.030,.10,.16),capelli=(.13,.10,.22),stoffa=(.10,.13,.30),cuoio=(.11,.24,.30)),filo=None):
        """grana, spigoli consumati, pieghe scure e cuciture sopra i colori della figura"""
        for k,im in s.img.items():
            H,Q,C=(np.load(f'{W}base/{s.base}_{k}_{x}.npy').astype('f') for x in 'HKC'); a=np.zeros(H.shape,'f')
            for i,z in enumerate(ZN[s.base]):
                h,su,giu=K['pelle' if z=='pelle' else 'capelli' if z=='capelli' else 'cuoio' if z in('gilet','cintura','stivali','corpetto') else 'stoffa']; q=s.Z[k]==i; a[q]=H[q]*h+np.where(Q[q]>0,Q[q]*su,Q[q]*giu)
            a=cv2.GaussianBlur(a,(0,0),.6)[...,None]; lu=im.mean(2,keepdims=True); im*=(1+a).clip(.45,1.5); im+=(a.clip(0,1)*lu*.10); C=C[...,None]; c=np.where(lu>95,.55,1.0); im[:]=im*(1-C*.75)+(im*c+np.where(lu>95,0,1)*np.array([62,48,30]))*C*.75
    # ---- uscita
    def salva(s,rilievo=None):
        s.materia()
        G=[(q,'corpo') for q in s.pz]+[(q,'attrezzo') for q in s.attrezzo]; S=2048; im={}; 
        for q,_ in G: im.setdefault(id(q['img']),q['img'])
        ord_=sorted(im,key=lambda k:-im[k].shape[0]); pos={}; 
        for sc in(1,.75,.5,.375,.25):
            x=y=h=0; ok=True; pos={}
            for k in ord_:
                a=max(8,int(im[k].shape[0]*sc)),max(8,int(im[k].shape[1]*sc))
                if x+a[1]+8>S: x=0;y+=h;h=0
                if y+a[0]+8>S: ok=False;break
                pos[k]=(x+4,y+4,a); x+=a[1]+8; h=max(h,a[0]+8)
            if ok: break
        A=np.full((S,S,3),120,np.uint8); print(s.nome,'atlante scala',sc)
        for k,(x,y,a) in pos.items():
            g=cv2.resize(im[k].astype(np.uint8),a[::-1],interpolation=cv2.INTER_AREA); A[y-4:y+a[0]+4,x-4:x+a[1]+4]=cv2.copyMakeBorder(g,4,4,4,4,cv2.BORDER_REPLICATE)
        out=[]
        for q,g in G:
            x,y,a=pos[id(q['img'])]; u=q['UV'].copy(); ff=np.floor(u.mean(1)); u=u-ff[:,None] if (u.max()>1.01 or u.min()<-.01) else u; u=u.clip(0,1); u[...,0]=(x+.5+u[...,0]*(a[1]-1))/S; u[...,1]=1-(y+.5+(1-u[...,1])*(a[0]-1))/S; out.append(dict(nome=q['nome'],P=q['P'],F=q['F'],UV=u,W=q['W'],gruppo=g))
        for k,i in s.img.items(): Image.fromarray(i.clip(0,255).astype(np.uint8)).save(f'{W}fig/{s.nome}_{k}.png',compress_level=1); Image.fromarray(s.N[k]).save(f'{W}fig/{s.nome}_{k}_N.png',compress_level=1)
        Image.fromarray(A).save(f'{W}fig/{s.nome}_extra.png',compress_level=1); pickle.dump(dict(nome=s.nome,base=s.base,P=s.P,F=s.F,UV=s.UV,T=s.T,W=s.V,R=s.R,pezzi=out),open(f'{W}fig/{s.nome}.pkl','wb')); print(s.nome,'altezza',round(s.P[:,2].max(),2),'tri corpo',len(s.F),'extra',sum(len(q['F']) for q in out))
if __name__=='__main__':
    import paesani
    for n in sys.argv[1:]: getattr(paesani,n)().salva()
