"""Stoffe del vestito 1 costruite nello spazio del modello: lino, lana, cuoio, cuciture dorate. Il disegno segue il corpo e non le UV."""
import numpy as np,json
from PIL import Image
from numba import njit,prange
from scipy.ndimage import gaussian_filter,distance_transform_edt,binary_opening,binary_dilation
J={k:np.array(v,'f4') for k,v in json.load(open('raw/v1_giunti.json')).items()}; N=4096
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
for k in (0,1):
    z=np.load(f'tex/basso{k}_texel.npz'); P,M,I=z['P'],z['M'],z['I']; ok=I>=0
    col=L(f'tex/col{k}.png').astype('f4'); nor=L(f'tex/nor{k}.png').astype('f4')/127.5-1; ao=np.asarray(Image.open(f'tex/ao{k}.png').convert('L').resize((N,N),Image.BICUBIC))[::-1].astype('f4')/255
    X,Y,Z=P[...,0],P[...,1],P[...,2]; R,G,B=[gaussian_filter(col[...,i],1.2) for i in range(3)]; rb=R/np.maximum(B,1)
    # coordinate di filato: lungo l'arto e attorno
    W=np.load('raw/v1_pesi.npz'); lungo=Z.copy(); ang=np.arctan2(X,-(Y-.02)); giro=ang*.150
    if k==0:
        for s,n in ((1,'L'),(-1,'R')):
            a,b,e=J['DEF-upper_arm.'+n],J['DEF-hand.'+n],J['DEF-forearm.'+n]; dr=(b-a)/np.linalg.norm(b-a); d=P-a; t=d@dr; m=(X*s>.150+.30*np.clip(1.30-Z,0,.4)*.35)&(t>-.03)&(X*s>.12); 
            u=np.array([0,-1,0.],'f4'); u-=dr*(u@dr); u/=np.linalg.norm(u); w=np.cross(dr,u); q=d-t[...,None]*dr; an=np.arctan2(q@w*s,q@u); lungo=np.where(m,t,lungo); giro=np.where(m,an*.050,giro)
            if s==1: brc=m; tb=np.where(m,t,0); ab=np.where(m,an,0)
            else: brc=brc|m; tb=np.where(m,t,tb); ab=np.where(m,an,ab)
    else:
        for s in (1,-1): m=X*s>0; giro=np.where(m,np.arctan2(X-.098*s,-(Y-.02))*.066,giro)
    f1=rumore(P,I,38.,1); f2=rumore(P,I,120.,2); f3=rumore(P,I,420.,3); f4=rumore(P,I,1100.,4); mac=.6*f1+.4*f2
    C=np.zeros_like(col); h=np.zeros((N,N),'f4'); ro=np.full((N,N),.85,'f4'); me=np.zeros((N,N),'f4'); lum=(R*.3+G*.59+B*.11)
    if k==0:
        chiaro=binary_opening((rb<1.95)&(R>122)&(Z<1.31)&(Z>.98)&(abs(X)<.035)&(Y<-.08),iterations=2)
        scuro=(R<118)&(rb<2.22); scuro&=((abs(X)<.050+.30*np.clip(1.0-Z,0,1))&(Y<-.05))|(Z<np.where(abs(X)>.12,.862,.838))|((Z>1.325)&(abs(X)<.080))|((abs(X)>.33)&(Z<.96)); scuro=binary_dilation(binary_opening(scuro,iterations=5),iterations=2)&ok&~chiaro
        from scipy.ndimage import label
        vx=np.zeros_like(P,'i4'); vx[scuro]=((P[scuro]+[.5,.3,.1])/.004).astype('i4'); gr=np.zeros((260,160,480),bool); gr[tuple(vx[scuro].T)]=True; lb,_=label(gr,np.ones((3,3,3))); cn=np.bincount(lb.ravel()); cn[0]=0; print('gruppi di cuoio',np.sort(cn)[::-1][:14]); buoni=cn>200; tmp=scuro.copy(); scuro=np.zeros_like(tmp); scuro[tmp]=buoni[lb[tuple(vx[tmp].T)]]
        tela=ok&~scuro&~chiaro
        pt=.0022; wob=.10*f2; a,b=lungo/pt+wob,giro/pt+wob; ia,ib=np.floor(a),np.floor(b); w1=np.sin(np.pi*(a-ia)); w2=np.sin(np.pi*(b-ib)); par=((ia+ib)%2)>0; hw=np.where(par,np.maximum(w1,.55*w2),np.maximum(w2,.55*w1))
        tin=(hsh(ia,5)-.5)*np.where(par,1,.35)+(hsh(ib,9)-.5)*np.where(par,.35,1); vis=np.clip(hw,0,1)
        base=np.array([170,122,70],'f4'); rel=np.clip(lum/np.median(lum[tela&ok]),.55,1.25)**.75
        C[:]=base*(rel*(1+.085*mac+.05*f3+.075*tin)*(.88+.15*vis))[...,None]
        C*=1+np.array([.02,-.005,-.05],'f4')*(f1*.8)[...,None]
        h=.00016*hw+.00006*f3; ro=.88+.05*f2-.03*vis
        # consumo chiaro ai gomiti e polvere all'orlo
        go=np.where(brc,np.exp(-((tb-.245)/.05)**2)*ss(-np.cos(ab),.1,.9),0); C=C*(1+.10*(go*(.6+.4*f3))[...,None]); orl=ss(.90-Z,0,.09)*~brc; C=C*(1-.16*(orl*(.6+.5*f2))[...,None])
        # cuoio dei bordi e alamari
        cu=np.array([86,56,42],'f4')*(np.clip(lum/np.median(lum[scuro]),.6,1.5)**.7*(1+.12*mac+.10*f3+.06*f4))[...,None]; C=np.where(scuro[...,None],cu,C); h=np.where(scuro,.00009*f3+.00005*f4,h); ro=np.where(scuro,.62+.08*f2,ro)
        ve=np.sin((X*.8+Z*.6)*2*np.pi/.0032+2.2*f2); co=np.array([214,186,144],'f4')*(np.clip(lum/np.median(lum[chiaro]),.6,1.2)**.8*(1+.06*ve+.07*f3))[...,None]; C=np.where(chiaro[...,None],co,C); h=np.where(chiaro,.00004*ve,h); ro=np.where(chiaro,.48,ro)
        # impuntura a 4 mm dal bordo di cuoio
        sp=P[scuro][::23]; ds=np.full((N,N),1.,'f4'); mt=tela&(~brc); ds[mt]=__import__('scipy.spatial',fromlist=['cKDTree']).cKDTree(sp).query(P[mt],distance_upper_bound=.012,workers=-1)[0]; ds=np.minimum(ds,1.); dd=np.where(((Z<.86)&(abs(X)>.045+.35*np.clip(.93-Z,0,1)))|(Z>1.33),giro,Z); cur=np.exp(-((ds-.0045)/.0011)**2)*tela*(~brc); da=ss(np.sin(dd*2*np.pi/.0085),-.25,.15); pun=cur*da
        big=distance_transform_edt(scuro); 
        C=C*(1-.35*(cur*(1-.5*da))[...,None]); C=C*(1-pun[...,None])+np.array([226,190,128],'f4')*pun[...,None]; h+=.00030*pun-.00022*cur
        # filo d'oro del rilegatore: fianchi davanti e maniche
        xs=.098+.055*np.clip((Z-1.03)/.14,0,1)**2*.4+np.clip(1.0-Z,0,1)*.16+.0012*np.sin(Z*90); fr=ss(-M[...,1],.15,.45); g1=(abs(X)-xs)
        lin=np.where(brc|(Z<.835)|(Z>1.165),1,abs(g1)); al1=Z
        ang0=.42+.10*np.sin(tb*26); g2=(ab-ang0)*.050; lin2=np.where(brc&(tb>.06)&(tb<.385),abs(g2),1); lin=np.minimum(np.where(fr>.2,lin,1),lin2); al=np.where(lin2<.02,tb,al1)
        sol=np.exp(-(lin/.0016)**2); ph=al/.0072+.20*f2; iph=np.floor(ph); fra=ph-iph; lenp=.66+.22*(hsh(iph,3)-.5); dash=ss(fra,.02,.10)*(1-ss(fra,lenp,lenp+.10)); off=(hsh(iph,7)-.5)*.0010
        gw=np.exp(-((lin+off)/.00095)**4)*dash*tela; tw=np.sin((al/.0012+lin/.0009)*2*np.pi)
        C=C*(1-.42*(sol*tela)[...,None]); C=C*(1-gw[...,None])+np.array([232,178,58],'f4')*(1+.16*tw)[...,None]*gw[...,None]; h+=-.00035*sol*tela+gw*(.00055+.00008*tw); ro=ro*(1-gw)+.34*gw; me=gw*.75
        inn=(abs(X)<.30*(.995-Z)+.003)&(Z>.81)&(Z<.975)&(Y<-.08)&(Y>-.1265-.09*np.clip(Z-.90,0,1)); inn=binary_dilation(inn,iterations=2)&ok&~scuro
        C=np.where(inn[...,None],np.array([80,65,59],'f4')*(1+.09*mac+.06*f4)[...,None],C); h=np.where(inn,.00006*f4,h); me=np.where(inn,0,me)
        print('classi',tela.mean(),scuro.mean(),chiaro.mean(),'oro',gw.mean())
    else:
        stiv=((Z<.150)|((Z<.185)&(rb>1.72))); stiv=binary_opening(stiv,iterations=2)
        pt=.0021; a,b=lungo/pt,giro/pt; dg=a+b+.12*f2; idg=np.floor(dg); tw=np.sin(np.pi*(dg-idg)); fil=(hsh(np.floor(a),4)-.5)*.6+(hsh(idg,6)-.5)
        pa=~stiv; med=np.median(lum[pa&ok]); C[:]=np.array([82,67,61],'f4')*(np.clip(lum/med,.6,1.35)**.8*(1+.10*mac+.08*f4+.11*fil)*(.84+.2*tw))[...,None]
        gin=np.exp(-((Z-.43)/.055)**2)*ss(-M[...,1],.0,.7); C=C*(1+.17*(gin*(.7+.5*f3))[...,None]); fan=ss(.30-Z,0,.14); C=C*(1-fan[...,None]*.25)+np.array([104,84,64],'f4')*(fan*.25*(1+.5*f2))[...,None]
        h=.00013*tw+.00007*f4; ro=.90+.04*f2
        # cucitura laterale dei pantaloni
        sl=abs(np.where(X>0,1,-1)*(Y-.012-.10*np.clip(.42-Z,0,.2)))*(M[...,0]*np.sign(X)>.75)+1.*(M[...,0]*np.sign(X)<=.75); cu=np.exp(-(sl/.0011)**2)*pa*(Z<.80); pn=np.exp(-((sl-.0045)/.0008)**2)*ss(np.sin(Z*2*np.pi/.0075),-.2,.2)*pa*(Z<.80)*(sl<.1); C=C*(1-.4*cu[...,None]); C=C*(1-.6*pn[...,None])+np.array([128,108,88],'f4')*.6*pn[...,None]; h+=-.0003*cu+.0002*pn
        cr=1-abs(rumore(P,I,260.,8)); cr=cr**6; bo=np.array([112,76,50],'f4')*(np.clip(lum/np.median(lum[stiv&ok]),.5,1.5)**.95*(1+.16*mac+.10*f3+.06*f4-.16*cr))[...,None]; pol=ss(.075-Z,0,.06); bo=bo*(1-.30*pol[...,None])+np.array([126,102,76],'f4')*(.30*pol*(1+.6*f2))[...,None]
        suo=Z<.014; bo=np.where(suo[...,None],bo*.62,bo); C=np.where(stiv[...,None],bo,C); h=np.where(stiv,-.00013*cr+.00005*f4,h); ro=np.where(stiv,.58+.10*f2+.15*pol,ro)
    # ombra calda nelle pieghe
    a_=np.clip(ao,.0,1); C=C*(1-(1-a_)[...,None]*np.array([.42,.50,.54],'f4'))
    C=np.clip(C,0,255)
    # normale: cottura della forma piu' rilievo del tessuto
    bad=nor[...,2]<.55; nor[bad]=(0,0,1); hx=np.zeros_like(h); hy=np.zeros_like(h); hx[:,1:-1]=(h[:,2:]-h[:,:-2])/2; hy[1:-1]=(h[2:]-h[:-2])/2
    lib=distance_transform_edt(ok)>1.6; px=2599.; sx=np.where(lib,hx*px,0); sy=np.where(lib,hy*px,0); q=np.sqrt(sx*sx+sy*sy); lim=np.minimum(1,.8/np.maximum(q,1e-6)); nx=nor[...,0]/nor[...,2]-sx*lim; ny=nor[...,1]/nor[...,2]-sy*lim; nn=np.stack([nx,ny,np.ones_like(nx)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
    i=distance_transform_edt(~ok,return_distances=False,return_indices=True); far=lambda A:A[i[0],i[1]]
    nm=('Giacca','Gambe')[k]; sv=lambda A,t:Image.fromarray(far(np.clip(A,0,255).astype('u1'))[::-1]).save(f'tex/T_Wren_{nm}_{t}.png',compress_level=4)
    sv(C,'BC'); sv(nn*127.5+127.5,'N'); sv(np.stack([a_,np.clip(ro,.2,1),me],-1)*255,'ORM'); print(nm,'ok')
