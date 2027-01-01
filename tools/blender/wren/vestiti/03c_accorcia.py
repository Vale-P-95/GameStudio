"""Accorcia il farsetto gia' caduto e accordato, senza risimularlo: 03c_accorcia.py <altezza dell'orlo sul cartamodello> -> ve/farsetto_{forma,riposo,forme}.npz
La rete di quadrati scorre in su lungo la stoffa di prima: la forma a riposo e in ogni posa resta quella approvata, l'orlo resta una linea pulita e la trapunta non si schiaccia.
Parte sempre dalle copie ve/farsetto_lungo_*.npz, che crea la prima volta. Non va seguito da 03_accorda.py."""
import sys,os,shutil,numpy as np,scipy.sparse as sp
from scipy.spatial import cKDTree
HO,ALTO=float(sys.argv[1]),1.20
for a in('forma','riposo','forme'):
    if not os.path.exists(f've/farsetto_lungo_{a}.npz'):shutil.copy(f've/farsetto_{a}.npz',f've/farsetto_lungo_{a}.npz')
fo,ri,fm=[dict(np.load(f've/farsetto_lungo_{a}.npz')) for a in('forma','riposo','forme')]
Y,X,f,n0=fo['v'],ri['x'],ri['f'],int(ri['n0']);P=sp.csr_matrix((ri['P'],ri['Pi'],ri['Pp']),(len(X),n0));YF=P@Y;H0=Y[:,2].min();assert H0<HO<1.0
T=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]];cen=cKDTree(YF[T].mean(1))
def su_stoffa(p):
    """triangolo e pesi del punto del cartamodello piu' vicino a p"""
    k=24;_,i=cen.query(p,k=k);a,b,c=[YF[T[i,j]] for j in range(3)];q=p[:,None];n=np.cross(b-a,c-a);A=np.maximum((n*n).sum(2),1e-20);w2=(np.cross(b-a,q-a)*n).sum(2)/A;w1=(np.cross(q-a,c-a)*n).sum(2)/A;w=np.stack([1-w1-w2,w1,w2],2);w=np.clip(w,0,1);w/=w.sum(2)[:,:,None];d=np.linalg.norm(w[:,:,:1]*a+w[:,:,1:2]*b+w[:,:,2:]*c-q,axis=2);j=d.argmin(1);r=np.arange(len(p));return T[i[r,j]],w[r,j]
# sotto ALTO l'altezza h diventa nuova(h): l'orlo sale, in alto non cambia nulla e il passo dei quadrati varia piano
t=np.clip((ALTO-YF[:,2])/(ALTO-H0),0,1);z1=YF[:,2]+(HO-H0)*t**1.5;m=np.where(t>0)[0];p=np.c_[YF[m,:2],z1[m]];q=p.copy()
for _ in range(12):
    i,w=su_stoffa(q);y=np.einsum('ij,ijk->ik',w,YF[i]);q=np.c_[y[:,:2],q[:,2]+(z1[m]-y[:,2])]
print('scarto in altezza mm, massimo',(np.abs(y[:,2]-z1[m]).max()*1e3).round(2))
S=sp.identity(len(X),format='lil');S[m]=0;S=S.tocsr();S=S+sp.csr_matrix((w.ravel(),(np.repeat(m,3),i.ravel())),S.shape)
WF=P@ri['W0'];KF=P@ri['K0'].reshape(n0,-1);fo['v']=(S@YF)[:n0]
ri['x']=S@X;ri['W0']=(S@WF)[:n0].astype(ri['W0'].dtype);ri['K0']=(S@KF)[:n0].reshape(ri['K0'].shape).astype(ri['K0'].dtype)
fm={k:(S@d).astype(d.dtype) for k,d in fm.items()}
np.savez('ve/farsetto_forma.npz',**fo);np.savez('ve/farsetto_riposo.npz',**ri);np.savez('ve/farsetto_forme.npz',**fm)
o=np.abs((P@fo['v'])[:,2]-HO)<.003;a=lambda x:.5*np.linalg.norm(np.cross(x[f[:,2]]-x[f[:,0]],x[f[:,3]]-x[f[:,1]]),axis=1);r=a(ri['x'])/a(X)
print('orlo a riposo m',ri['x'][o,2].min().round(3),ri['x'][o,2].max().round(3),'| distanza dalla stoffa di prima, mm',(cKDTree(X).query(ri['x'])[0].max()*1e3).round(1),'| area dei quadrati, rapporto minimo e massimo',r.min().round(2),r.max().round(2))
