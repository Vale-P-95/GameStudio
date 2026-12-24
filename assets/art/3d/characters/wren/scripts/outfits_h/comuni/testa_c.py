import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='testa.blend'); o=bpy.data.objects['Testa']; me=o.data; M=np.array(o.matrix_world)
V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
c=np.array([V[list(p.vertices)].mean(0) for p in me.polygons]); mi=np.array([p.material_index for p in me.polygons]); u=np.array([np.mean([me.uv_layers[0].data[l].uv[:] for l in p.loop_indices],0) for p in me.polygons]); print([m.name for m in me.materials])
m=me.materials[2]; T=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and 'BC' in n.image.name][0].image; W,H=T.size; px=np.empty(W*H*4,'f4'); T.pixels.foreach_get(px); px=px.reshape(H,W,4)
col=px[np.clip((u[:,1]%1*H).astype(int),0,H-1),np.clip((u[:,0]%1*W).astype(int),0,W-1),:3]
T3=[n for n in me.materials[3].node_tree.nodes if n.type=='TEX_IMAGE' and 'BC' in n.image.name][0].image; W3,H3=T3.size; p3=np.empty(W3*H3*4,'f4'); T3.pixels.foreach_get(p3); p3=p3.reshape(H3,W3,4); k3=mi==3
col[k3]=p3[np.clip((u[k3,1]%1*H3).astype(int),0,H3-1),np.clip((u[k3,0]%1*W3).astype(int),0,W3-1),:3]; print('tinta materiali',[ (m.name,[n.bl_idname for n in m.node_tree.nodes][:9]) for m in me.materials[2:4]])
L=col@[.3,.59,.11]; q=mi==2; print('viso/pelle',(q&(L>.28)).sum(),'capelli',(q&(L<=.28)).sum(),np.percentile(L[q],range(0,101,10)).round(2))
np.savez('testa_c.npz',c=c,mi=mi,col=col,L=L)
