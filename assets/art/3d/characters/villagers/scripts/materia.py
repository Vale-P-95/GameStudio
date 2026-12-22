"""materia.py base : grana dei materiali. Altezza H (trama, cuoio, pori, ciocche), pieghe K (convesso/concavo), cuciture C; rilievo sommato alle normali in *_N2.png"""
import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
from paes import *; from parti import sm
from scipy.ndimage import map_coordinates,gaussian_filter
n=sys.argv[1]; d=carica(n,'2'); P,F,UV,T=d['P'].astype(float),d['F'],d['UV'],d['testa']
ZN=dict(pim=['pelle','capelli','tunica','calzoni'],uomo=['pelle','capelli','camicia','gilet','calzoni','cintura','stivali'],donna=['pelle','capelli','camicia','corpetto','gonna','stivali'])[n]
TELA=dict(tunica=.0042,camicia=.0036,calzoni=.0052,gonna=.0056); CUOIO=('gilet','cintura','stivali','corpetto')
# --- curvatura dei vertici a due scale: spigoli chiari, pieghe scure
q=np.round(P*1e5).astype(np.int64); _,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); Q=P[ix]; Fw=iv[F]; A=vicini(Fw,len(Q))
fn=np.cross(Q[Fw[:,1]]-Q[Fw[:,0]],Q[Fw[:,2]]-Q[Fw[:,0]]); vn=np.zeros_like(Q)
for k in range(3): np.add.at(vn,Fw[:,k],fn)
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-20; K=np.zeros(len(Q))
for giri,peso in((2,1.),(10,1.)):
    S=Q.copy()
    for _ in range(giri): S=A@S
    c=((Q-S)*vn).sum(1); 
    for _ in range(2): c=A@c
    K+=peso*np.clip(c/(np.percentile(abs(c),90)+1e-12),-1.6,1.6)
K=(K/2)[iv]
rg=np.random.default_rng(7); vol=[gaussian_filter(rg.standard_normal((64,64,64)).astype('f'),1.1,mode='wrap') for _ in range(2)]; vol=[v/v.std() for v in vol]
def rum(p,passo,k=0): return map_coordinates(vol[k],(p/passo).T%64,order=1,mode='grid-wrap')
ax=np.interp
for nm,mm,S in(('testa',T,4096),('corpo',~T,2048)):
    m=raster(UV[mm],S); Z=np.asarray(Image.open(f'{W}base/{n}_{nm}_zone.png')); im=np.asarray(Image.open(f'{W}base/{n}_{nm}_BC2.png')).astype('f'); jj,ii,t,p=posiz(UV[mm],P,F[mm],m); z=Z[jj,ii]
    # valore di K interpolato
    b=np.zeros((len(p),3)); u=np.stack([(ii+.5)/S,1-(jj+.5)/S],1); a_,b_,c_=(UV[mm][t,k] for k in range(3)); d1,d2,dd=b_-a_,c_-a_,u-a_; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; det=np.where(abs(det)<1e-14,1e-14,det); w1=((dd[:,0]*d2[:,1]-dd[:,1]*d2[:,0])/det).clip(0,1); w2=((d1[:,0]*dd[:,1]-d1[:,1]*dd[:,0])/det).clip(0,1); kv=K[F[mm][t]]; k=kv[:,0]+(kv[:,1]-kv[:,0])*w1+(kv[:,2]-kv[:,0])*w2
    H=np.zeros(len(p),'f'); braccio=(abs(p[:,0])>(.12 if n=='pim' else .235 if n=='uomo' else .165))&(p[:,2]>(.40 if n=='pim' else .7))
    ang=np.arctan2(p[:,0],-p[:,1]-0.0); r_=np.hypot(p[:,0],p[:,1]); g=np.where(braccio,p[:,1],ang*(.12 if n=='pim' else .17)); v=np.where(braccio,p[:,2]*.86-abs(p[:,0])*.5,p[:,2])
    for i,nome in enumerate(ZN):
        s=z==i
        if not s.any(): continue
        if nome in TELA:
            a=TELA[nome]*(.8 if n=='pim' else 1)*1.6; on=rum(p[s],.012)*.18; U,V=g[s]/a+on,v[s]/a+on; tr=np.sin(2*np.pi*U)*np.sin(2*np.pi*V); fil=rum(np.stack([g[s]*.12,v[s]*3.2,0*g[s]],1),.004)*.5+rum(np.stack([g[s]*3.2,v[s]*.12,0*g[s]],1),.004,1)*.5; H[s]=.55*tr+.45*fil
        elif nome in CUOIO: x=rum(p[s],.0016)*.5+rum(p[s],.0045,1)*.6; H[s]=np.where(x>0,x*.6,x)*.8
        elif nome=='pelle': H[s]=rum(p[s],.0011)*.22+rum(p[s],.006,1)*.16
    I=np.zeros((S,S),'f'); I[jj,ii]=H; I=riempi(I,m,0)
    ic=ZN.index('capelli')
    if nm=='testa':                                  # ciocche: il disegno dipinto diventa rilievo
        l=im.mean(2); l=riempi(l,m,1); hp=cv2.GaussianBlur(l,(0,0),1.6)-cv2.GaussianBlur(l,(0,0),12); hp=np.clip(hp/(hp[jj,ii][z==ic].std()*1.6+1e-6),-1.5,1.5); M=cv2.GaussianBlur((Z==ic).astype('f'),(0,0),3); I=I*(1-M)+hp*M
    np.save(f'{W}base/{n}_{nm}_H.npy',I.astype('f2')); Ki=np.zeros((S,S),'f'); Ki[jj,ii]=k; np.save(f'{W}base/{n}_{nm}_K.npy',riempi(Ki,m,0).astype('f2'))
    # cuciture lungo gli orli fra stoffe diverse
    C=np.zeros((S,S),'f'); px=S/2048*(2 if nm=='testa' else 1)
    for i,nome in enumerate(ZN):
        if nome in('pelle','capelli','cintura','stivali'): continue
        alt=((Z!=i)&(Z!=255)).astype(np.uint8); alt=cv2.morphologyEx(alt,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); D=cv2.distanceTransform(1-alt,cv2.DIST_L2,5)[jj,ii]; s=(z==i)&(abs(D-7*px)<1.2*px); f=np.sin(2*np.pi*(p[:,2]+p[:,0]*.9+p[:,1]*.7)/.011)>-.25; C[jj[s&f],ii[s&f]]=1
    C=cv2.GaussianBlur(C,(0,0),.7*px); np.save(f'{W}base/{n}_{nm}_C.npy',C.astype('f2'))
    # normali: gradiente di H nello spazio UV, stessa convenzione OpenGL
    Nn=np.asarray(Image.open(f'{W}base/{n}_{nm}_N.png').convert('RGB')); Sn=Nn.shape[0]; h=cv2.resize(I+C*1.6,(Sn,Sn),interpolation=cv2.INTER_AREA); gx=np.gradient(h,axis=1); gy=np.gradient(h,axis=0); fz=np.full((Sn,Sn),.30,'f'); Zs=cv2.resize(Z,(Sn,Sn),interpolation=cv2.INTER_NEAREST); fz[Zs==ic]=.45; fz[Zs==0]=.22
    N=Nn.astype('f')/127.5-1; N[...,0]-=gx*fz; N[...,1]+=gy*fz; N/=np.linalg.norm(N,axis=2,keepdims=True); Image.fromarray(((N+1)*127.5).clip(0,255).astype(np.uint8)).save(f'{W}base/{n}_{nm}_N2.png',compress_level=1)
print(n,'ok')
