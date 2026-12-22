"""Zone di materiale per texel (pelle, capelli, camicia...) per prossimita' di colore, e colori della tavola per zona."""
import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
from paes import *
lab=lambda c:cv2.cvtColor(np.clip(c,0,255).astype('f').reshape(1,-1,3)/255,cv2.COLOR_RGB2LAB)[0]
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
n=sys.argv[1]; d=carica(n,'2'); P,F,UV,T=d['P'],d['F'],d['UV'],d['testa']; chi=d['chi']; nomi=list(d['nomi'])
fv=Image.open(f'{W}raw/viste/{n}/front_rgba.png'); bv_=Image.open(f'{W}raw/viste/{n}/back_rgba.png')
dati={}
for nm,mm,bc in(('testa',T,'testa_BC2'),('corpo',~T,'corpo_BC2')):
    im=np.asarray(Image.open(f'{W}base/{n}_{bc}.png')); S=im.shape[0]; m=raster(UV[mm],S); jj,ii,t,p=posiz(UV[mm],P,F[mm],m); fn=np.cross(P[F[mm][:,1]]-P[F[mm][:,0]],P[F[mm][:,2]]-P[F[mm][:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
    dati[nm]=(im,m,jj,ii,t,p,lab(cv2.GaussianBlur(im,(0,0),S/700)[jj,ii]),fn[t],chi[mm][t])

ZN=dict(pim=['pelle','capelli','tunica','calzoni'],uomo=['pelle','capelli','camicia','gilet','calzoni','cintura','stivali'],donna=['pelle','capelli','camicia','corpetto','gonna','stivali'])[n]
def regole(nm,p,L):
    l,a,b=L.T; x,z=abs(p[:,0]),p[:,2]; y=p[:,1]
    if n=='pim':
        if nm=='testa': return np.where((z<.90)&(b<14)&(a<6),2,np.where((z>1.13)|((l<33)&(z>.945))|(l<16),1,0))
        return np.where((b<9)|(a<1),2,np.where((z>.215)&(z<.50)&(x<.165)&(l<38)&~((l>33)&(a>19)),3,0))
    if n=='uomo':
        if nm=='testa':
            g=((z<1.425)&(y>-.02))|(z<1.385)|((x>.085)&(z<1.41))
            return np.where(g&(a<11.5)&(l>40),2,np.where((z<1.40)&(l<40)&((x>.085)|((y>0.02)))|((z<1.43)&(y>.03)&(l<40)),3,np.where((l<29)|((a<9)&(l<40))|((l<34)&(b<20)),1,0)))
        br=x>.265-.0*z
        return np.where((a<11)&(l>41)&(z>.80),2,np.where((x<.075)&(y<-.05)&(z>1.24)&(a>11),0,np.where(((x>.27)&(z<1.10))|((a>15.5)&(l>36)&(x>.2)),0,np.where((z>.846)|((z>.80)&(x>.17)&(a>8)),3,np.where((z>.75)&(l<36)&(a>7.5),5,np.where((a<8.5)&(z>.28),4,np.where(z>.5,4,6)))))))
    if nm=='testa': return np.where((z<1.47)&(a<2),2,np.where((z<1.45)&(b>20)&(x>.082),3,np.where((z>1.47)&((b<13)|(l<20))&~((x>.078)&(z>1.525)&(z<1.625)&(y>-.045)&(y<.035)&((a>4.5)|((x>.092)&(z>1.545)&(z<1.608)&(y<.018)))),1,0)))
    return np.where((a<2.5)&(z>1.0),2,np.where((x>.205)|((z>1.375)&(x<.07)&(y<0))|((z<.287)&(z>.165))|((z>1.33)&(a>15)&(x<.075)),0,np.where(z>1.02,3,np.where((z>.17),4,5))))
def zone(nm):
    im,m,jj,ii,t,p,L,fn,ch=dati[nm]; q=regole(nm,p,L); Z=np.full(m.shape,255,np.uint8); Z[jj,ii]=q
    k=5 if nm=='corpo' else 9; best=np.zeros(m.shape,'f'); out=Z.copy()
    for i in range(len(ZN)):
        c=cv2.GaussianBlur((Z==i).astype('f'),(0,0),k); s=(c>best)&(Z<255); out[s]=i; best=np.maximum(best,c)
    return out
def tavola(nm,Z):
    """colore Lab medio della tavola e del modello per zona (viste davanti e dietro)"""
    im,m,jj,ii,t,p,L,fn,ch=dati[nm]; H=P[:,2].min(),P[:,2].max(); cx=(P[:,0].min()+P[:,0].max())/2; R={}
    for img_,sg in((fv,1),(bv_,-1)):
        A=np.asarray(img_); al=A[...,3]>128; yy,xx=np.nonzero(al); y0,y1,x0,x1=yy.min(),yy.max(),xx.min(),xx.max(); s=(y1-y0)/(H[1]-H[0]); g=np.nonzero(-sg*fn[:,1]>.6)[0][::7]
        u=((x0+x1)/2+sg*(p[g,0]-cx)*s).astype(int).clip(0,A.shape[1]-1); v=(y1-(p[g,2]-H[0])*s).astype(int).clip(0,A.shape[0]-1); ok=al[v,u]; C=lab(A[v,u,:3].astype('f'))
        for i in range(len(ZN)):
            k=ok&(Z[jj[g],ii[g]]==i)
            if k.sum()>300: R.setdefault(i,[]).append((k.sum(),np.median(C[k],0),np.median(L[g][k],0)))
    return R
if __name__=='__main__':
    Zt={nm:zone(nm) for nm in dati}; T_={}
    for nm in dati:
        Image.fromarray(Zt[nm]).save(f'{W}base/{n}_{nm}_zone.png',compress_level=1)
        for i,q in tavola(nm,Zt[nm]).items(): T_.setdefault(i,[]).extend(q)
    ris={}
    for i,q in sorted(T_.items()):
        w=np.array([a[0] for a in q]); c=sum(a[0]*a[1] for a in q)/w.sum(); k=sum(a[0]*a[2] for a in q)/w.sum(); ris[ZN[i]]=(c.round(1).tolist(),k.round(1).tolist()); print(n,ZN[i],'tavola',c.round(0),'modello',k.round(0))
    import json; json.dump(ris,open(f'{W}base/{n}_zone.json','w'))
    cz=np.array([[230,160,120],[60,30,20],[240,230,180],[200,60,60],[60,160,60],[250,200,0],[60,60,220]],np.uint8)
    bpy.ops.wm.read_factory_settings(use_empty=True); from rend import setup,sheet; ms=[]
    for nm in('testa','corpo'): Image.fromarray(cz[riempi(Zt[nm],dati[nm][1],0)]).save(f'/tmp/zz_{n}_{nm}.png'); ms.append(mat(nm,f'/tmp/zz_{n}_{nm}.png'))
    mesh('c',P,F,UV,ms,~T); setup(False,4,world=1.2,key=.3); h=P[:,2].max(); sheet(f'{W}z_{n}.jpg',[(0,0,0,0,h/2,h*1.03),(180,0,0,0,h/2,h*1.03),(0,0,0,0,h*.88,h*.3),(90,0,0,0,h*.88,h*.3)],(600,700))
