"""Dal vestito 1 (posa grezza) ai pezzi finali: via testa, fazzoletto e mani; giacca e gambe separate, alleggerite, UV nuove."""
import bpy,bmesh,numpy as np,json,math
from mathutils import Vector
d=np.load('raw/v1.npz'); v,f,u=d['v'],d['f'],d['u']; V,inv=np.unique(np.round(v,6),axis=0,return_inverse=True); F=inv.ravel()[f]; nV=len(V)
bpy.ops.wm.read_factory_settings(use_empty=True)
im=bpy.data.images.load('/home/user/work/n3d/raw/v1_BC.png'); A=np.empty(4096*4096*4,'f4'); im.pixels.foreach_get(A); A=A.reshape(4096,4096,4)[...,:3]*255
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
J={k:np.array(p) for k,p in json.load(open('raw/v1_giunti.json')).items()}
# tessuto: ocra della giacca (R-B alto, non rosso) o bordo di cuoio scuro
coll=(c[:,2]>1.304)&(abs(c[:,0])<.10)
rosso=(R/np.maximum(G,1)>1.70); pelle=(R/np.maximum(B,1)<1.80)&(R>88)
tieni=np.ones(len(F))
tieni[coll&(rosso|pelle)]=0; tieni[c[:,2]>1.415]=0
for s,n in ((1,'L'),(-1,'R')):
    a,b=J['DEF-forearm.'+n],J['DEF-hand.'+n]; dr=(b-a)/np.linalg.norm(b-a); t=(c-a)@dr; L=np.linalg.norm(b-a); lat=c[:,0]*s>.28
    rad=np.linalg.norm(c-a-t[:,None]*dr,axis=1); P0=np.stack([c[lat][:,0],t[lat],rad[lat]],1)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-20
    for t0 in np.arange(L-.05,L+.05,.008):
        m=lat&(abs(t-t0)<.004); 
        for nome,mm in (('chiaro ocra',m&(R/np.maximum(B,1)>2.1)),('altro',m&~(R/np.maximum(B,1)>2.1))):
            if 0: print('polso %.3f'%(t0-L),nome,mm.sum(),'raggio',np.percentile(rad[mm],[5,50,95]).round(3),'col',np.median(col[mm],0).round())
    tieni[lat&(t>L-.030)&(R/np.maximum(B,1)<2.1)&(rad<.040)]=0
    tieni[lat&(t>L+.002)&(R/np.maximum(B,1)<2.0)]=0; tieni[lat&(t>L+.019)]=0; tieni[lat&(t>L-.04)&(rad<.0355)]=0; tieni[lat&(t>L-.014)&(rad<.0405)]=0
x=campo(tieni,8)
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
I=isole(bm); print('isole',[len(g) for g in I][:12])
bmesh.ops.delete(bm,geom=[q for g in I[1:] if 1 for q in g],context='FACES')
bmesh.ops.triangulate(bm,faces=bm.faces)
E=[q for q in bm.edges if q.is_boundary]; print('bordo',len(E))
# separa giacca (sopra) e gambe: classe per colore, lisciata
me=bpy.data.meshes.new('Alto'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('Alto',me); bpy.context.scene.collection.objects.link(o)
for p in me.polygons: p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath='v1_alto.blend',compress=True)
exec(open('/home/user/work/n3d/pezzi2.py').read()) if __import__('os').path.exists('/home/user/work/n3d/pezzi2.py') else None
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.show_backface_culling=False; s.render.resolution_x=600; s.render.resolution_y=600
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.clip_start=.001
for i,(cc,az,el,w) in enumerate([((0,0,1.33),0,10,.26),((0,0,1.33),20,55,.26),((0,0,1.33),180,20,.26),((.37,0,.93),60,-20,.2),((-.37,0,.93),-60,-20,.2),((0,0,1.1),0,0,.9)]):
    r=math.radians(az);q=math.radians(el); D=Vector((math.sin(r)*math.cos(q),-math.cos(r)*math.cos(q),math.sin(q))); cam.data.ortho_scale=w; cam.location=Vector(cc)+D*2; cam.rotation_euler=D.to_track_quat('Z','Y').to_euler(); s.render.filepath=f'/home/user/work/n3d/z{i}.png'; bpy.ops.render.render(write_still=True)
