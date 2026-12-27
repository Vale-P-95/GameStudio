"""Giunti del vestito 1: arti misurati dalle sezioni, mani riportate da quelle del corpo."""
import json,numpy as np
B={k:np.array(v) for k,v in json.load(open('raw/corpo_giunti.json')).items()}; D={k:v.copy() for k,v in B.items()}
def rm(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
for s,n in ((1,'L'),(-1,'R')):
    S=np.array([s,1,1.])
    P={'upper_arm':(.149,.033,1.297),'forearm':(.268,.036,1.110),'hand':(.366,-.004,.976),'thigh':(.087,-.008,.773),'shin':(.101,.024,.425),'foot':(.116,.050,.088),'toe':(.134,-.070,.028)}
    for k,p in P.items(): D[f'DEF-{k}.{n}']=np.array(p)*S
    hj=json.load(open('H.json')); D['DEF-toe.'+n]=D['DEF-foot.'+n]+np.array(hj['DEF-toe.'+n][0])-np.array(hj['DEF-foot.'+n][0])
    R=rm(B['DEF-hand.'+n]-B['DEF-forearm.'+n],D['DEF-hand.'+n]-D['DEF-forearm.'+n])
    for k in B:
        if k.endswith('.'+n) and ('f_' in k or 'thumb' in k): D[k]=D['DEF-hand.'+n]+R@(B[k]-B['DEF-hand.'+n])
json.dump({k:v.tolist() for k,v in D.items()},open('raw/v2_giunti.json','w'))
H=json.load(open('H.json'))
for a,b in (('upper_arm','forearm'),('forearm','hand'),('thigh','shin'),('shin','foot'),('foot','toe')):
    f=lambda Q:np.linalg.norm(np.array(Q[f'DEF-{b}.L'])-np.array(Q[f'DEF-{a}.L'])); print(a,round(f(D),3),'H',round(f({k:v[0] for k,v in H.items()}),3))
