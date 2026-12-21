import sys, os, json, numpy as np
from PIL import Image
from collections import defaultdict
src,dst,npz=sys.argv[1],sys.argv[2],sys.argv[3]; dbg=len(sys.argv)>4
d=np.load(npz); co,tv,tuv=d['co'],d['tv'],d['tuv']
im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255; H,W,_=im.shape
cz=1.5807; T=len(tv); cen=co[tv].mean(1)
head=cen[:,2]>cz-0.13
q=np.round(co/1e-5).astype(np.int64); _,pk=np.unique(q,axis=0,return_inverse=True); pk=pk.ravel()
par=np.arange(T)
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
E=defaultdict(list)
for t in np.nonzero(head)[0]:
    for k in range(3):
        a,b=pk[tv[t,k]],pk[tv[t,(k+1)%3]]; ua,ub=tuv[t,k],tuv[t,(k+1)%3]
        if a>b: a,b,ua,ub=b,a,ub,ua
        E[(a,b)].append((t,ua,ub))
for lst in E.values():
    if len(lst)==2:
        (t1,a1,b1),(t2,a2,b2)=lst
        if np.allclose(a1,a2,atol=1e-5) and np.allclose(b1,b2,atol=1e-5):
            r1,r2=f(t1),f(t2)
            if r1!=r2: par[r1]=r2
lum=im.mean(-1); r,g,b=im[...,0],im[...,1],im[...,2]
hair=(lum<0.36)&(r>=b)
isl_t=defaultdict(list)
for t in np.nonzero(head)[0]: isl_t[f(t)].append(t)
eyeisl={k for k,ts in isl_t.items() if (lambda c:(1.512<c[2]<1.558) and abs(c[0])<0.07)(cen[ts].mean(0))}
lab=np.full((H,W),-1,np.int64)
for t in np.nonzero(head)[0]:
    uv=np.stack([tuv[t,:,0]*W,(1-tuv[t,:,1])*H],1)
    x0,y0=np.maximum(np.floor(uv.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(uv.max(0)).astype(int)+1,[W-1,H-1])
    X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
    (ax,ay),(bx,by),(cx,cy)=uv; dd=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    if abs(dd)<1e-12: continue
    l1=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/dd; l2=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/dd; l3=1-l1-l2
    ins=(l1>=-0.06)&(l2>=-0.06)&(l3>=-0.06)
    lab[y0:y1+1,x0:x1+1][ins]=f(t)
out=im.copy(); tot=0; nisl=0
for k in np.unique(lab[lab>=0]):
    m=lab==k
    hf=hair[m].mean()
    if hf<0.6 or k in eyeisl: continue
    nisl+=1
    hc=np.median(im[m&hair],axis=0)
    light=m&~hair&(lum>np.median(lum[m&hair])+0.10)
    # keep some variation: use hair colour scaled by the island's local hair luminance
    out[light]=hc; tot+=light.sum()
    if dbg: out[light]=[0,1,0]
print('hair islands',nisl,'recoloured texels',tot)
Image.fromarray((out*255+0.5).astype(np.uint8)).save(dst)
