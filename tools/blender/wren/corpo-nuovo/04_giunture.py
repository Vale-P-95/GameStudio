"""Centri e assi delle articolazioni dentro la carne nuova. La cerniera di gomito e ginocchio segue la maglia (piega e punta del gomito)."""
import bpy,sys,numpy as np,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from maglia import *;import mh
p=np.load('posa.npz');z=np.load('vol.npz');Y=z['v'];F=z['f'];X=suddividi(p['f'],len(p['W']))[0]@p['X0'];m=mh.carica(.55);N=m['nomi'];k=1.775/np.ptp(m['X'][:,2]);z0=m['X'][:,2].min();H0=(m['H']-[0,0,z0])*k;H=p['H'];T=p['T']
g=lambda H,b:H[N.index(b+'.L')]
def esce(V,o,d):  # dove la semiretta esce dalla pelle
    from mathutils.bvhtree import BVHTree;from mathutils import Vector
    B=esce.__dict__.setdefault(id(V),BVHTree.FromPolygons(V.tolist(),F.tolist()));q=B.ray_cast(Vector(o),Vector(d));return np.array(q[0]),q[2]
u_=lambda a:a/np.linalg.norm(a)
J={}
for nome,a,b,c,segno in(('gomito','upperarm01','lowerarm01','wrist',1),('ginocchio','upperleg01','lowerleg01','foot',-1)):
    A,B,C=g(H0,a),g(H0,b),g(H0,c);av=u_(u_(A-B)+u_(C-B))*segno if nome=='gomito' else np.array([0,-1.,0]);A1,B1,C1=g(H,a),g(H,b),g(H,c)
    # avanti nel corpo a riposo -> stessi triangoli nel corpo nuovo
    pf,ff=esce(X,B,av);pd,fd=esce(X,B,-av)
    f1,d1=Y[F[ff]].mean(0),Y[F[fd]].mean(0);ass=u_(C1-A1);dd=f1-d1;dd-=ass*(dd@ass);dd=u_(dd)
    # centro: meta' della sezione nelle due direzioni
    o=B1
    for _ in range(4):
        lat=u_(np.cross(ass,dd));a1,a2=esce(Y,o,dd)[0],esce(Y,o,-dd)[0];b1,b2=esce(Y,o,lat)[0],esce(Y,o,-lat)[0];q={'gomito':.50,'ginocchio':.58}[nome];o=o+dd*((a1*(1-q)+a2*q-o)@dd)+lat*(((b1+b2)/2-o)@lat)
    J[nome]=o;J[nome+'_avanti']=dd;J[nome+'_asse']=lat;print(nome,'MH',B1.round(3),'nuovo',o.round(3),'avanti',dd.round(2),'spessore mm',np.linalg.norm(a1-a2)*1000,'largo',np.linalg.norm(b1-b2)*1000)
for n,o in(('spalla',g(H,'upperarm01')),('anca',np.array([.092,g(H,'upperleg01')[1],.93])),('polso',g(H,'wrist')),('caviglia',g(H,'foot'))):
    r={k:round(np.linalg.norm(esce(Y,o,np.array(d,float))[0]-o)*1000) for k,d in(('fuori',(1,0,0)),('avanti',(0,-1,0)),('dietro',(0,1,0)),('su',(0,0,1)))};print(n,o.round(3),r);J[n]=o
def cen(z,c=None):
    s=(np.abs(Y[:,2]-z)<.008)&(np.abs(Y[:,0])<(.2 if c is None else c));return Y[s,1].min(),Y[s,1].max()
for z_ in(.93,1.0,1.1,1.2,1.3,1.4,1.48,1.53):print(z_,np.round(cen(z_,.03),3))
np.savez('giunture0.npz',**J);print({b:H[N.index(b)].round(3).tolist() for b in N if b.startswith(('spine','neck','head','clav','root','shoulder01.L','toe1-1.L','pelvis.L'))})
