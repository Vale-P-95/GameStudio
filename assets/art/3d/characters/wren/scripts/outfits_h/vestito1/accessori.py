"""Fazzoletto annodato, cintura, tracolla; borsa e boccette al loro posto; nuca dal corpo. Tutto nella posa di riposo di H."""
import bpy,bmesh,numpy as np,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='v1_vestito.blend'); ob=bpy.data.objects['Vestito']; me=ob.data; col=bpy.context.scene.collection
names=[g.name for g in ob.vertex_groups]; W=np.zeros((len(me.vertices),len(names)))
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
V=np.array([v.co[:] for v in me.vertices]); F=np.array([p.vertices[:] for p in me.polygons]); arm=W[:,[i for i,n in enumerate(names) if any(k in n for k in('upper_arm','forearm','hand','f_','thumb'))]].sum(1)
Fb=np.array([f for f in F if arm[f].max()<.45]); Tb=BVHTree.FromPolygons([tuple(p) for p in V],Fb.tolist()); Tall=BVHTree.FromPolygons([tuple(p) for p in V],F.tolist())
def mesh(nome,vs,fs,uv,mat):
    m=bpy.data.meshes.new(nome); m.from_pydata([tuple(p) for p in vs],[],fs); o=bpy.data.objects.new(nome,m); col.objects.link(o); l=m.uv_layers.new(name='UVMap')
    for p in m.polygons:
        p.use_smooth=True
        for li,k in zip(p.loop_indices,uv[p.index]): l.data[li].uv=k
    m.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); return o
def griglia(P,r,chiu_u=False,chiu_v=True):
    """P[nu,nv,3] -> facce e uv nel rettangolo r=(u0,v0,u1,v1)"""
    nu,nv=P.shape[:2]; fs=[];uv=[]
    for i in range(nu if chiu_u else nu-1):
        for j in range(nv if chiu_v else nv-1):
            fs.append((i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv)); q=lambda a,b:(r[0]+(r[2]-r[0])*a/(nu if chiu_u else nu-1),r[1]+(r[3]-r[1])*b/(nv if chiu_v else nv-1)); uv.append((q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)))
    return P.reshape(-1,3),fs,uv
def pesa(o,fn):
    for n in names: o.vertex_groups.new(name=n)
    for v in o.data.vertices:
        for n,w in fn(np.array(v.co)).items():
            if w>.004: o.vertex_groups[n].add([v.index],float(w),'REPLACE')
def vicino(p):
    _,_,i,_=Tb.find_nearest(Vector(p)); w=W[Fb[i]].mean(0); d={names[k]:w[k] for k in np.argsort(-w)[:4] if w[k]>.01}; s=sum(d.values()); return {k:x/s for k,x in d.items()}
fasc=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- fazzoletto
nu,nv=220,56; th=np.linspace(-np.pi,np.pi,nu,endpoint=False); ph=np.linspace(0,2*np.pi,nv,endpoint=False); R=np.zeros((nu,nv,3))
def cen(t): f=((1+np.cos(t))/2)**2; g=((1-np.cos(t))/2)**2; return np.stack([.0560*np.sin(t),-.034-.066*np.cos(t)-.026*f-.006*g,1.388-.040*f+.014*g],-1)
C=cen(th); D=np.gradient(cen(np.linspace(-np.pi-.01,np.pi+.01,nu+2)),axis=0)[1:-1]; D/=np.linalg.norm(D,axis=1)[:,None]
for i,t in enumerate(th):
    out=np.array([C[i,0],C[i,1]+.030,0]); out-=D[i]*(out@D[i]); out/=np.linalg.norm(out); up=np.cross(out,D[i]); up*=np.sign(up[2]); st=1-.55*np.exp(-(t/.17)**2)  # si stringe al nodo
    f=.13*np.cos(5*ph+2.4*t+.6*np.sin(3*t))+.07*np.cos(9*ph-3.1*t+1)+.05*np.cos(3*ph+5*t); f=np.sign(f)*np.abs(f)**.85
    ret=1-.42*((1-np.cos(t))/2)**2; a,b=ret*.0215*st*(1+.10*np.sin(4*t+1)),ret*.0112*(.65+.35*st)*(1+.12*np.sin(5*t)); R[i]=C[i]+np.outer(np.cos(ph)*b*(1+f),out)+np.outer(np.sin(ph)*a*(1+f),up)
parti=[griglia(R,(0,.55,1,1),True)]
# nodo
n1,n2=64,56; a=np.linspace(0,np.pi,n1); b=np.linspace(0,2*np.pi,n2,endpoint=False); K=np.zeros((n1,n2,3)); kc=np.array([0,-.139,1.341])
for i,x in enumerate(a):
    for j,y in enumerate(b):
        d=np.array([np.sin(x)*np.cos(y),-np.sin(x)*np.sin(y),np.cos(x)]); r=1+.10*np.cos(6*d[2]*1.6+2.2*d[0]+.5)+.05*np.cos(11*d[0]+3*d[2]); sx=.0165*(1-.18*np.cos(np.pi*d[2])*0+.10*abs(d[2])); K[i,j]=kc+d*np.array([.0190*(1-.22*d[2]),.0150,.0180])*(1+.085*np.cos(7*d[0]+2.6*np.sin(2.2*d[2])+.6)+.05*np.cos(4.4*d[2]+3*d[0]))
parti.append(griglia(K,(0,.28,.24,.54)))
# code
for s,(ang,lu,x0) in enumerate(((-38,.054,-.35),(24,.062,.45))):
    n1,n2=48,48; T=np.zeros((n1,n2,3)); d=np.array([math.sin(math.radians(ang)),0,-math.cos(math.radians(ang))]); lat=np.array([d[2],0,-d[0]])*-1
    for i in range(n1):
        t=i/(n1-1); wd=.0060+.0105*fasc(t,0,.8)
        if i==0: ym=min([(Tb.ray_cast(Vector((kc[0]+d[0]*lu*q_+lat[0]*w_,-.4,kc[2]-.008+d[2]*lu*q_+lat[2]*w_)),Vector((0,1,0)))[0] or Vector((0,-.15,0))).y for q_ in np.linspace(.3,1,9) for w_ in (-.015,0,.015)])
        for j in range(n2):
            y=2*np.pi*j/n2; c,sn=np.cos(y),np.sin(y); lat_=np.sign(c)*abs(c)**.8; tip=lu*(t*(1-.13*(1-lat_*np.sign(ang))*fasc(t,.6,1))); p=kc+np.array([ang*.00014,-.002,-.008])+d*tip+lat*lat_*wd*(1-.9*fasc(t,.985,1)*0)
            on=.0034*np.cos(lat_*5.2+x0*4)*fasc(t,.05,.5)+.0018*np.cos(lat_*9+7*t); q=.0016*sn*(1-.6*fasc(t,.96,1))
            base=(kc[1]-.008)*(1-fasc(t,0,.55))+(ym-.0065)*fasc(t,0,.55); T[i,j]=[p[0],base+on+q,p[2]]
    parti.append(griglia(T,(.26+.24*s,.02,.49+.24*s,.54)))
vs=[];fs=[];uv=[];n=0
for p,f,u in parti: vs+=p.tolist(); fs+=[tuple(k+n for k in q) for q in f]; uv+=u; n+=len(p)
faz=mesh('Fazzoletto',vs,fs,uv,'M_WrenDefault_Fazzoletto'); pesa(faz,lambda p:{'DEF-spine.003':1-.45*fasc(p[2],1.36,1.41),'DEF-neck':.45*fasc(p[2],1.36,1.41)})
# ---- nuca dal corpo
with bpy.data.libraries.load('raw/corpo_H.blend') as (x,c): c.objects=['Corpo']
co=c.objects[0]; col.objects.link(co)
for m in list(co.modifiers): co.modifiers.remove(m)
co.parent=None; nu_=co.copy(); nu_.data=co.data.copy(); nu_.name='Nuca'; col.objects.link(nu_); z=np.load('raw/testa_n.npz')
bm=bmesh.new(); bm.from_mesh(nu_.data); bm.faces.ensure_lookup_table(); L=z['col']@[.3,.59,.11]; scuri={tuple(np.round(q,5)) for q,l in zip(z['c'],L) if l<.30}
via=[f for f in bm.faces if not(1.325<f.calc_center_median().z<1.475 and abs(f.calc_center_median().x)<.062 and f.calc_center_median().y>(-.075 if f.calc_center_median().z<1.415 else -.030)) or f.calc_center_median().y<-.02 and tuple(np.round(np.array(f.calc_center_median(),'f4'),5)) in scuri]; bmesh.ops.delete(bm,geom=via,context='FACES')
for v in bm.verts: 
    k=1-(.0022 if v.co.y<.0 else .0008)/max(1e-3,math.hypot(v.co.x,v.co.y+.03)); v.co.x*=k; v.co.y=-.03+(v.co.y+.03)*k
print('nuca',len(bm.faces)); bm.to_mesh(nu_.data); bm.free()
# ---- anello che segue la giacca in un piano
def anello(c,e1,e2,n,off,extra=None):
    r=[]
    for t in np.linspace(0,2*np.pi,n,endpoint=False):
        d=Vector(e1*math.cos(t)+e2*math.sin(t)); o=Vector(c)+d*.6; best=0; h=Tb.ray_cast(o,-d,.6)[0]
        r.append((h-Vector(c)).length if h else 0)
    r=np.array(r); t=np.linspace(0,2*np.pi,n,endpoint=False); ok=r>.01; r=np.interp(np.arange(n),np.where(ok)[0],r[ok],period=n); P=np.stack([r*np.cos(t),r*np.sin(t)],1)
    from mathutils.geometry import convex_hull_2d
    P=np.vstack([P,extra]) if extra is not None else P; H=P[convex_hull_2d([Vector(p) for p in P])]; q=[]   # pelle tesa: guscio convesso
    for a in t:
        d=np.array([math.cos(a),math.sin(a)]); m=0
        for i in range(len(H)):
            p1,p2=H[i],H[(i+1)%len(H)]; M=np.array([d,p1-p2]).T
            if abs(np.linalg.det(M))<1e-12: continue
            s,u=np.linalg.solve(M,p1)
            if s>0 and -1e-6<=u<=1+1e-6: m=max(m,s)
        q.append(m)
    q=np.array(q)
    for _ in range(4): q=np.maximum(q,(np.roll(q,1)+np.roll(q,-1))/2)
    return np.array(c)+np.outer((q+off)*np.cos(t),e1)+np.outer((q+off)*np.sin(t),e2)
def fascia(L,nrm,lar,sp,r,chiuso=True,conf=0):
    """nastro di cuoio con bordi smussati lungo la linea L"""
    n=len(L); T=np.roll(L,-1,0)-np.roll(L,1,0) if chiuso else np.gradient(L,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; sec=[]
    k=lar/2; b=sp*.35
    for x,y in ((-k,0),(-k,sp-b),(-k+b*.4,sp-b*.4),(-k+b,sp),(-k*.72,sp*1.0),(0,sp*1.08),(k*.72,sp),(k-b,sp),(k-b*.4,sp-b*.4),(k,sp-b),(k,0)): sec.append((x,y))
    P=np.zeros((n,len(sec),3))
    for i in range(n):
        nn=nrm(L[i]); nn=nn-T[i]*(nn@T[i]); nn/=np.linalg.norm(nn); w=np.cross(T[i],nn)
        for j,(x,y) in enumerate(sec): P[i,j]=L[i]+w*x+nn*y
    return griglia(P,r,chiuso)
cz=.984; e1,e2=np.array([1.,0,0]),np.array([0,1.,0]); c0=np.array([0,-.02,cz]); A=anello(c0,e1,e2,200,.0012); parti=[fascia(A,lambda p:(p-c0)*[1,1,0],.030,.0036,(0,.70,1,.80))]
# coda della cintura e fibbia davanti, a sinistra del centro
def scat(c,u,v,n,a,b,h,r): # blocchetto smussato
    P=[]
    for z_,k in ((0,1),(h*.7,1),(h,.90)):
        ring=[]
        for t in np.linspace(0,2*np.pi,28,endpoint=False):
            x,y=math.cos(t),math.sin(t); m=(abs(x)**6+abs(y)**6)**(-1/6); ring.append(c+u*a*k*x*m+v*b*k*y*m+n*z_)
        P.append(ring)
    P.append([c+n*h]*28); return griglia(np.array(P),r,False)
i0=np.argmin(np.linalg.norm(A-[.045,-.2,cz],axis=1)); nf=(A[i0]-c0)*[1,1,0]; nf/=np.linalg.norm(nf); tf=np.cross([0,0,1.],nf); up=np.array([0,0,1.])
def telaio(c,u,v,n,a,b,g,h,r):
    P=[]
    for t in np.linspace(0,2*np.pi,48,endpoint=False):
        x,y=math.cos(t),math.sin(t); m=(abs(x)**5+abs(y)**5)**(-1/5); p=c+u*a*x*m+v*b*y*m; d=u*x*m+v*y*m; d/=np.linalg.norm(d); P.append([p+d*g*math.cos(q)+n*(h+g*math.sin(q)) for q in np.linspace(0,2*np.pi,10,endpoint=False)])
    return griglia(np.array(P),r,True)
fib=[telaio(A[i0]+nf*.0036,tf,up,nf,.0165,.0205,.0023,.0022,(0,0,1,.45)), scat(A[i0]+nf*.0052+tf*.001,tf,up,nf,.0165,.0016,.0024,(0,.46,1,.56))]
parti.append(scat(A[(i0+9)%200]+nf*.0030,tf,up,nf,.0045,.0185,.0030,(.0,.60,.2,.68)))
# tracolla: piano dalla spalla destra al fianco sinistro
S=np.array([-.088,.0,1.345]); Hh=np.array([.226,.0,.957]); d=(Hh-S)/np.linalg.norm(Hh-S); mc=(S+Hh)/2; B=anello(mc,d,np.array([0,1.,0]),260,.0030,np.array([[(Hh-mc)@d,-.092],[(Hh-mc)@d,.078]]))
nr=np.cross(d,[0,1.,0]); parti.append(fascia(B,lambda p:(p-mc)-nr*((p-mc)@nr),.024,.0034,(0,.82,1,.92)))
cuoio=[];vs=[];fs=[];uv=[];n=0
for p,f,u in parti: vs+=p.tolist(); fs+=[tuple(k+n for k in q) for q in f]; uv+=u; n+=len(p)
cin=mesh('Cinture',vs,fs,uv,'M_WrenDefault_Cinture'); 
# pesi per anello: ogni sezione del cuoio segue la stoffa sotto, resi continui lungo il nastro
from mathutils.kdtree import KDTree
_u=np.unique(Fb); kd=KDTree(len(_u)); [kd.insert(V[i],int(i)) for i in _u]; kd.balance()
def pesi_anello(L,sig):
    M=[]
    for p in L:
        q=Tb.find_nearest(Vector(p))[0]; h=kd.find_range(q,.014) or [kd.find(q)]; g=np.array([math.exp(-(x[2]/.007)**2) for x in h]); M.append((W[[x[1] for x in h]]*g[:,None]).sum(0)/g.sum())
    M=np.array(M); st=np.linalg.norm(np.roll(L,-1,0)-L,axis=1).mean(); k=int(3*sig/st)+1; g=np.exp(-(np.arange(-k,k+1)*st/sig)**2/2); g/=g.sum()
    M=sum(np.roll(M,j,0)*g[j+k] for j in range(-k,k+1)); return M/M.sum(1)[:,None]
def diz(w):
    w=np.where(w>=np.sort(w)[-4],w,0); w=w/w.sum(); return {names[k]:w[k] for k in np.nonzero(w>.004)[0]}
PA=pesi_anello(A,.018); PB=pesi_anello(B,.022); hip=np.eye(len(names))[names.index('DEF-hips')]
for i,p in enumerate(B):
    k=fasc(p[2],1.03,.955)*fasc(p[0],.10,.16); PB[i]=PB[i]*(1-k)+hip*k
def da_indice(o,w_):
    for n_ in names: o.vertex_groups.new(name=n_)
    for i in range(len(o.data.vertices)):
        for n_,x in diz(w_(i)).items(): o.vertex_groups[n_].add([i],float(x),'REPLACE')
n0,n1=len(parti[0][0]),len(parti[1][0])
da_indice(cin,lambda i:PA[i//11] if i<n0 else PA[(i0+9)%200] if i<n0+n1 else PB[(i-n0-n1)//11]);  vs=[];fs=[];uv=[];n=0
for p,f,u in fib: vs+=p.tolist(); fs+=[tuple(k+n for k in q) for q in f]; uv+=u; n+=len(p)
fb=mesh('Fibbia',vs,fs,uv,'M_WrenDefault_Cinture'); da_indice(fb,lambda i:PA[i0])
# ---- borsa e boccette
with bpy.data.libraries.load('acc/acc.blend') as (x,c): c.objects=['borsa','inchiostro']
for o in c.objects:
    col.objects.link(o); o.parent=None; o.data.transform(o.matrix_world); o.matrix_world=Matrix(); q=np.array([v.co[:] for v in o.data.vertices]); print(o.name,q.min(0).round(3),q.max(0).round(3))
bo,ink=c.objects
bo.data.transform(Matrix.Translation((.228,-.004,.872))@Matrix.Rotation(math.radians(-4),4,'Y')@Matrix.Scale(.93,4)); bo.data.update()
ii=np.argmin(np.linalg.norm(A-[-.098,-.2,cz],axis=1)); ni=(A[ii]-c0)*[1,1,0]; ni/=np.linalg.norm(ni); ang_=math.atan2(ni[0],-ni[1])
ink.data.transform(Matrix.Translation(Vector(A[ii]+ni*.0285-[0,0,.030]))@Matrix.Rotation(ang_,4,'Z')); ink.data.update()
for o,m_ in ((bo,'M_WrenDefault_Borsa'),(ink,'M_WrenDefault_Boccette')): 
    o.name=m_[14:]; da_indice(o,(lambda i:hip) if 'Borsa' in m_ else (lambda i:PA[ii])); o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new(m_))
bpy.ops.wm.save_as_mainfile(filepath='v1_montato.blend',compress=True)
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.show_cavity=True; s.render.resolution_x=600; s.render.resolution_y=600; co.hide_render=True
with bpy.data.libraries.load('testa_nuova.blend') as (x,h): h.objects=['Testa','Capelli']
for o in h.objects: col.objects.link(o)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); col.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.clip_start=.001
for i,(cc,az,el,w) in enumerate([((0,0,1.36),0,5,.26),((0,0,1.36),40,20,.26),((0,0,1.36),180,25,.26),((0,0,1.05),0,0,.65),((0,0,1.05),180,0,.65),((.08,-.0,.95),50,10,.55)]):
    r=math.radians(az);q=math.radians(el); D=Vector((math.sin(r)*math.cos(q),-math.cos(r)*math.cos(q),math.sin(q))); cam.data.ortho_scale=w; cam.location=Vector(cc)+D*2; cam.rotation_euler=D.to_track_quat('Z','Y').to_euler(); s.render.filepath=f'/home/user/work/n3d/z{i}.png'; bpy.ops.render.render(write_still=True)

import json
for o_ in ('Fazzoletto','Cinture','Fibbia'):
    m=bpy.data.objects[o_].data; m.calc_loop_triangles(); np.savez(f'raw/{o_}.npz',v=np.array([v.co[:] for v in m.vertices]),f=np.array([t.vertices[:] for t in m.loop_triangles]),u=np.array([[m.uv_layers[0].data[k].uv[:] for k in t.loops] for t in m.loop_triangles]))
