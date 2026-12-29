"""Anelli chiusi di spigoli attorno agli occhi e alla bocca della base."""
import pickle,numpy as np
from collections import defaultdict
B=pickle.load(open('/tmp/wren-testa/base.pkl','rb'));P,F,G=B['P'],B['F'],B['G']
corpo=[f for f,k in zip(F,G) if k=='body'];us=sorted({j for f in corpo for j in f});r={j:i for i,j in enumerate(us)};X=P[us];ff=[[r[j] for j in f] for f in corpo]
ef=defaultdict(set);vf=defaultdict(set);nb=defaultdict(set)
for k,f in enumerate(ff):
    for i in range(4):
        a,b=f[i],f[(i+1)%4];ef[frozenset((a,b))].add(k);vf[a].add(k);nb[a].add(b);nb[b].add(a)
def avanti(a,b):
    if len(nb[b])!=4 or len(vf[b])!=4:return None
    s=ef[frozenset((a,b))]
    for c in nb[b]:
        if c!=a and not(ef[frozenset((b,c))]&s):return c
def anelli(dentro,nmax=60):
    visti=set();out=[]
    for e in list(ef):
        if e in visti:continue
        a,b=tuple(e)
        if not(dentro[a] and dentro[b]):continue
        l=[a,b]
        while len(l)<nmax:
            c=avanti(l[-2],l[-1])
            if c is None or c==l[0]:break
            l.append(c)
        else:c=None
        if c==l[0] and avanti(l[-1],l[0])==l[1]:
            for i in range(len(l)):visti.add(frozenset((l[i],l[(i+1)%len(l)])))
            out.append(l)
    return out
if __name__=='__main__':
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    Q=BVHTree.FromPolygons(P.tolist(),[f for f,k in zip(F,G) if k in('body','helper-l-eye','helper-r-eye')])
    vis=np.array([Q.ray_cast(Vector(p)+Vector((0,-.0015,0)),Vector((0,-1,0)),2.)[0] is None for p in X])
    for n,c,R in(('occhio sx',(.09,.673),.1),('occhio dx',(-.09,.673),.1),('bocca',(0,.44),.13)):
        d=np.linalg.norm(X[:,[0,2]]-c,axis=1)<R
        for l in sorted(anelli(d),key=lambda l:X[l][:,1].mean()):
            q=X[l];print(n,len(l),'c',q.mean(0).round(3),'largh',np.ptp(q[:,0]).round(3),'alt',np.ptp(q[:,2]).round(3),'y',q[:,1].min().round(3),q[:,1].max().round(3),'vis',vis[l].mean().round(2))
