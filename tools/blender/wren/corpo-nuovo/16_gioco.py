"""Corpo completo per Godot: scheletro, pelle cucita divisa in pezzi, pantaloncini, volto approvato. Scrive gioco/wren_corpo.glb, correttive.json, pose.json, attesi.npz"""
import sys,os,json,pickle,importlib,numpy as np;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.dirname(Q)]
import gioco,pose,glb,correttive_dati as CD;from ossa import *;A12=importlib.import_module('12_prova_godot');import bpy
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));inv=lambda x:x@glb.C;TESTA=np.array([0,.019,-.015]);o=pickle.load(open('cucito.pkl','rb'));B=o['B'];NK=o['NK'];K4=np.eye(4);K4[:3,:3]=glb.C
# scheletro: quello nuovo; dita con il riposo della mano approvata, ciuffi con il riposo della testa approvata
os_=A12.scheletro();D={n:(p,m) for n,p,m in os_};bpy.ops.wm.open_mainfile(filepath='def.blend');va=next(x for x in bpy.data.objects if x.type=='ARMATURE').data.bones;M=np.load('mano_T.npz');T4=np.eye(4);T4[:3,:3],T4[:3,3]=M['R'],M['t'];S4=np.diag([-1.,1,1,1])
for n in D:
    if n.startswith(('DEF-hand','DEF-f_','DEF-thumb')):
        T=T4 if n.endswith('L') else S4@T4@S4;m=T@np.array(va[n].matrix_local)
        if n.startswith('DEF-hand'):m[:3,3]=G['polso']*([1,1,1] if n.endswith('L') else [-1,1,1])
        D[n]=(D[n][0],K4@m)
for n in('DEF-capelli.B','DEF-capelli.F','DEF-capelli.L','DEF-capelli.R'):m=np.array(va[n].matrix_local);m[:3,3]+=TESTA;D[n]=('DEF-head',K4@m)
os_=[(n,p,m) for n,(p,m) in D.items()];nn=[x[0] for x in os_];idx=[nn.index(b) for b in B]
def parte(d,ff,scosta=None,mat='pelle',extra=None):
    t=d['i'][ff];v,i=np.unique(t,return_inverse=True);J,w=glb.quattro(d['w'][v],idx);f={}
    for j,k in enumerate(NK):
        if (np.linalg.norm(d['k'][v,j],axis=1)>3e-5).any():f['cor_'+k]=dict(POSITION=glb.gira(d['k'][v,j]),NORMAL=glb.gira(d['kn'][v,j]))
    x=d['x'][v]+(0 if scosta is None else d['n'][v]*scosta[v][:,None]);r=dict(POSITION=glb.gira(x),NORMAL=glb.gira(d['n'][v]),TEXCOORD_0=d['uv'][v],JOINTS_0=J,WEIGHTS_0=w,i=i.reshape(-1,3),forme=f,materiale=mat)
    if 'ta' in d:r['TANGENT']=np.c_[glb.gira(d['ta'][v,:3]),d['ta'][v,3:]]
    if extra:r.update(extra(v))
    return r
o['corpo']['uv']=o['corpo']['uv']*[1,-1]+[0,1]   # glTF conta dall'alto
W=glb.Scrivi();W.scheletro(os_);c=o['corpo'];x=c['x'];cen=x[c['i']].mean(1);tot=0
def agg(nome,p):
    global tot;tot+=len(p['POSITION'])*len(p['forme']);print(nome,'punti',len(p['POSITION']),'triangoli',len(p['i']),'forme',len(p['forme']));W.pezzo(nome,[p])
# pantaloncini: la fascia della vista approvata, staccata 2,5 mm dalla pelle
vita=lambda y:1.024+.024*ls((y+.11)/.20)
alto=lambda q:q[:,2]-vita(q[:,1]);orlo=lambda q:q[:,2]-.752
def taglia(d,s):
    """taglio netto lungo s=0, tenendo s>=0, su tutti i campi del corpo"""
    i=d['i'];s=np.where(np.abs(s)<3e-4,0,s);k=(s[i]>=0).sum(1);e={};C=[q for q in('x','w','k','kn','uv','n') ];add={q:[] for q in C};n0=len(s);R=[i[k==3]];r=[]
    def sp(a,b):
        q=(min(a,b),max(a,b))
        if q not in e:
            a,b=q;t=s[a]/(s[a]-s[b]);e[q]=n0+len(e)
            for z in C:add[z].append(d[z][a]*(1-t)+d[z][b]*t)
        return e[q]
    for t in i[(k>0)&(k<3)]:
        p=[]
        for j in range(3):
            a,b=t[j],t[(j+1)%3]
            if s[a]>=0:p.append(a)
            if (s[a]>=0)!=(s[b]>=0) and s[a]!=0 and s[b]!=0:p.append(sp(a,b))
        r+=[(p[0],p[j],p[j+1]) for j in range(1,len(p)-1)]
    return {**{z:np.r_[d[z],np.array(add[z]).reshape((-1,)+d[z].shape[1:])] for z in C},'i':np.r_[R[0],np.array(r,int).reshape(-1,3)]},np.r_[s==0,np.ones(len(e),bool)]
busto=lambda q:np.abs(q[:,0])<.235
p,b1=taglia(c,np.where(busto(x),-alto(x),-1));p,b2=taglia(p,np.where(busto(p['x']),orlo(p['x']),-1));bordo=(np.abs(alto(p['x']))<4e-4)|(np.abs(orlo(p['x']))<4e-4)
# risvolto: il bordo rientra fino alla pelle, cosi' la stoffa ha spessore
t=p['i'];e=np.stack([t,np.roll(t,-1,1)],2).reshape(-1,2);e=e[bordo[e].all(1)];nu,ii=np.unique(e,return_inverse=True);ii=ii.reshape(-1,2);m=len(p['x']);d2={k:np.r_[v,v[nu],v[nu]] for k,v in p.items() if k!='i'};l=len(nu);giu=np.r_[np.full(m,.0028),np.full(l,.0028),np.full(l,-.0015)]
fuori=np.where((np.abs(alto(p['x'][nu]))<4e-4)[:,None],[[0,0,1.]],[[0,0,-1.]]);d2['n'][m:m+l]=d2['n'][m:m+l]*.5+fuori*.8;d2['n'][m:m+l]/=np.linalg.norm(d2['n'][m:m+l],axis=1)[:,None];d2['n'][m+l:]=d2['n'][m:m+l];nv=np.r_[p['n'],p['n'][nu],p['n'][nu]]
a,b=m+ii[:,0],m+ii[:,1];d2['i']=np.r_[t,np.c_[b,a,a+l],np.c_[b,a+l,b+l]];d2['x']=d2['x']+nv*giu[:,None]
VESTITI=[q for q in os.environ.get('VESTITI','').split(',') if q]   # capi di ve/<capo>_gioco.pkl da mettere addosso; sotto si toglie la pelle che non si vede mai
if 'calzoni' not in VESTITI:agg('wren_mutande',parte(d2,np.arange(len(d2['i'])),mat='stoffa'))
nasc=busto(cen)&(cen[:,2]>.752+.018)&(alto(cen)<-.018);brac=c['w'][:,[i for i,q in enumerate(B) if q.startswith(('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-hand'))]].sum(1)[c['i']].mean(1);z_=np.where(brac>.97,np.where(cen[:,0]>0,1,2),np.where(cen[:,2]>.9,0,np.where(cen[:,0]>0,3,4)))
lb=(np.c_[np.abs(cen[:,0]),cen[:,1:]]-G['gomito'])@A1
if 'calzoni' in VESTITI:nasc|=(brac<.5)&(cen[:,2]>.19)&(cen[:,2]<1.0)
if 'camicia' in VESTITI:nasc|=((brac<.5)&(cen[:,2]>=1.0)&((cen[:,2]<1.30)|((cen[:,2]<1.425)&((cen[:,1]>.02)|(np.abs(cen[:,0])>.10)))))|((brac>=.5)&(lb<-.010))|((cen[:,2]>1.42)&(cen[:,2]<1.510+.35*(cen[:,1]-.03))&((cen[:,1]>.02)|(np.abs(cen[:,0])>.045)))
for k,n in enumerate(('busto','braccio_sx','braccio_dx','gamba_sx','gamba_dx')):agg('wren_corpo_'+n,parte(c,np.where((z_==k)&~nasc)[0]))
for n,L in(('sx','L'),('dx','R')):
    d=o['mano_'+L];pi=o['piani'][L];q=np.abs((d['x']-pi[0])@pi[1]);f=ls(q/.055);d['altro'][:,3]=d['altro'][:,3]*f+.985*(1-f)   # sul polso restava l'ombra della manica
    agg('wren_mano_'+n,parte(d,np.arange(len(d['i'])),extra=lambda v:dict(COLOR_0=d['altro'][v])))
P=glb.pezzi('def/wren_intero.glb');t=o['testa'];f=t['altro'].reshape(len(t['x']),-1,6);r=parte(t,np.arange(len(t['i'])));v=np.unique(t['i']);assert len(v)==len(t['x']);assert not r['forme'];r['forme']={k:dict(POSITION=glb.gira(f[:,j,:3]),NORMAL=glb.gira(f[:,j,3:])) for j,k in enumerate(o['nf'])};agg('wren_testa',r)
for n,q in P.items():
    if not n.startswith('wren_') or n[-3:] in('_l1','_l2') or n.startswith(('wren_testa','wren_collo','wren_mano')):continue
    L=[]
    for e in q['parti']:
        e={k:y for k,y in e.items() if k!='TANGENT' or True};e['POSITION']=e['POSITION']+glb.gira(TESTA);J=np.array([nn.index(a) if a in nn else -1 for a in q['ossa']]);j=J[e['JOINTS_0'].astype(int)];assert ((j>=0)|(e['WEIGHTS_0']==0)).all(),n;e['JOINTS_0']=np.maximum(j,0);L.append(e)
    W.pezzo(n,L)
VITA=max(.925,np.load('ve/farsetto_riposo.npz')['x'][:,2].min()+.055) if 'farsetto' in VESTITI else .925   # i calzoni restano accesi fin sotto l'orlo del farsetto, piu' 55 mm: a braccia alzate l'orlo sale di circa 30
def fiocco(q):
    """triangoli del fiocco e dei suoi capi: il farsetto li copre sempre; gli incroci piu' in basso invece si vedono sotto l'orlo"""
    import scipy.sparse as sps;from scipy.sparse.csgraph import connected_components as cc;t=q['i'];k=len(q['x']);c=cc(sps.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(k,k)))[1];m=np.zeros(c.max()+1);np.maximum.at(m,c,np.abs(q['x'][:,0]));return (m[c]>.0115)[t[:,0]]
for n in VESTITI:
    q=pickle.load(open(f've/{n}_gioco.pkl','rb'));J,w=glb.quattro(q['w'],[nn.index(b) for b in q['B']]);k=len(q['x'])
    fo={'cor_'+a:dict(POSITION=glb.gira(b),NORMAL=glb.gira(c_)) for a,(b,c_) in q['forme'].items()};tutto=dict(POSITION=glb.gira(q['x']),NORMAL=glb.gira(q['n']),TANGENT=np.c_[glb.gira(q['ta'][:,:3]),q['ta'][:,3:]],TEXCOORD_0=q['uv']*[1,-1]+[0,1],TEXCOORD_1=q['uv2'],COLOR_0=np.c_[q['strato']/8,np.ones(k),np.full(k,.5),np.ones(k)],JOINTS_0=J,WEIGHTS_0=w)
    sop=(q['strato'][q['i'][:,0]]==6)&((VITA==.925)|(n!='calzoni')|fiocco(q))|((n=='calzoni')&(q['x'][q['i'],2].min(1)>VITA))   # laccio e fascia in vita sono un pezzo a parte: sotto la camicia, che arriva a 0,885, si spengono e non la bucano
    if n=='camicia' and 'farsetto' in VESTITI:   # la camicia che il farsetto copre sempre: pezzo a parte, spento quando lo indossa. Restano maniche e colletto, con 10 mm di margine al collo, 4 alla spalla e 50 sotto l'ascella, dove a braccia aperte si guarda dentro il giro manica
        import scipy.sparse as sps;from scipy.spatial import cKDTree;zf=np.load('ve/farsetto_riposo.npz');yf,ff_=zf['x'],zf['f'];ef=np.sort(np.stack([ff_,np.roll(ff_,-1,1)],2).reshape(-1,2),1);ue,ce=np.unique(ef,axis=0,return_counts=True);bo=np.unique(ue[ce==1]);bo=bo[yf[bo,2]>.95];db=np.minimum(cKDTree(yf[bo][np.abs(yf[bo,0])<.10]).query(yf)[0],cKDTree(yf[bo][np.abs(yf[bo,0])>=.10]).query(yf)[0]+np.where(yf[:,2]<1.34,-.040,.006));dv,iv=cKDTree(yf).query(q['x']);arm=q['w'][:,[i for i,b in enumerate(q['B']) if b.startswith(('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-deltoid'))]].sum(1);cop=((dv<.035)&(db[iv]>.010)&((q['x'][:,2]>1.25)|(arm<.3)))|((q['x'][:,2]<1.16)&(arm<.3));sop=cop[q['i']].all(1);nf=np.cross(yf[ff_[:,2]]-yf[ff_[:,0]],yf[ff_[:,3]]-yf[ff_[:,1]]);nv=np.zeros_like(yf);[np.add.at(nv,ff_[:,c_],nf) for c_ in range(4)];nv/=np.linalg.norm(nv,axis=1)[:,None];nv*=np.sign((nv*(yf-[0,.03,0])*[1,1,0]).sum());dl=cKDTree(yf[bo]).query(yf)[0];rie=.008*np.clip(dl[iv]/.012,0,1)*(dv<.04)*(q['x'][:,2]<1.30)*(arm<.5);rie=np.maximum(rie,np.clip(((q['x']-yf[iv])*nv[iv]).sum(1)+.006,0,.035)*np.clip((dl[iv]-.002)/.008,0,1)*(dv<.04)*(q['x'][:,2]<1.26)*(arm<.8));rie=np.minimum(rie,np.maximum(cKDTree(gioco.Gioco().V).query(q['x'])[0]-.0025,0))*np.clip((np.abs(q['x'][:,0])-.10)/.03,0,1)*np.clip((.075-dl[iv])/.02,0,1);tutto['POSITION']=glb.gira(q['x']-nv[iv]*rie[:,None])   # il lembo che passa sotto il farsetto rientra di 8 mm, o di quanto serve a stargli sotto, mai fino alla pelle: non lo buca
    pz=[(n,~sop),(n+('_sotto' if n=='camicia' else '_laccio'),sop)] if n!='farsetto' else [(n,np.ones(len(sop),bool))]
    if 'giacca' in VESTITI and n in('camicia','farsetto'):   # cio' che la giacca copre sempre, pezzi a parte da spegnere quando la indossa: le maniche della camicia, e il farsetto oltre 45 mm dal bordo della giacca
        from scipy.spatial import cKDTree;from maglia import lati;c3=q['x'][q['i']].mean(1);zg=np.load('ve/giacca_riposo.npz');e_,ie_=lati(zg['f']);bg=np.unique(e_[np.bincount(ie_.ravel())==1]);bg=zg['x'][bg];bg=bg[np.abs(bg[:,0])<.19]
        if n=='camicia':m=(np.abs(c3[:,0])>.15)|((c3[:,2]>1.11)&(np.abs(c3[:,0])>.105)&(cKDTree(bg).query(c3)[0]>.045));pz=[('camicia',~sop&~m),('camicia_maniche',~sop&m),('camicia_sotto',sop)]
        else:
            lg=np.interp(c3[:,2],[1.10,1.20,1.30,1.40,1.47,1.52,1.58],[.112,.104,.090,.073,.063,.060,.064]);den=(c3[:,2]>1.11)&((c3[:,1]>.03)|(np.abs(c3[:,0])>lg));cop=den&(cKDTree(bg).query(c3)[0]>.045);pz=[('farsetto',~cop),('farsetto_sotto',cop)]
    for nome,ff in pz:
        if ff.any():v,i=np.unique(q['i'][ff],return_inverse=True);agg('wren_'+nome,dict({a:b[v] for a,b in tutto.items()},i=i.reshape(-1,3),forme={a:{z:y[v] for z,y in b.items()} for a,b in fo.items()},materiale='stoffa'))
W.salva('gioco/wren_corpo.glb');print('punti x forme correttive',tot,'MB',os.path.getsize('gioco/wren_corpo.glb')/1e6)
g=gioco.Gioco();json.dump(CD.dati(g),open('gioco/correttive.json','w'));json.dump({n:m.tolist() for n,_,m in os_},open('gioco/ossa_riposo.json','w'))
json.dump({n:{**A12.locali(os_,a,'L'),**A12.locali(os_,b,'R')} for n,(a,b) in {**pose.P,'indietro':(pose.di_forma('spalla_dietro'),)*2}.items()},open('gioco/pose.json','w'))
