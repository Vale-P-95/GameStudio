import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
o=[o for o in bpy.data.objects if o.type=='MESH'][0]; me=o.data; M=np.array(o.matrix_world)
v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
f=np.empty(len(me.polygons)*3,int); me.polygons.foreach_get('vertices',f); u=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u)
v[:,2]-=v[:,2].min(); v*=1.70/v[:,2].max()
np.savez(a[1],v=v,f=f.reshape(-1,3),u=u.reshape(-1,3,2))
for i in bpy.data.images: print(i.name,i.size[:],i.packed_file is not None); i.filepath_raw=a[1][:-4]+'_'+('N' if 'normal' in i.name else 'MR' if 'metal' in i.name else 'BC')+'.png'; i.file_format='PNG'; i.save()
