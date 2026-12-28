"""Trova la riga dove le palpebre toccano il bulbo. Dal centro del bulbo si guarda verso fuori: dove il raggio incontra la palpebra c'e' pelle."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter1d
def co(d,n):
    a=np.empty(n*3,'f'); d.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def mondo(o):
    M=np.array(o.matrix_world); return co(o.data.vertices,len(o.data.vertices))@M[:3,:3].T+M[:3,3]
def orlo(lato,N=192):
    """lato 'dx'/'sx' -> centro, raggio, direzioni N x 3 (senso orario visto da davanti), distanza della pelle"""
    t=bpy.data.objects['wren_testa']; t.data.calc_loop_triangles(); V=mondo(t)
    A=BVHTree.FromPolygons([Vector(v) for v in V],[x.vertices[:] for x in t.data.loop_triangles])
    e=mondo(bpy.data.objects['wren_occhio_'+lato]); C=(e.min(0)+e.max(0))/2; R=np.percentile(np.linalg.norm(e-C,axis=1),50)
    # asse: verso il centro dell'apertura, non dello sguardo
    asse=np.array([0,-1,0.]); 
    def coperto(d):
        h=A.ray_cast(Vector(C+d*R*.80),Vector(d),.0095); return h[3]
    for giro in range(3):
        s=np.cross(asse,[0,0,1.]); s/=np.linalg.norm(s); u=np.cross(s,asse); D=[];T=[]
        for k in range(N):
            a=2*np.pi*k/N; b=s*np.cos(a)+u*np.sin(a)
            lo,hi=0.02,None
            for al in np.arange(.04,1.5,.02):
                if coperto(asse*np.cos(al)+b*np.sin(al)) is not None: hi=al;break
                lo=al
            if hi is None: hi=1.5
            for _ in range(9):
                m=(lo+hi)/2
                if coperto(asse*np.cos(m)+b*np.sin(m)) is not None: hi=m
                else: lo=m
            d=asse*np.cos(hi)+b*np.sin(hi); D.append(d); T.append((coperto(d) or np.nan)+.80*R)
        D=np.array(D); asse=D.mean(0); asse/=np.linalg.norm(asse)
    return C,R,D,np.array(T),V
