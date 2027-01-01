"""Cartamodello in tre dimensioni: superficie larga attorno al corpo, tagliata agli orli e rifatta a quadrati regolari. 01_forma.py calzoni|camicia|farsetto|giacca -> ve/<capo>_forma.npz"""
from base import *;import bpy
from scipy.ndimage import gaussian_filter;from skimage.measure import marching_cubes
capo=sys.argv[1];h=.006;ca=capo=='calzoni';fa_=capo=='farsetto';gia=capo=='giacca'
lo,hi=(np.array([-.30,-.26,.06]),np.array([.30,.26,1.12])) if ca else (np.array([-.50,-.36,1.05 if gia else .80]),np.array([.50,.36,1.64 if gia else 1.62]))
ax=[np.arange(lo[i],hi[i],h) for i in range(3)];P=np.stack(np.meshgrid(*ax,indexing='ij'),-1);sh=P.shape[:3];P=P.reshape(-1,3)
# il corpo per la stoffa: per i calzoni niente braccia
k=iu if not ca else iu[braccio[iu]<.3];d,i=cKDTree(V[k]).query(P,workers=-1,distance_upper_bound=.12);ok=np.isfinite(d);i=k[np.where(ok,i,0)];s=np.where(ok,np.sign(((P-V[i])*n_[i]).sum(1))*d,np.nan);z=P[:,2]
s=np.where(ok,s,.12)
import scipy.ndimage as nd
fuori=nd.label((s>.0).reshape(sh))[0];s=np.where((fuori.ravel()==fuori[0,0,0])|(s<0),s,-.02)
def chiudi(s,R):
    # la stoffa tesa non entra nelle conche: dilatazione e ritorno
    return R-nd.distance_transform_edt((s.reshape(sh)<R),sampling=h).ravel()*1.
def chiuso(s,R):
    c=chiudi(s,R);return np.where(s<R-.008,np.minimum(s,c),s)
T=lambda z,*q:np.interp(z,*zip(*sorted(q)))
if ca:
    off=T(z,(1.06,.006),(1.0,.008),(.93,.010),(.86,.011),(.70,.014),(.60,.021),(.52,.024),(.44,.017),(.34,.014),(.25,.022),(.18,.028),(.12,.024))
    dentro=np.exp(-(np.maximum(np.abs(P[:,0])-.012,0)/.022)**2)*ls((z-.62)/.06)*(1-ls((z-.855)/.03));off=off*(1-dentro)+.0055*dentro   # fra le cosce poca stoffa: il cavallo resta alto
    s=np.where(dentro>.15,s,chiuso(s,.03));sg=1.3
else:
    b=braccio[i];arm=ls((b-.15)/.7);t=(P-G['gomito'])@A1*np.sign(1);l=np.abs(P[:,0])*A1[0]+P[:,1]*A1[1]+P[:,2]*A1[2]-G['gomito']@A1
    bu=T(z,(.84,.016),(.95,.016),(1.06,.013),(1.15,.0095),(1.30,.0075),(1.42,.006),(1.47,.004),(1.60,.003));br=T(l,(-.26,.0075),(-.10,.0095),(0,.0105),(.07,.0085),(.12,.0075))
    off=bu*(1-arm)+br*arm;sg=1.5
GIRO=lambda p:(np.c_[np.abs(p[:,0]),p[:,1:]]-[.200,.05,1.40])@u(np.array([.965,0,-.26]))
if fa_:   # gilet imbottito: poggia sulla camicia gia' caduta, senza maniche
    k=iu[braccio[iu]<np.interp(V[iu,2],[1.27,1.35],[.16,.8])];d=cKDTree(V[k]).query(P,workers=-1)[0];tr=np.where((s<0)&(arm<.5),-d,d);y=sotto_farsetto()[0];dc=cKDTree(y).query(P,workers=-1,distance_upper_bound=.16)[0]
    s0_=np.minimum(tr-.006,np.minimum(dc,.16)-.0080);s=chiuso(s0_,.09);zb=1.506+.42*(P[:,1]-.03);wc=ls((z-zb+.010)/.022)*(1-ls((np.hypot(P[:,0],P[:,1]-.035)-.112)/.03));s=s*(1-wc)+chiuso(np.minimum(tr-.012,np.minimum(dc,.16)-.0070),.03)*wc;   # il colletto sta diritto attorno al collo: li' la conca fra collo e spalla non si riempie
    off=0;ef=nd.label((s>0).reshape(sh))[0];s=np.where((ef.ravel()==ef[0,0,0])|(s<0),s,-.02)   # niente vuoti dentro, altrimenti restano due superfici
elif gia:   # cuoio: poggia sul farsetto gia' caduto, 7 mm sopra; attorno al braccio un tubo morbido, senza maniche della camicia sotto
    k=iu[braccio[iu]<np.interp(V[iu,2],[1.27,1.35],[.16,.8])];d=cKDTree(V[k]).query(P,workers=-1)[0];tr=np.where((s<0)&(arm<.5),-d,d);y=sotto_giacca()[0];dc=cKDTree(y).query(P,workers=-1,distance_upper_bound=.16)[0]
    zb=1.494+.12*(P[:,1]-.03);wc=ls((z-zb+.030)/.030)*(1-ls((np.hypot(P[:,0],P[:,1]-.035)-.150)/.04))
    to=chiuso(np.minimum(tr-.012,np.minimum(dc,.16)-.0070),.09)*(1-wc)+chiuso(np.minimum(tr-.021,np.minimum(dc,.16)-.0065),.025)*wc
    br=T(l,(-.26,.0130),(-.12,.0135),(-.03,.0150),(.03,.0140),(.06,.0125),(.10,.0115));mn=np.where(arm>.02,s-br*arm-.012*(1-arm),.12)
    za=cavo(P);to=to*(1-za)+np.minimum(tr-.0060,np.minimum(dc,.16)-.0070)*za;mn=chiuso(mn,.02)*(1-za)+np.where(arm>.02,s-.0055,.12)*za   # giro manica alto: il cuoio sale fin sotto l'ascella vera
    s=np.minimum(to,mn);off=0;ef=nd.label((s>0).reshape(sh))[0];s=np.where((ef.ravel()==ef[0,0,0])|(s<0),s,-.02)
elif not ca:
    k=iu[braccio[iu]<.25];d=cKDTree(V[k]).query(P,workers=-1)[0];s0=s.copy();dentro_=(s<0)&(arm<.5);tr=np.where(dentro_,-d,d);tr=chiuso(tr,.07)
    s=np.where((z>1.44),s-off,np.minimum(tr-bu,np.where(arm>.02,s-off,.12)))
    za=cavo(P);s=s*(1-za)+np.minimum(np.where(dentro_,-d,d)-.0035,np.where(arm>.02,s0-.0035,.12))*za   # giro manica alto
    off=0
def gamba_dritta(f,alto=.76,basso=.11,quanto=.9):
    """la lana pende: dalla coscia all'orlo ogni filo scende teso, senza seguire la conca del ginocchio. Raggio attorno all'asse della gamba, poi inviluppo convesso lungo l'altezza"""
    zz=ax[2];th=np.linspace(-np.pi,np.pi,72,endpoint=False);rr=np.arange(.0,.16,.002);iz=np.where((zz>=basso)&(zz<=alto))[0];X3,Y3=np.meshgrid(ax[0],ax[1],indexing='ij');f=f.copy()
    for sg_ in(1,-1):
        lato_=V[iu];lato_=lato_[lato_[:,0]*sg_>0];ce=lambda q:lato_[np.abs(lato_[:,2]-q)<.012][:,:2];c=[.5*(ce(q).min(0)+ce(q).max(0)) for q in(.70,.18)];R_=np.zeros((len(iz),72))
        C_=np.array([c[0]+(c[1]-c[0])*np.clip((.70-zz[k])/.52,0,1.2) for k in iz])
        for j,k in enumerate(iz):
            px_=C_[j,0]+np.cos(th)[:,None]*rr;py_=C_[j,1]+np.sin(th)[:,None]*rr;v_=nd.map_coordinates(f[:,:,k],[(px_-lo[0])/h,(py_-lo[1])/h],order=1,mode='nearest');v_[:,0]=-1;q=(v_>0).argmax(1);r=np.arange(72);w=v_[r,q-1]/(v_[r,q-1]-v_[r,q]);R_[j]=rr[q-1]+w*.002;
        E=R_.copy()
        for t_ in range(72):
            pila=[]
            for j in range(len(iz)):
                while len(pila)>1 and (R_[pila[-1],t_]-R_[pila[-2],t_])*(j-pila[-2])<=(R_[j,t_]-R_[pila[-2],t_])*(pila[-1]-pila[-2]):pila.pop()
                pila.append(j)
            E[:,t_]=np.interp(np.arange(len(iz)),pila,R_[pila,t_])
        E=R_+(E-R_)*quanto;E=gaussian_filter(E,(2,1.5),mode=('nearest','wrap'));su=ls((alto-zz[iz])/.14)
        for j,k in enumerate(iz):
            dx,dy=X3-C_[j,0],Y3-C_[j,1];e_=nd.map_coordinates(np.c_[E[j],E[j][:1]].T if 0 else np.r_[E[j],E[j][:1]],[((np.arctan2(dy,dx)+np.pi)/(2*np.pi)*72)],order=1);g_=np.hypot(dx,dy)-e_;g_=np.where(X3*sg_>.004,g_,.2);f[:,:,k]=np.minimum(f[:,:,k],g_+(1-su[j])*.012)
    return f
f=(s-off).reshape(sh);f=gamba_dritta(f) if ca else f;za=0 if ca or fa_ else cavo(P).reshape(sh);f=gaussian_filter(f,2.2 if fa_ or gia else sg)*(1-za)+gaussian_filter(f,.9)*za;v,t,_,_=marching_cubes(f,0,spacing=(h,)*3);v+=lo
if ((v[t].mean(1)*np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])).sum())<0:t=t[:,::-1]
def taglia(v,t,q):
    """tiene q>=0 con un bordo netto"""
    q=np.where(np.abs(q)<h*.12,0,q);a=(q[t]>=0).sum(1);r=[t[a==3]];n=len(v);e={};N=[];o=[]
    def sp_(a,b):
        k=(min(a,b),max(a,b))
        if k not in e:w=q[k[0]]/(q[k[0]]-q[k[1]]);e[k]=n+len(e);N.append(v[k[0]]*(1-w)+v[k[1]]*w)
        return e[k]
    for x in t[(a>0)&(a<3)]:
        p=[]
        for j in range(3):
            a_,b_=x[j],x[(j+1)%3]
            if q[a_]>=0:p.append(a_)
            if (q[a_]>=0)!=(q[b_]>=0) and q[a_]!=0 and q[b_]!=0:p.append(sp_(a_,b_))
        o+=[(p[0],p[j],p[j+1]) for j in range(1,len(p)-1)]
    v=np.r_[v,np.array(N).reshape(-1,3)];t=np.r_[r[0],np.array(o,int).reshape(-1,3)];u_,j=np.unique(t,return_inverse=True);return v[u_],j.reshape(-1,3)
if ca:
    v,t=taglia(v,t,1.045-.02*ls((-v[:,1]+.02)/.15)-v[:,2]);v,t=taglia(v,t,v[:,2]-.105)
elif gia:
    v,t=taglia(v,t,v[:,2]-1.112-.006*np.clip(v[:,1]/.12,-1,1));f_=u(G['polso']-G['gomito']);l=np.c_[np.abs(v[:,0]),v[:,1:]]-G['gomito'];v,t=taglia(v,t,np.where(np.abs(v[:,0])>.24,.100-l@f_,1))
    v,t=taglia(v,t,1.562+.36*(v[:,1]-.03)-v[:,2]);v,t=taglia(v,t,np.where(v[:,1]<.03,np.abs(v[:,0])-LG(v[:,2]),1))   # colletto diritto e davanti aperto
elif fa_:
    v,t=taglia(v,t,v[:,2]-.866);gr_=-.012-GIRO(v)+.012*ls((.03-v[:,1])/.10);bs=1.240-v[:,2];v,t=taglia(v,t,np.where(np.abs(v[:,0])>.10,np.maximum(gr_,bs)+.5*np.maximum(.016-np.abs(gr_-bs),0)**2/.032,1))   # giro manica tondo sotto l'ascella
    v,t=taglia(v,t,1.551+.42*(v[:,1]-.03)-v[:,2]);w=.0012+.017*ls((v[:,2]-1.474)/.05);v,t=taglia(v,t,np.where((v[:,1]<.03)&(v[:,2]>1.470),np.abs(v[:,0])-w,1))
else:
    v,t=taglia(v,t,v[:,2]-.885);f_=u(G['polso']-G['gomito']);l=np.c_[np.abs(v[:,0]),v[:,1:]]-G['gomito'];v,t=taglia(v,t,np.where(np.abs(v[:,0])>.24,.082-l@f_,1))
    v,t=taglia(v,t,1.532+.35*(v[:,1]-.03)-v[:,2])                       # bordo del colletto, piu' alto dietro
    w=.0036+.019*ls((v[:,2]-1.375)/.15)**.8;v,t=taglia(v,t,np.where((v[:,1]<.03)&(v[:,2]>1.372),np.abs(v[:,0])-w,1))
# solo il pezzo grande
import scipy.sparse.csgraph as cg
c=cg.connected_components(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(v),)*2))[1];m=np.bincount(c).argmax();t=t[c[t[:,0]]==m];u_,j=np.unique(t,return_inverse=True);v,t=v[u_],j.reshape(-1,3)
area=.5*np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1).sum()
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('m');me.from_pydata(v.tolist(),[],t.tolist());o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=h*.08);bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges)
for _ in range(6):
    male=[e for e in b.edges if len(e.link_faces)>2];bmesh.ops.delete(b,geom=list({f_ for e in male for f_ in e.link_faces}),context='FACES') if male else None
    vv=[v_ for v_ in b.verts if not v_.is_manifold and sum(e.is_boundary for e in v_.link_edges)>2];bmesh.ops.delete(b,geom=vv,context='VERTS') if vv else None
bmesh.ops.recalc_face_normals(b,faces=b.faces);print('dove',[tuple(round(c_,3) for c_ in e.verts[0].co) for e in b.edges if len(e.link_faces)==2 and not e.is_contiguous][:4]);print('non regolari',sum(len(e.link_faces)>2 or not e.is_contiguous and not e.is_boundary for e in b.edges),'bordo',sum(e.is_boundary for e in b.edges));b.to_mesh(me);b.free()
# lati uguali: prima si leviga la scaletta dei cubetti
passo=.0115;attesi=3 if ca or gia else 4;copia=me.copy()
meglio=None
for seme in range(1,46 if gia else 16):   # Quadriflow a volte lascia un forellino: si cambia di poco il numero di facce finche' gli anelli di bordo sono solo gli orli
    o.data=copia.copy();bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=int(area/(passo*(1+(.0025 if gia else .006)*(seme-1)*(-1)**seme))**2),use_preserve_boundary=True,use_preserve_sharp=False,use_mesh_symmetry=False,seed=seme)
    me=o.data;x=np.array([p.co[:] for p in me.vertices]);q=np.array([p.vertices[:] if len(p.vertices)==4 else (*p.vertices[:],p.vertices[2]) for p in me.polygons]);e,ie=lati(q);bo=np.bincount(ie.ravel())==1;anelli=cg.connected_components(sp.coo_matrix((np.ones(bo.sum()),e[bo].T),(len(x),)*2))[0]-len(x)+len(np.unique(e[bo]));print('seme',seme,'anelli',anelli,'facce',len(q))
    l_=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1).min()/passo;print('lato piu corto',l_.round(2))   # un quadrato schiacciato si vede come un brufolo sul cuoio liscio
    if anelli==attesi and (q[:,2]!=q[:,3]).all():
        if meglio is None or l_>meglio[0]:meglio=(l_,x,q)
        if not gia or l_>.33:break
if meglio is None:raise SystemExit('bordi sbagliati')
l_,x,q=meglio;print('scelto lato piu corto',l_.round(2))
nn=norm(x,q);an=ancora(x,nn)
if (nn*n_[an]).sum(1).mean()<0:q=q[:,::-1]
e,ie=lati(q);bo=np.bincount(ie.ravel())==1;print('lati di bordo',bo.sum(),'anelli',cg.connected_components(sp.coo_matrix((np.ones(bo.sum()),e[bo].T),(len(x),)*2))[0]-len(x)+len(np.unique(e[bo])),'mai piu di due facce',(np.bincount(ie.ravel())<3).all())
if gia:   # davanti e orlo esattamente sulla linea del taglio, spigolo vivo compreso: la rete di quadrati lo smussa e lo seghetta
    b_=np.unique(e[bo]);b_=b_[np.abs(x[b_,0])<.20];p=x[b_];oz=p[:,2]-1.112-.006*np.clip(p[:,1]/.12,-1,1);ox=np.abs(p[:,0])-LG(p[:,2]);av=p[:,1]<.03;giu=(oz<.030)&((oz<=ox)|~av);lat=av&(ox<.030)&~giu&(p[:,2]<1.54);p[giu,2]-=oz[giu]
    p[lat,0]-=np.sign(p[lat,0])*ox[lat]
    for s_ in(1,-1):m_=np.where(av&(p[:,0]*s_>0))[0];j=m_[np.hypot(oz[m_],ox[m_]).argmin()];p[j,2]=1.112+.006*np.clip(p[j,1]/.12,-1,1);p[j,0]=s_*LG(p[j,2])
    y=x.copy();y[b_]=p;d=y-x;fe=np.zeros(len(x),bool);fe[b_]=1;L_=sp.identity(len(x))-lap(q,len(x));h_=d.copy()
    for _ in range(12):h_=.9*(L_@h_);h_[fe]=d[fe]
    x=x+h_
np.savez(f've/{capo}_forma.npz',v=x,f=q)
