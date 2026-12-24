import bpy,bmesh,numpy as np,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='raw/corpo_H.blend'); o=bpy.data.objects['Corpo']; me=o.data
im=bpy.data.images.load('/home/user/work/n3d2/raw/corpo_BC.png'); W,Hh=im.size; px=np.empty(W*Hh*4,'f4'); im.pixels.foreach_get(px); px=px.reshape(Hh,W,4)[...,:3]
n=len(me.polygons); u=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,3,2).mean(1); c=np.empty(n*3,'f4'); me.polygons.foreach_get('center',c); c=c.reshape(-1,3)
col=px[np.clip((u[:,1]*Hh).astype(int),0,Hh-1),np.clip((u[:,0]*W).astype(int),0,W-1)]
z=c[:,2]>1.36; print('testa',z.sum())
F=np.empty(n*3,int); me.polygons.foreach_get('vertices',F); F=F.reshape(-1,3); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)
np.savez('raw/testa_n.npz',F=F[z],V=V,col=col[z],c=c[z],u=np.asarray(u)[z])
