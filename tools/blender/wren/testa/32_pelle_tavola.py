"""pelle_tavola.py: porta la pelle generata verso la tavola del volto (meno arancione), labbra piu' rosate, sopracciglia piu' calde, lentiggini bruno-rossastre.
Guadagni dalle misure affiancate di fronte, guance, naso e mento. Le mani prendono lo stesso guadagno."""
import cv2,numpy as np
cv2.setNumThreads(4);rg=np.random.default_rng(12);a=cv2.imread('/tmp/wren-testa/T_colore_r.png');n=a.shape[0];S=n/1000
G=np.array([1.17,1.035,.925],np.float32)   # BGR, spazio lineare
lut=lambda k:np.clip((np.where((l:=np.arange(256)/255.)>.04045,((l+.055)/1.055)**2.4,l/12.92)*k),0,1)
def cod(x):return (np.where(x>.0031308,1.055*x**(1/2.4)-.055,x*12.92)*255).round().astype(np.uint8)
def guad(i):return cv2.merge([cv2.LUT(i[...,c],cod(lut(G[c]))) for c in range(3)])
o=guad(a)
# solo pelle: i capelli dipinti sotto le ciocche restano
h=cv2.resize(a,(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32);sat=h[...,2]-h[...,0]
# labbra
m=np.zeros((1024,1024),np.float32);q=1.024
cv2.ellipse(m,(int(676*q),int(562*q)),(int(27*q),int(74*q)),0,0,360,1,-1);m=cv2.GaussianBlur(m,(0,0),7);r=np.clip((h[...,2]-h[...,1]-48)/18,0,1);L=cv2.GaussianBlur(m*r,(0,0),2)
# sopracciglia: scure e in quella fascia
b=np.zeros_like(m);cv2.ellipse(b,(int(440*q),int(420*q)),(int(32*q),int(98*q)),0,0,360,1,-1);cv2.ellipse(b,(int(436*q),int(672*q)),(int(34*q),int(98*q)),0,0,360,1,-1);b=cv2.GaussianBlur(b,(0,0),5);lu=h.mean(2);B=cv2.GaussianBlur(b*np.clip((112-lu)/35,0,1),(0,0),1.2)
# lentiggini: piccole, irregolari, fitte su naso e zigomi, rade sulla fronte
Q=2048;f=np.zeros((Q,Q),np.uint8);s=Q/1000
def macchie(cx,cy,sx,sy,num,rmax):
    for x,y in rg.normal((cx,cy),(sx,sy),(num,2)):
        r_=np.clip(rg.lognormal(-.1,.42),.45,rmax);k=int(rg.uniform(60,220))
        cv2.ellipse(f,(int(x*s*8),int(y*s*8)),(int(r_*s*8),int(r_*rg.uniform(.6,1)*s*8)),rg.uniform(0,180),0,360,k,-1,cv2.LINE_AA,3)
macchie(572,430,34,48,110,1.9);macchie(566,712,34,50,110,1.9);macchie(560,565,34,30,90,1.6);macchie(370,560,34,95,60,1.6)
f=cv2.GaussianBlur(f,(0,0),1.1);v=np.zeros((Q,Q),np.uint8);cv2.rectangle(v,(int(300*s),int(300*s)),(int(660*s),int(860*s)),255,-1)
for e,d in(((502,446),(62,60)),((490,668),(62,62))):cv2.ellipse(v,(int(e[0]*s),int(e[1]*s)),(int(d[0]*s*.72),int(d[1]*s)),0,0,360,0,-1)
v=cv2.GaussianBlur(v,(0,0),9);f=cv2.multiply(f,v,scale=1/255)
# barba corta: peli di 1-2 mm, fitti su mento, baffi e mandibola, radi sulle guance basse
b0=np.zeros((Q,Q),np.uint8);c0=np.zeros((Q,Q),np.uint8);cy=566
X_=rg.uniform(600,860,17000);Y_=rg.uniform(cy-215,cy+215,17000);e_=np.abs(Y_-cy)/215
baffi=np.exp(-((X_-640)/13)**2)*(e_<.42);mento=np.clip((X_-705)/25,0,1)*np.clip((845-X_)/40,0,1)*(1-.35*e_);guance=np.clip((X_-(655-20*e_))/60,0,1)*np.clip((e_-.38)/.15,0,1)*np.clip((1-e_)/.28,0,1)*np.clip((845-X_)/40,0,1)*.8
de=np.clip(baffi*.9+mento+guance,0,1);k=rg.uniform(0,1,17000)<de
for x,y,d_ in zip(X_[k],Y_[k],de[k]):
    if ((x-676)/26)**2+((y-562)/76)**2<1:continue
    l=rg.uniform(1.6,5.2);an=rg.normal(0,.45)+np.sign(y-cy)*.35*min(1,abs(y-cy)/120);p0=(int(x*s*16),int(y*s*16));p1=(int((x+l*np.cos(an))*s*16),int((y+l*np.sin(an))*s*16));cv2.line(b0,p0,p1,int(rg.uniform(90,215)*(.5+.5*d_)),1,cv2.LINE_AA,4);cv2.circle(c0,(p0[0]//16,p0[1]//16),7,40,-1)
# sopracciglia: peli singoli ai bordi, verso l'alto vicino al naso e verso la tempia in coda
pb=np.zeros((Q,Q),np.uint8);bm=cv2.resize(B,(Q,Q))
for (cx_,cy_,lat) in((440,420,-1),(436,672,1)):
    X9=rg.uniform(cx_-40,cx_+36,5200);Y9=rg.uniform(cy_-104,cy_+104,5200)
    for x,y in zip(X9,Y9):
        if bm[min(int(y*s),Q-1),min(int(x*s),Q-1)]<.22:continue
        e=np.clip(((y-cy_)*lat+90)/180,0,1);an=(1-e)*1.35-.10+rg.normal(0,.16);l=rg.uniform(7,14)*(1.05-.35*e)   # e: 0 naso, 1 tempia
        x1=x-l*np.sin(an);y1=y+lat*l*np.cos(an);xm=(x+x1)/2-l*.06;ym=(y+y1)/2
        cv2.polylines(pb,[np.array([(x*s*16,y*s*16),(xm*s*16,ym*s*16),(x1*s*16,y1*s*16)],np.int32)],False,int(rg.uniform(60,190)),1,cv2.LINE_AA,4)
pb=cv2.GaussianBlur(pb,(0,0),.5)
b0=cv2.GaussianBlur(b0,(0,0),.55);c0=cv2.GaussianBlur(c0,(0,0),22)
up=lambda x:cv2.resize(x,(n,n),interpolation=cv2.INTER_CUBIC)
x0,x1,y0,y1=int(260*S),int(870*S),int(270*S),int(900*S);z=o[y0:y1,x0:x1].astype(np.float32)
F=up(f)[y0:y1,x0:x1,None].astype(np.float32)/255;z*=1-F*np.array([.48,.39,.20],np.float32)
z*=1-up(b0)[y0:y1,x0:x1,None].astype(np.float32)/255*np.array([.62,.60,.56],np.float32);z*=1-up(c0)[y0:y1,x0:x1,None].astype(np.float32)/255*np.array([.62,.60,.55],np.float32)*.80;t=up(L)[y0:y1,x0:x1,None];z*=1+t*np.array([.0,-.055,-.035],np.float32)
t=np.clip(up(B),0,1)[y0:y1,x0:x1,None];z*=1+t*np.array([-.46,-.37,-.27],np.float32);z*=1-up(pb)[y0:y1,x0:x1,None].astype(np.float32)/255*np.array([.74,.70,.63],np.float32)
o[y0:y1,x0:x1]=np.clip(z,0,255).astype(np.uint8);cv2.imwrite('/tmp/wren-testa/T_colore_s.png',o,[cv2.IMWRITE_PNG_COMPRESSION,1])
for l in('dx','sx'):cv2.imwrite(f'/tmp/wren-corpo/M_colore_{l}_t.png',guad(cv2.imread(f'/tmp/wren-corpo/M_colore_{l}.png')),[cv2.IMWRITE_PNG_COMPRESSION,1])
# iride: meno verde, bruno caldo come nella tavola
e=cv2.imread('/tmp/wren-testa/f_occhio.png').astype(np.float32);k=e.shape[0];yy,xx=np.mgrid[:k,:k];d=np.hypot(xx-k/2,yy-k/2)/k;w=np.clip((.262-d)/.02,0,1)[...,None]
e*=1-(1-w)*(1-np.array([.90,.91,.92],np.float32));e*=1+w*(np.array([.76,.79,.86],np.float32)-1);cv2.imwrite('/tmp/wren-testa/f_occhio_t.png',np.clip(e,0,255).astype(np.uint8))
cv2.imwrite('/tmp/wren-corpo/v.jpg',cv2.resize(o[y0:y1,x0:x1],None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
