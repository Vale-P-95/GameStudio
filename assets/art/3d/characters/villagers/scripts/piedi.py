"""scivolamento dei piedi nella camminata: velocita' del piede in appoggio, manichino e figure"""
from scheletro import *; import pickle,glob
def misura(BR,BT,nome):
    T=riposo(BR,BT); sc=rapporto(BT); tt,Q,H,_=clip(nome,60); h=1; A=[]
    for k in range(len(tt)):
        t=T.copy(); t[h]=H[k]*sc; GR,GT=fk(q2m(Q[k]),t); A.append([GT[OSSA.index('DEF-toe.'+l)] for l in 'LR']+[GT[OSSA.index('DEF-foot.'+l)] for l in 'LR'])
    A=np.array(A); dt=tt[1]; vel=[];slip=[];alt=[]
    for i in(0,1):
        y=A[:-1,i,1]; v=np.diff(A[:,i,2])/dt; med=np.median(v[(y<y.min()+.006*sc)&(v<0)]); vel.append(med); alt.append(y.min()); ok=abs(v-med)<.12*abs(med); n=len(ok); k0=int(np.argmin(abs(v-med)+9*(y>y.min()+.01*sc))); a=b=k0
        while ok[(a-1)%n] and b-a<n: a-=1
        while ok[(b+1)%n] and b-a<n: b+=1
        d=np.cumsum((v[np.arange(a,b+1)%n]-med)*dt); slip.append(np.ptp(d)); 
    return sc,-np.mean(vel),max(slip),min(alt)
if __name__=='__main__':
    print('manichino %.3f vel %.3f m/s scarto %.1f mm punta min %.3f'%(lambda r:(r[0],r[1],r[2]*1e3,r[3]))(misura(MR,MT,'Walk_Loop')))
    for f in sorted(glob.glob(W+'fig/*.pkl')):
        d=pickle.load(open(f,'rb')); 
        if 'lod' in f: continue
        BR,BT,_=lega(d['R']); r=misura(BR,BT,'Walk_Loop'); print('%-13s scala %.3f vel %.3f (attesa %.3f) scarto %.1f mm quota punta %.3f'%(d['nome'],r[0],r[1],r[0]*misura(MR,MT,'Walk_Loop')[1],r[2]*1e3,r[3]))

        # suola: quota minima dei vertici dei piedi lungo la camminata e da fermi
        w=d['W']; q=sum(w[:,OSSA.index(o)] for o in('DEF-foot.L','DEF-toe.L','DEF-foot.R','DEF-toe.R'))>.6; T=riposo(BR,BT); R=[]
        for nm in('Idle_Loop','Walk_Loop','Sitting_Idle_Loop'):
            tt,Q,H,_=clip(nm,30); R.append([posa(Q[k],H[k],BR,BT,T,r[0],w[q],d['P'][q])[0][:,2].min() for k in range(0,len(tt),2 if nm=='Walk_Loop' else 12)])
        print('    suola (mm) ferma %.0f  camminata da %.0f a %.0f  seduta %.0f'%(np.median(R[0])*1e3,min(R[1])*1e3,max(R[1])*1e3,np.median(R[2])*1e3))
