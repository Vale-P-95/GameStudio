import bpy,sys,numpy as np
nm=sys.argv[-1]; d=np.load(nm+'.npz'); v,f,u=d['v'],d['f'],d['u']; q,inv=np.unique(np.round(v,6),axis=0,return_inverse=True); F=inv.ravel()[f]
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('Corpo'); me.from_pydata(q.tolist(),[],F.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv',u.reshape(-1))
me.materials.append(bpy.data.materials.new('Corpo')); o=bpy.data.objects.new('Corpo',me); bpy.context.scene.collection.objects.link(o)
for p in me.polygons: p.use_smooth=True
print('valid',me.validate(),len(me.vertices)); bpy.ops.wm.save_as_mainfile(filepath=nm+'_dita.blend',compress=True)
