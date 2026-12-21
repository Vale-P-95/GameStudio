import bpy, sys, json, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; oid,out=a[0],a[1]
scn=bpy.context.scene
for o in list(scn.objects):
    if o.type in {'LIGHT','CAMERA'} or 'LOD' in o.name or o.name.endswith('_high'): bpy.data.objects.remove(o)
ob=bpy.data.objects[oid]; mw=ob.matrix_world
co=np.array([mw@v.co for v in ob.data.vertices]); lo,hi=co.min(0),co.max(0); H=hi[2]-lo[2]
hd=co[co[:,2]>hi[2]-0.14*H]; cx=(hd[:,0].min()+hd[:,0].max())/2; cz=hi[2]-0.07*H; S=0.16*H
import os
if os.environ.get('FIX'): cx,cz,S=0.00046466290950775146,1.5807019472122192,0.2719111442565918
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=S; c=bpy.data.objects.new('c',cam); scn.collection.objects.link(c)
c.location=(cx,lo[1]-2,cz); c.rotation_euler=(1.5708,0,0); scn.camera=c
w=bpy.data.worlds.new('w'); scn.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.0
scn.render.engine='BLENDER_EEVEE'; scn.render.resolution_x=scn.render.resolution_y=1600
scn.view_settings.view_transform='Standard'; scn.render.filepath=out; bpy.ops.render.render(write_still=True)
m=({"cx":float(cx),"cz":float(cz),"S":float(S),"px":1600}); print("MAP",json.dumps(m)); json.dump(m,open("/tmp/w3d/map.json","w"))
