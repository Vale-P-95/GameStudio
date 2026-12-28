"""Toglie i solchi di capelli e sopracciglia da Meshy, poi quadriflow."""
import bpy,numpy as np,scipy.sparse as sp,sys,time
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/meshy_saldo.blend');o=next(x for x in bpy.data.objects if x.type=='MESH');me=o.data
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float)
with bpy.data.libraries.load('/tmp/wren-testa/meshy.blend') as (a,b): b.images=[i for i in a.images if i!='Render Result']
for i in bpy.data.images: i.use_fake_user=True
im=bpy.data.images['Image_0'];w,h=im.size;p=np.empty(w*h*4,'f');im.pixels.foreach_get(p);p=p.reshape(h,w,4)[...,:3]
from PIL import Image,ImageFilter
L=(p.mean(2)*255).astype('uint8');L=np.asarray(Image.fromarray(L).filter(ImageFilter.GaussianBlur(4)))/255.
uv=np.empty(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
li=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',li)
l=np.zeros(n);l[li]=L[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
print('luce',np.percentile(l,[5,25,50,75,95]).round(3))
e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();W=sp.diags(1/A.sum(1).A1)@A if hasattr(A.sum(1),'A1') else sp.diags(1/np.asarray(A.sum(1)).ravel())@A
capelli=((l<.40)&(v[:,2]>.42)&((v[:,2]>.70)|(v[:,1]>-.12)))|((v[:,1]>.08)&(v[:,2]>.30)&(v[:,2]<.62)&(abs(v[:,0])<.2))
m=capelli.astype(float)
for _ in range(10):m=np.maximum(m,W@m*(1+0))       # allarga e chiude i buchi
m=(m>.02).astype(float)
for _ in range(5):m=W@m
m=np.clip(m*1.15,0,1)
# occhi fuori dalla maschera
le=np.load('/tmp/wren-testa/meshy_colore_v0.npy');
for a,b in((33,133),(263,362)):
    x=[(le[i,0]/1600-.5)*.8 for i in(a,b)];z=np.mean([.62-(le[i,1]/1600-.5)*.8 for i in(a,b)]);cx=np.mean(x);r=abs(x[0]-x[1])*.5
    d=np.hypot((v[:,0]-cx)/(r*1.25),(v[:,2]-z)/(r*.60));m[(v[:,1]<0)&(d<1)]=0
for _ in range(6):m=W@m
t=time.time()
from scipy.sparse.linalg import splu
# superficie liscia: minimizza |L s|^2*k + |s-v|^2 sui capelli, forte dentro e nulla fuori
I=sp.identity(n,format='csr');Lp=I-W;s=v.copy()
g=3e2*m**2
M=(I+Lp.T@sp.diags(g)@Lp).tocsc()
# risolto a gradiente coniugato, piu' leggero della fattorizzazione
from scipy.sparse.linalg import cg
P=sp.diags(1/M.diagonal())
for k in range(3):s[:,k],_=cg(M,v[:,k],x0=v[:,k],rtol=1e-7,maxiter=1500,M=P)
print('spostamento mm',np.round(np.percentile(np.linalg.norm(s-v,axis=1)[m>.5]*235/.655,[50,95,100]),2),round(time.time()-t,1),'s')
me.vertices.foreach_set('co',s.astype('f').ravel());me.update()
at=me.attributes.new('capelli','FLOAT','POINT');at.data.foreach_set('value',m.astype('f'))
bpy.ops.mesh.customdata_custom_splitnormals_clear();me.shade_smooth()
o.name='wren_scolpito'
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/scolpito.blend')
