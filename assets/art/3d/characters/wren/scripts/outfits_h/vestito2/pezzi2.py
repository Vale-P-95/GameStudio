import bmesh
from mathutils.bvhtree import BVHTree
# risvolti: il bordo di colletto e polsini rientra, cosi' non si vede lo spessore vuoto
bm=bmesh.new(); bm.from_mesh(me); E=[q for q in bm.edges if q.is_boundary]
for _ in range(30):  # bordo liscio
    vs={w for q in E for w in q.verts}; nw={}
    for w in vs:
        nb=[q.other_vert(w).co for q in w.link_edges if q.is_boundary]
        if len(nb)==2: nw[w]=w.co*.4+(nb[0]+nb[1])*.3
    for w,p in nw.items(): w.co=p
axis={}
for s_,n in ((1,'L'),(-1,'R')):
    a,b=J['DEF-forearm.'+n],J['DEF-hand.'+n]; axis[n]=(Vector(a),Vector((b-a)/np.linalg.norm(b-a)))
for k in range(2):
    r_=bmesh.ops.extrude_edge_only(bm,edges=E); nv=[w for w in r_['geom'] if isinstance(w,bmesh.types.BMVert)]; E=[w for w in r_['geom'] if isinstance(w,bmesh.types.BMEdge)]
    for w in nv:
        if abs(w.co.x)>.25:
            a,dr=axis['L' if w.co.x>0 else 'R']; p=a+dr*((w.co-a).dot(dr)); rr=w.co-p; w.co+=-dr*.012+ (rr.normalized()*.0006 if k else -rr.normalized()*.0010)
        else:
            q=Vector((w.co.x,w.co.y-.025,0)).normalized(); w.co+=Vector((0,0,-.011))-q*(.0012 if k==0 else .0004)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
md=o.modifiers.new('d','DECIMATE'); md.ratio=92000/len(me.polygons); md.use_collapse_triangulate=True
bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); me=o.data
# classe di colore dalla mesh densa
T=BVHTree.FromPolygons([tuple(p) for p in V],F.tolist()); rgv=campo(R/np.maximum(G,1),4); gbv=campo(G/np.maximum(B,1),3)
bpy.data.materials.new('M_WrenLaced'); bpy.data.materials.new('M_WrenLaced_Gambe'); me.materials.append(bpy.data.materials['M_WrenLaced']); me.materials.append(bpy.data.materials['M_WrenLaced_Gambe'])
cl=np.zeros(len(me.polygons),int)
for p in me.polygons:
    q=p.center
    if q.z<.765: cl[p.index]=1
    elif q.z<.96 and abs(q.x)<.25:
        h=T.find_nearest(q)[2]; cl[p.index]=int(rgv[F[h]].mean()>(1.10 if q.z<.86 else 1.2) and gbv[F[h]].mean()<1.5)
# maggioranza dei vicini
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
for _ in range(6):
    n2=cl.copy()
    for f in bm.faces:
        g=[cl[y.index] for ed in f.edges for y in ed.link_faces if y is not f]
        if len(g)>=2 and sum(x!=cl[f.index] for x in g)>=2: n2[f.index]=1-cl[f.index]
    cl=n2
bm.free()
me.polygons.foreach_set('material_index',cl); print('bordo tri',len(cl),'gambe',cl.sum())
me.uv_layers.new(name='UVMap')
for k in (0,1):
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); o.active_material_index=k; bpy.ops.object.material_slot_select()
    bpy.ops.uv.smart_project(angle_limit=math.radians(82),island_margin=0,area_weight=0,correct_aspect=False,scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0007,rotate=True,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath='/home/user/work/n3d2/v2_basso.blend',compress=True)
uv_=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',uv_); uv_=uv_.reshape(-1,3,2); vv_=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',vv_); vv_=vv_.reshape(-1,3); ff_=np.empty(len(me.polygons)*3,int); me.polygons.foreach_get('vertices',ff_); ff_=ff_.reshape(-1,3)
for k in (0,1):
    m_=cl==k; np.savez(f'/home/user/work/n3d2/raw/basso{k}.npz',v=vv_,f=ff_[m_],u=uv_[m_]); e1=uv_[m_][:,1]-uv_[m_][:,0]; e2=uv_[m_][:,2]-uv_[m_][:,0]; a_=np.linalg.norm(np.cross(vv_[ff_[m_]][:,1]-vv_[ff_[m_]][:,0],vv_[ff_[m_]][:,2]-vv_[ff_[m_]][:,0]),axis=1).sum()/2; b_=abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2; print('bordo uv',k,'area',a_.round(3),'riemp',b_.round(3),'px/m',round(4096*(b_/a_)**.5))
