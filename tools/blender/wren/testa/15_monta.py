"""Monta testa, occhi e cornee con i materiali; python testa.py -> testa.blend"""
import bpy,numpy as np,pickle,math
from mathutils import Matrix,Vector
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv2.blend');o=bpy.data.objects['wren_testa'];sc=bpy.context.scene
def img(p,nc=True):
    i=bpy.data.images.load(p);i.colorspace_settings.name='Non-Color' if nc else 'sRGB';return i
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
m,t,b=mat('wren_pelle');L=t.links.new
def tex(p,nc=True):x=t.nodes.new('ShaderNodeTexImage');x.image=img(p,nc);return x
L(tex('/tmp/wren-testa/T_colore_p.png',False).outputs[0],b.inputs['Base Color']);L(tex('/tmp/wren-testa/T_rugosita.png').outputs[0],b.inputs['Roughness'])
q=t.nodes.new('ShaderNodeNormalMap');L(tex('/tmp/wren-testa/f_normale.png').outputs[0],q.inputs[1]);L(q.outputs[0],b.inputs['Normal'])
b.inputs['Subsurface Weight'].default_value=.22;b.inputs['Subsurface Radius'].default_value=(1,.45,.28);b.inputs['Subsurface Scale'].default_value=2.2/359;b.inputs['Specular IOR Level'].default_value=.4
o.data.materials.clear();o.data.materials.append(m)
me,t,be=mat('wren_occhio');x=t.nodes.new('ShaderNodeTexImage');x.image=img('/tmp/wren-testa/f_occhio.png',False);t.links.new(x.outputs[0],be.inputs['Base Color']);be.inputs['Roughness'].default_value=.3;be.inputs['Specular IOR Level'].default_value=.35
mc,t,bc=mat('wren_cornea');bc.inputs['Roughness'].default_value=.03;bc.inputs['IOR'].default_value=1.376;bc.inputs['Alpha'].default_value=.0
# lucida e trasparente: riflesso sommato alla trasparenza, come nel gioco
g=t.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.04;tr=t.nodes.new('ShaderNodeBsdfTransparent');fr=t.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.376;mx=t.nodes.new('ShaderNodeMixShader');t.links.new(fr.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(g.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs[0])
U=359.
def giro(nome,prof,uvr,M,ms,seg=48):
    """solido di rivoluzione attorno a -Y; prof=[(raggio,avanti)], uvr=raggi nella texture"""
    v,f,uv=[],[],[]
    for k,(r,d) in enumerate(prof):
        for s in range(seg):a=2*math.pi*s/seg;v.append((r*math.cos(a),-d,r*math.sin(a)))
    for k in range(len(prof)-1):
        for s in range(seg):
            s1=(s+1)%seg;f.append((k*seg+s,k*seg+s1,(k+1)*seg+s1,(k+1)*seg+s));uv+=[(.5+.5*uvr[j]*math.cos(2*math.pi*i/seg),.5+.5*uvr[j]*math.sin(2*math.pi*i/seg)) for j,i in((k,s),(k,s+1),(k+1,s+1),(k+1,s))]
    f.append(tuple(range(seg)));uv+=[(.5+.5*uvr[0]*math.cos(2*math.pi*s/seg),.5+.5*uvr[0]*math.sin(2*math.pi*s/seg)) for s in range(seg)]
    d=bpy.data.meshes.new(nome);d.from_pydata(v,[],f);u=d.uv_layers.new(name='UV');u.data.foreach_set('uv',np.array(uv,'f').ravel());d.materials.append(ms)
    import bmesh;bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(d);bm.free();d.shade_smooth();x=bpy.data.objects.new(nome,d);x.matrix_world=M;sc.collection.objects.link(x)
    # aperta sul fondo la ricalcolatura puo' girarla: fronte verso l'esterno
    if d.polygons[seg*2].normal.dot(Vector(d.polygons[seg*2].center)-Vector((0,0,0)))<0:d.flip_normals()
    return x
for k,(c,R) in pickle.load(open('/tmp/wren-testa/occhi.pkl','rb')).items():
    ri=5.95/U;th=math.asin(ri/R);lim=R*math.cos(th);pr=[];uvr=[]
    for r,dd in((.0,1.05),(.325,1.0),(.36,.75),(.55,.72),(.78,.62),(.93,.42),(1.,.12)):pr.append((max(r,.01)*ri,lim-dd/U));uvr.append(max(r,.01)*.5)
    for a in np.r_[np.linspace(th+.02,1.0,8),np.linspace(1.15,2.7,9)]:pr.append((R*math.sin(a),R*math.cos(a)));uvr.append(.5+.5*min((a-th)/(1.45-th),1.3))
    M=Matrix.Translation(Vector(c.tolist()))@Matrix.Rotation(math.radians(5),4,'X');s='sx' if k=='l' else 'dx'
    e=giro('wren_occhio_'+s,pr,uvr,M,me)
    # cornea: calotta di raggio 7.8 mm raccordata alla sclera
    rc=7.9/U;tc=th+.10;r0=R*1.004*math.sin(tc);d0=R*1.004*math.cos(tc);ac=math.asin(min(r0/rc,1));cp=[]
    for a in np.linspace(0.01,ac,14):cp.append((rc*math.sin(a),d0+(rc*math.cos(a)-rc*math.cos(ac))*.86))
    for a in np.linspace(tc+.05,1.5,9):cp.append((R*1.004*math.sin(a),R*1.004*math.cos(a)))
    z=giro('wren_cornea_'+s,cp,[p[0]/R*.5 for p in cp],M,mc);z.parent=e;z.matrix_parent_inverse=e.matrix_world.inverted()
exec(open(__file__.rsplit('/',1)[0]+'/ciglia.py').read())
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/testa2.blend')
