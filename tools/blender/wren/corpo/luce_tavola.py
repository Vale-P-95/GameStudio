"""luce_tavola.py blend uscita "ang,cx,cz,larg,W,H;..." campioni : resa con luce morbida e fondo grigio come nelle tavole"""
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(sys.argv[4]);s.cycles.use_denoising="DN" in __import__("os").environ;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=80;s.cycles.sample_clamp_direct=3;s.cycles.sample_clamp_indirect=2;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03
for o in [o for o in bpy.data.objects if o.type in('LIGHT','CAMERA')]:bpy.data.objects.remove(o)
w=s.world=bpy.data.worlds.new('w');w.use_nodes=True;n=w.node_tree;b=n.nodes['Background'];b.inputs[0].default_value=(.8,.83,.88,1);b.inputs[1].default_value=.60
lp=n.nodes.new('ShaderNodeLightPath');g=n.nodes.new('ShaderNodeBackground');g.inputs[0].default_value=(.150,.147,.147,1);mx=n.nodes.new('ShaderNodeMixShader');n.links.new(lp.outputs[0],mx.inputs[0]);n.links.new(b.outputs[0],mx.inputs[1]);n.links.new(g.outputs[0],mx.inputs[2]);n.links.new(mx.outputs[0],n.nodes['World Output'].inputs[0])
c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co
if len(sys.argv)>5:
    m=bpy.data.materials.new('creta');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.45,.45,.45,1)
    for o in bpy.data.objects:
        if o.type=='MESH' and 'testa' in o.name:
            for q in o.material_slots:q.material=m
R=bpy.data.objects.new('R',None);s.collection.objects.link(R)
for p,e,d,col in(((-1.6,-3.2,3.0),90,2.2,(1,.96,.91)),((2.4,-2.6,1.6),36,2.4,(.93,.96,1)),((1.0,2.6,2.8),44,1.6,(1,1,1))):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=d;l.color=col;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(Vector((0,0,1.1))-Vector(p)).to_track_quat('-Z','Y').to_euler();o.parent=R;s.collection.objects.link(o)
s.view_settings.view_transform='Standard'   # Khronos Neutral toglie .04 a ogni canale: scurisce e satura i colori scuri (E-250)
for i,q in enumerate(sys.argv[3].split(';')):
    a,cx,cz,w_,W,H=[float(t) for t in q.split(',')];a=math.radians(a);R.rotation_euler[2]=a
    co.location=(math.sin(a)*5+math.cos(a)*cx,-math.cos(a)*5+math.sin(a)*cx,cz);co.rotation_euler=(math.pi/2,0,a);c.ortho_scale=w_*max(1,H/W);s.render.resolution_x=int(W);s.render.resolution_y=int(H);s.render.filepath=f'{sys.argv[2]}_{i}.png';bpy.ops.render.render(write_still=True)
