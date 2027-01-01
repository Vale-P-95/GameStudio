"""colore della pelle e dei pantaloncini dalla texture di Tripo, un valore per vertice"""
import bpy,numpy as np,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from scipy.spatial import cKDTree;from maglia import *
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/mnt/project-files/wren/corpo-nuovo/corpo-nudo-tripo-h3.1.glb')
o=[x for x in bpy.data.objects if x.type=='MESH'][0];m=o.data;n=len(m.vertices);v=np.empty(n*3,'f');m.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];v=np.c_[v[:,1],-v[:,0],v[:,2]].astype(float);k=1.804/np.ptp(v[:,2]);v=(v-[0,0,v[:,2].min()])*k
uv=np.empty(len(m.loops)*2,'f');m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);li=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',li);u=np.zeros((n,2));u[li]=uv
i=next(x for x in bpy.data.images if x.name.startswith('Color'));p=np.empty(4096*4096*4,'f');i.pixels.foreach_get(p);p=p.reshape(4096,4096,4)[:,:,:3]
c=p[np.clip((u[:,1]*4096).astype(int),0,4095),np.clip((u[:,0]*4096).astype(int),0,4095)]
z=np.load('avv1.npz');d,j=cKDTree(v).query(z['v'],k=12,workers=4);C=c[j].mean(1);C=np.where(C<=.04045,C/12.92,((C+.055)/1.055)**2.4) if i.colorspace_settings.name=='sRGB' else C
mi=np.load('pesi.npz')['mi'];C=(C+C[mi])/2;np.save('colore.npy',C);print(C.mean(0),i.colorspace_settings.name)
# ascella: la texture di Tripo ha grigi e neri finti, si riempie con la pelle attorno
V=z['v'];F=z['f'];import scipy.sparse as sp;L=sp.identity(len(V))-lap(F,len(V));x=np.abs(V[:,0]);sat=(C.max(1)-C.min(1))/np.maximum(C.max(1),1e-3);lum=C.mean(1)
m=(V[:,2]>1.06)&(V[:,2]<1.5)&((sat<.45)|(lum<.13));m=(np.stack([m.astype(float)]).T);
for _ in range(4):m=np.maximum(m,L@m)
m=(m[:,0]>.15)&(x>.09);print('ascella',m.sum());D=C.copy();D[m]=C[(~m)&(V[:,2]>1.2)&(x<.25)&(x>.1)].mean(0)
for _ in range(500):q=L@D;D[m]=q[m]
np.save('colore.npy',D)
