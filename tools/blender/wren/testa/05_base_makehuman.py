"""Testa MakeHuman (CC0) con topologia da animazione, portata nel riferimento della testa di Wren."""
import numpy as np,gzip,glob,sys,math
D='/tmp/anny/x/anny/data/'
V=[];VT=[];F=[];FT=[];G=[];g=''
for l in open(D+'mpfb2/3dobjs/base.obj'):
    p=l.split()
    if not p:continue
    if p[0]=='v':V.append([float(q) for q in p[1:4]])
    elif p[0]=='vt':VT.append([float(q) for q in p[1:3]])
    elif p[0]=='g':g=p[1]
    elif p[0]=='f':
        a=[q.split('/') for q in p[1:]];F.append([int(q[0])-1 for q in a]);FT.append([int(q[1])-1 for q in a]);G.append(g)
V=np.array(V);VT=np.array(VT);n=len(V)
def bers(f):
    d=np.zeros((n,3))
    for l in (gzip.open(f,'rt') if f.endswith('gz') else open(f)):
        p=l.split()
        if len(p)==4 and p[0][0]!='#':d[int(p[0])]=[float(q) for q in p[1:]]
    return d
M=D+'mpfb2/targets/macrodetails/'
S=V+bers(M+'caucasian-male-young.target.gz')+bers(M+'universal-male-young-averagemuscle-averageweight.target.gz')
giro=lambda a:np.c_[a[:,0],-a[:,2],a[:,1]]
S=giro(S);U={f.split('/')[-1][:-7]:giro(bers(f)) for f in sorted(glob.glob(D+'faceunits01/targets/faceunits/*'))}
corpo=sorted({i for f,k in zip(F,G) if k=='body' for i in f});B=S[corpo];top=B[:,2].max()
alt=B[:,2].max()-B[:,2].min();print('altezza',alt,'cima',top)
z0=top-.30/1.7*alt     # testa e collo
k=.655/(.232/1.7*alt)
h=B[B[:,2]>top-.13*alt];c=[(h[:,0].min()+h[:,0].max())/2,(h[:,1].min()+h[:,1].max())/2]
T=lambda a:(a-[c[0],c[1],top])*k+[0,.045,1]
P=T(S);tieni=[i for i,(f,q) in enumerate(zip(F,G)) if not q.startswith(('joint','helper-hair','helper-skirt','helper-tights','helper-genital')) and min(S[j,2] for j in f)>z0-.15*alt*0]
import pickle;pickle.dump(dict(P=P,F=[F[i] for i in tieni],FT=[FT[i] for i in tieni],G=[G[i] for i in tieni],VT=VT,U={a:b*k for a,b in U.items()}),open('/tmp/wren-testa/base.pkl','wb'))
from collections import Counter;print(Counter(G[i] for i in tieni),'estremi',P[sorted({j for i in tieni for j in F[i]})].min(0).round(2),P[sorted({j for i in tieni for j in F[i]})].max(0).round(2))
import bpy;sys.path.insert(0,'/home/user/GameStudio/tools/blender/wren');import testa_viste as TV
bpy.ops.wm.read_factory_settings(use_empty=True)
fs=[F[i] for i in tieni if G[i] in('body','helper-l-eye','helper-r-eye')];gg=[G[i] for i in tieni if G[i] in('body','helper-l-eye','helper-r-eye')]
us=sorted({j for f in fs for j in f});r={j:i for i,j in enumerate(us)};m=bpy.data.meshes.new('b');m.from_pydata(P[us].tolist(),[],[[r[j] for j in f] for f in fs]);m.shade_smooth();o=bpy.data.objects.new('b',m);bpy.context.collection.objects.link(o)
def mat(q,col):
    x=bpy.data.materials.new(q);x.use_nodes=True;x.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1);m.materials.append(x)
mat('p',(.55,.33,.24));mat('s',(.8,.8,.8));mat('iri',(.03,.02,.01));mat('lab',(.45,.12,.1))
for p,q in zip(m.polygons,gg):
    if q!='body':
        ce=np.mean([m.vertices[j].co[:] for j in p.vertices],0);oc=np.mean([P[j] for f,t in zip(fs,gg) if t==q for j in f],0);p.material_index=2 if np.hypot(*(ce-oc)[[0,2]])<.017 else 1
m.update();np.savez('/tmp/wren-testa/mh.npz',v=P[us],t=np.array([[r[f[a]] for a in ix] for f in fs for ix in((0,1,2),(0,2,3))]))
bpy.context.view_layer.objects.active=o;s=o.modifiers.new('s','SUBSURF');s.render_levels=1
TV.VISTE={n_:(a,.80,.62,1600) for n_,a in(('v0',0),('vp',35),('vm',-35))};TV.carica=lambda *a:o
TV.principale('','/tmp/wren-testa','mh',0,1,['luce'],['v0','vp','vm'])
