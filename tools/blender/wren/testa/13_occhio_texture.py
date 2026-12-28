"""Texture 2K dell'occhio: iride nocciola con bordo verde-grigio (tavola approvata), sclera con vene sottili."""
import numpy as np,cv2
R=2048;rng=np.random.default_rng(11);y,x=np.mgrid[0:R,0:R].astype('f4');x=(x+.5)/R*2-1;y=1-(y+.5)/R*2;r=np.hypot(x,y);a=np.arctan2(y,x)
RI=.5   # raggio dell'iride nella UV
def fibre(n,fr,seme):
    """rumore in coordinate polari, allungato lungo il raggio"""
    g=np.random.default_rng(seme).normal(size=(fr,n)).astype('f4');g=np.c_[g,g[:,:1]]
    u=(a+np.pi)/(2*np.pi)*n;u=u+1.2*np.sin(r*9+seme)*n/360
    return cv2.remap(np.c_[g[:,-3:-1],g,g[:,1:4]],(u%n+2).astype('f4'),(np.clip(r/RI,0,1)*(fr-1)).astype('f4'),cv2.INTER_CUBIC)
q=r/RI;f=.5*fibre(420,5,1)+.35*fibre(900,7,2)+.45*fibre(160,4,3)
S=lambda a0,a1:np.clip((q-a0)/(a1-a0),0,1)
pal=[(0,(30,20,13)),(.30,(72,44,22)),(.45,(104,68,36)),(.62,(98,71,43)),(.8,(86,67,46)),(.93,(66,55,43)),(1,(48,43,38))]
C=np.stack([np.interp(q+.03*f,[p[0] for p in pal],[p[1][k] for p in pal]) for k in range(3)],-1)
C*=(1+.30*f)[...,None]
# collaretto e cripte
C*=(1-.22*np.exp(-((q-.50-.03*fibre(60,2,5))/.025)**2))[...,None];cr=0*np.clip(fibre(70,5,6)-1.1,0,1)*(q>.52)*(q<.9);C*=(1-.45*cr)[...,None]
pu=.30;C*=np.clip((q-pu)/.025,0,1)[...,None]
# sclera
b=lambda s,k:cv2.resize(cv2.GaussianBlur(np.random.default_rng(k).normal(size=(256,256)).astype('f4'),(0,0),s)*s*2,(R,R),interpolation=cv2.INTER_CUBIC)
E=np.ones((R,R,3),'f4')*np.array([196,180,170],'f4');E+=(b(8,1)*3)[...,None]*np.array([.6,1,1.2]);lat=np.clip(np.abs(x)*1.5-.55,0,1);E-=lat[...,None]*np.array([8,24,24])
V=np.zeros((R,R),'f4')
for i in range(90):   # vene: dai lati verso l'iride, a zig-zag
    s=rng.choice([-1,1]);an=rng.normal(0,.42)+(0 if s>0 else np.pi);rr=rng.uniform(.9,1.15);p=[];d9=0.;fine=rng.uniform(.58,.8)
    while rr>fine:p.append(((rr*np.cos(an)+1)*R/2,(1-rr*np.sin(an))*R/2));rr-=.012;an+=(d9:=.8*d9+rng.normal(0,.008))
    L=np.zeros((R,R),'u1');cv2.polylines(L,[np.array(p,'f4').round().astype('i4')],False,255,int(rng.choice([1,1,2])),cv2.LINE_AA);V=np.maximum(V,L.astype('f4')/255*rng.uniform(.08,.3))
V=cv2.GaussianBlur(V,(0,0),1.1);E*=(1-.30*np.clip((y-.35)/.5,0,1))[...,None];E-=V[...,None]*np.array([30,100,95])
k=np.clip((q-.95)/.12,0,1);k=k*k*(3-2*k);out=C*(1-k[...,None])+E*k[...,None]
cv2.imwrite('/tmp/wren-testa/f_occhio.png',np.clip(out,0,255)[...,::-1].astype('u1'));cv2.imwrite('/tmp/wren-testa/w1.jpg',cv2.resize(np.clip(out,0,255)[...,::-1].astype('u1'),(1000,1000),interpolation=cv2.INTER_AREA))
