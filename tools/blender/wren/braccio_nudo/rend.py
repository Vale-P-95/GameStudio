"""rend.scatti([(V,F,nome)], viste, esce, lato_px): creta in Cycles, una griglia righe=modelli colonne=viste"""
import bpy, numpy as np, os
from PIL import Image, ImageDraw
from mathutils import Vector
def scena(px,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.render.resolution_x=s.render.resolution_y=px; s.render.film_transparent=False; s.view_settings.view_transform='Standard'; s.cycles.max_bounces=2
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.34,.38,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
    return s
def mat(rgb,ro=.55):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=ro; return m
def maglia(V,F,m,col=None):
    me=bpy.data.meshes.new('x'); me.from_pydata(np.asarray(V).tolist(),[],np.asarray(F).tolist()); me.shade_smooth(); o=bpy.data.objects.new('x',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def foto(s,centro,verso,alto,largo,f):
    """verso: da dove guarda; alto: su nell'immagine; largo in metri"""
    for o in [o for o in bpy.data.objects if o.type in('CAMERA','LIGHT')]: bpy.data.objects.remove(o)
    v=Vector(verso).normalized(); u=Vector(alto); u=(u-u.dot(v)*v).normalized(); r=u.cross(v)
    from mathutils import Matrix
    M=Matrix((r,u,v)).transposed()
    c=bpy.data.cameras.new('c'); c.lens=85; c.sensor_width=36; o=bpy.data.objects.new('c',c); d=largo*85/36
    o.matrix_world=Matrix.Translation(Vector(centro)+v*d)@M.to_4x4(); s.collection.objects.link(o); s.camera=o
    for dr,e,an in(((-.9*r+.9*u+.55*v),3.2,8),((1.1*r+.1*u-.25*v),1.6,15)):
        l=bpy.data.lights.new('l','SUN'); l.energy=e; l.angle=np.radians(an); q=bpy.data.objects.new('l',l); q.rotation_euler=dr.to_track_quat('Z','Y').to_euler(); s.collection.objects.link(q)
    s.render.filepath=f; bpy.ops.render.render(write_still=True)
def griglia(righe,nomi,f):
    im=[[Image.open(x).convert('RGB') for x in r] for r in righe]; w,h=im[0][0].size; o=Image.new('RGB',(w*max(map(len,im)),h*len(im)))
    for i,r in enumerate(im):
        for k,x in enumerate(r): o.paste(x,(k*w,i*h))
        ImageDraw.Draw(o).text((8,i*h+6),nomi[i],fill=(255,255,0))
    o.save(f)
