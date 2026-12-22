import bpy,numpy as np,colorsys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def load(n):
    bpy.ops.wm.open_mainfile(filepath=f'/home/user/work/out/{n}/_work/{n}_high.blend')
    o=bpy.data.objects[n+'_high']; me=o.data; N=len(me.vertices)
    c=np.empty(N*3,'f'); me.vertices.foreach_get('co',c); c=c.reshape(-1,3)
    k=np.empty(N*4,'f'); me.color_attributes['Col'].data.foreach_get('color',k); k=k.reshape(-1,4)[:,:3]
    e=np.empty(len(me.edges)*2,'i'); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
    return o,c,k,e
def adj(e,N): return coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(N,N)).tocsr()
def comps(m,e):
    s=e[m[e].all(1)]; N=len(m); _,l=connected_components(coo_matrix((np.ones(len(s)),(s[:,0],s[:,1])),(N,N)),directed=False)
    l[~m]=-1; return l
if __name__=='__main__':
    for n in('pim','uomo','donna'):
        o,c,k,e=load(n); r,g,b=k.T; x,y,z=c.T
        A=adj(e,len(c)); A=A+A.T; deg=np.asarray(A.sum(1)).ravel()
        if n=='pim': m=(b<.62*g)&(r>g*1.15)&(z>.45)&(z<.93)
        elif n=='uomo': m=(r>.42)&(b<.45*g)&(r>g*1.05)&(z>.8)&(z<1.4)
        else: m=(z>1.45)&(z<1.6)&(abs(x)>.09)&(r<.35)
        w=m.astype(float)
        for _ in range(3): w=(A@w)/deg
        m=w>.5
        l=comps(m,e); u,q=np.unique(l[l>=0],return_counts=True)
        print(n)
        for i in u[np.argsort(-q)][:14]:
            p=c[l==i]; print('  ',i,len(p),p.min(0).round(3),p.max(0).round(3),k[l==i].mean(0).round(2))
