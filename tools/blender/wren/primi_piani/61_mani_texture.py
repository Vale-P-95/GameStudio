"""Mani di Wren per i primi piani: via le ombre dipinte fra le dita, vene, nocche, unghie lucide, grana della pelle.
uso: 61_mani_texture.py colore.jpg normale.png luce.png uscita_prefisso
Scrive _colore, _normale, _rugosita (4096) e _mappe (R luce del cielo, G bianco, B quanto passa la luce)."""
import sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
fc,fn,fl,out=sys.argv[1:5]; L=4096; G=nd.gaussian_filter; rng=np.random.default_rng(61)
im0=np.asarray(Image.open(fc).convert('RGB')).astype(np.float32); K=im0.shape[0]; lum=im0.mean(2)
luce=np.asarray(Image.open(fl).convert('L').resize((K,K))).astype(np.float32)/255
buona=luce>.02; usata=nd.binary_dilation(buona,iterations=6)
# il cotto lascia a zero i triangoli nascosti fra le dita: li' colore e luce si prendono dai punti buoni piu' vicini
vic=nd.distance_transform_edt(~nd.binary_erosion(buona,iterations=3),return_distances=False,return_indices=True); luce=np.where(buona,luce,G(luce[tuple(vic)],4)*.8)
# 1. ombre dipinte: chiazze scure e brune larghe piu' di una piega
sm=G(lum,3); fondo=nd.zoom(nd.median_filter(nd.zoom(lum,1/8,order=1),size=41),8,order=1)
med_l=np.median(sm[usata]); scuro=nd.binary_opening((sm<np.minimum(fondo-13,136))|(sm<med_l-24),iterations=5); scuro=nd.binary_dilation(scuro,iterations=9)|~buona
def tira(img,buco):   # riempie il buco dai bordi, dal grosso al fine
    liv=[(img*~buco[...,None],(~buco).astype(np.float32))]
    while liv[-1][0].shape[0]>8:
        p,w=liv[-1]; h=p.shape[0]//2; liv.append((p.reshape(h,2,h,2,3).mean((1,3)),w.reshape(h,2,h,2).mean((1,3))))
    f=liv[-1][0]/np.maximum(liv[-1][1],1e-6)[...,None]
    for p,w in liv[-2::-1]:
        f=nd.zoom(f,(2,2,1),order=1); k=np.clip(w*2,0,1)[...,None]; f=f*(1-k)+np.where(w[...,None]>1e-3,p/np.maximum(w,1e-3)[...,None],0)*k
    return f
pieno=tira(im0,scuro); a=np.clip(G(scuro.astype(np.float32),4)*1.6-.3,0,1)[...,None]; im=im0*(1-a)+(pieno-3)*a
# bordi arancioni delle dita: il colore largo torna verso la pelle media, la luce resta
m=G(im,(26,26,0)); med=np.median(im[usata],0); cr=m/m.mean(2,keepdims=True); cm=med/med.mean(); im*=1+(cm/cr-1)*.5
im=np.asarray(Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((L,L),Image.LANCZOS)).astype(np.float32); S=L/810
# 2. vene del dorso, in coordinate della tavola 810
V=[[(172,408),(160,452),(146,500),(150,552)],[(163,446),(178,492),(168,560)],[(204,432),(214,486),(208,556)],[(180,494),(206,522),(222,556)],[(236,470),(262,498),(300,520)],[(150,300),(168,350),(172,408)],[(196,310),(204,368),(204,432)]]
T=Image.new('L',(L//4,L//4),0); D=ImageDraw.Draw(T); s4=S/4
for q in V:
    q=np.array(q,float); t=np.linspace(0,len(q)-1,60); x=np.interp(t,range(len(q)),q[:,0]); y=np.interp(t,range(len(q)),q[:,1]); x=nd.gaussian_filter1d(x,5)+1.6*np.sin(t*4.1+q[0,0]); y=nd.gaussian_filter1d(y,5)
    D.line([(a*s4,b*s4) for a,b in zip(x,y)],fill=255,width=11,joint='curve')
vena=nd.zoom(G(np.asarray(T).astype(np.float32)/255,5.5),4,order=1)
# 3. unghie
UN=[(45,707,13,14),(122,761,14,15),(209,780,16,16),(322,728,15,16),(395,548,15,14)]
yy,xx=np.mgrid[0:L,0:L].astype(np.float32); ung=np.zeros((L,L),np.float32)
for cx,cy,rx,ry in UN:
    x0,x1,y0,y1=[int(v*S) for v in (cx-30,cx+30,cy-30,cy+30)]; sl=np.s_[y0:min(y1,L),x0:x1]
    d=np.sqrt(((xx[sl]/S-cx)/rx)**2+((yy[sl]/S-cy)/ry)**2); ung[sl]=np.maximum(ung[sl],np.clip((1.02-d)/.10,0,1))
pelle=1-ung
# 4. grana: rombi fini della pelle del dorso, piu' morbida sul palmo
n1=rng.normal(0,1,(L,L)).astype(np.float32); g=G(n1,(1.6,3.6))+G(np.roll(n1,997,0),(3.6,1.6)); g-=G(g,9); g/=g.std()
dorso=np.clip((400-xx/S)/30,0,1)
h=-np.clip(g,-.3,2.2)*(.40+.45*dorso)*pelle + vena*34*dorso
gy,gx=np.gradient(h); n=np.asarray(Image.open(fn).convert('RGB').resize((L,L),Image.BICUBIC)).astype(np.float32)/127.5-1
n[...,:2]*=(1-.45*ung)[...,None]     # la lamina dell'unghia e' liscia
n[...,0]-=gx*.30; n[...,1]+=gy*.30; n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*.5+.5)*255+.5).clip(0,255).astype(np.uint8)).save(out+'_normale.png',compress_level=1)
im*=1-.030*np.clip(g,0,2.5)[...,None]*pelle[...,None]
im*=1-vena[...,None]*dorso[...,None]*np.array([.085,.030,.010])       # sotto la pelle la vena toglie rosso
screz=nd.zoom(G(rng.normal(0,1,(L//8,L//8)),(7,7)),8,order=1); screz/=screz.std(); im*=1+screz[...,None]*np.array([.006,-.012,-.010])
im=im*(1-ung[...,None]*.25)+np.array([206,160,146.])*ung[...,None]*.25
Image.fromarray(im.clip(0,255).astype(np.uint8)).save(out+'_colore.png',compress_level=1)
r=.60+.05*np.clip(g,0,2)*pelle-.10*(1-dorso)*0; r=r*(1-ung)+.30*ung; Image.fromarray((r.clip(.05,1)*255).astype(np.uint8)).resize((2048,2048)).save(out+'_rugosita.png',compress_level=1)
lz=np.asarray(Image.fromarray((luce*255).clip(0,255).astype(np.uint8)).resize((2048,2048))); Image.fromarray(np.stack([lz,np.full_like(lz,255),np.full_like(lz,40)],-1)).save(out+'_mappe.png',compress_level=1)
print('OK',out,'ombre tolte %',round(float((scuro&usata).sum()/usata.sum()*100),1))
