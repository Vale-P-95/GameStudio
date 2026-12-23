"""controllo dei gesti: rotazione massima fra due fotogrammi, chiusura del ciclo, piedi fermi"""
import sys; sys.path[:0]=['/home/user/work','/home/user/work/s']
import gesti,numpy as np
for n in gesti.GESTI:
    tt,Q,H,_=gesti.clip(n); d=np.abs((Q[1:]*Q[:-1]).sum(2)).clip(0,1); a=np.degrees(2*np.arccos(d)); i=np.unravel_index(a.argmax(),a.shape)
    P=np.array([gesti.S.fk(gesti.S.q2m(Q[k]),np.where(np.arange(53)[:,None]==1,H[k],gesti.S.RT))[1] for k in range(len(tt))])
    print(n,'gradi/fot',a.max().round(1),'fot',i[0],gesti.S.OSSA[i[1]],'piedi mm',[(np.ptp(P[:,gesti.O('DEF-foot.'+l)],0)*1e3).round(1).max() for l in 'LR'])
