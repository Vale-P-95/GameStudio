"""Fascia mobile della palpebra superiore: pelle continua, piu' scura verso le ciglia; toglie i segni dipinti da Tripo."""
import bpy,pickle,numpy as np
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFilter
U=359.;bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv2.blend');me=bpy.data.objects['wren_testa'].data
V=np.array([v.co[:] for v in me.vertices]);OR=pickle.load(open('/tmp/wren-testa/orli2.pkl','rb'));D=np.full(len(V),99.)
for k in OR:
    P=np.array(OR[k][0]);p=np.concatenate([np.c_[[np.interp(np.linspace(0,len(P)-1,200),range(len(P)),P[:,i]) for i in range(3)]].T]);d,j=cKDTree(p).query(V);su=(V[:,2]-p[j,2])*U
    ok=(su>-.4)&(V[:,1]<P[:,1].max()+.01);D=np.where(ok,np.minimum(D,d*U),D)
Q=4096;M=np.full((Q,Q),99.,'f4');uv=me.uv_layers[0].data
for p in me.polygons:
    vs=list(p.vertices);a=D[vs]
    if a.min()>11:continue
    q=np.array([[uv[l].uv[0]*Q,(1-uv[l].uv[1])*Q] for l in p.loop_indices]);x0,y0=np.floor(q.min(0)-2).astype(int);x1,y1=np.ceil(q.max(0)+2).astype(int)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    for T in ((0,1,2),(0,2,3))[:len(vs)-2]:
        A,B,C=q[list(T)];de=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(de)<1e-9:continue
        l0=((B[1]-C[1])*(xx-C[0])+(C[0]-B[0])*(yy-C[1]))/de;l1=((C[1]-A[1])*(xx-C[0])+(A[0]-C[0])*(yy-C[1]))/de;l2=1-l0-l1
        m=(l0>-.08)&(l1>-.08)&(l2>-.08);s=M[y0:y1,x0:x1];s[m]=np.minimum(s[m],(l0*a[T[0]]+l1*a[T[1]]+l2*a[T[2]])[m])
y,x=np.where(M<11);y0,y1,x0,x1=max(y.min()-80,0),y.max()+80,max(x.min()-80,0),x.max()+80
c=np.asarray(Image.open('/tmp/wren-testa/T_colore_p0.png').convert('RGB')).astype('f4').copy();s=c[y0:y1,x0:x1];d=M[y0:y1,x0:x1]
g=lambda a,r:np.asarray(Image.fromarray(np.clip(a,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(r))).astype('f4')
print(d.shape,np.percentile(d[d<20],[0,10,50,90,100]),(D<11).sum(),p.shape if hasattr(p,'shape') else '',np.shape(P));w=np.clip((6.2-d)/2.6,0,1);w=w*w*(3-2*w);w=g(w*255,3)/255
f=(d>6.5)&(d<10);rif=np.median(s[f],0);print('pelle sopra la piega',rif.round())
col=np.stack([np.interp(d,[0,.5,1.3,3.,5.5],[a,b_,c_,d_,e_]) for a,b_,c_,d_,e_ in zip(*[rif*k for k in(np.array([.42,.34,.33]),np.array([.62,.53,.51]),np.array([.86,.78,.76]),np.array([.98,.93,.91]),np.array([.97,.94,.92]))])],-1)
rg=np.random.default_rng(3);n=rg.normal(0,1,d.shape)*127*.25+127;n=(g(n,1.6)-g(n,7))*1.1
alto=np.clip(s-g(s,5),-9,9)*.35
s[:]=s*(1-w[...,None])+(col+n[...,None]+alto)*w[...,None]
c[y0:y1,x0:x1]=np.clip(s,0,255);Image.fromarray(c.astype('u1')).save('/tmp/wren-testa/T_colore_q.png',compress_level=1)
