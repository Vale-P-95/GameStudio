import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='testa_nuova.blend'); o=bpy.data.objects['Testa']; me=o.data
for i,m in enumerate(me.materials):
    ims=[(n.image.name,tuple(n.image.size)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]; ps=[p for p in me.polygons if p.material_index==i]
    if not ps: print(i,m.name,'vuoto'); continue
    uv=np.array([me.uv_layers[0].data[l].uv[:] for p in ps for l in p.loop_indices]); co=np.array([p.center[:] for p in ps]); print(i,m.name,len(ps),uv.min(0).round(3),uv.max(0).round(3),co.min(0).round(3),co.max(0).round(3),ims)
    H,_,_=np.histogram2d(uv[:,1],uv[:,0],bins=24,range=[[0,1],[0,1]]); print('\n'.join(''.join('#' if x else '.' for x in r) for r in H[::-1]))
