"""Stoffe del vestito 2: gilet di lana trapuntato, camicia di lino, lacci e stivali di cuoio, pantaloni con toppe. Classi per texel dal colore della base, disegno nello spazio del modello."""
import numpy as np,json,sys
from PIL import Image
from numba import njit,prange
from scipy.ndimage import gaussian_filter,distance_transform_edt,binary_opening,binary_dilation
J={k:np.array(v,'f4') for k,v in json.load(open('raw/v2_giunti.json')).items()}; N=4096
@njit(parallel=True)
def rumore(P,I,f,seed):
    H,W=I.shape; o=np.zeros((H,W),np.float32)
    for y in prange(H):
        for x in range(W):
            if I[y,x]<0: continue
            q=P[y,x]*f; i0=np.floor(q[0]);j0=np.floor(q[1]);k0=np.floor(q[2]); a=q[0]-i0;b=q[1]-j0;c=q[2]-k0; a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c); s=0.
            for i in (0,1):
                for j in (0,1):
                    for k in (0,1):
                        n=(int(i0)+i)*374761393+(int(j0)+j)*668265263+(int(k0)+k)*2147483647+seed*144269; n=(n^(n>>13))*1274126177; n=n^(n>>16); s+=((n&0xffff)/65535.)*(a if i else 1-a)*(b if j else 1-b)*(c if k else 1-c)
            o[y,x]=s*2-1
    return o
def hsh(i,s): 
    n=(i.astype('i8')*374761393+s*668265263)&0x7fffffff; n=(n^(n>>13))*1274126177&0x7fffffff; return ((n^(n>>16))&0xffff)/65535.
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def L(p): return np.asarray(Image.open(p).convert('RGB'))[::-1]
from scipy.spatial import cKDTree
k=int(sys.argv[1]); z=np.load(f'tex/basso{k}_texel.npz'); P,M,I=z['P'],z['M'],z['I']; ok=I>=0
col=L(f'tex/col{k}.png').astype('f4'); nor=L(f'tex/nor{k}.png').astype('f4')/127.5-1; ao=np.asarray(Image.open(f'tex/ao{k}.png').convert('L').resize((N,N),Image.BICUBIC))[::-1].astype('f4')/255
X,Y,Z=P[...,0],P[...,1],P[...,2]; aX=abs(X); R,G,B=[gaussian_filter(col[...,i],1.3) for i in range(3)]; rg=R/np.maximum(G,1); gb=G/np.maximum(B,1); rb=rg*gb; lum=R*.3+G*.59+B*.11
op=lambda m,n=2:binary_opening(m,iterations=n)
brac=(aX>.185); w_=gaussian_filter(ok.astype('f4'),6)+1e-4; rgs=gaussian_filter(np.where(ok,rg,0).astype('f4'),6)/w_
crema=ok&(Z>.99)&((rg>1.06)&(gb<1.36)&(lum>88)|brac&(rgs>1.012))
crema&=~((aX<.09)&(Y<-.05)&(gb>1.42))
lacci=ok&~brac&(Y<-.05)&(aX<.085)&(Z>.927)&(Z<1.34)&(rg>1.22)&(gb>1.40)&(Y<np.where(Z<.93,-.112,-1e9)+np.where(Z<.93,0,2e9))
lacci=binary_dilation(op(lacci,1),iterations=1)&ok
stiv=ok&((Z<.345)|((Z<.392)&(rb>2.02))); stiv=op(stiv,3)
pant=ok&~stiv&~lacci&((Z<.80)&(rg>1.10)|(Z<.985)&(rg>1.14)|(Z<.74))
crema|=ok&(Z>1.315)&(aX<.115)&((M[...,0]*X+M[...,1]*(Y-.0))<-.15*np.hypot(X,Y))&~lacci&(rg>.9)
punte=ok&(Z>1.304)&(Z<1.352)&(aX<.036)&(Y<-.055)&~lacci; crema|=punte; ao=np.where(punte,np.maximum(ao,.72),ao)
verde=ok&~(crema|lacci|stiv|pant); crema&=~lacci
f1=rumore(P,I,38.,1); f2=rumore(P,I,120.,2); f3=rumore(P,I,420.,3); f4=rumore(P,I,1100.,4); mac=.6*f1+.4*f2
C=np.zeros_like(col); h=np.zeros((N,N),'f4'); ro=np.full((N,N),.88,'f4'); me=np.zeros((N,N),'f4')
def rel(m,e,lo=.55,hi=1.3): return np.clip(lum/np.median(lum[m][::7]),lo,hi)**e
ang=np.arctan2(X,-(Y-.02))
if verde.any():
    # lana a trama larga
    lu,gi=Z,ang*.15; pt=.0021; a,b=lu/pt+.12*f2,gi/pt+.12*f2; ia,ib=np.floor(a),np.floor(b); w1=np.sin(np.pi*(a-ia)); w2=np.sin(np.pi*(b-ib)); par=((ia+ib)%2)>0; hw=np.where(par,np.maximum(w1,.55*w2),np.maximum(w2,.55*w1)); tin=(hsh(ia,5)-.5)*np.where(par,1,.35)+(hsh(ib,9)-.5)*np.where(par,.35,1)
    c=np.array([98,108,78],'f4')*(rel(verde,.55)*(1+.10*mac+.05*f3+.10*tin)*(.86+.17*hw))[...,None]; c*=1+np.array([.05,.01,-.06],'f4')*(f1*.8)[...,None]
    hh=.00016*hw+.00006*f3; rr=.90+.04*f2-.03*hw
    # trapuntatura a rombi, in fase con le pieghe gia' modellate
    ps=.0967; qw=ss(abs(M[...,1]),.42,.66)*(aX<.150)*np.where(M[...,1]>0,.35,1)  # rombi grandi come le pieghe del modello; dietro appena accennati, come nella tavola
    s=np.ones_like(Z)
    for kk in (1.3,-1.3):
        u=(Z-kk*aX-.972)/ps; d=abs(u-np.round(u))*ps/np.hypot(1,1.3); s=np.minimum(s,d)
    sol=np.exp(-(s/.0017)**2)*qw; bomb=np.clip(s/.013,0,1)**.6*qw
    along=(Z*.8+aX*.6)*2*np.pi/.0062; pu=np.exp(-(s/.0009)**4)*ss(np.sin(along),-.2,.2)*qw
    c*=(1-.17*sol-.09*(1-bomb)*qw+.04*bomb)[...,None]; c=c*(1-.40*pu[...,None])+np.array([60,68,46],'f4')*.40*pu[...,None]; hh+=.0016*bomb-.0008*sol+.0001*pu
    # cucitura del bordo
    alt=ok&~verde; sp=P[alt][::29]
    ds=np.full((N,N),1.,'f4'); 
    if len(sp): ds[verde]=cKDTree(sp).query(P[verde],distance_upper_bound=.012,workers=-1)[0]
    ds=np.minimum(ds,1); cu=np.exp(-((ds-.0062)/.0010)**2); da=ss(np.sin((Z+gi)*2*np.pi/.0070),-.25,.15); c*=(1-.30*cu-.12*(ds<.004))[...,None]; pn=(cu*da)[...,None]; c=c*(1-.6*pn)+np.array([134,140,104],'f4')*.6*pn; hh+=.0002*cu*da-.0002*cu
    # cucitura centrale dietro
    cd=np.exp(-(X/.0012)**2)*(M[...,1]>.4); c*=(1-.45*cd)[...,None]; hh-=.0004*cd
    orl=ss(.93-Z,0,.10); c*=(1-.12*orl*(.6+.6*f2))[...,None]
    # filo d'oro: solo il fianco sinistro
    A0=1.02+.05*np.sin((Z-1.0)*9); lin=abs(ang-A0)*.135; zona=(X>0)*ss(Z,.990,.996)*(1-ss(Z,1.205,1.212)); so=np.exp(-(lin/.0019)**2)*zona
    ph=Z/.0074+.20*f2; iph=np.floor(ph); fra=ph-iph; lp=.70+.20*(hsh(iph,3)-.5); dash=ss(fra,.02,.10)*(1-ss(fra,lp,lp+.10)); off=(hsh(iph,7)-.5)*.0010; gw=np.exp(-((lin+off)/.0014)**4)*dash*zona; tw=np.sin((Z/.0012+lin/.0009)*2*np.pi)
    c*=(1-.45*so)[...,None]; c=c*(1-gw[...,None])+np.array([236,180,56],'f4')*(1+.16*tw)[...,None]*gw[...,None]; hh+=-.00035*so+gw*(.0006+.00008*tw); rr=rr*(1-gw)+.34*gw
    # occhielli d'ottone brunito ai capi dei lacci
    if lacci.any() and k==0:
        ml=lacci&(Z>.99); pl=P[ml]
        for sg in (1,-1):
            q=pl[pl[:,0]*sg>0]; zb=np.arange(.99,1.28,.004); e=np.array([q[abs(q[:,2]-t)<.002][:,0].max() if False else (abs(q[abs(q[:,2]-t)<.002][:,0]).max() if (abs(q[:,2]-t)<.002).sum()>8 else 0) for t in zb])
            pk=[i for i in range(2,len(zb)-2) if e[i]>.018 and e[i]<.055 and e[i]>=e[i-2:i+3].max()]; last=-1; 
            for i in pk:
                if zb[i]-last<.018: continue
                last=zb[i]; n0=q[np.argmin(abs(abs(q[:,0])-e[i])+abs(q[:,2]-zb[i]))]; cen=np.array([sg*(e[i]+.0015),n0[1]+.002,zb[i]]); dd=np.hypot(X-cen[0],Z-cen[2])+(abs(Y-cen[1])>.02)*1.; an=np.exp(-((dd-.0042)/.0011)**4)*verde; bu=(dd<.0032)&verde
                c=c*(1-an[...,None])+np.array([124,94,58],'f4')*an[...,None]; c=np.where(bu[...,None],np.array([34,28,22],'f4'),c); hh+=.0004*an; rr=rr*(1-an)+.42*an; me=np.maximum(me,an*.8); print('occhiello',np.round(cen,3))
    me=np.where(verde,np.maximum(me,gw*.75),0); C=np.where(verde[...,None],c,C); h=np.where(verde,hh,h); ro=np.where(verde,rr,ro)
if crema.any():
    lu=Z.copy(); gi=ang*.13
    for s_,n in ((1,'L'),(-1,'R')):
        a,b=J['DEF-upper_arm.'+n],J['DEF-hand.'+n]; dr=(b-a)/np.linalg.norm(b-a); d=P-a; t=d@dr; m=(X*s_>.14)&(Z<1.33); u=np.array([0,-1,0.],'f4'); u-=dr*(u@dr); u/=np.linalg.norm(u); w=np.cross(dr,u); q=d-t[...,None]*dr; an=np.arctan2(q@w*s_,q@u); lu=np.where(m,t,lu); gi=np.where(m,an*.058,gi)
    pt=.0014; a,b=lu/pt+.15*f2,gi/pt+.15*f2; ia,ib=np.floor(a),np.floor(b); par=((ia+ib)%2)>0; hw=np.where(par,np.sin(np.pi*(a-ia)),np.sin(np.pi*(b-ib))); fi=(hsh(ia,5)-.5)*par+(hsh(ib,9)-.5)*(~par); nodi=np.clip(rumore(P*np.array([1,1,1],'f4'),I,260.,21)-.45,0,1)
    rc=rel(crema,.55,.5,1.2); rc=np.where(punte,np.maximum(rc,.86),rc); c=np.array([206,184,150],'f4')*(rc*(1+.05*mac+.03*f3+.05*fi)*(.93+.08*hw)*(1-.12*nodi))[...,None]; c*=1+np.array([.0,-.012,-.05],'f4')*(np.clip(f1,-1,1))[...,None]
    # aloni caldi nelle pieghe
    c*=1-np.clip(1-rel(crema,1,.5,1.),0,1)[...,None]*np.array([.0,.10,.22],'f4')
    C=np.where(crema[...,None],c,C); h=np.where(crema,.00009*hw+.00004*f3,h); ro=np.where(crema,.90+.03*f2,ro)
if lacci.any():
    ve=np.sin((X+Z)*2*np.pi/.0030+2*f2); c=np.array([108,66,44],'f4')*(rel(lacci,.7,.5,1.5)*(1+.10*mac+.10*f3+.06*ve))[...,None]; C=np.where(lacci[...,None],c,C); h=np.where(lacci,.00006*f3+.00004*ve,h); ro=np.where(lacci,.60,ro)
if pant.any():
    sx_=np.sign(X); gi=np.arctan2(X-.096*sx_,-(Y-.01))*.07; pt=.0021; a,b=Z/pt,gi/pt; dg=a+b+.12*f2; idg=np.floor(dg); tw=np.sin(np.pi*(dg-idg)); fil=(hsh(np.floor(a),4)-.5)*.6+(hsh(idg,6)-.5)
    rp=np.clip(lum/62.,.5,1.4)**.75; c=np.array([86,63,47],'f4')*(rp*(1+.11*mac+.08*f4+.06*fil)*(.90+.12*tw))[...,None]; hh=.00013*tw+.00007*f4
    aa=np.arctan2((X-.098*sx_)*sx_,-(Y-.012)); fro=(M[...,1]<.1)*ss(-M[...,1],-.05,.15); wob=.0016*f1
    # toppa del ginocchio: bordo ripiegato e punti a mano
    dx=.96-abs(aa-.02); dz=np.minimum(Z-.404,.548-Z)+wob; dd=np.minimum(dx*.068+wob,dz); dd=np.where((fro>0)&(aX>.02),dd,-1); den=ss(dd,-.0006,.0006); bo=np.exp(-((dd-.0004)/.0011)**2)
    t2=np.sin(np.pi*((a-b)+.12*f3)); top=np.array([92,66,47],'f4')*(rp*(1+.13*mac+.08*f4)*(.87+.17*t2)*(1+.16*np.exp(-((Z-.47)/.04)**2)*ss(-M[...,1],.4,.9)))[...,None]
    c=c*(1-den[...,None])+top*den[...,None]; c*=(1-.42*bo)[...,None]; hh=hh+den*.0005-bo*.0002
    al=np.where(dx*.068<dz,Z,aa*.068); ph=al/.0098; sti=np.exp(-((ph-np.round(ph))/.20)**4)*ss(dd,-.0012,-.0004)*(1-ss(dd,.0052,.0062)); c=c*(1-.80*sti[...,None])+np.array([44,31,23],'f4')*.80*sti[...,None]; hh+=.0003*sti
    sl=np.where(M[...,0]*sx_>.72,abs(Y-.012-.10*np.clip(.42-Z,0,.2)),1.); cu=np.exp(-(sl/.0011)**2)*(Z<.80); pn=np.exp(-((sl-.0045)/.0008)**2)*ss(np.sin(Z*2*np.pi/.0075),-.2,.2)*(Z<.80); c*=(1-.42*cu)[...,None]; c=c*(1-.6*pn[...,None])+np.array([128,100,74],'f4')*.6*pn[...,None]; hh+=-.0003*cu+.0002*pn
    fan=ss(.46-Z,0,.10); c=c*(1-fan[...,None]*.14)+np.array([112,88,62],'f4')*(fan*.14*(1+.5*f2))[...,None]
    C=np.where(pant[...,None],c,C); h=np.where(pant,hh,h); ro=np.where(pant,.91+.04*f2,ro)
if stiv.any():
    sx_=np.sign(X); cr=(1-abs(rumore(P,I,260.,8)))**6; cr2=(1-abs(rumore(P,I,70.,9)))**9; ris=ss(Z,.300,.306); base=np.array([104,70,46],'f4')*(1-ris[...,None])+np.array([116,78,50],'f4')*ris[...,None]
    sca=ss(.098-Z,0,.02); base=base*(1-sca[...,None])+np.array([84,60,46],'f4')*sca[...,None]
    c=base*(rel(stiv,.85,.45,1.55)*(1+.17*mac+.10*f3+.06*f4-.16*cr-.06*cr2))[...,None]; pol=ss(.080-Z,0,.06); c=c*(1-.28*pol[...,None])+np.array([128,104,78],'f4')*(.28*pol*(1+.6*f2))[...,None]
    hh=-.00013*cr-.00025*cr2+.00005*f4; rr=.58+.10*f2+.15*pol
    gi=np.arctan2(X-.112*sx_,-(Y-.05))*.055
    for zc,am in ((.3135,1.),(.3765,.8)):
        g=np.exp(-((Z-zc-.002*np.sin(gi*60))/.0011)**2)*am; p=g*ss(np.sin(gi*2*np.pi/.0085),-.2,.2); c*=(1-.35*g)[...,None]; c=c*(1-.8*p[...,None])+np.array([176,134,88],'f4')*.8*p[...,None]; hh+=.0003*p-.0002*g
    sl=np.where(M[...,0]*sx_>.6,abs(Y-.052),1.)*1.; cu=np.exp(-(sl/.0012)**2)*(Z>.10)*(Z<.30); c*=(1-.45*cu)[...,None]; hh-=.0004*cu
    for o in (.0042,): 
        p=np.exp(-((sl-o)/.0008)**2)*ss(np.sin(Z*2*np.pi/.0072),-.2,.2)*(Z>.10)*(Z<.30); c=c*(1-.7*p[...,None])+np.array([166,126,84],'f4')*.7*p[...,None]; hh+=.0002*p
    suo=Z<.014; c=np.where(suo[...,None],c*.6,c); C=np.where(stiv[...,None],c,C); h=np.where(stiv,hh,h); ro=np.where(stiv,rr,ro)
print('classi',k,{n:round(float(m.mean()/ok.mean()),3) for n,m in (('verde',verde),('crema',crema),('lacci',lacci),('pant',pant),('stiv',stiv))})
# valore misurato gioco/tavola, classe per classe (lineare)
gw_=gw if verde.any() else np.zeros_like(Z)
for m,g in ((verde,(.62,.55,.58)),(crema,(.67,.65,.67)),(lacci,(.62,.58,.56)),(pant,(.67,.57,.49)),(stiv,(.57,.52,.46))): C=np.where((m&(gw_<.4))[...,None],C*np.array(g,'f4')**(1/2.2),C)
a_=np.clip(ao,0,1); C=C*(1-(1-a_)[...,None]*np.array([.44,.50,.54],'f4')); C=np.clip(C,0,255)
bad=nor[...,2]<.55; nor[bad]=(0,0,1); hx=np.zeros_like(h); hy=np.zeros_like(h); hx[:,1:-1]=(h[:,2:]-h[:,:-2])/2; hy[1:-1]=(h[2:]-h[:-2])/2
bc=np.zeros_like(ok)
for m in (verde,crema,lacci,pant,stiv): bc|=m^binary_dilation(m,iterations=1)
lib=(distance_transform_edt(ok)>1.6)&~bc; px=2575.; sx=np.where(lib,hx*px,0); sy=np.where(lib,hy*px,0); q=np.sqrt(sx*sx+sy*sy); lim=np.minimum(1,.8/np.maximum(q,1e-6)); nx=nor[...,0]/nor[...,2]-sx*lim; ny=nor[...,1]/nor[...,2]-sy*lim; nn=np.stack([nx,ny,np.ones_like(nx)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
i=distance_transform_edt(~ok,return_distances=False,return_indices=True); far=lambda A:A[i[0],i[1]]
nm=('Giacca','Gambe')[k]; sv=lambda A,t:Image.fromarray(far(np.clip(A,0,255).astype('u1'))[::-1]).save(f'tex/T_Wren_{nm}_{t}.png',compress_level=2)
sv(C,'BC'); sv(nn*127.5+127.5,'N'); sv(np.stack([a_,np.clip(ro,.2,1),me],-1)*255,'ORM'); print(nm,'ok')
