"""Collo e nuca: una sola superficie continua dietro un taglio pulito, colore preso dalla pelle vicina."""
import bpy,bmesh,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
bpy.ops.wm.open_mainfile(filepath='testa_nuova.blend'); o=bpy.data.objects['Testa']; me=o.data
with bpy.data.libraries.load('v2_montato.blend') as (a,b): b.objects=['Nuca']
nu=b.objects[0].data; ax=np.array([0,-.035]); Z0,Z1=1.335,1.480; ZT=1.4765
A0=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]); PV=[(p.vertices[:],p.loop_indices[:],p.material_index) for p in me.polygons]; VC=[v.co.copy() for v in me.vertices]; UV0=np.empty(len(me.loops)*2,'f4'); me.uv_layers.active.data.foreach_get('uv',UV0); UV0=UV0.reshape(-1,2)
CN=np.zeros((len(me.vertices),3)); lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); ln=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',ln); np.add.at(CN,lv,ln.reshape(-1,3)); CN/=np.linalg.norm(CN,axis=1)[:,None]+1e-9
def tc(z): # angolo del taglio per quota
    return np.interp(z,[1.33,1.404,1.420,1.434,1.449,1.4765],np.radians([38,38,48,66,86,93]))
def g(t,z): return np.where(np.asarray(z)>ZT,-.05,(abs(np.asarray(t))-tc(z))*.05)
bm=bmesh.new(); bm.from_mesh(me); nl=bm.verts.layers.float_vector.new('nn'); bm.verts.ensure_lookup_table()
for v in bm.verts: v[nl]=Vector(CN[v.index])
ang=lambda c:math.atan2(c[0]-ax[0],-(c[1]-ax[1])); FV={v:float(g(ang(v.co),v.co.z)) if v.co.z<1.52 else -.05 for v in bm.verts}
for e in list(bm.edges):
    a_,b_=e.verts
    if FV[a_]*FV[b_]<0 and a_.co.z<ZT+.004 and b_.co.z<ZT+.004 and abs(FV[a_])<.02 and abs(FV[b_])<.02:
        n0,n1=a_[nl].copy(),b_[nl].copy(); k=FV[a_]/(FV[a_]-FV[b_]); _,n=bmesh.utils.edge_split(e,a_,k); FV[n]=0.; n[nl]=(n0*(1-k)+n1*k)
for f in list(bm.faces):
    z=[v for v in f.verts if FV[v]==0.]
    if len(z)==2 and len(f.verts)>3 and not any(z[1] in e.verts for e in z[0].link_edges):
        try: bmesh.utils.face_split(f,z[0],z[1])
        except ValueError: pass
via=[f for f in bm.faces if max((FV[v] for v in f.verts),key=abs)>0 and f.calc_center_median().z<ZT and abs(ang(f.calc_center_median()))<math.pi]
# l'orecchio non si tocca
via=[f for f in via if not (f.calc_center_median().z>1.462 and math.hypot(f.calc_center_median().x,f.calc_center_median().y+.035)>.070 and abs(ang(f.calc_center_median()))>1.4)]
print('collo tolto',len(via)); bmesh.ops.delete(bm,geom=via,context='FACES'); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
bm.to_mesh(me); bm.free()
NT,NZ=361,146; TH=np.linspace(-np.pi,np.pi,NT); ZZ=np.linspace(Z0,Z1,NZ)
bt=lambda m:BVHTree.FromPolygons([v.co[:] for v in m.vertices],[p.vertices[:] for p in m.polygons]); A,N=bt(me),bt(nu); uvm=me.uv_layers.active.data
px={}
def camp(mi,u,v):
    if mi not in px:
        im=[n.image for n in me.materials[mi].node_tree.nodes if n.type=='TEX_IMAGE' and '_BC' in n.image.name][0]; q=np.empty(im.size[0]*im.size[1]*4,'f4'); im.pixels.foreach_get(q); px[mi]=q.reshape(im.size[1],im.size[0],4)
    q=px[mi]; h,w=q.shape[:2]; i,j=min(h-3,max(2,int(v%1*h))),min(w-3,max(2,int(u%1*w))); return np.median(q[i-2:i+3,j-2:j+3,:3].reshape(-1,3),0)
R=np.zeros((NT,NZ)); K=np.zeros((NT,NZ),bool); CO=np.full((NT,NZ,3),np.nan); C=np.zeros((NT,NZ,3)); KC=K.copy(); GG=g(np.repeat(TH[:,None],NZ,1),np.repeat(ZZ[None],NT,0))
for i,t in enumerate(TH):
    d=Vector((math.sin(t),-math.cos(t),0))
    for j,z in enumerate(ZZ):
        O=Vector((ax[0],ax[1],z))+d*.14
        if GG[i,j]<0:
            h=A.ray_cast(O,-d,.14)
            if h[0] is None: continue
            R[i,j]=.14-h[3]; K[i,j]=True; p=me.polygons[h[2]]; w=poly_3d_calc([me.vertices[k].co for k in p.vertices],h[0]); c=camp(p.material_index,sum(a*uvm[l].uv[0] for a,l in zip(w,p.loop_indices)),sum(a*uvm[l].uv[1] for a,l in zip(w,p.loop_indices)))
            if c@[.3,.59,.11]>.40 and GG[i,j]<-.0006: C[i,j]=c; KC[i,j]=True
        elif abs(t)<math.radians(84) and z<1.45 and (h:=A0.ray_cast(O,-d,.14))[0] is not None and .14-h[3]<.0535:
            R[i,j]=.14-h[3]; K[i,j]=True; vs_,ls_,mi_=PV[h[2]]; w=poly_3d_calc([VC[k] for k in vs_],h[0]); q=np.array(w)@UV0[list(ls_)]; c=camp(mi_,q[0],q[1])
            if c@[.3,.59,.11]>.40: CO[i,j]=c
        elif abs(t)>math.radians(118) and z<1.424:
            h=N.ray_cast(O,-d,.14)
            if h[0] is not None and .14-h[3]<.066: R[i,j]=.14-h[3]-.0010; K[i,j]=True
def push(im,k):
    if min(k.shape)<4: return np.where(k[...,None],im,im[k].mean(0) if k.any() else 0)
    h,w=k.shape; H,W=h//2,w//2; kk=k[:H*2,:W*2].reshape(H,2,W,2); ii=(im*k[...,None])[:H*2,:W*2].reshape(H,2,W,2,-1); c=kk.sum((1,3)); lo=push(ii.sum((1,3))/np.maximum(c,1)[...,None],c>0)
    up=np.repeat(np.repeat(lo,2,0),2,1); up=np.pad(up,((0,h-up.shape[0]),(0,w-up.shape[1]),(0,0)),'edge'); return np.where(k[...,None],im,up)
def riempi(X,k,n):
    Y=push(X,k)
    for _ in range(n):
        p=np.pad(Y,((0,0),(1,1),(0,0)),'edge'); p=np.concatenate([p[-2:-1],p,p[1:2]],0); Y=(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])/4; Y[k]=X[k]
    return Y
# colore del collo: mediana larga dell'originale, cosi' restano le sfumature e spariscono i graffi
import warnings; warnings.simplefilter('ignore'); CF=np.where(KC[...,None],C,CO); wn=6; PP=np.pad(CF,((wn,wn),(wn,wn),(0,0)),constant_values=np.nan)
for i in range(NT):
    if abs(TH[i])>math.radians(80): continue
    for j in range(NZ):
        if GG[i,j]>=0 and not np.isnan(CO[i,j,0]):
            C[i,j]=np.nanmedian(PP[i:i+2*wn+1,j:j+2*wn+1].reshape(-1,3),0); KC[i,j]=True
R1=riempi(R[...,None],K,3000)[...,0]; C1=riempi(C,KC,3000)
# la zona nuova (non quella del volto) si liscia, cosi' lo spigolo tra le due fonti sparisce
fr=GG<0
for _ in range(60):
    p=np.pad(R1,((0,0),(1,1)),'edge'); p=np.concatenate([p[-2:-1],p,p[1:2]],0); q=(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])/4; R1=np.where(fr,R1,q)
print('raggio nuca mm',(R1[::30,60]*1000).round())
P=np.zeros((NT,NZ,3)); RF=R1-.0001-.0010*np.clip(-GG/.0018,0,1)
for i,t in enumerate(TH): P[i,:,0]=RF[i]*math.sin(t); P[i,:,1]=ax[1]-RF[i]*math.cos(t); P[i,:,2]=ZZ
Q=np.zeros_like(P)
for i,t in enumerate(TH): Q[i,:,0]=R1[i]*math.sin(t); Q[i,:,1]=ax[1]-R1[i]*math.cos(t); Q[i,:,2]=ZZ
E=np.concatenate([Q[-2:-1],Q,Q[1:2]],0); du=E[2:]-E[:-2]; dv=np.gradient(Q,axis=1); GN=np.cross(du,dv); GN/=np.linalg.norm(GN,axis=2)[...,None]; GN=GN if GN[180,60]@[0,-1,0]>0 else -GN
idx=lambda c:(int(np.clip(round((ang(c)+np.pi)/(2*np.pi)*(NT-1)),0,NT-1)),int(np.clip(round((c[2]-Z0)/(Z1-Z0)*(NZ-1)),0,NZ-1)))
b2=bmesh.new(); uv=b2.loops.layers.uv.new('UVMap'); VV={}
def vv(i,j):
    k=(i%(NT-1),j)
    if k not in VV: VV[k]=b2.verts.new(P[i,j])
    return VV[k]
for i in range(0,NT-1,2):
    for j in range(0,NZ-2,2):
        if GG[i:i+3,j:j+3].max()<-.0018 or ZZ[j]>ZT-.002: continue
        f=b2.faces.new((vv(i,j),vv(i+2,j),vv(i+2,j+2),vv(i,j+2))); f.smooth=True
        for l,(a_,b_) in zip(f.loops,((i,j),(i+2,j),(i+2,j+2),(i,j+2))): l[uv].uv=(a_/(NT-1)*.996+.002,b_/(NZ-1)*.99+.005)
if (lambda f:f.normal@Vector((f.calc_center_median().x,f.calc_center_median().y+.035,0)))([f.normal_update() or f for f in b2.faces][0])<0: bmesh.ops.reverse_faces(b2,faces=b2.faces)
nm=bpy.data.meshes.new('Nuca2'); b2.to_mesh(nm); n2=bpy.data.objects.new('Nuca2',nm); bpy.context.scene.collection.objects.link(n2)
W,H=724,292; x=np.clip((np.arange(W)/(W-1)-.002)/.996,0,1)*(NT-1); y=np.clip((np.arange(H)/(H-1)-.005)/.99,0,1)*(NZ-1); x0=np.minimum(x.astype(int),NT-2); y0=np.minimum(y.astype(int),NZ-2); fx=(x-x0)[None,:,None]; fy=(y-y0)[:,None,None]; D=C1.transpose(1,0,2)
IM=(D[y0][:,x0]*(1-fx)+D[y0][:,x0+1]*fx)*(1-fy)+(D[y0+1][:,x0]*(1-fx)+D[y0+1][:,x0+1]*fx)*fy
T=bpy.data.images.new('T_Wren_Nuca_BC',W,H); T.pixels.foreach_set(np.dstack([IM,np.ones((H,W))]).astype('f4').ravel()); T.filepath_raw='/home/user/work/n3d2/tex/T_Wren_Nuca_BC.png'; T.file_format='PNG'; T.save()
nm.normals_split_custom_set_from_vertices([GN[idx(v.co)].tolist() for v in nm.vertices])
at=me.attributes['nn']; nn=np.empty(len(me.vertices)*3,'f4'); at.data.foreach_get('vector',nn); nn=nn.reshape(-1,3).astype(float); k=0
for i,v in enumerate(me.vertices):
    if v.co.z<ZT+.002:
        w=float(np.clip(1+g(ang(v.co),v.co.z)/.006,0,1)); q=GN[idx(v.co)]
        if w>0 and q@nn[i]>.4: nn[i]=nn[i]*(1-w)+q*w; k+=1
    nn[i]/=np.linalg.norm(nn[i])+1e-9
me.normals_split_custom_set_from_vertices(nn.tolist()); me.attributes.remove(at); print('normali raccordate',k)
bpy.data.objects.remove(b.objects[0]); bpy.ops.wm.save_as_mainfile(filepath='testa_nuca.blend',compress=True)
