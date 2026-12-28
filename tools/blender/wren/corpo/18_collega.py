"""Scheletro sulle giunture del corpo nuovo e pesi di tutti i pezzi. Scrive wren_rig.blend"""
import sys,os,json,math
sys.path.insert(0,os.environ.get('WREN_TOOLS','tools/blender/wren'))
import bpy,numpy as np,bmesh,scheletro as S
from mathutils import Vector;from mathutils.bvhtree import BVHTree
J=json.load(open('/tmp/wren-corpo/giunte_mani.json'));Lj=J['L']
S.G.update({"spalla":(.166,.045,1.370),"gomito":(.272,.062,1.140),"polso":tuple(Lj['polso']),"nocche":tuple(Lj['f_middle'][0]),"punta_mano":tuple(Lj['f_middle'][3]),
 "anca":(.090,.012,.875),"ginocchio":(.118,.028,.485),"caviglia":(.140,.038,.085),"avampiede":(.150,-.085,.022),"punta_piede":(.153,-.155,.018),"collo":(0,.035,1.430),"testa":(0,.022,1.500),"clavicola":(.022,.000,1.405)})
rig=S.costruisci();arm=rig.data;bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');eb=arm.edit_bones
for L in'LR':
    for d in('f_index','f_middle','f_ring','f_pinky','thumb'):
        for i in(1,2,3):
            b=eb[f'DEF-{d}.0{i}.{L}'];a,c=Vector(J[L][d][i-1]),Vector(J[L][d][i]);g=(b.tail-b.head).rotation_difference(c-a);z=g@b.z_axis.copy();b.use_connect=False;b.head,b.tail=a,c;b.align_roll(z)
# ossa della giacca: due per lembo, comandate dal vento e dall'inerzia
LEMBI={'FL':(35,1),'SL':(95,1),'B':(180,1),'SR':(-95,1),'FR':(-35,1)}
gi_=None
def pgi(ang,z):
    a=math.radians(ang);return Vector((math.sin(a)*.155,.032-math.cos(a)*.105,z))
for n,(ang,_) in LEMBI.items():
    p='DEF-spine.003'
    for i,(z0,z1) in enumerate(((1.27,1.13),(1.13,.99)),1):
        b=eb.new(f'DEF-jacket.{n}.{i}');b.head,b.tail=pgi(ang,z0),pgi(ang,z1);b.align_roll(Vector((math.sin(math.radians(ang)),-math.cos(math.radians(ang)),0)));b.parent=eb[p];p=b.name
ACC=json.load(open('/tmp/wren-corpo/accessori.json'))
for n,(a,b_) in ACC.items():
    b=eb.new('DEF-'+n[2:]);b.head,b.tail=a,b_;b.align_roll(Vector((a[0],a[1]-.03,0)));b.parent=eb['DEF-hips']
bpy.ops.object.mode_set(mode='OBJECT')
with bpy.data.libraries.load('/tmp/wren-corpo/wren_acc.blend') as(a,b):b.objects=[x for x in a.objects]
O={o.name:o for o in b.objects if o and o.type=='MESH'}
for o in O.values():bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
# tutto in coordinate del mondo
for o in O.values():
    if o.parent:mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
bpy.context.view_layer.update()
for o in O.values():
    o.data=o.data.copy();mw=o.matrix_world.copy();o.data.transform(mw,shape_keys=True);o.matrix_world.identity()
    for m in list(o.modifiers):
        if m.type=='ARMATURE':o.modifiers.remove(m)
    o.vertex_groups.clear()
def vc(o):a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def tri(o):o.data.calc_loop_triangles();return [tuple(t.vertices) for t in o.data.loop_triangles]
AIUTI=[b.name for b in arm.bones if '.tw' in b.name or 'jacket' in b.name or 'borsa' in b.name or 'pendente' in b.name or any(k in b.name for k in('elbow','knee','deltoid','glute'))]
DITA=[b.name for b in arm.bones if 'DEF-f_' in b.name or 'thumb' in b.name]
def calore(o,ossa):
    for b in arm.bones:b.use_deform=b.name in ossa
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    W=np.zeros((len(o.data.vertices),len(ossa)));ix={g.index:ossa.index(g.name) for g in o.vertex_groups if g.name in ossa}
    for i,v in enumerate(o.data.vertices):
        for g in v.groups:
            if g.group in ix:W[i,ix[g.group]]=g.weight
    mw=o.matrix_world.copy();o.parent=None
    for m in list(o.modifiers):o.modifiers.remove(m)
    o.vertex_groups.clear();s=W.sum(1);print(o.name,'senza peso',(s<.01).mean().round(4));return W
# corpo unico pieno: griglia di 7 mm chiusa e riempita, cosi' il calore non passa dentro le stoffe
from scipy import ndimage as nd
from scipy.spatial import cKDTree
PT=[]
for n,o in O.items():
    if n in('wren_capelli','wren_ciglia','w_lacci',*ACC) or o.name.startswith('wren_bocca'):continue
    X=vc(o);t=np.array(tri(o));A,B_,C=X[t[:,0]],X[t[:,1]],X[t[:,2]]
    for i in range(7):
        for j in range(7-i):PT.append(A*(i/6)+B_*(j/6)+C*((6-i-j)/6))
PT=np.concatenate(PT);h_=.007;o0=PT.min(0)-.05;g=np.zeros(np.ceil((PT.max(0)+.05-o0)/h_).astype(int),bool);g[tuple(((PT-o0)/h_).astype(int).T)]=1
g=nd.binary_closing(g,iterations=2);g=np.stack([nd.binary_fill_holes(g[:,:,i]) for i in range(g.shape[2])],2);g=nd.binary_fill_holes(g);g=nd.binary_opening(g,iterations=1);l,n=nd.label(g);g=l==1+np.argmax(np.bincount(l.ravel())[1:]);print('voxel pieni',g.sum(),'litri',round(g.sum()*h_**3*1000,1))
V_={};F_=[]
def iv(p):
    if p not in V_:V_[p]=len(V_)
    return V_[p]
for ax in range(3):
    for sg in(1,-1):
        f=np.argwhere(g&~np.roll(g,-sg,ax));e1,e2=[(1,2),(2,0),(0,1)][ax]
        for p in f:
            q=p.copy();q[ax]+=sg>0;c=[]
            for u,w in((0,0),(1,0),(1,1),(0,1)):
                z=q.copy();z[e1]+=u;z[e2]+=w;c.append(iv(tuple(z.tolist())))
            F_.append(c if sg>0 else c[::-1])
me=bpy.data.meshes.new('p');me.from_pydata((np.array(list(V_))*h_+o0).tolist(),[],F_);P=bpy.data.objects.new('p',me);bpy.context.scene.collection.objects.link(P)
r=P.modifiers.new('s','SMOOTH');r.factor=.5;r.iterations=6;r=P.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.0085;bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(P.evaluated_get(bpy.context.evaluated_depsgraph_get()));P.modifiers.clear();P.data=me
CORPO=[b.name for b in arm.bones if b.name not in AIUTI+DITA+['root']]
WP=calore(P,CORPO);pv=vc(P);KD=cKDTree(pv)
def trasf(X):
    d,j=KD.query(X,k=48,workers=4);w=np.exp(-d**2/(2*.013**2)+(d[:,:1]**2)/(2*.013**2));w/=w.sum(1)[:,None];out=np.einsum('ij,ijk->ik',w,WP[j]);return out/np.maximum(out.sum(1),1e-6)[:,None]
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def separa(X,W,nomi):
    """divide i pesi fra osso, torsione e correzioni; ritorna dizionario nome->pesi"""
    D={n:W[:,i].copy() for i,n in enumerate(nomi)};Z=lambda:np.zeros(len(X))
    for L,s in(('L',1),('R',-1)):
        for su,giu,c in(('DEF-shoulder','DEF-upper_arm','deltoid'),('DEF-upper_arm','DEF-forearm','elbow'),('DEF-hips','DEF-thigh','glute'),('DEF-thigh','DEF-shin','knee')):
            a=su if su=='DEF-hips' else f'{su}.{L}';b=f'{giu}.{L}'
            if a not in D or b not in D:continue
            A,B=D[a],D[b];t=A+B;w=B/np.maximum(t,1e-6);m=(1-(2*w-1)**2)*np.clip(t,0,1);m=np.where(t>.05,m,0)*(.85 if c in('elbow','knee') else .6);D[f'DEF-{c}.{L}']=t*m;D[a]=A*(1-m);D[b]=B*(1-m)
        for osso,a,b in(('upper_arm','spalla','gomito'),('forearm','gomito','polso'),('thigh','anca','ginocchio'),('shin','ginocchio','caviglia')):
            n=f'DEF-{osso}.{L}'
            if n not in D:continue
            p,q=np.array(S.v(a,s)),np.array(S.v(b,s));u=q-p;f=np.clip((X-p)@u/(u@u),0,1)*3;w=D.pop(n)
            nm=[f'DEF-{osso}.tw{i}.{L}' for i in(1,2,3)]+[n] if osso in('upper_arm','thigh') else [n]+[f'DEF-{osso}.tw{i}.{L}' for i in(1,2,3)]
            for i in range(4):D[nm[i]]=w*np.clip(1-np.abs(f-i),0,1)
    return D
def scrivi(o,D,massimo=4):
    N=list(D);W=np.stack([D[n] for n in N],1);t=np.sort(W,1)[:,-min(massimo,W.shape[1])][:,None];W=np.maximum(W-(np.sort(W,1)[:,-massimo-1][:,None] if W.shape[1]>massimo else 0),0) if massimo>4 else np.where(W>=t,W,0);W/=np.maximum(W.sum(1),1e-9)[:,None]
    for j,n in enumerate(N):
        i=np.where(W[:,j]>.002)[0]
        if len(i):
            g=o.vertex_groups.new(name=n)
            for a in i:g.add([int(a)],float(W[a,j]),'REPLACE')
    o.parent=rig;m=o.modifiers.new('ossa','ARMATURE');m.object=rig;m.use_deform_preserve_volume=False
for n in('w_giacca','w_farsetto','w_farsetto_sotto','w_braghe','w_stivali','w_bracciale','w_lacci','w_colletto','w_colletto_bordo','w_colletto_camicia','w_lacci_farsetto','w_occhielli_farsetto'):
    o=O[n];X=vc(o)
    def ritira(W,da,a):  # il braccio non trascina il fianco: oltre 'a' metri dall'osso il peso passa al busto
        for L,s in(('L',1),('R',-1)):
            p,q=np.array(S.v('spalla',s)),np.array(S.v('gomito',s));u=q-p;t=np.clip((X-p)@u/(u@u),0,1);d=np.linalg.norm(X-p-t[:,None]*u,axis=1);k=1-ls((d-da)/(a-da))
            for c in(f'DEF-upper_arm.{L}',f'DEF-forearm.{L}'):
                i=CORPO.index(c);dentro=np.abs(X[:,0])<.235;t_=W[:,i]*np.where(dentro,1-k,0);W[:,i]-=t_;W[:,CORPO.index('DEF-spine.003')]+=t_*ls((X[:,2]-1.10)/.14);W[:,CORPO.index('DEF-spine.002')]+=t_*(1-ls((X[:,2]-1.10)/.14))
        return W
    def fianco(W,o):  # sotto l'ascella il fianco segue il busto e la manica il braccio; il passaggio e' sfumato lungo la stoffa, non nello spazio
        x,z=np.abs(X[:,0]),X[:,2];xa,za=.166,1.250;busto=x<np.where(z<za,xa+(za-z)*.27,xa+(z-za)*.10)
        k=np.where(busto,ls((z-1.215)/.135),1.);i=[CORPO.index(f'DEF-{c}.{L}') for c in('upper_arm','forearm') for L in'LR'];t=W[:,i].sum(1)*(1-k);W[:,i]*=k[:,None]
        al=ls((z-1.10)/.14);W[:,CORPO.index('DEF-spine.003')]+=t*al;W[:,CORPO.index('DEF-spine.002')]+=t*(1-al)
        import scipy.sparse as sp
        e=np.array([q.vertices[:] for q in o.data.edges])
        # i vertici doppi (fodera, cuciture) restano insieme
        cp=cKDTree(X).query_pairs(.0035,output_type='ndarray');e=np.r_[e,cp];A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(X),len(X))).tocsr();A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
        d=np.hypot(x-xa,(z-za-.02)*.75);m=(1-ls((d-.05)/.06))[:,None]
        for _ in range(40):W=W+m*.6*(A@W-W)
        return W
    if n in('w_bracciale','w_lacci'):D=separa(X,np.ones((len(X),1)),['DEF-forearm.L'])
    else:
        W0=trasf(X);W0=ritira(W0,.075,.150) if n=='w_giacca' else ritira(W0,.055,.105) if 'farsetto' in n else W0;W0=fianco(W0,o) if n=='w_giacca' else W0;D=separa(X,W0,CORPO)
        if 'farsetto' in n or n=='w_braghe':  # la cintura e' rigida: sta col bacino, le cosce muovono solo cio' che pende sotto
            g=ls((X[:,2]-.925)/.045);h=np.zeros(len(X))
            for k in D:
                if 'thigh' in k or 'glute' in k:h+=D[k]*g;D[k]=D[k]*(1-g)
            c=g*(1-ls((X[:,2]-1.03)/.05))  # e non si torce col busto dentro la fascia
            for k in D:
                if 'spine' in k:h+=D[k]*c;D[k]=D[k]*(1-c)
            D['DEF-hips']=D['DEF-hips']+h
        if n=='w_giacca':
            br=sum(D[k] for k in D if any(q in k for q in('arm','elbow','deltoid')));m=ls((1.26-X[:,2])/.24)*np.clip(1-br*1.6,0,1)*.9;ang=np.degrees(np.arctan2(X[:,0],-(X[:,1]-.032)));K={k:v*(1-m) for k,v in D.items()};pe={k:np.exp(-((ang-a+180)%360-180)**2/(2*28**2)) for k,(a,_) in LEMBI.items()};st=sum(pe.values());basso=ls((1.17-X[:,2])/.10)
            for k in LEMBI:K[f'DEF-jacket.{k}.1']=m*pe[k]/st*(1-basso);K[f'DEF-jacket.{k}.2']=m*pe[k]/st*basso
            D=K
        if n=='w_stivali':  # il risvolto segue la gamba, la suola il piede
            pass
    scrivi(o,D,8 if 'giacca' in n or 'farsetto' in n else 4)
for n in ACC:  # la parte sulla cintura sta ferma, il resto oscilla
    X=vc(O[n]);k=ls((np.array(ACC[n][0])[2]+.012-X[:,2])/.030);scrivi(O[n],{'DEF-hips':1-k,'DEF-'+n[2:]:k})
for L,n in(('L','wren_mano_sx'),('R','wren_mano_dx')):
    o=O[n];X=vc(o);os_=[f'DEF-forearm.{L}',f'DEF-hand.{L}']+[d for d in DITA if d.endswith('.'+L)];W=calore(o,os_);W/=np.maximum(W.sum(1),1e-6)[:,None]
    v_=W.sum(1)<.5;W[v_,0]=1
    # avambraccio sicuro oltre il polso
    p,q=np.array(S.v('gomito',1 if L=='L' else -1)),np.array(J[L]['polso']);u=(q-p)/np.linalg.norm(q-p);d=(X-q)@u;k=ls((d+.028)/.05);av=1-k;W=W*k[:,None];W[:,0]=0;s=W.sum(1);W[:,1]+=np.maximum(k-s,0);W[:,0]=av;scrivi(o,separa(X,W/W.sum(1)[:,None],os_))
for n,o in O.items():
    if n.startswith('w_') or 'mano' in n:continue
    X=vc(o)
    if n in('wren_testa','wren_collo'):t=ls((X[:,2]+.5*(0-X[:,1])-1.440)/.06);Wn=trasf(X);k=1-ls((X[:,2]-1.425)/.03);D={c:Wn[:,i]*(1-t)*k for i,c in enumerate(CORPO)};D['DEF-neck']=D['DEF-neck']+(1-t)*(1-k);D['DEF-head']=t;scrivi(o,D)
    else:scrivi(o,{'DEF-head':np.ones(len(X))})
bpy.data.objects.remove(P)
for b in arm.bones:b.use_deform=b.name!='root'
S.azzera(rig);S.aiuti(rig);print('ossa',len(arm.bones));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/wren_rig.blend')
