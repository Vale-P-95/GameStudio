"""Mette stivali, bracciale e cintura addosso a Wren: pesi, forme correttive, texture e modello. Dalla cartella di lavoro:
monta.py prepara  -> ve/accessori.pkl e texture/stivali_*, accessori_*
monta.py unisci <personaggio.glb> <uscita.glb> [leggero]  -> aggiunge i pezzi, accorcia i calzoni dentro lo stivale, toglie i piedi"""
from pezze import *;from scipy.spatial.transform import Rotation as Ro;import pickle,json,glb;from base import *;from capo import Capo,sotto;import pose
FILO=[150,112,72]
col1=lambda b:B.index(b)
def vicino(x,k=40,ok=None):
    """pesi del corpo nei punti vicini, mediati"""
    i_=iu if ok is None else iu[ok[iu]];d,i=cKDTree(V[i_]).query(x,k=k);w=np.exp(-(d/.012)**2)+1e-9;w/=w.sum(1)[:,None];return np.einsum('ij,ijk->ik',w,g.W[i_[i]])
def solo(W,nomi):
    k=np.zeros(W.shape[1],bool);k[[col1(n) for n in nomi]]=1;W=W*k;W[:,col1(nomi[0])]+=1e-6;return W/np.maximum(W.sum(1)[:,None],1e-9)
def pesi_stivale(m):
    import stivale;x=m['x'];n=len(x);W=np.zeros((n,len(B)));gam=solo(vicino(x*[1,1,0]+np.c_[np.zeros((n,2)),np.clip(x[:,2],.16,.44)],ok=V[:,0]>0),['DEF-shin.L','DEF-shin.tw1.L','DEF-shin.tw2.L','DEF-shin.tw3.L']);y,z=x[:,1],x[:,2]
    a=ls((z-.070)/.135);W=gam*a[:,None];W[:,col1('DEF-foot.L')]+=1-a;t=ls((-y+.0-.072-.25*np.maximum(z-.02,0))/.055)*(z<.12);W[:,col1('DEF-toe.L')]+=W[:,col1('DEF-foot.L')]*t;W[:,col1('DEF-foot.L')]*=1-t;return W
def specchia_pesi(W):
    o=np.zeros_like(W)
    for i,b in enumerate(B):o[:,B.index(b[:-1]+'R') if b.endswith('.L') else i]+=W[:,i]
    return o
def quattro_w(W):o=np.argsort(-W,1)[:,4:];W=W.copy();np.put_along_axis(W,o,0,1);return W/W.sum(1)[:,None]
def prepara(tex=True):
    import stivale,bracciale,cintura as ci
    fs=Foglio('stivali',stivale.pezze());fa=Foglio('accessori',bracciale.pezze()+ci.pezze());ms=fs.maglia()['stivali'];ma=fa.maglia();o={}
    ms['w']=quattro_w(pesi_stivale(ms));o['stivale_sx']=ms;s=dict(ms);s['x']=ms['x']*[-1,1,1];s['n']=ms['n']*[-1,1,1];s['ta']=ms['ta']*[-1,1,1,-1];s['i']=ms['i'][:,::-1];s['w']=specchia_pesi(ms['w']);o['stivale_dx']=s
    b=ma['bracciale'];br=[q for q in B if q.startswith('DEF-forearm') and q.endswith('.L')];b['w']=quattro_w(solo(vicino(b['x'],60,ok=V[:,0]>0),br));o['bracciale']=b
    # cintura: un anello di pesi lisci presi dal farsetto; cio' che pende segue un punto solo e resta rigido
    c=Capo('farsetto');ss=np.linspace(0,ci.LC,241)[:-1];P=ci.q(ss,0*ss,0*ss);d,i0_=cKDTree(c.X).query(P,k=60);i=i0_;d_=d;w=np.exp(-(d/.02)**2);w/=w.sum(1)[:,None];WA=np.einsum('ij,ijk->ik',w,c.W[i]);WA=np.stack([np.fft.irfft(np.fft.rfft(WA[:,k])*np.exp(-(np.arange(121)/9.)**2),240) for k in range(WA.shape[1])],1);WA=np.maximum(WA,0);WA/=WA.sum(1)[:,None]
    rig={'sacca':ci.SB,'patta':ci.SB,'asola':ci.SB,'olivella':ci.SB,'legaccio':ci.SB,'attacco':ci.SB,'staffa0':.1235,'campanella0':.1235,'linguetta0':.1235,'staffa1':.16,'campanella1':.16,'linguetta1':.16,'anello':.0,'ardiglione':.0,'ripiego':.02,'passante':.05}
    GMx=np.r_[ci.GM,ci.GM[:1]]
    for n in('cintura','fibbie'):
        m=ma[n];d,i=cKDTree(ci.GM).query(m['x'][:,:2]);s=ci.SS[i];m['gruppo']=np.zeros(len(s),int)
        for k,q_ in enumerate(fa.p):
            r=[v for a,v in rig.items() if q_.nome.startswith(a)]
            if r:z=m['pez']==k;s[z]=r[0]%ci.LC;m['gruppo'][z]=1 if r[0]==ci.SB else 2 if r[0]>.1 else 0
        m['largo']=m['gruppo']>0;a=s/ci.LC*240;j=a.astype(int);f=(a-j)[:,None];m['w']=quattro_w(WA[j%240]*(1-f)+WA[(j+1)%240]*f);m['s']=s;o[n]=m
    anello=forme_cintura(c,ci,fa,o,ss,d_,i0_,WA)
    for n,m in o.items():m.setdefault('forme',{});print(n,'punti',len(m['x']),'triangoli',len(m['i']))
    pickle.dump(dict(o=o,B=B,anello=anello),open('ve/accessori.pkl','wb'))
    if tex:fs.dipingi(FILO,'texture');fa.dipingi(FILO,'texture')
def unisci(da,a,leggero=False):
    P=glb.pezzi(da);j,_=glb.apri(da);ri=json.load(open('gioco/ossa_riposo.json'));nodi=j['nodes'];pad={c:i for i,n in enumerate(nodi) for c in n.get('children',[])};gi=j['skins'][0]['joints'];os_=[(nodi[i]['name'],nodi[pad[i]]['name'] if pad.get(i) in gi else None,np.array(ri[nodi[i]['name']])) for i in gi];nn=[x[0] for x in os_];W_=glb.Scrivi();W_.scheletro(os_)
    z_=np.load('ve/stivale.npz');A=pickle.load(open('ve/accessori.pkl','rb'));idx=[nn.index(b) for b in A['B']]
    for n,q in P.items():
        if n.startswith('wren_corpo_gamba') or (leggero and n.startswith(('wren_capelli','wren_bocca','wren_camicia'))):continue
        L=[]
        for e in q['parti']:
            e=dict(e);e['materiale']='stoffa' if 'TEXCOORD_1' in e else 'pelle' if n.startswith(('wren_corpo','wren_mano','wren_testa')) else 'm'
            if n=='wren_calzoni':e=dentro_stivale(e,z_)
            if n.startswith('wren_farsetto'):e=stretto(e,A,idx,len(nn))
            if n in('wren_corpo_braccio_sx','wren_mano_sx'):e=sotto_bracciale(e)
            L.append(e)
        W_.pezzo(n,L)
    tot=0
    for n,m in A['o'].items():
        J,w=glb.quattro(m['w'],idx);k=len(m['x']);tot+=len(m['i']);W_.pezzo('wren_'+n,[dict(POSITION=glb.gira(m['x']),NORMAL=glb.gira(m['n']),TANGENT=np.c_[glb.gira(m['ta'][:,:3]),m['ta'][:,3:]],TEXCOORD_0=m['uv'],TEXCOORD_1=m['uv2'],COLOR_0=np.c_[m['strato']/8,np.ones(k),np.full(k,.5),np.ones(k)],JOINTS_0=J,WEIGHTS_0=w,i=m['i'],forme={'cor_'+f:dict(POSITION=glb.gira(p),NORMAL=glb.gira(p*0)) for f,p in m['forme'].items()},materiale='stoffa')])
    W_.salva(a);print('triangoli accessori',tot,'MB',round(os.path.getsize(a)/1e6,1))
def liscio(a,n=9.):return np.fft.irfft(np.fft.rfft(a,axis=0)*np.exp(-(np.arange(121)/n)**2).reshape([-1]+[1]*(a.ndim-1)),240,axis=0)
def borsa_mossa(ci,x,ds,giro,dove=0.):
    """sposta i punti lungo la cintura di ds metri e li gira attorno al cardine sotto la cinghia"""
    def telaio(s):b=ci.q(s,ci.HT,0.);n=u_((ci.q(s,ci.HT,.01)-b)*[1,1,0]);return b,np.array([[-n[1],n[0],0],n,[0,0,1.]])
    b0,_=telaio(ci.SB);r=x-b0;h=ls((.004-r[:,2])/.014)[:,None];y=x+(Ro.from_rotvec(giro).apply(r)-r)*h;b,A=telaio(ci.SB+dove);c,C=telaio(ci.SB+dove+ds);return c+(y-b)@A.T@C
def forme_cintura(c,ci,fa,o,ss,d,i,WA):
    """la cintura segue le forme correttive del farsetto; borsa e pendenti si aprono sul loro cardine quando la coscia spinge la falda"""
    w=np.exp(-(d/.02)**2);w/=w.sum(1)[:,None];DA={};_,ic=cKDTree(ci.GM).query(c.X[:,:2]);sc=ci.SS[ic];qz=lambda s:(s+ci.LC/2)%ci.LC-ci.LC/2
    for f,D in c.D.items():
        for l,k in(('L',c.lato),('R',1-c.lato)):
            a=liscio(np.einsum('ij,ijk->ik',w,(D*k[:,None])[i]),6.)
            if np.abs(a).max()>2e-4 or f.startswith('anca'):DA[f'{f}_{l}']=a
    ang={}
    cz=Capo('calzoni');nomi_={'borsa':('sacca',),'pend0':('linguetta0',),'pend1':('linguetta1',)};xc,nc=o['cintura']['x'],np.array([q.nome for q in fa.p])[o['cintura']['pez']]
    for f in DA:
        if not f.startswith('anca'):continue
        p=pose.di_forma(f[:-2]);pL,pR=(p,{}) if f[-1]=='L' else ({},p);O=ossa(pL,pR);S_=[]
        for q_ in(c,cz):
            y=q_.posa(pL,pR);n=norm(y,q_.f);n0=norm(q_.X,q_.f);r=q_.X-np.array([0,.02,0]);n*=np.sign((n0[:,:2]*r[:,:2]).sum());k=(q_.X[:,2]<1.03)&(q_.X[:,2]>.70);S_.append((y[k],n[k]))
        y,n=(np.concatenate(a_) for a_ in zip(*S_));T=cKDTree(y);co=O[col1('DEF-thigh.'+f[-1])][:3,:3]
        for g_,s0,piv,lato in(('borsa',ci.SB,ci.HT,'R'),):
            if f[-1]!=lato:continue
            j=s0%ci.LC/ci.LC*240;j0=int(j);W=WA[j0]*(1-j%1)+WA[(j0+1)%240]*(j%1);M=np.einsum('b,bij->ij',W,O);de=np.array([np.interp(j,np.arange(241),np.r_[DA[f][:,a_],DA[f][:1,a_]]) for a_ in range(3)]);b=ci.q(s0,piv,0.);no=u_(ci.q(s0,piv,.01)-b);t=np.array([-no[1],no[0],0]);r=xc[np.isin(nc,nomi_[g_])]-b
            se=1 if Ro.from_rotvec(-t*.1).apply([0,0,-1.])@no>0 else -1;best=None;pr=xc[np.isin(nc,nomi_[g_])]
            for ds in np.arange(-.04 if float(f[5:-2].split('+')[0])>=90 else 0,-.0801,-.01):   # la borsa scorre lungo la cintura, spinta dalla coscia, e si apre sul cardine
                for e_ in np.radians(np.arange(60 if float(f[5:-2].split('+')[0])>=45 else 0,96,6)):   # a coscia alta sempre aperta: fra una forma e l'altra non torna indietro
                    w_=(borsa_mossa(ci,pr,ds,-t*se*e_)+de)@M[:3,:3].T+M[:3,3];_,i_=T.query(w_,k=4);sd=((w_[:,None]-y[i_])*n[i_]).sum(2).mean(1);ce=np.maximum(.0005-sd,0);cost=ce.mean()*1e3+.35*ce.max()*1e3+1.1*e_+20*abs(ds)
                    if best is None or cost<best[0]:best=(cost,ds,-t*se*e_,ce.max()*1e3,np.degrees(e_))
            ang[f,g_]=best[1:3];print(f,g_,'entra mm',round(float(best[3]),1),'scorre mm',round(best[1]*1e3),'fuori',round(best[4]))
    for n in('cintura','fibbie'):
        m=o[n];x=m['x'];j=m['s']%ci.LC/ci.LC*240;j0=j.astype(int);fr=(j-j0)[:,None];no=np.array([q.nome for q in fa.p])[m['pez']];m['forme']={}
        for f,a in DA.items():
            D=a[j0%240]*(1-fr)+a[(j0+1)%240]*fr
            v=ang.get((f,'borsa'))
            if v is not None:
                for nomi in(('sacca','patta','asola','olivella','legaccio'),('attacco0',),('attacco1',)):
                    k=np.array([q.startswith(nomi) for q in no])
                    if k.any():D[k]+=borsa_mossa(ci,x[k],v[0],v[1],{'attacco0':-.031,'attacco1':.031}.get(nomi[0],0.))-x[k]
            m['forme'][f]=D
        # i pendenti sono cuoio morbido: stanno appoggiati al panno che hanno dietro e lo seguono punto per punto
        k=np.array([q.startswith(('linguetta','campanella','staffa')) for q in no]);y=x[k].copy();nk=no[k]
        if not k.any():continue
        for q in np.unique(nk):
            if q.startswith('campanella'):y[nk==q]=y[nk==q].mean(0)
        dd,ii=cKDTree(c.X).query(y,k=48);ww=np.exp(-((dd-dd[:,:1])/.010)**2);ww/=ww.sum(1)[:,None];b_=ls((ci.Z0-y[:,2]-ci.HB-.002)/.020)[:,None];m['w'][k]=quattro_w(m['w'][k]*(1-b_)+np.einsum('ij,ijk->ik',ww,c.W[ii])*b_)
        for f in c.D:
            for l,kl in(('L',c.lato),('R',1-c.lato)):
                v=np.einsum('ij,ijk->ik',ww,(c.D[f]*kl[:,None])[ii]);g_=m['forme'].get(f'{f}_{l}')
                if g_ is None:continue
                g_[k]=g_[k]*(1-b_)+v*b_
    _a=ci.q(ss,0*ss,0*ss);return dict(WA=WA,DA=DA,GM=ci.GM,SS=ci.SS,LC=ci.LC,Z0=ci.Z0,HB=ci.HB,GA=ci.GA,GB=ci.GB)
def stretto(e,A,idx,nb):
    """sotto la cintura il farsetto e' stretto dal cuoio: si muove con lei e non la attraversa"""
    R=A['anello'];x=e['POSITION']@glb.C;h=x[:,2]-R['Z0'];b=1-ls((np.abs(h)-R['HB']-.002)/.020);_,i=cKDTree(R['GM']).query(x[:,:2]);s=R['SS'][i]%R['LC'];g_=R['GM'];n=u_(np.c_[(np.roll(g_,-1,0)-np.roll(g_,1,0))[:,1],-(np.roll(g_,-1,0)-np.roll(g_,1,0))[:,0]]);n=n*np.sign((n*(g_-g_.mean(0))).sum());n[[0,-1]]=n[1];t=np.clip((h+R['HB'])/(2*R['HB']),-.4,1.4)[:,None];c=R['GB'][i]*(1-t)+R['GA'][i]*t;on=((x[:,:2]-c)*n[i]).sum(1);d=np.maximum(on+.0006,0)*(1-ls((np.abs(h)-R['HB'])/.010));x[:,:2]-=n[i]*d[:,None];e['POSITION']=(x@glb.C.T).astype('f')
    j=s/R['LC']*240;j0=j.astype(int);f=(j-j0)[:,None];me=lambda a:a[j0%240]*(1-f)+a[(j0+1)%240]*f
    W=np.zeros((len(x),nb));np.add.at(W,(np.arange(len(x))[:,None],e['JOINTS_0'].astype(int)),e['WEIGHTS_0']);Q=np.zeros_like(W);Q[:,idx]=me(R['WA']);W=W*(1-b[:,None])+Q*b[:,None];e['JOINTS_0'],e['WEIGHTS_0']=glb.quattro(W,np.arange(nb))
    F={}
    for k,v in e['forme'].items():
        v=dict(v);D=R['DA'].get(k[4:]);v['POSITION']=(v['POSITION']*(1-b[:,None])+(glb.gira(me(D))*b[:,None] if D is not None else 0)).astype('f');v['NORMAL']=v['NORMAL']*(1-b[:,None]) if 'NORMAL' in v else v['POSITION']*0;F[k]=v
    e['forme']=F;return e
ZC=.446
def sotto_bracciale(e):
    """la pelle fasciata dal cuoio sta 3 mm piu' dentro: girando il polso non lo buca"""
    x=e['POSITION']@glb.C;a=u(G['polso']-G['gomito']);t=(x-G['gomito'])@a;r=x-G['gomito']-t[:,None]*a;l=np.linalg.norm(r,axis=1);f=.0048*ls((t-.104)/.012)*(1-ls((t-.209)/.012))*(l<.07);e['POSITION']=((x-r/np.maximum(l,1e-6)[:,None]*f[:,None])@glb.C.T).astype('f');q=(1-np.clip(f/.0016,0,1))[:,None];e['forme']={n:{c:(y*q).astype('f') for c,y in v.items()} for n,v in e['forme'].items()};return e
def dentro_stivale(e,z_):
    """la gamba si stringe piano da meta' coscia alla bocca del gambale, con le sue pieghe; sotto il bordo sparisce"""
    import stivale as st;x=e['POSITION']@glb.C;A=st.anello(z_['S2'],z_['tipo'],.440);o=A.mean(0);x2=x.copy();Z=np.arange(.38,.80,.01);an=np.linspace(-np.pi,np.pi,73)
    for sg in(1,-1):
        k=(x[:,0]*sg>0)&(x[:,2]<.74);p=x[k]*[sg,1,1];ce=np.array([(p[np.abs(p[:,2]-z)<.015][:,:2].min(0)+p[np.abs(p[:,2]-z)<.015][:,:2].max(0))/2 if (np.abs(p[:,2]-z)<.015).any() else [np.nan]*2 for z in Z]);ok=~np.isnan(ce[:,0]);ce=np.stack([cv2.GaussianBlur(np.interp(Z,Z[ok],ce[ok,i])[None],(0,0),3)[0] for i in(0,1)],1)
        c=np.stack([np.interp(p[:,2],Z,ce[:,i]) for i in(0,1)],1);d=p[:,:2]-c;r=np.linalg.norm(d,axis=1);a=np.arctan2(d[:,1],d[:,0]);q=(A-o)[:-1];qa=np.arctan2(q[:,1],q[:,0]);s=np.argsort(qa);rs=lambda a:np.interp(a,qa[s],np.linalg.norm(q[s,:2],axis=1),period=2*np.pi)
        m=np.abs(p[:,2]-ZC-.005)<.022;pes=np.exp(-((np.angle(np.exp(1j*(an[:,None]-a[m])))/.22)**2));rm=(pes@r[m])/pes.sum(1);f=np.minimum((rs(an)+.002)/rm,1.);w=(1-np.clip((p[:,2]-ZC)/(.72-ZC),0,1))**1.5*(1-ls((p[:,2]-.68)/.05));fa=1-w+w*np.interp(a,an,f)
        y=c*(1-w[:,None])+o[:2]*w[:,None]+d*fa[:,None];g_=y-o[:2];l=np.linalg.norm(g_,axis=1);lim=rs(np.arctan2(g_[:,1],g_[:,0]))-.0045+.060*ls((p[:,2]-ZC)/.05);y=o[:2]+g_*np.minimum(1,lim/np.maximum(l,1e-6))[:,None];p[:,:2]=np.where(p[:,2:]<ZC+.05,y,c*(1-w[:,None])+o[:2]*w[:,None]+d*fa[:,None]);x2[k]=p*[sg,1,1]
    t=e['i'];zt=x[t][:,:,2].max(1);t=t[zt>ZC-.035];v,i=np.unique(t,return_inverse=True);r={c:y[v] for c,y in e.items() if c not in('i','forme','materiale','POSITION')};r.update(POSITION=(x2[v]@glb.C.T).astype('f'),i=i.reshape(-1,3),forme={n:{c:y[v] for c,y in f.items()} for n,f in e['forme'].items()},materiale=e['materiale']);return r
if __name__=='__main__':
    if sys.argv[1]=='prepara':prepara(len(sys.argv)<3)
    else:unisci(*sys.argv[2:4],leggero=len(sys.argv)>4)
