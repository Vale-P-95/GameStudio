"""Dal vestito 1 (posa grezza) ai pezzi finali: via testa, fazzoletto e mani; giacca e gambe separate, alleggerite, UV nuove."""
import bpy,bmesh,numpy as np,json,math
from mathutils import Vector
d=np.load('raw/v2.npz'); v,f,u=d['v'],d['f'],d['u']; V,inv=np.unique(np.round(v,6),axis=0,return_inverse=True); F=inv.ravel()[f]; nV=len(V)
bpy.ops.wm.read_factory_settings(use_empty=True)
im=bpy.data.images.load('/home/user/work/n3d2/raw/v2_BC.png'); A=np.empty(4096*4096*4,'f4'); im.pixels.foreach_get(A); A=A.reshape(4096,4096,4)[...,:3]*255
c=V[F].mean(1); uc=u.mean(1); col=A[np.clip((uc[:,1]*4096).astype(int),0,4095),np.clip((uc[:,0]*4096).astype(int),0,4095)]
R,G,B=col.T
e=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); dg=np.bincount(e.ravel(),minlength=nV)
def campo(fl,n):
    x=np.zeros(nV); k=np.zeros(nV)
    for i in range(3): np.add.at(x,F[:,i],fl); np.add.at(k,F[:,i],1)
    x/=np.maximum(k,1)
    for _ in range(n):
        q=np.zeros(nV); np.add.at(q,e[:,0],x[e[:,1]]); np.add.at(q,e[:,1],x[e[:,0]]); x=.4*x+.6*q/np.maximum(dg,1)
    return x
J={k:np.array(p) for k,p in json.load(open('raw/v2_giunti.json')).items()}
# tessuto: ocra della giacca (R-B alto, non rosso) o bordo di cuoio scuro
rg4=campo(R/np.maximum(G,1),4)[F].mean(1); rg=campo(R/np.maximum(G,1),14)[F].mean(1); lum=R*.3+G*.59+B*.11; c0=np.hypot(c[:,0],c[:,1]-.02)
pelle=(c[:,2]>1.315)&(abs(c[:,0])<.10)&(rg>1.215)
testa=(c[:,2]>1.412)|((c[:,2]>1.372)&(lum<95)&(R>G*1.08))
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-20
tieni=np.ones(len(F)); tieni[pelle|testa]=0
for s,n in ((1,'L'),(-1,'R')):
    a,b=J['DEF-forearm.'+n],J['DEF-hand.'+n]; dr=(b-a)/np.linalg.norm(b-a); t=(c-a)@dr; L=np.linalg.norm(b-a); lat=c[:,0]*s>.24
    rr=np.linalg.norm(c-a-t[:,None]*dr,axis=1); tieni[lat&(t>.070)&(rg4>1.34)&(rr<.0465)]=0; tieni[lat&(t>.088)]=0
petto=(pelle&(c[:,2]<1.392)&~testa).astype(float)
x=campo(tieni,16)
# solo la parte collegata al vestito
def clip(Fi,x,ts):
    bm=bmesh.new(); vm={}; em={}
    def vv(k):
        if k not in vm: vm[k]=bm.verts.new(V[k])
        return vm[k]
    for i in Fi:
        ks=[int(k) for k in F[i]]; out=[]
        for j in range(3):
            a,b=ks[j],ks[(j+1)%3]; ia,ib=x[a]>ts,x[b]>ts
            if ia: out.append(vv(a))
            if ia!=ib:
                k=(min(a,b),max(a,b))
                if k not in em: t=np.clip((ts-x[k[0]])/(x[k[1]]-x[k[0]]),.04,.96); em[k]=bm.verts.new(V[k[0]]*(1-t)+V[k[1]]*t)
                out.append(em[k])
        if len(out)>2:
            try: bm.faces.new(out)
            except ValueError: pass
    return bm
xp=campo(petto,8); bp=clip(np.where((xp[F]>.35).any(1))[0],xp,.35)
bm=clip(np.where((x[F]>.5).any(1))[0],x,.5)
def isole(bm):
    seen=set(); o=[]
    for f0 in bm.faces:
        if f0 in seen: continue
        st=[f0]; seen.add(f0); g=[]
        while st:
            q=st.pop(); g.append(q)
            for ed in q.edges:
                for y in ed.link_faces:
                    if y not in seen: seen.add(y); st.append(y)
        o.append(g)
    return sorted(o,key=len,reverse=True)
Ip=isole(bp); print('petto isole',[len(g) for g in Ip][:8]); bmesh.ops.delete(bp,geom=[q for g in Ip[1:] for q in g],context='FACES'); bmesh.ops.triangulate(bp,faces=bp.faces); mp=bpy.data.meshes.new('Petto'); bp.to_mesh(mp); op=bpy.data.objects.new('Petto',mp); bpy.context.scene.collection.objects.link(op)
for p in mp.polygons: p.use_smooth=True
op.color=(.9,.6,.5,1)
I=isole(bm); print('isole',[len(g) for g in I][:12])
bmesh.ops.delete(bm,geom=[q for g in I[1:] if 1 for q in g],context='FACES')
def anelli(bm):
    E={q for q in bm.edges if q.is_boundary}; o=[]
    while E:
        st=[E.pop()]; g=[]
        while st:
            q=st.pop(); g.append(q)
            for w in q.verts:
                for y in w.link_edges:
                    if y in E: E.discard(y); st.append(y)
        o.append(g)
    return sorted(o,key=len,reverse=True)
def tappa(bm,nmax=260):
    for g in anelli(bm):
        cc=sum((q.verts[0].co for q in g),Vector())/len(g); lu=sum(q.calc_length() for q in g); print('bordo anello',len(g),'lungo',round(lu,3),[round(k,3) for k in cc])
        if lu<.22: bmesh.ops.holes_fill(bm,edges=g,sides=0)
bmesh.ops.triangulate(bm,faces=bm.faces); tappa(bm); bmesh.ops.triangulate(bm,faces=bm.faces)
E=[q for q in bm.edges if q.is_boundary]; print('bordo',len(E))
# separa giacca (sopra) e gambe: classe per colore, lisciata
me=bpy.data.meshes.new('Alto'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('Alto',me); bpy.context.scene.collection.objects.link(o)
for p in me.polygons: p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath='v2_alto.blend',compress=True)
exec(open('/home/user/work/n3d2/pezzi2.py').read()) if __import__('os').path.exists('/home/user/work/n3d2/pezzi2.py') else None
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; mpp=bpy.data.materials.new('p'); mpp.diffuse_color=(.9,.5,.4,1); mp.materials.append(mpp); bpy.data.materials['M_WrenLaced_Gambe'].diffuse_color=(.4,.3,.6,1); sh.show_backface_culling=False; s.render.resolution_x=600; s.render.resolution_y=600
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.clip_start=.001
for i,(cc,az,el,w) in enumerate([((0,0,1.33),0,10,.26),((0,0,1.33),20,55,.26),((0,0,1.33),180,20,.26),((.30,0,1.06),20,-30,.2),((.30,0,1.06),-60,-20,.2),((0,0,1.1),0,0,.9)]):
    r=math.radians(az);q=math.radians(el); D=Vector((math.sin(r)*math.cos(q),-math.cos(r)*math.cos(q),math.sin(q))); cam.data.ortho_scale=w; cam.location=Vector(cc)+D*2; cam.rotation_euler=D.to_track_quat('Z','Y').to_euler(); s.render.filepath=f'/home/user/work/n3d2/z{i}.png'; bpy.ops.render.render(write_still=True)
