"""Base -> mesh leggera: accessori separati, riduzione a zone, UV testa (4K) e corpo (2K), bake di colore e normali."""
import bpy,bmesh,sys,numpy as np,xatlas,time,os
sys.path.insert(0,'/home/user/work/s')
from seg import *
from scipy.sparse import diags
n=sys.argv[1]; W='/home/user/work/'; t0=time.time()
CF={'pim':dict(testa=.875,mano=.245,acc={'cintura':16903,'alamari':(19447,19389)},viso=(-.03,.88,1.17,.12)),
    'uomo':dict(testa=1.33,mano=.36,acc={'bottoni':(94804,97911,97969,98028)},viso=(-.02,1.36,1.63,.12)),
    'donna':dict(testa=1.42,mano=.285,acc={},viso=(-.02,1.44,1.68,.10))}[n]
o,c,k,e=load(n); N=len(c); A=adj(e,N); A=A+A.T; deg=np.asarray(A.sum(1)).ravel()
r,g,b=k.T;x,y,z=c.T
if n=='pim': m=(b<.62*g)&(r>g*1.15)&(z>.45)&(z<.93)
elif n=='uomo': m=(r>.42)&(b<.45*g)&(r>g*1.05)&(z>.8)&(z<1.4)
else: m=np.zeros(N,bool)
w=m.astype(float)
for _ in range(3): w=(A@w)/deg
l=comps(w>.5,e)
img=o.data.materials[0]
for nd in img.node_tree.nodes:
    if nd.type=='TEX_IMAGE' and 'normal' in nd.image.name: nd.image=bpy.data.images.load(f'{W}raw/{n}_N.png'); nd.image.colorspace_settings.name='Non-Color'; TN=nd
    elif nd.type=='TEX_IMAGE' and 'metallic' not in nd.image.name: nd.image=bpy.data.images.load(f'{W}raw/{n}_BC.png'); TC=nd
def ogg(nome,vmask,keep):
    d=o.copy(); d.data=o.data.copy(); d.name=nome; bpy.context.scene.collection.objects.link(d)
    bm=bmesh.new(); bm.from_mesh(d.data); bm.verts.ensure_lookup_table()
    fs=[f for f in bm.faces if any(vmask[v.index] for v in f.verts)!=keep]
    bmesh.ops.delete(bm,geom=fs,context='FACES'); 
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); return d,bm
allm=np.zeros(N,bool); pezzi=[]
for a,ids in CF['acc'].items():
    mm=np.isin(l,np.atleast_1d(ids))
    for _ in range(2): mm=(A@mm.astype(float))>0
    allm|=mm; d,bm=ogg(n+'_'+a,mm,True); bm.to_mesh(d.data); bm.free(); pezzi.append(d)
if allm.any():
    d,bm=ogg(n+'_corpo',allm,False); uv=bm.loops.layers.uv[0]
    # chiude le aperture con stoffa liscia; niente buchi se l'accessorio si toglie
    be={ed for ed in bm.edges if ed.is_boundary}; quante=0
    while be:
        s=be.pop(); lp=[s.verts[0],s.verts[1]]; 
        while True:
            nx=[ed for ed in lp[-1].link_edges if ed in be]
            if not nx: break
            ed=nx[0]; be.discard(ed); v=ed.other_vert(lp[-1])
            if v is lp[0]: break
            lp.append(v)
        if len(lp)<8 or len(set(lp))!=len(lp): continue
        P=np.array([v.co for v in lp]); u=[q[uv].uv.copy() for v in lp for q in v.link_loops][::3]
        kk=np.array([k[0]]) ; uu=u[len(u)//2]
        # anelli concentrici verso il centro
        cen=P.mean(0); prev=lp; R=6
        lungo=np.ptp(P,0).max()
        try:
            f=bm.faces.new(lp)
        except ValueError: continue
        res=bmesh.ops.triangulate(bm,faces=[f],quad_method='BEAUTY',ngon_method='BEAUTY'); nf=res['faces']
        for q in nf:
            q.smooth=True
            for lo in q.loops: lo[uv].uv=uu
        quante+=1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print(n,'chiusure',quante,'bordi aperti',sum(1 for q in bm.edges if q.is_boundary))
    bm.to_mesh(d.data); bm.free(); corpo=d
else: corpo=o.copy(); corpo.data=o.data.copy(); corpo.name=n+'_corpo'; bpy.context.scene.collection.objects.link(corpo)
alti=[corpo]+pezzi; o.hide_render=True
def dec(ob,zone):
    """zone: lista (maschera(co)->bool, triangoli); l'ultima prende il resto"""
    bpy.context.view_layer.objects.active=ob
    for q in bpy.context.view_layer.objects: q.select_set(q==ob)
    me=ob.data; co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); libero=np.ones(len(co),bool); gs=[]
    for i,(f,t) in enumerate(zone):
        mm=f(co)&libero; libero&=~mm; vg=ob.vertex_groups.new(name=f'z{i}'); vg.add(np.nonzero(mm)[0].tolist(),1,'REPLACE'); gs.append((vg.index,t))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
    for gi,t in gs:
        bpy.ops.mesh.select_all(action='DESELECT'); ob.vertex_groups.active_index=gi; bpy.ops.object.vertex_group_select()
        bm=bmesh.from_edit_mesh(me); q=sum(f.select for f in bm.faces)
        if q>t: bpy.ops.mesh.decimate(ratio=t/q)
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT'); ob.vertex_groups.clear()
    if ob.data.validate(): print('validate',ob.name)
v=CF['viso']; T=CF['testa']; M=CF['mano']
low=[]
for h in alti:
    d=h.copy(); d.data=h.data.copy(); d.name='L_'+h.name; bpy.context.scene.collection.objects.link(d)
    if h is corpo: dec(d,[(lambda c:(c[:,1]<v[0])&(c[:,2]>v[1])&(c[:,2]<v[2])&(abs(c[:,0])<v[3]),7000),(lambda c:c[:,2]>T,7500),(lambda c:(abs(c[:,0])>M)&(c[:,2]<1.05),5000),(lambda c:c[:,2]>-1,13500)])
    else: dec(d,[(lambda c:c[:,2]>-1,2200 if 'cintura' in h.name else 700)])
    low.append(d)
# --- UV
pos=[];fac=[];vb=0;chi=[]
for i,d in enumerate(low):
    me=d.data; p=np.array([q.co[:] for q in me.vertices]); f=np.array([q.vertices[:] for q in me.polygons]); pos.append(p); fac.append(f+vb); vb+=len(p); chi+= [i]*len(f)
P=np.concatenate(pos);F=np.concatenate(fac);chi=np.array(chi)
ee=np.r_[F[:,:2],F[:,1:],F[:,[2,0]]]; AA=adj(np.r_[ee,ee[:,::-1]],len(P)); AA.data[:]=1; S=P.copy(); dg=np.asarray(AA.sum(1)).ravel()
for _ in range(5): S=.5*S+.5*(AA@S)/dg[:,None]
testa=(P[F].mean(1)[:,2]>T)&(chi==0); UV=np.zeros((len(F),3,2))
for mm,res,pad in((testa,4096,10),(~testa,2048,6)):
    idx,f=np.unique(F[mm],return_inverse=True); f=f.reshape(-1,3); at=xatlas.Atlas(); q=S[idx].copy()
    if not mm is testa:   # mani e viso un po' piu' fitti
        pass
    at.add_mesh(q.astype(np.float32),f.astype(np.uint32)); co,po=xatlas.ChartOptions(),xatlas.PackOptions()
    co.max_cost,co.normal_deviation_weight,co.roundness_weight,co.straightness_weight=6.,1.2,.01,3.; co.max_iterations=2; po.resolution,po.padding,po.bilinear=res,pad,True
    at.generate(co,po); _,ff,tt=at[0]; u=tt[ff]*np.array([at.width,at.height])/max(at.width,at.height); UV[mm]=u
    d1,d2=u[:,1]-u[:,0],u[:,2]-u[:,0]; print(n,'UV',res,'isole',at.chart_count,'atlanti',at.atlas_count,'copertura',round(np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()/2,3))
def matb(nome,res):
    m=bpy.data.materials.new(nome); m.use_nodes=True; nt=m.node_tree; ims={}
    for q,r in(('BC',res),('N',2048 if res==4096 else 2048)):
        im=bpy.data.images.new(f'{nome}_{q}',r,r,alpha=False); 
        if q=='N': im.colorspace_settings.name='Non-Color'
        nd=nt.nodes.new('ShaderNodeTexImage'); nd.image=im; ims[q]=nd
    return m,ims
mt,it=matb(f'T_{n}_testa',4096); mc,ic=matb(f'T_{n}_corpo',2048)
s0=0
for i,d in enumerate(low):
    me=d.data; nf=len(me.polygons); me.materials.clear(); me.materials.append(mt); me.materials.append(mc)
    me.polygons.foreach_set('material_index',(~testa[s0:s0+nf]).astype('i'))
    for q in list(me.uv_layers): me.uv_layers.remove(q)
    lay=me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv',UV[s0:s0+nf].ravel().astype('f')); s0+=nf; me.polygons.foreach_set('use_smooth',np.ones(nf,bool)); me.update()
# --- bake
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=1; s.render.bake.use_selected_to_active=True; s.render.bake.margin=0; s.render.bake.cage_extrusion=.006; s.render.bake.max_ray_distance=.02
nt=img.node_tree; bs=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; out=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0]; em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(TC.outputs[0],em.inputs[0])
covT=[]
for q in('BC','N'):
    for im in(it,ic): 
        for nn in(mt,mc): nn.node_tree.nodes.active=(it if nn is mt else ic)[q]
    if q=='BC': nt.links.new(em.outputs[0],out.inputs[0])
    else: nt.links.new(bs.outputs[0],out.inputs[0])
    for i,(h,d) in enumerate(zip(alti,low)):
        for w_ in bpy.context.view_layer.objects: w_.select_set(w_ in(h,d)); 
        for w_ in alti+low: w_.hide_render=w_ not in(h,d)
        bpy.context.view_layer.objects.active=d
        bpy.ops.object.bake(type='EMIT' if q=='BC' else 'NORMAL',use_clear=(i==0),margin=0)
    print(n,q,round(time.time()-t0,1),flush=True)
from PIL import Image
for ims,nm in((it,'testa'),(ic,'corpo')):
    for q,nd in ims.items():
        im=nd.image; w_,h_=im.size; a=np.empty(w_*h_*4,'f'); im.pixels.foreach_get(a); a=a.reshape(h_,w_,4)[::-1,:,:3]
        Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(f'{W}base/{n}_{nm}_{q}_raw.png',compress_level=1)
np.savez(f'{W}base/{n}_mesh.npz',P=P,F=F,UV=UV,testa=testa,chi=chi,nomi=[d.name[2:] for d in low])
print(n,'tri',len(F),{d.name:len(d.data.polygons) for d in low},round(time.time()-t0,1))
