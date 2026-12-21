"""Posa un accessorio (glb della pipeline) su un corpo vestito di Wren ed esporta il tutto, pronto per rig_outfit_body.py.

Uso: blender -b --python fit_outfit_accessory.py -- <corpo.glb> <accessorio.glb> hat|net <out.glb> [quota_fronte_m]
- hat: larghezza dai capelli, falda sulla fronte alla quota data, toglie la calotta del corpo sotto il cappello;
- net: appesa al fianco destro (-X), sotto la cintura.
L accessorio si chiama <corpo>_acc: rig_outfit_body.py --rigid _acc=OSSO lo lega rigido a un osso.
"""
import bpy, sys, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; body_glb, acc_glb, mode, out = a[:4]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=body_glb); body=[o for o in bpy.context.scene.objects if o.type=='MESH']
main=max(body,key=lambda o:len(o.data.vertices))
before=set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=acc_glb)
acc=[o for o in bpy.context.scene.objects if o not in before and o.type=='MESH']
for o in bpy.context.scene.objects: o.select_set(o in acc)
bpy.context.view_layer.objects.active=acc[0]
if len(acc)>1: bpy.ops.object.join()
acc=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
co=np.array([main.matrix_world@v.co for v in main.data.vertices]); zt=co[:,2].max(); H=zt-co[:,2].min()
ac=np.array([v.co[:] for v in acc.data.vertices]); amn,amx=ac.min(0),ac.max(0)
if mode=='hat':
    band=co[(co[:,2]>zt-0.12)&(co[:,2]<zt-0.04)]; w=band[:,0].max()-band[:,0].min(); d=band[:,1].max()-band[:,1].min()
    cx=(band[:,0].max()+band[:,0].min())/2; cy=(band[:,1].max()+band[:,1].min())/2
    s=0.95
    s=s*w*1.08/(amx[0]-amn[0])
    brow=float(a[4])
    fr=ac[(np.abs(ac[:,0]-(amn[0]+amx[0])/2)<0.15*(amx[0]-amn[0]))&(ac[:,1]<amn[1]+0.15*(amx[1]-amn[1]))]
    bb=fr[:,2].min()
    target=Vector((cx, cy, brow)); off=Vector(((amn[0]+amx[0])/2,(amn[1]+amx[1])/2,bb))
    import bmesh
    bm=bmesh.new(); bm.from_mesh(main.data); mi=main.matrix_world
    dead=[v for v in bm.verts if (mi@v.co).z>brow+0.012]
    bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(main.data); bm.free()
    print("tolti", len(dead))
else:
    hip=co[(co[:,2]>0.86)&(co[:,2]<0.96)&(np.abs(co[:,0])<0.28)]; xm=hip[:,0].min(); cy=(hip[:,1].max()+hip[:,1].min())/2
    s=1.0
    target=Vector((xm+0.02-(amx[0]-amn[0])/2, cy-0.02, 0.98-(amx[2]-amn[2])))
    off=Vector(((amn[0]+amx[0])/2,(amn[1]+amx[1])/2,amn[2]))
for v in acc.data.vertices: v.co=(v.co-off)*s+target
acc.name=main.name+"_acc"
print("RESULT", mode, "scale", round(s,3), "head top", round(zt,3))
for o in bpy.context.scene.objects: o.select_set(o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB')
