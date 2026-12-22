"""Corpo: toglie i salti di tono orizzontali lasciati dal modello generato. Legge *_corpo_BC.png, scrive *_corpo_BC2.png."""
import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
from paes import *; from scipy.spatial import cKDTree
n=sys.argv[1]; d=carica(n); P,F,UV,T=d['P'],d['F'],d['UV'],~d['testa']
im=np.asarray(Image.open(f'{W}base/{n}_corpo_BC.png')).astype('f'); m=raster(UV[T],im.shape[0]); jj,ii,t,p=posiz(UV[T],P,F[T],m); H=1.76 if n=='donna' else 1.72 if n=='uomo' else 1.34
def gradino(z0,largo=.05,banda=.0025):
    z=p[:,2]; U=np.nonzero((z>z0+banda)&(z<z0+.010))[0]; G=np.nonzero((z<z0-banda)&(z>z0-.010))[0]; q=np.nonzero(abs(z-z0)<largo)[0]; cc=im[jj,ii]
    tu,tg=cKDTree(p[U][:,:2]),cKDTree(p[G][:,:2]); key=np.round(p[q][:,:2]/.008).astype(int); uk,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); c=uk*.008
    du,iu=tu.query(c,k=40); dg,ig=tg.query(c,k=40); D=np.median(cc[U][iu],1)-np.median(cc[G][ig],1); D[(du[:,0]>.012)|(dg[:,0]>.012)|(abs(D).max(1)>45)]=0
    dd,k=cKDTree(c).query(p[q][:,:2],k=6); w=1/(dd+.002); D=(D[k]*w[...,None]).sum(1)/w.sum(1)[:,None]; s=z[q]-z0; cc[q]-=D*(np.sign(s)*.5*(1-abs(s)/largo)**1.5)[:,None]
    b=np.nonzero(abs(z-z0)<banda)[0]; g=np.nonzero((abs(z-z0)>=banda)&(abs(z-z0)<.012))[0]; dd,k=cKDTree(p[g]).query(p[b],k=16); w=1/(dd+.001); cc[b]=(cc[g][k]*w[...,None]).sum(1)/w.sum(1)[:,None]; im[jj,ii]=cc; print(n,z0,'salto medio',abs(D).mean().round(1))
for z in dict(pim=[.698],uomo=[.88],donna=[])[n]: gradino(z)
Image.fromarray(im.clip(0,255).astype(np.uint8)).save(f'{W}base/{n}_corpo_BC2.png',compress_level=1)
