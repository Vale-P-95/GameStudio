"""Palpebre a riposo appena abbassate e via la ciocca piatta sull'orecchio. uso: entra.blend esce.blend [quanto=0.15]
Si sposta solo la forma di base: 'eyeBlink' resta una posizione assoluta, quindi a occhio chiuso il volto e' quello approvato."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); from orlo import co,mondo
Q=float(sys.argv[3]) if len(sys.argv)>3 else .15
o=bpy.data.objects['wren_testa']; k=o.data.shape_keys.key_blocks; n=len(o.data.vertices); B=co(k[0].data,n); N=B.copy()
assert np.allclose(np.array(o.matrix_world),np.eye(4),atol=1e-4)
for lato,occ in (('Right','dx'),('Left','sx')):
    e=mondo(bpy.data.objects['wren_occhio_'+occ]); C=(e.min(0)+e.max(0))/2
    d=(co(k['eyeBlink'+lato].data,n)-B); m=np.linalg.norm(d,axis=1)>2e-5; p=B+d*Q
    r0=np.linalg.norm(B-C,axis=1); r1=np.linalg.norm(p-C,axis=1); f=np.clip((.018-r0)/.004,0,1)   # vicino al bulbo la palpebra scivola sulla sfera, non lo taglia
    p=C+(p-C)*(1+f*np.maximum(r0/np.maximum(r1,1e-6)-1,0))[:,None]; N[m]+=(p-B)[m]; print(lato,'discesa massima mm',round(float(np.linalg.norm((p-B)[m],axis=1).max()*1000),2))
S=N-B
for x in k:
    a=co(x.data,n)
    if not x.name.startswith('eyeBlink'): a=a+S
    else:      # l'altro occhio segue la nuova base
        dx=x.name.endswith('Right'); altro=(B[:,0]>0) if dx else (B[:,0]<0); a[altro]+=S[altro]
    x.data.foreach_set('co',a.astype('f').ravel())
o.data.vertices.foreach_set('co',N.astype('f').ravel())
# ciocca ad anello sopra l'orecchio
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
c=bpy.data.objects['wren_capelli']; me=c.data; V=mondo(c); E=np.zeros(len(me.edges)*2,'i'); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
_,L=connected_components(sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(V),)*2)); cen=[]
for lato in (-1,1):
    P=np.array([lato*.079,.012,1.697]); vic=np.linalg.norm(V-P,axis=1)<.012; ids,q=np.unique(L[vic],return_counts=True)
    for i,z in zip(ids,q):
        w=V[L==i]; cen.append((lato,int(i),int(z),len(w),np.round(w.min(0),3).tolist(),np.round(w.max(0),3).tolist(),round(z/len(w),2)))
via=np.zeros(len(V),bool)
for x in cen:
    # ciocche corte e larghe posate sul bordo dell'orecchio
    if x[-1]>.35 and 12<x[3]<30 and max(np.array(x[5])-np.array(x[4]))<.036 and max(abs(x[4][0]),abs(x[5][0]))>.0815: via|=L==x[1]
for a,b in (((-.100,-.002,1.689),(-.076,.033,1.708)),((-.096,-.001,1.686),(-.076,.029,1.726))):   # le due strisce grandi che facevano l'anello
    for i in np.unique(L[np.linalg.norm(V-np.array([-.08,.012,1.70]),axis=1)<.03]):
        w=V[L==i]
        if np.abs(w.min(0)-a).max()<.0012 and np.abs(w.max(0)-b).max()<.0012: via|=L==i
print('vertici tolti',via.sum())
if os.path.exists(os.path.join(os.path.dirname(sys.argv[1]),'wren_capelli.npy')): np.save(os.path.join(os.path.dirname(sys.argv[1]),'wren_capelli_t.npy'),np.load(os.path.join(os.path.dirname(sys.argv[1]),'wren_capelli.npy'))[~via])
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(via)[0]],context='VERTS'); bm.to_mesh(me); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=False)
