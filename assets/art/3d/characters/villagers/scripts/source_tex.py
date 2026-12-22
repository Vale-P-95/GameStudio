"""Toglie le righe scure sui bordi delle isole UV della base: i texel di bordo prendono il colore dall'interno della STESSA isola."""
import sys,numpy as np,cv2,trimesh
from PIL import Image
from scipy.ndimage import distance_transform_edt,minimum_filter,maximum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
n=sys.argv[1]; W='/home/user/work/'
g=list(trimesh.load(f'{W}raw/{n}_base.glb',process=False).geometry.values())[0]
uv=g.visual.uv; S=4096; F=g.faces
# isole: vertici saldati per posizione+uv
key=np.round(np.c_[g.vertices*1e6,uv*1e6]).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); G=inv[F]
e=np.r_[G[:,:2],G[:,1:]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(inv.max()+1,)*2),directed=False); fi=l[G[:,0]]
p=np.stack([uv[:,0]*S,(1-uv[:,1])*S],1); t=np.round((p[F]-.5)*16).astype(np.int32)
m=np.full((S,S),-1,np.int32)
for q,i in zip(t,fi.tolist()): cv2.fillConvexPoly(m,q,i,shift=4)
R=int(sys.argv[2]) if len(sys.argv)>2 else 2
core=(minimum_filter(m,2*R+1)==m)&(maximum_filter(m,2*R+1)==m)&(m>=0)
d,i=distance_transform_edt(~core,return_indices=True); stessa=(m[i[0],i[1]]==m)&(m>=0)&(d<R*2.5)
jj,ii=np.indices((S,S)); a=np.where(stessa,i[0],jj); b=np.where(stessa,i[1],ii)
g2=distance_transform_edt(m<0,return_distances=False,return_indices=True); a,b=a[g2[0],g2[1]],b[g2[0],g2[1]]
for x,y in(('baseColorTexture','BC'),('normalTexture','N')):
    im=np.asarray(Image.open(f'{W}raw/{n}_{x}.png')); Image.fromarray(im[a,b]).save(f'{W}raw/{n}_{y}.png',compress_level=1)
print(n,k,'isole')
