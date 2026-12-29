import sys;sys.path.insert(0,'/tmp/wren-corpo')
import numpy as np,cv2;from ras import ras;from scipy import ndimage as nd
R=2048;d=np.load('mlow.npz');v,f,u,n=d['v'].astype('f8'),d['f'],d['u'],d['n'];nf=len(f);uu=u.reshape(-1,2);I,_=ras(np.c_[uu[:,0],np.zeros(len(uu)),uu[:,1]],np.arange(nf*3).reshape(-1,3),0,.5,.5,1.,R,R)
yy,xx=np.where(I>=0);t=I[yy,xx];q=u[t]*R;q[...,1]=R-q[...,1];A,B,C=q[:,0],q[:,1],q[:,2];px,py=xx+.5,yy+.5;ar=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(B[:,1]-A[:,1])*(C[:,0]-A[:,0]);l1=((px-A[:,0])*(C[:,1]-A[:,1])-(py-A[:,1])*(C[:,0]-A[:,0]))/ar;l2=((B[:,0]-A[:,0])*(py-A[:,1])-(B[:,1]-A[:,1])*(px-A[:,0]))/ar;l=np.stack([1-l1-l2,l1,l2],1).clip(0,1);l/=l.sum(1)[:,None]
pos=np.einsum('ij,ijk->ik',l,v[f][t]);nor=np.einsum('ij,ijk->ik',l,n[t]);nor/=np.linalg.norm(nor,axis=1)[:,None]
b=np.load('mb_colore.npy');tri=b[yy,xx,:3].astype('f4');bad=b[yy,xx,3]<128;col=np.zeros_like(tri);W=np.zeros(len(t));wm=W.copy()
for k in(0,1):
    D=np.load(f'mV{k}.npz');ang,cx,cz,la=D['par'];Z,II=D['Z'],D['I'];H_,W_=Z.shape;T=cv2.imread(f'mT{k}.png')[...,::-1];a=np.radians(ang);r=np.array([np.cos(a),np.sin(a),0]);di=np.array([np.sin(a),-np.cos(a),0]);X=(pos@r-cx)/la*W_+W_/2-.5;Y=H_/2-(pos[:,2]-cz)/la*W_-.5;xi,yi=np.clip(np.round(X).astype(int),0,W_-1),np.clip(np.round(Y).astype(int),0,H_-1)
    fo=nd.distance_transform_edt(II>=0)[yi,xi];w=np.clip((nor@di-.35)/.5,0,1)**2*(np.abs(Z[yi,xi]-pos@di)<.012)*np.clip((fo-26)/40,0,1)
    c=np.concatenate([cv2.remap(T,X[i:i+30000].astype('f4').reshape(-1,1),Y[i:i+30000].astype('f4').reshape(-1,1),3).reshape(-1,3) for i in range(0,len(X),30000)]);col+=c*(w**2)[:,None];W+=w**2;wm=np.maximum(wm,w)
col/=np.maximum(W,1e-6)[:,None];g=lambda M,s:cv2.GaussianBlur(M,(0,0),s)
M=np.zeros((R,R),'f4');M[yy,xx]=np.clip(wm/.15,0,1);P=np.zeros((R,R,3),'f4');P[yy,xx]=np.where(wm[:,None]>0,col,tri);Tt=np.zeros((R,R,3),'f4');pel=np.array([205,140,102],'f4');tri[bad]=np.median(tri[~bad&(pos[:,2]<.15)],0);Tt[yy,xx]=tri
ii=nd.distance_transform_edt(I<0,return_distances=False,return_indices=True);P,Tt,M=[z[ii[0],ii[1]] for z in(P,Tt,M)]
M=np.minimum(M,g(M,4))[...,None];O=Tt+M*((P-g(P,14)))-M*(Tt-g(Tt,14))   # bassa frequenza di Tripo, dettaglio della tavola

# prolunga dell'avambraccio: pelle riflessa da quella appena sopra il taglio
from scipy.spatial import cKDTree
zt=.075;bu=pos[:,2]<zt;su=np.where((pos[:,2]>=zt)&(pos[:,2]<.40))[0];su=su[::3];pr=pos[bu].copy();pr[:,2]=2*zt-pr[:,2];j=cKDTree(pos[su]).query(pr,workers=4)[1];O[yy[bu],xx[bu]]=O[yy[su[j]],xx[su[j]]]
ff=np.abs(pos[:,2]-zt)<.012;O=O[ii[0],ii[1]];np.save('mO.npy',O.astype('f4'));np.savez('mpos.npz',yy=yy,xx=xx,pos=pos,nor=nor);h=O.mean(2);h=np.clip(g(h,.8)-g(h,5),-12,12)
N=np.load('mb_normale.npy')[...,:3].astype('f4')/65535*2-1;vu=(np.load('mb_normale.npy')[...,3]<30000)|(np.abs(N).sum(2)<.1);N[vu]=(0,0,1);N[yy[bu],xx[bu]]=(0,0,1);basso=nd.binary_dilation(N[...,2]<.35,iterations=3);print('normali storte',(N[...,2]<.35)[yy,xx].mean());N[basso]=(0,0,1);N[...,0]-=cv2.Sobel(h,5,1,0)/8*.05;N[...,1]+=cv2.Sobel(h,5,0,1)/8*.05;N/=np.linalg.norm(N,axis=2)[...,None];N=N[ii[0],ii[1]];cv2.imwrite('M_normale.png',((N*.5+.5)*255).clip(0,255).astype('u1')[...,::-1])
# tono: pelle del collo e delle guance della testa nuova
F=cv2.imread('/tmp/wren-testa/T_colore_q.png')[...,::-1];s=cv2.resize(F,(1024,1024),interpolation=3).reshape(-1,3).astype(float);m=(s[:,0]>130)&(s[:,0]<225)&(s[:,0]-s[:,2]>45);print('testa',np.median(s[m],0),'mano',np.median(O[yy,xx],0))
