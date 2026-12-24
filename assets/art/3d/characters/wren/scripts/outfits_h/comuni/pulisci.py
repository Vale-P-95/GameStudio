"""Ultimo passo di ogni vestito: via scheggia di capelli sotto il lobo, facce nulle, spigoli sciolti, isole rovesciate; poi il GLB."""
import bpy,bmesh,sys
from mathutils import Vector
src,out=sys.argv[-2:]; bpy.ops.wm.open_mainfile(filepath=src); o=[q for q in bpy.data.objects if q.type=='MESH'][0]; me=o.data
cap=[i for i,m in enumerate(me.materials) if m.name.endswith('_Locks_Hair')][0]
bm=bmesh.new(); bm.from_mesh(me)
def pezzo(f):
    c=f.calc_center_median(); return f.material_index==cap and c.x>.045 and -.052<c.y<-.0325 and 1.457<c.z<1.4715
v=[f for f in bm.faces if pezzo(f)]; print('scheggia',len(v)); bmesh.ops.delete(bm,geom=v,context='FACES')
# la ciocca tagliata sale dietro il lobo: senza, si vede la pelle della nuca con un bordo a denti
dentro=lambda q: q.co.x>.040 and -.060<q.co.y<-.022 and 1.446<q.co.z<1.480
bo=[e for e in bm.edges if e.is_boundary and e.link_faces[0].material_index==cap and all(dentro(q) for q in e.verts)]
r=bmesh.ops.extrude_edge_only(bm,edges=bo)['geom']; nv=[g for g in r if isinstance(g,bmesh.types.BMVert)]
if nv:
    for q in nv: q.co.z=max(q.co.z,1.4745+.0004*((q.co.y+.04)/.01)); q.co.x+=.0012
    for f in [g for g in r if isinstance(g,bmesh.types.BMFace)]:
        f.material_index=cap; f.smooth=True
print('ciocca chiusa',len(bo))
# scollo: il bordo tagliato della camicia si liscia, senza denti
if 'laced' in src:
    sc=[i for i,m in enumerate(me.materials) if m.name=='M_WrenLaced' or m.name.endswith('_Fodera')]
    vic={}
    for e in bm.edges:
        if e.is_boundary and e.link_faces[0].material_index in sc:
            for q in e.verts: vic.setdefault(q,[]).append(e.other_vert(q))
    mob=[q for q,v in vic.items() if len(v)==2 and abs(q.co.x)<.10 and q.co.y<.0 and 1.22<q.co.z<1.42]
    for _ in range(25):
        n={q:q.co*.4+(vic[q][0].co+vic[q][1].co)*.3 for q in mob}
        for q,c in n.items(): q.co=c
    print('scollo',len(mob))
# lato destro: tacca nella ciocca sotto il lobo
ce=Vector((-.052,-.038,1.457)); bo=[e for e in bm.edges if e.is_boundary and e.link_faces[0].material_index==cap and all((q.co-ce).length<.009 for q in e.verts)]
r=bmesh.ops.extrude_edge_only(bm,edges=bo)['geom']
for g in r:
    if isinstance(g,bmesh.types.BMVert): g.co.z=max(g.co.z,1.4655); g.co.x-=.0006
    if isinstance(g,bmesh.types.BMFace): g.material_index=cap; g.smooth=True
print('tacca destra',len(bo))
# denti color pelle sul bordo delle ciocche sotto i lobi: prendono il colore del capello vicino
import numpy as np
im=[n.image for n in me.materials[cap].node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'BC' in n.image.name][0]; W,H=im.size; px=np.empty(W*H*4,'f4'); im.pixels.foreach_get(px); px=px.reshape(H,W,4); uv=bm.loops.layers.uv[0]
def luce(f):
    q=[l[uv].uv for l in f.loops]; c=[*q,sum(q,Vector((0,0)))/len(q)]; return max(px[int(u.y%1*H)%H,int(u.x%1*W)%W,:3].sum() for u in c)
zona=[f for f in bm.faces if f.material_index==cap and abs(f.calc_center_median().x)>.040 and -.065<f.calc_center_median().y<-.015 and 1.435<f.calc_center_median().z<1.482]
val={f:luce(f) for f in zona}; scuro=[f for f in zona if val[f]<.30]; chiari=[f for f in zona if val[f]>=.45]
for f in chiari:
    c=f.calc_center_median(); g=min((h for h in scuro if h.calc_center_median().x*c.x>0),key=lambda h:(h.calc_center_median()-c).length); u=g.loops[0][uv].uv.copy()
    for l in f.loops: l[uv].uv=u
print('zona',len(zona),'ricolorate',len(chiari))
v=[f for f in bm.faces if f.calc_area()<1e-12]; print('nulle',len(v)); bmesh.ops.dissolve_degenerate(bm,dist=2e-6,edges=list(bm.edges))
v=[f for f in bm.faces if f.calc_area()<1e-13]; bmesh.ops.delete(bm,geom=v,context='FACES_ONLY')
v=[e for e in bm.edges if not e.link_faces]; bmesh.ops.delete(bm,geom=v,context='EDGES'); v=[q for q in bm.verts if not q.link_faces]; bmesh.ops.delete(bm,geom=v,context='VERTS')
visti=set(); gir=0
for f0 in bm.faces:
    if f0 in visti: continue
    st=[f0]; visti.add(f0); g=[]
    while st:
        f=st.pop(); g.append(f)
        for e in f.edges:
            for h in e.link_faces:
                if h not in visti: visti.add(h); st.append(h)
    if any(e.is_boundary for f in g for e in f.edges): continue
    vol=sum(f.verts[0].co.dot(f.verts[i].co.cross(f.verts[i+1].co)) for f in g for i in range(1,len(f.verts)-1))
    if vol<0: bmesh.ops.reverse_faces(bm,faces=g); gir+=1
print('isole girate',gir); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free()
print('FINE tri',sum(len(p.vertices)-2 for p in me.polygons),'senza pesi',sum(not v.groups for v in me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=src[:-6]+'_finale.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=out,export_animations=False,export_image_format='WEBP',export_image_quality=94,export_tangents=False)
