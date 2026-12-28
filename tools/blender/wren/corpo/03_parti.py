import sys;sys.path.insert(0,'/tmp/wren-corpo')
import numpy as np,scipy.sparse as sp;from scipy.sparse.csgraph import connected_components;from ras import ras;from PIL import Image
d=np.load('/tmp/wren-corpo/dec.npz');v,f,uv=d['v'],d['f'],d['uv'];C=np.load('/tmp/wren-corpo/col.npy',mmap_mode='r');nf=len(f)
# colore medio della faccia su piu' punti
w=np.array([[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]]);p=np.einsum('kj,fjc->fkc',w,uv);fc=np.asarray(C[(p[...,1]*4096).astype(int).clip(0,4095),(p[...,0]*4096).astype(int).clip(0,4095)]).astype(float).mean(1)
def lab(c):
    c=(c/255.);c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92);X=c@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/[.9505,1,1.089];t=np.where(X>.008856,np.cbrt(X),7.787*X+16/116);return np.c_[116*t[:,1]-16,500*(t[:,0]-t[:,1]),200*(t[:,1]-t[:,2])]
L=lab(fc);cen=v[f].mean(1);x,y,z=cen.T;ax=np.abs(x)
E=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1);fi=np.tile(np.arange(nf),3);o=np.lexsort((E[:,1],E[:,0]));E,fi=E[o],fi[o];s=(E[1:]==E[:-1]).all(1);a,b=fi[:-1][s],fi[1:][s];A=sp.coo_matrix((np.ones(len(a)*2),(np.r_[a,b],np.r_[b,a])),(nf,nf)).tocsr()
nc,lc=connected_components(A);u,k=np.unique(lc,return_counts=True);print('componenti',nc,np.sort(k)[::-1][:12])
NOMI=['pelle_testa','camicia','farsetto','giacca','cintura','braghe','stivali','polsini','avambraccio','bracciale','mano'];ix={n:i for i,n in enumerate(NOMI)}
# asse del braccio: spalla (.105,.80) -> polso (.243,.545) per |x|
S=np.array([.098,.805]);Wp=np.array([.232,.548]);dr=(Wp-S)/np.linalg.norm(Wp-S);t=(np.c_[ax,z]-S)@dr;dist=np.abs((np.c_[ax,z]-S)@np.array([dr[1],-dr[0]]));lung=np.linalg.norm(Wp-S);braccio=(dist<.055)&(ax>.098)&(t>.05)|(ax>.135)&(z<.75)&(z>.42)
P=dict(giacca=[(45,17,38),(38,14,25),(52,17,40),(33,12,20)],farsetto=[(38,-1,14),(30,0,12),(45,-1,15),(22,1,9)],cintura=[(30,11,14),(24,8,10),(36,12,17)],camicia=[(66,3,13),(55,4,14),(75,3,12)],pelle=[(58,17,22),(50,19,24),(65,16,22),(42,17,22)],braghe=[(24,5,7),(29,5,8),(18,4,5)],stivali=[(37,12,18),(30,10,14),(45,13,22)],bracciale=[(33,12,14),(25,9,10),(42,13,17)])
D={k:np.min([np.linalg.norm((L-np.array(q))*[.6,1.5,1.2],axis=1) for q in w_],0) for k,w_ in P.items()}
U=np.full((nf,len(NOMI)),60.)
def met(n,k,m,ex=0):U[m,ix[n]]=np.minimum(U[m,ix[n]],D[k][m]+ex)
tr=~braccio
met('pelle_testa','pelle',tr&(z>.825)&(ax<.07));U[(z>.875)&(ax<.07),ix['pelle_testa']]=0
met('camicia','camicia',tr&(z>.80)&(z<.865)&(ax<.06),3)
met('farsetto','farsetto',tr&(z>.536)&(z<.865)&((z<.612)|(ax<.088)&(y<.0)));met('giacca','giacca',tr&(z>.600)&(z<.875))
met('cintura','cintura',tr&(z>.572)&(z<.600)&(ax<.125),-14)
met('braghe','braghe',(z<.552)&(z>.243)&(ax<.125));met('stivali','stivali',(z<.256),-4);U[z<.245,ix['stivali']]=0;U[(z<.538)&(z>.256)&(ax<.13),ix['braghe']]-=8
met('giacca','giacca',braccio&(t<lung*.80));met('polsini','camicia',braccio&(t>lung*.52)&(t<lung*.84),0)
met('avambraccio','pelle',braccio&(x<0)&(t>lung*.6)&(t<lung*1.02));met('bracciale','bracciale',braccio&(x>0)&(t>lung*.62)&(t<lung*1.04),0)
met('mano','pelle',braccio&(t>lung*.95)&(z<.57));U[braccio&(t>lung*1.07),ix['mano']]=0
U=np.minimum(U,40.)
# levigatura: rilassamento sul grafo pesato dal colore
r,c_=A.nonzero();w=np.exp(-(np.linalg.norm(L[r]-L[c_],axis=1)/12)**2)+.05;W=sp.coo_matrix((w,(r,c_)),(nf,nf)).tocsr();W=sp.diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1e-9))@W
Q=np.exp(-U/6);Q/=Q.sum(1)[:,None];B=Q.copy()
for i in range(60):Q=(W@Q)*.85+B*.15
et=Q.argmax(1)
# toglie le isole piccole
for giro in range(3):
    m=et[r]==et[c_];nc,lc=connected_components(sp.coo_matrix((np.ones(m.sum()),(r[m],c_[m])),(nf,nf)));cnt=np.bincount(lc);pic=cnt[lc]<900
    Q2=np.where(pic[:,None],0,np.eye(len(NOMI))[et])
    for i in range(80):Q2=np.where(pic[:,None],W@Q2,Q2)
    et=np.where(pic&(Q2.max(1)>0),Q2.argmax(1),et)
print({n:int((et==i).sum()) for i,n in enumerate(NOMI)});np.save('/tmp/wren-corpo/et.npy',et)
pal=np.array([[230,180,150],[255,255,230],[70,140,60],[230,140,40],[200,30,30],[90,60,160],[120,80,40],[255,255,120],[255,120,160],[30,200,220],[255,60,255]],'u1');im=[]
for an in(0,180,90,-90):
    I,Z=ras(v,f,an,0,.5,.62,760,1300);k=(pal[et[I]]*.65+fc[I]*.35).astype('u1');k[I<0]=128;im.append(k)
Image.fromarray(np.concatenate(im,1)).save('/tmp/wren-corpo/v.png')
