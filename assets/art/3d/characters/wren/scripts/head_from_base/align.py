import bpy, sys, json, numpy as np
from mathutils.kdtree import KDTree
a=sys.argv[sys.argv.index("--")+1:]; RAW,OUTF,OUTJ=a[0],a[1],a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=OUTF)
o=bpy.data.objects['WrenOutfit']; me=o.data
acc={i for i,m in enumerate(me.materials) if m and ('Acc' in m.name or 'Occhi' in m.name)}
keep=np.zeros(len(me.vertices),bool)
for p in me.polygons:
    if p.material_index not in acc: keep[list(p.vertices)]=True
oc=np.array([o.matrix_world@v.co for v in me.vertices])[keep]
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=RAW)
r=[x for x in bpy.data.objects if x not in before and x.type=='MESH'][0]
rc=np.array([r.matrix_world@v.co for v in r.data.vertices])
kd=KDTree(len(oc)); [kd.insert(c,i) for i,c in enumerate(oc)]; kd.balance()
s=(oc[:,0].max()-oc[:,0].min())/(rc[:,0].max()-rc[:,0].min())
t=np.array([0,0,oc[:,2].min()-rc[:,2].min()*s]); t[:2]=(oc.min(0)+oc.max(0))[:2]/2-s*(rc.min(0)+rc.max(0))[:2]/2
P=rc[::5]
for it in range(25):
    q=P*s+t; nn=np.array([kd.find(c)[0] for c in q]); d=np.linalg.norm(nn-q,axis=1)
    w=d<np.percentile(d,80); X=P[w]; Y=nn[w]
    mx,my=X.mean(0),Y.mean(0); s=((X-mx)*(Y-my)).sum()/((X-mx)**2).sum(); t=my-s*mx
q=P*s+t; d=np.array([kd.find(c)[2] for c in q])
print("ALIGN s",s,"t",t,"median",np.median(d),"p90",np.percentile(d,90))
json.dump({"s":float(s),"flip":1,"t":[float(x) for x in t]},open(OUTJ,"w"))
