"""Maschere per vertice (spessore, orlo palpebre, interno bocca) cotte in una texture 2K."""
import bpy,numpy as np,pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');o=bpy.data.objects['wren_testa'];me=o.data;d=pickle.load(open('/tmp/wren-testa/fine.pkl','rb'));Y=d['Y1'];ff=d['ff1'];n=len(Y)
c=np.empty(n*3,'f');me.vertices.foreach_get('co',c);print('coincide mm',np.abs(c.reshape(-1,3)-Y).max()*359)
N=np.empty(n*3,'f');me.vertex_normals.foreach_get('vector',N);N=N.reshape(-1,3).astype(float);T=BVHTree.FromPolygons(Y.tolist(),ff)
rng=np.random.default_rng(3);q=rng.normal(size=(24,3));q/=np.linalg.norm(q,axis=1)[:,None];sp=np.zeros(n)
for i in range(n):
    s=0;w=0;p=Y[i]-N[i]*.0012
    for v in q:
        k=-v@N[i]
        if k<0:v=-v;k=-k
        if k<.35:continue
        h=T.ray_cast(Vector(p),Vector(v),.12)[3];s+=k*(h if h is not None else .12);w+=k
    sp[i]=s/max(w,1e-9)*359    # mm
print('spessore mm',np.percentile(sp,[1,10,50,90]).round(1))
A=me.color_attributes.new('masch','FLOAT_COLOR','POINT');tr=np.exp(-sp/9.)   # 1 = sottile, 0 = pieno
z=np.c_[tr,np.clip(d['orlo'],0,1),np.clip(d['bocca'],0,1),np.ones(n)];A.data.foreach_set('color',z.astype('f').ravel())
m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='masch';e=t.nodes.new('ShaderNodeEmission');t.links.new(a.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0])
I=bpy.data.images.new('o',2048,2048,alpha=False,float_buffer=True);I.colorspace_settings.name='Non-Color';k=t.nodes.new('ShaderNodeTexImage');k.image=I;t.nodes.active=k;me.materials.clear();me.materials.append(m)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=1
for x in bpy.data.objects:x.select_set(x==o)
bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='EMIT',margin=16)
p=np.empty(2048*2048*4,'f');I.pixels.foreach_get(p);np.save('/tmp/wren-testa/f_masch.npy',p.reshape(2048,2048,4)[::-1,:,:3].astype('f2'))
