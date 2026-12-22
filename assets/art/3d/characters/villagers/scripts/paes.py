import numpy as np,cv2,bpy,sys
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
W='/home/user/work/'; sys.path.insert(0,W+'s')
def carica(n,v=''):
    import os; f=f'{W}base/{n}_mesh{v}.npz'; return dict(np.load(f if os.path.exists(f) else f'{W}base/{n}_mesh.npz',allow_pickle=True))
def raster(UV,S,vals=None):
    """indice del triangolo per texel (-1 fuori)"""
    t=np.round((np.stack([UV[...,0]*S,(1-UV[...,1])*S],-1)-.5)*16).astype(np.int32); m=np.full((S,S),-1,np.int32)
    for i,q in enumerate(t): cv2.fillConvexPoly(m,q,i,shift=4)
    return m
def riempi(im,m,erodi=1):
    c=(m>=0).astype(np.uint8); c=cv2.erode(c,np.ones((3,3),np.uint8),iterations=erodi)>0
    i=distance_transform_edt(~c,return_distances=False,return_indices=True); return im[i[0],i[1]]
def posiz(UV,P,F,m):
    """posizione 3D di ogni texel (interpolata), array (S,S,3) float32 e indice"""
    S=m.shape[0]; jj,ii=np.nonzero(m>=0); t=m[jj,ii]; u=np.stack([(ii+.5)/S,1-(jj+.5)/S],1); a,b,c=UV[t,0],UV[t,1],UV[t,2]
    d1,d2,d=b-a,c-a,u-a; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; det=np.where(abs(det)<1e-14,1e-14,det)
    w1=(d[:,0]*d2[:,1]-d[:,1]*d2[:,0])/det; w2=(d1[:,0]*d[:,1]-d1[:,1]*d[:,0])/det; w1=w1.clip(-.2,1.2);w2=w2.clip(-.2,1.2)
    p=P[F[t]]; return jj,ii,t,(p[:,0]+(p[:,1]-p[:,0])*w1[:,None]+(p[:,2]-p[:,0])*w2[:,None]).astype('f')
def vicini(F,N):
    e=np.r_[F[:,:2],F[:,1:],F[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(N,N)).tocsr(); A.data[:]=1
    from scipy.sparse import diags
    return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def img(path,nc=False):
    im=bpy.data.images.load(path,check_existing=True); 
    if nc: im.colorspace_settings.name='Non-Color'
    return im
def mat(nome,bc=None,nr=None,rough=.8,col=None,doppio=False):
    m=bpy.data.materials.new(nome); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.3
    if bc: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(bc); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if col is not None: b.inputs['Base Color'].default_value=(*col,1)
    if nr: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(nr,True); q=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0],q.inputs[1]); nt.links.new(q.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=not doppio; return m
def mesh(nome,P,F,UV,mats,mi=None):
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in P],[],[tuple(int(i) for i in f) for f in F])
    lay=me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv',np.asarray(UV,'f').ravel())
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); return o
