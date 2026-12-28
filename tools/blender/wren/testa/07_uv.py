import sys,re
s=open('/tmp/wren-testa/uv.py').read();it,wf,nome=sys.argv[1:]
s=s.replace("iterations=60","iterations="+it).replace("weight_factor=2.2","weight_factor="+wf).replace("/tmp/wren-testa/w1.jpg",f"/tmp/wren-testa/uv_{nome}.jpg").replace("/tmp/wren-testa/uv.blend",f"/tmp/wren-testa/uv_{nome}.blend").replace("/tmp/wren-testa/uv.pkl",f"/tmp/wren-testa/uv_{nome}.pkl")
if float(wf)==0:s=s.replace("use_weights=True","use_weights=False")
s+='''
f=np.array([p.vertices[:] for p in me.polygons]);l0=np.array([p.loop_start for p in me.polygons])
e1=co[f[:,2]]-co[f[:,0]];e2=co[f[:,3]]-co[f[:,1]];U1=u[l0+2]-u[l0];U2=u[l0+3]-u[l0+1]
x=np.linalg.norm(e1,axis=1);ex=e1/x[:,None];nn=np.cross(e1,e2);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;ey=np.cross(nn,ex)
M=np.stack([np.stack([x,(e2*ex).sum(1)],1),np.stack([0*x,(e2*ey).sum(1)],1)],1);J=np.stack([U1,U2],2)@np.linalg.pinv(M);sv=np.linalg.svd(J,compute_uv=False)*4096/359
ce=co[f].mean(1);az=np.abs(np.arctan2(ce[:,0],-ce[:,1]))
for t,k in (('volto',(az<.8)&(ce[:,2]>.42)&(ce[:,2]<.85)&(ce[:,1]<-.14)),('mento',(az<.6)&(ce[:,2]>.34)&(ce[:,2]<.42)&(ce[:,1]<-.12)),('guance',(az>.8)&(az<1.4)&(ce[:,2]>.45)&(ce[:,2]<.8)),('nuca',(az>2))):
    print(nome,t,'texel/mm',np.percentile(sv[k,1],[5,50]).round(1),np.percentile(sv[k,0],[50,95]).round(1),'anis',np.percentile(sv[k,0]/sv[k,1],[50,95]).round(2),k.sum())
'''
s=s.replace("s=0","s=0");exec(s)
