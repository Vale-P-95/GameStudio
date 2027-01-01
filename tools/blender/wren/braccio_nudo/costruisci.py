"""costruisci.py esce.glb cartella_texture : Wren col braccio nudo nuovo (solo per guardarlo)"""
import sys,cv2; from scipy.ndimage import gaussian_filter; cv2.setNumThreads(1); from scipy.spatial import cKDTree; from piega import *
from concurrent.futures import ProcessPoolExecutor
ANG=(50,72,90,110,128); GIU=-196; FINE=231
p78=importlib.import_module('78_polsino_aderente'); TX=D+'texture/'
def lato(l):
    m=Modello(D+'wren_intero.glb'); L=Lato(m,l); s='sx' if l=='L' else 'dx'; n,a,F=pezzi(m,'wren_mano_'+s)[0]; V=a['POSITION'].astype(float)
    Pm,rm=raggio_mano(L,V,F); r=unisci(S.tara(S.raggi()),rm); i=(S.T>=GIU)&(S.T<=FINE); nt=i.sum(); G=S.punti(r)[np.repeat(i,S.NA)]; f=S.facce(nt); X=a_riposo(L,G); w=pesi_nudi(G)
    c=X[:S.NA].mean(0); q=X[f[len(f)//4]]; k=np.cross(q[1]-q[0],q[2]-q[0])@(q[0]-X[(f[len(f)//4][0]//S.NA)*S.NA:(f[len(f)//4][0]//S.NA+1)*S.NA].mean(0))
    if k<0: f=f[:,::-1]
    d=0.; mo=[]
    for p,gi_ in zip(ANG,(-60,-45,-30,-10,0)): y0,Y,B=corretto(L,G,X,w,r,f,p,giro=gi_,prima=d,k=2.5); d=torna(Y,w,B)-X; mo.append(d)
    return l,dict(G=G,X=X,f=f,w=w,mo=mo,Pm=Pm,V=V,F=F,uv=a['TEXCOORD_0'].astype(float))
def colori(O):
    """pelle dell'avambraccio destro (il sinistro sotto il bracciale non e' mai stato dipinto), a specchio verso la spalla; grana a parte"""
    H,W_=512,256; A0=95.; o=O['R']; im=cv2.imread(TX+'mano_dx_colore.png')[:,:,:3].astype(np.float32); sz=im.shape[0]; bl=cv2.GaussianBlur(im,(0,0),sz/340); med=np.median(im.mean(2)[im.mean(2)>60])
    prendi=lambda I,uv:cv2.remap(I,(uv[:,0]%1*sz-.5).astype(np.float32).reshape(200,300),(uv[:,1]%1*sz-.5).astype(np.float32).reshape(200,300),cv2.INTER_LINEAR).reshape(-1,3)
    rg=np.random.default_rng(1); ff=o['F'][((o['Pm'][o['F']][:,:,0]>60)&(o['Pm'][o['F']][:,:,0]<245)).all(1)]; ff=ff[rg.integers(0,len(ff),60000)]; b=rg.dirichlet((1,1,1),60000); uv=np.einsum('kc,kcd->kd',b,o['uv'][ff]); q=np.einsum('kc,kcd->kd',b,o['Pm'][ff]); c=prendi(bl,uv); ok=c.mean(1)>med*.8; c,q=c[ok],q[ok]; an=np.arctan2(q[:,2],q[:,1])
    tt=np.linspace(GIU,FINE,H); aa=(np.arange(W_)+.5)/W_*2*np.pi; x=(FINE-tt)%(2*(FINE-A0)); tm=FINE-np.minimum(x,2*(FINE-A0)-x); g_=np.stack(np.meshgrid(tm,aa,indexing='ij'),-1).reshape(-1,2)
    _,k=cKDTree(np.c_[q[:,0],28*np.cos(an),28*np.sin(an)]).query(np.c_[g_[:,0],28*np.cos(g_[:,1]),28*np.sin(g_[:,1])],12); C=c[k].mean(1).reshape(H,W_,3); C=np.stack([gaussian_filter(C[:,:,z],3,mode=('nearest','wrap')) for z in range(3)],2).astype(np.float32); L_=np.stack([gaussian_filter(C[:,:,z],(70,22),mode=('nearest','wrap')) for z in range(3)],2); k_=sf(FINE-75,FINE-15,tt)[:,None,None]; C=(C*k_+L_*(1-k_)).astype(np.float32); C=cv2.resize(C,(1024,2048),interpolation=cv2.INTER_CUBIC)
    alto=im-bl; n=sz//8; y0,x0=max(((y,x) for y in range(0,sz-n,n//2) for x in range(0,sz-n,n//2) if bl[y:y+n,x:x+n].mean(2).min()>med*.8),key=lambda p:-np.abs(alto[p[0]:p[0]+n,p[1]:p[1]+n]).mean()); gr=alto[y0:y0+n,x0:x0+n]; gr=np.block([[[gr],[gr[:,::-1]]],[[gr[::-1]],[gr[::-1,::-1]]]]) if False else np.concatenate([np.concatenate([gr,gr[:,::-1]],1),np.concatenate([gr[::-1],gr[::-1,::-1]],1)],0); gr=cv2.resize(gr,(512,512),interpolation=cv2.INTER_AREA); C=(C+np.tile(gr,(4,2,1))).clip(0,255)
    # rilievo: vene, tendini del polso, grinze dietro il gomito, grana
    Hh,Ww=2048,1024; T2=np.linspace(GIU,FINE,Hh)[:,None]; A2=((np.arange(Ww)+.5)/Ww*360)[None]; RG=42.
    def via(P,largo):
        q=np.array(P,float); a=PchipInterpolator(q[:,0],q[:,1])(np.clip(T2,q[0,0],q[-1,0]))+3*np.sin(T2/17+q[0,1]); d=((A2-a+180)%360-180)*np.pi/180*RG; pd=np.gradient(a[:,0]*np.pi/180*RG,T2[:,0])[:,None]; fine=sf(0,25,T2-q[0,0])*sf(0,25,q[-1,0]-T2)
        return np.exp(-(d/np.sqrt(1+pd**2)/largo)**2)*fine
    VE=[[(-190,35),(-120,42),(-60,50),(-20,48),(20,42),(70,52),(130,64),(190,76),(228,80)],[(-26,47),(6,22),(34,-12)],[(-110,-78),(-40,-72),(20,-55),(90,-60),(160,-84),(226,-120)],[(12,4),(70,-15),(140,-27),(215,-32)],[(70,122),(120,108),(170,97),(228,92)]]
    ve=np.maximum.reduce([via(p,2.0) for p in VE]); te=np.maximum(via([(140,-92),(232,-84)],2.6),via([(150,-68),(232,-66)],2.4))
    die=np.exp(-(((A2-176+180)%360-180)/26)**2)*np.exp(-((T2+4)/15)**2); gri=die*(np.sin(T2*1.55+1.3*np.sin(A2/9))*.5+.5*np.sin(T2*.83+2+1.1*np.sin(A2/7)))
    grana=np.tile(gr.mean(2),(4,2)); h=.32*ve+.4*te+.22*gri+.010*grana
    px,py=2*np.pi*RG/Ww,(FINE-GIU)/Hh; ny=-np.gradient(h,axis=0)/py; nx=-(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px); nz=np.ones_like(h); ln=np.sqrt(nx**2+ny**2+1); cv2.imwrite(sys.argv[2]+'/braccio_normale.png',((np.stack([nz,ny,nx],2)/ln[:,:,None]*.5+.5)*255).round().astype(np.uint8))
    C=C*(1-ve[:,:,None]*np.array([.015,.035,.07]))*(1-die[:,:,None]*np.array([.13,.10,.01]))*(1-.10*np.clip(-gri,0,1)[:,:,None])
    for s in('dx','sx'): cv2.imwrite(sys.argv[2]+f'/braccio_{s}_colore.png',C.clip(0,255).astype(np.uint8))
    I=cv2.imread(TX+'mano_sx_colore.png'); p=cv2.resize(I[:,:,:3],(512,512),interpolation=cv2.INTER_AREA); m=(cv2.GaussianBlur(p.mean(2).astype(np.float32),(0,0),2)<med*.86).astype(np.uint8); m=cv2.dilate(m,np.ones((9,9),np.uint8)); r=cv2.inpaint(p,m,3,cv2.INPAINT_TELEA); mm=cv2.resize(cv2.GaussianBlur(m.astype(np.float32),(0,0),2),I.shape[:2])[:,:,None]; J=I[:,:,:3]*(1-mm)+cv2.resize(cv2.GaussianBlur(r,(0,0),2),I.shape[:2]).astype(np.float32)*mm; cv2.imwrite(sys.argv[2]+'/mano_sx_dipinta.png',J.clip(0,255).astype(np.uint8))
def normale(P,f):
    gem=np.arange(len(P)); return p78.normali(P,f,gem)
if __name__=='__main__':
    with ProcessPoolExecutor(2,mp_context=__import__("multiprocessing").get_context("spawn")) as e: O=dict(e.map(lato,'LR'))
    colori(O); print('colori')
    j,dati=g.apri(D+'wren_intero.glb'); pl=j['skins'][0]; ossa=[j['nodes'][i]['name'] for i in pl['joints']]; inv=np.asarray(g.leggi(j,dati,pl['inverseBindMatrices']),float).reshape(-1,4,4)
    for l in 'LR':
        fa=next(i for i,n in enumerate(j['nodes']) if n.get('name')==f'DEF-forearm.{l}')
        for k in range(1,NG+1): j['nodes'].append({'name':f'DEF-forearm.g{k}.{l}'}); i=len(j['nodes'])-1; j['nodes'][fa]['children'].append(i); pl['joints'].append(i); ossa.append(f'DEF-forearm.g{k}.{l}'); inv=np.concatenate([inv,inv[ossa.index(f'DEF-forearm.{l}')][None]])
    pl['inverseBindMatrices']=g.aggiungi(j,dati,inv.reshape(-1,16).astype(np.float32),'MAT4',34962)
    rif=next(i for i,n in enumerate(j['nodes']) if 'mesh' in n and j['meshes'][n['mesh']]['name'].startswith('wren_mano_dx')); su=next(n for n in j['nodes'] if rif in n.get('children',[])) 
    for l,o in O.items():
        s='sx' if l=='L' else 'dx'; G,X,f,w=o['G'],o['X'],o['f'],o['w']; nt=len(G)//S.NA
        # colonna doppia per la cucitura delle UV
        ix=(np.arange(nt)[:,None]*S.NA+np.r_[np.arange(S.NA),0]).ravel(); N1=S.NA+1; uv=np.c_[np.tile(np.arange(N1)/S.NA,nt),np.repeat((G[::S.NA,0]-GIU)/(FINE-GIU),N1)].astype(np.float32)
        i,k=(x.ravel() for x in np.meshgrid(np.arange(nt-1),np.arange(S.NA),indexing='ij')); A_=i*N1+k; fn=np.r_[np.c_[A_,A_+1,A_+N1+1],np.c_[A_,A_+N1+1,A_+N1]]
        if (f[0]!=S.facce(nt)[0]).any(): fn=fn[:,::-1]
        nomi=[f'DEF-upper_arm.tw{x}.{l}' for x in(1,2,3)]+[f'DEF-upper_arm.{l}',f'DEF-elbow.{l}',f'DEF-cuff.{l}']+[f'DEF-forearm.g{x}.{l}' for x in range(1,NG+1)]
        pr=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,pr,1); ww/=ww.sum(1,keepdims=True); jo=np.array([ossa.index(x) for x in nomi])[pr]; jo[ww==0]=0
        n0=normale(X,f); tg=np.roll(X.reshape(nt,S.NA,3),-1,1)-np.roll(X.reshape(nt,S.NA,3),1,1); tg=tg.reshape(-1,3); tg-=n0*(tg*n0).sum(1)[:,None]; tg/=np.linalg.norm(tg,axis=1)[:,None]
        tv=np.gradient(X.reshape(nt,S.NA,3),axis=0).reshape(-1,3); sg=np.sign((np.cross(n0,tg)*tv).sum(1)); 
        at={'POSITION':(X[ix].astype(np.float32),'VEC3'),'NORMAL':(n0[ix].astype(np.float32),'VEC3'),'TANGENT':(np.c_[tg,sg][ix].astype(np.float32),'VEC4'),'TEXCOORD_0':(uv,'VEC2'),'COLOR_0':(np.ones((len(ix),4),np.float32),'VEC4'),'JOINTS_0':(jo[ix].astype(np.uint16),'VEC4'),'WEIGHTS_0':(ww[ix].astype(np.float32),'VEC4')}
        tr=[{'POSITION':g.aggiungi(j,dati,d[ix].astype(np.float32),'VEC3',34962),'NORMAL':g.aggiungi(j,dati,(normale(X+d,f)-n0)[ix].astype(np.float32),'VEC3',34962)} for d in o['mo']]
        j['meshes'].append({'name':f'braccio_nudo_{s}','weights':[0.]*len(ANG),'extras':{'targetNames':[f'piega{x}' for x in ANG]},'primitives':[{'attributes':{k:g.aggiungi(j,dati,v,t,34962) for k,(v,t) in at.items()},'indices':g.aggiungi(j,dati,fn.reshape(-1).astype(np.uint32),'SCALAR',34963),'targets':tr}]})
        j['nodes'].append({'name':f'braccio_nudo_{s}','mesh':len(j['meshes'])-1,'skin':j['nodes'][rif]['skin']}); su['children'].append(len(j['nodes'])-1)
        for m in j['meshes']:   # la mano vera comincia al polso
            if m['name'].startswith('wren_mano_'+s) and '_l' not in m['name']:
                p=m['primitives'][0]; J=g.leggi(j,dati,p['attributes']['JOINTS_0']); tw=np.isin(J,[ossa.index(f'DEF-forearm{x}.{l}') for x in('','.tw1','.tw2','.tw3')]); J[tw]=ossa.index(f'DEF-forearm.g{NG}.{l}'); p['attributes']['JOINTS_0']=g.aggiungi(j,dati,J,'VEC4',34962); CO=g.leggi(j,dati,p['attributes']['COLOR_0']); pieno_=np.iinfo(CO.dtype).max if CO.dtype.kind=='u' else 1.; k_=1-sf(240,275,o['Pm'][:,0]); CO[:,3]=CO[:,3]*(1-k_)+np.maximum(CO[:,3],pieno_*.97)*k_; vecchio=j['accessors'][p['attributes']['COLOR_0']]; p['attributes']['COLOR_0']=g.aggiungi(j,dati,CO,'VEC4',34962); j['accessors'][-1].update({'normalized':True} if vecchio.get('normalized') else {}); F=g.leggi(j,dati,p['indices']).reshape(-1,3); F=F[(o['Pm'][F.astype(int)][:,:,0]>225).all(1)]; p['indices']=g.aggiungi(j,dati,F.reshape(-1),'SCALAR',34963)
    teste=np.linalg.inv(inv.transpose(0,2,1))[:,:3,3]
    for mm in j['meshes']:   # la giacca si ferma a mezzo braccio, per vederlo
        if mm['name'].startswith('w_giacca') and '_l' not in mm['name']:
            for p in mm['primitives']:
                P=g.leggi(j,dati,p['attributes']['POSITION']); F=g.leggi(j,dati,p['indices']).reshape(-1,3); W=pesi({k:g.leggi(j,dati,p['attributes'][k]) for k in('JOINTS_0','WEIGHTS_0')},len(ossa)); via=np.zeros(len(P),bool)
                for l in 'LR':
                    sp,go=(teste[ossa.index(f'DEF-{x}.{l}')] for x in('upper_arm','forearm')); x=(go-sp)/np.linalg.norm(go-sp); su_=W[:,[i for i,n in enumerate(ossa) if n.endswith('.'+l) and any(q in n for q in('arm','elbow','cuff'))]].sum(1)
                    via|=((P-go)@x>-.165)&(su_>.5)
                F=F[~via[F.astype(int)].any(1)]; F=F if len(F) else np.zeros((1,3),np.uint16); p['indices']=g.aggiungi(j,dati,F.reshape(-1),'SCALAR',34963)
    g.salva(j,dati,sys.argv[1])
    # pose di prova per Godot: rotazione locale di avambraccio e mano
    m=Modello(D+'wren_intero.glb'); po={}
    for l in 'LR':
        L=Lato(m,l); u,fo,h=(m.rest[m.b(f'DEF-{x}.{l}')][:3,:3] for x in('upper_arm','forearm','hand'))
        for p,gi in((5,0),(45,0),(90,0),(90,80),(128,60),(90,-60)):
            R1=L.rot_piega(np.radians(p)-L.beta); loc=u.T@R1@fo; tot=(gi+90)*(1 if l=='R' else -1); lh=fo.T@h; hh=R.from_rotvec([0,0,0]).as_matrix(); Rt=R1@L.giro(L.Fa,gi+90)
            po[f'{l}_{p}_{gi}']={f'DEF-forearm.{l}':R.from_matrix(loc).as_quat().tolist(),f'DEF-hand.{l}':R.from_matrix((R1@fo).T@Rt@h).as_quat().tolist()}
    json.dump(po,open('pose.json','w'))
