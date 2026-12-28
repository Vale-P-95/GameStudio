"""Schiarisce la palpebra superiore, che Tripo ha dipinto quasi nera, verso il tono della pelle accanto."""
import bpy,pickle,numpy as np
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFilter
U=359.;bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');me=bpy.data.objects['wren_testa'].data
V=np.array([v.co[:] for v in me.vertices]);OR=pickle.load(open('/tmp/wren-testa/orli.pkl','rb'));w=np.zeros(len(V))
for k in OR:
    P=np.array(OR[k][0]);d,j=cKDTree(P).query(V);su=(V[:,2]-P[j,2])*U;d=d*U
    m=np.clip((9.5-d)/4,0,1)*np.clip((su+.3)/.5,0,1)*(V[:,1]<P[:,1].max()+.01);w=np.maximum(w,m)
print('peso max',w.max(),(w>.5).sum(),'d min',d.min(),'V',V.min(0),V.max(0),'P',P.min(0),P.max(0));Q=2048;M=Image.new('L',(Q,Q));dr=ImageDraw.Draw(M);uv=me.uv_layers[0].data
for p in me.polygons:
    a=w[list(p.vertices)].mean()
    if a>.01:dr.polygon([(uv[l].uv[0]*Q,(1-uv[l].uv[1])*Q) for l in p.loop_indices],fill=int(a*255))
m=np.asarray(M.filter(ImageFilter.GaussianBlur(4)).resize((4096,4096),Image.BILINEAR)).astype('f4')/255
C=Image.open('/tmp/wren-testa/T_colore.png').convert('RGB');y,x=np.where(m>.004);y0,y1,x0,x1=max(y.min()-150,0),y.max()+150,max(x.min()-150,0),x.max()+150
c=np.asarray(C).astype('f4').copy();s=c[y0:y1,x0:x1];ms=m[y0:y1,x0:x1,None]
lo=np.asarray(Image.fromarray(s.astype('u1')).filter(ImageFilter.GaussianBlur(14))).astype('f4')
T=np.array([158,108,80],'f4');print('palpebra ora',lo[ms[...,0]>.8].mean(0).round())
r=np.clip((T*.35+lo*.65+ (T-lo)*.32)/np.maximum(lo,8),1,2.6);s*=1+(r-1)*ms;c[y0:y1,x0:x1]=np.clip(s,0,255);b=np.asarray(Image.fromarray(c.astype('u1')).filter(ImageFilter.GaussianBlur(16))).astype('f4');h=c-b;R=np.asarray(Image.open('/tmp/wren-testa/T_rugosita.png').convert('L')).astype('f4')/255;pel=np.asarray(Image.fromarray(((R<.68)*255).astype('u1')).filter(ImageFilter.GaussianBlur(12))).astype('f4')[...,None]/255
sc=np.clip(-h.mean(2,keepdims=True)-4,0,30)/30;c=np.clip(c+pel*(h*.25+h*sc*1.6*np.array([.8,1.,1.05])),0,255);Image.fromarray(c.astype('u1')).save('/tmp/wren-testa/T_colore_p.png',compress_level=1)
print('dopo',c[y0:y1,x0:x1][ms[...,0]>.8].mean(0).round())
