"""volume e compenetrazioni nelle pose delle tavole"""
import sys,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));import bpy,importlib;t9=importlib.import_module('09_tavole');from mathutils.bvhtree import BVHTree;from mathutils import Vector
g=t9.g;F=g.F;T=np.r_[F[:,:3],F[:,[0,2,3]]]
vol=lambda Y:np.einsum('ij,ij->i',Y[T[:,0]],np.cross(Y[T[:,1]],Y[T[:,2]])).sum()/6*1000
v0=vol(g.V);B=g.B;gr={'gomito':('forearm.','forearm.tw','hand.L'),'ginocchio':('shin','foot','toe')}
for n,z in(('g45','gomito'),('g90','gomito'),('g130','gomito'),('k45','ginocchio'),('k90','ginocchio'),('k130','ginocchio'),('t',0),('alto',0),('avanti',0),('incrocio',0),('a90',0),('sq',0)):
    Y=g.posa(*t9.P[n]);r=''
    if z:
        w=g.W[:,[i for i,b in enumerate(B) if b.endswith('.L') and any(k in b for k in gr[z])]].sum(1);a=w>.9;su=[i for i,b in enumerate(B) if b.endswith('.L') and ('upper_arm' if z=='gomito' else 'thigh') in b];b_=g.W[:,su].sum(1)>.5
        bv=BVHTree.FromPolygons(Y.tolist(),F[b_[F].all(1)].tolist());p=[]
        for y in Y[a&(g.V[:,0]>0)]:
            q,nn,_,d=bv.find_nearest(Vector(y),.04)
            if q and (Vector(y)-q).dot(nn)<0 and d<.03 and abs((Vector(y)-q).normalized().dot(nn))>.95:p.append(d*1000)
        r=f'| punti dentro {len(p)}, profondita max mm {max(p,default=0):.1f}'
    print(n,f'volume {100*(vol(Y)/v0-1):+.2f}% del corpo ({vol(Y)-v0:+.2f} l)',r)
print('litri',v0)
