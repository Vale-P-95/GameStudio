"""piccolo rasterizzatore ortografico: mappa facce/profondita' per vista"""
import numpy as np
def ras(v,f,ang,cx,cz,larg,W,H):
    q=np.radians(ang);r=np.array([np.cos(q),np.sin(q),0]);d=np.array([np.sin(q),-np.cos(q),0]);x=(v@r-cx)/larg*W+W/2;y=H/2-(v[:,2]-cz)/larg*W;z=v@d   # z grande = vicino
    p=np.stack([x,y],1);Z=np.full((H,W),-9.,'f');I=np.full((H,W),-1,'i');A=p[f];zz=z[f];lo=np.floor(A.min(1)).astype(int);hi=np.ceil(A.max(1)).astype(int)
    ok=(hi[:,0]>0)&(hi[:,1]>0)&(lo[:,0]<W)&(lo[:,1]<H)
    ar=(A[:,1,0]-A[:,0,0])*(A[:,2,1]-A[:,0,1])-(A[:,1,1]-A[:,0,1])*(A[:,2,0]-A[:,0,0]);ok&=np.abs(ar)>1e-9
    ids=np.where(ok)[0];s=(hi-lo)[ids].max(1)
    for sz in(2,3,4,6,9,14,24,60,200):
        g=ids[(s<=sz)&(s>{2:0,3:2,4:3,6:4,9:6,14:9,24:14,60:24,200:60}[sz])]
        if not len(g):continue
        a,b=np.meshgrid(np.arange(sz+1),np.arange(sz+1));a,b=a.ravel(),b.ravel()
        for c in np.array_split(g,max(1,len(g)*len(a)//4000000+1)):
            X=lo[c,0][:,None]+a;Y=lo[c,1][:,None]+b;P0,P1,P2=A[c,0],A[c,1],A[c,2];Ar=ar[c][:,None]
            px,py=X+.5,Y+.5
            l1=((px-P0[:,:1])*(P2[:,1:]-P0[:,1:])-(py-P0[:,1:])*(P2[:,:1]-P0[:,:1]))/Ar;l2=((P1[:,:1]-P0[:,:1])*(py-P0[:,1:])-(P1[:,1:]-P0[:,1:])*(px-P0[:,:1]))/Ar;l0=1-l1-l2
            e=-.02;m=(l0>=e)&(l1>=e)&(l2>=e)&(X>=0)&(Y>=0)&(X<W)&(Y<H)
            D=(l0*zz[c,0][:,None]+l1*zz[c,1][:,None]+l2*zz[c,2][:,None])[m];xx,yy=X[m],Y[m];fi=np.broadcast_to(c[:,None],m.shape)[m]
            o=np.argsort(D,kind='stable');xx,yy,D,fi=xx[o],yy[o],D[o],fi[o];k=D>Z[yy,xx];xx,yy,D,fi=xx[k],yy[k],D[k],fi[k];Z[yy,xx]=D;I[yy,xx]=fi
    return I,Z
