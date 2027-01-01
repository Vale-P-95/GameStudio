"""pose intere calcolate come nel gioco: pose.py uscita nome..."""
import sys,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));import vedi;from ossa import *;import gioco
g=gioco.Gioco();un=lambda *a:{k:v for d in a for k,v in d.items()};ri={}
def avam(gr):return {'DEF-hand.L':rod(u(G['polso']-G['gomito']),np.radians(gr))}
# in piedi come nelle viste approvate: le mani scendono lungo l'avambraccio invece di aprirsi in fuori
IN_PIEDI={'DEF-hand.L':rod((0,1,0),np.radians(13)),'DEF-thumb.01.L':rod((0,1,0),np.radians(-18))}
P={'riposo':({},{}),'in_piedi':(IN_PIEDI,IN_PIEDI),'girato':(un(spalla(SPALLE['giu']),gomito(90),avam(75)),un(spalla(SPALLE['giu']),gomito(90),avam(-75))),'polsosu':(un(spalla(SPALLE['giu']),gomito(80),polso(60)),un(spalla(SPALLE['giu']),gomito(80),polso(-60))),'altopieg':(un(spalla(SPALLE['diag']),gomito(100)),un(spalla(SPALLE['avalto']),gomito(60))),
 'gomito45':(un(spalla(SPALLE['giu']),gomito(45)),un(spalla(SPALLE['giu']),gomito(20))),'gomito90':(un(spalla(SPALLE['giu']),gomito(90)),un(spalla(SPALLE['giu']),gomito(75))),'gomito130':(un(spalla(SPALLE['giu']),gomito(130)),un(spalla(SPALLE['giu']),gomito(105))),
 't':(spalla(SPALLE['t']),spalla(SPALLE['t'])),'alto':(spalla(SPALLE['alto']),spalla(SPALLE['alto'])),'avanti':(spalla(SPALLE['avanti']),spalla(SPALLE['avanti'])),'incrocio':(un(spalla(SPALLE['incrocio']),gomito(70)),un(spalla(SPALLE['dietro']),gomito(40))),
 'ginocchio90':(ginocchio(90),ginocchio(45)),'ginocchio130':(ginocchio(130),ginocchio(20)),
 'anca90':(un(anca(90),ginocchio(90)),{}),'accosciata':(un(anca(112,14),ginocchio(132)),un(anca(112,14),ginocchio(132))),'affondo':(un(anca(75),ginocchio(85)),un(anca(-22),ginocchio(30))),'apre':(anca(0,38),{})}
def di_forma(nome):
    """la posa in cui una forma correttiva vale per intero, dal suo nome zona_posa"""
    zo,no=str(nome).split('_',1)
    if zo=='spalla':return spalla(SPALLE[no])
    q=[float(a) for a in no.split('+')];return anca(*q) if zo=='anca' else {'gomito':gomito,'ginocchio':ginocchio,'polso':polso}[zo](q[0])
CAM={'braccio':[(0,0,.28,-.05,1.28,.62),(90,0,.28,-.12,1.28,.62),(-60,10,.28,-.10,1.28,.62),(150,10,.28,-.10,1.28,.62)],'vicino':[(90,0,.24,-.04,1.19,.34),(20,0,.24,-.04,1.19,.34),(-25,25,.24,-.04,1.19,.34),(165,5,.24,.0,1.19,.34)],'schiena':[(180,0,.2,0,1.5,.35),(140,20,.2,0,1.5,.35),(0,0,.2,0,1.5,.35),(60,0,.2,0,1.4,.35)],'mano':[(0,0,.32,-.28,1.2,.5),(90,0,.28,-.28,1.2,.5),(-90,0,.28,-.28,1.2,.5),(40,45,.3,-.28,1.2,.5)],'collo':[(0,0,.12,0,1.45,.45),(-40,15,.12,0,1.45,.45),(40,15,.12,0,1.45,.45),(180,0,.12,0,1.45,.45)],'gamba':[(0,0,.1,0,.62,.95),(90,0,.1,.08,.62,.95),(50,5,.1,0,.62,.95),(180,0,.1,0,.62,.95)],'corpo':[(0,0,0,0,.95,1.45),(35,5,0,0,.95,1.45),(90,0,0,0,.95,1.45),(180,0,0,0,.95,1.45)],'busto':[(0,0,0,0,1.38,1.3),(40,8,0,0,1.38,1.3),(90,0,0,0,1.38,1.3),(180,0,0,0,1.38,1.3)]}
if __name__=='__main__':
    cam=sys.argv[2];f=[];te=[];px=int(__import__('os').environ.get('PX',480))
    k=(g.V[:,2]<1.60);Ff=g.F[k[g.F].all(1)]
    for n in sys.argv[3:]:
        vedi.scena(g.posa(*P[n]),Ff,vc=np.load('colore.npy') if 'COL' in __import__('os').environ else None,sub=int('COL' in __import__('os').environ));f+=vedi.scatta(CAM[cam],f'/tmp/p{n}{cam}',px,px if cam!='corpo' else int(px*1.3),12);te+=[n]*4
    vedi.unisci(f,sys.argv[1],4,te)
