"""Scheletro comune (53 ossa del manichino) adattato alle basi in posa ad A, pesi, clip UAL1/UAL2 e deformazione in numpy.
Coordinate interne: Blender (Z su, fronte -Y). Il manichino e' glTF (Y su, fronte +Z): conversione con G."""
import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
import json,struct,numpy as np
from paes import *
from parti import sm
G=np.array([[1,0,0],[0,0,-1],[0,1,0.]])           # glTF -> Blender
def leggi(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bn=b[20+n+8:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; t={5126:'f4',5123:'u2',5121:'u1',5125:'u4'}[a['componentType']]
        return np.frombuffer(bn,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k).astype(float)
    return j,acc
def q2m(q):
    x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def m2q(M):
    from scipy.spatial.transform import Rotation as R; return R.from_matrix(M).as_quat()
J1,A1=leggi(W+'raw/ual1.glb'); J2,A2=leggi(W+'raw/ual2.glb')
_N=J1['nodes']; _par={c:i for i,q in enumerate(_N) for c in q.get('children',[])}
OSSA=['root']+[_N[i]['name'] for i in J1['skins'][0]['joints'] if _N[i]['name']!='root']
_id={q['name']:i for i,q in enumerate(_N) if 'name' in q}
PADRE=[-1]+[OSSA.index(_N[_par[_id[o]]]['name']) for o in OSSA[1:]]
RQ=np.array([_N[_id[o]].get('rotation',[0,0,0,1]) for o in OSSA]); RT=np.array([_N[_id[o]].get('translation',[0,0,0]) for o in OSSA],float)
assert all(np.allclose(_N[_id[o]].get('scale',[1,1,1]),1,atol=1e-3) for o in OSSA)
def fk(R,T):
    """R (B,3,3) e T (B,3) locali -> globali"""
    GR=np.zeros((len(OSSA),3,3));GT=np.zeros((len(OSSA),3))
    for i,p in enumerate(PADRE):
        if p<0: GR[i],GT[i]=R[i],T[i]
        else: GR[i]=GR[p]@R[i]; GT[i]=GT[p]+GR[p]@T[i]
    return GR,GT
MR,MT=fk(q2m(RQ),RT)                                 # manichino a riposo (T), glTF
UAL2={'root':'root','pelvis':'DEF-hips','spine_01':'DEF-spine.001','spine_02':'DEF-spine.002','spine_03':'DEF-spine.003','neck_01':'DEF-neck','Head':'DEF-head'}
for a,b in(('clavicle','shoulder'),('upperarm','upper_arm'),('lowerarm','forearm'),('hand','hand'),('thigh','thigh'),('calf','shin'),('foot','foot'),('ball','toe')):
    for s in 'lr': UAL2[f'{a}_{s}']=f'DEF-{b}.{s.upper()}'
for a,b in(('index','f_index'),('middle','f_middle'),('ring','f_ring'),('pinky','f_pinky'),('thumb','thumb')):
    for k in '123':
        for s in 'lr': UAL2[f'{a}_0{k}_{s}']=f'DEF-{b}.0{k}.{s.upper()}'
def clip(nome,fps=30):
    """rotazioni locali (T,B,4) e posizione delle anche (T,3) campionate"""
    from scipy.spatial.transform import Rotation as R,Slerp
    for J,A,mp in((J1,A1,None),(J2,A2,UAL2)):
        an=[a for a in J['animations'] if a['name']==nome]
        if an: break
    an=an[0]; dur=max(J['accessors'][s['input']]['max'][0] for s in an['samplers']); n=max(2,int(round(dur*fps))+1); tt=np.linspace(0,dur,n)
    Q=np.repeat(RQ[None],n,0); H=np.repeat(RT[OSSA.index('DEF-hips')][None],n,0); RO=np.zeros((n,3))
    for c in an['channels']:
        nm=J['nodes'][c['target']['node']]['name']; nm=mp.get(nm) if mp else nm
        if nm not in OSSA: continue
        s=an['samplers'][c['sampler']]; t,v=A(s['input'])[:,0],A(s['output']); p=c['target']['path']
        if s.get('interpolation')=='CUBICSPLINE': v=v[1::3]
        if p=='rotation': Q[:,OSSA.index(nm)]=np.repeat(v[:1],n,0) if len(t)<2 else Slerp(t,R.from_quat(v))(tt.clip(t[0],t[-1])).as_quat()
        elif p=='translation' and nm in('DEF-hips','root'):
            w=np.stack([np.interp(tt,t,v[:,k]) for k in range(3)],1)
            if nm=='root': RO=w
            else: H=w
    return tt,Q,H,RO
BRACCIO=['DEF-shoulder.R','DEF-upper_arm.R','DEF-forearm.R','DEF-hand.R']+[o for o in OSSA if ('f_' in o or 'thumb' in o) and o.endswith('.R')]
def _specchia_braccio(Q):
    """rotazioni locali del braccio destro = specchio del sinistro (T,B,4)"""
    M=np.diag([-1.,1,1]); Z=Q.copy(); Li=lambda o:OSSA.index(o[:-1]+'L')
    for o in BRACCIO:
        r,l=OSSA.index(o),Li(o); pr,pl=PADRE[r],PADRE[l]; mr=MR[l].T@M@MR[r]; mp=MR[pl].T@M@MR[pr]; Z[:,r]=m2q(mp.T@q2m(Q[:,l])@mr)
    return Z
_clip0=clip
def clip(nome,fps=30):
    """come _clip0, piu' le varianti col bastone: corpo della clip e braccio destro che regge un'asta verticale"""
    if nome=='Idle_Carry_Loop':                      # ferma con la cesta: corpo di Idle, braccia della camminata col carico
        tt,Q,H,RO=_clip0('Idle_Loop',fps); _,B,_,_=_clip0('Walk_Carry_Loop',fps); Q=Q.copy(); q=m2q(np.array([__import__('scipy.spatial.transform',fromlist=['Rotation']).Rotation.from_quat(B[:,i]).mean().as_matrix() for i in range(len(OSSA))]))
        for i,o in enumerate(OSSA):
            if any(k in o for k in('shoulder','arm','hand','f_','thumb')): Q[:,i]=q[i]
        return tt,Q,H,RO
    if nome not in('Idle_Staff_Loop','Walk_Staff_Loop'): return _clip0(nome,fps)
    tt,Q,H,RO=_clip0('Idle_Loop' if nome[0]=='I' else 'Walk_Loop',fps); _,B,_,_=_clip0('Idle_Torch_Loop',fps); B=_specchia_braccio(B); q=B[0]; Q=Q.copy()
    for o in BRACCIO: Q[:,OSSA.index(o)]=q[OSSA.index(o)]
    return tt,Q,H,RO
# ---- giunti delle basi (lato sinistro del personaggio, x>0; il destro e' specchiato)
GI=dict(
 pim=dict(shoulder=(.018,-.020,.822),upper_arm=(.106,.004,.792),forearm=(.203,-.006,.625),hand=(.266,-.068,.508),thigh=(.064,.004,.500),shin=(.071,.002,.285),foot=(.080,.030,.062),toe=(.088,-.052,.016),toe_f=(.092,-.115,.016),
  hips=(0,.010,.492),spine1=(0,-.008,.562),spine2=(0,-.012,.630),spine3=(0,-.010,.705),neck=(0,.004,.845),head=(0,.004,.915),head_f=(0,0,1.30),
  f_index=((.309,-.112,.456),(.307,-.115,.422),(.300,-.117,.396),(.297,-.118,.374)),f_middle=((.313,-.082,.460),(.312,-.082,.420),(.303,-.082,.387),(.297,-.082,.363)),
  f_ring=((.313,-.052,.455),(.313,-.050,.425),(.306,-.049,.400),(.300,-.049,.380)),thumb=((.254,-.095,.490),(.252,-.110,.462),(.250,-.118,.440),(.250,-.121,.419))),
 uomo=dict(shoulder=(.03,-.02,1.335),upper_arm=(.215,.062,1.270),forearm=(.356,.055,.985),hand=(.400,-.045,.800),thigh=(.100,.010,.800),shin=(.118,.030,.457),foot=(.138,.066,.095),toe=(.165,-.055,.028),toe_f=(.180,-.145,.028),
  hips=(0,.010,.787),spine1=(0,-.015,.905),spine2=(0,-.012,1.015),spine3=(0,.004,1.135),neck=(0,.045,1.375),head=(0,.030,1.455),head_f=(0,0,1.70),
  f_index=((.389,-.150,.673),(.388,-.152,.620),(.374,-.152,.580),(.357,-.150,.550)),f_middle=((.418,-.115,.673),(.415,-.118,.615),(.392,-.124,.567),(.368,-.126,.537)),
  f_ring=((.445,-.083,.673),(.440,-.084,.620),(.410,-.088,.567),(.378,-.090,.533)),f_pinky=((.465,-.048,.675),(.462,-.043,.635),(.445,-.039,.595),(.430,-.036,.565)),thumb=((.352,-.110,.752),(.326,-.135,.700),(.316,-.145,.662),(.305,-.148,.630))),
 donna=dict(shoulder=(.02,-.03,1.395),upper_arm=(.142,.016,1.350),forearm=(.250,.012,1.085),hand=(.314,-.068,.895),thigh=(.078,.004,.930),shin=(.084,.012,.531),foot=(.088,.045,.104),toe=(.103,-.060,.022),toe_f=(.110,-.130,.022),
  hips=(0,.012,.915),spine1=(0,-.022,1.045),spine2=(0,-.034,1.155),spine3=(0,-.020,1.275),neck=(0,.020,1.440),head=(0,.008,1.530),head_f=(0,0,1.75),
  f_index=((.358,-.1145,.838),(.360,-.118,.800),(.350,-.119,.770),(.338,-.119,.746)),f_middle=((.362,-.0965,.840),(.364,-.0965,.797),(.353,-.0965,.763),(.340,-.0965,.738)),
  f_ring=((.363,-.077,.838),(.364,-.076,.797),(.354,-.0755,.765),(.341,-.0755,.741)),f_pinky=((.362,-.058,.833),(.363,-.0555,.803),(.356,-.0545,.780),(.346,-.0545,.760)),thumb=((.297,-.098,.870),(.294,-.112,.838),(.297,-.119,.818),(.299,-.121,.798))))
def giunti(n):
    """dizionario osso -> (testa, coda) in coordinate Blender"""
    g=GI[n]; R={'root':((0,0,0),(0,-.1,0))}; g=dict(g); g.setdefault('f_pinky',g['f_ring'])
    c=[g[k] for k in('hips','spine1','spine2','spine3','neck','head','head_f')]
    for a,b,o in zip(c,c[1:],('DEF-hips','DEF-spine.001','DEF-spine.002','DEF-spine.003','DEF-neck','DEF-head')): R[o]=(a,b)
    for s,l in((1,'L'),(-1,'R')):
        f=lambda q:(s*q[0],q[1],q[2]); e=f
        kn=np.mean([g[k][0] for k in('f_index','f_middle','f_ring','f_pinky')],0)
        for o,a,b in(('shoulder',g['shoulder'],g['upper_arm']),('upper_arm',g['upper_arm'],g['forearm']),('forearm',g['forearm'],g['hand']),('hand',g['hand'],kn),('thigh',g['thigh'],g['shin']),('shin',g['shin'],g['foot']),('foot',g['foot'],g['toe']),('toe',g['toe'],g['toe_f'])): R[f'DEF-{o}.{l}']=(f(a),f(b))
        for o in('f_index','f_middle','f_ring','f_pinky','thumb'):
            for k in range(3): R[f'DEF-{o}.0{k+1}.{l}']=(f(g[o][k]),f(g[o][k+1]))
    return {k:np.array(v,float) for k,v in R.items()}
def ruota(a,b):
    a,b=a/np.linalg.norm(a),b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def lega(R):
    """matrici di legame (glTF): orientamento del manichino portato sulla posa del modello con la rotazione minima. Ritorna BR,BT"""
    n=len(OSSA); BR=np.zeros((n,3,3));BT=np.zeros((n,3));Al=np.zeros((n,3,3)); giro={}
    for i,o in enumerate(OSSA):
        t,c=R[o]@G                                   # Blender->glTF: G^T applicata a destra
        BT[i]=t; p=PADRE[i]
        if p<0 or o in('DEF-hips','DEF-spine.001','DEF-spine.002','DEF-spine.003','DEF-neck','DEF-head'): Al[i]=np.eye(3)
        elif 'shoulder' in o: Al[i]=np.eye(3)
        elif 'foot' in o or 'toe' in o:
            q=R['DEF-foot.'+o[-1]]@G; w=q[1]-q[0]; a=np.arctan2(w[0],w[2]); Al[i]=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
        else:
            base=np.eye(3) if ('upper_arm' in o or 'thigh' in o) else Al[p]
            d=base@MR[i][:,1]; Al[i]=ruota(d,c-t)@base
            if 'hand' in o:                          # torsione: linea delle nocche
                l=o[-1]; a=R[f'DEF-f_index.01.{l}'][0]@G-R[f'DEF-f_ring.01.{l}'][0]@G; b=Al[i]@(MT[OSSA.index(f'DEF-f_index.01.{l}')]-MT[OSSA.index(f'DEF-f_ring.01.{l}')]); ax=(c-t)/np.linalg.norm(c-t); a-=ax*(a@ax); b-=ax*(b@ax)
                Al[i]=ruota(b,a)@Al[i]; giro[o]=np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
        BR[i]=Al[i]@MR[i]
    return BR,BT,giro
def riposo(BR,BT):
    """traslazioni locali della posa T: scostamenti del modello, rotazioni del manichino"""
    T=np.zeros_like(BT)
    for i,p in enumerate(PADRE): T[i]=BT[i] if p<0 else BR[p].T@(BT[i]-BT[p])
    return T
def posa(Q,hip,BR,BT,T,scala,Wt,P):
    """P (n,3) Blender in legame -> deformati"""
    TT=T.copy(); h=OSSA.index('DEF-hips'); TT[h]=hip*scala; GR,GT=fk(q2m(Q),TT); M=np.einsum('bij,bkj->bik',GR,BR); D=GT-np.einsum('bij,bj->bi',M,BT); X=P@G
    Y=np.zeros_like(X)
    for b in range(len(OSSA)):
        w=Wt[:,b]; k=w>1e-4
        if k.any(): Y[k]+=w[k,None]*(X[k]@M[b].T+D[b])
    return Y@G.T,GR,GT
def rapporto(BT): # gamba del modello / gamba del manichino
    i=OSSA.index('DEF-hips'); return BT[i][1]/MT[i][1]
# ---- pesi
def pesi(n):
    import bmesh
    d=carica(n,'2');P,F,T=d['P'],d['F'],d['testa']; R=giunti(n); q=np.round(P*1e4).astype(int); _,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); f=iv[F]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('b'); me.from_pydata((P[ix]*10).tolist(),[],f.tolist()); me.validate(); ob=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(ob)
    ar=bpy.data.objects.new('a',bpy.data.armatures.new('a')); bpy.context.scene.collection.objects.link(ar); bpy.context.view_layer.objects.active=ar; bpy.ops.object.mode_set(mode='EDIT')
    for o in OSSA[1:]:
        if n=='pim' and 'pinky' in o: continue
        e=ar.data.edit_bones.new(o); e.head,e.tail=(R[o]*10).tolist()
    bpy.ops.object.mode_set(mode='OBJECT'); ob.select_set(True); ar.select_set(True); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    V=np.zeros((len(ix),len(OSSA))); g={v.index:OSSA.index(v.name) for v in ob.vertex_groups}
    for v in me.vertices:
        for a in v.groups: V[v.index,g[a.group]]=a.weight
    s=V.sum(1); buchi=s<.2; print(n,'vertici senza peso dal calore',buchi.sum(),'su',len(s))
    if buchi.any():
        from scipy.spatial import cKDTree; X=P[ix]; _,k=cKDTree(X[~buchi]).query(X[buchi]); V[buchi]=V[~buchi][k]
    V/=V.sum(1,keepdims=True); return V[iv]
def correggi(n,V):
    d=carica(n,'2');P,F,T=d['P'],d['F'],d['testa']; x,y,z=P.T; O=OSSA.index; g=GI[n]; V=V.copy()
    Zt=np.asarray(Image.open(f'{W}base/{n}_testa_zone.png')); Zc=np.asarray(Image.open(f'{W}base/{n}_corpo_zone.png')); zo=np.full(len(P),255,int)
    for Z,m in((Zc,~T),(Zt,T)):
        S=Z.shape[0]; U=d['UV'][m]; c=U.mean(1); l=Z[((1-c[:,1])*S).astype(int).clip(0,S-1),(c[:,0]*S).astype(int).clip(0,S-1)]
        for k in range(3): zo[F[m][:,k]]=l
    # testa rigida: tutto cio' che sta sopra la mandibola, barba e capelli compresi; il collo sfuma
    Hz=g['head'][2]; ht=O('DEF-head'); nk=O('DEF-neck'); te=np.zeros(len(P),bool); te[F[T].ravel()]=True
    veste=te&np.isin(zo,(2,3)); cap=te&~veste
    r=np.hypot(x,y-g['neck'][1]); col=dict(pim=.052,uomo=.092,donna=.060)[n]; giu=dict(pim=.862,uomo=1.385,donna=1.462)[n]; su=dict(pim=.905,uomo=1.47,donna=1.53)[n]
    a=np.maximum(sm(z,giu,su),sm(r,col,col*1.25)*(z>giu-.02)); a[(zo==1)&te]=1
    if n=='uomo': a=np.maximum(a,((y<-.10)&(z>1.385))*1.)
    q=cap; Vn=V[q].copy(); Vn[:,ht]=0; Vn/=Vn.sum(1,keepdims=True)+1e-9; c=a[q,None]; b=sm(z[q],giu-.05,giu)[:,None]; N=np.zeros_like(Vn); N[:,nk]=1; Vn=Vn*(1-b)+N*b; H=np.zeros_like(Vn); H[:,ht]=1; V[q]=Vn*(1-c)+H*c
    q=~cap; V[q,ht]=0; V[q]/=V[q].sum(1,keepdims=True)+1e-9
    if n=='donna':                                    # gonna: passaggio morbido fra le due cosce
        q=(~te)&(zo==4)&(abs(x)<.215)&(z>.20); h=sm(z[q],.78,1.0)[:,None]; s=sm(x[q],-.12,.12); k=.9*sm(-z[q],-.66,-.40); N=np.zeros((q.sum(),len(OSSA)))
        for l,p in(('L',s),('R',1-s)): N[:,O('DEF-thigh.'+l)]=p*(1-k); N[:,O('DEF-shin.'+l)]=p*k
        M=np.zeros_like(N); M[:,O('DEF-hips')]=1; V[q]=N*(1-h)+M*h
    if n=='uomo':                                     # gilet e camicia non seguono le braccia sui fianchi
        q=(z<1.12)&(abs(x)<.245)&(~te); 
        for o in OSSA:
            if any(k in o for k in('arm','hand','f_','thumb')): V[q,O(o)]=0
        V[q]/=V[q].sum(1,keepdims=True)+1e-9
    # levigatura leggera sul corpo, poi 4 influenze
    A=vicini(F,len(P)); m=~te
    for _ in range(3): V2=A@V; V[m]=V[m]*.4+V2[m]*.6
    k=np.argsort(-V,1)[:,4:]; np.put_along_axis(V,k,0,1); V/=V.sum(1,keepdims=True); return V
if __name__=='__main__':
    for n in sys.argv[1:]: V=pesi(n); np.save(f'{W}base/{n}_W0.npy',V.astype('f4')); V=correggi(n,V); np.save(f'{W}base/{n}_W.npy',V.astype('f4')); BR,BT,g=lega(giunti(n)); print(n,'rapporto gambe',rapporto(BT).round(3),g)
