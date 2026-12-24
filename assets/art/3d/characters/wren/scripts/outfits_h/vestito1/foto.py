import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); s=bpy.context.scene
for m in bpy.data.materials:
    k={'M_WrenDefault':'Giacca','M_WrenDefault_Gambe':'Gambe'}.get(m.name)
    if not k or len(a)>2 and a[2]=='tieni': continue
    m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0])
    def T(t,cs):
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'/home/user/work/n3d/tex/T_Wren_{k}_{t}.png'); n.image.colorspace_settings.name=cs; return n
    nt.links.new(T('BC','sRGB').outputs[0],b.inputs['Base Color']); q=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(T('ORM','Non-Color').outputs[0],q.inputs[0]); nt.links.new(q.outputs[1],b.inputs['Roughness']); nt.links.new(q.outputs[2],b.inputs['Metallic']); n=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(T('N','Non-Color').outputs[0],n.inputs[1]); nt.links.new(n.outputs[0],b.inputs['Normal'])
s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.78,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.65
for loc,e,sz in (((-2.2,-3,3.2),190,1.5),((2.5,1.5,2.5),90,1.2)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.clip_start=.001
V={'tutto2':[((0,0,.85),0,0,1.78,500,900),((0,0,.85),-35,5,1.78,500,900),((0,0,.85),90,0,1.78,500,900),((0,0,.85),180,0,1.78,500,900)],'volto':[((0,-.03,1.52),0,0,.26,900,900),((0,-.03,1.50),38,5,.34,900,900),((0,-.03,1.50),-90,0,.40,900,900),((0,-.03,1.46),150,8,.46,900,900)],'tutto':[((0,0,.85),0,0,1.78,500,900),((0,0,.85),35,5,1.78,500,900),((0,0,.85),90,0,1.78,500,900),((0,0,.85),180,0,1.78,500,900)],'dett':[((0,0,1.17),0,0,.42,800,800),((.26,0,1.07),20,0,.36,800,800),((.1,0,.1),30,15,.30,800,800),((0,0,.88),12,0,.36,800,800)],'collo':[((0,0,1.33),0,5,.34,800,800),((0,0,1.33),40,15,.34,800,800),((0,0,1.33),180,10,.34,800,800),((.36,-.0,.90),50,0,.26,800,800)]}
for i,(c,az,el,wd,rx,ry) in enumerate(V[a[1]]):
    s.render.resolution_x,s.render.resolution_y=rx,ry; r=math.radians(az);e=math.radians(el); D=Vector((math.sin(r)*math.cos(e),-math.cos(r)*math.cos(e),math.sin(e))); cam.data.ortho_scale=wd; cam.location=Vector(c)+D*3; cam.rotation_euler=D.to_track_quat('Z','Y').to_euler(); s.render.filepath=f'/home/user/work/n3d/f_{a[1]}{i}.png'; bpy.ops.render.render(write_still=True)
