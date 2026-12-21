import sys, numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
import os,json
d=np.load(os.environ['NPZ']); co,nrm,tv,tuv=d['co'],d['nrm'],d['tv'],d['tuv']; alltv=d['alltv']
corr=np.load('/tmp/w3d/corr2d.npy'); SH,SW,_=corr.shape
M=json.load(open('/tmp/w3d/map.json')); cx,cz,S=M['cx'],M['cz'],M['S']
sx=lambda x:(x-cx)/S*SW+SW/2; sy=lambda z:(cz-z)/S*SH+SH/2
tex=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255; H,W,_=tex.shape
cen=co[tv].mean(1)
cand=np.nonzero((cen[:,2]>cz-0.18)&(cen[:,2]<cz+0.14)&(np.abs(cen[:,0]-cx)<0.14))[0]
acen=co[alltv].mean(1); acand=np.nonzero((acen[:,2]>cz-0.18)&(acen[:,2]<cz+0.14)&(np.abs(acen[:,0]-cx)<0.14))[0]
# z-buffer in screen (depth = world y, smaller is nearer)
zb=np.full((SH,SW),np.inf,np.float32)
def bary(P,X,Y):
    (ax,ay),(bx,by),(cx_,cy)=P; dd=(by-cy)*(ax-cx_)+(cx_-bx)*(ay-cy)
    if abs(dd)<1e-12: return None
    l1=((by-cy)*(X-cx_)+(cx_-bx)*(Y-cy))/dd; l2=((cy-ay)*(X-cx_)+(ax-cx_)*(Y-cy))/dd
    return l1,l2,1-l1-l2
for t in acand:
    v=co[alltv[t]]; P=np.stack([sx(v[:,0]),sy(v[:,2])],1)
    x0,y0=np.maximum(np.floor(P.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int),[SW-1,SH-1])
    if x1<x0 or y1<y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5); B=bary(P,X,Y)
    if B is None: continue
    l1,l2,l3=B; ins=(l1>=0)&(l2>=0)&(l3>=0)
    dep=l1*v[0,1]+l2*v[1,1]+l3*v[2,1]
    blk=zb[y0:y1+1,x0:x1+1]; upd=ins&(dep<blk); blk[upd]=dep[upd]
acc=np.zeros_like(tex); wac=np.zeros(tex.shape[:2],np.float32); cov=np.zeros(tex.shape[:2],np.int32); inside=np.zeros(tex.shape[:2],bool); n=0
for t in cand:
    v=co[tv[t]]; nn=nrm[tv[t]]
    face=-(nn[:,1])
    if face.max()<0.08: continue
    uv=np.stack([tuv[t,:,0]*W,(1-tuv[t,:,1])*H],1)
    x0,y0=np.maximum(np.floor(uv.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(uv.max(0)).astype(int)+1,[W-1,H-1])
    X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5); B=bary(uv,X,Y)
    if B is None: continue
    l1,l2,l3=B; ins=(l1>=-0.04)&(l2>=-0.04)&(l3>=-0.04)
    inn=(l1>=0.0)&(l2>=0.0)&(l3>=0.0)
    if not ins.any(): continue
    px=l1*v[0,0]+l2*v[1,0]+l3*v[2,0]; pz=l1*v[0,2]+l2*v[1,2]+l3*v[2,2]; py=l1*v[0,1]+l2*v[1,1]+l3*v[2,1]
    fw=np.clip(((l1*face[0]+l2*face[1]+l3*face[2])-0.08)/0.2,0,1)
    ix=np.clip(sx(px).astype(int),0,SW-1); iy=np.clip(sy(pz).astype(int),0,SH-1)
    vis=py<=zb[iy,ix]+0.002
    w=(fw*vis)*ins
    acc[y0:y1+1,x0:x1+1]+=corr[iy,ix]*w[...,None]; wac[y0:y1+1,x0:x1+1]+=w; cov[y0:y1+1,x0:x1+1]+=ins; inside[y0:y1+1,x0:x1+1]|=inn; n+=1
print('tris',n,'texels covered >1:',(cov>1).sum(),'of',(cov>0).sum())
cf=acc/np.maximum(wac,1e-6)[...,None]; ok=wac>0.05; cf[~ok]=0
for _ in range(4):
    sh=[(0,1),(0,-1),(1,0),(-1,0)]
    s_=np.zeros_like(cf); c_=np.zeros(ok.shape,np.float32)
    for dy,dx in sh:
        s_+=np.roll(np.roll(cf*ok[...,None],dy,0),dx,1); c_+=np.roll(np.roll(ok,dy,0),dx,1)
    grow=(~ok)&(c_>0); cf[grow]=s_[grow]/c_[grow][...,None]; ok=ok|grow
out=np.clip(tex+cf,0,1)
# repad: texels near face triangles but outside them take the colour of inside neighbours
ok=inside.copy(); region=np.zeros_like(ok)
for _ in range(4):
    s_=np.zeros_like(out); c_=np.zeros(ok.shape,np.float32)
    for dy,dx in [(0,1),(0,-1),(1,0),(-1,0)]:
        s_+=np.roll(np.roll(out*ok[...,None],dy,0),dx,1); c_+=np.roll(np.roll(ok,dy,0),dx,1)
    grow=(~ok)&(c_>0)&(cov>0)
    out[grow]=s_[grow]/c_[grow][...,None]; ok=ok|grow
Image.fromarray((out*255+0.5).astype(np.uint8)).save(dst)
