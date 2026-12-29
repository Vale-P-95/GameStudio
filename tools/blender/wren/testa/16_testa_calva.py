"""rend.py blend prefisso normale|- : testa calva a varie distanze (m), 0=ortografica; sagoma in alfa"""
import bpy,sys,math
from mathutils import Vector
bl,pre=sys.argv[1:3];casi=sys.argv[3].split(',');bpy.ops.wm.open_mainfile(filepath=bl);s=bpy.context.scene
for o in bpy.data.objects:
    if 'capelli' in o.name:o.hide_render=True
s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.82,.85,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.lights.new('a','AREA');l.energy=60;l.size=2.5;x=bpy.data.objects.new('a',l);s.collection.objects.link(x);x.location=(-.8,-2.8,1.6);x.rotation_euler=(Vector((0,0,.62))-Vector(x.location)).to_track_quat('-Z','Y').to_euler()
r=s.render;r.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=2;r.film_transparent=True;s.view_settings.view_transform='Khronos PBR Neutral';r.use_persistent_data=True;r.image_settings.color_mode='RGBA';r.threads_mode='FIXED';r.threads=2;r.resolution_x=r.resolution_y=2000
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.clip_end=100
for k in casi:
    a,d=k.split(':');q=math.radians(float(a));D=float(d)/.359;w=.92
    if D==0:c.data.type='ORTHO';c.data.ortho_scale=w;D=5
    else:c.data.type='PERSP';c.data.lens=36*D/w
    c.location=(math.sin(q)*D,-math.cos(q)*D,.62);c.rotation_euler=(math.pi/2,0,q);r.filepath=f'/tmp/wren-testa/{pre}_{a}_{d}.png';bpy.ops.render.render(write_still=True)
