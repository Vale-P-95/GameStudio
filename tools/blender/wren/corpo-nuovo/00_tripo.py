"""modello Tripo -> tr.npz: punti uniti, fronte verso -y, alto 1,804 m dalla suola ai capelli"""
import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/mnt/project-files/wren/corpo-nuovo/corpo-nudo-tripo-h3.1.glb')
o=[x for x in bpy.data.objects if x.type=='MESH'][0]
m=o.data;n=len(m.vertices);v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3]
m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
v=np.c_[v[:,1],-v[:,0],v[:,2]]  # fronte +x -> -y
q,ix=np.unique(np.round(v,6),axis=0,return_inverse=True);t=ix.reshape(-1)[t];q=q.astype(float)
q[:,2]-=q[:,2].min();q*=1.804/q[:,2].max()
np.savez('tr.npz',v=q,t=t);print(len(q),'punti',len(t),'triangoli',q.min(0),q.max(0))
