"""rende il corpo Tripo dalle quattro viste, ortografico a solo colore, stessa inquadratura delle tavole"""
import bpy,numpy as np,math,sys
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/base.blend');bpy.data.objects.remove(bpy.data.objects['mano']);o=bpy.data.objects['corpo'];m=o.data;n=len(m.vertices)
v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);v=np.c_[v[:,1],-v[:,0],v[:,2]];lo,hi=v.min(0),v.max(0);H=hi[2]-lo[2];v[:,2]-=lo[2];v[:,0]-=0;v/=H   # fronte verso -Y, altezza 1
m.vertices.foreach_set('co',v.astype('f').ravel());m.update();print('misure',v.min(0),v.max(0));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/corpo.blend')
