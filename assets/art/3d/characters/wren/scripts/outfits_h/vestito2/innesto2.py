"""Capelli nuovi (tavola) sul volto attuale approvato: il volto non si ridipinge, si sposta e basta."""
import bpy,bmesh,numpy as np,math
from mathutils import Vector,Matrix
bpy.ops.wm.open_mainfile(filepath='testa.blend'); o=bpy.data.objects['Testa']
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
d=np.load('testa_c.npz') if __import__('os').path.exists('testa_c.npz') else None
me=o.data; o.shape_key_clear(); M=o.matrix_world.copy(); me.transform(M); o.matrix_world=Matrix(); o.parent=None; o.modifiers.clear()
# via le isole minuscole di pelle rimaste tra i capelli
def isole(bm):
    seen=set(); out=[]
    for f in bm.faces:
        if f in seen: continue
        st=[f]; seen.add(f); g=[]
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen: seen.add(y); st.append(y)
        out.append(g)
    return sorted(out,key=len,reverse=True)
mi,L,c=d['mi'],d['L'],d['c']; kill=(mi==1)|(mi==5)|((mi==2)&(L<.28))
L0=L[~kill]; C0=d['col'][~kill]; P0=[(c[i]*1.04+np.array([0,-.0194,1.404-1.433*1.04]),me.polygons[int(i)].normal[:],int(mi[i])) for i in np.where(~kill)[0]]; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); cal=(mi==2)&(L<.28)&(c[:,1]>.005)&(c[:,2]>1.455); bm.faces.ensure_lookup_table()
bc_=bmesh.new(); uc=bc_.loops.layers.uv.new('UVMap'); mc_={}
for i_ in np.where(cal)[0]:
    f_=bm.faces[i_]; vs=[]
    for v_ in f_.verts:
        if v_ not in mc_: mc_[v_]=bc_.verts.new(Vector((v_.co.x*.92,v_.co.y*.92-.0194,1.404+(v_.co.z-1.433)*.98)))
        vs.append(mc_[v_])
    n_=bc_.faces.new(vs)
    for a_,b_ in zip(f_.loops,n_.loops): b_[uc].uv=a_[bm.loops.layers.uv.active].uv
cmesh=bpy.data.meshes.new('Calotta'); bc_.to_mesh(cmesh); cal_o=bpy.data.objects.new('Calotta',cmesh); bpy.context.scene.collection.objects.link(cal_o); cmesh.materials.append(me.materials[2])
bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(kill)[0]],context='FACES')
s=1.04; b=Vector((0,-.0194,1.404-1.433*s))
T=Matrix.Translation(b)@Matrix.Scale(s,4); # taglio netto della pelle alle tempie: da li' in poi c'e' il fondo liscio
PX=[(232,-900),(232,395),(285,452),(436,456),(462,350),(480,292),(494,262),(501,240),(506,222),(545,182),(590,161),(625,153),(690,154),(705,160),(745,158),(765,146),(880,149),(905,153),(930,162),(955,176),(978,192),(1001,210),(1005,228),(1018,262),(1046,322),(1072,385),(1098,425),(1225,420),(1268,390),(1268,-900)]
RT=.085; POL=np.array([((-1.9+3.8*x/1499)*RT,1.455+.12*(560-y)/560) for x,y in PX])
def fz(th,z):
    """distanza con segno dalla curva dell'attaccatura: >0 sopra (fondo), <0 sotto (volto)"""
    p=np.stack([np.asarray(th,float)*RT,np.asarray(z,float)],-1); sh=p.shape[:-1]; p=p.reshape(-1,2); dm=np.full(len(p),9.); ins=np.zeros(len(p),bool)
    for i in range(len(POL)):
        a,b_=POL[i],POL[(i+1)%len(POL)]; e=b_-a; t=np.clip(((p-a)@e)/(e@e),0,1); dm=np.minimum(dm,np.linalg.norm(p-a-t[:,None]*e,axis=1))
        cr=(a[1]>p[:,1])!=(b_[1]>p[:,1]); ins^=cr&(p[:,0]<(b_[0]-a[0])*(p[:,1]-a[1])/(b_[1]-a[1]+1e-15)+a[0])
    return np.where(ins,dm,-dm).reshape(sh)
bm.transform(T); bm.verts.ensure_lookup_table(); bm.verts.index_update(); q_=np.array([v.co[:] for v in bm.verts]); fv=fz(np.arctan2(q_[:,0],-(q_[:,1]+.035)),q_[:,2]); fv[q_[:,1]>.02]=-1; fv[abs(fv)<1e-5]=0; FV={v:float(x) for v,x in zip(bm.verts,fv)}
for e in list(bm.edges):
    a_,b_=e.verts
    if abs(FV[a_])<.02 and abs(FV[b_])<.02 and FV[a_]*FV[b_]<0 and any(f.material_index in (2,3) for f in e.link_faces):
        _,nv_=bmesh.utils.edge_split(e,a_,FV[a_]/(FV[a_]-FV[b_])); FV[nv_]=0.
for f in list(bm.faces):
    z0_=[v for v in f.verts if FV[v]==0.]
    if len(z0_)==2 and len(f.verts)>3 and f.material_index in (2,3) and not any(z0_[1] in e.verts for e in z0_[0].link_edges):
        try: bmesh.utils.face_split(f,z0_[0],z0_[1])
        except ValueError: pass
via=[f for f in bm.faces if f.material_index in (2,3) and max((FV[v] for v in f.verts),key=abs)>0]
print('pelle sopra la curva tolta',len(via)); bmesh.ops.delete(bm,geom=via,context='FACES'); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
# riga sulla palpebra: la toppa col materiale dei capelli passa alla pelle, con le UV continue dei vicini
ul=bm.loops.layers.uv.active; AV=[(v.co.copy(),l[ul].uv.copy()) for f in bm.faces if f.material_index==3 for l in f.loops for v in (l.vert,)]
AP=np.array([a[:] for a,_ in AV]); AU=np.array([u[:] for _,u in AV]); nt_=0
for f in bm.faces:
    q=f.calc_center_median(); th_=math.atan2(q.x,-(q.y+.035))
    if f.material_index==2 and .34<th_<.56 and 1.519<q.z<1.531:
        k_=np.argsort(((AP-np.array(q))**2).sum(1))[:120]; X_=np.c_[AP[k_][:,[0,2]]-np.array(q)[[0,2]],np.ones(len(k_))]; K_=np.linalg.lstsq(X_,AU[k_],rcond=None)[0]
        for l in f.loops: l[ul].uv=np.array([l.vert.co.x-q.x,l.vert.co.z-q.z,1])@K_
        f.material_index=3; nt_+=1
print('toppa palpebra',nt_); T=Matrix()
bm.transform(T); bm.to_mesh(me); bm.free()
z=np.load('raw/testa_n.npz'); F,V,col,cn=z['F'],z['V'],z['col'],z['c']; l=col@[.3,.59,.11]
bn=bmesh.new(); hair=(l<.24)&~((cn[:,2]<1.5468)&(abs(cn[:,0])<.070)&(cn[:,1]<-.095)); ids=np.unique(F[hair])
src=bpy.data.objects
import json
with bpy.data.libraries.load('raw/corpo_H.blend') as (a,bb): bb.objects=['Corpo']
co=bb.objects[0]; uvl=co.data.uv_layers[0].data; allc=np.empty(len(co.data.polygons)*3,'f4'); co.data.polygons.foreach_get('center',allc); pid=np.where(allc.reshape(-1,3)[:,2]>1.36)[0]
uv=bn.loops.layers.uv.new('UVMap'); nV=len(V)
fl=l.copy(); fl[(cn[:,2]<1.5468)&(abs(cn[:,0])<.070)&(cn[:,1]<-.095)]=.6; fl=np.clip(fl,.10,.42)
ff=np.zeros(nV); cnt=np.zeros(nV)
for k_ in range(3): np.add.at(ff,F[:,k_],fl); np.add.at(cnt,F[:,k_],1)
ff/=np.maximum(cnt,1); e_=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); dg=np.bincount(e_.ravel(),minlength=nV)
for _ in range(14):
    q_=np.zeros(nV); np.add.at(q_,e_[:,0],ff[e_[:,1]]); np.add.at(q_,e_[:,1],ff[e_[:,0]]); ff=.4*ff+.6*q_/np.maximum(dg,1)
TS=.255; vm={}; em={}
def vv(k):
    if k not in vm: vm[k]=bn.verts.new(V[k])
    return vm[k]
def ev(a,b_):
    k=(min(a,b_),max(a,b_)); 
    if k not in em: t_=np.clip((TS-ff[k[0]])/(ff[k[1]]-ff[k[0]]),.04,.96); em[k]=(bn.verts.new(V[k[0]]*(1-t_)+V[k[1]]*t_),t_)
    return em[k]
hz=np.zeros(len(F),bool)
for i in np.where((ff[F]<TS).any(1))[0]:
    ks=[int(k) for k in F[i]]; p=co.data.polygons[int(pid[i])]; us=[np.array(uvl[q].uv) for q in p.loop_indices]; out=[]
    for j in range(3):
        a_,b_=ks[j],ks[(j+1)%3]; ia,ib=ff[a_]<TS,ff[b_]<TS
        if ia: out.append((vv(a_),us[j]))
        if ia!=ib:
            x_,t_=ev(a_,b_); t_=t_ if a_<b_ else 1-t_; out.append((x_,us[j]*(1-t_)+us[(j+1)%3]*t_))
    if len(out)<3: continue
    try: f=bn.faces.new([q[0] for q in out])
    except ValueError: continue
    hz[i]=ia
    for q,lp in zip(out,f.loops): lp[uv].uv=q[1]
I=isole(bn); print('isole capelli',[len(g) for g in I][:8]); bmesh.ops.delete(bn,geom=[f for g in I[1:] for f in g],context='FACES')
# buchi piccoli dentro la chioma: si chiudono; il bordo grande rientra verso la testa
for _ in range(3):
    dead=[f for f in bn.faces if sum(e.is_boundary for e in f.edges)>=2]
    if dead: bmesh.ops.delete(bn,geom=dead,context='FACES')
orig=set(bn.faces); E=[e for e in bn.edges if e.is_boundary]; bmesh.ops.holes_fill(bn,edges=E,sides=60)
E=[e for e in bn.edges if e.is_boundary]; print('bordo',len(E)); cen=Vector((0,-.03,1.53))
for st in (.007,.012):
    r=bmesh.ops.extrude_edge_only(bn,edges=E); nv=[x for x in r['geom'] if isinstance(x,bmesh.types.BMVert)]; E=[x for x in r['geom'] if isinstance(x,bmesh.types.BMEdge)]
    for v in nv: v.co+=(cen-v.co).normalized()*st
k0=np.where(hair&(abs(l-np.median(l[hair]))<.003)&(cn[:,1]>.03))[0][0]; u0=uvl[co.data.polygons[int(pid[k0])].loop_indices[0]].uv.copy()
for f in bn.faces:
    if f not in orig:
        for lp in f.loops: lp[uv].uv=u0
bmesh.ops.recalc_face_normals(bn,faces=bn.faces); hm=bpy.data.meshes.new('Capelli'); bn.to_mesh(hm); h=bpy.data.objects.new('Capelli',hm); bpy.context.scene.collection.objects.link(h); m=co.data.materials[0]; hm.materials.append(m); m.name='M_WrenLaced_Locks_Hair'
imh=bpy.data.images.load('/home/user/work/n3d2/T_Wren_Chioma_BC.png'); 
for n_ in m.node_tree.nodes:
    if n_.type=='TEX_IMAGE': n_.image=imh
# fondo di pelle sotto i capelli: superficie liscia r(angolo, quota) ricavata dal volto attuale, poco piu' interna
ctr=np.array([0,-.035]); uvm=me.uv_layers.active.data; pts=[];uvp=[]
for n_,(q,nn_,m_) in enumerate(P0):
    q=Vector(q)
    if m_ in (2,3) and 1.455<q.z<1.66 and q.y<.0 and abs(nn_[2])<.75:
        r_=np.array([q.x,q.y])-ctr
        if m_==2 or (abs(q.x)>.055 or q.z>1.555): pts.append((np.arctan2(r_[0],-r_[1]),q.z,np.hypot(*r_),nn_[0]*r_[0]+nn_[1]*r_[1])); uvp.append((m_,None,n_))
pts=np.array(pts); ok=(pts[:,3]>0)&(pts[:,2]<.105); 
# via orecchie: solo punti davanti (angolo < 80 gradi)
ok&=abs(pts[:,0])<1.35; Pt=pts[ok]; U=[uvp[i] for i in np.where(ok)[0]]; print('punti fondo',len(Pt))
g=1 # polinomio pari/dispari in angolo e quota, ai minimi quadrati
def B(th,z): 
    zz=(z-1.54)/.08; return np.stack([th**a*zz**b_ for a in range(5) for b_ in range(4) if a+b_<=5],-1)
C,*_=np.linalg.lstsq(np.vstack([B(Pt[:,0],Pt[:,1]),.3*np.eye(B(np.zeros(1),np.full(1,1.54)).shape[1])*np.r_[0,np.ones(B(np.zeros(1),np.full(1,1.54)).shape[1]-1)][:,None]]),np.r_[Pt[:,2],np.zeros(B(np.zeros(1),np.full(1,1.54)).shape[1])],rcond=None)
print('scarto fondo mm',np.percentile(abs(B(Pt[:,0],Pt[:,1])@C-Pt[:,2])*1000,[50,90]).round(1))
f2=[k for k,x in enumerate(U) if x[0]==2]; Pp=Pt[f2]
from mathutils.bvhtree import BVHTree
bt=bmesh.new(); uv2=bt.loops.layers.uv.new('UVMap'); TH=np.linspace(-1.75,1.75,420); ZZ=np.linspace(1.455,1.625,170); NT,NZ=420,170; FG=fz(np.repeat(TH[:,None],NZ,1),np.repeat(ZZ[None],NT,0)); G=[]
bv0=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons if p.material_index in (2,3) and p.normal.length>0]); idf=[p.index for p in me.polygons if p.material_index in (2,3) and p.normal.length>0]
rp=lambda th,z_: float((B(np.array([np.clip(th,-1.35,1.35)]),np.array([min(z_,1.60)]))@C)[0])
RM=np.array([[rp(th,z_) for z_ in ZZ] for th in TH]); KN=np.zeros(RM.shape,bool)
for i_,th in enumerate(TH):
    for j_,z_ in enumerate(ZZ):
        dx,dy=math.sin(th),-math.cos(th); h_=bv0.ray_cast(Vector((ctr[0]+dx*.16,ctr[1]+dy*.16,z_)),Vector((-dx,-dy,0)),.16)
        if h_[0] is None: continue
        r_=math.hypot(h_[0].x-ctr[0],h_[0].y-ctr[1])
        if FG[i_,j_]<0 and (abs(r_-RM[i_,j_])<.011 or abs(th)>1.15) and (h_[1].x*dx+h_[1].y*dy)>.12: KN[i_,j_]=True; RM[i_,j_]=r_
from math import inf
# l'interno mancante continua la superficie: scarto dal polinomio, diffuso
base0=np.array([[rp(th,z_) for z_ in ZZ] for th in TH]); E0=np.where(KN,RM-base0,0); E1=E0.copy()
for _ in range(1200):
    p_=np.pad(E1,1,'edge'); E1=(p_[2:,1:-1]+p_[:-2,1:-1]+p_[1:-1,2:]+p_[1:-1,:-2])/4*.9995; E1[KN]=E0[KN]
kf=KN.astype(float)
for _ in range(25):
    p_=np.pad(kf,1,'edge'); kf=(p_[2:,1:-1]+p_[:-2,1:-1]+p_[1:-1,2:]+p_[1:-1,:-2]+p_[1:-1,1:-1])/5
RF=base0+E1-.00010-.0012*np.clip(np.where(abs(TH)[:,None]<1.3,-FG/.0018,(kf-.5)*2),0,1)-np.array([.35*max(0,z_-1.585) for z_ in ZZ])[None]
jc=int(np.argmin(abs(ZZ-1.572))); RF[:,jc+1:]=RF[:,jc:jc+1]-.45*(ZZ[jc+1:]-ZZ[jc])[None]
for i_,th in enumerate(TH): G.append([bt.verts.new((ctr[0]+RF[i_,j_]*math.sin(th),ctr[1]-RF[i_,j_]*math.cos(th),z_)) for j_,z_ in enumerate(ZZ)])
G_co=[[tuple(v.co) for v in R_] for R_ in G]; print('fondo noto',KN.mean())
bh=bmesh.new(); bh.from_mesh(h.data); vv_=[]
for f in bh.faces:
    q=f.calc_center_median()
    if q.y<-.05 and abs(q.x)<.062 and 1.535<q.z<1.576:
        t_=math.atan2(q.x,-(q.y-ctr[1])); r_=RF[int(round((t_+1.75)/3.5*419)),int(round((q.z-1.455)/.17*169))]
        if math.hypot(q.x-ctr[0],q.y-ctr[1])<r_+.0022: vv_.append(f)
for f in bh.faces:
    q=f.calc_center_median(); t_=math.atan2(q.x,-(q.y-ctr[1]))
    if 1.10<abs(t_)<1.62 and 1.468<q.z<1.521:
        r_=RF[int(round((t_+1.75)/3.5*419)),int(round((q.z-1.455)/.17*169))]
        if math.hypot(q.x-ctr[0],q.y-ctr[1])<r_+(.0022 if abs(t_)<1.22 else .0045): vv_.append(f)
vv_=list(set(vv_)); print('schegge tolte',len(vv_)); bmesh.ops.delete(bh,geom=vv_,context='FACES')
I_=isole(bh); bmesh.ops.delete(bh,geom=[f for g_ in I_ if len(g_)<400 for f in g_],context='FACES')
for _ in range(4):
    dd=[f for f in bh.faces if sum(e.is_boundary for e in f.edges)>=2]
    if dd: bmesh.ops.delete(bh,geom=dd,context='FACES')
# bordo della frangia: liscio, poi rientra sotto la pelle
be=[e for e in bh.edges if e.is_boundary]; bvs={v for e in be for v in e.verts}; nb={v:[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bvs}; vis={v for v in bvs if v.co.y<.0 and v.co.z>1.46}
for _ in range(14):
    n_={v:v.co*.4+sum((x.co for x in nb[v]),Vector())/len(nb[v])*.6 for v in vis if nb[v]}
    for v,c_ in n_.items(): v.co=c_
ring=vis
for k_ in range(3):
    ring={x.other_vert(v) for v in ring for x in v.link_edges}-bvs; n_={v:v.co*.6+sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges)*.4 for v in ring}
    for v,c_ in n_.items(): v.co=c_
be=[e for e in be if e.is_valid and all(v in vis for v in e.verts)]; uh=bh.loops.layers.uv.active; pr=set(bh.faces)
r=bmesh.ops.extrude_edge_only(bh,edges=be); nv=[x for x in r['geom'] if isinstance(x,bmesh.types.BMVert)]
for v in nv: d_=Vector((ctr[0],ctr[1],v.co.z+.02))-v.co; v.co+=d_.normalized()*.007
for f in bh.faces:
    if f not in pr:
        e_=[l for l in f.loops if any(x in pr for x in l.edge.link_faces)]
        g_=[x for l in e_ for x in l.edge.link_faces if x in pr]
        u_=g_[0].loops[0][uh].uv.copy() if g_ else u0
        for l in f.loops: l[uh].uv=u_
bmesh.ops.recalc_face_normals(bh,faces=bh.faces)
bc2=bmesh.new(); bc2.from_mesh(cal_o.data); bmesh.ops.delete(bc2,geom=[f for f in bc2.faces if abs(math.atan2(f.calc_center_median().x,-(f.calc_center_median().y-ctr[1])))<1.75 and f.calc_center_median().z<1.527],context='FACES'); bc2.to_mesh(cal_o.data); bc2.free(); bh.to_mesh(h.data); bh.free()
for a_ in range(419):
    for b_ in range(169):
        q=[G[a_][b_],G[a_+1][b_],G[a_+1][b_+1],G[a_][b_+1]]; cc=sum((v.co for v in q),Vector())/4
        if FG[a_,b_]<-.0016 and (abs(TH[a_])<1.12 or kf[a_,b_]>.9): continue
        if abs(TH[a_])>1.55 or (abs(TH[a_])>1.12 and cc.z<1.466): continue
        if cc.z>(1.603 if abs(cc.x)<.056 else 1.558 if abs(TH[a_])<.92 else 1.541 if abs(TH[a_])<1.3 else 1.520): continue
        f=bt.faces.new(q)
        for lp in f.loops: lp[uv2].uv=(0,0)
bmesh.ops.delete(bt,geom=[v for v in bt.verts if not v.link_faces],context='VERTS'); bmesh.ops.recalc_face_normals(bt,faces=bt.faces)
tm=bpy.data.meshes.new('Fondo'); bt.to_mesh(tm); t=bpy.data.objects.new('Fondo',tm); bpy.context.scene.collection.objects.link(t); 
# colore del fondo: preso dal volto dove c'e', sfumato dove manca (512x256, coordinate angolo e quota)
nx_,nz_=700,340; acc_=np.zeros((nz_,nx_,3)); wt=np.zeros((nz_,nx_)); fi=lambda th,z_:((th+1.75)/3.5*(nx_-1),(z_-1.455)/.17*(nz_-1))
for k_,x_ in enumerate(U):
    if x_[0] not in (2,3): continue
    cl=C0[x_[2]]
    if cl@[.3,.59,.11]<.46: continue
    a1,b1=fi(Pt[k_,0],Pt[k_,1]); a1,b1=int(a1),int(b1)
    if 0<=a1<nx_ and 0<=b1<nz_: acc_[max(0,b1-2):b1+3,max(0,a1-2):a1+3]+=cl; wt[max(0,b1-2):b1+3,max(0,a1-2):a1+3]+=1
kn=wt>0; im_=np.where(kn[...,None],acc_/np.maximum(wt,1)[...,None],acc_[kn].sum(0)/wt[kn].sum())
from mathutils.bvhtree import BVHTree
px={}
def campione(mi_,u_,v_):
    im=me.materials[mi_].node_tree.nodes; im=[n.image for n in im if n.type=='TEX_IMAGE' and n.image.name.endswith('_BC')][0]
    if im.name not in px: A_=np.empty(im.size[0]*im.size[1]*4,'f4'); im.pixels.foreach_get(A_); px[im.name]=A_.reshape(im.size[1],im.size[0],4)
    A_=px[im.name]; h_,w_=A_.shape[:2]; return A_[min(h_-1,max(0,int(v_*h_))),min(w_-1,max(0,int(u_*w_))),:3]
from mathutils.interpolate import poly_3d_calc
bvv=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]); uvm=me.uv_layers.active.data; kn=np.zeros((nz_,nx_),bool); im_=np.zeros((nz_,nx_,3)); TS_=TH
for j_ in range(nz_):
    z_=1.455+j_/(nz_-1)*.17
    for i_ in range(nx_):
        th=i_/(nx_-1)*3.5-1.75
        if float(fz(th,z_))>-.0008: continue
        dx,dy=math.sin(th),-math.cos(th); gi=(th+1.75)/3.5*419; gj=j_/(nz_-1)*169; g0=G_co[int(round(gi))][int(round(gj))]; rr=math.hypot(g0[0]-ctr[0],g0[1]-ctr[1])
        hit=bvv.ray_cast(Vector((ctr[0]+dx*(rr+.006),ctr[1]+dy*(rr+.006),z_)),Vector((-dx,-dy,0)),.013)
        if hit[0] is None: continue
        p_=me.polygons[hit[2]]
        if p_.material_index not in (2,3): continue
        w_=poly_3d_calc([me.vertices[k].co for k in p_.vertices],hit[0]); u_=sum(w_[k]*uvm[li].uv[0] for k,li in enumerate(p_.loop_indices)); v_=sum(w_[k]*uvm[li].uv[1] for k,li in enumerate(p_.loop_indices)); cl=campione(p_.material_index,u_,v_)
        if cl@np.array([.3,.59,.11])<(.40 if abs(th)<1.2 else .30): continue
        kn[j_,i_]=True; im_[j_,i_]=cl
print('fondo: colori noti',kn.sum()); 
from collections import deque
base_=im_.copy(); 
def push(im,k):
    """riempimento morbido a piramide (interpola i colori noti)"""
    if min(k.shape)<4: 
        m=im[k].mean(0) if k.any() else np.zeros(3); return np.where(k[...,None],im,m)
    h,w=k.shape; H,W_=h//2,w//2; kk=k[:H*2,:W_*2].reshape(H,2,W_,2); ii=(im*k[...,None])[:H*2,:W_*2].reshape(H,2,W_,2,3); c_=kk.sum((1,3)); lo=push(ii.sum((1,3))/np.maximum(c_,1)[...,None],c_>0)
    up=np.repeat(np.repeat(lo,2,0),2,1); up=np.pad(up,((0,h-up.shape[0]),(0,w-up.shape[1]),(0,0)),'edge'); return np.where(k[...,None],im,up)
im_=push(im_,kn)
for _ in range(1500):
    p_=np.pad(im_,((1,1),(1,1),(0,0)),'edge'); im_=(p_[2:,1:-1]+p_[:-2,1:-1]+p_[1:-1,2:]+p_[1:-1,:-2])/4; im_[kn]=base_[kn]
T_=bpy.data.images.new('T_Wren_Tempie_BC',nx_,nz_); T_.pixels.foreach_set(np.dstack([im_,np.ones((nz_,nx_))]).astype('f4').ravel()); T_.filepath_raw='/home/user/work/n3d2/T_Wren_Tempie_BC.png'; T_.file_format='PNG'; T_.save(); T_.pack()
mt=bpy.data.materials.new('M_Tempie'); mt.use_nodes=True; tn=mt.node_tree.nodes.new('ShaderNodeTexImage'); tn.image=T_; mt.node_tree.links.new(tn.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs[0]); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7; mt.node_tree.nodes.active=tn; tm.materials.append(mt)
for p in tm.polygons:
    for li in p.loop_indices:
        q=tm.vertices[tm.loops[li].vertex_index].co; tm.uv_layers[0].data[li].uv=((math.atan2(q.x-ctr[0],-(q.y-ctr[1]))+1.75)/3.5,(q.z-1.455)/.17)
def lato(th,z): return th<-.684 or th>.66+max(0,1.5364-z)/.0439*.24
sk=me.materials[3]; done=set()
for n in sk.node_tree.nodes:
    if n.type!='TEX_IMAGE' or n.image.name in done: continue
    im=n.image; done.add(im.name); w_,h_=im.size; A_=np.empty(w_*h_*4,'f4'); im.pixels.foreach_get(A_); A_=A_.reshape(h_,w_,4); x1=int(.040*w_); y0,y1=int(.05*h_),int(.60*h_); Y,X=np.mgrid[y0:y1,0:x1]
    if '_BC' in im.name:
        z_=np.clip((X/w_-.005)/.027,0,1); t_=np.clip(((Y/h_)-.07)/.48,0,1)*2-1; a1=(t_+1.75)/3.5*(nx_-1); b1=z_*(nz_-1); a0=np.floor(a1).astype(int); b0=np.minimum(np.floor(b1).astype(int),nz_-2); fa=(a1-a0)[...,None]; fb=(b1-b0)[...,None]
        A_[y0:y1,0:x1,:3]=(im_[b0,a0]*(1-fa)+im_[b0,a0+1]*fa)*(1-fb)+(im_[b0+1,a0]*(1-fa)+im_[b0+1,a0+1]*fa)*fb
    else: A_[y0:y1,0:x1,:3]=np.median(A_[int(.80*h_):int(.86*h_),int(.40*w_):int(.52*w_),:3].reshape(-1,3),0)
    A_[y0:y1,0:x1,3]=1; im.pixels.foreach_set(A_.ravel()); im.update(); im.pack()
b2=bmesh.new(); b2.from_mesh(tm); b3=b2.copy(); u2=b2.loops.layers.uv.active; kk=lambda f:(math.atan2(f.calc_center_median().x-ctr[0],-(f.calc_center_median().y-ctr[1])),f.calc_center_median().z)
bmesh.ops.delete(b3,geom=[f for f in b3.faces if not lato(*kk(f))],context='FACES'); bmesh.ops.delete(b2,geom=[f for f in b2.faces if lato(*kk(f))],context='FACES')
for f in b2.faces:
    f.material_index=0
    for l in f.loops: q=l.vert.co; l[u2].uv=(.005+.027*(q.z-1.455)/.17,.07+.48*(math.atan2(q.x-ctr[0],-(q.y-ctr[1]))+1)/2)
b3.to_mesh(tm); fm=bpy.data.meshes.new('Fronte'); b2.to_mesh(fm); fm.materials.append(sk); fr=bpy.data.objects.new('Fronte',fm); bpy.context.scene.collection.objects.link(fr)
fr.data.uv_layers[0].name=me.uv_layers.active.name
print('fronte',len(fm.polygons),'lati',len(tm.polygons))
# normali continue tra volto e fondo
GP=np.array(G_co); du=np.gradient(GP,axis=0); dv=np.gradient(GP,axis=1); GN=np.cross(du,dv); GN/=np.linalg.norm(GN,axis=2)[...,None]; GN=GN if (GN[210,60]@[0,-1,0])>0 else -GN
def ng(q):
    a=(math.atan2(q[0]-ctr[0],-(q[1]-ctr[1]))+1.75)/3.5*419; b=(q[2]-1.455)/.17*169; return GN[int(np.clip(round(a),0,419)),int(np.clip(round(b),0,169))]
for x_ in bpy.context.selected_objects: x_.select_set(False)
for x_ in (fr,o): x_.select_set(True)
bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); me=o.data
for d_,tutto in ((me,False),(tm,True)):
    for p in d_.polygons: p.use_smooth=True
    d_.update(); N_=np.array([v.normal[:] for v in d_.vertices]); Q_=np.array([v.co[:] for v in d_.vertices]); w_=np.clip(1+fz(np.arctan2(Q_[:,0]-ctr[0],-(Q_[:,1]-ctr[1])),Q_[:,2])/.005,0,1); w_[(Q_[:,1]>.0)|(Q_[:,2]<1.457)]=0
    for i_ in np.where(w_>0)[0]:
        g_=ng(Q_[i_]); g_=g_ if tutto or g_@N_[i_]>.3 else N_[i_]; N_[i_]=N_[i_]*(1-w_[i_])+g_*w_[i_]; N_[i_]/=np.linalg.norm(N_[i_])+1e-9
    d_.normals_split_custom_set_from_vertices(N_.tolist())
print('capelli',len(hm.polygons),'viso',len(me.polygons)); bpy.data.objects.remove(co)
for q in (o,h,t,cal_o):
    for p in q.data.polygons: p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath='testa_nuova.blend',compress=True)
S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='FLAT'; sh.color_type='TEXTURE'; sh.show_backface_culling=False; S.view_settings.view_transform='Standard'; S.render.resolution_x=900; S.render.resolution_y=900
w=bpy.data.worlds.new('w'); S.world=w; w.color=(0,.6,0); sh.background_type='WORLD'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=.30
for i,(az,el) in enumerate(((0,0),(35,5),(90,0),(-90,0),(180,0),(20,-35))):
    r=math.radians(az); e=math.radians(el); D=Vector((math.sin(r)*math.cos(e),-math.cos(r)*math.cos(e),math.sin(e))); cam.location=Vector((0,-.04,1.53))+D*3; cam.rotation_euler=D.to_track_quat('Z','Y').to_euler(); S.render.filepath=f'/home/user/work/n3d2/k{i}.png'; bpy.ops.render.render(write_still=True)
