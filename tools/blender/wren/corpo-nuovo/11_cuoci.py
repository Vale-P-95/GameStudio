"""Colore e rilievo fine del modello Tripo cotti sulla mappa della maglia nuova (Cycles, da alto a basso): 11_cuoci.py colore|normale [lato]. Scrive cotto_*.npy"""
import bpy,sys,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from maglia import *;import uvmh
cosa=sys.argv[1];R=int(sys.argv[2]) if len(sys.argv)>2 else 4096
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/mnt/project-files/wren/corpo-nuovo/corpo-nudo-tripo-h3.1.glb')
t=[x for x in bpy.data.objects if x.type=='MESH'][0];me=t.data;n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);M=np.array(t.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];v=np.c_[v[:,1],-v[:,0],v[:,2]].astype(float);k=1.804/np.ptp(v[:,2]);v=(v-[0,0,v[:,2].min()])*k
t.parent=None;t.matrix_world=__import__('mathutils').Matrix();me.vertices.foreach_set('co',v.astype('f').ravel());me.update();me.shade_smooth()
z=np.load('avv1.npz');P,F=z['v'],z['f'];P=P+norm(P,F)*np.load('rilievo.npz')['r'][:,None];U,FT=uvmh.uv();assert len(FT)==len(F)
b=bpy.data.meshes.new('b');b.from_pydata(P.tolist(),[],F.tolist());b.shade_smooth();l=b.uv_layers.new(name='UVMap');l.data.foreach_set('uv',U[FT].astype('f').ravel());o=bpy.data.objects.new('b',b);s=bpy.context.scene;s.collection.objects.link(o)
im=bpy.data.images.new('c',R,R,alpha=True,float_buffer=True);im.colorspace_settings.name='Non-Color';x=bpy.data.materials.new('m');x.use_nodes=True;N=x.node_tree;q=N.nodes.new('ShaderNodeTexImage');q.image=im;N.nodes.active=q;b.materials.append(x)
mt=me.materials[0];nt=mt.node_tree;B=next(a for a in nt.nodes if a.type=='BSDF_PRINCIPLED');out=next(a for a in nt.nodes if a.type=='OUTPUT_MATERIAL')
if cosa=='colore':
    e=nt.nodes.new('ShaderNodeEmission');nt.links.new(B.inputs['Base Color'].links[0].from_socket,e.inputs[0]);nt.links.new(e.outputs[0],out.inputs[0])
s.render.engine='CYCLES';s.cycles.samples=1 if cosa=='colore' else 4;bpy.context.view_layer.objects.active=o;t.select_set(True);o.select_set(True)
bpy.ops.object.bake(type='EMIT' if cosa=='colore' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.014,max_ray_distance=.03,margin=0,normal_space='TANGENT')
p=np.empty(R*R*4,'f');im.pixels.foreach_get(p);np.save(f'cotto_{cosa}.npy',p.reshape(R,R,4).astype('f2'));print(cosa,'pieni',(p[3::4]>0).mean())
