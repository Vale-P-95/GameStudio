"""Pezzi modellati a mano: tubi, ciocche, gusci, con la loro texture dipinta. Un pezzo = dict(nome,P,F,UV,img,h,osso)."""
import numpy as np,cv2
from scipy.ndimage import gaussian_filter
RNG=np.random.default_rng
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def griglia(nu,nv,chiuso_u=False):
    F=[]
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; F+=[(a,a+1,a+nu+1),(a,a+nu+1,a+nu)]
    return np.array(F)
def quad_uv(nu,nv): v,u=np.mgrid[0:nv,0:nu]; return np.stack([u/(nu-1),v/(nv-1)],-1).reshape(-1,2)
def pezzo(nome,P,F,uv,img,h=None,osso=None,**k): return dict(nome=nome,P=np.asarray(P,float),F=np.asarray(F,int),UV=np.asarray(uv,float)[np.asarray(F,int)] if np.ndim(uv)==2 else uv,img=img,h=h,osso=osso,**k)
def unisci(nome,L,osso=None,**k):
    P=[];F=[];U=[];b=0
    for q in L: P.append(q['P']);F.append(q['F']+b);U.append(q['UV']);b+=len(q['P'])
    return dict(nome=nome,P=np.concatenate(P),F=np.concatenate(F),UV=np.concatenate(U),img=L[0]['img'],h=L[0]['h'],osso=osso or L[0].get('osso'),**k)
def telaio(C,su=(0,0,1)):
    if len(C)>8 and np.allclose(C[0],C[-1],atol=1e-6):          # curva chiusa: tangenti periodiche e riferimento fisso, niente giunta
        T=np.roll(C[:-1],-1,0)-np.roll(C[:-1],1,0); T=np.r_[T,T[:1]]; T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; N=np.cross(T,su); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; return T,N,np.cross(T,N)
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; N=[]; n=np.cross(T[0],su); 
    if np.linalg.norm(n)<1e-3: n=np.cross(T[0],(1,0,0))
    n/=np.linalg.norm(n)
    for t in T: n=n-t*(n@t); n/=np.linalg.norm(n)+1e-12; N.append(n)
    N=np.array(N); return T,N,np.cross(T,N)
def tubo(C,r,lati=8,tappi=True,rip=1.,schiaccia=1.,su=(0,0,1)):
    """tubo lungo la curva C (n,3), raggio r scalare o per punto; UV u=giro, v=lunghezza*rip"""
    C=np.asarray(C,float); r=np.broadcast_to(r,len(C)); T,N,B=telaio(C,su); a=np.linspace(0,2*np.pi,lati+1)
    P=(C[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+schiaccia*np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3)
    F=griglia(lati+1,len(C)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; uv=np.stack([np.tile(a/(2*np.pi),len(C)),np.repeat(L/L[-1]*rip,lati+1)],1)
    if tappi:
        k=len(P); P=np.r_[P,C[:1],C[-1:]]; uv=np.r_[uv,[[.5,0]],[[.5,rip]]]; e=(len(C)-1)*(lati+1)
        F=np.r_[F,[(k,i+1,i) for i in range(lati)],[(k+1,e+i,e+i+1) for i in range(lati)]]
    return P,F,uv
def spline(pts,n):
    from scipy.interpolate import CubicSpline
    p=np.asarray(pts,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return CubicSpline(t,p)(np.linspace(0,t[-1],n)) if len(p)>2 else p[0]+(p[1]-p[0])*np.linspace(0,1,n)[:,None]
def ciocca(C,largo,alto,fuori,lati=5):
    """ciocca affusolata appoggiata alla pelle: sezione ad arco; fuori = normale (3,) o per punto"""
    C=np.asarray(C,float); n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); fu=np.broadcast_to(fuori,(n,3)); S=np.cross(T,fu); S/=np.linalg.norm(S,axis=1,keepdims=True)
    t=np.linspace(0,1,n); prof=np.sin(np.pi*np.clip(t*.80+.17,0,1))**.7; prof[-1]=.04; a=np.linspace(-1,1,lati)
    P=(C[:,None]+S[:,None]*(a[None,:,None]*largo/2*prof[:,None,None])+fu[:,None]*((1-a**2)[None,:,None]*alto*prof[:,None,None])).reshape(-1,3)
    return P,griglia(lati,n),quad_uv(lati,n)
# ---- texture dipinte (H,W,3) in 0..255
def rumore(h,w,sx,sy,seed=0):
    r=RNG(seed).standard_normal((h,w)).astype('f'); r=gaussian_filter(r,(sy,sx),mode='wrap'); return r/r.std()
def hexc(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
def dipinto(col,h=256,w=256,forza=.06,seed=0,ox=9,oy=22):
    n=rumore(h,w,ox,oy,seed)*.7+rumore(h,w,2,6,seed+1)*.3; return (hexc(col)*(1+forza*n[...,None])).clip(0,255)
def capello(col,seed=0,h=256,w=128,f=.16):
    n=rumore(h,w,1.6,60,seed)*.7+rumore(h,w,5,90,seed+1)*.5; v=np.linspace(0,1,h)[:,None]; return (hexc(col)*(1+f*n+.10*(v-.4))[...,None]).clip(0,255)
def tela(col,h=512,w=512,passo=8,forza=.07,seed=0):
    y,x=np.mgrid[0:h,0:w]; t=np.sin(2*np.pi*x/passo)*np.sin(2*np.pi*y/passo); d=dipinto(col,h,w,.022,seed,30,30); H=t*.5; return (d*(1+forza*t[...,None])).clip(0,255),H
def maglia(col,h=512,w=512,nx=36,ny=40,seed=0):
    y,x=np.mgrid[0:h,0:w]; u=x/w*nx; v=y/h*ny; k=(u%1-.5); vv=(v+abs(k)*1.1)%1; H=np.sqrt(np.clip(1-(2*vv-1)**2,0,1))*np.clip(1.15-abs(abs(k)-.25)*3.2,0,1); return (dipinto(col,h,w,.04,seed)*(.68+.42*H[...,None])).clip(0,255),H
def corda(col,h=512,w=64,giri=26,seed=0):
    y,x=np.mgrid[0:h,0:w]; f=(y/h*giri+x/w*2)%1; H=np.sqrt(np.clip(1-(2*f-1)**2,0,1)); f2=(y/h*giri*4-x/w*3)%1; return (dipinto(col,h,w,.08,seed)*(.55+.5*H+.06*np.sin(2*np.pi*f2))[...,None]).clip(0,255),H
def legno(col,h=512,w=128,seed=0):
    n=rumore(h,w,2.2,70,seed)+.4*rumore(h,w,6,120,seed+3); return (hexc(col)*(1+.13*n[...,None])).clip(0,255),n*.25
def paglia(col,h=512,w=512,giri=22,seed=0):
    """treccia di paglia: v = raggio"""
    y,x=np.mgrid[0:h,0:w]; a=y/h*giri; f=a%1; s=np.sin(2*np.pi*(x/w*70+np.floor(a)*.5+f*.8)); H=np.sqrt(np.clip(1-(2*f-1)**2,0,1))*(.75+.25*s); return (dipinto(col,h,w,.07,seed)*(.6+.48*H[...,None])).clip(0,255),H
def vimini(col,h=512,w=512,nx=26,ny=22,seed=0):
    y,x=np.mgrid[0:h,0:w]; u,v=x/w*nx,y/h*ny; r=np.floor(v); s=np.cos(np.pi*(u+r)); f=np.sqrt(np.clip(1-(2*(v%1)-1)**2,0,1)); H=f*(.55+.45*s); return (dipinto(col,h,w,.10,seed)*(.45+.62*H[...,None])).clip(0,255),H
def cuoio(col,h=512,w=512,seed=0):
    n=rumore(h,w,3,3,seed); m=rumore(h,w,40,40,seed+2); return (hexc(col)*(1+.05*n+.10*m)[...,None]).clip(0,255),n*.12
def orlo(img,px=10,scuro=.72,punti=None,lati='tblr'):
    """orlo ripiegato con cucitura sul bordo del telo"""
    img=img.copy(); h,w=img.shape[:2]; y,x=np.mgrid[0:h,0:w]; D=np.full((h,w),1e9)
    for l,q in zip('tblr',(y,h-1-y,x,w-1-x)):
        if l in lati: D=np.minimum(D,q)
    img[(D>px)&(D<px+3)]*=scuro; img[D<=px]*=1.07
    if punti is not None: m=(D>px-6)&(D<px-3)&(((x+y)//7)%2==0); img[m]=hexc(punti)
    return img.clip(0,255)
