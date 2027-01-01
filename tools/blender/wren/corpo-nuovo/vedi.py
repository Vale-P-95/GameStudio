"""resa in creta: vedi.py scena.npz uscita.png -- npz con v,(f o t); viste 'az,el,cx,cy,cz,larghezza' separate da ;   [W H campioni griglia]"""
import bpy,numpy as np,sys,math
from mathutils import Vector,Euler
def scena(v,f,colore=(.56,.50,.46),sub=0,griglia=False,vc=None,smooth=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    m=bpy.data.meshes.new('m');m.from_pydata(v.tolist(),[],f.tolist());
    if smooth:m.shade_smooth()
    o=bpy.data.objects.new('m',m);s.collection.objects.link(o)
    if sub:
        q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    x=bpy.data.materials.new('x');x.use_nodes=True;N=x.node_tree;B=N.nodes['Principled BSDF'];B.inputs['Base Color'].default_value=(*colore,1);B.inputs['Roughness'].default_value=.55;m.materials.append(x)
    if vc is not None:
        a=m.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[vc,np.ones(len(vc))].astype('f').ravel());n=N.nodes.new('ShaderNodeVertexColor');n.layer_name='c';N.links.new(n.outputs[0],B.inputs['Base Color'])
    if griglia:
        # il filo e' un secondo oggetto sottile, sui lati veri
        o2=bpy.data.objects.new('g',m.copy());s.collection.objects.link(o2);o2.data.materials.clear();y=bpy.data.materials.new('y');y.use_nodes=True;y.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.03,.05,1);o2.data.materials.append(y);w=o2.modifiers.new('w','WIREFRAME');w.thickness=.0011;w.offset=0
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.render.use_persistent_data=True
    s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;b=s.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.75,.8,.9,1);b.inputs[1].default_value=.35
    c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.view_settings.view_transform='Standard'
    for e,an,r in((3.2,.25,(-.75,-.55,0)),(1.1,.6,(-1.1,.9,0)),(1.3,.3,(2.2,.6,0))):   # luci legate alla camera
        l=bpy.data.lights.new('l','SUN');l.energy=e;l.angle=an;lo=bpy.data.objects.new('l',l);s.collection.objects.link(lo);lo.parent=co;lo.rotation_euler=(-.75+0*e,{3.2:-.7,1.1:.9,1.3:2.5}[e],0)
    return o
def scatta(viste,uscita,W=700,H=900,campioni=24):
    s=bpy.context.scene;s.cycles.samples=campioni;c=s.camera;out=[]
    for i,q in enumerate(viste):
        a,e,x,y,z,w=q;r=Euler((math.radians(90-e),0,math.radians(a)));c.rotation_euler=r;c.location=Vector((x,y,z))+r.to_matrix()@Vector((0,0,4));c.data.ortho_scale=w*max(1,H/W);c.data.clip_end=20;s.render.resolution_x=W;s.render.resolution_y=H;p=f'{uscita}_{i}.png';s.render.filepath=p;bpy.ops.render.render(write_still=True);out.append(p)
    return out
def unisci(f,uscita,col=None,testi=None):
    from PIL import Image,ImageDraw,ImageFont
    I=[Image.open(p).convert('RGB') for p in f];col=col or len(I);r=-(-len(I)//col);w,h=I[0].size;t=Image.new('RGB',(w*col,h*r))
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(14,w//28))
    for i,x in enumerate(I):
        t.paste(x,(i%col*w,i//col*h))
        if testi:ImageDraw.Draw(t).text((i%col*w+10,i//col*h+8),testi[i],font=F,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
    t.save(uscita,quality=92)
if __name__=='__main__':
    z=np.load(sys.argv[1]);f=z['f'] if 'f' in z else z['t'];V=[[float(t) for t in q.split(',')] for q in sys.argv[3].split(';')];k=sys.argv[4:]
    scena(z['v'].astype(float),f,sub=int(k[2]) if len(k)>2 else 0,griglia=len(k)>3);unisci(scatta(V,'/tmp/v',int(k[0]) if k else 700,int(k[1]) if len(k)>1 else 900),sys.argv[2])
