"""Iride nocciola di Wren, senza ombra dipinta: la fanno le palpebre. uso: 52_occhio_texture.py f_occhio.png"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
L=2048; RI=.256; rng=np.random.default_rng(52); G=nd.gaussian_filter
v,u=np.mgrid[0:L,0:L]/L+.5/L-.5; r=np.hypot(u,v); a=np.arctan2(v,u); q=r/RI
def raggi(n,liscia,liscia_r,seme):  # disturbo in polari: fibre dal centro al bordo
    t=np.random.default_rng(seme).normal(0,1,(n,96)); t=G(t,(liscia,liscia_r),mode=('wrap','nearest')); t/=t.std()
    storta=.05*np.sin(a*7+1)*q+.03*np.sin(a*13)*q
    return nd.map_coordinates(t,[((a+storta)/(2*np.pi)%1)*n,np.clip(q,0,1)*95],order=1,mode='wrap')
fine=raggi(900,.8,16,1); media=raggi(240,1.0,12,2); larga=raggi(60,1.2,10,3)
f=.5*fine+.4*media+.3*larga
nocc=np.array([128,88,46.]); chiaro=np.array([186,142,82.]); verde=np.array([104,98,62.]); bordo=np.array([46,38,28.]); ambra=np.array([150,88,34.])
col=nocc+(verde-nocc)*np.clip((q-.45)/.4,0,1)[...,None]*.6
col=col+(ambra-col)*np.exp(-((q-.40)/.09)**2)[...,None]*.7      # collaretto caldo intorno alla pupilla
col=col*(1+.24*f[...,None]); col=col+(chiaro-col)*np.clip(media*.6+fine*.35-.35,0,1)[...,None]*.55
cripte=np.clip(-larga-.7,0,1)*np.clip((q-.42)/.1,0,1)*np.clip((.85-q)/.1,0,1); col*=1-.38*cripte[...,None]
col+= (bordo-col)*np.clip((q-.83+.02*media)/.17,0,1)[...,None]**1.3*.85
pup=np.clip((q-.33-.006*fine)/.03,0,1); col=col*pup[...,None]+np.array([5,4,4.])*(1-pup[...,None])
# bianco: avorio al centro, rosato e venato verso gli angoli
s=np.clip((r-.27)/.20,0,1); scl=np.array([205,197,189.])*(1-s[...,None])+np.array([184,146,134.])*s[...,None]
nb=G(rng.normal(0,1,(L,L)),40); scl*=1+.008*(nb/nb.std())[...,None]
from PIL import ImageDraw
t=Image.new('L',(L,L),0); d=ImageDraw.Draw(t)
for _ in range(110):
    lato=rng.choice([0,np.pi]); an=lato+rng.normal(0,.55); R=.45*L; p=np.array([L/2+np.cos(an)*R,L/2+np.sin(an)*R]); di=an+np.pi+rng.normal(0,.4); w=rng.uniform(1.6,5.5)
    for _ in range(int(rng.uniform(25,70))):
        di+=rng.normal(0,.30); di+= .10*np.sin(an+np.pi-di); n=p+np.array([np.cos(di),np.sin(di)])*7
        if np.hypot(*(n-L/2))<.285*L: break
        d.line([*p,*n],fill=int(70+70*w/5.5),width=max(1,int(round(w)))); p=n; w*=.978
ve=G(np.asarray(t).astype(float)/255,1.1)[...,None]; scl=scl*(1-ve)+np.array([170,70,58.])*ve
g=col.mean(2,keepdims=True); col=(g+(col-g)*.74)*.80
m=np.clip((r-RI*.965)/(RI*.09),0,1); m=(m*m*(3-2*m))[...,None]   # il limbo e' sfumato
Image.fromarray((col*(1-m)+scl*m).clip(0,255).astype(np.uint8)).save(sys.argv[1],compress_level=3)
