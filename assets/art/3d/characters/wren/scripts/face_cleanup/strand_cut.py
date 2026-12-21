import bpy, bmesh, os, numpy as np
from mathutils import Vector
G=os.environ['GLB']; OUT=os.environ.get('OUT'); BCN=os.environ['BCNAME']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=G)
o=bpy.data.objects['WrenOutfit']; rig=bpy.data.objects['Rig']; mw=o.matrix_world
me=o.data
img=next(i for i in bpy.data.images if i.name.startswith(BCN)); W,H=img.size
px=np.array(img.pixels[:],dtype=np.float32).reshape(H,W,4)
eyemat={i for i,m in enumerate(me.materials) if m and 'Occhi' in m.name}
uvl=me.uv_layers.active.data
# eye surface: min world y of eye-material faces near the right eye
eyes=[mw@p.center for p in me.polygons if p.material_index in eyemat]
er=[c for c in eyes if c.x<0]; el=[c for c in eyes if c.x>0]
def box(cs): a=np.array([[c.x,c.y,c.z] for c in cs]); return a.min(0),a.max(0)
rmn,rmx=box(er); lmn,lmx=box(el)
print('EYE R',rmn,rmx,'L',lmn,lmx)
from mathutils.bvhtree import BVHTree
import bmesh as _bm
_b=_bm.new(); _b.from_mesh(me); _b.transform(mw); bvh=BVHTree.FromBMesh(_b)
sel=[]
for p in me.polygons:
    if p.material_index in eyemat: continue
    c=mw@p.center
    for mn,mx in [(rmn,rmx),(lmn,lmx)]:
        outer=(c.x<mn[0]-0.002) if mx[0]<0 else (c.x>mx[0]+0.002)
        if outer and mn[0]-0.02<c.x<mx[0]+0.02 and mn[2]-0.006<c.z<mx[2]+0.02 and c.y<mn[1]-0.001:
            u=np.mean([uvl[l].uv[0] for l in p.loop_indices]); v=np.mean([uvl[l].uv[1] for l in p.loop_indices])
            col=px[min(H-1,int(v*H)),min(W-1,int(u*W)),:3]
            if col.mean()<0.25:
                n=(mw.to_3x3()@p.normal).normalized()
                st=c+Vector((0,0.0005,0))
                hit=bvh.ray_cast(st,Vector((0,1,0)),0.05)
                d=hit[3] if hit[0] is not None else 1.0
                if d>float(os.environ.get('GAP','0.004')): sel.append(p.index)
print('SEL',len(sel))
if OUT:
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    # grow selection to connected hair faces in front of the face plane (same strand tip)
    fs=set(sel)
    for _ in range(3):
        add=set()
        for i in fs:
            for e in bm.faces[i].edges:
                for f2 in e.link_faces:
                    c=mw@f2.calc_center_median()
                    if f2.index not in fs and f2.material_index not in eyemat and (c.x<rmn[0]-0.002 or c.x>lmx[0]+0.002) and c.y<min(rmn[1],lmn[1])-0.001 and c.z<max(rmx[2],lmx[2])+0.02 and c.z>min(rmn[2],lmn[2])-0.01:
                        add.add(f2.index)
        fs|=add
    print('GROWN',len(fs))
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in fs],context='FACES')
    bm.to_mesh(me); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT,use_selection=True,export_format='GLB',export_skins=True,export_animations=False,export_apply=False,export_image_format='AUTO')
