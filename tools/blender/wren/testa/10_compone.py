"""Compone le mappe finali della testa: colore, rugosita', normale. Gira nel venv con cv2."""
import cv2,numpy as np
R=4096
col=cv2.imread('/tmp/wren-testa/t_colore.png');orm=cv2.imread('/tmp/wren-testa/t_orm.png');N=np.load('/tmp/wren-testa/t_normale.npy').astype('f4');S=np.load('/tmp/wren-testa/t_forma.npy').astype('f4')
m=(col.max(2)>2)
# buchi: riempimento piramidale (medie pesate a scale crescenti), poi margine infinito
def riempi(a,ok):
    a=a.astype('f4')*ok[...,None];w=ok.astype('f4');P=[(a,w)]
    while min(P[-1][1].shape)>2:P.append((cv2.resize(P[-1][0],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(P[-1][1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
    c,wc=P[-1];x=c/np.maximum(wc,1e-6)[...,None]
    for c,wc in P[-2::-1]:
        u=cv2.resize(x,(wc.shape[1],wc.shape[0]),interpolation=cv2.INTER_LINEAR).reshape(c.shape);k=np.clip(wc,0,1)[...,None];x=c/np.maximum(wc,1e-6)[...,None]*k+u*(1-k)
    return x
ok=cv2.erode(m.astype('u1'),np.ones((5,5)))>0
col=np.clip(riempi(col,ok),0,255);orm=np.clip(riempi(orm,ok),0,255)
# normale fine di Tripo: solo i dettagli sotto ~2.5 mm, il resto viene dalla forma di Meshy
n=N*2-1;xy=n[...,:2]/np.maximum(n[...,2:],.35);xy[~ok]=0
g=cv2.resize(cv2.GaussianBlur(cv2.resize(xy,(1024,1024),interpolation=cv2.INTER_AREA),(0,0),5),(R,R),interpolation=cv2.INTER_LINEAR);f=np.clip(xy-g,-.6,.6)
# labbra e palpebre: da Tripo si prende anche l'incisione media (fino a ~8 mm), non solo la grana
mm=np.load('/tmp/wren-testa/f_masch.npy').astype('f4');ml=cv2.resize(np.clip(np.max(mm[...,1:3],2)*1.0,0,1),(1024,1024),interpolation=cv2.INTER_AREA);ml=cv2.GaussianBlur(cv2.dilate(ml,np.ones((25,25))),(0,0),9);print('zona labbra e palpebre',(ml>.3).mean().round(4))
g2=cv2.resize(cv2.GaussianBlur(cv2.resize(xy,(1024,1024),interpolation=cv2.INTER_AREA),(0,0),17),(R,R),interpolation=cv2.INTER_LINEAR);ml=cv2.resize(ml,(R,R))[...,None];f=f*(1-ml)+np.clip(xy-g2,-.7,.7)*ml
s=S*2-1;sxy=s[...,:2]/np.maximum(s[...,2:],.35);bad=(s[...,2]<.45);sxy[bad]=0
# dove la proiezione di Tripo e' storta (orecchie, orli, bocca) i dettagli si spengono
st=cv2.resize(cv2.GaussianBlur(cv2.resize((n[...,2]<.72).astype('f4'),(512,512),interpolation=cv2.INTER_AREA),(0,0),3),(R,R));f*=np.clip(1-3*st,0,1)[...,None]
t=np.dstack([sxy+f*.9,np.ones((R,R),'f4')]);t/=np.linalg.norm(t,axis=2,keepdims=True)
np.save('/tmp/wren-testa/f_normale.npy',t.astype('f2'));cv2.imwrite('/tmp/wren-testa/f_normale.png',((t[...,::-1]*.5+.5)*65535).astype('u2'))
print('ok')
