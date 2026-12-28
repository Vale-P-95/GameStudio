import bpy,numpy as np,bmesh
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/base.blend');bpy.data.objects.remove(bpy.data.objects['corpo']);o=bpy.data.objects['mano'];m=o.data;n=len(m.vertices)
v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);v=np.c_[v[:,1],-v[:,0],v[:,2]];lo,hi=v.min(0),v.max(0);v[:,2]-=lo[2];v/=hi[2]-lo[2];m.vertices.foreach_set('co',v.astype('f').ravel());m.update();print('misure',v.min(0),v.max(0));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/mano.blend')
bpy.context.view_layer.objects.active=o;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7);bm.to_mesh(m);bm.free()
k=o.modifiers.new('d','DECIMATE');k.ratio=.07;bpy.ops.object.modifier_apply(modifier='d');m=o.data;bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/mdec.blend')
im=[i for i in bpy.data.images if i.name.startswith('Color_9ec')][0];px=np.empty(4096*4096*4,'f');im.pixels.foreach_get(px);np.save('/tmp/wren-corpo/mcol.npy',(px.reshape(4096,4096,4)[...,:3]*255).astype('u1'))
n=len(m.vertices);v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);f=np.empty(len(m.polygons)*3,'i');m.polygons.foreach_get('vertices',f);u=np.empty(len(m.loops)*2,'f');m.uv_layers.active.data.foreach_get('uv',u);np.savez('/tmp/wren-corpo/mdec.npz',v=v.reshape(-1,3),f=f.reshape(-1,3),uv=u.reshape(-1,3,2))
