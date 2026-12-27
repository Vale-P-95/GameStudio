"""Pesi della falda sotto la cintura: dietro segue meno la coscia (la stoffa resta appesa al bacino) e il passaggio tra le ossa e' sfumato, cosi' non si stira.
Uso: blender -b -P falda.py -- X_finale.blend (riscrive il .blend)."""
import bpy,sys,numpy as np
from mathutils.kdtree import KDTree
src=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=src); o=[q for q in bpy.data.objects if q.type=='MESH'][0]; me=o.data
ALTO=.962; RETRO=float(sys.argv[-2]) if sys.argv[-2][0]=='.' else .45          # sotto la cintura; dietro la falda e' larga e segue meno la coscia
OS=['DEF-hips','DEF-thigh.L','DEF-thigh.R','DEF-spine.001','DEF-spine.002']; nomi={q.index:q.name for q in o.vertex_groups}
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pesi(i):
    w=np.zeros(5)
    for a in me.vertices[i].groups:
        k=nomi[a.group]
        if k in OS: w[OS.index(k)]=a.weight
    return w
vs=[i for i in sorted({v for p in me.polygons if p.material_index==0 for v in p.vertices}) if me.vertices[i].co.z<ALTO and abs(me.vertices[i].co.x)<.215]
P=np.array([me.vertices[i].co for i in vs]); W=np.array([pesi(i) for i in vs]); T=W.copy()
r=1-(1-RETRO)*ss(P[:,1],.0,.08); tol=T[:,1:3]*(1-r)[:,None]; T[:,1:3]-=tol; T[:,0]+=tol.sum(1)
k=ss(ALTO-P[:,2],0,.04)[:,None]; N=W*(1-k)+T*k
# sfumatura nello spazio
kd=KDTree(len(vs)); [kd.insert(c,j) for j,c in enumerate(P)]; kd.balance(); vic=[[a[1] for a in kd.find_range(c,.015)] for c in P]
for _ in range(8): N=N*(1-k)+np.array([N[v].mean(0) for v in vic])*k
for j,i in enumerate(vs):
    w=N[j].copy(); w[np.argsort(w)[:-4]]=0; w[w<.004]=0; w/=w.sum()
    for a in list(me.vertices[i].groups): o.vertex_groups[a.group].remove([i])
    for n,a in zip(OS,w):
        if a: o.vertex_groups[n].add([i],float(a),'REPLACE')
print('falda',len(vs)); bpy.ops.wm.save_as_mainfile(filepath=src,compress=True)
