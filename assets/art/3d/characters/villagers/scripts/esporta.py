"""esporta.py nome... | anim : GLB del gioco (LOD0-2 + attrezzo, 53 ossa) e libreria di animazioni comune."""
import gesti; from scheletro import *; clip=gesti._clip; import pickle,os; from mathutils import Vector
OUT=os.environ.get('OUT',W+'esporta/')
class Glb:
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='GameStudio paesani'),scene=0,scenes=[dict(nodes=[])],nodes=[],accessors=[],bufferViews=[],buffers=[{}])
    def acc(s,a,tipo,ct,target=None,mm=False):
        a=np.ascontiguousarray(a); 
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=a.nbytes); 
        if target: v['target']=target
        s.b+=a.tobytes(); s.j['bufferViews'].append(v); d=dict(bufferView=len(s.j['bufferViews'])-1,componentType=ct,count=len(a),type=tipo)
        if mm: r=a.reshape(len(a),-1); d['min']=r.min(0).tolist(); d['max']=r.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def scrivi(s,p):
        s.j['buffers'][0]['byteLength']=len(s.b); js=json.dumps(s.j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); bb=bytes(s.b)+b'\0'*(-len(s.b)%4); open(p,'wb').write(struct.pack('<III',0x46546C67,2,20+len(js)+8+len(bb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bb),0x004E4942)+bb)
    def ossa(s,T):
        """nodo Rig con le 53 ossa piu' root; ritorna gli indici"""
        s.j['nodes'].append(dict(name='Rig',children=[1])); s.j['scenes'][0]['nodes'].append(0)
        for i,o in enumerate(OSSA):
            n=dict(name=o,rotation=[float(x) for x in RQ[i]],translation=[float(x) for x in T[i]]); c=[1+k for k,p in enumerate(PADRE) if p==i]
            if c: n['children']=c
            s.j['nodes'].append(n)
        return list(range(1,1+len(OSSA)))
def normali(P,F):
    q=np.round(P*1e5).astype(np.int64); _,iv=np.unique(q,axis=0,return_inverse=True); iv=iv.ravel(); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=np.zeros((iv.max()+1,3))
    for k in range(3): np.add.at(n,iv[F[:,k]],f)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-20; n=n[iv]; n[np.linalg.norm(n,axis=1)<.5]=(0,0,1); return n
def primitiva(g,P,F,UV,Wt,N,mat_):
    k=np.concatenate([F.reshape(-1,1),np.round(UV.reshape(-1,2)*65535).astype(np.int64)],1); u,ix,iv=np.unique(k,axis=0,return_index=True,return_inverse=True); v=F.reshape(-1)[ix]; uv=UV.reshape(-1,2)[ix].astype('f4').copy(); uv[:,1]=1-uv[:,1]
    w=Wt[v]; o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True); o=np.where(ww>0,o,0)
    p=(P[v]@G).astype('f4'); idx=iv.ravel().astype('u4')
    return dict(attributes=dict(POSITION=g.acc(p,'VEC3',5126,34962,True),NORMAL=g.acc((N[v]@G).astype('f4'),'VEC3',5126,34962),TEXCOORD_0=g.acc(uv,'VEC2',5126,34962),JOINTS_0=g.acc(o.astype('u1'),'VEC4',5121,34962),WEIGHTS_0=g.acc(ww.astype('f4'),'VEC4',5126,34962)),indices=g.acc(idx,'SCALAR',5125,34963),material=mat_)
def riduci(P,F,UV,mi,rapp):
    """decimazione di Blender con UV e materiali; ritorna P,F,UV,mi"""
    me=bpy.data.meshes.new('r'); me.from_pydata(P.tolist(),[],F.tolist()); me.uv_layers.new().data.foreach_set('uv',UV.astype('f').ravel()); 
    for k in range(int(mi.max())+1): me.materials.append(bpy.data.materials.new('m'))
    me.polygons.foreach_set('material_index',mi.astype('i')); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=rapp; m.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); t=e.loop_triangles; n=len(t); L=np.zeros(n*3,'i');t.foreach_get('loops',L);V=np.zeros(n*3,'i');t.foreach_get('vertices',V);M=np.zeros(n,'i');t.foreach_get('material_index',M); p=np.zeros(len(e.vertices)*3,'f');e.vertices.foreach_get('co',p);u=np.zeros(len(e.loops)*2,'f');e.uv_layers[0].data.foreach_get('uv',u); bpy.data.objects.remove(o)
    return p.reshape(-1,3).astype(float),V.reshape(-1,3),u.reshape(-1,2)[L].reshape(-1,3,2).astype(float),M
def orienta_facce(P,F,UV,nome=''):
    """verso delle facce coerente e verso l'esterno (Godot scarta le facce viste da dietro)"""
    import bmesh
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _,ix,iv=np.unique(np.round(P*1e5).astype(np.int64),axis=0,return_index=True,return_inverse=True); G=iv.ravel()[F]
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in P[ix]]; fl=bm.faces.layers.int.new('i')
    for i,g in enumerate(G):
        if len(set(g))==3:
            try: q=bm.faces.new([vs[k] for k in g]); q[fl]=i+1
            except ValueError: pass
    bm.normal_update(); prima={q[fl]:q.normal.copy() for q in bm.faces}; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.normal_update()
    gira=np.zeros(len(F),bool)
    for q in bm.faces: gira[q[fl]-1]=q.normal.dot(prima[q[fl]])<0
    bm.free(); F=F.copy(); UV=UV.copy()
    if not nome:                                     # corpo: zone a verso coerente, giudicate contando le superfici davanti
        from mathutils.bvhtree import BVHTree
        gira[:]=False; d=np.r_[G[:,:2],G[:,1:],G[:,[2,0]]].astype(np.int64); t=np.tile(np.arange(len(G)),3); n=G.max()+1; k=d[:,0]*n+d[:,1]; kr=d[:,1]*n+d[:,0]; o=np.argsort(k); j=np.searchsorted(k[o],kr).clip(0,len(k)-1); ok=k[o][j]==kr
        l=connected_components(coo_matrix((np.ones(ok.sum()),(t[ok],t[o][j][ok])),(len(G),len(G))),False)[1]; bv=BVHTree.FromPolygons(P.tolist(),F.tolist()); rg=np.random.default_rng(1)
        for c in np.unique(l):
            q=np.nonzero(l==c)[0]; voti=[]
            for i in rg.choice(q,min(len(q),160),replace=False):
                a=P[F[i]]; nn=np.cross(a[1]-a[0],a[2]-a[0]); m_=np.linalg.norm(nn)
                if m_<1e-12: continue
                nn=nn/m_+rg.normal(0,.15,3); nn/=np.linalg.norm(nn); x=a.mean(0)+nn*2e-4; h=0
                while h<20:
                    r=bv.ray_cast(Vector(x),Vector(nn))
                    if r[0] is None: break
                    h+=1; x=np.array(r[0])+nn*2e-4
                voti.append(h%2)
            v=np.mean(voti) if voti else 0
            if v>.5: gira[q]=True
            elif v>.04:                              # zona mista (gambe di Pim cucite al busto): voto faccia per faccia, lisciato sui vicini
                X=P[F[q]]; nn=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-20; w=np.zeros(len(G))
                for z,i in enumerate(q):
                    for r_ in range(3):
                        u=nn[z]+rg.normal(0,.15,3); u/=np.linalg.norm(u); x=X[z].mean(0)+u*2e-4; h=0
                        while h<20:
                            r=bv.ray_cast(Vector(x),Vector(u))
                            if r[0] is None: break
                            h+=1; x=np.array(r[0])+u*2e-4
                        w[i]+=(h%2)*2-1
                V_=coo_matrix((np.ones(ok.sum()),(t[ok],t[o][j][ok])),(len(G),len(G))).tocsr(); w0=w/3; w=w0.copy()
                for _ in range(40): w=.25*w0+.75*(V_@w)/np.maximum(np.asarray(V_.sum(1)).ravel(),1)
                gira[q]=w[q]>0; print('  zona mista: girate',int(gira[q].sum()))
    if nome.startswith(('Cesta','Gerla')):           # pareti aperte: quella esterna guarda fuori, quella interna dentro
        gira[:]=False; e=np.r_[G[:,:2],G[:,1:]]; n=G.max()+1; l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1][G[:,0]]
        for c in np.unique(l):
            if (l==c).sum()==384: a=P[F[l==c]]; a=a-a.mean((0,1)); gira[l==c]=(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()>0)!=nome.endswith('_0')
    F[gira]=F[gira][:,::-1]; UV[gira]=UV[gira][:,::-1]
    if gira.any(): print(nome or 'corpo','facce girate',int(gira.sum()),'su',len(F))
    return F,UV
TELI=('Grembiule','Pettorina','Gonnella','Gonna'); LISCI=('net_mender','reed_cutter','market_woman','dyer','young_cutter','camp_cook')
def rientra(f):
    """il corpo sotto mantelli e scialli rientra di qualche millimetro, cosi' non buca la stoffa nelle pose"""
    from mathutils.bvhtree import BVHTree
    L=[q for q in f['pezzi'] if q['nome'] in('Mantello','Mantella','Scialle','Grembiule','Pettorina','Gonnella','Gonna')]
    if not L: return
    from scipy.spatial import cKDTree
    for q in L:                                      # pesi piu' morbidi e uguali fra dritto e rovescio: niente pieghe che si attraversano
        X=np.r_[[a for a in q['P']]]; _,k=cKDTree(X).query(X,k=40)
        for _ in range(6*(q['nome'] not in TELI)): q['W']=q['W'][k].mean(1)
    P,F=f['P'],f['F']; N=normali(P,F); bv=[BVHTree.FromPolygons(q['P'].tolist(),q['F'].tolist()) for q in L]; d=np.zeros(len(P)); a=P[:,2]>(.18 if any(q['nome'] in TELI for q in L) else .6)*P[:,2].max()-.25*(not any(q['nome'] in TELI for q in L))
    for i in np.nonzero(a)[0]:
        for b in bv:
            r=b.ray_cast(Vector(P[i]+N[i]*1e-4),Vector(N[i]),.07)
            if r[0] is not None: d[i]=1
    d=d*(f['W'][:,[k for k,o in enumerate(OSSA) if 'hand' in o or 'f_' in o or 'head' in o]].sum(1)<.05); q=np.nonzero(a)[0]; _,k=cKDTree(P[q]).query(P[q],k=24); d[q]=d[q][k].min(1)
    for _ in range(3): d[q]=d[q][k].mean(1)
    f['P']=P-N*(d*dict(basket_elder=.032,rack_woman=.022,woodcutter=.024,smith=.022,market_woman=.022,dyer=.022,camp_cook=.022,farm_girl=.016,headman=.018).get(f['nome'],.013))[:,None]; print('rientro sotto la stoffa: vertici',int((d>.5).sum()))
def gambe_sotto_gonna(f):
    """sotto la gonna la gamba si assottiglia: a passo largo il polpaccio non esce dall'orlo"""
    from scipy.spatial import cKDTree
    P=f['P'].copy(); g=(P[:,2]>.26*P[:,2].max()/1.76)&(P[:,2]<.50*P[:,2].max())
    for l in 'LR': a,b=f['R']['DEF-shin.'+l]; ax=(b-a)/np.linalg.norm(b-a); v=P-a; g&=~((np.linalg.norm(v-np.outer(v@ax,ax),axis=1)<.09)&(P[:,2]<a[2]))
    q=np.nonzero(g)[0]; _,k=cKDTree(P[q]).query(P[q],k=30); w=f['W'][q].astype(float); w0=w.copy(); t=np.clip((.50*P[:,2].max()-P[q][:,2])/.10,0,1)[:,None]
    for _ in range(5): w=w[k].mean(1)                # dritto e rovescio della gonna con gli stessi pesi
    f['W']=f['W'].astype(float); f['W'][q]=w0*(1-t)+w*t
    for l in 'LR':
        a,b=f['R']['DEF-shin.'+l]; ax=(b-a)/np.linalg.norm(b-a); v=P-a; c=a+np.outer(v@ax,ax); r=np.linalg.norm(P-c,axis=1); h=(P[:,2]-b[2])/(a[2]-b[2]); t=np.clip((h-.40)/.09,0,1)*np.clip((.88-h)/.08,0,1)*np.clip((.105-r)/.015,0,1)
        P+=(c-P)*(.42*t)[:,None]
    f['P']=P
def raccogli(L):
    P=[];F=[];U=[];V=[];b=0
    for q in L: P.append(q['P']);F.append(q['F']+b);U.append(q['UV']);V.append(q['W']);b+=len(q['P'])
    return map(np.concatenate,(P,F,U,V))
def salva_tex(src,dst,UV,mi,k,**kw):
    """salva la texture riempiendo fuori dalle isole col colore del bordo (niente giunture nelle mipmap)"""
    im=np.asarray(Image.open(src).convert('RGB')); Image.fromarray(riempi(im,raster(UV[mi==k],im.shape[0]),1)).save(dst,**kw)
def figura(n):
    from scipy.spatial import cKDTree
    f=pickle.load(open(f'{W}fig/{n}.pkl','rb')); bpy.ops.wm.read_factory_settings(use_empty=True); BR,BT,_=lega(f['R']); T=riposo(BR,BT); sc=rapporto(BT); f['F'],f['UV']=orienta_facce(f['P'],f['F'],f['UV'])
    for q in f['pezzi']: q['F'],q['UV']=orienta_facce(q['P'],q['F'],q['UV'],q['nome'])
    rientra(f); f['base']=='donna' and gambe_sotto_gonna(f); g=Glb(); jj=g.ossa(T)
    IBM=np.zeros((len(OSSA),4,4),'f4')
    for i in range(len(OSSA)): m=np.eye(4); m[:3,:3]=BR[i].T; m[:3,3]=-BR[i].T@BT[i]; IBM[i]=m.T
    g.j['skins']=[dict(name='Rig',joints=jj,skeleton=1,inverseBindMatrices=g.acc(IBM.reshape(-1,16),'MAT4',5126))]; g.j['materials']=[dict(name=k,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.85)) for k in('head','body','extra')]; g.j['meshes']=[]
    ep,ef,eu,ew=raccogli([q for q in f['pezzi'] if q['gruppo']=='corpo']); P=np.r_[f['P'],ep]; F=np.r_[f['F'],ef+len(f['P'])]; UV=np.r_[f['UV'],eu]; V=np.r_[f['W'],ew]; mi=np.r_[np.where(f['T'],0,1),np.full(len(ef),2)]
    ar=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1); k=ar>1e-11; F,UV,mi=F[k],UV[k],mi[k]; info={}
    def nodo(nome,P,F,UV,V,mi):
        N=normali(P,F); pr=[primitiva(g,P,F[mi==k],UV[mi==k],V,N,int(k)) for k in range(3) if (mi==k).any()]; g.j['meshes'].append(dict(name=nome,primitives=pr)); g.j['nodes'].append(dict(name=nome,mesh=len(g.j['meshes'])-1,skin=0)); g.j['nodes'][0]['children'].append(len(g.j['nodes'])-1); info[nome]=int(len(F))
    nodo('Body_LOD0',P,F,UV,V,mi); tr=cKDTree(P)
    for i,tot in((1,15000),(2,4500)):
        p,ff,u,m=riduci(P,F,UV,mi,tot/len(F)); d,k=tr.query(p,k=3); w=1/(d+1e-4); v=(V[k]*w[...,None]).sum(1); v/=v.sum(1,keepdims=True); o=np.argsort(-v,1)[:,4:]; np.put_along_axis(v,o,0,1); nodo(f'Body_LOD{i}',p,ff,u,v,m)
    at=[q for q in f['pezzi'] if q['gruppo']=='attrezzo']
    if at: p,ff,u,v=raccogli(at); nodo('Tool',p,ff,u,v,np.full(len(ff),2))
    d=OUT+n+'/'; os.makedirs(d,exist_ok=True); g.scrivi(d+n+'.glb')
    for a,b in(('testa','head'),('corpo','body'),('extra','extra')): (salva_tex(f'{W}fig/{n}_{a}.png',f'{d}{n}_{b}.jpg',f['UV'],np.where(f['T'],0,1),('testa','corpo').index(a),quality=93,subsampling=0) if a!='extra' else Image.open(f'{W}fig/{n}_{a}.png').save(f'{d}{n}_{b}.jpg',quality=93,subsampling=0))
    liscio=n in LISCI
    if liscio: salva_tex(f'{W}fig/{n}_testa_N.png',f'{d}{n}_head_normal.png',f['UV'],np.where(f['T'],0,1),0)
    from piedi import misura; r=misura(BR,BT,'Walk_Loop'); st=clip('Sitting_Idle_Loop'); GRs,GTs=fk(q2m(st[1][0]),np.where(np.arange(len(OSSA))[:,None]==1,st[2][0]*sc,T)); q=f['W'][:,1]+f['W'][:,OSSA.index('DEF-thigh.L')]+f['W'][:,OSSA.index('DEF-thigh.R')]>.7; Y=posa(st[1][0],st[2][0],BR,BT,T,sc,f['W'][q],f['P'][q])[0]; hy=GTs[1]@np.array([[1,0,0],[0,0,1],[0,-1,0.]]).T; z=Y[(abs(Y[:,1]-(-GTs[1][2]))<.06*sc)&(abs(Y[:,0])<.16)]
    dati=dict(base=dict(pim='boy',uomo='man',donna='woman')[f['base']],own_head_normal=liscio,height=round(float(f['P'][:,2].max()),3),motion_scale=round(float(sc),4),walk_speed=round(float(r[1]),3),seat_height=round(float(z[:,2].min()),3) if len(z) else None,seat_back=round(float(-GTs[1][2]),3),tool=bool(at),triangles=info); json.dump(dati,open(f'{W}fig/{n}.json','w')); print(n,dati,'scarto piedi mm',round(r[2]*1e3,1),os.path.getsize(d+n+'.glb')//1024,'KB')
CLIP=['Idle_Loop','Idle_Talking_Loop','Walk_Loop','Walk_Formal_Loop','Jog_Fwd_Loop','Sitting_Enter','Sitting_Idle_Loop','Sitting_Talking_Loop','Sitting_Exit','Interact','PickUp_Table','Fixing_Kneeling','Push_Loop','Dance_Loop','Chest_Open','Consume','Farm_Harvest','Farm_PlantSeed','Farm_Watering','Idle_FoldArms_Loop','Idle_Lantern_Loop','Idle_No_Loop','Idle_Rail_Loop','Idle_Rail_Call','TreeChopping_Loop','Walk_Carry_Loop','Yes','Idle_Staff_Loop','Walk_Staff_Loop','Idle_Carry_Loop']+list(gesti.GESTI)
def anim():
    g=Glb(); jj=g.ossa(RT); g.j['animations']=[]
    # una mesh minuscola legata alle ossa: senza skin Godot non crea lo Skeleton3D
    I=np.repeat(np.eye(4,dtype='f4')[None],len(OSSA),0)
    for i in range(len(OSSA)): m=np.eye(4); m[:3,:3]=MR[i].T; m[:3,3]=-MR[i].T@MT[i]; I[i]=m.T
    g.j['skins']=[dict(name='Rig',joints=jj,skeleton=1,inverseBindMatrices=g.acc(I.reshape(-1,16),'MAT4',5126))]; P=np.array([[0,0,0],[.001,0,0],[0,.001,0.]]); w=np.zeros((3,len(OSSA))); w[:,0]=1; g.j['materials']=[dict(name='none')]; g.j['meshes']=[dict(name='Marker',primitives=[primitiva(g,P,np.array([[0,1,2]]),np.zeros((1,3,2)),w,normali(P,np.array([[0,1,2]])),0)])]; g.j['nodes'].append(dict(name='Marker',mesh=0,skin=0)); g.j['nodes'][0]['children'].append(len(g.j['nodes'])-1)
    for c in CLIP:
        tt,Q,H,_=clip(c); Q=Q.copy(); 
        for b in range(Q.shape[1]):
            d=(Q[1:,b]*Q[:-1,b]).sum(1); Q[1:,b]*=np.cumprod(np.where(d<0,-1,1))[:,None]
        ti=g.acc(tt.astype('f4')[:,None],'SCALAR',5126,mm=True); a=dict(name=c,samplers=[],channels=[]); t0=g.acc(tt[[0,-1]].astype('f4')[:,None],'SCALAR',5126,mm=True)
        for i,o in enumerate(OSSA[1:],1):
            q=Q[:,i]/np.linalg.norm(Q[:,i],axis=1,keepdims=True); fermo=np.abs(q-q[0]).max()<2e-4; a['samplers'].append(dict(input=t0 if fermo else ti,output=g.acc((q[[0,-1]] if fermo else q).astype('f4'),'VEC4',5126),interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=jj[i],path='rotation')))
        a['samplers'].append(dict(input=ti,output=g.acc(H.astype('f4'),'VEC3',5126),interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=jj[1],path='translation'))); g.j['animations'].append(a)
    os.makedirs(OUT,exist_ok=True); g.scrivi(OUT+'villager_anims.glb'); print('clip',len(CLIP),os.path.getsize(OUT+'villager_anims.glb')//1024,'KB')
    os.makedirs(OUT+'shared',exist_ok=True)
    for b in('pim','uomo','donna'):
        f=pickle.load(open(f'{W}fig/{dict(pim="pim",uomo="boatman",donna="rack_woman")[b]}.pkl','rb'))
        for k,(a,e) in enumerate((('testa','head'),('corpo','body'))): salva_tex(f'{W}base/{b}_{a}_N2.png',f'{OUT}shared/{dict(pim="boy",uomo="man",donna="woman")[b]}_{e}_normal.png',f['UV'],np.where(f['T'],0,1),k)
def tinte(n):
    """cambio di volto e vestito: solo le texture, il modello e' quello della figura di partenza"""
    f=pickle.load(open(f'{W}fig/{n}.pkl','rb')); d=OUT+n+'/'; os.makedirs(d,exist_ok=True); F,UV=orienta_facce(f['P'],f['F'],f['UV'])
    for a,b in(('testa','head'),('corpo','body')): salva_tex(f'{W}fig/{n}_{a}.png',f'{d}{n}_{b}.jpg',UV,np.where(f['T'],0,1),('testa','corpo').index(a),quality=93,subsampling=0)
    Image.open(f'{W}fig/{n}_extra.png').save(f'{d}{n}_extra.jpg',quality=93,subsampling=0); print(n,'tinte')
# correzioni di testa e mani applicate in gioco (design/art/proporzioni.md)
MANI=('boatman','woodcutter','herder','reed_cutter','smith','headman','sawyer','young_cutter','old_cutter'); TESTA=dict(pim=.78,farm_girl=.80)
ATTESA=dict(boatman='Idle_Staff',woodcutter='Idle_Staff',herder='Idle_Staff',basket_elder='Idle_Staff',rack_woman='Idle_Carry',reed_cutter='Idle_FoldArms',headman='Idle_Staff',market_woman='Idle_Carry',young_cutter='Idle_Staff')
ASTA=['Idle_Staff','Walk_Staff']; CESTA=['Idle_Carry','Walk_Carry']
IN_MANO=dict(boatman=ASTA,woodcutter=ASTA+['TreeChopping'],herder=ASTA,basket_elder=ASTA,rack_woman=CESTA,smith=['Hammer'],headman=ASTA,market_woman=CESTA,dyer=['Stir'],sawyer=['Saw'],young_cutter=ASTA+['TreeChopping'],old_cutter=['Sitting_Whittle'],camp_cook=['Stir'])
def dati(p='/home/user/GameStudio/src/resources/villagers/villagers.json'):
    from paesani import TUTTI; from paesani2 import NUOVI,CAMBI; F={}
    for n in TUTTI+NUOVI:
        d=json.load(open(f'{W}fig/{n}.json')); d.pop('tool'); d.pop('triangles'); d['idle']=ATTESA.get(n,'Idle'); d['tool_clips']=IN_MANO.get(n,[])
        if n in ('smith','dyer','sawyer','camp_cook'): d['carry_clips']=['Idle','Walk']
        if n in MANI: d=dict(hand_scale=.85,**d)
        if n in TESTA: d=dict(head_scale=TESTA[n],**d)
        F[n]=d
    F['pim']['height']=1.25; F['farm_girl']['height']=round(F['farm_girl']['height']-.09,3)      # testa ridotta
    for n,(da,*_) in CAMBI.items(): F[n]=dict(F[da],model=da)
    json.dump(dict(settings=dict(blend_time=.25,roughness=.85,specular=.3,lod_distances=[0,14,32,0],outline=dict(color='#4a3021',width=.0022,distance_gain=.0003,max_width=.006,head_factor=.32)),figures=F),open(p,'w'),indent='\t'); print('dati scritti',len(F))
def dati3(p='/home/user/GameStudio/src/resources/villagers/villagers.json'):
    """aggiunge le figure delle Eight Vales al JSON, senza toccare le altre voci"""
    from paesani3 import TUTTI3,CAMBI3; D=json.load(open(p)); F=D['figures']
    for n in TUTTI3:
        d=json.load(open(f'{W}fig/{n}.json')); tool=d.pop('tool'); d.pop('triangles'); d['idle']='Idle_Staff' if tool else 'Idle'; d['tool_clips']=['Stir'] if n=='vat_brewer' else ASTA if tool else []
        if n=='vat_brewer': d['idle']='Idle'; d['carry_clips']=['Idle','Walk']
        if d['base']=='man': d=dict(hand_scale=.85,**d)
        if d['base']=='boy': d=dict(head_scale=.78,**d)
        F[n]=d
    for n,(da,*_) in CAMBI3.items(): F[n]=dict(F[da],model=da)
    json.dump(D,open(p,'w'),indent='\t'); print('dati scritti',len(F))
if __name__=='__main__':
    from paesani2 import CAMBI; from paesani3 import CAMBI3; CAMBI={**CAMBI,**CAMBI3}
    for n in sys.argv[1:]: dati3() if n=='dati3' else anim() if n=='anim' else tinte(n) if n in CAMBI else figura(n)
    if len(sys.argv)==1: dati()
