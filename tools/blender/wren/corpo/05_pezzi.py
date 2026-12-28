"""Dai 300 mila triangoli etichettati ai pezzi di gioco: riduzione, orli infilati, fodera della giacca, farsetto sotto la giacca."""
import bpy,bmesh,numpy as np,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
H=1.70;d=np.load('/tmp/wren-corpo/dec.npz');v,f=d['v'].astype(float)*H,d['f'];et=np.load('/tmp/wren-corpo/et.npy')
N=['pelle_testa','camicia','farsetto','giacca','cintura','braghe','stivali','polsini','avambraccio','bracciale','mano'];sc=bpy.context.scene
cm=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);VN=np.zeros_like(v)
for k in range(3):np.add.at(VN,f[:,k],cm)
VN/=np.linalg.norm(VN,axis=1)[:,None]+1e-12
# --- orli puliti: leviga il confine tra i pezzi spostando i vertici di confine lungo la superficie
import scipy.sparse as sp
E=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1);fi=np.tile(np.arange(len(f)),3);o=np.lexsort((E[:,1],E[:,0]));E,fi=E[o],fi[o];s=(E[1:]==E[:-1]).all(1);e=E[:-1][s];dif=et[fi[:-1][s]]!=et[fi[1:][s]];eb=e[dif];n=len(v)
A=sp.coo_matrix((np.ones(len(eb)*2),(np.r_[eb[:,0],eb[:,1]],np.r_[eb[:,1],eb[:,0]])),(n,n)).tocsr();gr=np.asarray(A.sum(1)).ravel();b=gr>0;L=sp.diags(1/np.maximum(gr,1))@A
for _ in range(14):q=L@v;v[b]+=.5*(q-v)[b]
Ae=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();Le=sp.diags(1/np.maximum(np.asarray(Ae.sum(1)).ravel(),1))@Ae
vic=Le@b.astype(float);vic=np.maximum(vic,Le@(vic>0).astype(float)*.6)
for _ in range(3):q=Le@v;m=(~b)&(vic>0);v[m]+=.4*(q-v)[m]
def ogg(nome,vv,ff):
    us,inv=np.unique(np.asarray(ff).ravel(),return_inverse=True);m=bpy.data.meshes.new(nome);m.from_pydata(np.asarray(vv)[us].tolist(),[],inv.reshape(-1,3).tolist());o=bpy.data.objects.new(nome,m);sc.collection.objects.link(o)
    bm=bmesh.new();bm.from_mesh(m)
    # via le briciole
    vis=set();gruppi=[]
    for x in bm.verts:
        if x in vis:continue
        c=[x];vis.add(x);q=[x]
        while q:
            y=q.pop()
            for k in y.link_edges:
                z=k.other_vert(y)
                if z not in vis:vis.add(z);c.append(z);q.append(z)
        gruppi.append(c)
    mx=max(len(c) for c in gruppi)
    bmesh.ops.delete(bm,geom=[x for c in gruppi if len(c)<mx*.12 for x in c],context='VERTS');bm.to_mesh(m);bm.free();return o
def riduci(o,tri):
    t=len(o.data.polygons);k=o.modifiers.new('d','DECIMATE');k.ratio=min(1,tri/t);k.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='d')
def orlo(o,giri,filtro=None):
    """estrude i bordi liberi: giri=[(avanti,dentro),...] in metri"""
    m=o.data;bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
    for av,de in giri:
        be=[k for k in bm.edges if k.is_boundary and (filtro is None or filtro((k.verts[0].co+k.verts[1].co)/2))]
        if not be:break
        dire={}
        for k in be:
            fa=k.link_faces[0];mid=(k.verts[0].co+k.verts[1].co)/2;t=(k.verts[1].co-k.verts[0].co).normalized();w=fa.normal.cross(t);w=w if w.dot(mid-fa.calc_center_median())>0 else -w
            for x in k.verts:
                a=dire.setdefault(x,[Vector(),Vector()]);a[0]+=w;a[1]+=fa.normal
        r=bmesh.ops.extrude_edge_only(bm,edges=be);nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
        import mathutils;kd=mathutils.kdtree.KDTree(len(dire));lst=list(dire)
        for i,x in enumerate(lst):kd.insert(x.co,i)
        kd.balance();mv=[]
        for x in nv:
            a=dire[lst[kd.find(x.co)[1]]];mv.append((x,a[0].normalized()*av-a[1].normalized()*de))
        for x,q in mv:x.co+=q
        bm.normal_update()
    bmesh.ops.triangulate(bm,faces=[g for g in bm.faces if len(g.verts)>3]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if False else None;bm.to_mesh(m);bm.free()
F=lambda *ns:f[np.isin(et,[N.index(x) for x in ns])]
O={}
for nome,parti,tri in(('giacca',('giacca','polsini'),19000),('farsetto',('farsetto','camicia','cintura'),14500),('braghe',('braghe',),9000),('stivali',('stivali',),14000),('bracciale',('bracciale',),4500),('avambraccio',('avambraccio',),1800)):
    O[nome]=ogg('w_'+nome,v,F(*parti));riduci(O[nome],tri);print(nome,len(O[nome].data.polygons))
# bracciale rifatto: pezzo aperto della tavola 7 avvolto sull'avambraccio, fessura e lacci veri all'interno (dietro, in posa)
from scipy.ndimage import gaussian_filter1d as gf
q=np.array([x.co[:] for x in O['bracciale'].data.vertices]);c0=q.mean(0);u0=np.linalg.svd(q-c0,full_matrices=False)[2][0];u0*=-np.sign(u0[2]);s0=(q-c0)@u0;a0,a1=np.percentile(s0,[1.5,98.5]);NS=22;ss=np.linspace(a0,a1,NS);e1=np.array([.45,-.9,0]);e1-=(e1@u0)*u0;e1/=np.linalg.norm(e1);e2=np.cross(u0,e1);C=[];Ra=[]
for t in ss:
    w=q[np.abs(s0-np.clip(t,a0+.008,a1-.008))<.009]-c0;x1,x2=w@e1,w@e2;C.append([(x1.min()+x1.max())/2,(x2.min()+x2.max())/2]);Ra.append([np.ptp(np.percentile(x1,[4,96]))/2,np.ptp(np.percentile(x2,[4,96]))/2])
C,Ra=gf(np.array(C),4,axis=0,mode='nearest'),gf(np.array(Ra),4,axis=0,mode='nearest')+.0008;np.savez('/tmp/wren-corpo/bracciale.npz',c0=c0,u0=u0,e1=e1,e2=e2,ss=ss,C=C,Ra=Ra);print('raggi mm',(Ra[[0,-1]]*1000).round(1).tolist(),'lungo',(a1-a0)*1000)
def pun(th,s,h=0.):   # th 0..1 attorno, 0 = interno; h = spessore
    k=(s)*(NS-1);c=np.array([np.interp(k,range(NS),C[:,i]) for i in(0,1)]);r=np.array([np.interp(k,range(NS),Ra[:,i]) for i in(0,1)])+h;a=th*2*math.pi;ce=c0+u0*np.interp(k,range(NS),ss);return ce+e1*(c[0]+math.cos(a)*r[0])+e2*(c[1]+math.sin(a)*r[1])
bpy.data.objects.remove(O['bracciale']);vv=[];ff=[];NT=57;gap=.007
for lay,h in((0,.0),(1,-.0028)):
    for i in range(NS):
        for j in range(NT):
            t=gap+(1-2*gap)*j/(NT-1);bo=max(0,1-min(j,NT-1-j)/2.)*.0012;vv.append(pun(t,i/(NS-1),h-bo*(lay==0)+.0009*math.sin(i*1.1+j*.37)*(lay==0)*(0<i<NS-1)))
ix=lambda l,i,j:l*NS*NT+i*NT+j
for i in range(NS-1):
    for j in range(NT-1):a,b_,c_,d_=ix(0,i,j),ix(0,i,j+1),ix(0,i+1,j+1),ix(0,i+1,j);ff+=[(a,b_,c_),(a,c_,d_)];a,b_,c_,d_=[x+NS*NT for x in(a,b_,c_,d_)];ff+=[(a,c_,b_),(a,d_,c_)]
giro=[(0,j) for j in range(NT)]+[(i,NT-1) for i in range(1,NS)]+[(NS-1,j) for j in range(NT-2,-1,-1)]+[(i,0) for i in range(NS-2,0,-1)]
for (i,j),(k,l) in zip(giro,giro[1:]+giro[:1]):a,b_=ix(0,i,j),ix(0,k,l);ff+=[(a,a+NS*NT,b_+NS*NT),(a,b_+NS*NT,b_)]
if np.dot(np.cross(np.array(vv[ff[0][1]])-vv[ff[0][0]],np.array(vv[ff[0][2]])-vv[ff[0][0]]),np.array(vv[0])-c0-u0*ss[0])<0:ff=[(a,c_,b_) for a,b_,c_ in ff]
m=bpy.data.meshes.new('w_bracciale');m.from_pydata([tuple(x) for x in vv],[],ff);o=bpy.data.objects.new('w_bracciale',m);sc.collection.objects.link(o);O['bracciale']=o;m.set_sharp_from_angle(angle=1.0)
fori=[.075,.285,.50,.715,.925];tv=[];tf=[];rl=.0018
for i in range(4):
    for sg in(1,-1):
        P=[];K=9
        for k in range(K):t=k/(K-1);x=(-.058+.116*t)*sg;s_=fori[i]+(fori[i+1]-fori[i])*(.06+.88*t);P.append(Vector(pun(x%1,s_,(.0024+.0018*math.sin(math.pi*t)+(.0012 if sg>0 else 0)*math.exp(-((t-.5)/.16)**2) if 0<k<K-1 else -.0015))))
        for k,p in enumerate(P):
            d=(P[min(k+1,K-1)]-P[max(k-1,0)]).normalized();n1=d.cross(Vector(u0)).normalized();n2=d.cross(n1)
            for z in range(6):tv.append(p+(n1*math.cos(z*math.pi/3)+n2*math.sin(z*math.pi/3))*rl)
            if k:b0=len(tv)-12;tf+=[x for z in range(6) for x in((b0+z,b0+(z+1)%6,b0+6+(z+1)%6),(b0+z,b0+6+(z+1)%6,b0+6+z))]
m=bpy.data.meshes.new('w_lacci');m.from_pydata([tuple(x) for x in tv],[],tf);bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free();o=bpy.data.objects.new('w_lacci',m);sc.collection.objects.link(o);O['lacci']=o
# farsetto sotto la giacca: il busto della giacca, rientrato e liscio
c=v[f].mean(1);g=(et==N.index('giacca'))&(np.abs(c[:,0])<.150);x=np.abs(c[:,0]);g&=~((x>.112+np.clip((c[:,2]-1.20)*.35,0,.07))&(c[:,2]<1.36))
VI=v-VN*.0085
for _ in range(60):VI=VI+.5*(Le@VI-VI)
VI=VI-VN*.003
sotto=ogg('w_farsetto_sotto',VI,f[g]);riduci(sotto,3500);print('sotto',len(sotto.data.polygons));O['sotto']=sotto
def infila(o,giri):
    """allunga i bordi liberi: giri = funzioni punto -> spostamento"""
    m=o.data;bm=bmesh.new();bm.from_mesh(m)
    for g in giri:
        be=[k for k in bm.edges if k.is_boundary and g((k.verts[0].co+k.verts[1].co)/2).length>1e-6]
        if not be:continue
        r=bmesh.ops.extrude_edge_only(bm,edges=be)
        for x in r['geom']:
            if isinstance(x,bmesh.types.BMVert):q=g(x.co);x.co+=q
    bmesh.ops.triangulate(bm,faces=[g for g in bm.faces if len(g.verts)>3]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(m);bm.free()
def verso(p,a,b,dentro,lungo):   # verso l'asse a-b e lungo l'asse
    a,b=Vector(a),Vector(b);u=(b-a).normalized();c=a+u*(p-a).dot(u);r=c-p;return r.normalized()*min(dentro,r.length*.8)+u*lungo
def gambe(p,de,lu):
    if p.z>.80:return verso(p,(p.x*.35,-.005,0),(p.x*.35,-.005,1),de,lu)
    sg=1 if p.x>0 else -1;return verso(p,(.115*sg,.012,0),(.115*sg,.012,1),de,-lu)
infila(O['braghe'],[lambda p:gambe(p,.011,.004),lambda p:gambe(p,.002,.03)])
infila(O['farsetto'],[lambda p:verso(p,(p.x*.4,.02,0),(p.x*.4,.02,1),.010 if p.z>1.02 else .006,0 if p.z>1.02 else .006)])
def sti(p,de,lu):sg=1 if p.x>0 else -1;return verso(p,(.118*sg,.012,0),(.118*sg,.012,1),de,-lu) if p.z>.25 else Vector()
infila(O['stivali'],[lambda p:sti(p,.006,0),lambda p:sti(p,.001,.02)])
def br(p,de,lu):   # asse dell'avambraccio, gomito -> polso
    sg=1 if p.x>0 else -1;a,b=Vector((.262*sg,.02,1.135)),Vector((.372*sg,-.012,.945));su=(p-a).dot((b-a).normalized())<(b-a).length*.5;return verso(p,a,b,de,-lu if su else lu)
infila(O['avambraccio'],[lambda p:br(p,.004,.004),lambda p:br(p,.001,.03)])
o=O['avambraccio'];m=o.data.copy();m.name='w_avambraccio_sx';bm=bmesh.new();bm.from_mesh(m)
for x in bm.verts:x.co.x*=-1
bmesh.ops.reverse_faces(bm,faces=bm.faces)
from mathutils.bvhtree import BVHTree
T_=BVHTree.FromPolygons([tuple(x) for x in vv[:NS*NT]],[f_ for f_ in ff if max(f_)<NS*NT])
for x in bm.verts:   # resta 3 mm sotto il cuoio
    q_=np.array(x.co)-c0;t=np.clip(q_@u0,ss[0],ss[-1]);k=(t-ss[0])/(ss[-1]-ss[0])*(NS-1);w=q_-(q_@u0)*u0;x1,x2=w@e1-np.interp(k,range(NS),C[:,0]),w@e2-np.interp(k,range(NS),C[:,1]);r1,r2=np.interp(k,range(NS),Ra[:,0])-.0065,np.interp(k,range(NS),Ra[:,1])-.0065;g=math.hypot(x1/r1,x2/r2)
    if ss[0]-.03<q_@u0<ss[-1]+.004 and g>1:x.co=Vector(c0+u0*(q_@u0)+e1*(np.interp(k,range(NS),C[:,0])+x1/g)+e2*(np.interp(k,range(NS),C[:,1])+x2/g))
bm.to_mesh(m);bm.free();o=bpy.data.objects.new('w_avambraccio_sx',m);sc.collection.objects.link(o);O['avambraccio_sx']=o
import sys;sys.path.insert(0,'/tmp/wren-corpo');import colletto;O.update(colletto.costruisci(O['farsetto'],O['sotto'],O['giacca']))
# giacca: spessore e fodera
o=O['giacca'];k=o.modifiers.new('s','SOLIDIFY');k.thickness=.0028;k.offset=-1;k.use_rim=True;k.use_even_offset=False;bpy.context.view_layer.objects.active=o
nf0=len(o.data.polygons);bpy.ops.object.modifier_apply(modifier='s')
a=o.data.attributes.new('fodera','INT','FACE');a.data.foreach_set('value',[int(i>=nf0) for i in range(len(o.data.polygons))])
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=[g for g in bm.faces if len(g.verts)>3]);bm.to_mesh(o.data);bm.free()
for k,o in O.items():o.data.shade_smooth();print(k,len(o.data.polygons),end=' ')
print('TOTALE',sum(len(o.data.polygons) for o in O.values()));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/pezzi.blend')
