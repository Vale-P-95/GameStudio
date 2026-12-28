"""Apre la palpebra superiore di quanto misurato sulla tavola (1,6 mm) senza toccare le pose assolute del battito"""
import bpy,numpy as np
AP=.18
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/testa4.blend')
for n in('wren_testa','wren_ciglia'):
    o=bpy.data.objects[n];K=o.data.shape_keys.key_blocks;N=len(o.data.vertices)
    def g(k):a=np.empty(N*3,'f');k.data.foreach_get('co',a);return a.reshape(-1,3)
    B=g(K[0]);W=g(K['eyeBlinkLeft'])-B+g(K['eyeBlinkRight'])-B
    # si alza solo la palpebra di sopra; quella di sotto resta
    s=np.clip(-W[:,2]*359/1.5,0,1)[:,None];d=-AP*W*s;fissi=('Basis','eyeBlinkLeft','eyeBlinkRight')
    for k in K:
        c=g(k)
        if k.name.startswith('eyeBlink'):
            L=k.name.endswith('Left');m=(B[:,0]>0) if L else (B[:,0]<0);c=np.where(m[:,None],c,c+d)   # chiuso resta chiuso
        else:c=c+d
        k.data.foreach_set('co',c.ravel())
    o.data.vertices.foreach_set('co',(B+d).ravel());o.data.update();print(n,'mm',np.abs(d[:,2]).max()*359)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/testa5.blend')
T=bpy.data.materials['wren_pelle'].node_tree.nodes['Image Texture'].image;T.filepath='/tmp/wren-testa/T_colore_s.png';T.reload()
T=bpy.data.materials['wren_occhio'].node_tree.nodes['Image Texture'].image;T.filepath='/tmp/wren-testa/f_occhio_t.png';T.reload()
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/testa5.blend')
