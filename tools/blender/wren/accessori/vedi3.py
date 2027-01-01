"""occhiata veloce a griglie, senza Godot: z-buffer con luce semplice"""
import numpy as np,cv2;from numba import njit
@njit(cache=True)
def ras(p,n,t,c,W,H,im,z):
    for q in range(len(t)):
        a,b,d=p[t[q,0]],p[t[q,1]],p[t[q,2]];D=(b[0]-a[0])*(d[1]-a[1])-(d[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9:continue
        for y in range(max(0,int(min(a[1],b[1],d[1]))),min(H-1,int(max(a[1],b[1],d[1])))+1):
            for x in range(max(0,int(min(a[0],b[0],d[0]))),min(W-1,int(max(a[0],b[0],d[0])))+1):
                u=((x-a[0])*(d[1]-a[1])-(d[0]-a[0])*(y-a[1]))/D;v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/D;w=1-u-v
                if u<-1e-4 or v<-1e-4 or w<-1e-4:continue
                zz=w*a[2]+u*b[2]+v*d[2]
                if zz>z[y,x]:z[y,x]=zz;im[y,x]=(w*n[t[q,0]]+u*n[t[q,1]]+v*n[t[q,2]])*c[t[q,0]]
def vista(x,n,t,az,el,cen,largo,W=420,H=560,col=None):
    a,e=np.radians(az),np.radians(el);r=np.array([np.cos(a),np.sin(a),0]);f=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);up=np.cross(f,r);k=W/largo;q=x-np.array(cen);p=np.c_[W/2+q@r*k,H/2-q@up*k,q@f*k];l1=u(f*.5+up*.7-r*.6);l2=u(f*.6+r*.8)
    s=np.maximum(n@l1,0)*.75+np.maximum(n@l2,0)*.25+.18;im=np.full((H,W),.35);z=np.full((H,W),-1e9);ras(p,s,t.astype(np.int64),np.ones(len(x)) if col is None else col,W,H,im,z);return (np.clip(im,0,1)**.8*255).astype('u1')
u=lambda a:a/np.linalg.norm(a)
def griglia(P,verso=None):
    from pezze import normali
    h,w=P.shape[:2];N=normali(P);c=P.mean(1,keepdims=True);N*=np.sign((N*(P-c)).sum());k=np.arange(h*w).reshape(h,w);A,B,D,E=k[:-1,:-1].ravel(),k[:-1,1:].ravel(),k[1:,1:].ravel(),k[1:,:-1].ravel();return P.reshape(-1,3),N.reshape(-1,3),np.r_[np.c_[A,B,D],np.c_[A,D,E]]
