import bpy,numpy as np,math
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/mdec.blend');o=bpy.data.objects['mano'];bpy.context.view_layer.objects.active=o;o.select_set(True)
k=o.modifiers.new('d','DECIMATE');k.ratio=12000/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier='d')
import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(v.co.z<.035 for v in f.verts)],context='FACES')
# allunga l'avambraccio, resta dentro il polsino
tb=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>.1]
if tb:print('buchi chiusi',len(tb));bmesh.ops.holes_fill(bm,edges=tb,sides=0)
be=[e for e in bm.edges if e.is_boundary]
for _ in range(6):
    r=bmesh.ops.extrude_edge_only(bm,edges=be);vs=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)];be=[g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge) and all(x in vs for x in g.verts)]
    for x in vs:x.co.z-=.035
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
m=o.data;m.materials.clear()
# cucitura dorso/palmo lungo i lati: due isole
m.update();sg=np.array([1 if p.normal.y<=0 else -1 for p in m.polygons]);
adj={}
for p in m.polygons:
    for e in p.edge_keys:adj.setdefault(e,[]).append(p.index)
nb=[[] for _ in m.polygons]
for e,l in adj.items():
    if len(l)==2:nb[l[0]].append(l[1]);nb[l[1]].append(l[0])
for _ in range(25):
    s2=np.array([sg[i]+sum(sg[j] for j in nb[i]) for i in range(len(sg))]);sg=np.where(s2>0,1,-1)
for lab in(1,-1):  # isole piccole riassorbite
    vis=np.zeros(len(sg),bool)
    comp=[]
    for i in np.where(sg==lab)[0]:
        if vis[i]:continue
        q=[i];vis[i]=1;c=[]
        while q:
            a=q.pop();c.append(a)
            for b in nb[a]:
                if sg[b]==lab and not vis[b]:vis[b]=1;q.append(b)
        comp.append(c)
    comp.sort(key=len)
    for c in comp[:-1]:sg[c]=-lab
for e in m.edges:
    l=adj[tuple(sorted(e.vertices))];e.use_seam=bool(len(l)==2 and sg[l[0]]!=sg[l[1]])
print('facce dorso/palmo',(sg==1).sum(),(sg==-1).sum(),len(m.polygons))
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=150,margin=.004);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',scale=True,margin_method='FRACTION',margin=.003,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT');m.uv_layers.active.name='UV'
m.shade_smooth();n=len(m.vertices);v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);f=np.empty(len(m.polygons)*3,'i');m.polygons.foreach_get('vertices',f);u=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',u);nn=np.empty(len(m.loops)*3,'f');m.corner_normals.foreach_get('vector',nn);u=u.reshape(-1,3,2);a,b=u[:,1]-u[:,0],u[:,2]-u[:,0];print('uv',np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2)
np.savez('/tmp/wren-corpo/mlow.npz',v=v.reshape(-1,3),f=f.reshape(-1,3),u=u,n=nn.reshape(-1,3,3));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/muv.blend')
