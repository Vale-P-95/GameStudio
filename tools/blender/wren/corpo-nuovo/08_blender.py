"""Scrive il file di Blender: scheletro del gioco (nomi DEF-), corpo con 4 ossa per vertice, forme correttive. Poi lo riapre in posa e controlla che la pelle sia la stessa."""
import bpy,sys,os,numpy as np;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.dirname(Q)]
import scheletro as S,gioco;from ossa import *;from mathutils import Matrix,Vector,Quaternion;import pose
S.G.update({k:tuple(map(float,v)) for k,v in G.items()});S.G.update(nocche=tuple(map(float,MAN['f_middle'][0])),punta_mano=tuple(map(float,MAN['f_middle'][3])))
rig=S.costruisci();arm=rig.data;bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');eb=arm.edit_bones
for L,s in(('L',1),('R',-1)):
    for d in MAN:
        for i in(1,2,3):
            b=eb[f'DEF-{d}.0{i}.{L}'];a,c=[Vector(MAN[d][k]*[s,1,1]) for k in(i-1,i)];g=(b.tail-b.head).rotation_difference(c-a);z=g@b.z_axis.copy();b.use_connect=False;b.head,b.tail=a,c;b.align_roll(z)
bpy.ops.object.mode_set(mode='OBJECT');g=gioco.Gioco();n=len(g.V)
me=bpy.data.meshes.new('wren_corpo_nudo');me.from_pydata(g.V.tolist(),[],g.F.tolist());me.shade_smooth();o=bpy.data.objects.new('wren_corpo_nudo',me);bpy.context.scene.collection.objects.link(o)
z=np.load('posa.npz');import mh;m=mh.carica();a=me.color_attributes.new('pelle','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[np.load('colore.npy'),np.ones(n)].astype('f').ravel())
x=bpy.data.materials.new('pelle_prova');x.use_nodes=True;N=x.node_tree;q=N.nodes.new('ShaderNodeVertexColor');q.layer_name='pelle';N.links.new(q.outputs[0],N.nodes['Principled BSDF'].inputs['Base Color']);N.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55;me.materials.append(x)
mancano=[b for b in g.B if b not in arm.bones];print('ossa',len(arm.bones),'mancano',mancano)
for j,b in enumerate(g.B):
    i=np.where(g.W[:,j]>1e-5)[0]
    if len(i):
        v=o.vertex_groups.new(name=b)
        for k in i:v.add([int(k)],float(g.W[k,j]),'REPLACE')
o.parent=rig;mo=o.modifiers.new('ossa','ARMATURE');mo.object=rig;o.shape_key_add(name='Basis')
for k,d in g.K.items():
    for L in'LR':
        d_=d if L=='L' else d[g.mi]*[-1,1,1];sk=o.shape_key_add(name=f'cor_{k}.{L}');sk.data.foreach_set('co',(g.V+d_).astype('f').ravel());sk.value=0
bpy.context.view_layer.update()
def metti(pL,pR):
    """solo le ossa principali; gli aiuti li calcola la regola del gioco (scheletro.aiuti)"""
    def loc(R,b):Q=arm.bones[b].matrix_local.to_3x3();return (Q.inverted()@Matrix(R.tolist())@Q).to_quaternion()
    for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
    for b,R in pL.items():rig.pose.bones[b].rotation_quaternion=loc(R,b)
    SX=np.diag([-1.,1,1])
    for b,R in pR.items():b=b[:-1]+'R';rig.pose.bones[b].rotation_quaternion=loc(SX@R@SX,b)
    S.aiuti(rig);K=me.shape_keys.key_blocks
    for s in K[1:]:s.slider_min=-1;s.value=0
    for L,p in(('L',pL),('R',pR)):
        for k,w in g.attiva(p).items():K[f'cor_{k}.{L}'].value=w
    bpy.context.view_layer.update()
r=[]
for nome,(pL,pR) in pose.P.items():
    metti(pL,pR);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;v=np.empty(n*3,'f');e.vertices.foreach_get('co',v);d=np.linalg.norm(v.reshape(-1,3)-g.posa(pL,pR),axis=1)*1000;r.append(d.max());print(nome,'differenza massima mm',round(d.max(),3),'al 99%',round(np.percentile(d,99),3))
metti({},{});os.makedirs('fuori',exist_ok=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('fuori/wren_corpo_nudo_pieghe.blend'),compress=True)
