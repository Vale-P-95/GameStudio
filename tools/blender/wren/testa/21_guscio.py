"""Guscio dei capelli: volume dalle sagome della tavola, verso dei fili dalle quattro viste. -> guscio.pkl"""
import bpy,numpy as np,pickle,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
U=359.;CEN=np.array([0,.03,.72]);nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');me=bpy.data.objects['wren_testa'].data;V=np.array([v.co[:] for v in me.vertices]);F=[p.vertices[:] for p in me.polygons]
ore=np.abs(V[:,0])>.222   # le orecchie non contano per il cranio
FT=[f for f in F if not ore[list(f)].any()];T=BVHTree.FromPolygons(V.tolist(),FT)
def cranio(D):
    r=np.full(len(D),np.nan)
    for i,d in enumerate(D):
        h=T.ray_cast(Vector(CEN+d*1.2),Vector(-d));r[i]=1.2-h[3] if h[0] is not None else np.nan
    return r
C=pickle.load(open('cam2.pkl','rb'));Z=np.load('campo.npz');M={n:Z[n+'_m'].copy() for n in C};M['fronte'][262:,165:405]=False;M['fronte'][330:]=False
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1);ic=bpy.context.object.data;D=nz(np.array([v.co[:] for v in ic.vertices]));E=np.array([e.vertices[:] for e in ic.edges]);rs=cranio(D);ok=~np.isnan(rs);KD=cKDTree(D[ok]);rs[~ok]=rs[ok][KD.query(D[~ok])[1]]
# spessore ai bordi delle sagome
P3=[];TT=[]
from scipy.ndimage import binary_fill_holes
for n,(s,R,c) in C.items():
    m=binary_fill_holes(M[n]);R=np.asarray(R);v=np.cross(R[0],R[1]);v/=np.linalg.norm(v);c0=CEN@R.T*s+c
    for a in np.radians(np.arange(0,360,6)):
        d2=np.array([math.cos(a),math.sin(a)]);k=np.arange(20,330);xy=(c0+k[:,None]*d2).astype(int);g=(xy[:,0]>=0)&(xy[:,1]>=0)&(xy[:,0]<m.shape[1])&(xy[:,1]<m.shape[0]);h=np.zeros(len(k),bool);h[g]=m[xy[g,1],xy[g,0]]
        if not h.any():continue
        d3=nz(R[0]/np.linalg.norm(R[0])*d2[0]*s/(s*np.linalg.norm(R[0]))+R[1]/np.linalg.norm(R[1])*d2[1]*s/(s*np.linalg.norm(R[1])))
        # raggio massimo del cranio lungo quella direzione dell'immagine, visto dalla camera
        pr=(D*rs[:,None])@R.T*s;ang=np.arctan2(pr[:,1],pr[:,0]);sel=np.abs((ang-a+np.pi)%(2*np.pi)-np.pi)<.05
        j=np.where(sel)[0][np.linalg.norm(pr[sel],axis=1).argmax()];sp=(k[h].max()-np.linalg.norm(pr[j]))/s*U
        if n=='fronte' and d2[1]>.35 or n=='alto' and d2[1]>.2 or n=='lato' and (d2[1]>.75 or (d2[0]<0 and d2[1]>.0)) or n=='nuca' and d2[1]>.8:continue
        P3.append(D[j]);TT.append(np.clip(sp,-10,70))
P3,TT=np.array(P3),np.array(TT)
for n0,cc in(('davanti',P3[:,1]<-.5),('dietro',P3[:,1]>.5),('destra',P3[:,0]<-.6),('sinistra',P3[:,0]>.6),('cima',P3[:,2]>.8)):print(n0,cc.sum(),'spessore mm',np.percentile(TT[cc],[10,50,90]).round(1) if cc.any() else '')
q=RBFInterpolator(P3,np.clip(TT,14,42),smoothing=.4,kernel='linear')(D);tau=np.clip(q,14,42);tau=np.where(D[:,2]<-.35,np.maximum(8,tau+(D[:,2]+.35)*45),tau);rh=rs+tau/U
A=[[] for _ in D]
for a,b in E:A[a].append(b);A[b].append(a)
W=np.full((len(D),6),0);
for i,a in enumerate(A):W[i]=(a+[i]*6)[:6]
for _ in range(12):rh=.5*rh+.5*rh[W].mean(1)
S=CEN+D*rh[:,None];N=nz(D)   # normale approssimata, poi dalle facce
fc=np.array([p.vertices[:] for p in ic.polygons]);nf=np.cross(S[fc[:,1]]-S[fc[:,0]],S[fc[:,2]]-S[fc[:,0]]);N=np.zeros_like(S)
for k in range(3):np.add.at(N,fc[:,k],nf)
N=nz(N)
# rosa: dal punto nella vista dall'alto
s,R,c=C['alto'];v=np.cross(R[0],R[1]);px=S@np.asarray(R).T*s+c;vis=(N@v)<-.2;j=np.where(vis)[0][np.linalg.norm(px[vis]-[410,208],axis=1).argmin()];ROSA=S[j];print('rosa',ROSA.round(3))
pri=S-ROSA;pri-=(pri*N).sum(1)[:,None]*N;pri=nz(pri);giu=np.array([0,0,-1.])-N*(-N[:,2:3]);lat=np.clip((.86-S[:,2:3])/.12,0,1);pri=nz(pri*(1-.6*lat)+giu*lat)
# davanti il ciuffo va verso la sua destra
fr=np.clip((-.02-S[:,1:2])/.1,0,1)*np.clip((S[:,2:3]-.8)/.06,0,1);rig=np.where(S[:,0:1]<.10,-1.,.6);vf=np.concatenate([rig,np.full_like(rig,-.35),np.full_like(rig,-.35)],1);vf-=(vf*N).sum(1)[:,None]*N;pri=nz(pri*(1-.8*fr)+vf*.8*fr)
G=np.zeros_like(S);w=np.zeros(len(S));pres=np.zeros(len(S));COL=np.zeros((len(S),3))
from PIL import Image
def vista(n,sp=1.,pes=1.):
    global G,w,pres,COL
    s,R,c=C[n];R=np.asarray(R);X=S*[sp,1,1];Nn=N*[sp,1,1];a=nz(R);v=np.cross(a[0],a[1]);px=(X@R.T*s+c).round().astype(int);m=M[n];h,l=m.shape;g=(px[:,0]>=0)&(px[:,1]>=0)&(px[:,0]<l)&(px[:,1]<h);f=-(Nn@v);g&=f>.15;I=np.where(g)[0];y,x=px[I,1],px[I,0];mm=m[y,x];th=Z[n+'_th'][y,x];co=Z[n+'_co'][y,x]
    t=np.cos(th)[:,None]*a[0]+np.sin(th)[:,None]*a[1];lam=-(t*Nn[I]).sum(1)/(Nn[I]@v);lam=np.clip(lam,-2.5,2.5);t=nz(t+lam[:,None]*v);t=t*[sp,1,1]
    sg=np.sign((t*pri[I]).sum(1));t*=np.where(sg==0,1,sg)[:,None];pe=pes*mm*co*f[I]**2;G[I]+=t*pe[:,None];w[I]+=pe;pres[I]=np.maximum(pres[I],mm*np.clip((f[I]-.15)/.2,0,1));NEG[I]=np.maximum(NEG[I],(~mm)*np.clip((f[I]-.35)/.2,0,1)*(1 if n!='nuca' else .9))
    im=np.asarray(Image.open(n+'.png').convert('RGB')).astype(float);COL[I]+=im[y,x]*pe[:,None]
NEG=np.zeros(len(S))
for n in('fronte','alto','lato','nuca'):vista(n)
vista('lato',-1.,.35)
cop=(w>.02);print('guscio coperto dalla tavola %',round(100*cop[S[:,2]>.6].mean()));COL/=np.maximum(w,1e-6)[:,None]
f=np.where(cop[:,None],nz(G),pri);k=np.clip(w/.3,0,1)[:,None]
for it in range(30):
    a=(f[W]*(np.where((f[W]*f[:,None]).sum(2)<0,.15,1)*np.maximum(k[W,0],.1))[...,None]).sum(1);a-=(a*N).sum(1)[:,None]*N;f=nz(f*(k*.75+.1)+nz(a)*(1-k*.75-.1))
pickle.dump(dict(D=D,rs=rs,rh=rh,S=S,N=N,f=f,pres=pres,neg=NEG,col=COL,cop=cop,W=W,rosa=ROSA,fc=fc,CEN=CEN),open('guscio.pkl','wb'));print('fatto')
