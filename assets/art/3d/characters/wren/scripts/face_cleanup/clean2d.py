import numpy as np, json
from PIL import Image, ImageFilter
im=np.asarray(Image.open('/tmp/w3d/face16.png').convert('RGB')).astype(np.float32)/255
H,W,_=im.shape
import os
M=json.load(open('/tmp/w3d/map.json')); cx,cz,S=M['cx'],M['cz'],M['S']
def z2y(z): return (cz-z)/S*H+H/2
def x2x(x): return (x-cx)/S*W+W/2
lum=im.mean(-1); r,g,b=im[...,0],im[...,1],im[...,2]
skin=(lum>0.42)&(lum<0.88)&(r>g)&(g>=b-0.03)&((r-b)>0.10)
bad=~skin
badimg=Image.fromarray((bad*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
skin=~(np.asarray(badimg)>0)
Y,X=np.mgrid[0:H,0:W]
reg=(Y>z2y(cz+0.044))&(Y<z2y(cz-0.099))&(X>x2x(cx-0.085))&(X<x2x(cx+0.085))
if os.environ.get('NOSE_KEEP'):
    reg&=~((np.abs(X-x2x(cx))<0.026/S*W)&(Y>z2y(cz-0.035)))
m=(skin&reg).astype(np.float32)
def gf(a,s):
    r=int(3*s); x=np.arange(-r,r+1); k=np.exp(-x*x/(2*s*s)); k/=k.sum()
    p=np.pad(a,((r,r),(0,0))); a=np.tensordot(np.lib.stride_tricks.sliding_window_view(p,2*r+1,axis=0),k,axes=([2],[0]))
    p=np.pad(a,((0,0),(r,r))); return np.tensordot(np.lib.stride_tricks.sliding_window_view(p,2*r+1,axis=1),k,axes=([2],[0]))
sig=float(os.environ.get('SIG','14'))
den=gf(m,sig)
bl=np.stack([gf(im[...,c]*m,sig) for c in range(3)],-1)/np.maximum(den,1e-4)[...,None]
# feather mask
ramp=np.clip(np.minimum.reduce([Y-z2y(cz+0.044),z2y(cz-0.099)-Y,X-x2x(cx-0.085),x2x(cx+0.085)-X])/60.0,0,1)
fm=gf(m,4)*m*ramp
corr=(bl-im)*fm[...,None]
np.save('/tmp/w3d/corr2d.npy',corr.astype(np.float32))
out=np.clip(im+corr,0,1)
Image.fromarray((out*255+0.5).astype(np.uint8)).save('/tmp/w3d/face16_clean.png')
Image.fromarray((m*255).astype(np.uint8)).save('/tmp/w3d/face16_mask.png')
print('mask px',m.sum())
