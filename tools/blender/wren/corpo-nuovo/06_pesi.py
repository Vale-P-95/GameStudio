"""Pesi delle ossa (al massimo 4 per vertice) scelti perche' le pieghe del gioco somiglino alla carne simulata; il resto diventa correzione."""
import sys,numpy as np,glob,scipy.sparse as sp,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from ossa import *;from maglia import *;import mh
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
z=np.load('vol.npz');V,F,W=z['v'],z['f'],z['W'];n=len(V);N=mh.carica()['nomi'];T0=time.time()
DITA={'finger1':'thumb','finger2':'f_index','finger3':'f_middle','finger4':'f_ring','finger5':'f_pinky'}
def mappa(b):
    l=b[-2:] if b[-2:] in('.L','.R') else '';c=b[:-2] if l else b
    if c.startswith(('clav','shoulder')):return 'DEF-shoulder'+l
    if c.startswith('upperarm'):return 'DEF-upper_arm'+l
    if c.startswith('lowerarm'):return 'DEF-forearm'+l
    if c.startswith(('wrist','metac')):return 'DEF-hand'+l
    if c.startswith('finger'):a,i=c.split('-');return f'DEF-{DITA[a]}.0{i}{l}'
    if c.startswith('upperleg'):return 'DEF-thigh'+l
    if c.startswith('lowerleg'):return 'DEF-shin'+l
    if c=='foot':return 'DEF-foot'+l
    if c.startswith('toe'):return 'DEF-toe'+l
    if c.startswith('breast') or c=='spine01':return 'DEF-spine.003'
    if c=='spine02':return 'DEF-spine.002'
    if c=='spine03':return 'DEF-spine.002'
    if c=='spine04':return 'DEF-spine.001'
    if c in('spine05','root') or c.startswith('pelvis'):return 'DEF-hips'
    if c.startswith('neck'):return 'DEF-neck'
    return 'DEF-head'
D={}
for i,b in enumerate(N):D[mappa(b)]=D.get(mappa(b),0)+W[:,i]
for L,s in(('L',1),('R',-1)):
    for su,c,giu in(('DEF-shoulder','deltoid','DEF-upper_arm'),('DEF-upper_arm','elbow','DEF-forearm'),('DEF-hips','glute','DEF-thigh'),('DEF-thigh','knee','DEF-shin')):
        a=su if su=='DEF-hips' else f'{su}.{L}';b=f'{giu}.{L}';A,B=D[a],D[b];t=A+B;w=B/np.maximum(t,1e-6);m=np.where((t>.05)&(V[:,0]*s>-.01),(1-(2*w-1)**2)*np.clip(t,0,1),0)*.6;D[f'DEF-{c}.{L}']=t*m;D[a]=A*(1-m);D[b]=B*(1-m)
    for osso in('upper_arm','forearm','thigh','shin'):
        a,b=[G[k]*[s,1,1] for k in TR[osso]];q=b-a;f=np.clip((V-a)@q/(q@q),0,1)*3;w=D.pop(f'DEF-{osso}.{L}');nm=[f'DEF-{osso}.tw{i}.{L}' for i in(1,2,3)]+[f'DEF-{osso}.{L}'] if osso in('upper_arm','thigh') else [f'DEF-{osso}.{L}']+[f'DEF-{osso}.tw{i}.{L}' for i in(1,2,3)]
        for i in range(4):D[nm[i]]=w*np.clip(1-np.abs(f-i),0,1)
B=sorted(D);W0=np.stack([D[b] for b in B],1);W0/=W0.sum(1)[:,None]
# pose e bersagli
POSE={}
for f in sorted(glob.glob('sim/*.npz')):
    zo,no=f[4:-4].split('_');q=[float(a) for a in no.split('+')] if zo!='spalla' else 0;p=spalla(SPALLE[no]) if zo=='spalla' else anca(*q) if zo=='anca' else {'gomito':gomito,'ginocchio':ginocchio,'polso':polso}[zo](q[0]);a=np.load(f);POSE[zo,no]=(p,a['vi'],a['d'])
sin=[i for i,b in enumerate(B) if not b.endswith('.R') and not b.startswith(('DEF-f_','DEF-thumb'))]
Bs=[B[i] for i in sin]
def matrici(p):
    M=fk(p);return np.array([np.c_[M[b][0],M[b][1]] if b in M else np.eye(3,4) for b in Bs])
Vh=np.c_[V,np.ones(n)];k=len(sin);AA=np.zeros((n,k,k));AB=np.zeros((n,k));con=np.zeros(n)
MT={q:matrici(p[0]) for q,p in POSE.items()}
mani=W0[:,[i for i,b in enumerate(B) if b.startswith(('DEF-f_','DEF-thumb','DEF-hand'))]].sum(1)
for q,(p,vi,y) in POSE.items():
    pr=np.einsum('bij,vj->vbi',MT[q],Vh[vi])-(y-(1-W0[vi][:,sin].sum(1))[:,None]*V[vi])[:,None]/np.maximum(W0[vi][:,sin].sum(1),.05)[:,None,None];AA[vi]+=np.einsum('vbi,vci->vbc',pr,pr);con[vi]+=1
# torsioni: il risultato dei pesi iniziali e' gia' giusto
for p,zone in(({'DEF-hand.L':rod(u(G['polso']-G['gomito']),1.4)},'DEF-forearm'),({'DEF-upper_arm.L':rod(A1,1.)},'DEF-upper_arm'),({'DEF-thigh.L':rod((0,0,1),.7)},'DEF-thigh')):
    M=matrici(p);vi=np.where(W0[:,[i for i,b in enumerate(B) if b.startswith(zone) and b.endswith('.L')]].sum(1)>.3)[0];x=np.einsum('bij,vj->vbi',M,Vh[vi]);y=np.einsum('vb,vbi->vi',W0[vi][:,sin],x);pr=(x-y[:,None])*1.5;AA[vi]+=np.einsum('vbi,vci->vbc',pr,pr)
att=np.where((con>0)&(V[:,0]>-.004))[0]
def proietta(w,tot):  # sul simplesso
    s=-np.sort(-w,1);c=np.cumsum(s,1)-tot[:,None];i=np.arange(1,w.shape[1]+1);r=(s-c/i>0).sum(1);t=c[np.arange(len(w)),r-1]/r;return np.maximum(w-t[:,None],0)
Lw=sp.identity(n)-lap(F,n);Wf=W0.copy();lam=2e-5
mi=__import__('scipy.spatial').spatial.cKDTree(suddividi(np.load('posa.npz')['f'],13380)[0]@np.load('posa.npz')['X0']);X0=suddividi(np.load('posa.npz')['f'],13380)[0]@np.load('posa.npz')['X0'];mi=mi.query(X0*[-1,1,1])[1]
perm=[B.index(b[:-1]+('R' if b[-1]=='L' else 'L')) if b[-2:] in('.L','.R') else i for i,b in enumerate(B)]
tot=Wf[:,sin].sum(1)
# un osso entra solo dove c'era gia' o poco oltre: coscia e stinco fermi fra loro darebbero lo stesso risultato e si confonderebbero
from scipy.spatial import cKDTree
pen=np.zeros((n,len(sin)))
for a,b in enumerate(sin):
    q=np.where(W0[:,b]>.02)[0];pen[:,a]=cKDTree(V[q]).query(V)[0] if len(q) else 1.
ammesso=pen<.13;pen=(pen/.05)**2*2e-3
for giro in range(8):
    w=Wf[att][:,sin];r=w.copy();A=AA[att];am=ammesso[att];A=A+np.einsum('vb,bc->vbc',pen[att]*np.maximum(con[att],1)[:,None],np.eye(len(sin)));lp=np.einsum('vbb->v',A)+lam
    for _ in range(60):w=proietta(np.where(am,0,-9.)+w-(np.einsum('vbc,vc->vb',A,w)+lam*(w-r))/lp[:,None]*1.5,tot[att])
    Wn=Wf.copy();Wn[np.ix_(att,sin)]=w
    if giro<7:
        for _ in range(3 if giro<5 else 1):Wn=Lw@Wn*.6+Wn*.4
    if giro>=4:
        o=np.argsort(-Wn,1,kind='stable')[:,4:];np.put_along_axis(Wn,o,0,1)
    de=V[:,0]<-1e-6;Wn[de]=Wn[mi[de]][:,perm];Wf=Wn/Wn.sum(1)[:,None]   # destra = specchio della sinistra
c=(Wf>1e-4).sum(1);print('oltre 4:',(c>4).sum(),V[c>4][:5].round(2));print('pesi fatti',round(time.time()-T0,1),'max ossa',(Wf>1e-4).sum(1).max())
def pelle(w,M,X=V):return (1-w.sum(1))[:,None]*X+np.einsum('vb,bij,vj->vi',w,M,np.c_[X,np.ones(len(X))],optimize=True)
COR={}
for q,(p,vi,y) in POSE.items():
    r=[];
    for w in(W0,Wf):e=np.linalg.norm(pelle(w[vi][:,sin],MT[q],V[vi])-y,axis=1)*1000;r+=[np.percentile(e,90).round(1),e.max().round(1)]
    print(*q,'mm 90%/max prima',r[0],r[1],'dopo',r[2],r[3])
np.savez('pesi.npz',W=Wf,W0=W0,B=np.array(B),mi=mi)
