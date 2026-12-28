"""Riporta le palpebre alle misure della tavola: meno aperte, angolo interno piu' in fuori. Argomenti in mm: su giu angolo"""
import bpy,sys,pickle,numpy as np,math
from scipy.spatial import cKDTree
U=359.;su,giu,ang=[float(x)/U for x in sys.argv[1:4]]
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');o=bpy.data.objects['wren_testa'];me=o.data;n=len(me.vertices);V=np.empty(n*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3).astype(float)
OR=pickle.load(open('/tmp/wren-testa/orli.pkl','rb'));OC=pickle.load(open('/tmp/wren-testa/occhi.pkl','rb'));N={}
for k,(c,R) in OC.items():
    c=np.array(c);sg=1 if k=='l' else -1;P=[];D=[];nuovi=[]
    for ramo,dz in((OR[k][0],-su),(OR[k][1],giu)):
        p=np.array(ramo,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s/=s[-1]
        t=s if (p[0]-p[-1])[0]*sg<0 else 1-s
        d=np.zeros_like(p);d[:,2]=dz*np.sin(np.pi*np.clip(t,0,1))**.7;d[:,0]=sg*ang*(1-t)**2.2
        q=p+d;r0=np.linalg.norm(p-c,axis=1);v=q-c;q=c+v/np.linalg.norm(v,axis=1)[:,None]*r0[:,None];a_=((1-t)**2.2)[:,None];q=q*(1-a_)+(p+d+np.c_[0*t,.18*np.abs(d[:,0]),-.10*np.abs(d[:,0])])*a_;nuovi.append([tuple(x) for x in q]);P.append(p);D.append(q-p)
    P=np.concatenate(P);D=np.concatenate(D);dist,j=cKDTree(P).query(V,k=5);w=1/(dist+3e-4)**2;w/=w.sum(1)[:,None];dd=(D[j]*w[...,None]).sum(1);f=np.clip(1-dist[:,0]*U/11,0,1);f=f*f*(3-2*f)
    m=f>0;r0=np.linalg.norm(V[m]-c,axis=1);Q=V[m]+dd[m]*f[m][:,None];r1=np.linalg.norm(Q-c,axis=1);vic=np.clip(1-np.abs(r0-R)*U/3,0,1)   # vicino al bulbo il raggio non cambia
    ai=np.clip((14-np.abs(V[m][:,0]-min(P[:,0],key=abs))*U)/10,0,1);vic=vic*(1-ai)
    V[m]=c+(Q-c)*(1+(r0/r1-1)*vic)[:,None];N[k]=tuple(nuovi);print(k,'vertici mossi',m.sum())
me.vertices.foreach_set('co',V.astype('f').ravel());me.update();pickle.dump(N,open('/tmp/wren-testa/orli2.pkl','wb'));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-testa/uv2.blend')
