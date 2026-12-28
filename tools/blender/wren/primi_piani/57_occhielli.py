"""Occhielli del bracciale: da bianchi a ferro vecchio. uso: blend W_colore.png uscita.png"""
import bpy,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); im=Image.open(sys.argv[2]).convert('RGB'); L=im.width; me=bpy.data.objects['w_bracciale'].data
m=Image.new('L',(L,L),0); d=ImageDraw.Draw(m); u=me.uv_layers['UV'].data
for p in me.polygons: d.polygon([(u[l].uv[0]*L,(1-u[l].uv[1])*L) for l in p.loop_indices],fill=255)
a=np.asarray(im).astype(np.float32); z=np.asarray(m)>0; mx,mn=a.max(2),a.min(2)
k=(np.clip((mx-120)/35,0,1)*np.clip((.30-(mx-mn)/np.maximum(mx,1))/.10,0,1)*z).astype(np.float32); k=np.asarray(Image.fromarray((k*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8)))[...,None]/255.
v=a.mean(2,keepdims=True)/255; ferro=np.array([92,82,70.])*(v*.9+.25)
Image.fromarray((a*(1-k)+ferro*k).clip(0,255).astype(np.uint8)).save(sys.argv[3],compress_level=3); print('OK occhielli',int((k>.5).sum()))
