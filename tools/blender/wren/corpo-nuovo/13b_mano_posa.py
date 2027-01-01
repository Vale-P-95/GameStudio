"""Dove va la mano approvata sul polso nuovo: dita sulle dita, poi centro delle sezioni del polso. Legge def.blend e corpo.npz, scrive mano_T.npz."""
import bpy,os,sys,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ossa import *
bpy.ops.wm.open_mainfile(filepath='def.blend')
a=next(o for o in bpy.data.objects if o.type=='ARMATURE');M=np.array(a.matrix_world);b=a.data.bones
fi=['thumb','f_index','f_middle','f_ring','f_pinky'];p=lambda n,t=0:(M@np.r_[np.array(b[n].tail_local if t else b[n].head_local),1])[:3]
X=[p(f'DEF-{q}.0{i}.L',1) for q in fi for i in (1,2,3)];Y=[MAN[q][i] for q in fi for i in(1,2,3)]
X=np.array(X);Y=np.array(Y);w=np.array([.3,.3,.3]+[1,1,1]*4)
def kab(X,Y,w):
    cx,cy=(X*w[:,None]).sum(0)/w.sum(),(Y*w[:,None]).sum(0)/w.sum();U,s,Vt=np.linalg.svd((X-cx).T@((Y-cy)*w[:,None]));D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]);R=Vt.T@D@U.T;return R,cy-R@cx,s
R,t,_=kab(X,Y,w);print('residui mm',np.linalg.norm(X@R.T+t-Y,axis=1)*1000)
h=bpy.data.objects['wren_mano_sx'];v=np.array([x.co for x in h.data.vertices]);Mh=np.array(h.matrix_world);v=v@Mh[:3,:3].T+Mh[:3,3];v=v@R.T+t
fn=u(G['polso']-G['gomito'])
V=np.load('corpo.npz')['V'];pal=u(PAL-fn*(PAL@fn));la=np.cross(fn,pal)
def cen(Q,s):
    q=Q-G['polso'];k=(np.abs(q@fn-s)<.003)&(np.linalg.norm(q-(q@fn)[:,None]*fn,axis=1)<.065);q=q[k];return G['polso']+fn*s+la*(q@la).max()/2+la*(q@la).min()/2+pal*(q@pal).max()/2+pal*(q@pal).min()/2,np.ptp(q@la)*1000,np.ptp(q@pal)*1000
VL=V[V[:,0]>.28]
X0,Y0,w0=X,Y,w
for g in range(6):
    sp=(-.10,-.07,-.04,-.01);aa=[cen(v,s)[0] for s in sp];bb=[cen(VL,s)[0] for s in sp]
    Xn=np.r_[X0@R.T+t,aa];R2,t2,_=kab(Xn,np.r_[Y0,bb],np.r_[w0*.5,[3]*4]);R=R2@R;t=R2@t+t2;v=v@R2.T+t2
print('scarti centri mm',[np.round(np.linalg.norm(cen(v,s)[0]-cen(VL,s)[0])*1000,1) for s in sp]);print('res dita',np.round(np.linalg.norm(X0@R.T+t-Y0,axis=1)*1000))
np.savez('mano_T.npz',R=R,t=t)
