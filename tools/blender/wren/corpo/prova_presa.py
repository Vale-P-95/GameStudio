"""prova_presa.py: applica presa.json allo scheletro, aggancia la spada e rende i primi piani come nella tavola 8b; misura quanto la mano entra nel manico"""
import sys;sys.path.insert(0,'/tmp/wren-corpo')
from atti import *
from mathutils.bvhtree import BVHTree
PR=json.load(open('/tmp/wren-corpo/presa.json'))
def stringi(r,L):
    q=PR[L]
    for d,v in q['dita'].items():
        if abs(v['apre'])>.2:S.ruota(r,f'DEF-{d}.01.{L}',Vector(q['n']),v['apre'])
        for i,a in enumerate(v['gradi']):
            ax=Quaternion(Vector(q['n']),0)@Vector(v['asse']);S.ruota(r,f'DEF-{d}.0{i+1}.{L}',ax,a)
    p=q['pollice'];g=p['gradi']
    # stessa composizione del calcolo: R = tr * wm * n
    b=r.pose.bones[f'DEF-thumb.01.{L}'];b.rotation_mode='QUATERNION';m=b.bone.matrix_local.to_3x3();R=Quaternion(Vector(q['tr']),math.radians(g[0]))@Quaternion(Vector(q['wm']),math.radians(g[1]))@Quaternion(Vector(q['n']),math.radians(g[2]));b.rotation_quaternion=(m.inverted()@R.to_matrix()@m).to_quaternion()
    for i in(1,2):S.ruota(r,f'DEF-thumb.0{i+1}.{L}',Vector(p['asse']),g[2+i])
def spada(r,L='R'):
    """matrice della spada (z lungo la lama, x = filo, guardia a z=.058) attaccata all'osso della mano"""
    k=r.data.get('scala_corpo',1);q=PR[L];z=Vector(q['lungo']);x=Vector(q['filo']);y=z.cross(x);T=Matrix((x,y,z)).transposed().to_4x4();T.translation=(Vector(q['centro'])+z*(q['guardia']-.054))*k;T=T@Matrix.Scale(k,4);bpy.context.view_layer.update();b=r.pose.bones[f'DEF-hand.{L}'];return r.matrix_world@b.matrix@b.bone.matrix_local.inverted()@T
if __name__=='__main__':
    s,co,r=scena(sys.argv[1] if len(sys.argv)>1 else '/tmp/wren-corpo/wren_rig.blend',760,620,10);bpy.ops.import_scene.gltf(filepath='/mnt/project-files/wren/spada/wpn_wren_sword.glb');sp=bpy.context.selected_objects[0];sp.rotation_mode='QUATERNION'
    S.azzera(r);stringi(r,'R');stringi(r,'L');S.aiuti(r);sp.matrix_world=spada(r);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    MS=sp.matrix_world;t=BVHTree.FromPolygons([MS@v.co for v in sp.data.vertices],[tuple(p.vertices) for p in sp.data.polygons]);m=bpy.data.objects['wren_mano_dx'].evaluated_get(dg);W=m.matrix_world;D=[]
    for v in m.data.vertices:
        c=W@v.co;h=t.find_nearest(c,.03)
        if h[0]:D.append((c-h[0]).dot(h[1])*1000)
    D=np.array(D);print('a contatto (entro 1,5 mm):',int((abs(D)<1.5).sum()),'dentro oltre 2 mm:',int((D<-2).sum()),'max dentro mm',D.min().round(1))
    c=r.matrix_world@r.pose.bones['DEF-hand.R'].tail
    for i,(a,al) in enumerate(((10,.05),(190,.05),(-80,.05),(100,.0))):
        guarda(co,a,al,.85,c+Vector((0,0,-.03)));s.render.filepath=f'/tmp/wren-corpo/pr_{i}.png';bpy.ops.render.render(write_still=True)
