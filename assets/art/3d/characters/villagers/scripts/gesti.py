"""Gesti di lavoro scritti a mano sopra le pose della libreria: chiavi per mani e busto, IK a due ossa per braccia e gambe.
Spazio del manichino: Y su, fronte +Z, sinistra +X. Ogni gesto e' un ciclo chiuso."""
import numpy as np
from scipy.interpolate import PchipInterpolator,CubicSpline
import scheletro as S
O=S.OSSA.index; UP=np.array([0,1.,0]); U=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def rx(g): c,s=np.cos(np.radians(g)),np.sin(np.radians(g)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(g): c,s=np.cos(np.radians(g)),np.sin(np.radians(g)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(g): c,s=np.cos(np.radians(g)),np.sin(np.radians(g)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def chiavi(K,t,morbido=False):
    """K: {fase: valori}; interpolazione periodica"""
    k=sorted(K); x=np.array(k); y=np.array([np.atleast_1d(K[a]) for a in k],float)
    if morbido: return CubicSpline(np.r_[x,x[0]+1],np.r_[y,y[:1]],bc_type='periodic')((t-x[0])%1+x[0])
    X=np.r_[x[-2:]-1,x,x[:2]+1]; return PchipInterpolator(X,np.r_[y[-2:],y,y[:2]])(t)
class Posa:
    def __init__(s,Q,H,sposta=(0,0,0)): s.L=S.q2m(Q); s.T=S.RT.copy(); s.T[1]=H+s.L[0].T@np.asarray(sposta,float); s.calcola()      # l'osso radice e' ruotato: lo spostamento e' nel mondo
    def calcola(s): s.G,s.P=S.fk(s.L,s.T)
    def gira(s,o,R):
        """ruota un osso nello spazio del mondo"""
        i=O(o); p=S.PADRE[i]; s.L[i]=s.G[p].T@R@s.G[i]; s.calcola()
    def due(s,a,b,c,meta,polo,mano=None):
        """IK a due ossa: a->b->c raggiunge meta, il gomito va verso polo; mano = rotazione globale finale di c"""
        a,b,c=O(a),O(b),O(c); A,B,C=s.P[a],s.P[b],s.P[c]; Gc=s.G[c].copy() if mano is None else mano; l1,l2=np.linalg.norm(B-A),np.linalg.norm(C-B); d=meta-A; r=min(np.linalg.norm(d),(l1+l2)*.995); d=U(d); x=(l1*l1-l2*l2+r*r)/(2*r); h=np.sqrt(max(l1*l1-x*x,0)); p=np.asarray(polo,float); p=U(p-d*(p@d)); B2=A+d*x+p*h; C2=A+d*r
        s.L[a]=s.G[S.PADRE[a]].T@(S.ruota(B-A,B2-A)@s.G[a]); s.calcola(); s.L[b]=s.G[a].T@(S.ruota(s.P[c]-s.P[b],C2-s.P[b])@s.G[b]); s.calcola(); s.L[c]=s.G[b].T@Gc; s.calcola()
_t,_qs,_,_=S.clip('Idle_Staff_Loop'); _,_qt,_,_=S._clip0('Idle_Torch_Loop'); _GR=S.fk(S.q2m(_qs[0]),S.RT)[0]; _GT=S.fk(S.q2m(_qt[0]),S.RT)[0]
ASSI={'R':(_GR[O('DEF-hand.R')].T@UP,_GR[O('DEF-hand.R')].T@np.array([0,0,1.])),'L':(_GT[O('DEF-hand.L')].T@UP,_GT[O('DEF-hand.L')].T@np.array([0,0,1.]))}
DITO=[o for o in S.OSSA if 'f_' in o or 'thumb' in o]
def pugno(s,l):
    q=S.q2m((_qs if l=='R' else _qt)[0])
    for o in DITO:
        if o.endswith(l): s.L[O(o)]=q[O(o)]
    s.calcola()
def terna(a,b): a=U(a); b=np.asarray(b,float); b=U(b-a*(a@b)); return np.stack([a,b,np.cross(a,b)],1)
PRESA=np.array([0.,.085,0])                          # dal polso al centro del pugno, nell'osso della mano
def mano(s,l,punto,su,avanti,polo,libero=False):
    """porta il pugno a `punto` con l'attrezzo diretto `su` e il suo davanti verso `avanti`; libero: il polso segue l'avambraccio"""
    aT,aF=ASSI[l]; M=terna(su,avanti)@terna(aT,aF).T
    for _ in range(3 if libero else 1):
        w=punto-M@PRESA; s.due(f'DEF-upper_arm.{l}',f'DEF-forearm.{l}',f'DEF-hand.{l}',w,polo,M)
        if libero:
            f=U(s.P[O('DEF-hand.'+l)]-s.P[O('DEF-forearm.'+l)]); y=M@np.array([0,1.,0]); a=U(su); p=U(f-a*(f@a)); q=U(y-a*(y@a)); g=np.arctan2(np.cross(q,p)@a,q@p); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); M=(np.eye(3)+np.sin(g)*K+(1-np.cos(g))*K@K)@M
def piedi(s,rif,scarti=None):
    """i piedi restano dove li mette la posa di partenza, piu' lo scarto: niente scivolate"""
    for l in 'LR':
        i=O('DEF-foot.'+l); m=rif.P[i]+np.asarray((scarti or {}).get(l,(0,0,0)),float); s.due(f'DEF-thigh.{l}',f'DEF-shin.{l}',f'DEF-foot.{l}',m,np.array([.15 if l=='L' else -.15,0,1.]),rif.G[i])
def busto(s,avanti=0,giro=0,lato=0):
    for o,k in(('DEF-spine.001',.30),('DEF-spine.002',.35),('DEF-spine.003',.35)): s.gira(o,ry(giro*k)@rx(avanti*k)@rz(lato*k))
def sguardo(s,su=0,giro=0): s.gira('DEF-neck',ry(giro*.4)@rx(-su*.4)); s.gira('DEF-head',ry(giro*.6)@rx(-su*.6))
def base(nome): tt,Q,H,_=S.clip(nome); return Q[0],H[0]
# ---- i gesti: f(posa di base, fase) -> posa
def martella(t):
    Q,H=base('Idle_Loop'); rif=Posa(Q,H); y=chiavi({0.:[-.16,1.16,.46],.10:[-.17,1.23,.44],.22:[-.20,1.20,.45],.34:[-.24,1.29,.36],.56:[-.34,1.68,.08],.68:[-.35,1.72,.04],.80:[-.28,1.49,.30],.90:[-.17,1.17,.46]},t); d=chiavi({0.:[.12,.02,1],.10:[.10,.22,1],.22:[.08,.10,1],.34:[.05,.55,.9],.56:[.10,1,-.25],.68:[.12,1,-.55],.80:[.08,.75,.8],.90:[.12,-.02,1]},t)
    b=chiavi({0.:[13,-4,-.030],.22:[11,-6,-.026],.56:[1,-17,-.004],.68:[-1,-19,.000],.80:[7,-9,-.018],.90:[14,-3,-.032]},t); s=Posa(Q,H,np.array([0,b[2]-.055,-.02])); busto(s,b[0],b[1],0); sguardo(s,-20,-b[1]*.8); pugno(s,'R'); pugno(s,'L'); mano(s,'R',y,d,np.cross(np.array([-1.,0,0]),d),(-.85,-.55,-.25)); n=chiavi({0.:0,.06:.012,.14:0,.9:0},t)[0]; mano(s,'L',np.array([.16,1.13+n,.42]),(-.55,-.05,.85),(0,1,0),(.8,-.7,-.4),True); piedi(s,rif,dict(L=(.03,0,.14),R=(-.03,0,-.10))); return s
def sega(t):
    Q,H=base('Idle_Loop'); rif=Posa(Q,H); f=.5-.5*np.cos(2*np.pi*(t if t<.5 else t)); f=chiavi({0.:0,.42:1,.50:1,.92:0},t)[0]; z=.30+.24*f; w=np.sin(2*np.pi*t)*.010; s=Posa(Q,H,np.array([0,-.105-.012*np.sin(2*np.pi*t),-.055+.075*f])); busto(s,24+9*f,9-15*f,0); sguardo(s,6,-6+8*f); pugno(s,'R'); pugno(s,'L'); su=np.array([.0,1,.10]); mano(s,'R',np.array([-.13,.97+w-.02*f,z]),su,(0,-.10,1),(-.7,-.1,-.9)); mano(s,'L',np.array([-.115,.955+w-.02*f,z+.24]),(0,-.10,1),(0,-1,-.1),(.9,-.7,-.3)); piedi(s,rif,dict(L=(.02,0,.20),R=(-.05,0,-.17))); return s
def gira(t):
    Q,H=base('Idle_Loop'); rif=Posa(Q,H); a=2*np.pi*t; m=np.array([-.05+.085*np.cos(a),1.10+.012*np.sin(a*2),.40+.065*np.sin(a)]); perno=np.array([-.03,.62,.46]); su=U(m-perno); s=Posa(Q,H,np.array([.014*np.cos(a),-.045,.010*np.sin(a)])); busto(s,13+3.5*np.sin(a),5*np.cos(a),1.5*np.cos(a)); sguardo(s,-15,-4*np.cos(a)); pugno(s,'R'); pugno(s,'L'); mano(s,'R',m,su,(0,0,1),(-.9,-.5,-.4),True); mano(s,'L',m-su*.17+np.array([.004,0,-.004]),su,(0,0,1),(.9,-.6,-.4),True); piedi(s,rif,dict(L=(.02,0,.09),R=(-.02,0,-.05))); return s
def intaglia(t):
    Q,H=base('Sitting_Idle_Loop'); rif=Posa(Q,H); hy=rif.P[O('DEF-hips')]; passo=3; u=(t*passo)%1; k=int(t*passo)%passo; f=chiavi({0.:0,.16:0,.50:1,.62:1},u)[0]; al=np.sin(np.pi*np.clip((u-.55)/.42,0,1))*.020; g=chiavi({0.:0,.33:1,.66:-.6},t,True)[0]
    s=Posa(Q,H); busto(s,11+1.5*f,2*g,0); sguardo(s,-20,-3*g); pugno(s,'R'); pugno(s,'L'); c=hy+np.array([.085,.235+.004*g,.27]); st=U(np.array([-.30,.16+.04*g,.92])); mano(s,'L',c,st,(0,1,0),(.95,-.5,-.3),True); b=c+st*(.105+.10*f)+np.array([-.075,.028+al,-.010]); mano(s,'R',b,U((.86,-.10,.42)),(0,-.55,.85),(-.95,-.5,-.35),True); return s
GESTI=dict(Hammer_Loop=(martella,1.5),Saw_Loop=(sega,1.7),Stir_Loop=(gira,2.8),Sitting_Whittle_Loop=(intaglia,4.2))
def clip(nome,fps=30):
    f,dur=GESTI[nome]; n=int(round(dur*fps))+1; tt=np.linspace(0,dur,n); Q=np.zeros((n,len(S.OSSA),4)); H=np.zeros((n,3))
    for i in range(n): s=f((i/(n-1))%1); Q[i]=S.m2q(s.L); H[i]=s.T[1]
    return tt,Q,H,np.zeros((n,3))
_c1=S.clip
def _clip(nome,fps=30): return clip(nome,fps) if nome in GESTI else _c1(nome,fps)
S.clip=_clip
