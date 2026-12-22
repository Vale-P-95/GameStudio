"""Volto: pulizia delle zone a scaglie attorno agli occhi, occhi a parte, palpebre e sopracciglia in ciocche."""
import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
from paes import *; from parti import *
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import pickle
from scipy.ndimage import map_coordinates
n=sys.argv[1]; d=carica(n); P,F,UV,T=d['P'],d['F'],d['UV'],d['testa']
im=np.asarray(Image.open(f'{W}base/{n}_testa_BC_raw.png')).astype('f'); m=raster(UV[T],4096)
m2=np.where(im.sum(2)<9,-1,m); im=riempi(im,m2)      # texel mancati dal bake (neri) dal vicino
nr=np.asarray(Image.open(f'{W}base/{n}_testa_N_raw.png')); mn=raster(UV[T],2048); nr=riempi(nr,np.where(nr[...,2]<100,-1,mn))
for zq in dict(pim=[],uomo=[1.5741],donna=[1.5904])[n]:
    for q_,S_ in(('nr',2048),):
        a_,b_,_,p_=posiz(UV[T],P,F[T],mn); m3=mn.copy(); k_=abs(p_[:,2]-zq)<.0012; m3[a_[k_],b_[k_]]=-1; nr=riempi(nr,m3)
jj,ii,t,p=posiz(UV[T],P,F[T],m); Ft=F[T]; fn=np.cross(P[Ft[:,1]]-P[Ft[:,0]],P[Ft[:,2]]-P[Ft[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
bv=BVHTree.FromPolygons([tuple(q) for q in P],[tuple(map(int,f)) for f in F])
def fronte(x,z):
    h=bv.ray_cast(Vector((float(x),-1,float(z))),Vector((0,1,0))); return h[0].y if h[0] else np.nan
CF=dict(pim=dict(z=1.04,sf=[(-.0664,-.1207,1.0394,.0494),(.064,-.1213,1.0394,.0485)],iride=.0205,pup=.0088,col=('#BFA83A','#6F6A1C','#3A3208','#F4EEDC'),guarda=(0,-.02)),
 uomo=dict(z=1.543,sf=[(-.0466,-.1195,1.5440,.0240),(.0492,-.1190,1.5445,.0240)],iride=.0112,pup=.0050,col=('#A8622A','#5A2C10','#2A1408','#EFE6D4'),guarda=(0,.0),
   ap=dict(dentro=-.0205,fuori=.0215,su=.0100,giu=-.0122,zi=-.0025,zo=-.003),pelle='#B8764C'),
 donna=dict(z=1.612,sf=[(-.0430,-.0960,1.6090,.0235),(.0445,-.0957,1.6090,.0235)],iride=.0092,pup=.0036,col=('#7C9C76','#4A6650','#1E2C22','#EDE4D2'),guarda=(0,.0),
   ap=dict(dentro=-.0180,fuori=.0166,su=.0070,giu=-.0092,zi=-.0025,zo=-.0005),pelle='#A8683C'))[n]
# --- pulizia in proiezione frontale
davanti=(fn[t,1]<-.15)&(p[:,1]<-.03); R=.00025; x0,z0=-.13,CF['z']-.075; nx,nz=int(.26/R),int(.16/R)
_u=((p[:,0]-x0)/R).astype(int);_v=((p[:,2]-z0)/R).astype(int); _q=(_u>=0)&(_u<nx)&(_v>=0)&(_v<nz); _D=np.full((nz,nx),9.,'f'); np.minimum.at(_D,(_v[_q],_u[_q]),p[_q,1]); _D=cv2.erode(_D,np.ones((7,7)))
davanti=np.zeros(len(p),bool); davanti[_q]=(p[_q,1]<_D[_v[_q],_u[_q]]+.006)&(fn[t[_q],1]<.5)
def mappa(col):
    u=((p[davanti,0]-x0)/R).astype(int);v=((p[davanti,2]-z0)/R).astype(int); ok=(u>=0)&(u<nx)&(v>=0)&(v<nz); A=np.zeros((nz,nx,3),'f');B=np.zeros((nz,nx),'f')
    np.add.at(A,(v[ok],u[ok]),col[davanti][ok]); np.add.at(B,(v[ok],u[ok]),1); return A,B
def togli(maschera,peso,sigma):
    """dove maschera>0 la pelle si ricostruisce dai punti buoni (peso) intorno"""
    col=im[jj,ii]; A,B=mappa(col); g=(B>0)[...,None]*A/np.maximum(B,1)[...,None]; w=(B>0)*peso
    N=cv2.GaussianBlur(g*w[...,None],(0,0),sigma/R); D=cv2.GaussianBlur(w.astype('f'),(0,0),sigma/R); N2=cv2.GaussianBlur(g*w[...,None],(0,0),sigma*4/R); D2=cv2.GaussianBlur(w.astype('f'),(0,0),sigma*4/R)
    a=np.clip(D/.05,0,1)[...,None]; r=a*N/np.maximum(D,1e-4)[...,None]+(1-a)*N2/np.maximum(D2,1e-5)[...,None]
    u=((p[:,0]-x0)/R);v=((p[:,2]-z0)/R); q=davanti&(u>=0)&(u<nx-1)&(v>=0)&(v<nz-1); mc=lambda g:map_coordinates(g.astype('f'),[v[q],u[q]],order=1); s=np.stack([mc(r[...,i]) for i in range(3)],1); k=mc(maschera)[:,None]
    im[jj[q],ii[q]]=col[q]*(1-k)+s*k
GX,GZ=np.meshgrid(x0+np.arange(nx)*R,z0+np.arange(nz)*R)
ell=lambda c,rx,rz,s=.25: 1-sm(np.sqrt(((GX-c[0])/rx)**2+((GZ-c[1])/rz)**2),1-s,1+s*.2)
def lum(): A,B=mappa(im[jj,ii]); g=A/np.maximum(B,1)[...,None]; return cv2.dilate(np.where(B>0,g.mean(2),0),np.ones((3,3)))
def gradino(im,jj,ii,p,z0,largo=.03,banda=.0012):
    """toglie il salto di tono orizzontale alla quota z0 e la riga di puntini"""
    z=p[:,2]; U=np.nonzero((z>z0+banda)&(z<z0+.005))[0]; G=np.nonzero((z<z0-banda)&(z>z0-.005))[0]; U=U[::max(1,len(U)//60000)];G=G[::max(1,len(G)//60000)]
    q=np.nonzero(abs(z-z0)<largo)[0]; tu,tg=cKDTree(p[U][:,:2]),cKDTree(p[G][:,:2]); cc=im[jj,ii]; cu,cg=cc[U],cc[G]
    # correzione calcolata su una griglia xy e interpolata
    passo=.004; key=np.round(p[q][:,:2]/passo).astype(int); uk,inv=np.unique(key,axis=0,return_inverse=True); c=uk*passo
    du,iu=tu.query(c,k=60); dg,ig=tg.query(c,k=60); D=np.median(cu[iu],1)-np.median(cg[ig],1); buono=(du[:,0]<.008)&(dg[:,0]<.008)&(abs(D).max(1)<45); D[~buono]=0
    tk=cKDTree(c); dd,ii8=tk.query(p[q][:,:2],k=6); w=1/(dd+.001); D=(D[ii8]*w[...,None]).sum(1)/w.sum(1)[:,None]
    s=z[q]-z0; r=np.sign(s)*.5*(1-np.abs(s)/largo)**1.5; cc[q]-=D*r[:,None]; im[jj,ii]=cc
for zq in dict(pim=[],uomo=[1.574],donna=[1.5904])[n]: gradino(im,jj,ii,p,zq)
def riga(zq): 
    b=np.clip(1.6-abs(GZ-zq)/.0011,0,1); togli(b,(b<=0).astype(float),.0012)
for zq in dict(pim=[],uomo=[1.574],donna=[1.5904])[n]: riga(zq)
if n!='pim':
    L=lum(); buio=np.zeros((nz,nx)); ring=np.zeros((nz,nx))
    for (a,b,c,r) in CF['sf']:
        buio=np.maximum(buio,ell((a,c),.0205,.0125,.1)); ring=np.maximum(ring,ell((a,c-.001),.036,.0235 if n=='donna' else .021,.35))
    togli(ring,(1-buio)*(L>(112 if n=='donna' else 90)),.0045 if n=='donna' else .0016)
def scuri3d(sel,soglia,peso):
    """residui scuri anche sui gradini che la proiezione frontale non vede: colore dai punti di pelle piu' vicini in 3D"""
    q=np.nonzero(sel)[0]; l=im[jj[q],ii[q]].mean(1); H=np.zeros(im.shape[:2],np.uint8); H[jj[q],ii[q]]=(l<soglia); H=cv2.dilate(H,np.ones((13,13),np.uint8))[jj[q],ii[q]]>0
    b=q[~H][::7]; tr=cKDTree(p[b]); a=q[H]; dd,k=tr.query(p[a],k=48); w=1/(dd+.0015)**2; c=(im[jj[b],ii[b]][k]*w[...,None]).sum(1)/w.sum(1)[:,None]; k=peso[a][:,None]; im[jj[a],ii[a]]=im[jj[a],ii[a]]*(1-k)+c*k; print(n,'residui scuri',len(a))
if n=='uomo': scuri3d((abs(p[:,0])<.0955)&(p[:,2]>1.550)&(p[:,2]<1.606)&(p[:,1]<-.045),112,(1-sm(abs(p[:,0]),.086,.0935))*sm(p[:,2],1.556,1.564)*(1-sm(p[:,2],1.597,1.604)))
if n=='donna': scuri3d((abs(p[:,0])<.0745)&(p[:,2]>1.598)&(p[:,2]<1.652)&(p[:,1]<-.05)&~((abs(p[:,0])>.028)&(abs(p[:,0])<.060)&(p[:,2]>1.6015)&(p[:,2]<1.6125)),100,(1-sm(abs(p[:,0]),.063,.071))*sm(abs(p[:,0]),.014,.024)*sm(p[:,2],1.600,1.612)*(1-sm(p[:,2],1.640,1.650)))
if n!='pim':
    a_,b_,_,pn=posiz(UV[T],P,F[T],mn); w=np.zeros(len(pn))
    for (a,b,c,r) in CF['sf']: w=np.maximum(w,1-sm(np.sqrt(((pn[:,0]-a)/.034)**2+((pn[:,2]-c-.004)/.026)**2),.75,1.05))
    if n=='uomo': w=np.maximum(w,(1-sm(abs(pn[:,2]-1.576),.018,.026))*(1-sm(abs(pn[:,0]),.090,.098)))
    w=(w*(pn[:,1]<-.04))[:,None]*.85; v_=nr[a_,b_].astype('f'); nr=nr.copy(); nr[a_,b_]=(v_*(1-w)+np.array([128,128,255])*w).astype(np.uint8)
if n=='uomo':
    fuori=((abs(GX)<.098)&(GZ>1.555)&(GZ<1.604)).astype('f'); fuori=cv2.GaussianBlur(fuori,(0,0),6)*(1-sm(abs(GX),.079,.085))
    L=lum(); ch=cv2.erode((L>100).astype('f'),np.ones((9,9))); togli(fuori,ch,.004)
    u,v=abs(p[:,0]),p[:,2]; ax=np.clip((u-.0165)/.058,0,1); zc=1.5740+.005*np.sin(np.pi*ax)-.002*sm(ax,.55,1); w=(1-sm(np.abs(v-zc),.0090-.003*ax,.0135-.004*ax))*sm(u,.013,.018)*(1-sm(u,.076,.084))*davanti
    im[jj,ii]=im[jj,ii]*(1-.92*w[:,None])+hexc('#2E2119')*.92*w[:,None]
if n=='donna':
    togli(ring*.85,1-buio*.9,.0030)
    fuori=np.zeros((nz,nx),'f')
    for s in(-1,1): fuori=np.maximum(fuori,((s*GX>.010)&(s*GX<.076)&(GZ>1.624)&(GZ<1.654)).astype('f'))
    fuori=cv2.GaussianBlur(fuori,(0,0),7)*(1-sm(abs(GX),.064,.071)); L=lum(); chiaro=cv2.erode(((L>95)&(abs(GX)<.074)).astype('f'),np.ones((11,11))); togli(fuori,chiaro,.0045)
    u,v=abs(p[:,0]),p[:,2]; ax=np.clip((u-.014)/.046,0,1); zc=1.6365+.0105*np.sin(np.pi*ax*.62)-.004*sm(ax,.7,1); w=(1-sm(np.abs(v-zc),.0012,.0042-.0015*ax))*sm(u,.012,.017)*(1-sm(u,.055,.063))*davanti
    im[jj,ii]=im[jj,ii]*(1-.75*w[:,None])+hexc('#3A2A20')*.75*w[:,None]
# --- occhi
def occhio_img(S=512):
    i1,i2,bo,bi=map(hexc,CF['col']); y,x=np.mgrid[0:S,0:S]; u,v=(x+.5)/S*2-1,1-(y+.5)/S*2; K=2.1   # raggio iride = 1/K della texture
    u,v=u*K,v*K; r=np.hypot(u,v); a=np.arctan2(v,u); fib=.5+.5*np.sin(a*41+3*np.sin(a*7)); s=np.clip(.62-.5*v-.15*r+.22*(fib-.5),0,1)[...,None]
    ir=i2*(1-s)+i1*s; an=np.exp(-((r-1)/.13)**2)[...,None]; ir=ir*(1-.85*an)+bo*.85*an; anp=np.exp(-((r-.5)/.12)**2)[...,None]; ir=ir+anp*np.array([18,14,4])*fib[...,None]
    ae=2.5*K/S; q=lambda d:np.clip(d/ae+.5,0,1)[...,None]; w=bi*(1-.20*np.clip(np.abs(u)/2.1,0,1)**2)[...,None]; g=w*(1-q(1.03-r))+ir*q(1.03-r)
    pu=CF['pup']/CF['iride']; g=g*(1-q(pu-r))+np.array([18,12,9])*q(pu-r)
    g=g*(1-.38*np.clip((v-.35)/.8,0,1)**1.3)[...,None]
    for cx,cz,rr,f in((-.40,.40,.21,1),(.42,-.40,.10,.55)): k=q(rr-np.hypot(u-cx,v-cz))*f; g=g*(1-k)+np.array([255,252,244])*k
    return g.clip(0,255)
pz=[]
oi=occhio_img(); K=2.1
if 'ap' in CF:                                       # la pelle dentro la fessura arretra dietro il bulbo
    A=CF['ap']; P=P.copy()
    for (a,b,c,r) in CF['sf']:
        sx=1 if a>0 else -1; lx=sx*(P[:,0]-a); lz=P[:,2]-c; tt=np.clip((lx-A['dentro'])/(A['fuori']-A['dentro']),0,1); base=A['zi']+(A['zo']-A['zi'])*tt; hs=(A['su']-base)*np.sin(np.pi*tt**.92)**.8; hg=(base-A['giu'])*np.sin(np.pi*tt**1.08)**.85
        q2=r*r-(P[:,0]-a)**2-(P[:,2]-c)**2; ys=b-np.sqrt(np.maximum(q2,0)); den=(lx>A['dentro'])&(lx<A['fuori'])&(lz<base+hs)&(lz>base-hg)&(P[:,1]<-.03)&(P[:,1]<ys+.0025)&(P[:,1]>b-r-.03)
        print(n,'pelle nella fessura',den.sum(),'max arretro',(ys+.0025-P[:,1])[den].max(initial=0).round(4)); P[den,1]=ys[den]+.0025
    d2=dict(d); d2['P']=P; np.savez(f'{W}base/{n}_mesh2.npz',**d2); bv=BVHTree.FromPolygons([tuple(q) for q in P],[tuple(map(int,f)) for f in F])
for s,(a,b,c,r) in zip('RL',CF['sf']):
    NA,NR=44,18; th=np.linspace(0,1.15,NR+1)[1:]; ph=np.linspace(0,2*np.pi,NA+1)[:-1]; Q=[(0,-1,0)];U=[(.5,.5)]
    for q in th:
        for f in ph: Q.append((np.sin(q)*np.cos(f),-np.cos(q),np.sin(q)*np.sin(f))); e=q*r/(CF['iride']*K); U.append((.5+.5*min(e,1)*np.cos(f),.5+.5*min(e,1)*np.sin(f)))
    Q=np.array(Q)*r+np.array([a,b,c])
    if 'ap' in CF:                                   # fuori dalla fessura il bulbo rientra sotto la pelle
        A=CF['ap']; sx=1 if a>0 else -1; lx=sx*(Q[:,0]-a); lz=Q[:,2]-c; tt=np.clip((lx-A['dentro'])/(A['fuori']-A['dentro']),0,1); base=A['zi']+(A['zo']-A['zi'])*tt; hs=(A['su']-base)*np.sin(np.pi*tt**.92)**.8; hg=(base-A['giu'])*np.sin(np.pi*tt**1.08)**.85
        ex=np.maximum.reduce([lz-base-hs,base-hg-lz,A['dentro']-lx,lx-A['fuori'],0*lx]); Q[:,1]+=np.minimum(ex*5,.016); fuoriv=ex>.0012
    Fq=[(0,1+k,1+(k+1)%NA) for k in range(NA)]
    for j in range(NR-1):
        for k in range(NA): i0,i1=1+j*NA+k,1+j*NA+(k+1)%NA; Fq+=[(i0,i0+NA,i1+NA),(i0,i1+NA,i1)]
    if 'ap' in CF: Fq=[f for f in Fq if not all(fuoriv[list(f)])]
    pz.append(pezzo('Occhio_'+s,Q,Fq,np.array(U).clip(.004,.996),oi,osso='testa',gruppo='occhi',centro=(a,b,c),r=r))
    if 'ap' in CF:
        A=CF['ap']; sx=1 if a>0 else -1; tt=np.linspace(0,1,19); X=A['dentro']+(A['fuori']-A['dentro'])*tt; base=A['zi']+(A['zo']-A['zi'])*tt; cu=np.sin(np.pi*tt**.92)**.8
        for nome,zz,sp,colr,kk in(('su',base+(A['su']-base)*cu+.0008,.0030,CF['pelle'],1),('giu',base+(A['giu']-base)*np.sin(np.pi*tt**1.08)**.85,.0015,CF['pelle'],1),('ciglia',base+(A['su']-base)*cu-.0007,.0009,'#2C1A10',.6)):
            C=[]
            for xx,zq in zip(X,zz):
                wx,wz=a+sx*xx,c+zq; q2=r*r-(wx-a)**2-(wz-c)**2; ys=b-np.sqrt(q2) if q2>0 else 9; yb=fronte(wx,wz); C.append((wx,min(ys,yb if yb==yb else 9)+(.0004 if nome!='ciglia' else -.0009),wz))
            C=np.array(C); y=C[:,1].copy(); 
            for _ in range(3): y[1:-1]=np.minimum(y[1:-1],(y[:-2]+y[2:])/2+.0002)
            C[:,1]=y; rr=sp*(.45+.55*np.sin(np.pi*np.linspace(.04,.96,19))); Pq,Fq,uq=tubo(C,rr,8,rip=1)
            g=dipinto(colr,64,64,.03,3); 
            pz.append(pezzo(f'Palpebra_{nome}_{s}',Pq,Fq,uq*.96+.02,g,osso='testa',gruppo='pelle' if nome!='ciglia' else 'ciglia'))
# --- sopracciglia in ciocche
if n in('uomo','donna'):
    rg=RNG(5); L=[]; ci=capello('#33261C' if n=='uomo' else '#3A332E',4)
    for s in(-1,1):
        N=17 if n=='uomo' else 20
        for row in range(5 if n=='uomo' else 3):
            for i in range(N):
                f=i/(N-1)
                if n=='uomo': xb=.0150+.0015*(row%2)+.057*f; zb=1.5635+.0044*row*(1-.25*f)+.005*np.sin(np.pi*f)-.001*sm(f,.55,1); lung=.0165*(1-.2*f); an=np.radians(46-36*sm(f,0,.5)-22*sm(f,.65,1)+rg.normal(0,6)); la,al,of=.0074,.0030,.0006
                else: xb=.0135+.043*f; zb=1.6325+.0022*row*(1-.6*f)+.0105*np.sin(np.pi*f*.62)-.004*sm(f,.7,1); lung=.0095*(1-.2*f); an=np.radians(55-42*sm(f,0,.5)-26*sm(f,.55,1)+rg.normal(0,6)); la,al,of=.0032*(1-.35*f),.0011,.0002
                C=[]
                for q in np.linspace(0,1,6):
                    aa=an-np.radians(18)*q; wx=s*(xb+lung*q*np.cos(aa)); wz=zb+lung*q*np.sin(aa); y=fronte(wx,wz); C.append((wx,(y if y==y else C[-1][1])-of,wz))
                C=np.array(C); C[1:-1,1]=np.minimum(C[1:-1,1],(C[:-2,1]+C[2:,1])/2); pp,ff,uu=ciocca(C,la*rg.uniform(.85,1.15),al,(0,-1,0))
                if s<0: ff=ff
                L.append(pezzo('s',pp,ff,uu*.94+.03,ci,osso='testa'))
    q=unisci('Sopracciglia',L,'testa',gruppo='sopracciglia'); 
    nf=np.cross(q['P'][q['F'][:,1]]-q['P'][q['F'][:,0]],q['P'][q['F'][:,2]]-q['P'][q['F'][:,0]]); gi=nf[:,1]>0; q['F'][gi]=q['F'][gi][:,::-1]; q['UV'][gi]=q['UV'][gi][:,::-1]; pz.append(q)
if n=='pim': im0=im
Image.fromarray(im.clip(0,255).astype(np.uint8)).save(f'{W}base/{n}_testa_BC2.png',compress_level=1); Image.fromarray(nr).save(f'{W}base/{n}_testa_N.png',compress_level=1)
pickle.dump(pz,open(f'{W}base/{n}_pezzi.pkl','wb')); print(n,len(pz),'pezzi',sum(len(q['F']) for q in pz),'tri')
