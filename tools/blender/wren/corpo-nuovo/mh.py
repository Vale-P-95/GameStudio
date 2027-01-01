"""Corpo MakeHuman (CC0, pacchetto anny 0.6.2): forma, maglia, ossa e pesi. x sinistra, -y fronte, z su."""
import numpy as np,json,gzip,os
D=os.environ.get('ANNY','anny/anny/data/')+'mpfb2/'
def carica(mus=.5):
    V=[];VT=[];F=[];FT=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(q) for q in p[1:4]])
        elif p[0]=='vt':VT.append([float(q) for q in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            a=[q.split('/') for q in p[1:]];F.append([int(q[0])-1 for q in a]);FT.append([int(q[1])-1 for q in a]);G.append(g)
    V=np.array(V);n=len(V)
    def bers(f):
        d=np.zeros((n,3))
        for l in gzip.open(f,'rt'):
            p=l.split()
            if len(p)==4 and p[0][0]!='#':d[int(p[0])]=[float(q) for q in p[1:]]
        return d
    M=D+'targets/macrodetails/'
    S=V+bers(M+'caucasian-male-young.target.gz')+(1-mus)*bers(M+'universal-male-young-averagemuscle-averageweight.target.gz')+mus*bers(M+'universal-male-young-maxmuscle-averageweight.target.gz')
    S=np.c_[S[:,0],-S[:,2],S[:,1]]
    cubi={}
    for f,k in zip(F,G):
        if k.startswith('joint'):cubi.setdefault(k,set()).update(f)
    J={k:S[sorted(i)].mean(0) for k,i in cubi.items()}
    R=json.load(open(D+'rigs/standard/rig.default.json'));R=R.get('bones',R);W=json.load(open(D+'rigs/standard/weights.default.json'));W=W['weights']
    def pos(e):
        if e['strategy']=='CUBE':return J[e['cube_name']]
        if e['strategy']=='MEAN':return S[e['vertex_indices']].mean(0)
        return S[e['vertex_index']]
    nomi=list(R);H=np.array([pos(R[b]['head']) for b in nomi]);T=np.array([pos(R[b]['tail']) for b in nomi]);P=[nomi.index(R[b]['parent']) if R[b]['parent'] else -1 for b in nomi]
    w=np.zeros((n,len(nomi)))
    for b,l in W.items():
        if b in nomi:
            for i,x in l:w[i,nomi.index(b)]=x
    corpo=np.array(sorted({i for f,k in zip(F,G) if k=='body' for i in f}));r={j:i for i,j in enumerate(corpo)}
    ff=np.array([[r[j] for j in f] for f,k in zip(F,G) if k=='body']);ft=[f for f,k in zip(FT,G) if k=='body']
    w=w[corpo];w/=np.maximum(w.sum(1),1e-9)[:,None]
    return dict(X=S[corpo],F=ff,FT=np.array(ft),VT=np.array(VT),W=w,nomi=nomi,H=H,T=T,P=P)
if __name__=='__main__':
    m=carica();X=m['X'];print(len(X),len(m['F']),X.min(0),X.max(0));
    for b in('upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','neck01','root'):i=m['nomi'].index(b);print(b,m['H'][i].round(3),m['nomi'][m['P'][i]])
