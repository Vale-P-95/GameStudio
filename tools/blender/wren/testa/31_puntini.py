"""puntini.py: schiarisce i puntini quasi neri che il modello generato ha lasciato su tempie e zigomi; le lentiggini tenui restano"""
import cv2,numpy as np
f='/tmp/wren-testa/T_colore_q.png';a=cv2.imread(f);S=a.shape[0]/1000
m=np.zeros(a.shape[:2],np.uint8)
def box(x0,y0,x1,y1,v):cv2.rectangle(m,(int(x0*S),int(y0*S)),(int(x1*S),int(y1*S)),v,-1)
box(290,250,800,900,255)
for b in((405,555,458,765),(445,570,535,722),(405,355,470,560),(445,375,540,530),(565,480,725,650)):box(*b,0)
m=cv2.GaussianBlur(m,(0,0),5*S)/255.
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35));c=cv2.GaussianBlur(cv2.morphologyEx(a,cv2.MORPH_CLOSE,k),(0,0),6).astype(np.float32)
l=c@np.array([.11,.59,.30],np.float32);pelle=np.clip((l-112)/25,0,1)*m
af=a.astype(np.float32);d=np.clip(c-af,0,255);g=d.mean(2)
L=34.;t=(1-L*(1-np.exp(-g/L))/np.maximum(g,1e-3))*pelle   # curva: il segno resta, solo meno nero
out=af+d*t[...,None];cv2.imwrite('/tmp/wren-testa/T_colore_r.png',out.round().astype(np.uint8));print('texel toccati',float((t>.1).mean()))
A=np.hstack([a[2300:3500,1500:3100],out[2300:3500,1500:3100].astype(np.uint8)]);cv2.imwrite('/tmp/wren-corpo/v.jpg',cv2.resize(A,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
