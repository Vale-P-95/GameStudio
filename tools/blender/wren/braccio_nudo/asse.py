import json,re,struct,glob,numpy as np; from scipy.spatial.transform import Rotation as R
from monta import *
m=Modello(D+'wren_intero.glb')
def leggi(f):
    j,d=g.apri(f); o={}
    for a in j['animations']:
        o[a['name']]={j['nodes'][c['target']['node']]['name']:np.asarray(g.leggi(j,d,a['samplers'][c['sampler']]['output']),float) for c in a['channels'] if c['target']['path']=='rotation'}
    return o
for l in 'RL':
    L=Lato(m,l); u,fo=(m.rest[m.b(f'DEF-{x}.{l}')][:3,:3] for x in('upper_arm','forearm')); rs=u.T@fo; av=u.T@L.Fo[:,1]; es=u.T@L.Fo[:,2]
    righe=[]
    for f in sorted(glob.glob('/tmp/gp/clips/wren_*.glb')):
        for n,c in leggi(f).items():
            q=c.get(f'DEF-forearm.{l}')
            if q is None: continue
            y=R.from_quat(q).as_matrix()[:,:,1]; lu=u.T@L.Fo[:,0]; p=np.degrees(np.arccos(np.clip(y@lu,-1,1))); fi=np.degrees(np.arctan2(y@es,y@av)); k=p>30
            if k.any(): righe.append((np.abs(fi[k]).max(),n,np.round(np.percentile(fi[k],[0,50,100])).astype(int).tolist(),p.max().round()))
    righe.sort(reverse=True,key=lambda x:x[0]); print(l,len(righe)); [print(*r) for r in righe[:10]+righe[10::max(1,len(righe)//8)]]
    al=np.array([r[2][1] for r in righe]); print('mediana',np.percentile(al,[5,25,50,75,95]))
