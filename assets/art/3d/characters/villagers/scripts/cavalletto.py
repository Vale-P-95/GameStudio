"""Banco da sega: due cavalletti a croce, un tronco di cedro col taglio a meta' e segatura per terra. Si lancia con python (bpy); scrive OUT/sawbuck/sawbuck.glb"""
import bpy,numpy as np,os,math
from mathutils import Vector
W=os.environ.get('REPO','/home/user/GameStudio/')+'assets/art/3d/environments/trees/textures/'; OUT=os.environ.get('OUT','/home/user/work/nuovi/')+'sawbuck/'; os.makedirs(OUT,exist_ok=True); rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
def materiale(nome,file=None,col=None,lato=512):
    m=bpy.data.materials.new(nome); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.88; b.inputs['Specular IOR Level'].default_value=.3
    if file:
        i=bpy.data.images.load(W+file); i.scale(lato,lato); i.pack(); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=i; m.node_tree.links.new(t.outputs[0],b.inputs[0])
    else: b.inputs[0].default_value=(*col,1)
    return m
CORT=materiale('Bark','tree_cedar_bark.png'); TAGLIO=materiale('Cut','tree_cedar_cut.png',256); PALO=CORT
def tubo(nome,C,r,lati=20,mat=CORT,ripeti=1.0,fondo=None):
    """tronco lungo i centri C; fondo(k,a)->altezza massima (intaglio); tappi col disegno degli anelli"""
    C=np.asarray(C,float); n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; V=[];lun=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    rif=np.array([0,0,1.]) if abs(T[0][2])<.8 else np.array([1.,0,0])
    for k in range(n):
        N=np.cross(rif,T[k]); N/=np.linalg.norm(N); B=np.cross(T[k],N); a=np.linspace(0,2*np.pi,lati,endpoint=False); g=1+.05*np.sin(a*3+k*.5)+.03*np.sin(a*5-k*.8); P=C[k]+(np.cos(a)*g)[:,None]*N*r[k]+(np.sin(a)*g)[:,None]*B*r[k]
        if fondo and fondo(k): P[:,2]=np.minimum(P[:,2],C[k][2]+.005)
        V+=list(P)
    F=[(k*lati+i,k*lati+(i+1)%lati,(k+1)*lati+(i+1)%lati,(k+1)*lati+i) for k in range(n-1) for i in range(lati)]; tappi=[tuple(range(lati))[::-1],tuple((n-1)*lati+i for i in range(lati))]
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V],[],F+tappi); me.materials.append(mat); me.materials.append(TAGLIO); uv=me.uv_layers.new().data
    for f in me.polygons:
        cap=f.index>=len(F); f.use_smooth=not cap; f.material_index=int(cap)
        for q,l in enumerate(f.loop_indices):
            v=me.loops[l].vertex_index
            if cap: a=2*np.pi*(v%lati)/lati; uv[l].uv=(.25+.215*np.cos(a),.5+.44*np.sin(a))
            else:
                k,i=divmod(v,lati); i=lati if (i==0 and q in(1,2)) else i; uv[l].uv=(i/lati*ripeti,lun[k]*1.3)
        if not cap and fondo and any(fondo(me.loops[l].vertex_index//lati) for l in f.loop_indices): f.use_smooth=False; f.material_index=1 if all(V[me.loops[l].vertex_index][2]>=C[0][2]-.02 for l in f.loop_indices) else 0
    o=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(o); return o
# tronco: assi Blender, X lungo il tronco, Z su
x=np.r_[np.linspace(-.92,.665,14),.6725,.6735,.6865,.6875,np.linspace(.70,1.02,4)]; R=.108-.012*(x+.92)/1.94+.003*np.sin(x*9)
C=np.c_[x,.012*np.sin(x*2.1),.655+.008*np.cos(x*1.7)]; oo=[tubo('Log',C,R,24,fondo=lambda k:14<=k-1<=15)]
for cx in(-.42,.36):
    for s in(-1,1): oo.append(tubo(f'Leg{cx}{s}',[(cx+s*.022,-s*.33,-.02),(cx+s*.022,0,.40),(cx+s*.022,s*.235,.80)],[.034,.031,.027],10,ripeti=.4))
for y in(-.13,.13): oo.append(tubo(f'Rail{y}',[(-.56,y*1.25,.21),(0,y*1.22,.215),(.50,y*1.25,.205)],[.022,.024,.021],8,ripeti=.3))
# segatura e un pezzo gia' tagliato
seg=materiale('Sawdust',col=(.33,.18,.075)); a=np.linspace(0,2*np.pi,18,endpoint=False); V=[(.68,.0,.045)]; F=[]
for q,(r,h) in enumerate(((.10,.034),(.20,.012),(.29,-.01))):
    V+=[(.68+r*(1+.18*np.sin(3*t+q)+rng.normal(0,.05))*math.cos(t)*.8,r*(1+.15*np.cos(2*t))*math.sin(t),h+rng.normal(0,.003)*(q<2)) for t in a]
F=[(0,1+i,1+(i+1)%18) for i in range(18)]+[(1+q*18+i,1+(q+1)*18+i,1+(q+1)*18+(i+1)%18,1+q*18+(i+1)%18) for q in(0,1) for i in range(18)]
me=bpy.data.meshes.new('Sawdust'); me.from_pydata(V,[],F); me.materials.append(seg); [setattr(f,'use_smooth',True) for f in me.polygons]; o=bpy.data.objects.new('Sawdust',me); bpy.context.collection.objects.link(o); oo.append(o)
for i,(px,py,g) in enumerate(((1.18,.32,.5),(1.30,-.06,1.9),(1.02,.52,2.6))): d=np.array([math.cos(g),math.sin(g),0])*.17; c=np.array([px,py,.088]); oo.append(tubo(f'Round{i}',[c-d,c,c+d],[.095,.098,.094],18))
for o in oo: o.select_set(True)
bpy.context.view_layer.objects.active=oo[0]; bpy.ops.object.join(); o=bpy.context.object; o.name='Sawbuck'; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.export_scene.gltf(filepath=OUT+'sawbuck.glb',export_format='GLB',export_yup=True,export_image_format='JPEG',export_jpeg_quality=92); bpy.ops.wm.save_as_mainfile(filepath='/home/user/work/sawbuck.blend')
print('triangoli',sum(len(f.vertices)-2 for f in o.data.polygons),os.path.getsize(OUT+'sawbuck.glb')//1024,'KB')
