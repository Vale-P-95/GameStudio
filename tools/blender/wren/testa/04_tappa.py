"""Chiude i piccoli tunnel del vortice sulla nuca con un tappo che segue la calotta."""
import bpy,bmesh,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/scolpito.blend');o=bpy.data.objects['wren_scolpito'];me=o.data
def eul():return len(me.vertices)-len(me.edges)+len(me.polygons)
n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);N=np.empty(n*3,'f');me.vertex_normals.foreach_get('vector',N);N=N.reshape(-1,3)
c=np.array([0,.06,.70]);d=v-c;r=np.linalg.norm(d,axis=1);d/=r[:,None];cosr=(N*d).sum(1)
from scipy.spatial import cKDTree
print('caratteristica',eul())
u=np.array([0,.35,1.]);u/=np.linalg.norm(u);a=np.array([1.,0,0]);b=np.cross(u,a);g=np.radians(62);ce=c
buoni=(cosr>.93)&(v[:,2]>.55)&(abs(v[:,1]-.06)+0*v[:,2]<9);K=cKDTree(d[buoni]);rb=r[buoni]
def raggio(D):
    D=D/np.linalg.norm(D,axis=1,keepdims=True);out=np.empty(len(D))
    for i,j in enumerate(K.query_ball_point(D,.16)):
        dd=np.linalg.norm(d[buoni][j]-D[i],axis=1);w=np.exp(-(dd/.06)**2)
        X=np.c_[np.ones(len(j)),(d[buoni][j]-D[i])@a,(d[buoni][j]-D[i])@b];W=w[:,None]*X
        y=rb[j]
        for _ in range(2):
            k=np.linalg.lstsq(X.T@W+1e-9*np.eye(3),W.T@y,rcond=None)[0];e=y-X@k;W=(w*np.where(e<-.004,.15,1))[:,None]*X
        out[i]=k[0]
    return out
V=[u];F=[];M=96;A=40
for i in range(1,A+1):
    for j in range(M):
        t=g*i/A;f=2*np.pi*j/M;V.append(u*np.cos(t)+np.sin(t)*(a*np.cos(f)+b*np.sin(f)))
V=np.array(V);t=np.arccos(np.clip(V@u,-1,1))/g;rr=raggio(V)+.0005-.010*np.clip((t-.88)/.12,0,1)**2
top=c+V*rr[:,None];sotto=c+V*(rr-.06)[:,None];k=len(V);P=np.r_[top,sotto]
for j in range(M):
    F.append((0,1+j,1+(j+1)%M));F.append((k,k+1+(j+1)%M,k+1+j))
    for i in range(A-1):
        p,q2=1+i*M+j,1+i*M+(j+1)%M;F.append((p,p+M,q2+M,q2));F.append((k+p,k+q2,k+q2+M,k+p+M))
    p,q2=1+(A-1)*M+j,1+(A-1)*M+(j+1)%M;F.append((p,k+p,k+q2,q2))
m=bpy.data.meshes.new('t');m.from_pydata(P.tolist(),[],F);bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);t=bpy.data.objects.new('t',m);bpy.context.collection.objects.link(t)
bpy.context.view_layer.objects.active=o;x=o.modifiers.new('u','BOOLEAN');x.operation='UNION';x.object=t;x.solver='EXACT';bpy.ops.object.modifier_apply(modifier='u');bpy.data.objects.remove(t);me=o.data
bm=bmesh.new();bm.from_mesh(me)
seen=set();iso=[]
for vv in bm.verts:
    if vv in seen:continue
    st=[vv];seen.add(vv);cc=[]
    while st:
        w=st.pop();cc.append(w)
        for e in w.link_edges:
            y=e.other_vert(w)
            if y not in seen:seen.add(y);st.append(y)
    iso.append(cc)
iso.sort(key=len);print('isole',[len(i) for i in iso][-5:]);bmesh.ops.delete(bm,geom=[x for i in iso[:-1] for x in i],context='VERTS')
zona=[]
for q in bm.verts:
    w=np.array(q.co)-c;w/=np.linalg.norm(w);ang=np.arccos(np.clip(w@u,-1,1))
    if ang<g*1.12 and q.co.z>.72:zona.append(q)
for _ in range(30):bmesh.ops.smooth_vert(bm,verts=zona,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bmesh.ops.triangulate(bm,faces=bm.faces);print('non manifold',sum(not e.is_manifold for e in bm.edges));bm.to_mesh(me);bm.free()
print('caratteristica',eul());me.shade_smooth();bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/scolpito2.blend')
