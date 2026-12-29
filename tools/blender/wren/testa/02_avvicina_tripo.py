"""Porta Tripo sulla forma di Meshy: punti del volto dalle viste, poi avvicinamento elastico."""
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
D={}
for m in('meshy','tripo'):
    z=np.load(f'/tmp/wren-testa/{m}.npz');D[m]=(z['v'].astype(float),z['t'],BVHTree.FromPolygons(z['v'].tolist(),z['t'].tolist()))
AZ={'v0':0,'vp':35,'vm':-35}
def raggi(m,v):
    l=np.load(f'/tmp/wren-testa/{m}_colore_{v}.npy');a=math.radians(AZ[v]);d=np.array([math.sin(a),-math.cos(a),0]);r=np.array([math.cos(a),math.sin(a),0]);out=np.full((len(l),3),np.nan);w=np.zeros(len(l))
    for i,(x,y,_) in enumerate(l):
        o=d*3+r*((x/1600-.5)*.8)+np.array([0,0,.62-(y/1600-.5)*.8]);p,n,_,_=D[m][2].ray_cast(Vector(o),Vector(-d))
        if p is not None: out[i]=p;w[i]=max(n.dot(Vector(d)),0)
    return out,w
S,E=[],[]
P={m:{v:raggi(m,v) for v in AZ} for m in D}
for i in range(478):
    # vista che lo guarda meglio in tutti e due i modelli
    v=max(AZ,key=lambda v:min(P['meshy'][v][1][i],P['tripo'][v][1][i]))
    q=min(P['meshy'][v][1][i],P['tripo'][v][1][i])
    if q>.45: S.append(P['tripo'][v][0][i]);E.append(P['meshy'][v][0][i])
S,E=np.array(S),np.array(E)
print('punti',len(S),'scarto prima mm',np.round(np.percentile(np.linalg.norm(S-E,axis=1)*235/.655,[50,90,100]),2))
# giacitura comune: similitudine sui punti
def simil(A,B):
    a,b=A.mean(0),B.mean(0);U,s,V=np.linalg.svd((A-a).T@(B-b));d=np.sign(np.linalg.det(V.T@U.T));R=V.T@np.diag([1,1,d])@U.T;k=(s*[1,1,d]).sum()/((A-a)**2).sum();return k,R,b-k*R@a
vT,tT,_=D['tripo'];vM,tM,bM=D['meshy']
res=E-S
# scarta i punti fuori dal coro
f=RBFInterpolator(S,res,neighbors=40,smoothing=1e-3,kernel='thin_plate_spline')(S);e=np.linalg.norm(f-res,axis=1);ok=e<np.percentile(e,95);S,E=S[ok],E[ok]
print('dopo pulizia',len(S))
# ancore fuori dal volto: punto piu' vicino con normale simile, ripetuto
rng=np.random.default_rng(1)
def norm(v,t):
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N=np.zeros_like(v)
    for k in range(3):np.add.at(N,t[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
nM,nT=norm(vM,tM),norm(vT,tT);kM=cKDTree(vM)
idx=rng.choice(len(vT),60000,replace=False)
# diradate a 9 mm
g=np.round(vT[idx]/.025).astype(int);_,u=np.unique(g,axis=0,return_index=True);idx=idx[u];idx=idx[vT[idx,2]>.28]
dv=cKDTree(S).query(vT[idx])[0];fuori=idx[dv>.035]
cur=vT[fuori].copy()
C=np.r_[S,vT[fuori]]
tgt=None
for giro in range(5):
    # normali medie
    dist,j=kM.query(cur,k=12);cos=np.einsum('ijk,ik->ij',nM[j],nT[fuori]);dist=np.where(cos>.6,dist,9);b=dist.argmin(1);bd=dist.min(1);t=vM[j[np.arange(len(j)),b]];buoni=bd<.06
    A=np.r_[S,vT[fuori][buoni]];B=np.r_[E,t[buoni]]
    F=RBFInterpolator(A,B-A,neighbors=60,smoothing=np.r_[np.full(len(S),1e-7),np.full(buoni.sum(),[3e-3,1e-3,3e-4,1e-4,5e-5][giro])],kernel='thin_plate_spline')
    cur=vT[fuori]+F(vT[fuori]);print(giro,len(fuori),int(buoni.sum()),'scarto mm',np.round(np.percentile(bd[buoni],[50,90])*235/.655,2))
nuovo=np.empty_like(vT)
for i in range(0,len(vT),100000):nuovo[i:i+100000]=vT[i:i+100000]+F(vT[i:i+100000])
d=cKDTree(vM).query(nuovo[::20])[0]*235/.655;print('distanza finale da Meshy mm',np.round(np.percentile(d,[50,90,99]),2))
np.save('/tmp/wren-testa/tripo_v.npy',nuovo.astype('f'))
