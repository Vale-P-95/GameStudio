"""Toglie i segni scuri dipinti ai lati della radice del naso. Rettangoli letti sul primo piano di fronte."""
import bpy,numpy as np,pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform as bt
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv2.blend');o=bpy.data.objects['wren_testa'];me=o.data;me.calc_loop_triangles();tr=[tuple(t.vertices) for t in me.loop_triangles];lt=[tuple(t.loops) for t in me.loop_triangles];co=[v.co.copy() for v in me.vertices];uv=me.uv_layers.active.data
T=BVHTree.FromPolygons([c[:] for c in co],tr);R=[]
for x0,x1,y0,y1 in((335,392,365,440),(330,372,470,520),(515,555,380,440),(520,570,465,525)):
    for y in np.arange(y0,y1,.33):
        for x in np.arange(x0,x1,.33):
            p,n,i,_=T.ray_cast(Vector(((x/900-.5)*.30,-2,.665-(y/900-.5)*.30)),Vector((0,1,0)));t=tr[i];l=lt[i];R.append(bt(p,co[t[0]],co[t[1]],co[t[2]],*[Vector((*uv[k].uv,0)) for k in l])[:2])
np.save('/tmp/wren-testa/segniuv.npy',np.array(R))
