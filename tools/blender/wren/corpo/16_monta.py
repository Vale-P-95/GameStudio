"""Testa e mani nuove sul corpo: posa trovata per avvicinamento ai punti della testa e delle mani del corpo generato"""
import bpy,numpy as np,math
from scipy.spatial import cKDTree
from mathutils import Matrix
def sim(a,b,w,scala=True,lim=None):
    w=w/w.sum();ca,cb=(a*w[:,None]).sum(0),(b*w[:,None]).sum(0);A,B=a-ca,b-cb;u,s,vt=np.linalg.svd((A*w[:,None]).T@B);D=np.diag([1,1,np.sign(np.linalg.det(vt.T@u.T))]);R=vt.T@D@u.T;k=(s*np.diag(D)).sum()/((A**2).sum(1)*w).sum() if scala else 1.;k=np.clip(k,*lim) if lim else k;return k,R,cb-k*R@ca
def icp(a,b,k,R,t,n=60,taglio=80,lim=None):
    T=cKDTree(b)
    for i in range(n):
        q=k*a@R.T+t;d,j=T.query(q);m=d<=np.percentile(d,taglio);k,R,t=sim(a[m],b[j[m]],np.ones(m.sum()),lim=lim)
    d=T.query(k*a@R.T+t)[0];print('scala',round(k,4),'scarto mm mediana/80%',(np.percentile(d,[50,80])*1000).round(1));return k,R,t
d=np.load('dec.npz');v,f=d['v'].astype(float)*1.7,d['f'];et=np.load('et.npy')
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/vesti.blend')
with bpy.data.libraries.load('/tmp/wren-testa/testa6.blend') as(a,b):b.objects=[x for x in a.objects if x.startswith('wren')]
# occhi: sotto la cornea l'iride non riflette (altrimenti la pupilla diventa lattiginosa), riflesso nitido; pelle senza la piega dipinta (34_piega_occhio.py)
for m_ in bpy.data.materials:
    for n_ in (m_.node_tree.nodes if m_.node_tree else ()):
        if m_.name.startswith('wren_occhio') and n_.type=='BSDF_PRINCIPLED':n_.inputs['Specular IOR Level'].default_value=0
        if m_.name.startswith('wren_cornea') and n_.type=='BSDF_GLOSSY':n_.inputs['Roughness'].default_value=.012;n_.inputs['Color'].default_value=(1,1,1,1)
for i_ in bpy.data.images:
    for v_,q_ in(('T_colore_s.png','T_colore_u.png'),('f_normale.png','f_normale_u.png')):
        if i_.filepath.endswith(v_):i_.filepath='/tmp/wren-testa/'+q_;i_.reload()
testa=[o for o in b.objects if o]
with bpy.data.libraries.load('/tmp/wren-testa/cap16.blend') as(a,b):b.objects=['wren_capelli']
testa+=b.objects
for o in testa:bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
H=next(o for o in testa if o.name=='wren_testa');n=len(H.data.vertices);hv=np.empty(n*3,'f');H.data.vertices.foreach_get('co',hv);hv=hv.reshape(-1,3).astype(float)
bh=v[np.unique(f[et==0])];sel=(hv[:,2]>.36)&~((abs(hv[:,0])<.12)&(hv[:,1]>-.25)&(hv[:,2]<.62)&(hv[:,1]<-.05))
# il volto conta piu' della nuca
fr=hv[:,1]<.1;a_=hv[sel&fr][::3];k0=.215/.63;ha=1.7;k,R,t=icp(a_,bh[bh[:,2]>1.46],k0,np.eye(3),np.array([0,.0,1.7-k0]),taglio=70)
print('testa rotazione',np.degrees(np.arccos((np.trace(R)-1)/2)).round(2));M=Matrix([[*(k*R[i]),t[i]] for i in range(3)]+[[0,0,0,1]])
np.savez('posa_testa.npz',k=k,R=R,t=t)
for o in testa:
    if o.parent:continue
    o.matrix_world=M@o.matrix_world
bpy.context.view_layer.update()
with bpy.data.libraries.load('/tmp/wren-corpo/muv.blend') as(a,b):b.objects=['mano']
mo=b.objects[0];ms=mo.data;n=len(ms.vertices);mv=np.empty(n*3,'f');ms.vertices.foreach_get('co',mv);mv=mv.reshape(-1,3).astype(float)
# collo: dall'orlo della testa scende allargandosi sotto il colletto
import bmesh
hm=H.data;W=np.array(H.matrix_world);bm=bmesh.new();bm.from_mesh(hm);uvl=bm.loops.layers.uv.active;be=[e for e in bm.edges if e.is_boundary and (e.verts[0].co.z+e.verts[1].co.z)<.62];print('orlo collo',len(be),'z',min(e.verts[0].co.z for e in be),max(e.verts[0].co.z for e in be))
nx={}
for e in be:
    l=e.link_loops[0];nx[l.vert.index]=(l.link_loop_next.vert.index,l[uvl].uv[:],l.link_loop_next[uvl].uv[:])
st=next(iter(nx));giro=[st];uvg=[nx[st][1]]
while nx[giro[-1]][0]!=st and len(giro)<999:
    a=giro[-1];giro.append(nx[a][0]);uvg.append(nx[a][2])
bm.verts.ensure_lookup_table();P0=np.array([W[:3,:3]@np.array(bm.verts[i].co)+W[:3,3] for i in giro]);bm.free();c=P0.mean(0);print('giro',len(giro),c.round(3));V_=[P0];r=(P0-c)[:,:2];r_=r/np.linalg.norm(r,axis=1)[:,None]
DZ=(.006,.013,.021,.030,.040,.050,.058)
for dz in DZ:
    q=P0.copy();al=.014*(dz/.058)**1.5;q[:,2]=P0[:,2]+(c[2]-.012-P0[:,2])*min(dz/.058,1)*.7-dz;q[:,0]+=r_[:,0]*al*1.3;q[:,1]+=r_[:,1]*al*.5;V_.append(q)
nn=len(P0);vv=np.concatenate(V_);ff=[(i*nn+j,(i+1)*nn+j,(i+1)*nn+(j+1)%nn,i*nn+(j+1)%nn) for i in range(len(DZ)) for j in range(nn)];mm=bpy.data.meshes.new('wren_collo');mm.from_pydata(vv.tolist(),[],ff);uu=mm.uv_layers.new(name='UV');uvg=np.array(uvg);cu=uvg.mean(0)
# la pelle di sotto riprende quella appena sopra l'orlo
from mathutils.bvhtree import BVHTree;from mathutils import Vector;from mathutils.geometry import barycentric_transform as bar
hm.calc_loop_triangles();HV=[Vector(W[:3,:3]@x+W[:3,3]) for x in hv];TR=[tuple(t.vertices) for t in hm.loop_triangles];LT=[tuple(t.loops) for t in hm.loop_triangles];bv=BVHTree.FromPolygons(HV,TR);hu=hm.uv_layers.active.data;UU=[]
for i in range(len(DZ)+1):
    for j in range(nn):
        p=P0[j].copy();p[2]+=.0015+(0 if i==0 else DZ[i-1])*.8
        if i==0:UU.append(tuple(uvg[j]));continue
        co_,_,ix,_=bv.find_nearest(Vector(p));A=[Vector((*hu[l].uv,0)) for l in LT[ix]];UU.append(tuple(bar(co_,*[HV[z] for z in TR[ix]],*A))[:2])
uu.data.foreach_set('uv',np.array([UU[l.vertex_index] for l in mm.loops],'f').ravel());mm.materials.append(bpy.data.materials['wren_pelle']);mm.shade_smooth();co=bpy.data.objects.new('wren_collo',mm);bpy.context.scene.collection.objects.link(co)
if sum(p.normal.dot(p.center-mm.vertices[0].co*0-__import__('mathutils').Vector(c)) for p in mm.polygons)<0:mm.flip_normals()
for lato,sg in(('dx',-1),('sx',1)):
    a_=mv.copy();a_[:,0]*=-1 if sg==1 else 1
    b_=v[np.unique(f[np.isin(et,[10]+([8] if sg==-1 else []))])];b_=b_[b_[:,0]*sg>0]
    # partenza: dita in giu' lungo la mano, dorso avanti
    q=v[np.unique(f[et==10])];q=q[q[:,0]*sg>0];pol=q[q[:,2]>.93].mean(0);pun=q[q[:,2]<.80].mean(0);z=(pun-pol)/np.linalg.norm(pun-pol);y=np.array([0,1.,0]);y-=(y@z)*z;y/=np.linalg.norm(y);x=np.cross(y,z);R0=np.stack([x,y,z],1);k0=.30
    t0=pol-k0*R0@np.array([0,0,.44]);best=None
    s_=a_[:,2]>(.36 if sg==1 else .15);k,R,t=icp(a_[s_],b_,k0,R0,t0,taglio=85,lim=(.307,.311));w=(k*a_@R.T+t)
    # dentro bracciale e polsini l'avambraccio si stringe
    if sg==1:
        E=np.load('bracciale.npz');ss,g_=E['ss'],np.arange(len(E['ss']));q=w-E['c0'];h=q@E['u0'];kk=np.interp(h,ss,g_);x1=q@E['e1']-np.interp(kk,g_,E['C'][:,0]);x2=q@E['e2']-np.interp(kk,g_,E['C'][:,1]);mar=.0055+np.clip((ss[0]+.012-h)/.03,0,1)*.008;gg=np.hypot(x1/(np.interp(kk,g_,E['Ra'][:,0])-mar),x2/(np.interp(kk,g_,E['Ra'][:,1])-mar));den=(h<ss[-1]+.012)&(gg>1);sf=np.clip((ss[-1]+.012-h)/.012,0,1);z1=1+(1/np.maximum(gg,1)-1)*sf
        w=np.where(den[:,None],w-E['e1']*(x1*(1-z1))[:,None]-E['e2']*(x2*(1-z1))[:,None],w)
    # dentro il polsino: ogni punto resta 4 mm all'interno della stoffa
    gi=bpy.data.objects['w_giacca'];gm=np.array(gi.matrix_world);gv=[Vector(gm[:3,:3]@np.array(x.co)+gm[:3,3]) for x in gi.data.vertices];gb=BVHTree.FromPolygons(gv,[tuple(p.vertices) for p in gi.data.polygons])
    ax=R@np.array([0,0,1.]);zc=np.linspace(-.18,.30,25);cen=np.array([w[abs(a_[:,2]-z)<.03].mean(0) for z in zc]);fatt=np.ones(len(w))
    for i in np.where(a_[:,2]<.30)[0]:
        c_=np.array([np.interp(a_[i,2],zc,cen[:,q]) for q in range(3)]);e=w[i]-c_;e-=(e@ax)*ax;r=np.linalg.norm(e)
        if r<1e-4:continue
        h=gb.ray_cast(Vector(w[i]-e),Vector(e/r),.09)
        if h[0] is not None:fatt[i]=min(1,max(.74,(h[3]-.003)/r))
    E_=np.array([e.vertices[:] for e in ms.edges])
    th_=np.array([np.arctan2(*(lambda e:(e@R[:,0],e@R[:,1]))(w[i]-np.array([np.interp(a_[i,2],zc,cen[:,q]) for q in range(3)]))) for i in range(len(w))])
    low=np.where(a_[:,2]<.36)[0];F0=fatt.copy();PL=np.c_[np.cos(th_)*.10,np.sin(th_)*.10,a_[:,2]*.6]
    for i in low:  # restringimento ampio e continuo, non pieghe
        d2=((PL[low]-PL[i])**2).sum(1);fatt[i]=min(F0[i],1-((1-F0[low])*np.exp(-d2/(2*.055**2))).max())
    for _ in range(12):  # sfuma verso il basso senza mai uscire
        mn=np.ones(len(w));sm=np.zeros(len(w));ct=np.zeros(len(w))
        for a,b in((0,1),(1,0)):np.add.at(sm,E_[:,a],fatt[E_[:,b]]);np.add.at(ct,E_[:,a],1)
        fatt=np.minimum(fatt,sm/np.maximum(ct,1)*.5+fatt*.5)
    for i in np.where(fatt<.999)[0]:
        if a_[i,2]>.32:continue
        c_=np.array([np.interp(a_[i,2],zc,cen[:,q]) for q in range(3)]);e=w[i]-c_;e-=(e@ax)*ax;w[i]-=e*(1-fatt[i])
    print('polsino: ritirati',(fatt<.98).sum(),'minimo',fatt.min().round(2))
    m=ms.copy();m.name='wren_mano_'+lato;m.vertices.foreach_set('co',w.astype('f').ravel())
    if sg==1:m.flip_normals()
    m.update();o=bpy.data.objects.new('wren_mano_'+lato,m);bpy.context.scene.collection.objects.link(o);np.savez(f'posa_mano_{lato}.npz',k=k,R=R,t=t,sg=sg)
    mt=bpy.data.materials.new('wren_mano_'+lato);mt.use_nodes=True;T=mt.node_tree;bs=T.nodes['Principled BSDF'];i=T.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f'/tmp/wren-corpo/M_colore_{lato}_t.png');T.links.new(i.outputs[0],bs.inputs[0]);i=T.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f'/tmp/wren-corpo/M_normale.png' if lato=='dx' else '/tmp/wren-corpo/M_normale_sx.png');i.image.colorspace_settings.name='Non-Color';nm=T.nodes.new('ShaderNodeNormalMap');T.links.new(i.outputs[0],nm.inputs[1]);T.links.new(nm.outputs[0],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.5;bs.inputs['Subsurface Weight'].default_value=.15;bs.inputs['Subsurface Scale'].default_value=.0022;bs.inputs['Subsurface Radius'].default_value=(1,.45,.28);m.materials.clear();m.materials.append(mt)
for o in list(bpy.data.objects):
    if o.name=='mano' or o.name.startswith('w_avambraccio') or o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
bpy.data.materials['wren_pelle'].node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value=.0022
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/wren.blend');print([(o.name,len(o.data.polygons)) for o in bpy.data.objects if o.type=='MESH'])
