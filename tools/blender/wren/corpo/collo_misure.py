"""raggio del collo per angolo e altezza, dalla testa montata: serve a costruire il colletto su misura"""
import bpy,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/wren.blend');bpy.context.view_layer.update();T=[]
for n in('wren_testa','wren_collo'):o=bpy.data.objects[n];M=o.matrix_world;T.append(BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
A=np.arange(0,360,5);Z=np.arange(1.385,1.52,.005);R=np.zeros((len(Z),len(A)))
for i,z in enumerate(Z):
    for j,a in enumerate(A):
        d=Vector((np.sin(np.radians(a)),-np.cos(np.radians(a)),0));h=[t.ray_cast(Vector((0,.005,z)),d,.2)[3] for t in T];h=[x for x in h if x];R[i,j]=max(h) if h else np.nan
for i in range(len(Z)):   # il mento non conta
    g=(np.minimum(A,360-A)<50)&~(R[i]<.053);R[i,g]=.044
from scipy.ndimage import gaussian_filter as gf
R=gf(R,(1.5,1.5),mode=('nearest','wrap'));np.savez('/tmp/wren-corpo/collo_mis.npz',A=A,Z=Z,R=R);print((R[::4,::6]*1000).round())
