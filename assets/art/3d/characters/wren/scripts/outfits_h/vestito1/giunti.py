"""Giunti di H (riposo) e giunti corrispondenti nella posa del modello nuovo."""
import json,numpy as np,sys
H=json.load(open('H.json'))   # nome -> [testa, coda, padre]
nm=sys.argv[1]; m=np.load(nm+'_mani.npz'); S,W=m['S'],m['W']
sys.argv=['x',nm+'.npz']
from sez import sec
J={k:np.array(v[0]) for k,v in H.items()}; D={}
for k,y in dict([('DEF-hips',.012),('DEF-spine.001',.012),('DEF-spine.002',.018),('DEF-spine.003',.030),('DEF-neck',.042),('DEF-head',.030)]).items(): D[k]=J[k]+[0.002,y,0]
def center(p,n,side,r=.09):
    L=[(c,A) for c,A,w in sec(np.array(p,float),np.array(n,float)) if np.linalg.norm(c-p)<r and c[0]*side>0]; c=max(L,key=lambda q:q[1]); return c[0]
for s,n in ((1,'L'),(-1,'R')):
    ax=np.array([.427*s,.0,-.904]); D['DEF-upper_arm.'+n]=np.array([.155*s,.033,1.308]); D['DEF-shoulder.'+n]=np.array([.02*s,-.05,1.314])
    e=center(np.array([.256*s,.045,1.087]),ax,s); D['DEF-forearm.'+n]=e
    fa=np.array([.45*s,-.2,-.86]); D['DEF-hand.'+n]=center(np.array([.350*s,.006,.932]),fa,s)
    D['DEF-thigh.'+n]=np.array([.086*s,-.006,.773]); D['DEF-shin.'+n]=center(np.array([.093*s,.008,.424]),[0,0,1.],s)+[0,.006,0]; D['DEF-foot.'+n]=center(np.array([.103*s,.03,.087]),[0,0,1.],s); D['DEF-toe.'+n]=np.array([.118*s,-.062,.026])
    O,a,p,w=m[n+'fr']; b,q=m[n+'b'],m[n+'p']
    val=[[-.0480,-.0262,.0062,.0327,.0430],[-.0480,-.0239,.0037,.0263,.0430]]
    for i,(f,kn,tip) in enumerate((('index',-.041,.034),('middle',-.041,.047),('ring',-.040,.040),('pinky',-.036,.024))):
        L=tip-kn; pr=(.40,.74)
        for j,t in enumerate((kn,kn+pr[0]*L,kn+pr[1]*L)):
            k=np.argmin(abs(S-t)); mid=np.mean([val[0][i],val[0][i+1],val[1][i],val[1][i+1]]); col=(W>mid-.006)&(W<mid+.006)
            hb,hq=np.nanmedian(b[k,col]),np.nanmedian(q[k,col])
            if np.isnan(hq) or hq<-.03: hq=hb-.022
            D[f'DEF-f_{f}.0{j+1}.{n}']=O+a*t+w*mid+p*(max((hb+hq)/2,hb-.012))
    for j,c in enumerate(((.353,-.018,.902),(.347,-.036,.872),(.347,-.048,.840))): D[f'DEF-thumb.0{j+1}.{n}']=np.array([c[0]*s,c[1],c[2]])
D['root']=np.zeros(3)
json.dump({k:v.tolist() for k,v in D.items()},open(nm+'_giunti.json','w'))
for k in D: 
    if k.endswith('.L') or '.0' in k and 'spine' in k or k in('DEF-hips','DEF-neck','DEF-head'):
        par=H[k][2]; l=lambda Q:np.linalg.norm(np.array(Q[k])-np.array(Q[par])) if par in D else 0
        print('%-20s m %s h %s  osso %.3f/%.3f'%(k,np.round(D[k],3),np.round(J[k],3),l(D),l(J)))
