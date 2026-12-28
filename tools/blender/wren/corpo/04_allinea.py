"""porta le quattro tavole sul modello: render ortografico della texture Tripo, flusso ottico, tavola deformata"""
import sys;sys.path.insert(0,'/tmp/wren-corpo')
import numpy as np,cv2;from ras import ras
k=int(sys.argv[1]);nome,ang,y0,y1,x0,x1=[('1-fronte',0,118,3722,66,2078),('2-retro',180,120,3720,66,2088),('3-sinistra',90,120,3724,686,1348),('4-destra',-90,120,3722,732,1370)][k]
d=np.load('dec.npz');v,f,uv=d['v'].astype('f8'),d['f'],d['uv'];C=cv2.imread('/tmp/wren-corpo/col.png')
W,H=2160,3840;S=y1-y0;q=np.radians(ang);r=np.array([np.cos(q),np.sin(q),0]);e=v@r;cx=(e.min()+e.max())/2-((x0+x1)/2-W/2)/S;cz=(y1-H/2)/S;larg=W/S
I,Z=ras(v,f,ang,cx,cz,larg,W,H)
yy,xx=np.where(I>=0);t=f[I[yy,xx]];P=np.stack([(v@r-cx)/larg*W+W/2,H/2-(v[:,2]-cz)/larg*W],1);A,B,Cc=P[t[:,0]],P[t[:,1]],P[t[:,2]];px,py=xx+.5,yy+.5
ar=(B[:,0]-A[:,0])*(Cc[:,1]-A[:,1])-(B[:,1]-A[:,1])*(Cc[:,0]-A[:,0]);l1=((px-A[:,0])*(Cc[:,1]-A[:,1])-(py-A[:,1])*(Cc[:,0]-A[:,0]))/ar;l2=((B[:,0]-A[:,0])*(py-A[:,1])-(B[:,1]-A[:,1])*(px-A[:,0]))/ar;l=np.stack([1-l1-l2,l1,l2],1).clip(0,1);l/=l.sum(1)[:,None]
u=np.einsum('ij,ijk->ik',l,uv[I[yy,xx]]);mx=np.zeros((H,W),'f');my=mx.copy();mx[yy,xx]=u[:,0]*4096-.5;my[yy,xx]=(1-u[:,1])*4096-.5
R=cv2.remap(C,mx,my,1);T=cv2.imread(f'/mnt/project-files/wren/corpo/{nome}.png');bg=np.median(T[:40].reshape(-1,3),0);R[I<0]=bg
g=lambda a:cv2.createCLAHE(3,(24,14)).apply(cv2.cvtColor(a,6))
# grossolano a meta' risoluzione, poi fine
D=cv2.DISOpticalFlow_create(2);D.setFinestScale(1);D.setPatchSize(12);D.setPatchStride(5);D.setVariationalRefinementAlpha(40.)
F=D.calc(cv2.resize(g(R),None,fx=.5,fy=.5,interpolation=3),cv2.resize(g(T),None,fx=.5,fy=.5,interpolation=3),None);F=cv2.resize(cv2.GaussianBlur(F,(0,0),5),(W,H))*2
X,Y=np.meshgrid(np.arange(W,dtype='f'),np.arange(H,dtype='f'));Tw=cv2.remap(T,X+F[...,0],Y+F[...,1],3,borderMode=1)
m=I>=0;print(nome,'flusso px mediana/95',np.percentile(np.linalg.norm(F[m],axis=1),[50,95]).round(1),'errore prima',np.abs(T.astype(int)-R)[m].mean().round(1),'dopo',np.abs(Tw.astype(int)-R)[m].mean().round(1))
cv2.imwrite(f'T{k}.png',Tw,[16,1]);cv2.imwrite(f'R{k}.png',R,[16,1]);np.savez(f'V{k}.npz',I=I,Z=Z.astype('f4'),par=np.array([ang,cx,cz,larg]))
