"""Pesi (calore) sulla copia leggera nella posa del modello, passaggio sulla mesh piena, poi posa di riposo H."""
import bpy,json,sys,numpy as np
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
nm=sys.argv[-1]; J=json.load(open(nm+'_giunti.json')); H=json.load(open('H.json'))
bpy.ops.wm.open_mainfile(filepath=nm+'_dita.blend'); o=bpy.data.objects['Corpo']; sc=bpy.context.scene
A=bpy.data.armatures.new('RM'); a=bpy.data.objects.new('RM',A); sc.collection.objects.link(a); bpy.context.view_layer.objects.active=a; bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
kids={k:[c for c in H if H[c][2]==k] for k in H}
def tail(P,k):
    c=[x for x in kids[k] if x not in ('root',)]
    pref={'DEF-hips':'DEF-spine.001','DEF-spine.003':'DEF-neck'}.get(k)
    if k.startswith('DEF-hand'): return (np.array(P['DEF-f_middle.01.'+k[-1]])+np.array(P['DEF-f_ring.01.'+k[-1]]))/2
    if pref: return np.array(P[pref])
    if len(c)==1: return np.array(P[c[0]])
    h=np.array(P[k])
    if k=='DEF-head': return h+[0,0,.2]
    if k.startswith('DEF-toe'): return h+[0,-.06,0]
    par=H[k][2]; d=h-np.array(P[par]); return h+d/np.linalg.norm(d)*.022
JH={k:v[0] for k,v in H.items()}; EB={}
for k in H:
    if k=='root': continue
    b=A.edit_bones.new(k); b.head=J[k]; b.tail=tail(J,k); EB[k]=b
for k in EB:
    if H[k][2] in EB: EB[k].parent=EB[H[k][2]]
bpy.ops.object.mode_set(mode='OBJECT')
l=o.copy(); l.data=o.data.copy(); sc.collection.objects.link(l); bpy.context.view_layer.objects.active=l; bpy.ops.object.select_all(action='DESELECT'); l.select_set(True)
x=l.modifiers.new('d','DECIMATE'); x.ratio=.10; bpy.ops.object.modifier_apply(modifier='d'); a.select_set(True); bpy.context.view_layer.objects.active=a
bpy.ops.object.parent_set(type='ARMATURE_AUTO'); names=[g.name for g in l.vertex_groups]; n=len(l.data.vertices); Wl=np.zeros((n,len(names)))
for v in l.data.vertices:
    for g in v.groups: Wl[v.index,g.group]=g.weight
print('leggera',n,'senza peso',(Wl.sum(1)<1e-6).sum())
# passaggio sulla mesh piena
kd=KDTree(n)
for v in l.data.vertices: kd.insert(v.co,v.index)
kd.balance(); me=o.data; N=len(me.vertices); V=np.empty(N*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); Wf=np.zeros((N,len(names)))
for i,c in enumerate(V):
    for co,j,dd in kd.find_n(c,4): Wf[i]+=Wl[j]/(dd+1e-4)
ix={k:i for i,k in enumerate(names)}; Wf/=np.maximum(Wf.sum(1,keepdims=True),1e-9)
# testa e collo: rigida sopra il mento
F=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',F); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
# dita: ogni dito risponde solo alle sue ossa
fam=['index','middle','ring','pinky','thumb']
for s in 'LR':
    fi=[[ix[f'DEF-f_{f}.0{j}.{s}' if f!='thumb' else f'DEF-thumb.0{j}.{s}'] for j in (1,2,3)] for f in fam]; tot=np.stack([Wf[:,q].sum(1) for q in fi],1); h=ix['DEF-hand.'+s]
    best=tot.argmax(1); m=tot.max(1)>.35
    for k,q in enumerate(fi): z=m&(best!=k); Wf[np.ix_(z,q)]=0
Wf/=np.maximum(Wf.sum(1,keepdims=True),1e-9)
import collections
from itertools import chain
def smooth(W,mask,it):
    deg=np.bincount(E.ravel(),minlength=N)[:,None]
    for _ in range(it):
        S=np.zeros_like(W); np.add.at(S,E[:,0],W[E[:,1]]); np.add.at(S,E[:,1],W[E[:,0]]); W=np.where(mask[:,None],.5*W+.5*S/deg,W)
    return W
hand=np.zeros(N,bool)
for s in 'LR': hand|=Wf[:,[i for k,i in ix.items() if k.endswith('.'+s) and ('f_' in k or 'thumb' in k or 'hand' in k)]].sum(1)>.5
Wf=smooth(Wf,~hand,6)
idx=np.argsort(-Wf,1)[:,:4]; M4=np.zeros_like(Wf); np.put_along_axis(M4,idx,np.take_along_axis(Wf,idx,1),1); Wf=M4/M4.sum(1,keepdims=True)
# trasformazione per osso: posa del modello -> riposo H
def frame(P,k):
    h=np.array(P[k]); t=tail(P,k); d=t-h; L=np.linalg.norm(d); d/=L
    s=k[-1]; r=None
    if 'hand' in k or 'f_' in k or 'thumb' in k: r=np.array(P['DEF-f_pinky.01.'+s])-np.array(P['DEF-f_index.01.'+s])
    return h,d,L,r
T={}
for k in names:
    hm,dm,Lm,rm=frame(J,k); hh,dh,Lh,rh=frame(JH,k)
    if k in('DEF-head','DEF-neck','DEF-hips') or 'spine' in k or 'toe' in k or 'shoulder' in k: R=np.eye(3); sc_=1
    elif rm is not None:
        def fr(d,r): y=r-d*(r@d); y/=np.linalg.norm(y); return np.stack([d,y,np.cross(d,y)],1)
        R=fr(dh,rh)@fr(dm,rm).T; sc_=Lh/Lm
    else: R=np.array(Vector(dm).rotation_difference(Vector(dh)).to_matrix()); sc_=Lh/Lm
    if 'foot' in k: R=np.eye(3); sc_=1
    Sx=np.eye(3)+(sc_-1)*np.outer(dm,dm); T[k]=(R@Sx,hh,hm); print('%-18s scala %.2f ruota %.0f'%(k,sc_,np.degrees(np.arccos(min(1,(np.trace(R)-1)/2))))) if k.endswith('.L') or '.' not in k else None
Q=np.zeros_like(V)
for k in names: B,hh,hm=T[k]; Q+=Wf[:,[ix[k]]]*((V-hm)@B.T+hh)
np.savez_compressed(nm+'_pesi.npz',W=Wf.astype('f4'),names=np.array(names),V=V,Q=Q)
me.vertices.foreach_set('co',Q.ravel()); me.update()
for k in names: o.vertex_groups.new(name=k)
for j,k in enumerate(names):
    w=Wf[:,j]
    for i in np.where(w>.002)[0]: o.vertex_groups[k].add([int(i)],float(w[i]),'REPLACE')
bpy.data.objects.remove(l); bpy.data.objects.remove(a); bpy.ops.wm.save_as_mainfile(filepath=nm+'_H.blend',compress=True)
