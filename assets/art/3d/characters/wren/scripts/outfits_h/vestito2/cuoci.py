import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='v2_basso.blend'); lo=bpy.data.objects['Alto']; lo.name='Basso'
for p in lo.data.polygons: p.use_smooth=True
for q in list(bpy.data.objects):
    if q is not lo: bpy.data.objects.remove(q)
with bpy.data.libraries.load('raw/v2_dita.blend') as (a,b): b.objects=['Corpo']
hi=b.objects[0]; bpy.context.scene.collection.objects.link(hi); m=hi.data.materials[0]; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
def img(p,cs):
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/home/user/work/n3d2/raw/v2_{p}.png'); t.image.colorspace_settings.name=cs; return t
em=nt.nodes.new('ShaderNodeEmission'); out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(img('BC','sRGB').outputs[0],em.inputs[0])
bs=nt.nodes.new('ShaderNodeBsdfDiffuse'); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('N','Non-Color').outputs[0],nm.inputs[1]); nm.inputs[0].default_value=1; nt.links.new(nm.outputs[0],bs.inputs['Normal'])
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=1; s.cycles.use_denoising=False; w=bpy.data.worlds.new('w'); s.world=w; w.light_settings.distance=.05
T={}
def dest(kind,size,cs):
    for k,mt in enumerate(lo.data.materials):
        mt.use_nodes=True; n=mt.node_tree.nodes.new('ShaderNodeTexImage'); im=bpy.data.images.new(f'{kind}{k}',size,size,float_buffer=False); im.colorspace_settings.name=cs; n.image=im; mt.node_tree.nodes.active=n; T[kind,k]=im
def salva(kind):
    for k in (0,1): im=T[kind,k]; im.filepath_raw=f'/home/user/work/n3d2/tex/{kind}{k}.png'; im.file_format='PNG'; im.save()
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo
kw=dict(use_selected_to_active=True,cage_extrusion=.003,max_ray_distance=.008,margin=6)
nt.links.new(em.outputs[0],out.inputs[0]); dest('col',4096,'sRGB'); bpy.ops.object.bake(type='EMIT',**kw); salva('col'); print('colore ok')
nt.links.new(bs.outputs[0],out.inputs[0]); dest('nor',4096,'Non-Color'); bpy.ops.object.bake(type='NORMAL',**kw); salva('nor'); print('normali ok')
hi.hide_render=True; hi.select_set(False); s.cycles.samples=48; dest('ao',2048,'Non-Color'); bpy.ops.object.bake(type='AO',margin=6); salva('ao'); print('ao ok')
