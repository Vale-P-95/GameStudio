"""Giunture lette sulla tavola delle mani e sulle sezioni del corpo, in metri"""
import numpy as np,json
px={'polso':(455,735),'f_index':[(393,480),(372,332),(358,243),(348,172)],'f_middle':[(474,472),(465,309),(460,210),(460,123)],'f_ring':[(538,480),(543,336),(553,238),(562,155)],'f_pinky':[(586,512),(613,380),(634,310),(650,240)],'thumb':[(338,690),(266,600),(208,520),(138,445)]}
h=np.load('mdec.npz')['v'].astype(float)
def P(q):
    x=(q[0]-449)/898*.83193559+.04455324;z=.55551828-(q[1]-600)/898*.83193559;s=h[np.hypot(h[:,0]-x,h[:,2]-z)<.012];y=(np.percentile(s[:,1],2)+np.percentile(s[:,1],98))/2 if len(s) else 0;return np.array([x,y,z])
M={k:[P(q) for q in v] if isinstance(v,list) else P(v) for k,v in px.items()}
G={}
for lato,L in(('dx','R'),('sx','L')):
    d=np.load(f'posa_mano_{lato}.npz');k,R,t,sg=d['k'],d['R'],d['t'],d['sg']
    def T(p):p=p.copy();p[0]*=-1 if sg==1 else 1;return (k*R@p+t).tolist()
    G[L]={n:[T(p) for p in v] if isinstance(v,list) else T(v) for n,v in M.items()}
    print(L,{n:np.round(v,3).tolist() for n,v in G[L].items()})
json.dump(G,open('giunte_mani.json','w'))
v=np.load('dec.npz')['v'].astype(float)*1.7;f=np.load('dec.npz')['f'];et=np.load('et.npy')
for z in(.02,.06,.085,.15,.3,.40,.485,.55,.7,.8):
    s=v[(abs(v[:,2]-z)<.006)&(v[:,0]>0)&(v[:,0]<.3)];print('gamba',z,((s.min(0)+s.max(0))/2).round(3),(s.max(0)-s.min(0)).round(3))
a=np.array([.168,.03,1.37]);b=np.array(G['L']['polso']);u=(b-a)/np.linalg.norm(b-a);print('braccio L',np.linalg.norm(b-a))
for t_ in np.linspace(.02,.95,11):
    c=a+(b-a)*t_;s=v[(abs((v-c)@u)<.008)&(np.linalg.norm(v-c,axis=1)<.12)&(v[:,0]>.15)];print(round(t_,2),((s.min(0)+s.max(0))/2).round(3),(s.max(0)-s.min(0)).round(3))
