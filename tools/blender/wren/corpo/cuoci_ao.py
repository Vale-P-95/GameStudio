"""occlusione e spessore della testa nella sua UV: R occlusione, G occlusione con i capelli, B spessore (1 = sottile)"""
import bpy,sys,numpy as np
q=sys.argv[1];bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/wren_rig.blend');s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2
o=bpy.data.objects['wren_testa'];tieni={'ao':['wren_testa','wren_occhio_dx','wren_occhio_sx','wren_collo'],'aoc':['wren_testa','wren_occhio_dx','wren_occhio_sx','wren_collo','wren_capelli','w_farsetto','w_giacca'],'sp':['wren_testa']}[q]
for x in bpy.data.objects:x.hide_render=x.name not in tieni and x.type=='MESH'
for m in list(o.modifiers):o.modifiers.remove(m)
if o.data.shape_keys:o.shape_key_clear()
m=bpy.data.materials.new('b');m.use_nodes=True;t=m.node_tree;I=bpy.data.images.new('o',1024,1024,float_buffer=True);I.colorspace_settings.name='Non-Color';n=t.nodes.new('ShaderNodeTexImage');n.image=I;a=t.nodes.new('ShaderNodeAmbientOcclusion');a.samples=1;a.inside=q=='sp';a.inputs['Distance'].default_value={'ao':.05,'aoc':.12,'sp':.022}[q];e=t.nodes.new('ShaderNodeEmission');t.links.new(a.outputs['AO'],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0]);t.nodes.active=n
o.data.materials.clear();o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;s.render.bake.margin=16;bpy.ops.object.bake(type='EMIT')
p=np.empty(1024*1024*4,'f');I.pixels.foreach_get(p);np.save(f'/tmp/wren-corpo/h_{q}.npy',p.reshape(1024,1024,4)[::-1,:,0])
