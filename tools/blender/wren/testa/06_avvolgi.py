"""Adatta la testa MakeHuman (topologia da animazione) allo scolpito di Wren."""
import numpy as np,pickle,math,bpy,bmesh,scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.interpolate import RBFInterpolator
from mathutils import Vector
from mathutils.bvhtree import BVHTree
AZ={'v0':0,'vp':35,'vm':-35}
z=np.load('/tmp/wren-testa/mh.npz');a=np.load('/tmp/wren-testa/meshy.npz')
BV={'mh':BVHTree.FromPolygons(z['v'].tolist(),z['t'].tolist()),'meshy':BVHTree.FromPolygons(a['v'].tolist(),a['t'].tolist())}
def raggi(m,v):
    l=np.load(f'/tmp/wren-testa/{m}_colore_{v}.npy');q=math.radians(AZ[v]);d=np.array([math.sin(q),-math.cos(q),0]);r=np.array([math.cos(q),math.sin(q),0]);out=np.full((len(l),3),np.nan);w=np.zeros(len(l))
    for i,(x,y,_) in enumerate(l):
        o=d*3+r*((x/1600-.5)*.8)+np.array([0,0,.62-(y/1600-.5)*.8]);p,n,_,_=BV[m].ray_cast(Vector(o),Vector(-d))
        if p is not None:out[i]=p;w[i]=max(n.dot(Vector(d)),0)
    return out,w
R={m:{v:raggi(m,v) for v in AZ} for m in BV};S,E,I=[],[],[]
for i in range(468):
    v=max(AZ,key=lambda v:min(R['meshy'][v][1][i],R['mh'][v][1][i]))
    if min(R['meshy'][v][1][i],R['mh'][v][1][i])>.35:S.append(R['mh'][v][0][i]);E.append(R['meshy'][v][0][i]);I.append(i)
S,E=np.array(S),np.array(E);f=RBFInterpolator(S,E-S,neighbors=30,smoothing=1e-3)(S);e=np.linalg.norm(f-(E-S),axis=1);k=e<np.percentile(e,97);S,E=S[k],E[k];
def bordo(V,lato,thr,zz):
    q=V[(V[:,0]*lato>thr)&(V[:,2]>zz[0])&(V[:,2]<zz[1])&(V[:,1]<.15)];c=(q.min(0)+q.max(0))/2;a=np.arctan2(q[:,2]-c[2],q[:,1]-c[1]);r=np.hypot(q[:,2]-c[2],q[:,1]-c[1]);o=[]
    for t in np.linspace(-np.pi,np.pi,16,endpoint=False):
        d=np.abs((a-t+np.pi)%(2*np.pi)-np.pi);j=np.where(d<max(.22,d.min()+.02))[0];o.append(q[j[r[j].argmax()]])
    return np.array(o),(q.min(0),q.max(0))
SO=[];EO=[]
OB=[(438,199),(494,254),(513,330),(464,440),(396,503),(359,478),(380,372),(370,282),(389,221),(430,350),(394,418),(487,320),(440,235)]
OM=[(365,265),(438,295),(464,352),(404,514),(268,634),(243,588),(250,470),(262,310),(312,276),(335,440),(256,528),(412,380),(372,310)]
for lato in(1,-1):
    for q,m,U in((OB,'mh',SO),(OM,'meshy',EO)):
        r=[]
        for x,y in q:
            p,_,_,_=BV[m].ray_cast(Vector((2*lato,-.10+x*.0004375,.80-y*.0004375)),Vector((-lato,0,0)));r.append(p[:])
        U.append(np.array(r))
    print('orecchio x',np.abs(SO[-1][:,0]).round(3),np.abs(EO[-1][:,0]).round(3))
SO=np.concatenate(SO);EO=np.concatenate(EO);S=np.r_[S,SO];E=np.r_[E,EO]
RIM={'l':[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466],'r':[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]}
def con(m,ix):
    l=np.load(f'/tmp/wren-testa/{m}_colore_v0.npy');return np.array([((l[i,0]/1600-.5)*.8,.62-(l[i,1]/1600-.5)*.8) for i in ix])
print('punti',len(S))
B=pickle.load(open('/tmp/wren-testa/base.pkl','rb'));P=B['P'];F=B['F'];G=B['G']
# scolpito: volto dettagliato (scolpito2) con la calotta liscia di gioco1
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/gioco1.blend');g=bpy.data.objects['gioco'];bm=bmesh.new();bm.from_mesh(g.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=8);bmesh.ops.triangulate(bm,faces=bm.faces);C=BVHTree.FromBMesh(bm);bm.free()
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/scolpito2.blend');o=bpy.data.objects['wren_scolpito'];me=o.data;n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float)
az=np.abs(np.arctan2(v[:,0],-v[:,1]));q=np.interp(az,[0,.5,.85,1.2,1.5,1.75,2.2,3.15],[.86,.86,.79,.72,.745,.735,.57,.38])
w=np.clip((v[:,2]-q)/.05,0,1);w=w*w*(3-2*w);w[(abs(v[:,0])>.185)&(v[:,2]<.75)]=0
j=np.where(w>0)[0];t=np.array([C.find_nearest(Vector(v[i]))[0][:] for i in j]);v[j]+=w[j,None]*(t-v[j]);me.vertices.foreach_set('co',v.astype('f').ravel());me.update();me.shade_smooth();bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/scolpito4.blend')
T=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());N=np.empty(n*3,'f');me.vertex_normals.foreach_get('vector',N)


class Path:
    def __init__(s,p):s.p=np.asarray(p)
    def contains_points(s,q):
        # il contorno va ordinato per angolo: e' convesso o quasi
        c=s.p.mean(0);a=np.arctan2(*(s.p-c).T[::-1]);o=np.argsort(a);p=s.p[o];r=np.zeros(len(q),bool)
        for i in range(len(p)):
            x0,y0=p[i];x1,y1=p[(i+1)%len(p)];k=((y0>q[:,1])!=(y1>q[:,1]));r^=k&(q[:,0]<(x1-x0)*(q[:,1]-y0)/((y1-y0) if y1!=y0 else 1e-9)+x0)
        return r
OC={}
for k,ix in RIM.items():
    c=con('meshy',ix);ce=c.mean(0);ins=Path(ce+(c-ce)*.80).contains_points(v[:,[0,2]])&(v[:,1]<-.12);q=v[ins];X0=np.c_[2*q,np.ones(len(q))];h=np.linalg.lstsq(X0,(q**2).sum(1),rcond=None)[0];Rg=np.sqrt(h[3]+(h[:3]**2).sum());print('occhio',k,'centro',h[:3].round(3),'raggio mm',round(Rg*359,1),'scarto mm',round(np.abs(np.linalg.norm(q-h[:3],axis=1)-Rg).mean()*359,2),len(q));OC[k]=(h[:3],Rg)
pickle.dump(OC,open('/tmp/wren-testa/occhi.pkl','wb'))
# lo scolpito senza bulbi: le palpebre non devono agganciarsi all'occhio
togli=np.zeros(n,bool)
for k,ix in RIM.items():
    c=con('meshy',ix);ce=c.mean(0);togli|=Path(ce+(c-ce)*1.0).contains_points(v[:,[0,2]])&(v[:,1]<-.12)
fs=[tuple(p.vertices) for p in me.polygons];T=BVHTree.FromPolygons(v.tolist(),[f for f in fs if not all(togli[j] for j in f)])
corpo=[f for f,k in zip(F,G) if k=='body'];us=sorted({j for f in corpo for j in f});r={j:i for i,j in enumerate(us)};X=P[us].copy();ff=[[r[j] for j in f] for f in corpo];m=len(us)
ed=np.array(sorted({tuple(sorted((f[i],f[(i+1)%4]))) for f in ff for i in range(4)}));A=sp.coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),(m,m)).tocsr();W=sp.diags(1/np.asarray(A.sum(1)).ravel())@A;L=sp.identity(m)-W
def nor(x):
    f=np.array(ff);c=np.cross(x[f[:,2]]-x[f[:,0]],x[f[:,3]]-x[f[:,1]]);N=np.zeros_like(x)
    for k in range(4):np.add.at(N,f[:,k],c)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
# cio' che sta dentro (bocca, narici, orbite): visibile da fuori in posa di partenza?
Q=BVHTree.FromPolygons(X.tolist(),ff);N0=nor(X);dentro=np.zeros(m,bool)
for i in range(m):
    vis=0
    for d in (N0[i],N0[i]+[0,-.6,0],N0[i]+[0,-.5,.5],N0[i]+[0,-.5,-.5],N0[i]+[.7,0,0],N0[i]+[-.7,0,0]):
        d=Vector(d).normalized()
        if Q.ray_cast(Vector(X[i])+Vector(N0[i])*.002+d*.001,d,1.)[0] is None:vis+=1
    dentro[i]=vis<2
print('vertici',m,'dentro',dentro.sum())

# orli per topologia: anelli concentrici di palpebre e labbra
import anelli as AN
from scipy.spatial import cKDTree
QA=BVHTree.FromPolygons(P.tolist(),[f for f,k in zip(F,G) if k in('body','helper-l-eye','helper-r-eye')])
vis=np.array([QA.ray_cast(Vector(p)+Vector((0,-.0015,0)),Vector((0,-1,0)),2.)[0] is None for p in X])
def curva(pt):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))];t/=t[-1];w=np.ones(len(t));w[[0,-1]]=20;c=[np.polyfit(t,pt[:,k],5,w=w) for k in range(2)];return lambda u:np.c_[np.polyval(c[0],u),np.polyval(c[1],u)]
def divide(l):
    """indici dell'anello: (ramo sopra, ramo sotto) dal vertice a x minima a quello a x massima"""
    q=X[l];i,j=q[:,0].argmin(),q[:,0].argmax();n=len(l);r1=[l[(i+k)%n] for k in range((j-i)%n+1)];r2=[l[(i-k)%n] for k in range((i-j)%n+1)]
    return (r1,r2) if X[r1][:,2].mean()>X[r2][:,2].mean() else (r2,r1)
def par(r):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[r][:,[0,2]],axis=0),axis=1))];return t/t[-1]
def ordina(c,R,n):
    d=np.linalg.norm(X[:,[0,2]]-c,axis=1)<R;A9=[l for l in AN.anelli(d) if len(l)==n];nbh={};S9=[set(l) for l in A9]
    vic=lambda i,j:any((a in S9[i] and b in S9[j]) or (b in S9[i] and a in S9[j]) for a,b in ed)
    p=max(range(len(A9)),key=lambda i:np.ptp(X[A9[i]][:,0])*vis[A9[i]].mean());o9=[p];resto=set(range(len(A9)))-{p}
    while resto:
        k=[j for j in resto if vic(o9[-1],j)]
        if not k:break
        o9.append(k[0]);resto.discard(k[0])
    return [A9[i] for i in o9]
OV={'l':[362,398,384,385,386,387,388,466,263],'r':[33,246,161,160,159,158,157,173,133]};UV={'l':[362,382,381,380,374,373,390,249,263],'r':[33,7,163,144,145,153,154,155,133]}
LS=[78,191,80,81,82,13,312,311,310,415,308];LG=[78,95,88,178,87,14,317,402,318,324,308]
orloM=np.zeros(m);boccaM=np.zeros(m);narM=np.zeros(m);fis={};molle=np.ones(m);togliS=np.zeros(len(S),bool)
uP=np.array([P[sorted({j for f,k in zip(F,G) if k==h for j in f})].mean(0) for h in('helper-l-eye','helper-r-eye')])
for k,sg in(('l',1),('r',-1)):
    An=ordina((.0865*sg,.6945),.1,28);v9=[vis[l].mean() for l in An];o3,Rg=OC[k];cm=uP[0] if uP[0][0]*sg>0 else uP[1]
    io9=max(i for i,q in enumerate(v9) if q>.8);print('anelli',k,len(An),'orlo',io9,np.round(v9,2))
    su,giu=curva(con('meshy',OV[k])),curva(con('meshy',UV[k]))
    for j,(alza,scarto) in {io9-1:(1.105,.0022),io9:(1.06,.0008),io9+1:(1.022,0)}.items():   # spigolo esterno, orlo, spigolo interno a contatto con l'occhio
        for ramo,cu,ve in((divide(An[j])[0],su,1),(divide(An[j])[1],giu,-1)):
            g2=cu(par(ramo));g2[1:-1,1]+=ve*scarto
            for i,g in zip(ramo,g2):
                y=o3[1]-np.sqrt(max((Rg*alza)**2-((g-o3[[0,2]])**2).sum(),0));fis[i]=(g[0],y,g[1])
    ORLI=globals().setdefault('ORLI',{});ORLI[k]=([tuple(map(float,fis[i])) for i in divide(An[io9])[0]],[tuple(map(float,fis[i])) for i in divide(An[io9])[1]]);pickle.dump(ORLI,open('/tmp/wren-testa/orli.pkl','wb'))
    # tasca dell'orbita: dall'orlo interno si gira dietro al bulbo senza mai tornare davanti
    vv={}
    for x,y in ed:vv.setdefault(x,[]).append(y);vv.setdefault(y,[]).append(x)
    ba=np.array([0,1.,0]);dire={i:(np.array(fis[i])-o3)/np.linalg.norm(np.array(fis[i])-o3) for i in An[io9+1]};nn9=len(An)-io9-1;prima=dire
    for j in range(io9+2,len(An)):
        st=set(prima);ora={i:prima0[next(x for x in vv[i] if x in st)] for prima0 in[prima] for i in An[j]}
        q9=(j-io9-1)/nn9*.88
        for i,d0 in ora.items():
            th=np.arccos(np.clip(d0@ba,-1,1));d=(np.sin((1-q9)*th)*d0+np.sin(q9*th)*ba)/np.sin(th);fis[i]=tuple(o3+d*Rg*(1.022+.05*min((j-io9-1)/2,1)))
        prima=ora;dentro[An[j]]=True
    fatti=set(i for l in An for i in l);coda=[x for i in An[-1] for x in vv[i] if x not in fatti];tappo=set(coda)
    while coda:
        i=coda.pop()
        for x in vv[i]:
            if x not in fatti and x not in tappo:tappo.add(x);coda.append(x)
    print('tappo',len(tappo));c9=X[An[-1]].mean(0);r9=np.linalg.norm((X[An[-1]]-c9)[:,[0,2]],axis=1).mean()
    for i in tappo:
        q=(X[i]-c9)/r9*.25;d=np.array([q[0],1,q[2]]);fis[i]=tuple(o3+d/np.linalg.norm(d)*Rg*1.072);dentro[i]=True
    for j in range(max(io9-6,0),io9):molle[An[j]]=6
    for l in An[io9:]:orloM[l]=1
    orloM[list(tappo)]=1;togliS|=(np.linalg.norm(S[:,[0,2]]-con('mh',RIM[k]).mean(0),axis=1)<.055)&(np.arange(len(S))<len(S)-len(SO))
Am=ordina((0,.508),.13,38);v9=[vis[l].mean() for l in Am];io9=max(i for i,q in enumerate(v9) if q>.55);print('labbra',len(Am),'orlo',io9,np.round(v9,2))
su,giu=curva(con('meshy',LS)),curva(con('meshy',LG))
for ramo in divide(Am[io9]):
    t=par(ramo);g2=(su(t)+giu(t))/2
    for i,g in zip(ramo,g2):
        p=T.ray_cast(Vector((g[0],-2,g[1])),Vector((0,1,0)))[0];fis[i]=(g[0],p[1]+.004,g[1])
for l in Am[io9+1:]:dentro[l]=True
boccaM[dentro&(X[:,2]<.62)&(X[:,1]<-.02)&(np.abs(X[:,0])<.12)&(X[:,2]>.40)]=1
for j in range(max(io9-4,0),io9):molle[Am[j]]=3
io=np.array(sorted(fis));to=np.array([fis[i] for i in io]);S=np.r_[S[~togliS],X[io]];E=np.r_[E[~togliS],to]
_,uu=np.unique(np.round(S,5),axis=0,return_index=True);S,E=S[uu],E[uu]
D=RBFInterpolator(S,E-S,neighbors=80,smoothing=1e-5);Y=X+D(X)
dd=cKDTree(S).query(X)[0];k=np.exp(-(np.clip(dd-.04,0,9)/.16)**2)[:,None];Y=X+k*(Y-X)
KL=sp.diags(molle)
buoni=X[:,2]>.30
for giro,(ws,wd) in enumerate([(60,1),(25,1),(10,1),(5,1),(2.5,1),(1.2,1),(.6,1),(.3,1)]):
    Ny=nor(Y);tt=np.zeros((m,3));ww=np.zeros(m);raggio=[.12,.10,.08,.06,.05,.04,.03,.03][giro]
    for i in range(m):
        if dentro[i]:continue
        p,nn,_,dist=T.find_nearest(Vector(Y[i]))
        if p is not None and dist<raggio and np.dot(nn,Ny[i])>.45:tt[i]=p;ww[i]=1
    tt[io]=to;ww[io]=30
    lm=D(X)+X;M=(ws*(L.T@KL@L)+sp.diags(ww*wd)+1e-4*sp.identity(m)).tocsc();s=splu(M);b=ws*(L.T@(KL@(L@Y)))+ww[:,None]*wd*tt+1e-4*Y;Y=np.c_[[s.solve(b[:,k]) for k in range(3)]].T
    if giro<6:   # rilassa lungo la superficie: scioglie pieghe in orecchie e narici
        for _ in range(4):
            Ny=nor(Y);d=W@Y-Y;d-=(d*Ny).sum(1)[:,None]*Ny;d[io]=0;d[dentro]*=.3;Y=Y+.4*d
    for k,(o3,Rg) in OC.items():
        d=Y-o3;d[io]=9;r=np.linalg.norm(d,axis=1);z9=(r<Rg*1.012)&(d[:,1]<Rg*.2);Y[z9]=o3+d[z9]/r[z9,None]*Rg*1.012
    print(giro,'agganciati',int(ww.sum()),'scarto mm',np.round(np.percentile(np.linalg.norm(Y-tt,axis=1)[ww>0]*359,[50,95]),2))
pickle.dump(dict(molle=molle,io=io,to=to,us=us,Y=Y,ff=ff,dentro=dentro),open('/tmp/wren-testa/fit.pkl','wb'))
exec(open(__file__.rsplit('/',1)[0]+'/fine.py').read())
