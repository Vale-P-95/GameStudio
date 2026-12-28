import sys;sys.path.insert(0,'/home/user/GameStudio/tools/blender/wren')
import bpy,testa_viste as T,numpy as np
nome,glb,g,h=sys.argv[1:5]
az=[('v0',0),('vp',35),('vm',-35),('wp',90),('wm',-90)]
T.VISTE={n:(a,.80,.62,1600) for n,a in az}
s=T.carica
def carica(*a):
    o=s(*a);me=o.data;me.calc_loop_triangles();v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);np.savez(f'/tmp/wren-testa/{nome}.npz',v=v.reshape(-1,3),t=t.reshape(-1,3));return o
T.carica=carica
T.principale(glb,'/tmp/wren-testa',nome,float(g),float(h),['colore','creta'],[n for n,_ in az])
bpy.ops.wm.save_as_mainfile(filepath=f'/tmp/wren-testa/{nome}.blend')
