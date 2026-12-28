"""creta.py blend uscita ang,cz,larg;... : resa veloce con Workbench-like in Cycles basso"""
import bpy,sys,math
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(sys.argv[4]) if len(sys.argv)>4 else 8;s.cycles.use_denoising=False;s.cycles.max_bounces=2;s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.8,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
l=bpy.data.lights.new('l','SUN');l.energy=3;l.angle=.3;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(.8,.2,-.6);s.collection.objects.link(lo)
c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co
import colorsys
if '--mat' not in sys.argv:
    for i,o in enumerate([o for o in bpy.data.objects if o.type=='MESH']):
        m=bpy.data.materials.new('x');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*colorsys.hsv_to_rgb((i*.381)%1,.35,.6),1);o.data.materials.clear();o.data.materials.append(m)
s.view_settings.view_transform='Khronos PBR Neutral'
for i,q in enumerate(sys.argv[3].split(';')):
    a,cx,cz,w,W,H=[float(t) for t in q.split(',')];a=math.radians(a);co.location=(math.sin(a)*5+math.cos(a)*cx,-math.cos(a)*5+math.sin(a)*cx,cz);co.rotation_euler=(math.pi/2,0,a);c.ortho_scale=w*max(1,H/W);s.render.resolution_x=int(W);s.render.resolution_y=int(H);s.render.filepath=f'{sys.argv[2]}_{i}.png';bpy.ops.render.render(write_still=True)
