"""rend.py: python3 rend.py scena.blend out.png --obj a,b --views "az,el,cx,cy,cz,size;..." [--clay] [--res 700] [--spp 16]"""
import bpy,sys,argparse,math,os
from mathutils import Vector,Matrix
def setup(clay=False,spp=16,world=0.75,key=1.6,bg=(0.214,0.214,0.214)):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True
    s.cycles.max_bounces=3; s.render.film_transparent=False; s.view_settings.view_transform='Khronos PBR Neutral'
    s.render.use_persistent_data=True
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree
    b=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground'); 
    # sfondo grigio per la camera, luce separata
    lp=nt.nodes.new('ShaderNodeLightPath'); b2=nt.nodes.new('ShaderNodeBackground'); mx=nt.nodes.new('ShaderNodeMixShader')
    b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=world; b2.inputs[0].default_value=(*bg,1)
    out=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0]
    nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    l=bpy.data.lights.new('K','SUN'); l.energy=key; l.angle=0.3; o=bpy.data.objects.new('K',l); s.collection.objects.link(o); o.rotation_euler=(math.radians(50),0,math.radians(-35))
    if clay:
        m=bpy.data.materials.new('clay'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.5,.46,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
        s.view_layers[0].material_override=m
def shot(path,az,el,c,size,res=(700,700),persp=False):
    s=bpy.context.scene; cam=bpy.data.objects.get('CAM')
    if not cam:
        cam=bpy.data.objects.new('CAM',bpy.data.cameras.new('CAM')); s.collection.objects.link(cam); s.camera=cam
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.location=Vector(c)+d*6; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'; cam.data.ortho_scale=size; s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100
    s.render.filepath=path; s.render.image_settings.file_format='PNG'; s.render.image_settings.compression=10; bpy.ops.render.render(write_still=True)
def sheet(out,views,res=(700,700),cols=None):
    from PIL import Image
    ims=[]
    for i,v in enumerate(views):
        p=f'{out}.{i}.png'; shot(p,*v[:2],v[2:5],v[5],res); ims.append(Image.open(p).convert('RGB').copy()); os.remove(p)
    cols=cols or len(ims); r=(len(ims)+cols-1)//cols; W=Image.new('RGB',(res[0]*cols,res[1]*r))
    for i,m in enumerate(ims): W.paste(m,((i%cols)*res[0],(i//cols)*res[1]))
    W.save(out,quality=90)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('blend'); ap.add_argument('out'); ap.add_argument('--obj'); ap.add_argument('--views'); ap.add_argument('--clay',action='store_true'); ap.add_argument('--res',type=int,default=700); ap.add_argument('--h',type=int); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--cols',type=int)
    a=ap.parse_args(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    keep=a.obj.split(',') if a.obj else None
    for o in bpy.data.objects:
        if o.type=='MESH': o.hide_render = bool(keep) and o.name not in keep
    setup(a.clay,a.spp); sheet(a.out,[tuple(map(float,v.split(','))) for v in a.views.split(';')],(a.res,a.h or a.res),a.cols)
