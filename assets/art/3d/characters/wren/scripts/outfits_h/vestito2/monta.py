"""File unico del vestito: tutti i pezzi, un'armatura H, materiali con i nomi che il gioco riconosce."""
import bpy,bmesh,numpy as np,math,sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='v2_montato.blend'); col=bpy.context.scene.collection; D=bpy.data.objects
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
    if abs(c.x)<.24 or t<-.140 or c.z>1.2: via.append(f)
bmesh.ops.delete(bm,geom=via,context='FACES')
for v in bm.verts: # polso un filo piu' stretto dentro la manica
    n='L' if v.co.x>0 else 'R'; a,b=H['DEF-forearm.'+n],H['DEF-hand.'+n]; d=(b-a).normalized(); t=(v.co-a).dot(d)-(b-a).length; k=max(0,min(1,(-t-.100)/.03)); p=a+d*(v.co-a).dot(d); v.co=p+(v.co-p)*(1-.12*k)
bm.to_mesh(co.data); bm.free(); co.name='Mani'; print('mani',len(co.data.polygons))
def allegg(o,n):
    k=n/len(o.data.polygons)
    if k<1:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=k; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
allegg(co,34000); allegg(D['Capelli'],62000); bpy.data.objects.remove(D['Nuca']); D['Nuca2'].name='Nuca'; allegg(D['Calotta'],5000); allegg(D['Borsa'],26000); allegg(D['Boccette'],5200)
# ---- petto: gola e scollo, una superficie sola che parte dal collo e scende dentro il colletto, con la tinta (UV) del collo
from mathutils.interpolate import poly_3d_calc
fa=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); bpy.data.objects.remove(D['Petto']); CY=.0; NT,NZ=241,42; TH=np.linspace(-np.pi,np.pi,NT); ZZ=np.linspace(1.394,1.268,NZ)
alb={n:BVHTree.FromPolygons([tuple(v.co) for v in D[n].data.vertices],[tuple(p.vertices) for p in D[n].data.polygons]) for n in ('Testa','Nuca','Vestito')}; dr_=lambda t:Vector((math.sin(t),-math.cos(t),0))
def collo(t,z):
    b=None
    for n in ('Testa','Nuca'):
        h=alb[n].ray_cast(Vector((0,CY,z))+dr_(t)*.135,-dr_(t),.11)
        if h[0] and (b is None or (h[0]-Vector((0,CY,z))).length>b[0]): b=((h[0]-Vector((0,CY,z))).length,n,h[2],h[0])
    return b
r0=np.array([(lambda b:b[0] if b else np.nan)(collo(t,1.388)) for t in TH]); ok_=~np.isnan(r0); r0=np.interp(TH,TH[ok_],r0[ok_])
for _ in range(6): r0=np.convolve(np.r_[r0[-3:-1],r0,r0[1:3]],np.ones(5)/5,'valid')
RR=np.zeros((NZ,NT))
for a,z in enumerate(ZZ):
    for b,t in enumerate(TH):
        g=r0[b]-.0012+10.5*max(0,1.388-z)**2*(.55+.45*math.cos(t)); h=alb['Vestito'].ray_cast(Vector((0,CY,z))+dr_(t)*.03,dr_(t),.2)[0]
        RR[a,b]=min(g,(h-Vector((0,CY,z))).length-.0025) if h else g
for _ in range(24): Q_=RR.copy(); Q_[1:-1]=(RR[:-2]+2*RR[1:-1]+RR[2:])/4; Q_=(np.roll(Q_,1,1)+2*Q_+np.roll(Q_,-1,1))/4; RR=Q_ if _>=6 else np.minimum(RR,Q_)
vs=[(Vector((0,CY,z))+dr_(t)*RR[a,b])[:] for a,z in enumerate(ZZ) for b,t in enumerate(TH)]; fs=[(a*NT+b,(a+1)*NT+b,(a+1)*NT+b+1,a*NT+b+1) for a in range(NZ-1) for b in range(NT-1)]
mp=bpy.data.meshes.new('Petto'); mp.from_pydata(vs,[],fs); pe=bpy.data.objects.new('Petto',mp); col.objects.link(pe); mats=[]; ul=mp.uv_layers.new(name='UVMap')
MNU=bpy.data.materials.new('M_WrenNuca_Face_Head')
def tinta(t,z):
    for dt in (0,.03,-.03,.08,-.08,.15,-.15,.3,-.3):
        b=collo(t+dt,z)
        if b: 
            me_=D[b[1]].data; p=me_.polygons[b[2]]; w=poly_3d_calc([me_.vertices[k].co for k in p.vertices],b[3]); u=sum((me_.uv_layers[0].data[l].uv*x for l,x in zip(p.loop_indices,w)),Vector((0,0))); return (MNU if b[1]=='Nuca' else me_.materials[p.material_index]),u
for a,z in enumerate(ZZ):
    for b,t in enumerate(TH):
        h=alb['Vestito'].ray_cast(Vector((0,CY,z))+dr_(t)*.03,dr_(t),.2)[0]
        if h and (abs(t)>.7 or z<1.296+1.25*abs(h.x)): RR[a,b]=min(RR[a,b],(h-Vector((0,CY,z))).length-.0045)
# tinta: quella del collo appena sopra la giunta, resa continua attorno
px_={}
def colore(q):
    if q[0]==MNU: im=bpy.data.images.load('/home/user/work/n3d2/tex/T_Wren_Nuca_BC.png',check_existing=True)
    else: im=[n.image for n in q[0].node_tree.nodes if n.type=='TEX_IMAGE' and n.image][0]
    if im.name not in px_: a=np.empty(im.size[0]*im.size[1]*4,'f4'); im.pixels.foreach_get(a); px_[im.name]=a.reshape(im.size[1],im.size[0],4)
    a=px_[im.name]; return a[int(q[1].y%1*a.shape[0])%a.shape[0],int(q[1].x%1*a.shape[1])%a.shape[1],:3]
K_=np.array([np.median([colore(tinta(t,z)) for z in (1.3765,1.378,1.3795,1.381)],0) for t in TH]); K0=K_.copy(); w_=np.exp(-(np.arange(-16,17)/6.)**2/2); w_/=w_.sum()
K_=np.stack([np.convolve(np.r_[K_[-17:-1,c],K_[:,c],K_[1:17,c]],w_,'valid') for c in range(3)],1); print('tinta gola',(K_[NT//2]*255).round(),'scarto',(abs(K_-K0).max(0)*255).round())
g=np.ones((128,NT,4),'f4'); q_=np.linspace(0,1,128)[:,None,None]; g[...,:3]=K_[None]*(1-(1-q_)*np.array([.05,.09,.10])); im=bpy.data.images.new('gola',NT,128); im.pixels.foreach_set(g.ravel()); im.filepath_raw='/home/user/work/n3d2/tex/T_Wren_Gola_BC.png'; im.file_format='PNG'; im.save()
for p in mp.polygons:
    p.use_smooth=True
    for l in p.loop_indices: a,b=divmod(mp.loops[l].vertex_index,NT); ul.data[l].uv=((b+.5)/NT,max(.01,min(.99,(ZZ[a]-1.27)/.12)))
for a,z in enumerate(ZZ):
    for b,t in enumerate(TH): mp.vertices[a*NT+b].co=Vector((0,CY,z))+dr_(t)*(RR[a,b]-.0035*float(fa(z,1.3750,1.3820)))
print('petto materiali',[m.name for m in mats])
TP=BVHTree.FromPolygons(vs,fs); spo=0
for n in ('Testa','Nuca'):
    for v in D[n].data.vertices:
        z=v.co.z
        if not 1.30<z<1.3895: continue
        o_=Vector((0,CY,z)); d=v.co-o_; r=d.length; k=float(fa(z,1.3895,1.3765))
        if r<.03 or k<=0: continue
        d/=r; h=TP.ray_cast(o_+d*.01,d,.2)[0]
        if h and abs((h-o_).length-r)<.03: v.co=v.co*(1-k)+(h+d*.0009)*k; spo+=1
for n in ('Testa','Nuca'):  # sotto resta solo la gola nuova
    bm=bmesh.new(); bm.from_mesh(D[n].data); bmesh.ops.bisect_plane(bm,geom=list(bm.faces)+list(bm.edges)+list(bm.verts),plane_co=(0,0,1.3750),plane_no=(0,0,1),dist=1e-6); vv=[f for f in bm.faces if f.calc_center_median().z<1.3750]; bmesh.ops.delete(bm,geom=vv,context='FACES'); bm.to_mesh(D[n].data); bm.free(); print('tolti',n,len(vv))
print('collo appoggiato',spo)
# ---- fodera del colletto: chiude l'interno, dove si vedrebbe il rovescio del gilet
ZF=np.linspace(1.300,1.420,49); HF=np.full((49,NT),np.nan)
for a,z in enumerate(ZF):
    for b,t in enumerate(TH):
        h=alb['Vestito'].ray_cast(Vector((0,CY,z))+dr_(t)*.03,dr_(t),.16)[0]
        if h: HF[a,b]=(h-Vector((0,CY,z))).length
med=np.full_like(HF,np.nan)
for a in range(49):
    for b in range(NT):
        q=HF[max(0,a-1):a+2][:,[(b+k)%(NT-1) for k in range(-3,4)]]; q=q[~np.isnan(q)]
        if len(q)>=8: med[a,b]=np.percentile(q,35)
# i punti senza misura prendono la media dei vicini, se la fodera li circonda
for _ in range(14):
    vuoti=np.isnan(med); nuovo=med.copy()
    for a,b in zip(*np.nonzero(vuoti)):
        q=med[max(0,a-2):a+3][:,[(b+k)%(NT-1) for k in range(-2,3)]]; q=q[~np.isnan(q)]
        if len(q)>=9: nuovo[a,b]=q.mean()
    if np.isnan(nuovo).sum()==vuoti.sum(): break
    med=nuovo
# celle della fodera, senza i dentini sul bordo (apertura 5x5)
cel=np.zeros((48,NT-1),bool)
for a in range(48):
    for b in range(NT-1):
        qs=((a,b),(a,b+1),(a+1,b+1),(a+1,b)); cel[a,b]=not(abs(TH[b])<math.radians(38) or any(np.isnan(med[q]) for q in qs) or np.ptp([med[q] for q in qs])>.05)
def scorri(c,f): return f([np.roll(np.pad(c,((2,2),(0,0)),mode='edge')[2+i:50+i],j,1) for i in range(-2,3) for j in range(-2,3)],axis=0)
cel=scorri(scorri(cel,np.all),np.any)&cel
vf=[];fc=[];ide={}
for a in range(48):
    for b in range(NT-1):
        qs=((a,b),(a,b+1),(a+1,b+1),(a+1,b))
        if not cel[a,b]: continue
        f=[]
        for q in qs:
            if q not in ide: ide[q]=len(vf); vf.append((Vector((0,CY,ZF[q[0]]))+dr_(TH[q[1]])*(np.fmin(med[q],HF[q])-.0014))[:])
            f.append(ide[q])
        fc.append(f)
mf=bpy.data.meshes.new('Fodera'); mf.from_pydata(vf,[],fc); fo=bpy.data.objects.new('Fodera',mf); col.objects.link(fo); inv={v:k for k,v in ide.items()}; ul=mf.uv_layers.new(name='UVMap'); print('fodera',len(fc))
for l in mf.loops: a,b=inv[l.vertex_index]; ul.data[l.index].uv=(b/(NT-1)*4,a/48)
n_=512; yy,xx=np.mgrid[0:n_,0:n_]; rng=np.random.default_rng(3); a_,b_=xx//4,yy//4; par=(a_+b_)%2; wv=np.where(par,np.sin(np.pi*(xx%4+.5)/4),np.sin(np.pi*(yy%4+.5)/4)); fi=rng.random(n_//4)[a_]*par+rng.random(n_//4)[b_]*(1-par); g=np.ones((n_,n_,4),'f4'); g[...,:3]=(np.array([152,134,110])/255)*((.90+.08*wv+.06*(fi-.5))*(.70+.30*yy/n_))[...,None]; im=bpy.data.images.new('fodera',n_,n_); im.pixels.foreach_set(g.ravel()); im.filepath_raw='/home/user/work/n3d2/tex/T_Wren_Fodera_BC.png'; im.file_format='PNG'; im.save()
# ---- scollo a V della camicia, come nella tavola
ve=D['Vestito']; bm=bmesh.new(); bm.from_mesh(ve.data); ZV,PV=1.293,1.25
dentro=lambda c:abs(c.x)<.0248+min(.0047,max(0,c.z-1.323)*.7) and c.y<-.02 and 1.270<c.z<1.352
for s_ in (1,-1):
    fs_=[f for f in bm.faces if dentro(f.calc_center_median())]; ge=set(fs_)|{e for f in fs_ for e in f.edges}|{v for f in fs_ for v in f.verts}
    bmesh.ops.bisect_plane(bm,geom=list(ge),plane_co=(0,0,ZV),plane_no=Vector((-PV*s_,0,1)).normalized(),dist=1e-5)
via=[f for f in bm.faces if dentro(f.calc_center_median()) and f.calc_center_median().z>ZV+PV*abs(f.calc_center_median().x)+1e-5]; bmesh.ops.delete(bm,geom=via,context='FACES'); print('scollo',len(via))
# lembi sottili fra scollo e colletto: stanno vicini alla pelle, il colletto no
def quota(c):
    o_=Vector((0,0,c.z)); d=c-o_; L_=d.length; h=TP.ray_cast(o_+d/L_*.01,d/L_,.25)[0]; return L_-((h-o_).length if h else 0)
le=[f for f in bm.faces for c in (f.calc_center_median(),) if 1.314<c.z<1.352 and abs(c.x)<.038 and c.y<-.05 and quota(c)<.008+(c.z-1.312)*.65]; print('lembi',len(le)); bmesh.ops.delete(bm,geom=le,context='FACES')
# schegge rimaste sciolte
visti=set(); isl=[]
for f0 in bm.faces:
    if f0 in visti: continue
    st=[f0]; visti.add(f0); g_=[]
    while st:
        f=st.pop(); g_.append(f)
        for e in f.edges:
            for h_ in e.link_faces:
                if h_ not in visti: visti.add(h_); st.append(h_)
    isl.append(g_)
isl.sort(key=len,reverse=True); print('isole',[(len(g),tuple(round(x,3) for x in g[0].calc_center_median())) for g in isl[:14]]); bmesh.ops.delete(bm,geom=[f for g in isl[1:] if len(g)<900 for f in g],context='FACES')
eb=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-ZV-PV*abs(v.co.x))<4e-4 and dentro(v.co) for v in e.verts)]
bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(ve.data); bm.free()
# ---- pesi della testa: tutto alla testa, il collo sfuma
def testa(o):
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    for n in ('DEF-head','DEF-neck','DEF-spine.003'): o.vertex_groups.new(name=n)
    f=lambda x,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
    for v in o.data.vertices:
        y=v.co.y+.04; k=f(v.co.z,1.375,1.43) if o.name!='Capelli' else 1; k=max(k,f(-v.co.y,.088,.105)) if v.co.z>1.36 else k; s=(1-k)*(1-f(v.co.z,1.30,1.36))
        for n,w in (('DEF-head',k),('DEF-neck',(1-k-s)),('DEF-spine.003',s)):
            if w>.004: o.vertex_groups[n].add([v.index],w,'REPLACE')
for n in ('Testa','Capelli','Fondo','Calotta','Nuca','Petto'): testa(D[n])
from mathutils.kdtree import KDTree
ve=D['Vestito']; vz=[v for v in ve.data.vertices if v.co.z>1.24]; kd=KDTree(len(vz)); [kd.insert(v.co,i) for i,v in enumerate(vz)]; kd.balance(); fo=D['Fodera']
for g in ve.vertex_groups:
    for o in (fo,D['Petto']):
        if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
def stoffa(p,n=6):
    w={}
    for _,i,d in kd.find_n(p,n):
        k=1/(d+.002)
        for g in vz[i].groups: q=ve.vertex_groups[g.group].name; w[q]=w.get(q,0)+g.weight*k
    t=sum(w.values()); return {q:x/t for q,x in w.items()}
for v in fo.data.vertices:
    for q,x in stoffa(v.co).items():
        if x>.004: fo.vertex_groups[q].add([v.index],x,'REPLACE')
# la gola segue il collo in alto e la camicia in basso
pe=D['Petto']; fa2=lambda x,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
for v in pe.data.vertices:
    k=fa2(v.co.z,1.372,1.330)
    if k<=0: continue
    w={pe.vertex_groups[g.group].name:g.weight*(1-k) for g in v.groups}
    for q,x in stoffa(v.co,24).items(): w[q]=w.get(q,0)+x*k
    for g in [g.group for g in v.groups]: pe.vertex_groups[g].remove([v.index])
    for q,x in w.items():
        if x>.004: pe.vertex_groups[q].add([v.index],x,'REPLACE')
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
t='/home/user/work/n3d2/tex/T_Wren_'; W_='/home/user/work/n3d2/'
for a,b in (('M_WrenLaced','Giacca'),('M_WrenLaced_Gambe','Gambe'),('M_WrenLaced_Cinture','Cinture'),('M_WrenLaced_Borsa','Borsa'),('M_WrenLaced_Boccette','Boccette')): mat(a,f'{t}{b}'+''+'_BC.png',f'{t}{b}_N.png',f'{t}{b}_ORM.png')
pelle=mat('M_WrenLaced_Mani',W_+'tex/T_Wren_Mani_BC.png',ro=.62); chi=mat('M_WrenLaced_Locks_Hair',W_+'tex/T_Wren_Chioma_BC.png',ro=.7); fon=mat('M_WrenTempie_Face_Head',W_+'T_Wren_Tempie_BC.png',ro=.66)
for n,m in (('Mani',pelle),('Capelli',chi),('Fondo',fon)): D[n].data.materials.clear(); D[n].data.materials.append(m); D[n].data.polygons.foreach_set('material_index',[0]*len(D[n].data.polygons))
# capelli e pelle del corpo: UV compatte e texture propria, stessa densita' dell'originale
def ricuoci(obs,nome,size,m):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; nt=m.node_tree; em=nt.nodes.new('ShaderNodeEmission'); uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='VEC'; ti=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; nt.links.new(uv.outputs[0],ti.inputs[0]); nt.links.new(ti.outputs[0],em.inputs[0]); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(em.outputs[0],out.inputs[0])
    for o in D: o.select_set(False)
    for o in obs:
        o.hide_render=False; l=o.data.uv_layers; l[0].name='VEC'; k=l.new(name='UVMap',do_init=True); l.active=k; k.active_render=True; o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012,rotate=True,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    im=bpy.data.images.new(nome,size,size); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; bpy.ops.object.bake(type='EMIT',margin=8); im.filepath_raw=f'/home/user/work/n3d2/tex/{nome}.png'; im.file_format='PNG'; im.save(); nt.nodes.remove(em); nt.nodes.remove(uv); nt.nodes.remove(ti); nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(b.outputs[0],out.inputs[0])
    for o in obs: o.data.uv_layers.remove(o.data.uv_layers['VEC'])
ricuoci([D['Mani']],'T_Wren_Pelle_BC',2048,pelle); ricuoci([D['Capelli']],'T_Wren_Ciocche_BC',4096,chi)
D['Petto'].data.materials.append(mat('M_WrenGola_Face_Head',W_+'tex/T_Wren_Gola_BC.png',ro=.66)); D['Fodera'].data.materials.append(mat('M_WrenLaced_Fodera',W_+'tex/T_Wren_Fodera_BC.png',ro=.9)); nm=mat('M_WrenNuca_Face_Head',W_+'tex/T_Wren_Nuca_BC.png',ro=.66); D['Nuca'].data.materials.clear(); D['Nuca'].data.materials.append(nm)
for o in D:
    if o.type=='MESH': o.data.validate()
for m in D['Testa'].data.materials: print('testa mat',m.name)
P=[D[n] for n in ('Vestito','Cinture','Fibbia','Borsa','Boccette','Mani','Nuca','Petto','Fodera','Testa','Fondo','Calotta','Capelli')]
for o in P:
    for m in list(o.modifiers): o.modifiers.remove(m)
    if o.data.shape_keys: o.shape_key_clear()
    if len(o.data.uv_layers)>1: print('uv',o.name,[u.name for u in o.data.uv_layers])
    o.data.uv_layers[0].name='UVMap'; o.hide_render=False
    for q in o.data.polygons: q.use_smooth=True
    print(o.name,len(o.data.polygons))
import sys; sys.path.insert(0,'/home/user/work/n3d2'); from usura import srotola
for o in P: srotola(o.data); o.data.uv_layers.active_index=0; o.data.uv_layers[0].active_render=True
for o in D: o.select_set(False)
for o in P: o.select_set(True)
bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); w=P[0]; w.name='wren_laced'; w.data.name='wren_laced'; w.data.materials
us={p.material_index for p in w.data.polygons}
for i in reversed(range(len(w.data.materials))):
    if i not in us: w.data.materials.pop(index=i)
x=w.modifiers.new('Armature','ARMATURE'); x.object=arm; w.parent=arm
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
for o in list(D):
    if o not in (w,arm): D.remove(o)
print('TOTALE tri',sum(len(p.vertices)-2 for p in w.data.polygons),[m.name for m in w.data.materials],'senza pesi',sum(not v.groups for v in w.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath='wren_laced.blend',compress=True)
bpy.ops.export_scene.gltf(filepath='wren_outfit_laced.glb',export_animations=False,export_image_format='WEBP',export_image_quality=94,export_tangents=False)
