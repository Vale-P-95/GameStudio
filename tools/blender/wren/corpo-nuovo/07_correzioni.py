"""Forme correttive: quello che le 4 ossa non sanno fare. Tenute da parte alcune pose per controllare gli angoli mai visti."""
import sys,numpy as np,glob,scipy.sparse as sp;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from ossa import *;from maglia import *;import gioco,forma_gomito as FG
z=np.load('vol.npz');V,F=z['v'],z['f'];q=np.load('pesi.npz');W=q['W'];q_mi=q['mi'];B=[str(b) for b in q['B']];n=len(V);L=sp.identity(n)-lap(F,n)
CH={'gomito':['60','90','115','140'],'ginocchio':['60','90','120','145'],'polso':['65','-65'],'spalla':list(SPALLE),'anca':['45+0','90+0','115+0','0+40','-25+0','60+35']}
def posa(zo,no):
    if zo=='spalla':return spalla(SPALLE[no])
    q=[float(a) for a in no.split('+')];return anca(*q) if zo=='anca' else {'gomito':gomito,'ginocchio':ginocchio,'polso':polso}[zo](q[0])
def leggi(zo,no):
    a=np.load(f'sim/{zo}_{no}.npz' if __import__('os').path.exists(f'sim/{zo}_{no}.npz') else f'sim/{zo}_{no.split("+")[0]}.npz');return a['vi'],a['d']
import sagoma_t as ST
def ascella(y,vi):
    """con il braccio a 90 gradi alto e basso della sagoma vanno dove sono nella tavola approvata (serie T)"""
    M=fk(posa('spalla','t'))['DEF-upper_arm.L'];Y=V.copy();k=(V[:,0]>.24)&(V[:,2]<1.5)&(((V-G['gomito'])@A1)>-.05);Y[k]=V[k]@M[0].T+M[1];Y[vi]=y;Fl=F[(V[F][:,:,0]>-.001).all(1)];Fd=np.r_[Fl,Fl+n];v=ST.viste();e=v-v[:,:1]*0;y0=y.copy()
    for _ in range(3):
        m=ST.modello(np.r_[Y,Y*[-1,1,1]],Fd);D=v-m;xs=ST.xs/1000;sf=np.interp(xs,[.15,.18,.34,.42],[0,1,1,0]);x,zz=Y[vi,0],Y[vi,2]*1000
        from scipy.ndimage import gaussian_filter1d as gf
        al,ba=[np.interp(x,xs,gf(D[:,i]*sf,.7),left=0,right=0) for i in(0,1)];zt,zb=np.interp(x,xs,m[:,0]),np.interp(x,xs,m[:,1]);t=np.clip((zz-zb)/np.maximum(zt-zb,1),0,1);d=np.zeros(n);d[vi]=(ba*(1-t)+al*t)/1000
        for _ in range(12):d=L@d
        Y[vi,2]+=d[vi]
    print('sagoma T, scarto mm alto/basso dopo',(v-ST.modello(np.r_[Y,Y*[-1,1,1]],Fd))[:10].round(0).tolist());return Y[vi]
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
STRETTO={'60':.08,'90':.21,'115':.26,'140':.26};GONFIO={'60':.0045,'90':.0095,'115':.0125,'140':.0135}
def punta(y,vi,no):
    """oltre i 60 gradi la carne simulata resta larga come l'avambraccio anche sulla punta: qui la punta si stringe fra i due epicondili e si arrotonda"""
    E,lat=G['gomito'],J0['gomito_asse'];a2=fk(posa('gomito',no))['DEF-forearm.L'][0]@u(G['polso']-E);o=u(u(E-G['spalla'])-a2);Y=V.copy();M=fk(posa('gomito',no));f=(W[:,[i for i,b in enumerate(B) if b.startswith(('DEF-forearm','DEF-hand','DEF-f_','DEF-thumb')) and b.endswith('.L')]].sum(1)>.5);Y[f]=Y[f]@M['DEF-forearm.L'][0].T+M['DEF-forearm.L'][1];Y[vi]=y
    s=(y-E)@o;t=(y-E)@lat;q=np.linalg.norm(y-E,axis=1);vic=1-ls((q-.065)/.065);c=(t[(s>.01)&(vic>.5)].max()+t[(s>.01)&(vic>.5)].min())/2
    Y[vi]-=((t-c)*STRETTO[no]*ls((s+.070)/.075)*vic)[:,None]*lat
    a=np.zeros(n);a[vi]=ls((s+.005)/.025)*vic*min(1,(float(no)-45)/45)
    for _ in range(3):a=L@a
    for _ in range(22):Y=Y+.6*a[:,None]*(L@Y-Y)
    Y[vi]+=(ls((s+.005)/.03)*vic*.0035*min(1,(float(no)-45)/45))[:,None]*o   # la lisciatura accorcia la punta: si rimette
    if float(no)<90:return Y[vi]
    Y[vi]=FG.tonda(Y[vi],E,o,lat,{'90':.9}.get(no,1.))
    for _ in range(6):Y=Y+.5*a[:,None]*(L@Y-Y)
    return Y[vi]
def bicipite(no):
    """il muscolo si accorcia e si gonfia davanti, il tricipite si stende appena"""
    S,E=G['spalla'],G['gomito'];l=np.linalg.norm(E-S);t=(V-S)@A1/l;r=V-S-((V-S)@A1)[:,None]*A1;r/=np.maximum(np.linalg.norm(r,axis=1)[:,None],1e-6);av=J0['gomito_avanti'];av=u(av-A1*(av@A1));c=r@av;k=GONFIO[no];ce=.60-.05*float(no)/140
    br=ls(W[:,[i for i,b in enumerate(B) if b.startswith(('DEF-upper_arm','DEF-elbow','DEF-deltoid','DEF-forearm')) and b.endswith('.L')]].sum(1)*1.3-.3);g=np.exp(-((t-ce)/np.where(t<ce,.17,.14))**2)*br*(V[:,0]>.15)
    d=(k*np.clip(c+.25,0,1.25)**1.5/1.4*g-.0012*np.clip(-c,0,1)*g)[:,None]*norm(V,F)
    # anche i flessori dell'avambraccio, appena sotto la piega
    C=G['polso'];a2=u(C-E);t2=((V-E)@a2)/np.linalg.norm(C-E);r=V-E-((V-E)@a2)[:,None]*a2;r/=np.maximum(np.linalg.norm(r,axis=1)[:,None],1e-6);fa=ls(W[:,[i for i,b in enumerate(B) if b.startswith(('DEF-forearm','DEF-elbow')) and b.endswith('.L')]].sum(1))
    d+=(k*.28*np.clip(r@J0['gomito_avanti'],0,1)*np.exp(-((t2-.26)/.13)**2)*fa)[:,None]*norm(V,F)
    for _ in range(3):d=L@d
    return d
QUOTA={'avlato':.9,'diag':.8,'avalto':.65,'avanti':.65,'alto':.5,'incrocio':.3}
K={};R={}
for zo,l in CH.items():
    for no in l:
        vi,y=leggi(zo,no);y=punta(y,vi,no) if zo=='gomito' else y;M=fk(posa(zo,no));A=np.array([np.c_[M[b]] if b in M else (np.c_[M['DEF-hand.L']] if b.startswith(('DEF-f_','DEF-thumb')) and b.endswith('.L') else np.eye(3,4)) for b in B])
        T=np.einsum('vb,bij->vij',W[vi],A);x=np.linalg.solve(T[:,:,:3],(y-T[:,:,3])[:,:,None])[:,:,0];d=np.zeros((n,3));d[vi]=x-V[vi]
        # al bordo della zona la correzione sfuma
        m=np.zeros(n);m[vi]=1;f=m.copy()
        for _ in range(10):f=np.minimum(L@f,m)
        d*=(np.clip((f-.5)/.5,0,1)**.5)[:,None]
        for _ in range(12 if zo=='spalla' else 3):d=d*.4+.6*(L@d)
        if zo=='gomito':d+=bicipite(no)
        d[np.linalg.norm(d,axis=1)<2e-5]=0;K[f'{zo}_{no}']=d
    if zo=='spalla':
        vi,y=leggi(zo,'t');y2=ascella(y,vi);M=fk(posa(zo,'t'));A=np.array([np.c_[M[b]] if b in M else np.eye(3,4) for b in B]);T=np.einsum('vb,bij->vij',W[vi],A);E_=np.zeros((n,3));E_[vi]=np.linalg.solve(T[:,:,:3],(y2-y)[:,:,None])[:,:,0]
        K['spalla_t']=K['spalla_t']+E_
        for k_,q_ in QUOTA.items():K['spalla_'+k_]=K['spalla_'+k_]+E_*q_
    if zo=='spalla':
        # dove la pelle si ammucchia o si increspa piu' che a riposo, si distende nella posa stessa
        ar=lambda Y:np.linalg.norm(np.cross(Y[F[:,2]]-Y[F[:,0]],Y[F[:,3]]-Y[F[:,1]]),axis=1)
        Af=sp.csr_matrix((np.ones(F.size),(F.ravel(),np.repeat(np.arange(len(F)),4))),(n,len(F)));nf=np.asarray(Af.sum(1)).ravel();r0=np.linalg.norm(lap(F,n)@V,axis=1)
        for no in l:
            M=fk(posa(zo,no));A=np.array([np.c_[M[b]] if b in M else (np.c_[M['DEF-hand.L']] if b.startswith(('DEF-f_','DEF-thumb')) and b.endswith('.L') else np.eye(3,4)) for b in B]);T=np.einsum('vb,bij->vij',W,A);k_='spalla_'+no;Y=np.einsum('vij,vj->vi',T[:,:,:3],V+K[k_])+T[:,:,3]
            for _ in range(2):
                q_=Af@(ar(Y)/ar(V))/nf;r=np.linalg.norm(Y-L@Y,axis=1);a_=((q_<.55)|(r>1.5*r0+.0004)).astype(float)*(V[:,0]>.01)*(np.linalg.norm(K[k_],axis=1)>1e-5)*(V[:,2]<1.5)
                for _ in range(5):a_=np.maximum(L@a_,a_*.9)
                a_=np.clip(a_*1.6,0,1)[:,None]
                for _ in range(14):d_=L@Y-Y;Y=Y+.55*a_*d_;Y=Y-.57*a_*(L@Y-Y)*.93
            print(no,'vertici distesi',int((a_>.3).sum()));K[k_]=np.linalg.solve(T[:,:,:3],(Y-T[:,:,3])[:,:,None])[:,:,0]-V
            K[k_][np.linalg.norm(K[k_],axis=1)<2e-5]=0
    if zo in('spalla','anca','polso'):
        b,y={'spalla':('DEF-upper_arm.L',A1),'anca':('DEF-thigh.L',u(G['ginocchio']-G['anca'])),'polso':('DEF-hand.L',u(MAN['f_middle'][0]-G['polso']))}[zo];c=[y]
        for no in l:p=posa(zo,no);d=p[b]@y;c.append(p['DEF-shoulder.L']@d if zo=='spalla' else d)
        c=np.array(c);R[zo+'_c']=c;R[zo+'_i']=np.linalg.inv(gioco.dist(c,c)).T
V0=V;V=V+norm(V,F)*np.load('rilievo.npz')['r'][:,None]   # le correzioni valgono uguali: si sommano al corpo a riposo
V=V+FG.riposo(V,W[:,[i for i,b in enumerate(B) if b.startswith(('DEF-upper_arm','DEF-elbow','DEF-forearm','DEF-deltoid')) and b.endswith('.L')]].sum(1),q_mi)
np.savez('corpo.npz',V=V,F=F,W=W,B=q['B'],mi=q['mi'],nomi=np.array(list(K)),**{'K_'+k:v for k,v in K.items()},**{'R_'+k:v for k,v in R.items()})
g=gioco.Gioco();Nn=lambda Y:norm(Y,F)
for f in sorted(glob.glob('sim/*.npz')):
    zo,no=f[4:-4].split('_');vi,y=leggi(zo,no);p=posa(zo,no);r=[];g.V=V0
    for c in(0,1):Y=g.posa(p,corr=c);Yt=Y.copy();Yt[vi]=y;e=np.abs(((Y-Yt)*Nn(Yt)).sum(1))[vi]*1000;r.append((np.percentile(e,95).round(1),e.max().round(1)))
    print('   ' if zo+'_'+no in K or zo+'_'+no+'+0' in K else 'NUOVA',zo,no,'scarto sulla pelle mm 95%/max: solo ossa',*r[0],'| con correzioni',*r[1])
