"""File unico del vestito: tutti i pezzi, un'armatura H, materiali con i nomi che il gioco riconosce."""
import bpy,bmesh,numpy as np,math,sys
from mathutils import Vector,Matrix
bpy.ops.wm.open_mainfile(filepath='v1_montato.blend'); col=bpy.context.scene.collection; D=bpy.data.objects
names=[g.name for g in D['Vestito'].vertex_groups]
old=set(D); bpy.ops.import_scene.gltf(filepath='/tmp/gr/h.glb'); arm=[o for o in D if o.type=='ARMATURE'][0]
for o in list(D):
    if o not in old and o is not arm: D.remove(o)
arm.animation_data_clear()
for b in arm.pose.bones: b.matrix_basis=Matrix()
with bpy.data.libraries.load('testa_nuca.blend') as (x,h): h.objects=['Testa','Capelli','Fondo','Calotta','Nuca2']
for o in h.objects: col.objects.link(o); o.parent=None
co=D['Corpo']
# ---- mani dal corpo, col polso dentro la manica
bm=bmesh.new(); bm.from_mesh(co.data); dl=bm.verts.layers.deform.active; H={b.name:arm.matrix_world@b.head_local for b in arm.data.bones}; via=[]
for f in bm.faces:
    c=f.calc_center_median(); n='L' if c.x>0 else 'R'; a,b=H['DEF-forearm.'+n],H['DEF-hand.'+n]; d=(b-a).normalized(); t=(c-a).dot(d)-(b-a).length
    if abs(c.x)<.24 or t<-.045 or c.z>1.2: via.append(f)
bmesh.ops.delete(bm,geom=via,context='FACES')
for v in bm.verts: # polso un filo piu' stretto dentro la manica
    n='L' if v.co.x>0 else 'R'; a,b=H['DEF-forearm.'+n],H['DEF-hand.'+n]; d=(b-a).normalized(); t=(v.co-a).dot(d)-(b-a).length; k=max(0,min(1,(-t+.004)/.03)); p=a+d*(v.co-a).dot(d); v.co=p+(v.co-p)*(1-.12*k)
bm.to_mesh(co.data); bm.free(); co.name='Mani'; print('mani',len(co.data.polygons))
def allegg(o,n):
    k=n/len(o.data.polygons)
    if k<1:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=k; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
allegg(co,24000); allegg(D['Capelli'],62000); bpy.data.objects.remove(D['Nuca']); D['Nuca2'].name='Nuca'; allegg(D['Calotta'],5000); allegg(D['Borsa'],26000); allegg(D['Boccette'],5200)
# ---- pesi della testa: tutto alla testa, il collo sfuma
def testa(o):
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    for n in ('DEF-head','DEF-neck','DEF-spine.003'): o.vertex_groups.new(name=n)
    f=lambda x,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
    for v in o.data.vertices:
        y=v.co.y+.04; k=f(v.co.z,1.375,1.43) if o.name!='Capelli' else 1; k=max(k,f(-v.co.y,.088,.105)) if v.co.z>1.36 else k; s=(1-k)*(1-f(v.co.z,1.30,1.36))
        for n,w in (('DEF-head',k),('DEF-neck',(1-k-s)),('DEF-spine.003',s)):
            if w>.004: o.vertex_groups[n].add([v.index],w,'REPLACE')
for n in ('Testa','Capelli','Fondo','Calotta','Nuca'): testa(D[n])
# ---- materiali
M=bpy.data.materials
def mat(nome,bc,n=None,orm=None,ro=.7):
    m=M.get(nome) or M.new(nome); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); b.inputs['Metallic'].default_value=0; b.inputs['Roughness'].default_value=ro
    def T(p,cs):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name=cs; return t
    nt.links.new(T(bc,'sRGB').outputs[0],b.inputs['Base Color'])
    if n: k=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(T(n,'Non-Color').outputs[0],k.inputs[1]); nt.links.new(k.outputs[0],b.inputs['Normal'])
    if orm:
        q=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(T(orm,'Non-Color').outputs[0],q.inputs[0]); nt.links.new(q.outputs[1],b.inputs['Roughness']); nt.links.new(q.outputs[2],b.inputs['Metallic'])
        gn=bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
        if not gn.interface.items_tree: gn.interface.new_socket('Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
        g=nt.nodes.new('ShaderNodeGroup'); g.node_tree=gn; nt.links.new(q.outputs[0],g.inputs[0])
    return m
t='/home/user/work/n3d/tex/T_Wren_'; W_='/home/user/work/n3d/'
for a,b in (('M_WrenDefault','Giacca'),('M_WrenDefault_Gambe','Gambe'),('M_WrenDefault_Fazzoletto','Fazzoletto'),('M_WrenDefault_Cinture','Cinture'),('M_WrenDefault_Borsa','Borsa'),('M_WrenDefault_Boccette','Boccette')): mat(a,f'{t}{b}'+('_tono' if b in ('Giacca','Gambe') else '')+'_BC.png',f'{t}{b}_N.png',f'{t}{b}_ORM.png')
pelle=mat('M_WrenDefault_Mani',W_+'tex/T_Wren_Mani_BC.png',ro=.62); chi=mat('M_WrenDefault_Locks_Hair',W_+'tex/T_Wren_Chioma_BC.png',ro=.7); fon=mat('M_WrenTempie_Face_Head',W_+'T_Wren_Tempie_BC.png',ro=.66)
for n,m in (('Mani',pelle),('Capelli',chi),('Fondo',fon)): D[n].data.materials.clear(); D[n].data.materials.append(m); D[n].data.polygons.foreach_set('material_index',[0]*len(D[n].data.polygons))
# capelli e pelle del corpo: UV compatte e texture propria, stessa densita' dell'originale
def ricuoci(obs,nome,size,m):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; nt=m.node_tree; em=nt.nodes.new('ShaderNodeEmission'); uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='VEC'; ti=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; nt.links.new(uv.outputs[0],ti.inputs[0]); nt.links.new(ti.outputs[0],em.inputs[0]); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(em.outputs[0],out.inputs[0])
    for o in D: o.select_set(False)
    for o in obs:
        o.hide_render=False; l=o.data.uv_layers; l[0].name='VEC'; k=l.new(name='UVMap',do_init=True); l.active=k; k.active_render=True; o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012,rotate=True,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    im=bpy.data.images.new(nome,size,size); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; bpy.ops.object.bake(type='EMIT',margin=8); im.filepath_raw=f'/home/user/work/n3d/tex/{nome}.png'; im.file_format='PNG'; im.save(); nt.nodes.remove(em); nt.nodes.remove(uv); nt.nodes.remove(ti); nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(b.outputs[0],out.inputs[0])
    for o in obs: o.data.uv_layers.remove(o.data.uv_layers['VEC'])
ricuoci([D['Mani']],'T_Wren_Pelle_BC',2048,pelle); ricuoci([D['Capelli']],'T_Wren_Ciocche_BC',4096,chi)
nm=mat('M_WrenNuca_Face_Head',W_+'tex/T_Wren_Nuca_BC.png',ro=.66); D['Nuca'].data.materials.clear(); D['Nuca'].data.materials.append(nm)
for o in D:
    if o.type=='MESH': o.data.validate()
for m in D['Testa'].data.materials: print('testa mat',m.name)
P=[D[n] for n in ('Vestito','Fazzoletto','Cinture','Fibbia','Borsa','Boccette','Mani','Nuca','Testa','Fondo','Calotta','Capelli')]
for o in P:
    for m in list(o.modifiers): o.modifiers.remove(m)
    if o.data.shape_keys: o.shape_key_clear()
    if len(o.data.uv_layers)>1: print('uv',o.name,[u.name for u in o.data.uv_layers])
    o.data.uv_layers[0].name='UVMap'; o.hide_render=False
    for q in o.data.polygons: q.use_smooth=True
    print(o.name,len(o.data.polygons))
import sys; sys.path.insert(0,'/home/user/work/n3d'); from usura import srotola
for o in P: srotola(o.data); o.data.uv_layers.active_index=0; o.data.uv_layers[0].active_render=True
for o in D: o.select_set(False)
for o in P: o.select_set(True)
bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); w=P[0]; w.name='wren_default'; w.data.name='wren_default'; w.data.materials
us={p.material_index for p in w.data.polygons}
for i in reversed(range(len(w.data.materials))):
    if i not in us: w.data.materials.pop(index=i)
x=w.modifiers.new('Armature','ARMATURE'); x.object=arm; w.parent=arm
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
for o in list(D):
    if o not in (w,arm): D.remove(o)
print('TOTALE tri',sum(len(p.vertices)-2 for p in w.data.polygons),[m.name for m in w.data.materials],'senza pesi',sum(not v.groups for v in w.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath='wren_default.blend',compress=True)
bpy.ops.export_scene.gltf(filepath='wren_outfit_default.glb',export_animations=False,export_image_format='WEBP',export_image_quality=94,export_tangents=False)
