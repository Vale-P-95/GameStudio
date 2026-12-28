"""52 espressioni (nomi ARKit) sulla testa di Wren, piu' denti, gengive e lingua.
Legge testa3.blend, base.pkl, fine.pkl, orli2.pkl, occhi.pkl; scrive testa4.blend"""
import bpy,bmesh,pickle,math,numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
U=359.;L=lambda f:pickle.load(open('/tmp/wren-testa/'+f,'rb'))
B,FI,OR,OC=L('base.pkl'),L('fine.pkl'),L('orli2.pkl'),L('occhi.pkl')
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/testa3.blend');o=bpy.data.objects['wren_testa'];me=o.data;n=len(me.vertices)
def vert(m):x=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',x);return x.reshape(-1,3).astype(float)
V=vert(me);P,F,G,us,ff,Y=B['P'],B['F'],B['G'],np.array(FI['us']),FI['ff'],FI['Y'];X=P[us]
dep=bpy.context.evaluated_depsgraph_get
def fitto(a):   # stesso operatore di suddivisione della testa
    q=bpy.data.meshes.new('t');q.from_pydata(np.asarray(a,float).tolist(),[],ff);b=bpy.data.objects.new('t',q);bpy.context.scene.collection.objects.link(b);k=b.modifiers.new('s','SUBSURF');k.levels=1
    r=bpy.data.meshes.new_from_object(b.evaluated_get(dep()));x=vert(r);bpy.data.objects.remove(b);bpy.data.meshes.remove(r);return x
assert len(fitto(X))==n
zm0=V[np.argsort(np.abs(FI['bocca']-.5)+9*(np.abs(V[:,0])>.03))[:1],2]
def cavita(V):
    me.update();Nn=np.array([v.normal[:] for v in me.vertices]);b=FI['bocca']>.55;W=V.copy()*U
    nb=[[] for _ in range(n)]
    for k in me.edges:i,j=k.vertices;nb[i].append(j);nb[j].append(i)
    coda=list(np.where(b)[0]);n0=len(coda);cen=FI['bocca']
    while coda:
        i=coda.pop()
        for j in nb[i]:
            if not b[j] and W[j,1]>-80 and abs(W[j,0])<40 and Nn[j]@np.array([0,-1,0])<2 and FI['dentro'][j]>-1 and np.linalg.norm(W[j]-[0,-70,180])<48:b[j]=True;coda.append(j)
    print('cavita vertici',n0,b.sum(),'estremi',W[b].min(0).round(),W[b].max(0).round())
    lip=V[(np.abs(V[:,0])<.02)&(np.abs(V[:,2]*U-174.5)<8)][:,1].min()*U;y0=lip+12.5;zm=174.5;x=np.abs(W[:,0]);q=np.clip((x+0)/28.5,0,1);yw=y0-3.2+44*(1-np.sqrt(np.clip(1-q**2.15,0,1)))
    dz=np.abs(W[:,2]-zm);sf=np.clip((dz-1.5)/5,0,1);sf=sf*sf*(3-2*sf);fr=1.-((Nn[:,1]<-.2)&(W[:,1]>lip+22+.30*x));T=W.copy();T[:,1]=np.where(fr>.5,np.minimum(W[:,1],yw),np.maximum(W[:,1],-38.));T[:,0]=np.sign(W[:,0])*np.maximum(x,np.where((x>9),np.minimum(x*1.25,29.5),x))
    # non troppo alta ne' bassa, e sempre 3,5 mm sotto la pelle
    e_=W[:,2]-zm;T[:,2]=zm+np.where(np.abs(e_)>17,np.sign(e_)*(17+(np.abs(e_)-17)*.12),e_)
    from mathutils.bvhtree import BVHTree;from mathutils import Vector
    PF=BVHTree.FromPolygons((V*U).tolist(),[tuple(p.vertices) for p in me.polygons if not b[list(p.vertices)].any()])
    for i in np.where(b)[0]:
        for _ in range(3):
            h=PF.ray_cast(Vector((T[i,0],-300,T[i,2])),Vector((0,1,0)))[0]
            if h is not None and h.y<-55:T[i,1]=max(T[i,1],h.y+3.5)
            p,nn,_,dd=PF.find_nearest(Vector(T[i]));gi=(Vector(T[i])-p)@nn
            if gi>-3.2:T[i]+=np.array(nn)*(-3.2-gi)
    w=(b*np.maximum(sf,(fr<.5)*1.))[:,None];W=W+(T-W)*w
    e=np.array([k.vertices[:] for k in me.edges]);import scipy.sparse as sp;A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();L_=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    lib=(b&(np.abs(W[:,2]-zm)>4))[:,None]*.5
    for _ in range(12):W=W+(L_@W-W)*lib
    return W/U
V=cavita(V);me.vertices.foreach_set('co',V.astype('f').ravel());me.update()
o.shape_key_add(name='Basis');N={};giri=fitto(np.c_[FI['orlo'][:len(Y)]]*0+0*X) if False else None
# palpebre: distanza dagli orli, per la chiusura costruita sul bulbo
def chiusura(k):
    c,R=np.array(OC[k][0]),OC[k][1];sg=1 if k=='l' else -1;q=np.linspace(0,1,120);r=[]
    for ramo in OR[k][:2]:
        p=np.array(ramo,float);p=p if (p[0]-p[-1])[0]*sg<0 else p[::-1];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s/=s[-1];r.append(np.stack([np.interp(q,s,p[:,i]) for i in range(3)],1))
    su,giu=r;linea=giu*.86+su*.14   # la palpebra superiore fa quasi tutta la strada
    v=linea-c;d=np.linalg.norm(v,axis=1);ro=np.linalg.norm(su-c,axis=1);linea=c+v/d[:,None]*ro[:,None]
    D=np.zeros_like(V)
    for p,seg,rag in((su,1,15.),(giu,-1,9.)):
        dd=linea-p;dist,j=cKDTree(p).query(V,k=4);w=1/(dist+5e-4)**2;w/=w.sum(1)[:,None];x=(dd[j]*w[...,None]).sum(1);dz=(V[:,2]-p[j[:,0],2])*seg*U
        # sopra l'orlo la pelle segue e sfuma; sotto (dentro) segue per intero
        f=np.where(dz>=-.3,np.clip(1-dist[:,0]*U/rag,0,1),np.clip(1-dist[:,0]*U/4,0,1));f=f*f*(3-2*f)
        meta=(su[j[:,0],2]+giu[j[:,0],2])/2;lato=(V[:,2]>meta) if seg==1 else (V[:,2]<=meta);D+=x*(f*lato*(V[:,1]<c[1]+.01))[:,None]
    return D
def fuori(Q,base):   # le palpebre scivolano sul bulbo, mai dentro
    for k,(c,R) in OC.items():
        c=np.array(c);d=Q-c;r=np.linalg.norm(d,axis=1);r0=np.linalg.norm(base-c,axis=1);m=(r<R*1.10)&(d[:,1]<R*.15);lim=np.minimum(r0,R*1.10);z=m&(r<np.maximum(lim*.0+R*1.028,0))&(r0>=R*1.0);Q[z]=c+d[z]/r[z,None]*np.maximum(R*1.028,np.minimum(r0[z],R*1.05))[:,None]
    return Q
nomi=sorted(B['U']);KS={}
for nome in nomi:
    d=fitto(B['U'][nome][us])
    if nome.startswith('eyeBlink'):
        k='l' if nome.endswith('Left') else 'r';g=np.linalg.norm(d,axis=1).max();c=np.array(OC[k][0]);lon=np.clip((np.linalg.norm((V-c),axis=1)*U-16)/8,0,1)[:,None];d=d*lon*.5+chiusura(k)
    Q=V+d
    if 'eye' in nome.lower() or 'Squint' in nome or 'brow' in nome:Q=fuori(Q,V)
    KS[nome]=Q-V
for nome in nomi:
    s=o.shape_key_add(name=nome,from_mix=False);s.data.foreach_set('co',(V+KS[nome]).astype('f').ravel())
# ciglia, seguono l'orlo
def segui(ob,k=6):
    m=vert(ob.data)+0;mw=np.array(ob.matrix_world);W=m@mw[:3,:3].T+mw[:3,3];dist,j=cKDTree(V).query(W,k=k);w=1/(dist+2e-4)**2;w/=w.sum(1)[:,None];ob.shape_key_add(name='Basis')
    for nome in nomi:
        d=(KS[nome][j]*w[...,None]).sum(1)
        if np.abs(d).max()>2e-4:s=ob.shape_key_add(name=nome,from_mix=False);s.data.foreach_set('co',(m+d).astype('f').ravel())
ci=bpy.data.objects['wren_ciglia'];co=vert(ci.data)
# ogni ciglio segue la sua radice: gruppi di 9 vertici (8 + punta)
rad=co.reshape(-1,9,3)[:,:2].mean(1);dist,j=cKDTree(V).query(rad,k=6);w=1/(dist+2e-4)**2;w/=w.sum(1)[:,None];ci.shape_key_add(name='Basis')
for nome in nomi:
    d=np.repeat((KS[nome][j]*w[...,None]).sum(1),9,axis=0)
    if np.abs(d).max()>2e-4:s=ci.shape_key_add(name=nome,from_mix=False);s.data.foreach_set('co',(co+d).astype('f').ravel())
# --- bocca: denti uno per uno, gengive, lingua
ix=lambda g:np.array(sorted({j for f,k in zip(F,G) if k==g for j in f}))
hu,hl,ht=ix('helper-upper-teeth'),ix('helper-lower-teeth'),ix('helper-tongue')
lab=np.where((FI['bocca'][:]>.5))[0] if len(FI['bocca'])==n else None
vic=np.linalg.norm(X-P[hu].mean(0)-[0,-.06,0],axis=1)<.11;sp=(Y-X)[vic].mean(0);print('spostamento bocca mm',sp*U)
um=P[hu]+sp;lm=P[hl]+sp;labbro=V[(np.abs(V[:,0])<.02)&(np.abs(V[:,2]-(um[:,2].min()+lm[:,2].max())/2)<.03)][:,1].min();print('labbro y',labbro*U,'denti y',um[:,1].min()*U,'z',um[:,2].min()*U,lm[:,2].max()*U)
def mat(nome,col,ru,ss=0,scala=.003):
    m=bpy.data.materials.new(nome);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ru;b.inputs['Subsurface Weight'].default_value=ss;b.inputs['Subsurface Scale'].default_value=scala;return m
MD,MG,ML=mat('wren_denti',(.62,.52,.38),.18,.15,.002),mat('wren_gengive',(.36,.10,.085),.25,.25),mat('wren_lingua',(.40,.125,.11),.35,.25)
# larghezza e altezza (mm) dal centro verso il fondo
SU=[(8.5,10.2),(6.6,9.0),(7.6,10.3),(7.,8.2),(6.8,7.8),(10.2,7.2),(9.6,6.8)];GIU=[(5.4,8.8),(5.9,9.),(6.9,10.2),(7.,8.4),(7.1,7.8),(11.,7.2),(10.4,6.8)]
def arcata(meta,sopra,y0,zt):
    # parabola: larga 27 mm a lato in fondo, profonda 40
    a=np.linspace(0,1,400);lar=(25.5 if sopra else 23.8);prof=43.;x=lar*np.sin(a*math.pi/2)**.92;y=prof*(1-np.cos(a*math.pi/2))**1.02;s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    v,f,r=[],[],0.;rg=np.random.default_rng(5 if sopra else 6)
    for i,(w,h) in enumerate(meta):
        for sg in(1,-1):
            c=r+w/2;px,py=np.interp(c,s,x)*sg,np.interp(c,s,y);q=np.interp(c+.5,s,x)*sg-px,np.interp(c+.5,s,y)-py;t=np.array([q[0],q[1],0]);t/=np.linalg.norm(t);t*=sg;fu=np.array([t[1],-t[0],0]);sp_=(7. if i<2 else 7.8 if i<3 else 8.8 if i<5 else 10.5)*.5
            if not sopra and i<2:sp_=3.
            b0=len(v);NU,NV=14,9;dz=rg.normal(0,.18);to=rg.normal(0,.035)
            for iv in range(NV+1):
                vv=iv/NV   # 0 colletto, 1 margine
                lw=w*.5*(.80+.20*math.sin(min(vv*1.25,1)*math.pi/2))*(1-.10*max(0,vv-.82)/.18);la=sp_*(1.-.62*vv**1.15 if i<3 else 1-.10*vv);z=-h*(vv-.0)
                if vv>=1:lw*=.86;la*=.72
                if i==2:lw*=1-.38*max(0,vv-.72)/.28
                for iu in range(NU):
                    an=2*math.pi*iu/NU;cx,cy=math.cos(an),math.sin(an);e=.62;ex=math.copysign(abs(cx)**e,cx)*lw;ey=math.copysign(abs(cy)**e,cy)*la
                    if ey>0:ey+=.5*math.sin(vv*math.pi)*(1-(ex/lw)**2 if lw else 0)
                    zz=z*(1 if sopra else -1)
                    if i>=3 and vv>=1:zz-=(.9*abs(math.sin(an*2)))*(-1 if sopra else 1)*-1*.0
                    pos=np.array([px,py,0])+t*(ex*math.cos(to)-ey*math.sin(to))+fu*(ey*math.cos(to)+ex*math.sin(to));v.append((pos[0],y0+pos[1],zt+zz+dz))
            for iv in range(NV):
                for iu in range(NU):a=b0+iv*NU+iu;b_=b0+iv*NU+(iu+1)%NU;f.append((a,b_,b_+NU,a+NU))
            f.append(tuple(b0+NV*NU+iu for iu in range(NU)));f.append(tuple(b0+iu for iu in range(NU))[::-1])
        r+=w*1.0
    # gengiva: fascia che segue i colletti, con le papille fra un dente e l'altro
    gv,gf=[],[];M=121;fine=sum(w for w,h in meta)+1.5;con=np.cumsum([0]+[w for w,h in meta]);NG=12
    for i in range(M):
        u=(i/(M-1)*2-1)*fine;sg=1 if u>=0 else -1;c=min(abs(u),s[-1]-.6);px,py=np.interp(c,s,x)*sg,np.interp(c,s,y);d=np.abs(con-c).min();pap=1.9*math.exp(-(d/1.3)**2);q=np.array([np.interp(c+.5,s,x)-np.interp(c-.5+0,s,x) if c>.5 else 1,np.interp(c+.5,s,y)-np.interp(max(c-.5,0),s,y),0.]);q/=np.linalg.norm(q);fu=np.array([q[1]*sg,-q[0],0])
        for k in range(NG):
            an=2*math.pi*k/NG;la=3.4 if c<20 else 5.2;zz=4.4*math.sin(an);e=la*math.cos(an);zz=zz if zz>0 else zz*.42-pap*(1 if math.sin(an)<-.2 else 0);pos=np.array([px,py,0])+fu*e;gv.append((pos[0],y0+pos[1],zt+(1.6+zz)*(1 if sopra else -1)))
    for i in range(M-1):
        for k in range(NG):a=i*NG+k;b_=i*NG+(k+1)%NG;gf.append((a,b_,b_+NG,a+NG))
    gf+=[tuple(range(NG)),tuple((M-1)*NG+k for k in range(NG))[::-1]]
    return v,f,gv,gf
y0=(labbro*U)+12.5;zm=(um[:,2].min()+lm[:,2].max())/2*U;print('z contatto',zm)
pezzi=[]
for sopra,meta in((True,SU),(False,GIU)):
    zt=zm+(4.9 if sopra else -10.6);v,f,gv,gf=arcata(meta,sopra,y0+(0 if sopra else 2.6),zt);pezzi.append((v,f,0,'su' if sopra else 'giu'));pezzi.append((gv,gf,1,'su' if sopra else 'giu'))
tf=[f for f,k in zip(F,G) if k=='helper-tongue'];rt={j:i for i,j in enumerate(ht)};tv=(P[ht]+sp)*U;tv[:,1]+=y0-(um[:,1].min()*U)+1.5;tv[:,2]+=(zm-13.)-(lm[:,2].mean()*U)+1.
pezzi.append((tv.tolist(),[tuple(rt[j] for j in f) for f in tf],2,'lingua'))
VV,FF,MI,TI=[],[],[],[]
for v,f,m,t in pezzi:b=len(VV);VV+=[tuple(np.array(x)/U) for x in v];FF+=[tuple(b+j for j in q) for q in f];MI+=[m]*len(f);TI+=[t]*len(v)
d=bpy.data.meshes.new('wren_bocca');d.from_pydata(VV,[],FF);[d.materials.append(m) for m in(MD,MG,ML)];d.polygons.foreach_set('material_index',MI);d.update()
bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(d);bm.free();d.shade_smooth();bo=bpy.data.objects.new('wren_bocca',d);bpy.context.scene.collection.objects.link(bo);bo.shape_key_add(name='Basis');Z=np.array(VV);TI=np.array(TI)
def rigido(a,b):ca,cb=a.mean(0),b.mean(0);u,s,vt=np.linalg.svd((a-ca).T@(b-cb));R=vt.T@np.diag([1,1,np.sign(np.linalg.det(vt.T@u.T))])@u.T;return lambda x:(x-ca)@R.T+cb
for nome in nomi:
    D=B['U'][nome];Q=Z.copy()
    if np.abs(D[hl]).max()>3e-4:Q[TI=='giu']=rigido(lm,lm+D[hl])(Z[TI=='giu'])
    if np.abs(D[ht]).max()>3e-4:Q[TI=='lingua']+=D[ht]
    if np.abs(Q-Z).max()>3e-4:s=bo.shape_key_add(name=nome,from_mix=False);s.data.foreach_set('co',Q.astype('f').ravel());print('bocca:',nome,end=' ')
for k in 'lr':bpy.data.objects['wren_caruncola_'+k].name='wren_caruncola_'+k
print('\ntri bocca',sum(len(f)-2 for f in FF))
for ob in bpy.data.objects:
    if ob.type=='MESH' and ob.data.shape_keys:
        for k in ob.data.shape_keys.key_blocks:k.value=0.
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/testa4.blend')
