"""colletto.py: colletto dritto del farsetto con cordoncino, colletto di lino della camicia, lacci e occhielli veri sul fianco. Usato da pezzi.py"""
import bpy,bmesh,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import RegularGridInterpolator as RG,PchipInterpolator as PC
C0=np.array([0,.005])
_d=np.load('/tmp/wren-corpo/collo_mis.npz');_r=RG((_d['Z'],np.r_[_d['A'],360.]),np.c_[_d['R'],_d['R'][:,:1]],bounds_error=False,fill_value=None)
per=lambda q:(lambda a,k=PC([0,45,80,120,180],q):k(np.minimum(np.asarray(a)%360,360-np.asarray(a)%360)))
ZB=per([1.389,1.398,1.420,1.450,1.449]);ZT=per([1.428,1.432,1.463,1.486,1.488])
def collo(a,z):return _r((np.clip(z,1.385,1.515),np.asarray(a)%360))
ang=lambda p:np.degrees(np.arctan2(p[...,0],-(p[...,1]-C0[1])))%360
rag=lambda p:np.hypot(p[...,0],p[...,1]-C0[1])
def punto(a,r,z):a=np.radians(a);return np.stack([C0[0]+np.sin(a)*r,C0[1]-np.cos(a)*r,np.broadcast_to(z,np.shape(a))],-1)
def forma(NA,ts,gio,alto=0.,arretra=0.,onda=0.):
    u=np.linspace(0,1,NA);ab=3+arretra+(354-2*arretra)*u;at=40+arretra*.6+(280-1.2*arretra)*u;P=[]
    for t in ts:
        a=ab+(at-ab)*t**1.08;z=ZB(ab)+(ZT(at)+alto-ZB(ab))*t;bo=np.minimum(u,1-u);w=onda*np.sin(u*95)*np.exp(-bo*6)*t**2
        # si apre un poco davanti, aderisce dietro
        P.append(punto(a,collo(a,z)+gio+.0035*np.exp(-bo/.10)*t+.006*np.exp(-t/.16)+w,z+w*.8))
    return np.array(P)
def lamina(nome,P,sp):
    """superficie con spessore verso il collo e bordi arrotondati"""
    H,W=P.shape[:2];c=P.copy();c[...,:2]-=C0;n=c[...,:2]/np.linalg.norm(c[...,:2],axis=-1,keepdims=True);I=P.copy();I[...,:2]-=n*sp;M=P.copy();M[...,:2]-=n*sp*.5
    # giro: esterno in su, orlo, interno in giu'
    top=M[-1].copy();top[:,2]+=sp*.45;righe=np.concatenate([P,top[None],I[::-1]]);h=len(righe);v=righe.reshape(-1,3);f=[]
    for i in range(h-1):
        for j in range(W-1):a=i*W+j;f+=[(a,a+1,a+W+1),(a,a+W+1,a+W)]
    for j,g in((0,0),(W-1,1)):  # testate
        for i in range(H):
            a,b_,c_,d_=i*W+j,(i+1)*W+j,(h-1-i)*W+j,(h-2-i)*W+j
            if b_==d_:t=[(a,b_,c_)]
            else:t=[(a,b_,d_),(a,d_,c_)]
            f+=[x[::-1] if g else x for x in t]
    f=[x[::-1] for x in f] if np.dot(np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]]),np.r_[v[0,:2]-C0,0])<0 else f
    return v,f
def cordone(L,r,k=7,chiudi=True):
    L=np.asarray(L,float);t=np.gradient(L,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];q=np.array([0,0,1.]);n1=np.cross(t,q);b=np.linalg.norm(n1,axis=1)<.2;n1[b]=np.cross(t[b],[1.,0,0]);n1/=np.linalg.norm(n1,axis=1)[:,None]
    for i in range(1,len(n1)):n1[i]=n1[i-1]-(n1[i-1]@t[i])*t[i];n1[i]/=np.linalg.norm(n1[i])
    n2=np.cross(t,n1);r=np.broadcast_to(r,len(L));v=np.concatenate([L[i]+r[i]*(np.cos(g)*n1[i]+np.sin(g)*n2[i])[None] for i in range(len(L)) for g in 2*np.pi*np.arange(k)/k]);f=[]
    for i in range(len(L)-1):
        for j in range(k):a,b_=i*k+j,i*k+(j+1)%k;f+=[(a,b_,b_+k),(a,b_+k,a+k)]
    if chiudi:f+=[(0,j+1,j) for j in range(1,k-1)]+[((len(L)-1)*k,(len(L)-1)*k+j,(len(L)-1)*k+j+1) for j in range(1,k-1)]
    return v,f
def unisci(nome,parti):
    v=[];f=[];n=0
    for a,b in parti:v.append(np.asarray(a));f+=[tuple(int(x)+n for x in y) for y in b];n+=len(a)
    m=bpy.data.meshes.new(nome);m.from_pydata(np.concatenate(v).tolist(),[],f);o=bpy.data.objects.new(nome,m);bpy.context.scene.collection.objects.link(o);return o
def bvh(*oo):
    v=[];f=[];n=0
    for o in oo:v+=[x.co[:] for x in o.data.vertices];f+=[tuple(i+n for i in p.vertices) for p in o.data.polygons];n+=len(o.data.vertices)
    return BVHTree.FromPolygons(v,f)
def togli(o,oltre=.001):
    """via la parte vecchia sopra la cucitura del colletto"""
    bm=bmesh.new();bm.from_mesh(o.data);cond=lambda p:abs(p.x)<.12 and p.z>float(ZB(ang(np.array(p))))+oltre-.012*float(np.exp(-((min(ang(np.array(p)),360-ang(np.array(p)))-48)/22)**4)) and rag(np.array(p))<.115
    bmesh.ops.delete(bm,geom=[x for x in bm.faces if cond(x.calc_center_median())],context='FACES');bm.to_mesh(o.data);bm.free()
def rivolti(o):
    """via i ritagli del bordo che guardano verso il corpo: dietro c'e' gia' il farsetto di sotto"""
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();q=[]
    for f in bm.faces:
        c=f.calc_center_median();r=Vector((c.x,c.y-.02,0))
        if c.z>1.05 and abs(c.x)>.045 and not(.03<c.x<.105 and c.z<1.35 and c.y<-.03) and c.y<.06 and f.normal.dot(r.normalized())<.12:q.append(f)
    bmesh.ops.delete(bm,geom=q,context='FACES');bm.to_mesh(o.data);bm.free();print('ritagli tolti',len(q))
def liscia_fianco(o):
    """i vecchi lacci erano bozzi fusi nel panno: la striscia sotto i lacci nuovi torna una superficie liscia"""
    V=np.array([v.co[:] for v in o.data.vertices]);N=np.array([v.normal[:] for v in o.data.vertices]);x,y,z=V.T;g=lambda x,z:np.stack([np.ones_like(x),x,z,x*x,x*z,z*z,x**3,x*x*z,x*z*z,z**3],1)
    zona=(x>.015)&(x<.115)&(z>1.045)&(z<1.37)&(y<.0)&(N[:,1]<-.25);k=zona.copy()
    for _ in range(6):c=np.linalg.lstsq(g(x[k]*10,z[k]*10-12),y[k],rcond=None)[0];r=y-g(x*10,z*10-12)@c;k=zona&(np.abs(r)<max(.0015,1.6*np.std(r[k])))
    p=g(x*10,z*10-12)@c;w=np.clip((x-.040)/.012,0,1)*np.clip((.118-x)/.012,0,1)*np.clip((z-1.045)/.015,0,1)*np.clip((1.36-z)/.03,0,1)*(np.abs(y-p)<.016);w=w*w*(3-2*w)
    for i in np.where(w>0)[0]:o.data.vertices[i].co.y=y[i]+(p[i]-y[i])*w[i]
    o.data.update();print('fianco lisciato',int((w>.5).sum()),'scarto mm',round(float(np.std(r[k]))*1000,2))
def costruisci(fars,sotto,giacca):
    liscia_fianco(fars);rivolti(fars)
    togli(fars);togli(sotto,-.001);NA=97;ts=np.r_[0,.05,.12,.25,.42,.6,.78,.92,1.]
    P=forma(NA,ts,.0065);B=bvh(fars,sotto);base=P[0].copy()
    # il piede del colletto tocca il farsetto
    a=ang(base);z=base[:,2]-.004;q=[]
    for i in range(NA):
        d=punto(a[i],1.,0.)-np.r_[C0,0];h=[]
        for dz in(0,-.004,-.009,-.015):
            x=B.ray_cast(Vector((C0[0],C0[1],z[i]+dz)),Vector((d[0],d[1],0)),.14)
            if x[0] is not None:h.append(x[3]);break
        q.append(h[0] if h else np.nan)
    q=np.array(q);r0=rag(base);ok=np.isfinite(q);q=np.interp(np.arange(NA),np.where(ok)[0],q[ok]);q=np.clip(q,r0-.001,r0+.030)
    from scipy.ndimage import gaussian_filter1d as g1
    q=g1(q,2.5,mode='nearest')
    for k,t in enumerate(ts):
        s=math.exp(-(t/.17)**1.3);dir_=(P[k][:,:2]-C0)/rag(P[k])[:,None];P[k][:,:2]=C0+dir_*(rag(P[k])*(1-s)+q*s)[:,None]
    sotto_=P[0].copy();sotto_[:,2]-=.018;rf=[]
    for i in range(NA):   # il piede sfuma a filo del panno
        d=punto(a[i],1.,0.)-np.r_[C0,0];x=B.ray_cast(Vector((C0[0],C0[1],sotto_[i,2])),Vector((d[0],d[1],0)),.14);rf.append(x[3] if x[0] is not None else np.nan)
    rf=np.array(rf);r_=rag(sotto_);rf=g1(np.where(np.isfinite(rf)&(np.abs(rf-r_)<.02),rf,r_+.002),1.5,mode='nearest')-.0004;sotto_[:,:2]=C0+(sotto_[:,:2]-C0)*(rf/r_)[:,None];PP=np.concatenate([sotto_[None],P])
    co=unisci('w_colletto',[lamina('c',PP,.0032)])
    fuori=lambda L,d:np.c_[C0+(L[:,:2]-C0)*(1+d/rag(L))[:,None],L[:,2]]
    pi=fuori(P[0],.0012);pi[:,2]-=.001;orl=fuori(P[-1],.0004);orl[:,2]-=.0012
    bordo=np.concatenate([P[1:,0][::1],P[-1,1:-1],P[1:,-1][::-1]]);bordo=fuori(bordo,.0002)
    co2=unisci('w_colletto_bordo',[cordone(pi,.0024),cordone(bordo,.0014,6)])
    ca=unisci('w_colletto_camicia',[lamina('l',forma(NA,np.r_[0,.2,.4,.6,.75,.88,1.],.0032,.0055,2.2,.0011),.0014)])
    # la giacca resta fuori dal colletto
    T=np.array([v.co[:] for v in giacca.data.vertices]);a=ang(T);z=T[:,2];s=np.clip((z-1.385)/.02,0,1)*(np.abs(T[:,0])<.14);al=.0065+.0035+.0045;r1=collo(a,z)+al+.010*np.clip((ZB(a)+.012-z)/.02,0,1);r=rag(T);nuovo=np.maximum(r,r1);d=(nuovo-r)*s
    for i in np.where(d>1e-5)[0]:giacca.data.vertices[i].co.x+=math.sin(math.radians(a[i]))*d[i];giacca.data.vertices[i].co.y-=math.cos(math.radians(a[i]))*d[i]
    print('giacca allargata al collo: vertici',int((d>1e-4).sum()),'max mm',round(d.max()*1000,1))
    # lacci sul fianco sinistro: fessura da z 1.315 a 1.09
    B=bvh(fars,sotto);Z0,Z1,N=1.315,1.085,8;xs=lambda z:.0795+(Z0-z)/(Z0-Z1)*.0135
    def sup(x,z,h):
        p=B.ray_cast(Vector((x,-.30,z)),Vector((0,1,0)),.5);n=p[1] if p[1].y<0 else -p[1];return np.array(p[0]+n*h)
    par=[];rl=.00135;hw=.0095
    for i in range(N):
        za,zb=[Z0+(Z1-Z0)*k/N for k in(i+.12,i+.88)]
        for sg in(1,-1):
            tt=np.linspace(0,1,11);L=np.array([sup(xs(za+(zb-za)*t)+sg*hw*(1-2*t),za+(zb-za)*t,rl*.4+.0016*math.sin(math.pi*t)+(.0020*math.exp(-((t-.5)/.2)**2) if sg>0 else 0)) for t in tt]);L[0]+=[0,.002,0];L[-1]+=[0,.002,0];par.append(cordone(L,rl,6))
    oc=[]
    for i in range(N+1):
        z=Z0+(Z1-Z0)*i/N
        for sg in(1,-1):
            c=sup(xs(z)+sg*(hw+.0002),z,.0006);g=np.linspace(0,2*np.pi,13);L=np.array([[c[0]+.0024*math.cos(k),c[1],c[2]+.0024*math.sin(k)] for k in g]);
            for l in L:l[1]=sup(l[0],l[2],.0005)[1]
            oc.append(cordone(L,.0008,5,False))
    for sg,lu,x1 in((1,.062,.011),(-1,.050,-.006)):   # capi che pendono
        tt=np.linspace(0,1,12);z=Z1+.006-lu*tt;x=xs(Z1)+sg*hw*(1-tt)*.5+x1*tt+.003*np.sin(tt*5);L=np.array([sup(a_,b_,.0022+.0012*math.sin(t_*6)) for a_,b_,t_ in zip(x,z,tt)]);par.append(cordone(L,rl*np.linspace(1,.75,12),6))
    k=sup(xs(Z1),Z1+.004,.003);g=np.linspace(0,2*np.pi*1.4,18);par.append(cordone(np.array([[k[0]+.0036*math.cos(t),k[1]-.0012*math.sin(t*1.5),k[2]+.0028*math.sin(t)] for t in g]),rl,6))
    la=unisci('w_lacci_farsetto',par);oo=unisci('w_occhielli_farsetto',oc);R={'colletto':co,'colletto_bordo':co2,'colletto_camicia':ca,'lacci_farsetto':la,'occhielli_farsetto':oo}
    for o in R.values():
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    return R
