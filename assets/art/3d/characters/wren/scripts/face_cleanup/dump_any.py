import bpy, os, numpy as np
o=bpy.data.objects[os.environ['OBJ']]; me=o.data; mw=o.matrix_world
me.calc_loop_triangles()
# only triangles whose material uses the BC image
bcmat=set()
for i,m in enumerate(me.materials):
    if m and m.node_tree and any(n.type=='TEX_IMAGE' and n.image and n.image.name.startswith(os.environ['BCNAME']) for n in m.node_tree.nodes): bcmat.add(i)
tris=[t for t in me.loop_triangles if t.material_index in bcmat]
uvl=me.uv_layers.active.data
co=np.array([mw@v.co for v in me.vertices]); nrm=np.array([mw.to_3x3()@v.normal for v in me.vertices])
tv=np.array([t.vertices[:] for t in tris]); tuv=np.array([[uvl[l].uv[:] for l in t.loops] for t in tris])
alltv=np.array([t.vertices[:] for t in me.loop_triangles])
np.savez(os.environ['NPZ'],co=co,nrm=nrm,tv=tv,tuv=tuv,alltv=alltv); print('DUMP',len(tv),len(alltv))
