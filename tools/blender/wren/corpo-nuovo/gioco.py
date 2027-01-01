"""Il corpo come lo calcola il gioco: 4 ossa per vertice, ossa d'aiuto e forme correttive legate all'angolo. Nessuna simulazione qui."""
import numpy as np;from ossa import *
SX=np.diag([-1.,1,1])
def dist(a,b):return np.arccos(np.clip(a@b.T,-1,1))
class Gioco:
    def __init__(s,f='corpo.npz'):
        z=np.load(f,allow_pickle=True);s.V,s.F,s.W,s.B,s.mi=z['V'],z['F'],z['W'],[str(b) for b in z['B']],z['mi'];s.K={k:z['K_'+k] for k in z['nomi']};s.R={k[2:]:z[k] for k in z.files if k.startswith('R_')};s.Vh=np.c_[s.V,np.ones(len(s.V))]
    def attiva(s,p):
        """pesi delle correzioni del lato sinistro per una posa"""
        o={}
        for zo,b in(('gomito','DEF-forearm.L'),('ginocchio','DEF-shin.L')):
            ang=np.array([float(k.split('_')[1]) for k in s.K if k.startswith(zo+'_')]);ks=[k for k in s.K if k.startswith(zo+'_')];i=np.argsort(ang);a=np.r_[0,ang[i]];y=u(G['polso']-G['gomito']) if zo=='gomito' else u(G['caviglia']-G['ginocchio'])
            g=np.degrees(asse_ang(scomponi(p.get(b,np.eye(3)),y)[0])[1]);ax=asse_ang(scomponi(p.get(b,np.eye(3)),y)[0])[0];ref=J0['gomito_asse'] if zo=='gomito' else X_;g*=ax@ref
            for j,q in enumerate(i):o[ks[q]]=float(np.interp(g,a,np.eye(len(a))[j+1]))
        for zo,b,y in(('spalla','DEF-upper_arm.L',A1),('anca','DEF-thigh.L',u(G['ginocchio']-G['anca'])),('polso','DEF-hand.L',u(MAN['f_middle'][0]-G['polso']))):
            ks=[k for k in s.K if k.startswith(zo+'_')];d=p.get(b,np.eye(3))@y
            if zo=='spalla':d=p.get('DEF-shoulder.L',np.eye(3))@d
            c=s.R[zo+'_c'];ph=dist(d[None],c)[0];w=s.R[zo+'_i']@ph;
            for k,x in zip(ks,w[1:]):o[k]=float(np.clip(x,-.2,1.15))
        return o
    def posa(s,pL={},pR={},centro={},corr=True):
        """pose sinistra e destra (la destra scritta come fosse la sinistra)"""
        M={b:m for b,m in fk({**centro,**pL}).items()};sp={k:SX@v@SX for k,v in centro.items()};Mr={b:(SX@R@SX,SX@t) for b,(R,t) in fk({**sp,**pR}).items()}
        A=np.tile(np.eye(3,4),(len(s.B),1,1))
        for i,b in enumerate(s.B):
            q=None
            if b.endswith('.R'):q=Mr.get(b[:-1]+'L',Mr['DEF-hand.L'] if b.startswith(('DEF-f_','DEF-thumb')) else None)
            else:q=M.get(b,M['DEF-hand.L'] if b.startswith(('DEF-f_','DEF-thumb')) else None)
            A[i]=np.c_[q[0],q[1]]
        X=s.V.copy()
        if corr:
            for k,w in s.attiva(pL).items():X+=w*s.K[k]
            de=np.zeros_like(X)
            for k,w in s.attiva(pR).items():de+=w*s.K[k]
            X+=de[s.mi]*[-1,1,1]
        return np.einsum('vb,bij,vj->vi',s.W,A,np.c_[X,np.ones(len(X))],optimize=True)
