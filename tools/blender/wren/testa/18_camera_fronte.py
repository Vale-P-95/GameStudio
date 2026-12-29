import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');me=bpy.data.objects['wren_testa'].data
T=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]);m=np.load('mod.npy');X=[];ok=[]
for x,y in m:
    z=.62+.46-y;h=T.ray_cast(Vector((x,-3,z)),Vector((0,1,0)))[0];ok.append(h is not None);X.append(h[:] if h else (0,0,0))
X=np.array(X);ok=np.array(ok);np.save('X.npy',X)
C={}
for n in('fronte','alto','lato'):
    try:l=np.load(f'p_{n}.npy')
    except Exception:print(n,'no');continue
    s=ok.copy();s[468:]=False
    for _ in range(4):
        A=np.c_[X[s],np.ones(s.sum())];P,_,_,_=np.linalg.lstsq(A,l[s],rcond=None);r=np.linalg.norm(np.c_[X,np.ones(len(X))]@P-l,axis=1);s&=r<np.percentile(r[s],90)
    a,b=P[0:3,0],P[0:3,1];sc=(np.linalg.norm(a)+np.linalg.norm(b))/2;U,_,V=np.linalg.svd(np.c_[a/sc,b/sc].T,full_matrices=False);R=U@V;d=np.cross(R[0],R[1])
    c=l[s].mean(0)-sc*(X[s].mean(0)@R.T);print(n,'scala px/unita',sc.round(1),'errore px',np.linalg.norm(X[s]@R.T*sc+c-l[s],axis=1).mean().round(2),'destra',R[0].round(2),'giu',R[1].round(2),'sguardo',d.round(2));C[n]=(sc,R,c)
import pickle;pickle.dump(C,open('cam.pkl','wb'))
