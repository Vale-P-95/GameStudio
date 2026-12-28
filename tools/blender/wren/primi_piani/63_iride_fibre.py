"""Iride di Wren disegnata a strati come lo stroma vero: fondo scuro, cripte, fibre ondulate che si intrecciano, collaretto a zigzag,
zona della pupilla piu' fine e calda, chiazze di colore. Riscrive solo il disco dell'iride. uso: 63_iride_fibre.py ingresso.png uscita.png"""
import sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
L=2048; RI=.256; S=2; M=int(L*RI*1.16)*2; W=M*S; R=L*RI*S; rng=np.random.default_rng(631); G=nd.gaussian_filter
v,u=(np.mgrid[0:W,0:W]-W/2+.5)/R; q=np.hypot(u,v); a=np.arctan2(v,u)
def giro(seme,n=360,s=8):   # disturbo liscio lungo l'angolo
    t=G(np.random.default_rng(seme).normal(0,1,n),s,mode='wrap'); t/=t.std(); return t
def val(t,an): return np.interp((an/(2*np.pi)%1)*len(t),np.arange(len(t)+1),np.r_[t,t[0]])
zz=giro(1,720,5)*.020+giro(2,720,14)*.022; coll=lambda an:.445+val(zz,an)     # raggio del collaretto
ondula=[giro(10+i,360,6) for i in range(6)]
def macchie(seme,s): t=G(np.random.default_rng(seme).normal(0,1,(W//8,W//8)),s); return nd.zoom(t/t.std(),8,order=1)[:W,:W]
def im(c=0): return Image.new('L',(W,W),c)
def px(an,r): return W/2+np.cos(an)*r*R,W/2+np.sin(an)*r*R
# strati: luce delle fibre (128 = fondo) con ombra sotto ciascuna
F=im(96); D=ImageDraw.Draw(F)
def fibra(an,r0,r1,w,c,storta,onda):
    n=22; r=np.linspace(r0,r1,n); f=ondula[rng.integers(6)]; fa=rng.uniform(0,6.28)
    t=np.linspace(0,1,n); al=an+storta*t+onda*np.interp(r*150+fa*50,np.arange(720)%720,np.r_[f,f])*(.3+.7*t); x,y=px(al,r); w_=w*(1-.30*t)
    P=list(zip(x,y))
    for i in range(n-1): D.line([P[i],P[i+1]],fill=max(c-46,20),width=int(round(w_[i]+3.2)))
    for i in range(n-1): D.line([P[i],P[i+1]],fill=c,width=max(1,int(round(w_[i]))))
# cripte: pozzi a rombo fra collaretto e meta' iride
C=im(0); DC=ImageDraw.Draw(C)
for _ in range(34):
    an=rng.uniform(0,6.283); r=coll(an)+rng.uniform(.03,.20); l=rng.uniform(.030,.075); w=l*rng.uniform(.35,.6)
    p=[px(an,r-l),px(an+w/r,r-.1*l),px(an+w*.3/r,r+l),px(an-w/r,r+.15*l)]; DC.polygon(p,fill=int(rng.uniform(120,255)))
C=G(np.asarray(C).astype(np.float32)/255,9)
for giro_ in range(3):      # dal fondo alla superficie: sempre piu' chiare e piu' rade
    for _ in range((1100,900,520)[giro_]):
        an=rng.uniform(0,6.283); r0=coll(an)+rng.uniform(-.03,.05 if giro_ else .25); r1=rng.uniform(.93,1.06) if rng.random()<.85 else rng.uniform(.7,.9)
        fibra(an,r0,r1,rng.uniform(2.5,(9,10,11)[giro_]),int(np.clip(rng.normal((108,126,146)[giro_],20),50,225)),rng.normal(0,.085),rng.uniform(.004,.022))
for _ in range(1300):       # zona della pupilla
    an=rng.uniform(0,6.283); fibra(an,.20,coll(an)-rng.uniform(-.01,.05),rng.uniform(1.6,4.2),int(np.clip(rng.normal(128,26),50,215)),rng.normal(0,.035),.004)
for k in range(150):        # collaretto: cordoncini che si annodano
    an=k/150*6.283+rng.normal(0,.02); b=an+rng.normal(0,.09); D.line([px(an,coll(an)),px((an+b)/2,coll((an+b)/2)+rng.uniform(-.012,.018)),px(b,coll(b))],fill=int(rng.uniform(130,165)),width=int(rng.uniform(6,15)),joint='curve')
f=G(np.asarray(F).astype(np.float32),2.4); f-=(G(f,60)-120)*.6; lum=np.clip(f/125,.15,2)
solchi=1-.10*np.exp(-((q-.80-val(giro(5)*.012,a))/.012)**2)-.08*np.exp(-((q-.89-val(giro(6)*.012,a))/.010)**2)   # pieghe di contrazione
lum*=solchi*(1-.40*C*np.clip((q-coll(a))/.03,0,1))
c=lambda *t:np.array(t,np.float32); m1=macchie(21,26); m2=macchie(22,14); e=lambda x:x[...,None]
col=c(112,82,46)+e(np.clip(m1*.5+.35,0,1))*(c(92,90,58)-c(112,82,46))           # nocciola e verde bruno a chiazze
col=col+e(np.clip(m2*.7-.55,0,1)*.7)*(c(150,104,50)-col)                          # chiazze ambra
k=np.clip((coll(a)+.13+.03*val(giro(7),a)-q)/.24,0,1); k=k*k*(3-2*k); col=col+e(k*.62)*(c(138,80,36)-col)     # caldo dentro il collaretto
for _ in range(9):
    an=rng.uniform(0,6.283); r=rng.uniform(.5,.88); x,y=px(an,r); d=np.hypot(np.arange(W)[None]-x,np.arange(W)[:,None]-y); col=col+e(np.exp(-(d/(rng.uniform(.010,.028)*R))**2)*.55)*(c(70,42,24)-col)
col=col*e(lum**1.05)
lim=.965+.0035*val(giro(8,360,5),a)+.004*val(giro(9,360,18),a)
col*=e(1-.62*np.clip((q-(lim-.13))/.17,0,1)**2.2)       # limbo: si scurisce piano, mai un anello nero
col=np.asarray(Image.fromarray(col.clip(0,255).astype(np.uint8)).resize((M,M),Image.LANCZOS)).astype(np.float32); m=np.asarray(Image.fromarray(((1-np.clip((q-lim+.035)/.13,0,1))*255).astype(np.uint8)).resize((M,M),Image.LANCZOS)).astype(np.float32)/255
m=(m*m*(3-2*m))[...,None]
base=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32).copy(); o=(L-M)//2
qq=np.hypot(*((np.mgrid[0:L,0:L]+.5)/L-.5))/RI; bianco=base[qq>1.12].reshape(-1,3); sc=np.median(base[(qq>1.10)&(qq<1.16)],0); ww=np.clip((1.24-qq)/.14,0,1)[...,None]; base=base*(1-ww)+sc*ww
z=base[o:o+M,o:o+M]; base[o:o+M,o:o+M]=z*(1-m)+col*m
Image.fromarray(base.clip(0,255).astype(np.uint8)).save(sys.argv[2],compress_level=3); print('OK',col[M//2-200:M//2+200].mean((0,1)))
