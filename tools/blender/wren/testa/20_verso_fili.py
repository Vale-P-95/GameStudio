"""Dalla tavola: maschera dei capelli e direzione dei fili (tensore di struttura) per ogni vista."""
import cv2,numpy as np
O={}
for n in('fronte','alto','lato','nuca'):
    i=cv2.imread(n+'.png');b=np.median(i[:40].reshape(-1,3),0) if n!='alto' else np.array([172,172,172]);h=cv2.cvtColor(i,cv2.COLOR_BGR2LAB).astype('f4');fg=np.abs(i.astype('f4')-np.median(i[:25,:60].reshape(-1,3),0)).max(2)>18
    L=cv2.GaussianBlur(h[...,0],(0,0),3);sat=cv2.GaussianBlur(np.hypot(h[...,1]-128,h[...,2]-128),(0,0),2);m=fg&(L<98);m=cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)))
    k,lab,st,_=cv2.connectedComponentsWithStats(m);m=(lab==1+st[1:,4].argmax()).astype('u1')
    g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype('f4');u=cv2.resize(g,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);u=np.log(u+8);u=cv2.GaussianBlur(u,(0,0),1.2);gx,gy=cv2.Sobel(u,cv2.CV_32F,1,0),cv2.Sobel(u,cv2.CV_32F,0,1)
    a,bb,c=[cv2.resize(cv2.GaussianBlur(q,(0,0),7),(i.shape[1],i.shape[0]),interpolation=cv2.INTER_AREA) for q in(gx*gx,gx*gy,gy*gy)]
    th=.5*np.arctan2(2*bb,a-c)+np.pi/2;co=np.sqrt((a-c)**2+4*bb**2)/(a+c+1e-6);O[n]=dict(m=m>0,th=th,co=co)
    v=i.copy();v[m==0]//=3
    for y in range(4,i.shape[0],11):
        for x in range(4,i.shape[1],11):
            if m[y,x] and co[y,x]>.2:d=np.array([np.cos(th[y,x]),np.sin(th[y,x])])*6;cv2.line(v,tuple(int(q) for q in(x-d[0],y-d[1])),tuple(int(q) for q in(x+d[0],y+d[1])),(0,255,255),1,cv2.LINE_AA)
    O[n]['v']=v;print(n,'pixel capelli',m.sum(),'coerenza media',co[m>0].mean().round(2))
np.savez('campo.npz',**{f'{n}_{k}':O[n][k] for n in O for k in('m','th','co')});cv2.imwrite('/tmp/wren-testa/w1.jpg',np.hstack([O[n]['v'] for n in O]))
