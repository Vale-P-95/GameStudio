import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/corpo.blend');o=bpy.data.objects['corpo'];bpy.context.view_layer.objects.active=o
import bmesh
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7);bm.to_mesh(o.data);bm.free()
print('saldati',len(o.data.vertices))
k=o.modifiers.new('d','DECIMATE');k.ratio=.15;k.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
m=o.data;print('dopo',len(m.vertices),len(m.polygons));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/dec.blend')
im=[i for i in bpy.data.images if i.name.startswith('Color')][0];px=np.empty(4096*4096*4,'f');im.pixels.foreach_get(px);px=px.reshape(4096,4096,4)[...,:3];np.save('/tmp/wren-corpo/col.npy',(px*255).astype('u1'))
n=len(m.vertices);v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);f=np.empty(len(m.polygons)*3,'i');m.polygons.foreach_get('vertices',f);u=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',u);np.savez('/tmp/wren-corpo/dec.npz',v=v.reshape(-1,3),f=f.reshape(-1,3),uv=u.reshape(-1,3,2))
