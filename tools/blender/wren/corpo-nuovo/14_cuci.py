"""Testa e mani approvate cucite al corpo nuovo: un solo anello di punti in comune a collo e polsi, stessi pesi, stesse normali, stesse forme.
Il volto e le mani non cambiano forma: e' il corpo che li raggiunge. Scrive cucito.npz (pelle) e gioco/scheletro.json"""
import sys,os,json,pickle,numpy as np;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.dirname(Q)]
from scipy.ndimage import gaussian_filter1d as gf;from scipy.spatial import cKDTree
import gioco,glb,uvmh,pose;from maglia import *;from ossa import *
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));SX=np.array([-1.,1,1]);inv=lambda x:x@glb.C
TESTA=np.array([0,.019,-.015])            # letto sulle viste A di fronte e di lato: mento, naso, nuca
g=gioco.Gioco();V,F,W,B=g.V.copy(),g.F,g.W,g.B;nB=len(B);U,FT=uvmh.uv()
NK=[f'{k}_{L}' for k in g.K for L in'LR'];K=np.stack([g.K[k] if L=='L' else g.K[k][g.mi]*SX for k in g.K for L in'LR'],1)
K*=(1-ls((V[:,2]-1.465)/.045)*(1-ls((np.abs(V[:,0])-.085)/.05)))[:,None,None]   # solo attorno al collo: sopra la spalla la correzione serve intera
P=glb.pezzi('def/wren_intero.glb')
def taglia(A,T,s):
    """tiene s>=0; i punti nuovi hanno attributi interpolati. Ritorna A,T,sul taglio"""
    s=np.where(np.abs(s)<2e-4,0,s);d=s>=0;k=d[T].sum(1);nuovi={};X=[];out=[T[k==3]];base=len(A)
    def sp(i,j):
        q=(i,j) if i<j else (j,i)
        if q not in nuovi:a,b=q;t=s[a]/(s[a]-s[b]);nuovi[q]=base+len(X);X.append(A[a]*(1-t)+A[b]*t)
        return nuovi[q]
    R=[]
    for t in T[(k>0)&(k<3)]:
        p=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if d[a]:p.append(a)
            if d[a]!=d[b] and s[a]!=0 and s[b]!=0:p.append(sp(a,b))
        R+=[(p[0],p[i],p[i+1]) for i in range(1,len(p)-1)]
    A=np.r_[A,np.array(X).reshape(-1,A.shape[1])];T=np.r_[out[0],np.array(R,int).reshape(-1,3)];z=np.r_[s==0,np.ones(len(X),bool)];u_,i=np.unique(T,return_inverse=True);return A[u_],i.reshape(-1,3),z[u_]
def salda(x):return np.unique(np.round(x*1e5).astype(np.int64),axis=0,return_inverse=True)[1].ravel()
def orlo(T,z,w):
    """lati di bordo (orientati come nella faccia) con i due capi sul taglio: indice faccia e lato"""
    e=np.stack([T,np.roll(T,-1,1)],2).reshape(-1,2);we=np.sort(w[e],1);_,i,c=np.unique(we,axis=0,return_inverse=True,return_counts=True);b=(c[i.ravel()]==1)&z[e].all(1);return np.flatnonzero(b),e
class Piano:
    def __init__(s,p,n,c=None):s.n=u(n);s.p=np.array(p,float);a=np.cross(s.n,[0,1,0]) if abs(s.n[1])<.9 else np.cross(s.n,[1,0,0]);s.a=u(a);s.b=np.cross(s.n,s.a)
    def q(s,x):return (x-s.p)@s.n
    def pol(s,x):r=x-s.p;x_,y_=r@s.a,r@s.b;return np.arctan2(y_,x_),np.hypot(x_,y_)
    def giro(s,X,T,h,m=96):
        """raggio della sezione a quota h, per angolo"""
        q=s.q(X)-h;e=np.stack([T,np.roll(T,-1,1)],2).reshape(-1,2);k=(q[e[:,0]]<0)!=(q[e[:,1]]<0);e=e[k];t=q[e[:,0]]/(q[e[:,0]]-q[e[:,1]]);x=X[e[:,0]]*(1-t)[:,None]+X[e[:,1]]*t[:,None];th,r=s.pol(x);o=np.argsort(th);th,r=th[o],r[o];c=(np.arange(m)+.5)/m*2*np.pi-np.pi
        return np.interp(c,np.r_[th-2*np.pi,th,th+2*np.pi],np.tile(r,3))
def raggiungi(V,T,zona,pi,Xr,Tr,lungo,su=.02):
    """porta il corpo sulla superficie del pezzo approvato vicino al taglio, sfumando in `lungo` metri"""
    hh=np.linspace(-su,0,5);D=np.stack([gf(pi.giro(Xr,Tr,h)-pi.giro(V,T[zona[T].all(1)],h),1.5,mode='wrap') for h in hh]);print('  distanza da colmare mm',np.round([D.min()*1000,D.max()*1000],1))
    i=np.where(zona)[0];s=pi.q(V[i]);th,r=pi.pol(V[i]);m=D.shape[1];a=(th+np.pi)/(2*np.pi)*m-.5;a0=np.floor(a).astype(int);fa=a-a0;h=np.clip((np.clip(s,-su,0)+su)/su*4,0,3.9999);h0=h.astype(int);fh=h-h0
    L=lambda y:D[y,a0%m]*(1-fa)+D[y,(a0+1)%m]*fa;d=L(h0)*(1-fh)+L(h0+1)*fh;w=(1-ls((-s-su)/lungo))*np.minimum(1,r/.012);V=V.copy();x=V[i]-pi.p;x=x-(x@pi.n)[:,None]*pi.n;V[i]+=x/np.maximum(r,1e-6)[:,None]*(d*w)[:,None];return V
def cuci(Ab,Tb,zb,Ap,Tp,zp,copia):
    """i punti del bordo del corpo diventano quelli del pezzo; quelli in piu' del pezzo entrano nelle facce del corpo. copia: colonne prese dal pezzo"""
    wp=salda(Ap[:,:3]);ep,lp=orlo(Tp,zp,wp);nx={};rap={}
    for a,b in lp[ep]:nx[wp[a]]=wp[b];rap.setdefault(wp[a],a);rap.setdefault(wp[b],b)
    st=next(iter(nx));g_=[st]
    while nx[g_[-1]]!=st:g_.append(nx[g_[-1]])
    assert len(g_)==len(nx),(len(g_),len(nx));G_=np.array([rap[i] for i in g_]);XP=Ap[G_][:,:3];m=len(G_)
    eb,lb=orlo(Tb,zb,salda(Ab[:,:3]));t=cKDTree(XP);d=t.query(Ab[np.unique(lb[eb])][:,:3])[0];print('  anello: pezzo',m,'punti, corpo',len(eb),'lati, scarto prima della cucitura mm',d.max().round(4)*1000)
    Ab=Ab.copy();su={};N=[];cop=set()
    for i in np.unique(lb[eb]):su[i]=t.query(Ab[i,:3])[1]
    R=[];via=set()
    for q,(a,b) in zip(eb,lb[eb]):
        c=Tb[q//3][(q%3+2)%3];i,j=su[a],su[b];n=(i-j)%m;via.add(q//3)          # il bordo del corpo gira al contrario di quello del pezzo
        if n>m/2:print('  lato rovesciato',i,j);n=0
        ids=[a]
        for k in range(1,n):x=Ab[a]*(1-k/n)+Ab[b]*k/n;x[copia]=Ap[G_[(i-k)%m]][copia];N.append(x);ids.append(len(Ab)+len(N)-1)
        ids.append(b);R+=[(ids[k],ids[k+1],c) for k in range(len(ids)-1) if n>0]
    for i,k in su.items():Ab[i][copia]=Ap[G_[k]][copia];Ab[i,copia]=Ap[G_[k],copia]
    Tb=np.r_[np.delete(Tb,list(via),0),np.array(R)];return np.r_[Ab,np.array(N).reshape(-1,Ab.shape[1])],Tb
# ---------------------------------------------------------------- pezzi approvati
idx={b:i for i,b in enumerate(B)}
def densi(e,ossa):
    w=np.zeros((len(e['POSITION']),nB))
    for c in range(4):
        for i in np.unique(e['JOINTS_0'][:,c]):
            k=e['JOINTS_0'][:,c]==i;n=ossa[i]
            if n in idx:w[k,idx[n]]+=e['WEIGHTS_0'][k,c]
            elif e['WEIGHTS_0'][k,c].max()>0:print('osso ignorato',n,e['WEIGHTS_0'][k,c].max())
    return w/w.sum(1)[:,None]
def vicini(x,campo,V0,k=6):
    d,i=cKDTree(V0).query(x,k=k);w=1/(d+1e-4)**2;w/=w.sum(1)[:,None];return np.einsum('nk,nk...->n...',w,campo[i])
T0=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]];V0=V.copy()
t=P['wren_testa']['parti'][0];Xt=inv(t['POSITION'])+TESTA;Nt=inv(t['NORMAL']);nf=list(t['forme']);ft=np.concatenate([np.concatenate([inv(t['forme'][k]['POSITION']),inv(t['forme'][k]['NORMAL'])],1) for k in nf],1)
pc=Piano((0,.030,1.552),(0,-.20,1));st=pc.q(Xt);Wt=densi(t,P['wren_testa']['ossa']);a=ls(st/.06)[:,None];Wt=Wt*a+vicini(Xt,W,V0)*(1-a);ft=ft*ls(st/.015)[:,None]
M=np.load('mano_T.npz');R_,t_=M['R'],M['t'];fn=u(G['polso']-G['gomito']);mani={}
for L,nome in(('L','wren_mano_sx'),('R','wren_mano_dx')):
    # la sinistra e' la destra allo specchio: la sua mappa era vuota sotto il bracciale
    e=dict(P['wren_mano_dx']['parti'][0]);ossa=P['wren_mano_dx']['ossa'];S=np.ones(3) if L=='L' else SX
    if L=='L':e['i']=e['i'][:,::-1];e['TANGENT']=e['TANGENT']*[1,1,1,-1];ossa=[b[:-1]+'L' if b.endswith('.R') else b for b in ossa]
    x=(inv(e['POSITION'])*SX)@R_.T+t_;no=(inv(e['NORMAL'])*SX)@R_.T;ta=(inv(e['TANGENT'][:,:3])*SX)@R_.T;x,no,ta=x*S,no*S,ta*S;n=fn*S;po=G['polso']*S
    pi=Piano(po-n*.045,-n);s=(x-po)@n;k=(np.abs(s+.045)<.004)&(np.linalg.norm(x-po,axis=1)<.1);pi.p=pi.p+(x[k].max(0)+x[k].min(0))/2-pi.p;pi.p-=((pi.p-po)@n+.045)*n
    w=densi(e,ossa);a=ls((s-.02)/.03)[:,None];w=w*a+vicini(x,W,V0)*(1-a);kk=vicini(x,K,V0)*(1-ls((s-.04)/.05))[:,None,None]
    mani[L]=dict(x=x,n=no,ta=np.c_[ta,e['TANGENT'][:,3:]],uv=e['TEXCOORD_0'],co=e['COLOR_0'],w=w,k=kk,i=e['i'],pi=pi,nome=nome)
# ---------------------------------------------------------------- il corpo raggiunge i pezzi
zona=(np.abs(V[:,0])<.19)&(V[:,2]>1.40)&(V[:,2]<1.60);print('collo');V=raggiungi(V,T0,zona,pc,Xt,t['i'],.032,.010)
for L,h in mani.items():
    s=1 if L=='L' else -1;pi=h['pi'];zona=(V[:,0]*s>.28)&(np.linalg.norm(V-pi.p,axis=1)<.14);print('polso',L);V=raggiungi(V,T0,zona,Piano(pi.p,-pi.n),h['x'],h['i'],.085)   # il piano guarda verso la mano, come quello del collo guarda la testa: altrimenti si allarga tutto l'avambraccio
# il corpo con la mappa: un punto per coppia (posizione, uv)
c=np.stack([F.ravel(),FT.ravel()],1);co,i=np.unique(c,axis=0,return_inverse=True);i=i.reshape(-1,4);Tb=np.r_[i[:,[0,1,2]],i[:,[0,2,3]]];v=co[:,0]
nk=len(NK);Ab=np.c_[V[v],W[v],K[v].reshape(len(v),-1),U[co[:,1]]];copia=np.arange(3+nB+nk*3)      # posizione, pesi, forme, uv
def chiudi(Ab,Tb,pi,X,nome,col):
    """toglie dal corpo la parte oltre il piano, taglia il pezzo e cuce"""
    global_s=-pi.q(Ab[:,:3]);loc=np.linalg.norm(Ab[:,:3]-pi.p,axis=1)
    return global_s,loc
# testa
At=np.c_[Xt,Wt,np.zeros((len(Xt),nk*3)),t['TEXCOORD_0'],Nt,inv(t['TANGENT'][:,:3]),t['TANGENT'][:,3:],ft];At,Tt,zt=taglia(At,t['i'],st)
Ab,Tb,zb=taglia(Ab,Tb,-pc.q(Ab[:,:3]));print('collo');Ab,Tb=cuci(Ab,Tb,zb,At,Tt,zt,copia)
for L,h in mani.items():
    pi=h['pi'];s=1 if L=='L' else -1;A=np.c_[h['x'],h['w'],h['k'].reshape(len(h['x']),-1),h['uv'],h['n'],h['ta'],h['co']];h['A'],h['T'],z=taglia(A,h['i'],-pi.q(h['x']))
    q=pi.q(Ab[:,:3]);q=np.where(Ab[:,0]*s>.28,q,1.);Ab,Tb,zb=taglia(Ab,Tb,q);print('polso',L);Ab,Tb=cuci(Ab,Tb,zb,h['A'],h['T'],z,copia)
# ---------------------------------------------------------------- normali di tutta la pelle insieme
tutti=[('corpo',Ab,Tb),('testa',At,Tt),('mano_L',mani['L']['A'],mani['L']['T']),('mano_R',mani['R']['A'],mani['R']['T'])];of=np.cumsum([0]+[len(a) for _,a,_ in tutti]);X=np.concatenate([a[:,:3] for _,a,_ in tutti]);TT=np.concatenate([t+o for (_,_,t),o in zip(tutti,of)]);sa=salda(X);ns=sa.max()+1
import scipy.sparse as sp
xs=np.zeros((ns,3));xs[sa]=X;vg=np.zeros(ns)            # vicino alle cuciture le normali si distendono, uguali sui due lati
for pi in [pc]+[h['pi'] for h in mani.values()]:
    loc=np.linalg.norm(xs-pi.p,axis=1)<.13;vg=np.maximum(vg,np.where(loc,1-ls((np.abs(pi.q(xs))-.003)/.012),0))
e_=np.unique(np.sort(np.concatenate([sa[TT][:,[0,1]],sa[TT][:,[1,2]],sa[TT][:,[2,0]]]),1),axis=0);AD=sp.coo_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(ns,ns)).tocsr();AD=sp.diags(1/np.maximum(np.asarray(AD.sum(1)).ravel(),1))@AD
solo=np.ones(ns,bool);solo[sa[of[1]:]]=False;rl=vg*solo     # le faccette strette accanto al bordo si allargano, il bordo resta fermo
for _ in range(6):xs=xs+(rl[:,None]*.5)*(AD@xs-xs)
X=xs[sa];Ab[:,:3]=X[:of[1]]
def normali(X):
    c=np.cross(X[TT[:,1]]-X[TT[:,0]],X[TT[:,2]]-X[TT[:,0]]);n=np.stack([np.bincount(sa[TT].ravel(),np.repeat(c[:,a],3),ns) for a in range(3)],1);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
    for _ in range(5):n=n+vg[:,None]*(AD@n-n)*.8
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12);return n[sa]
N0=normali(X);KK=np.concatenate([a[:,3+nB:3+nB+nk*3] for _,a,_ in tutti]).reshape(-1,nk,3)
e=np.sort(np.concatenate([sa[TT][:,[0,1]],sa[TT][:,[1,2]],sa[TT][:,[2,0]]]),1);_,c_=np.unique(e[e[:,0]!=e[:,1]],axis=0,return_counts=True);print('lati aperti in tutta la pelle',(c_==1).sum(),'(occhi, bocca e interni della testa compresi) lati con piu di 2 facce',(c_>2).sum())
# la normale di una forma e' quella giusta nella posa finita, riportata indietro attraverso le ossa: dove le ossa si mescolano molto
# (dietro l'ascella a braccia alte) quella calcolata a riposo, girata dal gioco, punterebbe altrove e lascerebbe segni scuri
WW=np.concatenate([a[:,3:3+nB] for _,a,_ in tutti]);NKn=np.zeros((len(X),nk,3));S3=np.diag(SX)
for j,k in enumerate(NK):
    if np.abs(KK[:,j]).max()==0:continue
    L=k[-1];Mo=fk(pose.di_forma(k[:-2]));A=np.tile(np.eye(3,4),(nB,1,1))
    for i,b in enumerate(B):
        if b[-2:]!='.'+L:continue
        q=Mo.get(b[:-1]+'L',Mo['DEF-hand.L'] if b.startswith(('DEF-f_','DEF-thumb')) else None)
        if q is not None:A[i]=np.c_[q] if L=='L' else np.c_[S3@q[0]@S3,S3@q[1]]
    c=np.flatnonzero(np.abs(KK[:,j]).max(1)>0);T_=np.einsum('vb,bij->vij',WW,A);n=normali(np.einsum('vij,vj->vi',T_[:,:,:3],X+KK[:,j])+T_[:,:,3]);r=np.linalg.solve(T_[c][:,:,:3],n[c][:,:,None])[:,:,0];NKn[c,j]=r/np.linalg.norm(r,axis=1)[:,None]-N0[c]
NKn[np.linalg.norm(NKn,axis=2)<1e-4]=0
o={'B':B,'NK':NK,'nf':nf}
for (nome,A,Ti),a,b in zip(tutti,of,of[1:]):
    d=dict(x=A[:,:3],w=A[:,3:3+nB],k=KK[a:b],kn=NKn[a:b],uv=A[:,3+nB+nk*3:][:,:2],n=N0[a:b],i=Ti);r=A[:,5+nB+nk*3:]
    if nome!='corpo':
        pi=pc if nome=='testa' else mani[nome[-1]]['pi'];s=np.abs(pi.q(d['x']));f=ls((s-.004)/.018)[:,None];m=r[:,:3]/np.linalg.norm(r[:,:3],axis=1)[:,None];m=m*f+d['n']*(1-f);d['n']=m/np.linalg.norm(m,axis=1)[:,None];tg=r[:,3:6]-(r[:,3:6]*d['n']).sum(1)[:,None]*d['n'];d['ta']=np.c_[tg/np.maximum(np.linalg.norm(tg,axis=1),1e-9)[:,None],np.sign(r[:,6:7])];d['altro']=r[:,7:]
    o[nome]=d;print(nome,'punti',len(A),'triangoli',len(Ti))
o['corpo']['normale_piano']=(pc.p,pc.n);o['piani']={'collo':(pc.p,pc.n),**{L:(h['pi'].p,h['pi'].n) for L,h in mani.items()}}
pickle.dump(o,open('cucito.pkl','wb'))
