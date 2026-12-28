# seconda passata: una suddivisione (17k vertici) e riaggancio allo scolpito
def suddividi(Xs,ff,vt=None):
    q=bpy.data.meshes.new('t');q.from_pydata(Xs.tolist(),[],ff)
    if vt is not None:
        u=q.uv_layers.new(name='UV');u.data.foreach_set('uv',np.asarray(vt,'f').ravel())
    b=bpy.data.objects.new('t',q);bpy.context.collection.objects.link(b);k=b.modifiers.new('s','SUBSURF');k.levels=1;k.uv_smooth='PRESERVE_BOUNDARIES'
    e=b.evaluated_get(bpy.context.evaluated_depsgraph_get());r=bpy.data.meshes.new_from_object(e);bpy.data.objects.remove(b);return r
def vert(r):
    x=np.empty(len(r.vertices)*3,'f');r.vertices.foreach_get('co',x);return x.reshape(-1,3).astype(float)
# UV della base (FT/VT) per la sola parte corpo
FTc=[t for t,k in zip(B['FT'],G) if k=='body'];uv=np.array([B['VT'][j] for t in FTc for j in t])[:,:2]
r=suddividi(Y,ff,uv);Y1=vert(r);ff1=[tuple(p.vertices) for p in r.polygons];m1=len(Y1)
scal=lambda a:vert(suddividi(np.c_[a,np.zeros((len(a),2))],ff))[:,0]   # stesso operatore lineare su un campo scalare
dn=scal(dentro.astype(float))>.6;fi=np.zeros(m);fi[io]=1;fi=scal(fi)>.62;kk=np.maximum(scal(molle),1)
ed1=np.array([e.vertices[:] for e in r.edges]);A1=sp.coo_matrix((np.ones(len(ed1)*2),(np.r_[ed1[:,0],ed1[:,1]],np.r_[ed1[:,1],ed1[:,0]])),(m1,m1)).tocsr();W1=sp.diags(1/np.asarray(A1.sum(1)).ravel())@A1;L1=sp.identity(m1)-W1
bo=np.zeros(m1,bool)
from collections import Counter
ce=Counter(tuple(sorted((f[i],f[(i+1)%4]))) for f in ff1 for i in range(4))
for (i,j),n1 in ce.items():
    if n1==1:bo[i]=bo[j]=True
def nor1(x):
    f=np.array(ff1);c=np.cross(x[f[:,2]]-x[f[:,0]],x[f[:,3]]-x[f[:,1]]);N=np.zeros_like(x)
    for k in range(4):np.add.at(N,f[:,k],c)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
fisso=fi|bo;Yf=Y1.copy()
for g2,ws in enumerate([4,2,1,.5]):
    Ny=nor1(Y1);tt=Y1.copy();ww=np.zeros(m1)
    for i in range(m1):
        if dn[i] or fisso[i]:continue
        p,nn,_,dist=T.find_nearest(Vector(Y1[i]))
        if p is not None and dist<.02 and np.dot(nn,Ny[i])>.5:tt[i]=p;ww[i]=1
    tt[fisso]=Yf[fisso];ww[fisso]=30
    K1=sp.diags(kk);M=(ws*(L1.T@K1@L1)+sp.diags(ww)+1e-3*sp.identity(m1)).tocsc();s1=splu(M);b=ws*.5*(L1.T@(K1@(L1@Y1)))+ww[:,None]*tt+1e-3*Y1;Y1=np.c_[[s1.solve(b[:,k]) for k in range(3)]].T
    if g2<3:
        for _ in range(4):
            Ny=nor1(Y1);d=W1@Y1-Y1;d-=(d*Ny).sum(1)[:,None]*Ny;d[fisso]=0;d[dn]*=.3;Y1=Y1+.4*d
    for k,(o3,Rg) in OC.items():
        d=Y1-o3;rr=np.linalg.norm(d,axis=1);z9=(rr<Rg*1.015)&(d[:,1]<Rg*.2);Y1[z9]=o3+d[z9]/rr[z9,None]*Rg*1.015
    a9=ww==1;print('fine',g2,'agganciati',int(a9.sum()),'di',m1,'scarto mm',np.round(np.percentile(np.linalg.norm(Y1-tt,axis=1)[a9]*359,[50,95,99]),2))
r.vertices.foreach_set('co',Y1.astype('f').ravel());r.update();r.shade_smooth()
pickle.dump(dict(orlo=scal(orloM),bocca=scal(boccaM),dentro=scal(dentro.astype(float)),Y1=Y1,ff1=ff1,dn=dn,Y=Y,ff=ff,us=us),open('/tmp/wren-testa/fine.pkl','wb'))
bpy.data.objects.remove(o);r.name='wren_testa';o=bpy.data.objects.new('wren_testa',r);bpy.context.collection.objects.link(o);bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/fit.blend')
