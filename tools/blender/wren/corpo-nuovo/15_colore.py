"""Mappe della pelle del corpo: dettaglio dalle viste (via Tripo), luce finta tolta, tinta presa dal collo e dai polsi approvati. Scrive texture/corpo_*.png"""
import sys,os,pickle,numpy as np,cv2;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q]
from maglia import *;from numba import njit;from scipy.spatial import cKDTree
R=4096;ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));lum=lambda c:c@np.array([.2126,.7152,.0722]);lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
import uvmh
U,FT=uvmh.uv();z=np.load('vol.npz');F=z['f'];V=np.load('corpo.npz')['V'];n=len(V)
@njit
def stendi(uv,val,R,out,pieno):
    for k in range(len(uv)):
        a,b,c=uv[k]*R-.5;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12:continue
        x0=max(0,int(np.floor(min(a[0],b[0],c[0]))));x1=min(R-1,int(np.ceil(max(a[0],b[0],c[0]))));y0=max(0,int(np.floor(min(a[1],b[1],c[1]))));y1=min(R-1,int(np.ceil(max(a[1],b[1],c[1]))))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                w1=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d;w2=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2
                if w0>-.02 and w1>-.02 and w2>-.02:
                    for q in range(val.shape[2]):out[y,x,q]=w0*val[k,0,q]+w1*val[k,1,q]+w2*val[k,2,q]
                    pieno[y,x]=1
tu=np.r_[FT[:,[0,1,2]],FT[:,[0,2,3]]];tv=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]
def campo(x,R=1024):
    """valori per vertice -> immagine (riga 0 in basso), bordi riempiti"""
    x=x.reshape(n,-1);o=np.zeros((R,R,x.shape[1]),'f');p=np.zeros((R,R),'u1');stendi(U[tu].astype('f8'),x[tv].astype('f8'),R,o,p);return riempi(o,p)
def riempi(o,p):
    _,l=cv2.distanceTransformWithLabels(1-p,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);y,x=np.where(p>0);m=np.zeros(l.max()+1,int);m[l[y,x]]=np.arange(len(y));i=m[l];return o[y[i],x[i]]
def su(o):o=cv2.resize(o,(R,R),interpolation=cv2.INTER_LINEAR);return o[:,:,None] if o.ndim==2 else o
A=np.load('cotto_colore.npy').astype('f');C=A[...,:3];p=(A[...,3]>.5).astype('u1')
# stoffa scura dei pantaloncini e buchi: fuori dalla pelle
l=lum(C);bruno=((l<.085)&(p>0)).astype('u1');zt=su(campo(V[:,2]))[:,:,0];xt=su(campo(np.abs(V[:,0])))[:,:,0]
fascia=(zt>.70)&(zt<1.075)&(xt<.235);stoffa=cv2.dilate(cv2.morphologyEx((bruno>0)&fascia,cv2.MORPH_CLOSE,np.ones((25,25),'u1')) if False else cv2.morphologyEx(((bruno>0)&fascia).astype('u1'),cv2.MORPH_CLOSE,np.ones((25,25),'u1')),np.ones((45,45),'u1'))
buio=cv2.dilate(((l<.10)&(p>0)&~fascia).astype('u1'),np.ones((9,9),'u1'));mano=su(campo(np.load('pesi.npz')['W'][:,[i for i,b in enumerate(np.load('pesi.npz')['B']) if str(b).startswith(('DEF-hand','DEF-f_','DEF-thumb'))]].sum(1)))[:,:,0]
buona=((p>0)&(stoffa==0)&(buio==0)).astype('u1');Cp=riempi(C,buona)
# colore per vertice, medio e largo
uvv=np.zeros((n,2));uvv[F.ravel()]=U[FT.ravel()];px=np.clip((uvv*R).astype(int),0,R-1);sm=cv2.blur(Cp,(13,13));cv=sm[px[:,1],px[:,0]];ok=cv2.blur(buona.astype('f'),(13,13))[px[:,1],px[:,0]]
import scipy.sparse as sp
L=sp.identity(n)-lap(F,n);ok=(ok>.7)*(V[:,2]<1.56)*1.
def medio(c,w,k):
    a,b=c*w[:,None],w.copy()
    for _ in range(k):a,b=L@a,L@b
    return a/np.maximum(b,1e-6)[:,None]
cv=np.where(ok[:,None]>0,cv,medio(cv,ok,250));mi=medio(cv,ok+1e-4,4);lo=medio(cv,ok+1e-4,260)
# nelle viste approvate busto, arti e collo sono piu' dorati del volto: la tinta cambia insieme su corpo, collo, polsi e dorso della mano; il volto resta quello approvato
CALDA=np.array([float(q) for q in os.environ.get('CALDA','.96,.95,.84').split(',')])
# tinte approvate agli anelli di collo e polsi
o=pickle.load(open('cucito.pkl','rb'));T='def/texture/';anelli=[]
for k,f in(('testa','volto_colore'),('mano_L','mano_dx_colore'),('mano_R','mano_dx_colore')):
    d=o[k];pi=o['piani']['collo' if k=='testa' else k[-1]];s=np.abs((d['x']-pi[0])@pi[1]);i=np.where(s<(.0008))[0];im=lin(cv2.blur(cv2.imread(T+f+'.png')[:,:,::-1].astype('f')/255,(25,25)));q=np.clip((d['uv'][i]*im.shape[0]).astype(int),0,im.shape[0]-1);c=im[q[:,1],q[:,0]];anelli.append((d['x'][i],c));print(k,'tinta sRGB media',(srgb(c.mean(0))*255).round(),'scarto',(srgb(c).std(0)*255).round(1))
base=np.mean([c.mean(0) for _,c in anelli],0);print('base',(srgb(base)*255).round())
r=mi/lo;rl=lum(r)[:,None];r=(r/rl)**1.15*rl**.45          # la luce dipinta sparisce quasi, restano rossori e toni
r=np.clip(r,.66,1.35);vc=base*r
# verso collo e polsi la tinta diventa quella del pezzo, punto per punto
q=np.zeros((n,3));fis=np.zeros(n,bool)
for x,c in anelli:
    t=cKDTree(x);dd,ii=t.query(V);k=dd<.016;q[k]=np.log(c[ii[k]]/vc[k]);fis|=k
q0=q.copy()
for _ in range(260):q=(L@q)*.995;q[fis]=q0[fis]
vc=vc*np.exp(q)
fine=Cp/np.maximum(su(campo(cv)),.02);fine=cv2.GaussianBlur(fine,(0,0),.8);fl=lum(fine)[:,:,None];fine=(fine/np.maximum(fl,.05))**1.25*np.clip(fl,.5,1.4)**1.15
fine=np.where((buona>0)[:,:,None],fine,1);fine=1+(fine-1)*np.clip(cv2.blur(buona.astype('f'),(41,41))*1.6-.6,0,1)[:,:,None]
vic=su(campo((~fis)*1.-0))[:,:,:1]
# areole: nelle viste ci sono, la media sui punti le cancella
Vx=V;are=np.ones((R,R,3),'f');P3=[su(campo(Vx[:,k])) [:,:,0] for k in range(3)]
for sx in(1,-1):
    i=np.where((np.abs(Vx[:,0]*sx-.107)<.011)&(np.abs(Vx[:,2]-1.323)<.012)&(Vx[:,1]<0))[0];rs=(Vx-medio(Vx,np.ones(n),12))[i]@np.array([0,-1.,0]);c=Vx[i[rs.argmax()]];print('capezzolo',c.round(3));dd=np.sqrt(sum((P3[k]-c[k])**2 for k in range(3)));rng=np.random.default_rng(3);no=cv2.GaussianBlur(rng.normal(size=(R,R)).astype('f'),(0,0),9);no/=no.std();m=1-ls((dd+no*.0006-.0085)/.0055);are*=1+(np.array([.84,.68,.64])-1)*m[:,:,None]
on=np.array([0,V[(np.abs(V[:,0])<.01)&(np.abs(V[:,2]-1.118)<.01)][:,1].min(),1.118]);do=np.sqrt((P3[0]/1.15)**2+(P3[2]-on[2])**2)+np.where(P3[1]<0,0,1);buco=np.exp(-(do/.0052)**2);are*=1-(buco[:,:,None]*np.array([.62,.72,.74]))
# la pelle vera non e' di un colore solo: macchie larghe 1-3 cm, piu' rosse o piu' gialle di pochi punti
rng=np.random.default_rng(7);chi=np.ones((R,R,3))
for s_,a_ in((70,.020),(28,.016),(10,.014)):
    for v_ in((-.2,1,.9),(.9,.9,.9)):
        k=cv2.resize(cv2.GaussianBlur(rng.normal(size=(1024,1024)).astype('f'),(0,0),s_/4),(R,R));k/=k.std();chi*=np.exp(a_*k[:,:,None]*np.array(v_)*(1. if v_[0]<0 else .8))
chi=1+(chi-1)*(.25+.75*vic);are=1+(are-1)*vic
pelle=su(campo(vc))*(1+(fine-1)*np.clip(.35+.65*vic,0,1))
# pieghe e ombre dipinte (sopra il ginocchio, ascelle, girovita): sotto il 5% restano, oltre si spengono. Areole e ombelico vengono dopo
lp=np.log(np.maximum(lum(pelle),.01)).astype('f');z_=cv2.GaussianBlur(lp,(0,0),5)-cv2.GaussianBlur(lp,(0,0),60);pelle=pelle*np.exp(-(np.sign(z_)*np.maximum(np.abs(z_)-.05,0)*.9*vic[:,:,0])[:,:,None])
col=pelle*are*chi;os.makedirs('texture',exist_ok=True)
salva=lambda f,x:cv2.imwrite(f'texture/{f}.png',(np.clip(x[::-1],0,1)*255+.5).astype('u1')[:,:,::-1] if x.ndim==3 else (np.clip(x[::-1],0,1)*255+.5).astype('u1'))
salva('corpo_colore',srgb(col*CALDA))
# stoffa: il bruno della vista, steso oltre l'orlo
sb=((stoffa>0)&(bruno>0)).astype('u1');sb=cv2.erode(sb,np.ones((9,9),'u1'));st=riempi(C,sb);ml=cv2.GaussianBlur(st,(0,0),40);st=np.clip(st/ml,.6,1.5)**.8*np.array([.040,.029,.023]);salva('mutande_colore',srgb(st)[:,:])
# rilievo: quello che la maglia non ha gia', vene ammorbidite
N=np.load('cotto_normale.npy').astype('f')[...,:3]*2-1;rotto=((N[:,:,2]<.72)|(p==0)).astype('u1');rotto=cv2.dilate(rotto,np.ones((9,9),'u1'));xy=N[:,:,:2]*(1-rotto)[:,:,None]
g=lambda s:cv2.GaussianBlur(xy,(0,0),s);arti=su(campo(np.load('pesi.npz')['W'][:,[i for i,b in enumerate(np.load('pesi.npz')['B']) if str(b).startswith(('DEF-forearm','DEF-upper','DEF-elbow','DEF-shin','DEF-thigh','DEF-knee'))]].sum(1)))[:,:,0:1]
xy1=(g(2)-g(16))*.62+(g(16)-g(60))*.75;xy1*=1-.35*arti;xy1*=np.where(stoffa>0,0,1)[:,:,None];orl=su(campo(1-fis*1.))[:,:,:1];xy1*=orl;mez=(1-ls((xt-.006)/.016))*ls((zt-1.16)/.03)*(1-ls((zt-1.47)/.03));xy1*=(1-.85*mez)[:,:,None]   # cresta finta sullo sterno
xs=(g(1.5)-g(60));
def nor(f,xy):z=np.sqrt(np.maximum(1-(xy**2).sum(2),.1));salva(f,np.dstack([xy,z])*.5+.5)
dh=.0042*np.exp(-(do/.0062)**2)*2/.0062**2;sgn=np.sign(np.median(np.diff(P3[0],axis=1)[(do<.02)[:,1:]]));xy1=xy1.astype('f8');xy1[:,:,0]-=sgn*np.where(do<.03,dh*P3[0],0);xy1[:,:,1]-=np.where(do<.03,dh*(P3[2]-on[2]),0);l_=np.linalg.norm(xy1,axis=2);xy1*=np.minimum(1,.8/np.maximum(l_,1e-6))[:,:,None];xy1=xy1.astype('f')
nor('corpo_normale',xy1);nor('mutande_normale',xs*.9)
# ruvidezza: ai tre anelli quella del pezzo approvato, in mezzo pelle appena piu' opaca
rv=np.full(n,.60);fx=np.zeros(n,bool)
for k,f,lu in(('testa','volto_rugosita',.86),('mano_L','mano_dx_rugosita',1.),('mano_R','mano_dx_rugosita',1.)):
    d=o[k];pi=o['piani']['collo' if k=='testa' else k[-1]];i=np.where(np.abs((d['x']-pi[0])@pi[1])<.002)[0];im=cv2.blur(cv2.imread(T+f+'.png')[:,:,1].astype('f')/255,(15,15))*lu;q=np.clip((d['uv'][i]*im.shape[0]).astype(int),0,im.shape[0]-1);c=im[q[:,1],q[:,0]];print(k,'ruvidezza',c.mean().round(3));dd,ii=cKDTree(d['x'][i]).query(V);m=dd<.016;rv[m]=c[ii[m]];fx|=m
r0=rv.copy()
for _ in range(120):rv=.995*(L@rv)+.005*.60;rv[fx]=r0[fx]
salva('corpo_rugosita',np.clip(cv2.resize(campo(rv),(2048,2048))-(cv2.resize(lum(fine),(2048,2048))-1)*.25*cv2.resize(vic[:,:,0],(2048,2048)),0,1).astype('f'))
# tinta del volto: una parte di CALDA su tutto il volto, uguale ovunque, cosi' lineamenti, barba e macchie non cambiano. VOLTO=0 riporta al volto di prima
VOLTO=float(os.environ.get('VOLTO','.6'))
# collo della testa: barba e macchie si spengono negli ultimi 3 cm invece di finire di colpo sulla cucitura. Il volto non cambia
d=o['testa'];s_=(d['x']-o['piani']['collo'][0])@o['piani']['collo'][1];a=np.zeros((R,R,1),'f');pp=np.zeros((R,R),'u1');stendi((d['uv']*1.)[d['i']].astype('f8'),s_[d['i']][:,:,None].astype('f8'),R,a,pp);a=riempi(a,pp)[:,:,0];im=cv2.imread(T+'volto_colore.png').astype('f');k=(.15+.85*ls(a/.035))[:,:,None];k=np.where((pp>0)[:,:,None]|(a[:,:,None]<.03),k,1);sf=cv2.GaussianBlur(im,(0,0),14);im=sf+(im-sf)*k
def scalda(im,w):return srgb(lin(np.clip(im/255,0,1))*(1+(CALDA[::-1]-1)*w[:,:,None]))*255
w=np.where((pp>0)|(a<.03),1-ls((a-.012)/.05),0);w=np.where(a<-.05,1,w);w=np.maximum(w,VOLTO);cv2.imwrite('texture/volto_colore.png',(scalda(im,cv2.GaussianBlur(w.astype('f'),(0,0),6))+.5).clip(0,255).astype('u1'))
d=o['mano_R'];s_=np.abs((d['x']-o['piani']['R'][0])@o['piani']['R'][1]);im=cv2.imread(T+'mano_dx_colore.png').astype('f');M_=im.shape[0];a=np.zeros((M_,M_,1),'f');pp=np.zeros((M_,M_),'u1');stendi((d['uv']*1.)[d['i']].astype('f8'),s_[d['i']][:,:,None].astype('f8'),M_,a,pp);a=riempi(a,pp)[:,:,0];cv2.imwrite('texture/mano_dx_colore.png',(scalda(im,1-.55*ls((a-.01)/.10))+.5).clip(0,255).astype('u1'))
