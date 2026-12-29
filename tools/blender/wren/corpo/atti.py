"""Pose di prova, usate dai fermi e dal video"""
import sys,os,math
sys.path.insert(0,os.environ.get('WREN_TOOLS','tools/blender/wren'))
import bpy,json,numpy as np,scheletro as S
from mathutils import Vector,Quaternion,Matrix
J=json.load(open('/tmp/wren-corpo/giunte_mani.json'));S.G.update({"spalla":(.166,.045,1.370),"gomito":(.272,.062,1.140),"polso":tuple(J['L']['polso']),"anca":(.090,.012,.875),"ginocchio":(.118,.028,.485)})
def assi(L):
    s=1 if L=='L' else -1;u=(S.v('gomito',s)-S.v('spalla',s)).normalized();w=(S.v('polso',s)-S.v('gomito',s)).normalized();return s,u,w
def abbassa(r,L,g):s,u,w=assi(L);S.ruota(r,f'DEF-upper_arm.{L}',(0,1,0),g*s)          # + verso il fianco
def alza(r,L,g):
    s,u,w=assi(L);S.ruota(r,f'DEF-upper_arm.{L}',(0,-1,0),g*s*.8);S.ruota(r,f'DEF-shoulder.{L}',(0,-1,0),g*s*.22)
def avanti(r,L,g):S.ruota(r,f'DEF-upper_arm.{L}',(1,0,0),-g)
def gomito(r,L,g):s,u,w=assi(L);S.ruota(r,f'DEF-forearm.{L}',u.cross(Vector((0,-1,0))).normalized(),g)
def gira_mano(r,L,g):s,u,w=assi(L);S.ruota(r,f'DEF-hand.{L}',w,g*s)
def piega_polso(r,L,g):s,u,w=assi(L);S.ruota(r,f'DEF-hand.{L}',Vector((0,1,0)).cross(w).normalized()*1,g)
def anca(r,L,g):S.ruota(r,f'DEF-thigh.{L}',(1,0,0),-g)
def ginocchio(r,L,g):S.ruota(r,f'DEF-shin.{L}',(1,0,0),g)
def piede(r,L,g):S.ruota(r,f'DEF-foot.{L}',(1,0,0),g)
def dita(r,L,g,pollice=None):
    """chiusura delle dita: g da 0 a 1"""
    s=1 if L=='L' else -1
    for d in('f_index','f_middle','f_ring','f_pinky'):
        p=[Vector(x) for x in J[L][d]];w=(p[3]-p[0]).normalized();ax=w.cross(Vector((0,1,0))).normalized()  # verso il palmo (+y)
        # mano a riposo: le dita si chiudono a cascata, dall'indice al mignolo, e si riaccostano al medio
        c=1+({'f_index':.8,'f_middle':1.05,'f_ring':1.22,'f_pinky':1.3}[d]-1)*max(0,1-g*1.6)
        m_=[Vector(x) for x in J[L]['f_middle']];wm=(m_[3]-m_[0]).normalized();qr=w.rotation_difference(wm);S.ruota(r,f'DEF-{d}.01.{L}',qr.axis,math.degrees(qr.angle)*.8*min(1,g*5))
        for i,a in((1,72),(2,95),(3,55)):S.ruota(r,f'DEF-{d}.0{i}.{L}',ax,a*g*c)
    p=[Vector(x) for x in J[L]['thumb']];w=(p[3]-p[0]).normalized();q=g if pollice is None else pollice;m=Vector(J[L]['f_middle'][0])-Vector(J[L]['polso'])
    S.ruota(r,f'DEF-thumb.01.{L}',m.normalized(),-38*q*s);ax=w.cross(Vector((s,.6,-.1))).normalized();S.ruota(r,f'DEF-thumb.02.{L}',ax,38*q);S.ruota(r,f'DEF-thumb.03.{L}',ax,45*q)
def riposo(r,L,g=.26,palmo=-28):
    """mano a riposo: palmo verso la coscia, dita raccolte"""
    gira_mano(r,L,palmo);dita(r,L,g,g*2.2)
def giacca(r,lembo,g1,g2):
    a=math.radians({'FL':35,'SL':95,'B':180,'SR':-95,'FR':-35}[lembo]);ax=Vector((0,0,-1)).cross(Vector((math.sin(a),-math.cos(a),0)))
    S.ruota(r,f'DEF-jacket.{lembo}.1',ax,g1);S.ruota(r,f'DEF-jacket.{lembo}.2',ax,g2)
def busto(r,asse,g):
    for n,q in(('DEF-spine.001',.3),('DEF-spine.002',.35),('DEF-spine.003',.35)):S.ruota(r,n,asse,g*q)
def testa(r,asse,g):S.ruota(r,'DEF-neck',asse,g*.4);S.ruota(r,'DEF-head',asse,g*.6)
def abbassa_bacino(r,dz,dy=0):
    p=r.pose.bones['DEF-hips'];p.location=p.bone.matrix_local.to_3x3().inverted()@Vector((0,dy,dz))*r.data.get('scala_corpo',1)
def scena(blend,W,H,camp=12,persp=70):
    bpy.ops.wm.open_mainfile(filepath=blend);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=camp;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=80;s.render.use_persistent_data=True
    s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;b=s.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.62,.72,.85,1);b.inputs[1].default_value=.45
    for e,a,rot,c in((3.2,.12,(.75,.15,-.65),(1,.93,.82)),(.9,.4,(1.2,0,2.6),(.75,.85,1))):
        l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=a;l.color=c;o=bpy.data.objects.new('l',l);o.rotation_euler=rot;s.collection.objects.link(o)
    me=bpy.data.meshes.new('t');me.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[],[(0,1,2,3)]);t=bpy.data.objects.new('t',me);s.collection.objects.link(t);m=bpy.data.materials.new('t');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.30,.29,.27,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;me.materials.append(m)
    c=bpy.data.cameras.new('c');c.lens=persp;co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.resolution_x=W;s.render.resolution_y=H;s.view_settings.view_transform='Standard'
    return s,co,next(o for o in bpy.data.objects if o.type=='ARMATURE')
def guarda(co,ang,alt,dist,mira):
    a=math.radians(ang);m=Vector(mira);co.location=m+Vector((math.sin(a)*dist,-math.cos(a)*dist,alt));co.rotation_euler=(m-co.location).to_track_quat('-Z','Y').to_euler()
