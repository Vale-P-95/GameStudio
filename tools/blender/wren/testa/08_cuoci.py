"""Cottura 4K: python cuoci.py mappa (colore|orm|normale|forma)"""
import bpy,sys,numpy as np,time
q=sys.argv[1];RES=int(sys.argv[2]) if len(sys.argv)>2 else 4096;t0=time.time()
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');lo=bpy.data.objects['wren_testa']
src='/tmp/wren-testa/scolpito4.blend' if q=='forma' else '/tmp/wren-testa/tripo.blend'
with bpy.data.libraries.load(src) as (a,b):
    b.objects=[n for n in a.objects if n.startswith(('wren_scolpito','tripo_node'))]
    b.images=[n for n in a.images if n.startswith(('Color','ORM','NormalGL'))] if q!='forma' else []
hi=b.objects[0];bpy.context.collection.objects.link(hi)
if q!='forma':
    hi.data.vertices.foreach_set('co',np.load('/tmp/wren-testa/tripo_v.npy').astype('f').ravel());hi.data.update()
    try:hi.data.free_normals_split()
    except Exception:pass
if 'custom_normal' in hi.data.attributes:hi.data.attributes.remove(hi.data.attributes['custom_normal'])
hi.data.shade_smooth()
m=bpy.data.materials.new('hi');m.use_nodes=True;n=m.node_tree;hi.data.materials.clear();hi.data.materials.append(m)
im=lambda k:next(i for i in b.images if i.name.startswith(k))
if q in('colore','orm'):
    t=n.nodes.new('ShaderNodeTexImage');t.image=im('Color' if q=='colore' else 'ORM')
    e=n.nodes.new('ShaderNodeEmission');n.links.new(t.outputs[0],e.inputs[0]);n.links.new(e.outputs[0],n.nodes['Material Output'].inputs[0])
elif q=='normale':
    t=n.nodes.new('ShaderNodeTexImage');t.image=im('NormalGL');t.image.colorspace_settings.name='Non-Color';k=n.nodes.new('ShaderNodeNormalMap');n.links.new(t.outputs[0],k.inputs[1]);n.links.new(k.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
ml=bpy.data.materials.new('lo');ml.use_nodes=True;lo.data.materials.clear();lo.data.materials.append(ml)
o=bpy.data.images.new('out',RES,RES,alpha=False,float_buffer=q in('normale','forma'));o.colorspace_settings.name='sRGB' if q=='colore' else 'Non-Color'
t=ml.node_tree.nodes.new('ShaderNodeTexImage');t.image=o;ml.node_tree.nodes.active=t
if q=='orm':im('ORM').colorspace_settings.name='Non-Color'
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=1 if q!='normale' else 4;s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=3
for x in bpy.data.objects:x.select_set(False)
hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
bpy.ops.object.bake(type='EMIT' if q in('colore','orm') else 'NORMAL',use_selected_to_active=True,cage_extrusion=.012,max_ray_distance=.03,margin=24,margin_type='EXTEND')
px=np.empty(RES*RES*4,'f');o.pixels.foreach_get(px);px=px.reshape(RES,RES,4)[::-1,:,:3]

px=np.clip(px,0,1)
if q in('normale','forma'):np.save(f'/tmp/wren-testa/t_{q}.npy',px.astype('f2'))
else:
    from PIL import Image
    Image.fromarray((px*255+.5).astype('u1')).save(f'/tmp/wren-testa/t_{q}.png')
print('fatto',q,round(time.time()-t0,1))
