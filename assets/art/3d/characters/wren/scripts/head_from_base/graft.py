"""Innesta la testa della base Hunyuan grezza (geometria e texture originali,
nessun bake, nessuna proiezione) sul corpo vestito di un outfit di Wren."""
import bpy, bmesh, sys, json, numpy as np
from mathutils import Matrix, Vector
a=sys.argv[sys.argv.index("--")+1:]
RAW,OUTF,XF,OUT,TAG=a[0],a[1],a[2],a[3],a[4]
ZC=float(a[5]) if len(a)>5 else 1.38
TARGET=int(a[6]) if len(a)>6 else 30000
# metri di testa grezza che proseguono sotto il taglio, appena sotto la superficie del corpo:
# il bordo del corpo e' seghettato e senza questo lembo si vedono buchi
OVER=float(a[7]) if len(a)>7 else 0.0
xf=json.load(open(XF))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=OUTF)
o=bpy.data.objects['WrenOutfit']; rig=bpy.data.objects['Rig']
for x in list(bpy.data.objects):
    if x.type=='MESH' and x.name!='WrenOutfit': bpy.data.objects.remove(x)
# una testa gia' innestata si toglie come gli occhi modellati, cosi' l'innesto si puo' rifare
for m_ in o.data.materials:
    if m_ and m_.name.endswith('_Head'):
        m_.name='Occhi_testa_vecchia'
        for n in m_.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image: n.image.name='vecchia_'+n.image.name
src=o.copy(); src.data=o.data.copy(); bpy.context.scene.collection.objects.link(src); src.modifiers.clear()
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=RAW)
r=[x for x in bpy.data.objects if x not in before and x.type=='MESH'][0]
for x in [x for x in bpy.data.objects if x not in before and x is not r]: bpy.data.objects.remove(x)
# raw -> outfit space
mw=r.matrix_world.copy(); r.parent=None
S=Matrix.Diagonal((xf['s']*xf['flip'],xf['s']*xf['flip'],xf['s'],1.0)); T=Matrix.Translation(Vector(xf['t']))
r.data.transform(T@S@mw); r.matrix_world=Matrix.Identity(4)
# keep only the head of the raw base
bm=bmesh.new(); bm.from_mesh(r.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<ZC-OVER],context='VERTS')
bm.to_mesh(r.data); bm.free()
print('RAW HEAD faces',len(r.data.polygons))
# drop floating fragments of the raw head (the base is not welded: join coincident verts first)
from mathutils.kdtree import KDTree as _KD
me_=r.data; nv=len(me_.vertices); par=list(range(nv))
def _f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
def _u(a_,b_):
    a_,b_=_f(a_),_f(b_)
    if a_!=b_: par[a_]=b_
kd_=_KD(nv)
for v in me_.vertices: kd_.insert(v.co,v.index)
kd_.balance()
for v in me_.vertices:
    for _,j,_ in kd_.find_range(v.co,1e-5): _u(v.index,j)
for p_ in me_.polygons:
    vs=list(p_.vertices)
    for j in vs[1:]: _u(vs[0],j)
from collections import Counter
cnt=Counter(_f(p_.vertices[0]) for p_ in me_.polygons)
small={k for k,c in cnt.items() if c<0.03*len(me_.polygons)}
bm=bmesh.new(); bm.from_mesh(me_); bm.verts.ensure_lookup_table()
bad=[f for f in bm.faces if _f(f.verts[0].index) in small]
bmesh.ops.delete(bm,geom=bad,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.to_mesh(me_); bm.free()
print('FRAGMENTS removed',len(small),'faces',len(bad),sorted(cnt[k] for k in small)[-5:])
if len(r.data.polygons)>TARGET:
    m=r.modifiers.new('dec','DECIMATE'); m.ratio=TARGET/len(r.data.polygons); m.use_collapse_triangulate=True
    bpy.context.view_layer.objects.active=r; bpy.ops.object.modifier_apply(modifier='dec')
print('HEAD tris',sum(len(p.vertices)-2 for p in r.data.polygons))
if OVER>0:
    nn=[v.normal.copy() for v in r.data.vertices]
    for v,n_ in zip(r.data.vertices,nn):
        t_=min(max((ZC-v.co.z)/0.006,0.0),1.0)
        if t_>0: v.co-=n_*0.0015*t_
# material: original Hunyuan texture, metallic off
mat=r.data.materials[0]; mat.name=f'M_Wren{TAG}_Head'
nt=mat.node_tree; bsdf=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
for l in list(bsdf.inputs['Metallic'].links): nt.links.remove(l)
bsdf.inputs['Metallic'].default_value=0.0
for n in nt.nodes:
    if n.type=='TEX_IMAGE' and n.image:
        nm=n.image.name
        n.image.name=f'T_Wren{TAG}Head_'+('N' if 'normal' in nm else ('MR' if 'metal' in nm else 'BC'))
# outfit body: drop the old head (and the old modelled eyes) above the cut
me=o.data; eyem={i for i,m_ in enumerate(me.materials) if m_ and 'Occhi' in m_.name}
bm=bmesh.new(); bm.from_mesh(me)
accm={i for i,m_ in enumerate(me.materials) if m_ and 'Acc' in m_.name}
dl=[f for f in bm.faces if f.material_index in eyem or (f.material_index not in accm and all(v.co.z>=ZC for v in f.verts))]
bmesh.ops.delete(bm,geom=dl,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.to_mesh(me); bm.free()
# weights from the original outfit body
for g in src.vertex_groups: r.vertex_groups.new(name=g.name)
dt=r.modifiers.new('dt','DATA_TRANSFER'); dt.object=src; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}
dt.vert_mapping='POLYINTERP_NEAREST'; dt.layers_vgroup_select_src='ALL'; dt.layers_vgroup_select_dst='NAME'
bpy.context.view_layer.objects.active=r; bpy.ops.object.modifier_apply(modifier='dt')
bpy.data.objects.remove(src)
# jaw on the head bone: the Hunyuan head is bigger than Wren's, so its jaw falls in the
# DEF-neck zone and stretches when the head turns. Above a plane from the chin to the nape
# the head piece follows DEF-head only; a 2 cm band below blends into the transferred weights.
hb=rig.data.bones['DEF-head']; hz=(rig.matrix_world@hb.head_local).z
co=np.array([v.co[:] for v in r.data.vertices]); mid=np.abs(co[:,0])<0.02
zs=np.arange(hz-0.12,hz+0.005,0.005); fy=[]
for z in zs:
    sl=mid&(np.abs(co[:,2]-z)<0.004); fy.append(co[sl,1].min() if sl.any() else np.nan)
fy=np.array(fy); jump=np.where(np.diff(fy)<-0.04)[0]
zchin=float(zs[jump[-1]]) if len(jump) else hz-0.05
ychin=float(np.nanmin(fy[zs>zchin])) if np.any(zs>zchin) else -0.1
ynape=float(co[mid&(np.abs(co[:,2]-hz)<0.01),1].max()) if np.any(mid&(np.abs(co[:,2]-hz)<0.01)) else 0.06
slope=(hz-zchin)/max(ynape-ychin,1e-3)
gh=r.vertex_groups['DEF-head']; BAND=0.02
for v in r.data.vertices:
    d=v.co.z-(zchin+(v.co.y-ychin)*slope)
    t=min(max((d+BAND)/BAND,0.0),1.0)
    if t<=0: continue
    oh=next((g.weight for g in v.groups if g.group==gh.index),0.0)
    for g in v.groups:
        if g.group!=gh.index: g.weight*=1.0-t
    gh.add([v.index],t+(1.0-t)*oh,'REPLACE')
print('JAW zchin',round(zchin,3),'ychin',round(ychin,3),'nape',round(ynape,3),'head joint',round(hz,3))
# join into WrenOutfit
bpy.ops.object.select_all(action='DESELECT'); r.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o
bpy.ops.object.join()
o.data.materials[:]  # keep
# remove the now unused eye material slot
for i,m_ in reversed(list(enumerate(o.data.materials))):
    if m_ and 'Occhi' in m_.name and not any(p.material_index==i for p in o.data.polygons):
        o.active_material_index=i; bpy.ops.object.material_slot_remove()
for m_ in o.data.materials:
    if m_ and m_.name.startswith('M_Wren ') and not m_.name.endswith('_Head'): m_.name=f'M_Wren{TAG}'  # nome della pipeline con spazio
print('TOTAL tris',sum(len(p.vertices)-2 for p in o.data.polygons),[m_.name for m_ in o.data.materials])
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT,use_selection=True,export_format='GLB',export_skins=True,export_animations=False,export_apply=False,export_image_format='AUTO')
