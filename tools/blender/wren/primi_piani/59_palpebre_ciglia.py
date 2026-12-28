"""Orlo umido delle palpebre e ciglia nuove di Wren.
uso: 59_palpebre_ciglia.py personaggio.blend uscita.blend
Orlo: una striscia sottile che chiude la fessura fra palpebra e bulbo, rosa e bagnata sulla pelle, trasparente sull'occhio.
Ciglia: curve, a gruppetti che si toccano in punta, lunghe al centro e verso l'esterno; sotto rade e corte.
Tutto segue la pelle piu' vicina in ogni espressione, come le ciglia di prima."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
from orlo import orlo,mondo,co
rng=np.random.default_rng(59); testa=bpy.data.objects['wren_testa']; N=192
tk=testa.data.shape_keys.key_blocks; nt=len(testa.data.vertices); Bt=co(tk[0].data,nt)
def alb(o): o.data.calc_loop_triangles(); return BVHTree.FromPolygons([Vector(v) for v in mondo(o)],[t.vertices[:] for t in o.data.loop_triangles])
UV_,UF,UC,UT=[],[],[],[]          # striscia
CV,CF,CU,CT=[],[],[],[]           # ciglia
SEG=8
for lato in ('dx','sx'):
    C,R,D,T,Vt=orlo(lato,N); pelle=alb(testa); bulbo=alb(bpy.data.objects['wren_occhio_'+lato]); corn=alb(bpy.data.objects['wren_cornea_'+lato])
    D=gaussian_filter1d(D,1.6,axis=0,mode='wrap'); D/=np.linalg.norm(D,axis=1)[:,None]
    asse=D.mean(0); asse/=np.linalg.norm(asse)
    def fuori(A,d,mn,mx,ultimo=False):
        h=A.ray_cast(Vector(C+d*mn),Vector(d),mx-mn); return None if h[3] is None else h[3]+mn
    def rocchio(d): return max(fuori(bulbo,d,.006,.02) or 0,fuori(corn,d,.006,.02) or 0) or R
    est=1 if lato=='sx' else -1   # verso l'orecchio
    w=C+D*R; xr=(w[:,0]-w[:,0].min())/np.ptp(w[:,0]); xe=xr if est==1 else 1-xr   # 0 angolo interno, 1 esterno
    sopra=D[:,2]>np.interp(D[:,0],np.sort([D[xe.argmin(),0],D[xe.argmax(),0]]),(lambda a,b:[a[1],b[1]] if a[0]<b[0] else [b[1],a[1]])(D[xe.argmin()][[0,2]],D[xe.argmax()][[0,2]]))
    # --- striscia ---
    mm=[-.75,-.42,-.16,.04,.26,.60]; righe=[]
    largo=1+2.4*np.exp(-(xe/.13)**2)     # angolo interno: la piega rosa copre un paio di millimetri di bianco
    for q in mm:
        P=[]
        for k,d in enumerate(D):
            via=d-asse*np.dot(d,asse); via/=np.linalg.norm(via); e=d+via*q*(largo[k] if q<0 else 1)/1000/R; e/=np.linalg.norm(e)
            if q<0: r=rocchio(e)+.00003
            else:
                r=fuori(pelle,e,.0095,.0165); r=max(r+.00002,rocchio(e)+.00006) if r else np.nan   # nell'angolo la pelle sta piu' in dentro del bulbo
            P.append(r)
        P=np.array(P); ok=~np.isnan(P)
        if not ok.all(): P=np.interp(np.arange(N),np.where(ok)[0],P[ok],period=N)
        righe.append(gaussian_filter1d(P,1.0 if q<0 else .7,mode='wrap'))
    righe=np.array(righe); righe[2]=righe[1]*.55+righe[3]*.45       # menisco concavo
    i0=len(UV_)
    for j,q in enumerate(mm):
        for k,d in enumerate(D):
            via=d-asse*np.dot(d,asse); via/=np.linalg.norm(via); e=d+via*q*(largo[k] if q<0 else 1)/1000/R; e/=np.linalg.norm(e)
            UV_.append(C+e*righe[j][k])
            ang=np.exp(-(xe[k]/.10)**2)      # angolo interno piu' rosso e umido
            rosa=np.array([.42,.20,.155])*(1-ang)+np.array([.46,.13,.10])*ang
            if sopra[k]: rosa=rosa*np.array([.42,.36,.34])     # sopra: orlo in ombra, radici delle ciglia
            al=[0,.42,.92,1,.75,0][j] if not sopra[k] else [0,.55,.95,1,.7,0][j]
            UC.append((*rosa,al))
    for j in range(5):
        for k in range(N): UF.append((i0+j*N+k,i0+j*N+(k+1)%N,i0+(j+1)*N+(k+1)%N,i0+(j+1)*N+k))
    # --- ciglia ---
    idx=np.arange(N)
    for su,quante,gr in ((True,170,5),(False,92,4)):
        s_=idx[sopra] if su else idx[~sopra]
        fatti=0; tenta=0
        while fatti<quante and tenta<4000:
            tenta+=1
            # centro di un gruppetto lungo l'orlo
            kc=s_[int((tenta*.6180339887%1)*len(s_))]+rng.random(); x=np.interp(kc%N,np.arange(N+1),np.r_[xe,xe[0]])
            if x<(.13 if su else .20) or x>.985: continue
            n=rng.integers(1,gr+1); punta=None
            for m in range(n):
                k=(kc+rng.normal(0,1.1))%N; a=int(k); f=k-a; b=(a+1)%N
                d=D[a]*(1-f)+D[b]*f; d/=np.linalg.norm(d); via=d-asse*np.dot(d,asse); via/=np.linalg.norm(via)
                off=rng.uniform(.22,.62) if su else rng.uniform(.30,.60); e=d+via*off/1000/R; e/=np.linalg.norm(e)
                r=fuori(pelle,e,.0095,.0165)
                if r is None: continue
                p0=C+e*(r-.0001); lung=(np.interp(x,[.1,.3,.6,.85,1],[4.6,7.0,8.6,8.8,6.6]) if su else np.interp(x,[.2,.5,.85,1],[3.4,5.2,6.6,5.4]))*rng.choice([rng.uniform(.40,.70),rng.uniform(.80,1.12)],p=[.3,.7])/1000
                # ventaglio verso l'esterno, piu' aperto alla coda
                lat=np.array([est,0,0])*np.interp(x,[.1,.4,.7,1],[-.42,.02,.50,1.05])
                avanti=np.array([0,-1,0.])
                if su: v0=avanti*1.0+np.array([0,0,-.62])+lat*.5; v1=avanti*.30+np.array([0,0,.95])+lat*1.35
                else: v0=avanti*.65+np.array([0,0,-.75])+lat*.5; v1=avanti*.75+np.array([0,0,-.28])+lat*.80
                gg=rng.normal(0,.13,3); v0=v0+gg; v1=v1+gg*1.6; v0/=np.linalg.norm(v0); v1/=np.linalg.norm(v1)
                Q=[p0]
                for j in range(1,SEG+1):
                    t=j/SEG; t=t**.9; v=v0*(1-t)+v1*t; Q.append(Q[-1]+v/np.linalg.norm(v)*lung/SEG)
                Q=np.array(Q)
                if punta is None: punta=Q[-1]
                else: Q+=((punta-Q[-1])*rng.uniform(.55,.95))[None]*(np.linspace(0,1,SEG+1)**1.8)[:,None]   # le punte si cercano
                g=rng.uniform(.034,.050)/1000*(1 if su else .72); i1=len(CV)
                lk=C+asse*.3
                for j in range(SEG+1):
                    u=Q[min(j+1,SEG)]-Q[max(j-1,0)]; la=np.cross(u,lk-Q[j]); la/=max(np.linalg.norm(la),1e-9)
                    la*=g*[.9,1,.98,.93,.84,.70,.52,.30,.04][j]
                    CV+= [Q[j]-la,Q[j]+la]; CU+=[(0,j/SEG,np.linalg.norm(la)*1e4),(1,j/SEG,np.linalg.norm(la)*1e4)]; CT+=[p0,p0]
                CF+=[(i1+2*j,i1+2*j+1,i1+2*j+3,i1+2*j+2) for j in range(SEG)]; fatti+=1
    print(lato,'raggio',round(R*1000,2),'gap medio mm',round(np.nanmean(T-R)*1000,2))
UV_=np.array(UV_); CV=np.array(CV); CT=np.array(CT); CU=np.array(CU)
Mt=np.array(testa.matrix_world); It=np.linalg.inv(Mt)
albt=cKDTree(Bt@Mt[:3,:3].T+Mt[:3,3])
def chiavi(o,P,rif,nomi):
    d,i=albt.query(rif,k=4); w=1/np.maximum(d,1e-5); w/=w.sum(1)[:,None]
    o.shape_key_add(name='Basis')
    for k in tk[1:]:
        if k.name in nomi:
            dl=((co(k.data,nt)-Bt)[i]*w[...,None]).sum(1); kk=o.shape_key_add(name=k.name); kk.data.foreach_set('co',(P+dl).astype('f').ravel()); kk.value=0
cig=bpy.data.objects['wren_ciglia']; nomi=[k.name for k in cig.data.shape_keys.key_blocks]; assert np.allclose(np.array(cig.matrix_world),np.eye(4),atol=1e-5)
m=bpy.data.meshes.new('wren_ciglia_2'); m.from_pydata(CV.tolist(),[],CF); m.shade_smooth(); m.materials.append(cig.data.materials[0])
ix=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',ix)
m.uv_layers.new(name='UV').data.foreach_set('uv',CU[ix][:,:2].astype('f').ravel()); m.uv_layers.new(name='larghezza').data.foreach_set('uv',CU[ix][:,[2,1]].astype('f').ravel())
cig.shape_key_clear(); cig.data=m; (cig.vertex_groups.get('DEF-head') or cig.vertex_groups.new(name='DEF-head')).add(list(range(len(CV))),1.0,'REPLACE'); chiavi(cig,CV,CT,nomi)
# striscia
m=bpy.data.meshes.new('wren_umido'); m.from_pydata(UV_.tolist(),[],UF); m.shade_smooth()
o=bpy.data.objects.new('wren_umido',m); cig.users_collection[0].objects.link(o); o.parent=cig.parent; o.matrix_world=cig.matrix_world
c=m.color_attributes.new('Color','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.array(UC,'f').ravel())
m.uv_layers.new(name='UV')
o.vertex_groups.new(name='DEF-head').add(list(range(len(UV_))),1.0,'REPLACE'); chiavi(o,UV_,UV_,nomi)
for md in cig.modifiers:
    if md.type=='ARMATURE': x=o.modifiers.new('ossa','ARMATURE'); x.object=md.object
# normali verso fuori
import bmesh; bm=bmesh.new(); bm.from_mesh(m); f0=bm.faces[:][N//4]; 
C0=np.array(UV_[:N*6]).mean(0); s=np.dot(np.array(f0.normal),np.array(f0.calc_center_median())-np.array([-.031,-.076,1.687]))
if s<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(m)
bm.free(); print('normali girate',s<0)
mt=bpy.data.materials.new('wren_umido'); mt.use_nodes=True; nt_=mt.node_tree; b=nt_.nodes['Principled BSDF']; a=nt_.nodes.new('ShaderNodeVertexColor'); a.layer_name='Color'
nt_.links.new(a.outputs['Color'],b.inputs['Base Color']); nt_.links.new(a.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.12; b.inputs['Specular IOR Level'].default_value=.6
m.materials.append(mt)
print('OK ciglia',len(CV)//(2*SEG+2),'triangoli',len(CF)*2,'striscia',len(UF)*2)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=False)
