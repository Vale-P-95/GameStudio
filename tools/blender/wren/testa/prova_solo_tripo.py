"""Stessa testa di gioco, ma sulla forma di Tripo: inverte l'avvicinamento Tripo->Meshy."""
import bpy,numpy as np,pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
z=np.load('/tmp/wren-testa/tripo.npz');vT,t=z['v'].astype(float),z['t'];W=np.load('/tmp/wren-testa/tripo_v.npy').astype(float);B=BVHTree.FromPolygons(W.tolist(),t.tolist());D=vT-W
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/testa.blend');o=bpy.data.objects['wren_testa'];me=o.data;n=len(me.vertices)
V=np.empty(n*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3).astype(float);N=np.array([v.normal[:] for v in me.vertices])
def bar(p,f):
    a,b,c=W[t[f]];v0,v1,v2=b-a,c-a,p-a;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;q=d00*d11-d01*d01
    if abs(q)<1e-18:return np.array([1,0,0.])
    v=(d11*d20-d01*d21)/q;w=(d00*d21-d01*d20)/q;return np.array([1-v-w,v,w])
d=np.zeros((n,3));w=np.zeros(n)
for i in range(n):
    c,nn,f,q=B.find_nearest(Vector(V[i]))
    d[i]=np.clip(bar(np.array(c),f),0,1)@D[t[f]];w[i]=float(q<.006 and nn.dot(Vector(N[i]))>.3)
print('vertici diretti %',round(w.mean()*100,1))
E_=np.array([e.vertices[:] for e in me.edges]);g=np.bincount(E_.ravel(),minlength=n)[:,None]
def media(x):
    s=np.zeros_like(x);np.add.at(s,E_[:,0],x[E_[:,1]]);np.add.at(s,E_[:,1],x[E_[:,0]]);return s/g
k=np.where(w>0,.5,0.)[:,None];x=d*w[:,None]
for _ in range(400):x=np.where(w[:,None]>0,x,media(x))
base=x.copy()
for _ in range(6):x=.5*x+.5*media(x)
P=V+x
print('spostamento mm 50/90/99',np.round(np.percentile(np.linalg.norm(x,axis=1)*359,[50,90,99]),2))
# distanza residua dalla forma vera di Tripo, poi appoggio
BT=BVHTree.FromPolygons(vT.tolist(),t.tolist());r=np.zeros((n,3))
for i in np.where(w>0)[0]:
    c,nn,_,q=BT.find_nearest(Vector(P[i]))
    if q<.004 and nn.dot(Vector(N[i]))>.2:r[i]=np.array(c)-P[i]
r=.6*r+.4*media(r);P+=r;print('appoggio mm',np.round(np.percentile(np.linalg.norm(r,axis=1)*359,[50,95]),2))
from scipy.spatial import cKDTree
K=cKDTree(V);oc=pickle.load(open('/tmp/wren-testa/occhi.pkl','rb'))
def porta(X):
    q,j=K.query(X,k=6);a=1/(q+1e-5);a/=a.sum(1)[:,None];return X+((P-V)[j]*a[...,None]).sum(1)
for k_,(c,R) in oc.items():
    c=np.array(c);s='sx' if k_=='l' else 'dx';sel=np.abs(np.linalg.norm(V-c,axis=1)-R)<.004;sel&=V[:,1]<c[1]
    a,b=V[sel]-V[sel].mean(0),P[sel]-P[sel].mean(0);sc=(np.linalg.norm(b)/np.linalg.norm(a));sh=P[sel].mean(0)+sc*(c-V[sel].mean(0))-c
    print('occhio',s,sel.sum(),'scala',round(sc,3),'sposta mm',np.round(sh*359,2),'residuo mm',np.round(np.abs(np.linalg.norm(P[sel]-(c+sh),axis=1)-R*sc).max()*359,2))
    q=P-(c+sh);l=np.linalg.norm(q,axis=1);den=(l<R*sc)&(l>R*sc*.7)&(V[:,1]<c[1]);print('palpebra dentro l occhio',den.sum());P[den]=(c+sh)+q[den]/l[den][:,None]*R*sc*1.002
    ob=bpy.data.objects['wren_occhio_'+s];M=ob.matrix_world.copy()
    from mathutils import Matrix
    ob.matrix_world=Matrix.Translation(Vector(c+sh))@Matrix.Scale(sc,4)@Matrix.Translation(Vector(-c))@M
me.vertices.foreach_set('co',P.astype('f').ravel());me.update()
print([x.name for x in bpy.data.objects])
for ob in bpy.data.objects:
    if ob.type=='MESH' and ob.name!='wren_testa' and 'occhio' not in ob.name and 'cornea' not in ob.name:
        X=np.array([(ob.matrix_world@v.co)[:] for v in ob.data.vertices]);Y=porta(X);I=ob.matrix_world.inverted()
        for v,y in zip(ob.data.vertices,Y):v.co=I@Vector(y)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/testa_t.blend')
