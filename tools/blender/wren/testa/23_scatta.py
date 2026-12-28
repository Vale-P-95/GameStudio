"""python scatta.py uscita vista1,vista2 [blend]: luce morbida da studio e finestra laterale"""
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[3] if len(sys.argv)>3 else '/tmp/wren-testa/testa.blend');s=bpy.context.scene
V={'q0':(0,.80,.70,720),'l':(90,.80,.70,720),'n':(180,.80,.70,720),'qp':(35,.80,.70,900),'z':(0,.42,.72,900),'d':(-35,.80,.70,900)}
s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.80,.80,.80,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
def area(p,e,d,c):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=d;l.color=c;x=bpy.data.objects.new('a',l);s.collection.objects.link(x);x.location=p;x.rotation_euler=(Vector((0,0,.62))-Vector(p)).to_track_quat('-Z','Y').to_euler();return x
area((-1.6,-2.4,1.7),62,1.2,(1,.985,.96));area((2.4,-1.4,.9),18,1.6,(.93,.96,1));area((.9,2.2,1.8),16,1.,(1,.95,.88))
r=s.render;r.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.cycles.sample_clamp_indirect=1.5;s.cycles.sample_clamp_direct=4;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=24;r.film_transparent=False;s.view_settings.view_transform='Khronos PBR Neutral';r.use_persistent_data=True
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=85
for v in sys.argv[2].split(','):
    a,w,z,px=V[v];q=math.radians(a);D=6.;cam.data.lens=36*D/w;cam.data.clip_end=60;cx={'ox':(.09,-.17)}.get(v,(0,0));cam.location=(cx[0]+math.sin(q)*D,cx[1]-math.cos(q)*D,z);cam.rotation_euler=(math.pi/2,0,q);r.resolution_x=r.resolution_y=px;r.filepath=f'/tmp/wren-testa/{sys.argv[1]}_{v}.png';bpy.ops.render.render(write_still=True)
