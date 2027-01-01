"""Scheletro con i nomi DEF- del gioco, in coordinate del corpo nuovo. Rotazioni in assi del mondo a riposo."""
import numpy as np
from carne import rod
J0=dict(np.load('giunture0.npz'));u=lambda a:np.asarray(a,float)/np.linalg.norm(a)
G={"bacino":(0,.035,.985),"vita":(0,.040,1.065),"torace":(0,.050,1.170),"petto":(0,.062,1.300),"collo":(0,.062,1.490),"testa":(0,.040,1.590),"cima":(0,.040,1.775),
 "clavicola":(.022,.020,1.462),"spalla":(.195,.050,1.418),"gomito":tuple(J0['gomito']),"polso":tuple(J0['polso']),"anca":(.092,.018,.930),"ginocchio":tuple(J0['ginocchio']),"caviglia":tuple(J0['caviglia']),"avampiede":(.158,-.100,.022),"punta_piede":(.165,-.170,.018)}
G={k:np.array(v,float) for k,v in G.items()}
TR={'shoulder':('clavicola','spalla'),'upper_arm':('spalla','gomito'),'forearm':('gomito','polso'),'thigh':('anca','ginocchio'),'shin':('ginocchio','caviglia'),'foot':('caviglia','avampiede'),'toe':('avampiede','punta_piede')}
PA={'DEF-hips':None,'DEF-spine.001':'DEF-hips','DEF-spine.002':'DEF-spine.001','DEF-spine.003':'DEF-spine.002','DEF-neck':'DEF-spine.003','DEF-head':'DEF-neck','DEF-shoulder.L':'DEF-spine.003','DEF-upper_arm.L':'DEF-shoulder.L','DEF-forearm.L':'DEF-upper_arm.L','DEF-hand.L':'DEF-forearm.L','DEF-thigh.L':'DEF-hips','DEF-shin.L':'DEF-thigh.L','DEF-foot.L':'DEF-shin.L','DEF-toe.L':'DEF-foot.L'}
TE={'DEF-hips':'bacino','DEF-spine.001':'vita','DEF-spine.002':'torace','DEF-spine.003':'petto','DEF-neck':'collo','DEF-head':'testa','DEF-shoulder.L':'clavicola','DEF-upper_arm.L':'spalla','DEF-forearm.L':'gomito','DEF-hand.L':'polso','DEF-thigh.L':'anca','DEF-shin.L':'ginocchio','DEF-foot.L':'caviglia','DEF-toe.L':'avampiede'}
SPINTA={'elbow':.006,'knee':-.014,'deltoid':.006,'glute':.012}
def asse_ang(R):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1));
    if a<1e-7:return np.array([1.,0,0]),0.
    w=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);return w/np.linalg.norm(w),a
def fra(a,b):  # giro minimo da a verso b
    a,b=u(a),u(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-9 else rod(c/s,np.arctan2(s,a@b))
def scomponi(R,y):  # R = oscillazione @ torsione(y)
    S=fra(y,R@y);t,a=asse_ang(S.T@R);return S,a*np.sign(t@y)
def fk(pose):
    """pose: osso -> rotazione 3x3 (assi a riposo). Ritorna osso -> (R, t): x = R x0 + t, aiuti compresi"""
    M={}
    for b,p in PA.items():
        h=G[TE[b]];r=pose.get(b,np.eye(3));Rp,tp=M[p] if p else (np.eye(3),np.zeros(3));R=Rp@r;M[b]=(R,Rp@h+tp-R@h)
    D=dict(M);L='L'
    for osso,dopo in(('upper_arm','forearm'),('forearm','hand'),('thigh','shin'),('shin','foot')):
        rad=osso in('upper_arm','thigh');a,b=[G[k] for k in TR[osso]];y=u(b-a);q=pose.get(f'DEF-{osso if rad else dopo}.L',np.eye(3))
        ym=y if rad else u(MAN['f_middle'][0]-G['polso']) if dopo=='hand' else u(G['avampiede']-G['caviglia'])   # il gioco misura il giro sull'asse dell'osso che comanda
        g=scomponi(q,ym)[1];Rc,tc=M[f'DEF-{osso}.L']
        for n in(1,2,3):r=rod(y,g*(-(4-n)/3 if rad else n/3));h=a+(b-a)*(n-1)/3;D[f'DEF-{osso}.tw{n}.L']=(Rc@r,Rc@h+tc-Rc@r@h)
    for nome,osso in(('elbow','forearm'),('knee','shin'),('deltoid','upper_arm'),('glute','thigh')):
        a,b=[G[k] for k in TR[osso]];y=u(b-a);S,_=scomponi(pose.get(f'DEF-{osso}.L',np.eye(3)),y);ax,g=asse_ang(S);p=PA[f'DEF-{osso}.L'];Rp,tp=M[p];r=rod(ax,g/2);f=(r@np.cross(ax,y))*-SPINTA[nome]*(1-np.cos(g));D[f'DEF-{nome}.L']=(Rp@r,Rp@(a+f)+tp-Rp@r@a)
    return D
# ------------------------------------------------------------------ pose
A1=u(G['gomito']-G['spalla']);X_=np.array([1.,0,0])
def spalla(d,giro=0.):
    """braccio nella direzione d; la clavicola accompagna (ritmo di scapola e omero)"""
    d=u(d);e=np.degrees(np.arccos(np.clip(-d[2],-1,1)));su=np.radians(max(0,e-32)*.27);av=np.radians(18*max(0,-d[1])*min(1,e/80)-8*max(0,d[1]));c=rod((0,0,1),-av)@rod((0,1,0),-su)
    return {'DEF-shoulder.L':c,'DEF-upper_arm.L':fra(A1,c.T@d)@rod(A1,np.radians(giro))}
def gomito(g):return {'DEF-forearm.L':rod(J0['gomito_asse'],np.radians(g))}
def ginocchio(g):return {'DEF-shin.L':rod(X_,np.radians(g))}
def anca(f,ab=0.):return {'DEF-thigh.L':rod((0,1,0),-np.radians(ab))@rod(X_,-np.radians(f))}
def polso(f):  # + verso il dorso, - verso il palmo
    return {'DEF-hand.L':rod(PAL,np.radians(f))}
import os
_p=np.load('mano_ossa.npz');MAN={k:_p[k] for k in _p.files};PAL=u(MAN['f_index'][0]-MAN['f_pinky'][0]);PAL=u(PAL-u(MAN['f_middle'][0]-G['polso'])*(PAL@u(MAN['f_middle'][0]-G['polso'])))  # + = verso il dorso
SPALLE={'giu':(.10,.03,-1),'t':(1,.05,-.03),'diag':(.72,0,.69),'alto':(.22,-.05,1),'avanti':(.12,-1,0),'avalto':(.15,-.72,.7),'dietro':(.28,.62,-.73),'incrocio':(-.55,-.82,-.1),'avlato':(.72,-.70,0)}
