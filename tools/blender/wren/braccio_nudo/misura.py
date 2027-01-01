import sys; sys.path.insert(0,'/tmp/w/strumenti/lab')
from posa import *
import importlib
from scipy.spatial import ConvexHull
def pezzi(m,ini,lod=False):
    o=[]
    for x in m.j['meshes']:
        if x['name'].startswith(ini) and (lod or '_l1' not in x['name'] and '_l2' not in x['name']):
            for p in x['primitives']: o.append((x['name'],{k:np.asarray(g.leggi(m.j,m.d,i)) for k,i in p['attributes'].items()},g.leggi(m.j,m.d,p['indices']).reshape(-1,3).astype(int)))
    return o
def taglio(P,F,o,x,rmax=.09):
    d=(P-o)@x; s=d[F]; ok=(s.min(1)<0)&(s.max(1)>0); pt=[]
    for a,b in((0,1),(1,2),(2,0)):
        q=ok&(s[:,a]*s[:,b]<0); u=s[q,a]/(s[q,a]-s[q,b]); pt.append(P[F[q,a]]*(1-u)[:,None]+P[F[q,b]]*u[:,None])
    pt=np.vstack(pt); return pt[np.linalg.norm(pt-o,axis=1)<rmax]
def sez(P,F,o,x,davanti):
    pt=taglio(P,F,o,x)
    if len(pt)<8: return None
    z=davanti-davanti@x*x; z/=np.linalg.norm(z); y=np.cross(x,z); q=np.c_[(pt-o)@y,(pt-o)@z]; h=ConvexHull(q)
    c=(q.max(0)+q.min(0))/2
    return h.area*1000,*(np.ptp(q,axis=0)*1000),*(c*1000)
if __name__=='__main__':
    m=Modello(D+'wren_intero.glb'); o=Modello('/tmp/w/m/orig.glb')
    G=np.load('/home/user/GameStudio/tools/blender/wren/primi_piani/braccio_guida.npz')
    print([x['name'] for x in m.j['meshes']][:60])
    for l,s in(('R','dx'),('L','sx')):
        sp,go,po=(m.testa(f'DEF-{n}.{l}') for n in('upper_arm','forearm','hand')); si=1 if l=='L' else -1; dv=np.array([.15*si,.26,.95])
        xo=(go-sp)/np.linalg.norm(go-sp); xa=(po-go)/np.linalg.norm(po-go)
        c=lambda M:(lambda p:(p[0][1]['POSITION'].astype(float),p[0][2],p[0][0]))(pezzi(M,'wren_mano_'+s))
        A=c(m);B=c(o); print(l,A[2],len(A[0]),'altezza polso',po,'gomito',go,'spalla',sp)
        for t in np.arange(-.20,0,.03):
            r=sez(G[f'punti_{l}'],G[f'facce_{l}'],go+xo*t,xo,dv); print(f'om {t*1000:5.0f} guida',np.round(r) if r else r)
        for t in np.r_[np.arange(0,.27,.02)]:
            print(f'av {t*1000:5.0f}',*[ (n,np.round(r).astype(int).tolist()) if (r:=sez(p,f,go+xa*t,xa,dv)) else (n,None) for n,p,f in(('guida',G[f'punti_{l}'],G[f'facce_{l}']),('orig',*B[:2]),('ora',*A[:2]))])
