"""Le otto figure del villaggio."""
from figure import *
pi=np.pi
# ---- disegni di stoffa sulle coordinate del corpo
def quadri(c2,passo=.075,f=.55):
    c2=hexc(c2)
    def d(p,r):
        a=np.arctan2(p[:,0]*np.where(abs(p[:,0])>.2,.35,1),-p[:,1])*.22; u=(a/passo)%1; v=(p[:,2]/passo)%1; w=((u<.36)*.5+(v<.36)*.5)*f; l=((abs(u-.68)<.03)|(abs(v-.68)<.03))*.30
        return (r*(1-w[:,None])+c2*(r.mean(1,keepdims=True)/90)*w[:,None])*(1+l[:,None])
    return d
def fasce(L):
    """L: (z, meta' altezza, hex)"""
    def d(p,r):
        for z,h,c in L: w=(np.clip((h-abs(p[:,2]-z))/.0025+.5,0,1)*.8)[:,None]; r=r*(1-w)+hexc(c)*(r.mean(1,keepdims=True)/70).clip(.5,1.35)*w
        return r
    return d
def righe(c2,passo=.045,f=.35,largo=.22):
    def d(p,r): u=(np.arctan2(p[:,0],-p[:,1])*.17/passo)%1; w=((u<largo)*f)[:,None]; return r*(1-w)+hexc(c2)*w
    return d
# ---- costruttori
def testa_c(s):
    q=s.V[:,O('DEF-head')]>.6; P=s.P[q]; top=P[:,2].max(); h=top-s.R['DEF-head'][0][2]; m=P[P[:,2]>top-h*.55]; return np.array([0,(m[:,1].min()*.35+m[:,1].max()*.65)*1.,top-h*.42]),h
def interp_fi(fi,K):
    """K: {gradi: valore} simmetrico, morbido"""
    a=np.degrees(np.abs(np.arctan2(np.sin(fi),np.cos(fi)))); k=sorted(K); from scipy.interpolate import PchipInterpolator; return PchipInterpolator(k,[K[i] for i in k])(a)
def cuffia(s,bordo,off,nv=14,nu=41,liscio=(1.2,1.6),mx=3,c=None,orecchie=False):
    """punti (nv,nu,3) dalla cima al bordo; bordo = {azimut gradi: angolo polare}"""
    c0,h=testa_c(s); c=c0 if c is None else c; q=s.V[:,O('DEF-head')]>.5
    if not orecchie: ex=q&(s.zona_vert()==0)&(s.P[:,2]<c0[2]+.3*h)&(abs(s.P[:,0])>.82*abs(s.P[q][:,0]).max()); q=q&~ex
    bv=s.bvh(q); fi=np.linspace(0,2*pi,nu); e=np.radians(interp_fi(fi,bordo)); t=np.linspace(.03,1,nv)[:,None]*e[None]; D=np.stack([np.sin(t)*np.sin(fi),-np.sin(t)*np.cos(fi),np.cos(t)],-1); C=np.broadcast_to(c,D.shape)
    r=s.guscio(bv,C,D,off,liscio,mx,.03); r[0]=r[0].mean(); return C+D*r[...,None],fi
def asse(s,z):
    k=[s.R[o][0] for o in('DEF-hips','DEF-spine.001','DEF-spine.002','DEF-spine.003','DEF-neck')]; k=np.array(k); return np.interp(z,k[:,2],k[:,1])
def tronco(s,braccia=.5,gonna=True):
    a=sum(s.V[:,i] for i,o in enumerate(OSSA) if any(k in o for k in('arm','hand','f_','thumb'))); return (a<braccia)&(s.V[:,O('DEF-head')]<.3)
def cilindro(s,fi,za,zb,off,nv=16,sel=None,liscio=(1,1),mx=3,bv=None,cade=False):
    """telo attorno al busto da quota za a zb (scalari o per azimut)"""
    fi=np.asarray(fi); nu=len(fi); t=np.linspace(0,1,nv)[:,None]; z=np.broadcast_to(za,nu)*(1-t)+np.broadcast_to(zb,nu)*t; ch=abs(fi[-1]-fi[0]-2*pi)<1e-6; C=np.stack([0*z,asse(s,z),z],-1); D=np.broadcast_to(np.stack([np.sin(fi),-np.cos(fi),0*fi],-1),C.shape); bv=bv or s.bvh(tronco(s) if sel is None else sel)
    r=s.guscio(bv,C,D,off,liscio,mx,.05,ch)
    if cade: r=np.maximum.accumulate(r,0)
    return C+D*r[...,None]
def lembo(fi,lati,dietro,davanti):
    """lunghezza del mantello attorno al collo: corto sulle braccia, a punta dietro e davanti"""
    g=np.degrees(abs(np.arctan2(np.sin(fi),np.cos(fi)))); return lati+dietro*np.exp(-((g-180)/45)**2)+davanti*np.exp(-((g-10)/22)**2)
def mantello(s,t0,lung,off,fi,nd=9,nv=14,braccia=1.2,giu=.10,allarga=0.,onde=0.,liscio=(1.2,1.6),sel=None,dietro=None):
    """dal collo sulle spalle e giu': cupola + cilindro che cade a piombo"""
    zs=s.R['DEF-upper_arm.L'][0][2]; c0=np.array([0,asse(s,zs-giu),zs-giu]); fi=np.asarray(fi); nu=len(fi); ch=abs(fi[-1]-fi[0]-2*pi)<1e-6
    a=sum(s.V[:,i] for i,o in enumerate(OSSA) if any(k in o for k in('forearm','hand','f_','thumb'))); q=(a<.35)&(s.V[:,O('DEF-head')]<.3) if sel is None else sel
    bv=s.bvh(q); T0=np.radians(np.broadcast_to(t0,nu)); t=np.linspace(0,1,nd)[:,None]; th=T0*(1-t)+pi/2*t; D1=np.stack([np.sin(th)*np.sin(fi),-np.sin(th)*np.cos(fi),np.cos(th)],-1); C1=np.broadcast_to(c0,D1.shape)
    L=np.broadcast_to(lung,nu); u=np.linspace(0,1,nv+1)[1:,None]; C2=np.stack([np.zeros((nv,nu)),np.broadcast_to(c0[1],(nv,nu)),c0[2]-u*L],-1); D2=np.broadcast_to(D1[-1],(nv,nu,3)); C=np.r_[C1,C2];D=np.r_[D1,D2]
    r=s.guscio(bv,C,D,off,liscio,3,.05,ch); r[nd-1:]=np.maximum.accumulate(r[nd-1:],0); k=np.r_[np.zeros(nd),u[:,0]][:,None]; r=r+k*allarga+k*onde*np.sin(fi*9+1.3*np.sin(fi*2)); return C+D*r[...,None]
def anello(s,P,r,img,nome,W_=None,lati=7,su=(0,0,1),**k):
    p,f,uv=tubo(P,r,lati,**k); return s.capo(nome,p,f,uv,img,W_=W_)
def corda_corpo(s,m,dz,off,r,img,nome,fi=None,bv=None):
    """giro di corda di traverso: dalla spalla destra al fianco sinistro (m<0)"""
    fi=np.linspace(0,2*pi,61) if fi is None else fi; z=dz; C=np.repeat([[0,asse(s,z),z]],len(fi),0); D=np.stack([np.sin(fi),-np.cos(fi),m*np.sin(fi)],-1); D/=np.linalg.norm(D,axis=1,keepdims=True); bv=bv or s.bvh(tronco(s,.62)); R=s.raggi(bv,C,D); R=np.where(np.isnan(R),np.nanmean(R),R); R=maximum_filter(R,3,mode='wrap'); R=gaussian_filter1d(R,1.3,mode='wrap')+off; P=C+D*R[:,None]; p,f,uv=tubo(P,r,6,tappi=False,rip=3); return s.capo(nome,p,f,uv,img)
def barba_ciocche(s,n,z0,z1,col,lung,largo=.03,seme=3,xm=.09,su=False):
    """ciocche attaccate alla barba scolpita"""
    rg=RNG(seme); bv=s.bvh(s.V[:,O('DEF-head')]>.5); im=capello(col,seme,f=.09); L=[]
    for i in range(n):
        z=z0+(z1-z0)*(i/(n-1)); f=rg.uniform(-1,1); x=f*xm; h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
        if h[0] is None or h[0].y>.02: continue
        y=h[0].y; l=lung*rg.uniform(.75,1.3)*(1-.40*abs(f)); fa=rg.uniform(0,6.28); am=rg.uniform(.003,.007); q=np.linspace(0,1,7); C=np.stack([(x+f*.006*q)*(1-.22*q)+am*q*np.sin(fa+q*5.2),y-.003+.018*q*q-.008*np.sin(pi*q)-rg.uniform(0,.004),z+.02*(1-q)-l*q],1); p,g,u=ciocca(C,largo*rg.uniform(.55,1.0),.0085,(rg.normal(0,.25),-1,.1),4)
        nf=np.cross(p[g[:,1]]-p[g[:,0]],p[g[:,2]]-p[g[:,0]])[:,1].sum(); g=g[:,::-1] if nf>0 else g; L.append(pezzo('c',p,g,u*.94+.03,im))
    if L: q=unisci('Barba',L); q['W']=peso1('DEF-head',len(q['P'])); s.pz.append(q)
def baffi(s,col,lung=.075,giu=.040,n=7,largo=.017,seme=2):
    rg=RNG(seme); bv=s.bvh(s.V[:,O('DEF-head')]>.5); im=capello(col,seme,f=.09); L=[]; H=s.baffo
    for sx in(-1,1):
        for r in range(3):
            for i in range(n):
                f=i/(n-1); x0=.004+.040*f; z0=H-.004*r+.002-.004*f; C=[]
                for q in np.linspace(0,1,6):
                    x=x0+(lung*(1-.45*f))*q; z=z0-giu*(q**1.5)*(.55+.45*f+.25*r)+rg.normal(0,.0006); h=bv.ray_cast(Vector((sx*x,-1,z)),Vector((0,1,0))); y=h[0].y if h[0] else C[-1][1]; C.append((sx*x,y-.0035-.005*np.sin(np.pi*q)+(.002*r),z))
                C=np.array(C); C[1:-1,1]=np.minimum(C[1:-1,1],(C[:-2,1]+C[2:,1])/2); p,g,u=ciocca(C,largo*rg.uniform(.85,1.15),.0065,(0,-1,.1),4); nf=np.cross(p[g[:,1]]-p[g[:,0]],p[g[:,2]]-p[g[:,0]])[:,1].sum(); L.append(pezzo('b',p,g[:,::-1] if nf>0 else g,u*.94+.03,im))
    q=unisci('Baffi',L); q['W']=peso1('DEF-head',len(q['P'])); s.pz.append(q)
def presa(s,l='R'):
    g=s.R; a=np.mean([g[f'DEF-{f}.02.{l}'][0] for f in('f_index','f_middle','f_ring','f_pinky')],0); b=g[f'DEF-thumb.02.{l}'][1]; k=(g[f'DEF-f_index.01.{l}'][0]-g[f'DEF-f_pinky.01.{l}'][0]); pal=np.mean([g[f'DEF-{f}.01.{l}'][0] for f in('f_index','f_middle','f_ring','f_pinky')],0); return a*.45+b*.25+pal*.30,k/np.linalg.norm(k)
def quota_presa(s,nome_clip='Idle_Staff_Loop'):
    """altezza da terra della presa in quella posa"""
    BR,BT,_=lega(s.R); tt,Q,H,_=clip(nome_clip); c,_=presa(s); return posa(Q[0],H[0],BR,BT,riposo(BR,BT),rapporto(BT),peso1('DEF-hand.R',1),c[None])[0][0,2]
def verticale(s,nome_clip,l='R',fr=0.):
    """direzione, nello spazio di legame della mano, che in quella posa punta in alto"""
    BR,BT,_=lega(s.R); tt,Q,H,_=clip(nome_clip); k=int(fr*(len(tt)-1)); GR,_=fk(q2m(Q[k]),riposo(BR,BT)); h=O('DEF-hand.'+l); v=BR[h]@GR[h].T@np.array([0,1,0]); return G@v
def asta(s,c,d,su,giu,r,img,n=12,storta=0.,lati=8,seme=0):
    t=np.linspace(-giu,su,n); P=c+np.outer(t,d); rg=RNG(seme); 
    if storta: P+=gaussian_filter1d(rg.normal(0,1,(n,3)),1.2,axis=0)*storta
    return tubo(P,r,lati,rip=2,su=(1,0,.1)),P
def cesto(c,rx,ry,h,img,su=1.12,nu=25,nv=9,fondo=True):
    """cesto ovale svasato, asse z, base in c"""
    fi=np.linspace(0,2*pi,nu); L=[]; prof=[(0,.0),(0.,.80),(.06,.90),(.35,1.0),(.75,1.05),(1,su)]; prof=np.array(prof); 
    v=np.linspace(0,len(prof)-1,nv); a=np.interp(v,range(len(prof)),prof[:,0]);b=np.interp(v,range(len(prof)),prof[:,1]); f=lambda k:np.stack([np.outer(b*k,np.sin(fi))*rx,-np.outer(b*k,np.cos(fi))*ry,np.repeat((a*h)[:,None],nu,1)],-1)+c
    A=f(1.);B=f(.90)+[0,0,.006]; FF=griglia(nu,nv); uv=quad_uv(nu,nv)*[1,.999]; L.append((A.reshape(-1,3),FF,uv,img)); L.append((B.reshape(-1,3),FF[:,::-1],uv,img))
    p,g,u=tubo((A[-1]+B[-1])/2,.010*(h/.3)**.5,6,tappi=False,rip=6); L.append((p,g,u,img)); return L
def orienta(L):
    """facce verso l'esterno dei solidi chiusi (volume positivo)"""
    R=[]
    for P,F,uv,im in L: v=np.einsum('ij,ij->i',P[F[:,0]],np.cross(P[F[:,1]],P[F[:,2]])).sum(); R.append((P,F if v>0 else F[:,::-1],uv,im))
    return R
def tubi(L,img): return [(p,f,u,img) for p,f,u in L]
def fibbia(s): pass
# ================= figure
def pim():
    s=Fig('pim','pim'); [s.tinta(z) for z in ZN['pim']]; s.corpo(piedi=(1.,.86))
    rg=RNG(8); m,jj,ii,p=s.tex['testa']; q=np.nonzero((p[:,1]<-.12)&(p[:,2]>.93)&(p[:,2]<1.04)&(s.Z['testa'][jj,ii]==0))[0]
    f=np.array([(sx*(.018+abs(rg.normal(0,.032))),.988+rg.normal(0,.010)+.004) for sx in(-1,1) for _ in range(26)]); dd,k=cKDTree(f).query(p[q][:,[0,2]]); r=rg.uniform(.0011,.0021,len(f))[k]; w=(np.clip((r-dd)/.0006,0,1)*.42)[:,None]; s.img['testa'][jj[q],ii[q]]=s.img['testa'][jj[q],ii[q]]*(1-w)+hexc('#8A4A22')*w
    s.velo((.085,-.15,.975),(.035,.05,.022),'#C8623E',.22); s.velo((0,-.21,.985),(.02,.04,.014),'#C05A38',.22); return s
RUGHE_U=[((.077,1.556),(.092,1.563),(.100,1.566)),((.078,1.549),(.094,1.550),(.103,1.548)),((.077,1.542),(.092,1.536),(.100,1.530)),((.030,1.527),(.050,1.521),(.069,1.527))]
RUGHE_D=[((.071,1.621),(.083,1.628),(.090,1.631)),((.072,1.614),(.085,1.615),(.093,1.613)),((.071,1.607),(.083,1.601),(.091,1.594)),((.068,1.602),(.078,1.592),(.083,1.583)),((.026,1.594),(.044,1.587),(.063,1.593)),((.029,1.587),(.046,1.580),(.062,1.585))]
def attrezzo_asta(s,clip_,su,giu,r,img,l='R',storta=0,seme=0,fr=.0):
    giu=min(giu,quota_presa(s)-.01) if giu>0 else -giu; c,k=presa(s,l); d=verticale(s,clip_,l,fr); d=d/np.linalg.norm(d); return asta(s,c,d,su,giu,r,img,18,storta,8,seme),c,d
def boatman():
    s=Fig('boatman','uomo'); [s.tinta(z,'#B27C54' if z=='pelle' else None) for z in ZN['uomo']]; s.rughe(RUGHE_U,.0010,.40); s.velo((0,-.19,1.515),(.035,.05,.022),'#B5523A',.28); s.velo((.075,-.12,1.505),(.03,.05,.02),'#B5583C',.18)
    s.corpo(piedi=(1.,.84)); im,_=corda('#B08A54',512,64,30); bv=s.bvh(tronco(s,.62))
    for i in range(4): corda_corpo(s,-.98-.03*i,1.075+.030*i+(.012 if i%2 else 0),.012+.010*(i%2),.0125,im,f'Corda_{i}',bv=bv)
    lg,_=legno('#8A6236'); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.50,9,.0165,lg); L=tubi([T_],lg)
    x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); n=np.cross(x,d); t=np.linspace(0,1,9); la=.075*np.sin(pi*np.clip(t*.86+.10,0,1))**.6; ang=np.linspace(0,2*pi,13); base=c+d*.46; B=np.array([[base+d*.46*tt+x*w*np.cos(a)+n*.011*np.sin(a) for a in ang] for tt,w in zip(t,la)]); b=B.reshape(-1,3); L.append((b,griglia(13,9),quad_uv(13,9),lg)); s.rigido('Remo',orienta(L),'DEF-hand.R',True); return s
def woodcutter():
    s=Fig('woodcutter','uomo',2)
    s.tinta('pelle','#BE8260'); s.tinta('capelli','#5E2E18',1.0); s.tinta('camicia','#7E3A2C',.9,quadri('#2E2A24')); s.tinta('gilet','#4B3524',1.1); s.tinta('calzoni','#4A443A'); s.tinta('cintura','#2E1D12'); s.tinta('stivali','#3A2A1E'); s.iride('#5E7E8C')
    s.volto([((0,-.19,1.515),(.034,.06,.030),(0,.010,.006),(.80,1,.85)),((.085,-.07,1.43),(.05,.08,.05),(.012,0,0),(1,1,1))]); s.velo((0,-.18,1.52),(.03,.05,.02),'#C0543A',.30); s.velo((.075,-.12,1.505),(.03,.05,.02),'#BE5A40',.25)
    s.barba(.150,1.10,.012,1.445,1.36); s.baffo=1.482; barba_ciocche(s,34,1.464,1.436,'#6E3218',.075,.024,8,.036); barba_ciocche(s,190,1.452,1.215,'#6E3218',.090,.030,4,.10); baffi(s,'#743619')
    s.corpo(busto=(1.03,1.10,.93),anche=(1.02,1.0,.92),braccia=(1.03,1.12),mani=(1.03,1.03),cosce=(1.10,1.05),gambe=(1.10,1.03),piedi=(1.,.88),testa=(.95,.95),tutto=1.03)
    im,_=maglia('#4C5E3E',384,768,60,26); P,fi=cuffia(s,{0:72,60:80,110:94,180:108},.012,14,41); P[:5,:,2]+=np.array([.022,.018,.012,.006,.002])[:,None]; s.vesti('Berretto',P,im,rip=(1,1),W_=peso1('DEF-head',P.shape[0]*P.shape[1])); w=peso1('DEF-head',1)
    e=P[-1]; e2=e+(e-e.mean(0))*[.05,.05,0]; p,f,u=tubo(e2+[0,0,.012],.0185,8,tappi=False,rip=6,schiaccia=1.5); im2,_=maglia('#3F5034',256,96,8,30); s.capo('Risvolto',p,f,u,im2,W_=np.repeat(w,len(p),0))
    cu,_=cuoio('#5A3A22',384,384); cu=orlo(cu,12,.7,'#B08A54'); fi=np.radians(np.linspace(-64,64,23)); z=lambda q:s.R['DEF-hips'][0][2]+q; P=cilindro(s,fi,z(.055),z(-.36)+.03*np.cos(fi*1.2)*0,.014,14,cade=True); s.vesti('Grembiule',P,cu,giro=False,W_=s.pesi_telo(P.reshape(-1,3),.3))
    lg,_=legno('#7A5530'); fe=dipinto('#7E7F7C',64,64,.10); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.36,-.40,.0155,lg); L=tubi([T_],lg); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); n=np.cross(x,d); b=c+d*.32
    pr=[(-.045,.030,.017),(.0,.030,.019),(.05,.034,.013),(.10,.058,.006),(.125,.072,.0012)]; ang=np.linspace(0,2*pi,9)[:-1]+pi/8; q=np.array([[b+x*a+d*h*np.sign(np.cos(t))*min(1,abs(np.cos(t))*1.4)+n*w_*np.sign(np.sin(t))*min(1,abs(np.sin(t))*1.4) for t in np.r_[ang,ang[:1]]] for a,h,w_ in pr]); pp=np.r_[q.reshape(-1,3),q[0,:-1].mean(0)[None],q[-1,:-1].mean(0)[None]]; ff=np.r_[griglia(9,5),[(45,i+1,i) for i in range(8)],[(46,36+i,37+i) for i in range(8)]]; L.append((pp,ff,np.r_[quad_uv(9,5),[[.5,0],[.5,1]]],fe)); s.rigido('Ascia',orienta(L),'DEF-hand.R',True); return s
def herder():
    s=Fig('herder','uomo',3)
    s.tinta('pelle','#A87350'); s.tinta('capelli','#B9B2A4',1.0); s.tinta('camicia','#A89A7A',.9); s.tinta('gilet','#6A5B48'); s.tinta('calzoni','#5C5E58',1,righe('#3C3E3C',.035,.3)); s.tinta('cintura','#4A3420'); s.tinta('stivali','#4E3C2A'); s.iride('#6E8AA0')
    R=RUGHE_U+[((.076,1.560),(.088,1.571),(.095,1.577)),((.034,1.519),(.052,1.512),(.070,1.517)),((.020,1.617),(.045,1.622),(.070,1.614)),((.052,1.488),(.066,1.500),(.074,1.515))]; s.rughe(R,.0013,.55)
    s.volto([((0,-.19,1.51),(.036,.07,.036),(0,-.016,-.010),(.72,1.15,1.15)),((.080,-.11,1.495),(.035,.06,.035),(-.012,.018,0),(1,1,1)),((.09,-.05,1.43),(.05,.08,.05),(-.016,.006,0),(1,1,1)),((.135,-.01,1.53),(.03,.05,.05),(.004,0,-.006),(1,1.1,1.25))])
    s.barba(.230,.80,.020,1.445,1.36); s.baffo=1.480; barba_ciocche(s,34,1.462,1.436,'#B4AD9E',.09,.022,8,.032); barba_ciocche(s,210,1.452,1.13,'#B4AD9E',.110,.026,5,.082); baffi(s,'#BDB6A7',.085,.075)
    s.corpo(busto=(1.04,.80,.72),anche=(1.0,.82,.80),braccia=(1.03,.74),mani=(1.0,.80),cosce=(1.10,.78),gambe=(1.10,.80),piedi=(.95,.92),collo=(1.05,.80),testa=(.97,.93,.97),tutto=1.0)
    s.curva({'DEF-spine.002':9,'DEF-spine.003':11,'DEF-neck':6,'DEF-head':-20})
    fe=dipinto('#6B5E4C',384,512,.07,3,14,14); P,fi=cuffia(s,{0:70,60:77,120:90,180:98},.014,11,41); P[:3,:,2]+=np.array([-.012,-.008,-.002])[:,None]; e=P[-1]; o_=e-e.mean(0); o_[:,2]=0; o_/=np.linalg.norm(o_,axis=1,keepdims=True); br=[]
    for t in np.linspace(.12,1,7): br.append(e+o_*(.165*t)+np.array([0,0,1])*((-.030*t**1.5+.014*t*np.sin(2*fi+.6)+.010*t*np.sin(3*fi))[:,None]))
    P=np.r_[P,np.array(br)]; s.vesti('Cappello',P,fe,doppio=.006,W_=peso1('DEF-head',P.shape[0]*P.shape[1])); p,f,u=tubo(e+o_*.006+[0,0,.010],.011,6,tappi=False,rip=4,schiaccia=1.6); s.capo('Nastro',p,f,u,corda('#3E2C1C',256,48,40)[0],W_=peso1('DEF-head',len(p)))
    fi=np.linspace(0,2*pi,49)+pi*0; la=dipinto('#B4A788',512,512,.12,4,7,7); P=mantello(s,interp_fi(fi,{0:42,90:30,180:28}),lembo(fi,.145,.22,.03),.022,fi,8,9,onde=.008); q=s.vesti('Mantella',P,la,doppio=.010)
    rg=RNG(6); L=[]; N=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N*=np.sign((N*(P-P.mean((0,1)))).sum(2).mean()); ims=[dipinto(c,96,64,.10,3,9,14) for c in('#B8AB8B','#C3B697','#AA9D7D')]
    for a in range(1,P.shape[0]):
        for b in range(0,48):
            u=rg.uniform(0,1); p0=P[a,b]*(1-u)+P[a,b+1]*u; n=N[a,b]; g=P[min(a+1,P.shape[0]-1),b]-P[a-1,b]; g/=np.linalg.norm(g)+1e-9; g=g*1.+np.array([rg.normal(0,.35),rg.normal(0,.35),0]); g/=np.linalg.norm(g); l=.054*rg.uniform(.75,1.2); C=[p0-g*l*.35-n*.002,p0+n*.009,p0+g*l*.40+n*.011,p0+g*l*.72+n*.007,p0+g*l*.85-n*.003]; pp,ff,uu=ciocca(np.array(C),.052,.017,n,5); fn=np.cross(pp[ff[:,1]]-pp[ff[:,0]],pp[ff[:,2]]-pp[ff[:,0]]).sum(0)@n; L.append(pezzo('l',pp,ff if fn>0 else ff[:,::-1],uu*.9+.05,ims[int(rg.integers(3))]))
    LL=[unisci('Lana',[l for l in L if l['img'] is i]) for i in ims]
    for q in LL: q['W']=s.pesi_vicini(q['P']); s.pz.append(q)
    lg,_=legno('#6E5232',seed=4); c,_=presa(s); d=verticale(s,'Idle_Staff_Loop'); d/=np.linalg.norm(d); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); t=np.linspace(-quota_presa(s)+.01,.40,14); P=[c+d*k+x*.006*np.sin(k*7) for k in t]; e=P[-1]; P+=[e+d*.10*np.sin(a)*1.25+x*.072*(1-np.cos(a)) for a in np.linspace(.25,pi*1.32,13)]; r=np.r_[np.full(14,.0165),np.linspace(.0165,.011,13)]; s.rigido('Vincastro',orienta(tubi([tubo(P,r,8,rip=3,su=(1,0,.1))],lg)),'DEF-hand.R',True); return s
def reed_cutter():
    s=Fig('reed_cutter','uomo',4)
    s.liscia(.8,1.585,1.68); s.tinta('pelle','#C78F68'); s.tinta('capelli','#8C6A38',1.0); s.tinta('camicia','#7C8668',.9); s.tinta('gilet','#A5834A',1,righe('#7A5E30',.030,.35)); s.tinta('calzoni','#6E6250'); s.tinta('cintura','#4E351E'); s.tinta('stivali','#6A4E30'); s.iride('#5C7A44')
    s.volto([((0,-.19,1.51),(.038,.07,.036),(0,.026,.010),(.66,.80,.74)),((.09,-.05,1.43),(.055,.08,.05),(-.018,.004,.004),(1,1,1)),((.135,-.01,1.53),(.03,.05,.05),(-.010,0,0),(.8,.9,.86)),((0,-.10,1.39),(.06,.06,.04),(0,.004,.014),(1,1,1))])
    s.velo((0,-.17,1.52),(.03,.05,.02),'#C8684A',.22); s.barba(-.022,.90,-.010,1.440,1.37)
    s.corpo(busto=(.98,.76,.58),anche=(1.0,.82,.74),braccia=(1.04,.70),mani=(1.0,.80),cosce=(1.13,.82),gambe=(1.13,.80),piedi=(.95,.90),collo=(1.12,.78),testa=(.97,.92,.95),tutto=1.0)
    c,h=testa_c(s); top=c[2]+.42*h; pg,_=paglia('#BC9A56',512,512,17); fi=np.linspace(0,2*pi,41); y0=c[1]-.02; R_=[(.002,.105),(.045,.083),(.095,.048),(.150,.004),(.190,-.030),(.228,-.058),(.258,-.076)]; rr=np.interp(np.linspace(0,6,16),range(7),[a[0] for a in R_]); zz=np.interp(np.linspace(0,6,16),range(7),[a[1] for a in R_]); P=np.stack([np.outer(rr,np.sin(fi)),y0-np.outer(rr,np.cos(fi)),top+.006+np.repeat(zz[:,None],41,1)],-1); P[...,2]-=(P[...,1]-y0)*.24; P[...,2]+=.004*np.sin(fi*5)*rr[:,None]/.3
    s.vesti('Cappello',P,pg,doppio=.005,W_=peso1('DEF-head',P.shape[0]*P.shape[1])); e=P[-1]; p,f,u=tubo(e,.007,6,tappi=False,rip=8); s.capo('Orlo',p,f,u,corda('#9A7A3E',256,48,30)[0],W_=peso1('DEF-head',len(p)))
    # fascio di canne sulla schiena
    bv=s.bvh(tronco(s,.6)); z=s.R['DEF-spine.003'][0][2]; hb=bv.ray_cast(Vector((0,1,z)),Vector((0,-1,0)))[0].y; ax=np.array([.30,.05,1.]); ax/=np.linalg.norm(ax); u1=np.cross(ax,(0,1,0)); u1/=np.linalg.norm(u1); u2=np.cross(ax,u1); c=np.array([0,hb+.092,z+.02]); rg=RNG(3); ca,_=legno('#9C9A55',256,32,5); ca2,_=legno('#B59F5C',256,32,6); pe=capello('#8A6238',7,128,48,.2); L=[]
    for i in range(46):
        a=i*2.39996; r=.082*np.sqrt((i+.5)/46); o_=u1*r*np.cos(a)+u2*r*np.sin(a); l0,l1=-.50+rg.normal(0,.03),.50+rg.normal(0,.06); spr=1+.35*np.linspace(-1,1,5)**2; pts=np.array([c+o_*k*(1.+.0*q)+ax*q for k,q in zip(spr,np.linspace(l0,l1,5))]); p,f,u=tubo(pts,.0085,5,rip=1); im_=ca if i%3 else ca2; L.append((p,f,u,im_))
        if i%2==0: t=pts[-1]; di=(pts[-1]-pts[-2]); di/=np.linalg.norm(di); q=np.array([t+di*k for k in(-.01,.03,.09,.15,.19)]); p,f,u=tubo(q,np.array([.007,.016,.019,.013,.003]),6); L.append((p,f,u,pe))
    for q in(-.24,.0,.26): fi2=np.linspace(0,2*pi,21); k=1+.35*(q/.55)**2; P=np.array([c+ax*q+(u1*np.cos(a)+u2*np.sin(a))*.092*k for a in fi2]); p,f,u=tubo(P,.010,6,tappi=False,rip=2); L.append((p,f,u,corda('#8A6A3C',256,48,20)[0]))
    s.rigido('Canne',orienta(L),'DEF-spine.003'); cu,_=cuoio('#5E3E22',64,256); 
    for m,z_ in((-.95,z-.02),(.95,z-.02)): corda_corpo(s,m,z_,.008,.010,cu.transpose(1,0,2),f'Cinghia{m}',bv=bv) if m<0 else None
    return s
def rack_woman():
    s=Fig('rack_woman','donna'); [s.tinta(z,'#AC7850' if z=='pelle' else None) for z in ZN['donna']]; s.rughe(RUGHE_D,.0010,.50); s.velo((.060,-.10,1.575),(.028,.05,.02),'#A8523A',.16)
    li,_=tela('#CFC2A0',512,384,6,.05); li=orlo(li,12,.74,'#8A7A5C','blr'); fi=np.radians(np.linspace(-66,66,27)); zv=1.035; P=cilindro(s,fi,zv,.50+.04*(fi/1.15)**2,.010,18,cade=True); P=P+0; s.vesti('Grembiule',P,li,giro=False,rip=(1,1),W_=s.pesi_telo(P.reshape(-1,3),.0,.8))
    f2=np.linspace(0,2*pi,49); B=cilindro(s,f2,zv+.004,zv-.004,.013,2)[0]; p,f,u=tubo(B,.0105,6,tappi=False,rip=8,schiaccia=1.7); s.capo('Laccio',p,f,u,tela('#B9AA86',128,64,8)[0])
    P,_=cuffia(s,{0:56,60:66,120:92,180:112},.004,14,49); e=P[-1]; fa=tela('#7A4A38',256,64,8,.08)[0]; p,f,u=tubo(e+[0,0,.0],.0065,7,tappi=False,rip=5,schiaccia=2.6); s.capo('Fascia',p,f,u,fa,W_=peso1('DEF-head',len(p)))
    vi,_=vimini('#A07A46',256,512,30,12); a=s.R['DEF-hand.R'][0]; cc=np.array([0,-.34,.985]); L=cesto(cc,.215,.150,.17,vi); pe=dipinto('#8FA0A2',96,64,.16,3); pe[:, :20]=pe[:, :20]*.62; pe[:,44:]=pe[:,44:]*1.18+6; rg=RNG(5)
    for i in range(9):
        a_=rg.uniform(-.5,.5)+(pi if i%2 else 0); o_=np.array([rg.uniform(-.10,.10),rg.uniform(-.06,.06),.135+.012*i]); di=np.array([np.cos(a_),np.sin(a_)*.6,rg.uniform(-.05,.18)]); t=np.linspace(-.5,.5,9); q=np.array([cc+o_+di*.21*k+[0,0,.02*np.cos(k*3)] for k in t]); p,f,u=tubo(q,np.array([.004,.017,.025,.028,.026,.020,.012,.007,.020]),7,schiaccia=.62,su=(0,0,1)); L.append((p,f,u,pe))
    s.rigido('Cesta',orienta(L),'DEF-spine.003',True); return s
def net_mender():
    s=Fig('net_mender','donna',5)
    s.liscia(.92,1.625,1.71); s.liscia(.6,1.50,1.60); s.tinta('pelle','#CB9470'); s.tinta('capelli','#5A2E1A',.9); s.tinta('camicia','#CFC1A0',.85); s.tinta('corpetto','#46606C',1,None); s.tinta('gonna','#703A30',1,fasce([(.345,.012,'#D8C08A'),(.385,.005,'#D8C08A'),(.300,.006,'#3E6072')])); s.tinta('stivali','#5A3C26'); s.iride('#7A5228')
    s.volto([((0,-.13,1.572),(.026,.05,.036),(0,.022,.008),(.86,.75,.72)),((.062,-.07,1.553),(.036,.06,.034),(.014,-.012,0),(1,1,1)),((.055,-.03,1.480),(.035,.06,.030),(-.004,0,.006),(1,1,1)),((0,-.09,1.478),(.05,.06,.035),(0,.002,.016),(.92,1,1)),((.044,-.09,1.609),(.034,.06,.034),(0,-.002,0),(1.20,1.0,1.20)),((0,-.13,1.522),(.03,.04,.012),(0,-.003,0),(.92,1,1.25))])
    s.velo((.060,-.10,1.565),(.026,.05,.020),'#D0563E',.34); s.velo((0,-.14,1.568),(.016,.04,.012),'#D0604A',.25); s.velo((0,-.13,1.522),(.024,.04,.007),'#B8483A',.32)
    s.corpo(busto=(.95,1.22,1.34),anche=(1,1.24,1.30),braccia=(.94,1.34),mani=(.96,1.06),cosce=(.94,1.20),gambe=(.94,1.14),collo=(.80,1.34),testa=(.97,1.08,1.05),tutto=.955)
    te=tela('#C9A24C',384,384,8,.08)[0]; yy,xx=np.mgrid[0:384,0:384]; k=((xx//2+yy)%64<9)|((xx//2-yy)%64<9); te[k]=te[k]*.4+hexc('#7A3826')*.6; te=orlo(te,14,.75,None,'b'); P,_=cuffia(s,{0:66,45:76,90:100,135:116,180:122},.008,15,49,orecchie=True); w=lambda P:peso1('DEF-head',P.shape[0]*P.shape[1]); s.vesti('Fazzoletto',P,te,W_=w(P)); e=P[-1]; b=e[24]
    for sx in(-1,1): C=spline([b+[0,.004,.01],b+[sx*.03,.028,-.02],b+[sx*.055,.030,-.085]],7); p,f,u=ciocca(C,.055,.010,(0,1,0),5); q=s.capo('Nodo',np.r_[p,p-[0,.003,0]],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],te,W_=peso1('DEF-head',2*len(p)))
    p,f,u=tubo(spline([b+[-.016,.012,.012],b+[0,.026,.006],b+[.016,.012,.012]],5),.015,7); s.capo('Nodo',p,f,u,te,W_=peso1('DEF-head',len(p)))
    fi=np.linspace(-pi*.93,pi*.93,45)+pi; sc=maglia('#8E4A3A',512,512,48,44)[0]; sc=orlo(sc,26,.8,None,'b'); g=np.degrees(abs(np.arctan2(np.sin(fi),np.cos(fi)))); L_=.13+.20*np.exp(-((g-180)/45)**2)+.10*np.exp(-((g-10)/22)**2); P=mantello(s,interp_fi(fi,{0:50,40:40,90:32,180:30}),L_,.020,fi,9,9,onde=.004); s.vesti('Scialle',P,sc,giro=False,doppio=.006)
    re,_=corda('#B9A67A',256,32,30); fi=np.linspace(0,2*pi,33); L=[]; return s
def basket_elder():
    s=Fig('basket_elder','donna',6)
    s.tinta('pelle','#B98863'); s.tinta('capelli','#B9B4AC',1.0); s.tinta('camicia','#7C6A74',.9); s.tinta('corpetto','#54404A'); s.tinta('gonna','#4C5A50',1,fasce([(.36,.006,'#9A8A62')])); s.tinta('stivali','#3C2C20'); s.iride('#6C8AA2')
    R=RUGHE_D+[((.004,1.668),(.025,1.671),(.050,1.666)),((.006,1.677),(.028,1.681),(.048,1.676)),((.010,1.536),(.010,1.530),(.009,1.526))]; s.rughe(R,.0012,.50)
    s.volto([((0,-.15,1.570),(.028,.06,.034),(0,-.014,-.010),(.95,1.15,1.12)),((.052,-.09,1.545),(.030,.05,.030),(-.010,.012,-.004),(1,1,1)),((0,-.10,1.482),(.030,.05,.026),(0,-.014,.004),(1,1,1)),((0,-.12,1.525),(.030,.04,.016),(0,.008,0),(1,1,1))]); s.velo((0,-.16,1.565),(.018,.05,.016),'#B8584A',.28); s.velo((.058,-.09,1.572),(.026,.05,.018),'#B8604A',.22)
    s.corpo(busto=(.88,1.04,1.10),anche=(1,1.10,1.12),braccia=(.92,.98),mani=(.98,1.0),cosce=(.88,1.05),gambe=(.88,1.0),collo=(.85,1.0),testa=(1.0,1.02,1.0),tutto=.95)
    s.curva({'DEF-spine.001':6,'DEF-spine.002':15,'DEF-spine.003':17,'DEF-neck':8,'DEF-head':-38})
    te=tela('#5F4A56',384,384,8,.08)[0]; te=orlo(te,16,.72,'#B79A62','b'); P,_=cuffia(s,{0:68,40:82,75:110,110:134,180:140},.009,17,49,orecchie=True); s.vesti('Scialletto',P,te,W_=peso1('DEF-head',P.shape[0]*P.shape[1]))
    fi=np.linspace(-pi*.94,pi*.94,49)+pi; ma=tela('#6B5560',512,512,7,.09,3)[0]; ma=orlo(ma,14,.72,'#B79A62','blr'); P=mantello(s,interp_fi(fi,{0:52,40:42,90:32,180:30}),lembo(fi,.15,.32,.17),.025,fi,9,13,allarga=.012,onde=.006); s.vesti('Mantello',P,ma,giro=False,doppio=.006)
    # gerla sulla schiena, inclinata con la schiena
    vi,_=vimini('#93703E',384,512,34,20); L=cesto(np.zeros(3),.130,.105,.36,vi,1.22); rg=RNG(9); er=capello('#6E7A46',3,96,48,.2); er2=capello('#A9A06A',5,96,48,.2)
    for i in range(26): a=rg.uniform(0,2*pi); r=rg.uniform(0,.09); q=np.array([r*np.cos(a),r*np.sin(a)*.8,.30]); di=np.array([np.cos(a)*.45,np.sin(a)*.45,1]); l=rg.uniform(.07,.125); C=np.array([q+di*l*k-[0,0,.06*k*k] for k in np.linspace(0,1,5)]); n=np.array([np.cos(a),np.sin(a),.1]); p,f,u=ciocca(C,.022,.004,n,3); L.append((np.r_[p,p-n*.001],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],er if i%2 else er2))
    g=np.radians(-20); Rx=np.array([[1,0,0],[0,np.cos(g),np.sin(g)],[0,-np.sin(g),np.cos(g)]]); m=[q for q in s.pz if q['nome']=='Mantello'][0]; bv=s.bvh(tronco(s,.6),[m]); zc=s.R['DEF-spine.003'][0][2]; y=bv.ray_cast(Vector((0,1,zc)),Vector((0,-1,0)))[0].y; o_=np.array([0,y+.085,zc-.19]); L=[(p@Rx.T+o_,f,u,i) for p,f,u,i in L]; s.rigido('Gerla',[(p,f,u,i) for p,f,u,i in L],'DEF-spine.003')
    lg,_=legno('#5C4428',seed=9); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.12,9,.0145,lg,storta=.010,seme=4); L=tubi([T_],lg); p,f,u=tubo(np.array([P[-1]-d*.02,P[-1]+d*.01,P[-1]+d*.035]),np.array([.018,.027,.012]),8); L.append((p,f,u,lg)); s.rigido('Bastone',orienta(L),'DEF-hand.R',True); return s
TUTTI=['pim','boatman','woodcutter','herder','reed_cutter','rack_woman','net_mender','basket_elder']
