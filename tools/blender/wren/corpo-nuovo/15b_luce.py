"""Luce del cielo che arriva nelle pieghe (occlusione), cotta a riposo sul corpo cucito. Scrive texture/corpo_mappe.png: R=G occlusione, B=0 (niente luce passante)"""
import bpy,pickle,cv2,numpy as np
o=pickle.load(open('cucito.pkl','rb'));R=1024;bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
for k in('corpo','testa','mano_L','mano_R'):
    d=o[k];m=bpy.data.meshes.new(k);m.from_pydata(d['x'].tolist(),[],d['i'].tolist());m.shade_smooth();q=bpy.data.objects.new(k,m);s.collection.objects.link(q)
    if k=='corpo':m.normals_split_custom_set_from_vertices(d['n'].tolist());l=m.uv_layers.new(name='u');l.data.foreach_set('uv',d['uv'][d['i']].astype('f').ravel());b=q
im=bpy.data.images.new('c',R,R,float_buffer=True);im.colorspace_settings.name='Non-Color';x=bpy.data.materials.new('m');x.use_nodes=True;n=x.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;x.node_tree.nodes.active=n;b.data.materials.append(x)
s.world=bpy.data.worlds.new('w');s.world.light_settings.distance=.14;s.render.engine='CYCLES';s.cycles.samples=48;bpy.context.view_layer.objects.active=b;b.select_set(True);bpy.ops.object.bake(type='AO',margin=12)
p=np.empty(R*R*4,'f');im.pixels.foreach_get(p);a=cv2.GaussianBlur(p.reshape(R,R,4)[::-1,:,0],(0,0),1.2);z=np.zeros_like(a);cv2.imwrite('texture/corpo_mappe.png',(np.clip(np.dstack([z,a,a]),0,1)*255).astype('u1'))
