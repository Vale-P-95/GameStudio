import bpy, sys, math, os
a=sys.argv[sys.argv.index("--")+1:]; G,OUT=a[0],a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=G)
scn=bpy.context.scene
for x in scn.objects:
    if x.type=='ARMATURE': x.data.pose_position='REST'
    if x.type=='MESH' and x.name=='Icosphere': x.hide_render=True
import os
if os.environ.get('EMIS'):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not b: continue
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); e=nt.nodes.new('ShaderNodeEmission')
        if b.inputs['Base Color'].links: nt.links.new(b.inputs['Base Color'].links[0].from_socket,e.inputs['Color'])
        else: e.inputs['Color'].default_value=b.inputs['Base Color'].default_value
        nt.links.new(e.outputs[0],out.inputs['Surface'])
w=bpy.data.worlds.new('w'); scn.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.0
scn.render.engine='BLENDER_EEVEE'; scn.render.resolution_x=scn.render.resolution_y=int(os.environ.get("RES","900")); scn.view_settings.view_transform='Standard'
cx,cz,S=0.00046466,1.5807019,0.2719111
for nm,ang in (('f',0),('q',35),('s',90)):
    cam=bpy.data.cameras.new(nm); cam.type='ORTHO'; cam.ortho_scale=S; c=bpy.data.objects.new(nm,cam); scn.collection.objects.link(c)
    t=math.radians(ang); c.location=(cx+2*math.sin(t),-2*math.cos(t),cz); c.rotation_euler=(1.5708,0,t); scn.camera=c
    scn.render.filepath=f'{OUT}_{nm}.png'; bpy.ops.render.render(write_still=True)
