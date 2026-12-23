"""Abitanti delle Eight Vales: giacche incrociate, fasce in vita, paglia. Prima i personaggi della storia, poi i mestieri."""
import paesani as A
from paesani import *
from paesani2 import testa_w,rasa,fazzoletto_collo,pettorina,falda,avanti_mano,paletta,ascia
GIADA,ARDESIA,VERMIGLIO='#4C7864','#4C566A','#A5452F'
GONNE=('maren','old_edda','vales_baker','rice_farmer')       # il gambale parte sotto l'orlo della gonna
def doppia(p,f,n):
    """foglia con due facce: la prima guarda verso n"""
    n=np.asarray(n,float); f=f if np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]).sum(0)@n>0 else f[:,::-1]; return np.r_[p,p-n/np.linalg.norm(n)*.003],np.r_[f,f[:,::-1]+len(p)]
# ---- capi della terra
def braccio(s,l): return [s.R[f'DEF-{o}.{l}'][0] for o in('upper_arm','forearm','hand')]
def manica(s,l,img,fine=.92,off=.016,svaso=.035,inizio=.02,nu=21,nv=15,bordo=None):
    """manica larga attorno al braccio: da dentro la spalla fino a `fine` (1 = polso), sempre piu' ampia"""
    J,E,K=braccio(s,l); a=np.linalg.norm(E-J); b=np.linalg.norm(K-E); q=np.linspace(inizio*(a+b)-.03,fine*(a+b),nv); C=np.array([J+(E-J)*k/a if k<a else E+(K-E)*(k-a)/b for k in q]); C=gaussian_filter1d(C,1.,axis=0,mode='nearest')
    T,N,B=telaio(C,(0,1,0)); fi=np.linspace(0,2*pi,nu); D=np.cos(fi)[None,:,None]*N[:,None]+np.sin(fi)[None,:,None]*B[:,None]; w=sum(s.V[:,i] for i,o in enumerate(OSSA) if o.endswith('.'+l) and any(k in o for k in('upper_arm','forearm'))); bv=s.bvh(w>.45); t=np.linspace(0,1,nv)[:,None]
    r=s.guscio(bv,np.broadcast_to(C[:,None],D.shape),D,off,(1.2,1.6),3,.03); r=np.minimum(r,np.median(r,1,keepdims=True)*1.35); r=r+svaso*t**1.6+.004*np.sin(fi*4+1)*t+.003*np.sin(t*17+fi*2)*(t>.1); P=C[:,None]+D*r[...,None]
    s.vesti('Manica_'+l,P,img,doppio=.005,W_=s.pesi_vicini(P.reshape(-1,3),sel=w>.35))
    if bordo is not None: p,f,u=tubo(P[-1],.0065,6,tappi=False,rip=6,schiaccia=1.7); s.capo('Polsino_'+l,p,f,u,bordo,W_=s.pesi_vicini(p,sel=w>.35))
def superficie(s,L,off,bv,n=40):
    """curva appoggiata al busto; L = [(azimut gradi, quota)] dal davanti"""
    L=np.array(L,float); q=np.linspace(0,len(L)-1,n); from scipy.interpolate import PchipInterpolator as I; f=np.radians(I(range(len(L)),L[:,0])(q)); z=I(range(len(L)),L[:,1])(q); C=np.stack([0*z,asse(s,z),z],1); D=np.stack([np.sin(f),-np.cos(f),0*f],1); r=s.raggi(bv,C,D); r=np.where(np.isnan(r),np.nanmedian(r),r); r=gaussian_filter1d(maximum_filter(r,3),1.2)+off; return C+D*r[:,None],D
def nastro(P,D,largo,alto=.006,rip=4):
    """striscia piatta con un po' di spessore lungo P, D verso fuori"""
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,D); S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; a=np.array([(-1,-.6),(-.82,.7),(0,1),(.82,.7),(1,-.6),(0,-.9),(-1,-.6)]); Q=np.array([[p+s_*x*largo/2+d*y*alto for x,y in a] for p,s_,d in zip(P,S,D)]); return Q.reshape(-1,3),griglia(7,len(P)),quad_uv(7,len(P))*[1,rip]
def giacca(s,col,bordo,lungo=.20,maniche=.92,svaso=.035,fascia=VERMIGLIO,seme=1,disegno=None,apre=16,nodo='davanti',alta=.085,off=.020):
    """giacca incrociata: busto, falde sotto la fascia, collo a nastro che si incrocia, maniche, fascia annodata"""
    im=tela(col,768,768,8,.08,seme)[0]; im=disegno(im) if disegno else im; ib=tela(bordo,64,256,7,.08,seme+1)[0].transpose(1,0,2)
    hz=s.R['DEF-hips'][0][2]; zv=hz+.115; zs=s.R['DEF-upper_arm.L'][0][2]; sel=tronco(s,.55); fi=np.linspace(0,2*pi,57)
    P=mantello(s,interp_fi(fi,{0:62,25:50,45:36,90:27,180:25}),zs-.10-zv+.012,off,fi,9,11,liscio=(1.,1.4),sel=sel); s.vesti('Giacca',P,im,doppio=.005,W_=s.pesi_vicini(P.reshape(-1,3),sel=sel))
    g=[q for q in s.pz if q['nome']=='Giacca']; bv=s.bvh(sel,g); zn=s.R['DEF-neck'][0][2]
    for k,(sx,o_) in enumerate(((-1,.006),(1,.013))):     # la sinistra sopra la destra
        Q,D=superficie(s,[(180*sx,zn+.012),(125*sx,zn+.012),(80*sx,zn+.004),(48*sx,zn-.045),(24*sx,zn-.125),(4*sx,zn-.200)]+([(-16*sx,zv+.050),(-26*sx,zv-.02)] if k else []),o_,bv,44); s.capo(f'Collo_{k}',*nastro(Q,D,.040,.007),ib,W_=s.pesi_vicini(np.asarray(nastro(Q,D,.040,.007)[0]),sel=sel))
    f2=np.radians(np.linspace(-apre,360+apre,61)); L=cilindro(s,f2,zv+.01,hz-lungo,off+.002,13,cade=True,liscio=(1,1.6)); r=np.linspace(0,1,13)[:,None]; c=np.stack([0*f2,asse(s,hz)+0*f2],-1); L[...,:2]=c+(L[...,:2]-c)*(1+.13*r[...,None]+.030*r[...,None]*np.sin(f2*8)[None,:,None]+(.075*sm(f2,2*pi-1.2,2*pi+.1))[None,:,None]); il=orlo(im,12,.72,bordo,'blr'); s.vesti('Falde',L,il,giro=False,doppio=.006,W_=s.pesi_telo(L.reshape(-1,3),.30,.0 if lungo<.42 else .5))
    gambali(s)
    for l in 'LR': manica(s,l,im,maniche,svaso=svaso,bordo=tela(bordo,128,64,7,.08,seme+2)[0])
    if fascia: cintura(s,fascia,zv,alta,nodo,seme+5)
    return P,zv
def cintura(s,col,zv,alta=.085,nodo='davanti',seme=7):
    """fascia avvolta con pieghe e nodo"""
    te=tela(col,256,512,7,.08,seme)[0]; y=np.linspace(0,1,256)[:,None,None]; te=te*(1-.22*np.exp(-((y%.34-.02)/.035)**2)); fi=np.linspace(0,2*pi,57); bv=s.bvh(tronco(s,.55),[q for q in s.pz if q['nome'] in('Giacca','Falde') or q['nome'].startswith('Collo_')]); P=cilindro(s,fi,zv+alta/2,zv-alta/2,.006,9,bv=bv,liscio=(1.5,1.2)); t=np.linspace(0,1,9)[:,None]; o_=P-np.stack([0*P[...,0],asse(s,P[...,2]),P[...,2]],-1); o_/=np.linalg.norm(o_,axis=2,keepdims=True); P=P+o_*(.004*np.abs(np.sin(t*pi*3)))[...,None]; P[...,2]+=.006*np.sin(fi*2+.7); sb=tronco(s,.55); s.vesti('Fascia',P,te,doppio=.004,W_=s.pesi_vicini(P.reshape(-1,3),sel=sb))
    k={'davanti':5,'fianco':9,'dietro':28}[nodo]; b=P[4,k]; n=o_[4,k]; lato=np.cross((0,0,1),n); L=[]
    p,f,u=tubo(spline([b+n*.004-lato*.030,b+n*.022,b+n*.004+lato*.030],7),np.array([.012,.020,.025,.027,.025,.020,.012]),9,schiaccia=.9); s.capo('Nodo_fascia',p,f,u,te,W_=s.pesi_vicini(p,sel=sb))
    for q,(sx,l) in enumerate(((-1,.20),(1,.26))): C=spline([b+n*.012,b+n*.024+lato*sx*.020-[0,0,.05],b+n*.026+lato*sx*.035-[0,0,l*.6],b+n*.030+lato*sx*.040-[0,0,l]],12); D=np.repeat(n[None],12,0); p,f,u=nastro(C,D,.046,.005,1); s.capo(f'Lembo_{q}',p,f,u,te,W_=s.pesi_telo(p,.45))
def cono(s,raggio=.27,alto=.15,su=.0,seme=17,col='#C0A05C',inclina=.10,nastro_='#8E3A2A'):
    """cappello di paglia a cono: giri di paglia cuciti e stecche"""
    c,h=testa_c(s); top=c[2]+.42*h+.055+su; y0=c[1]; pg,_=paglia(col,768,768,seme); yy,xx=np.mgrid[0:768,0:768]; pg=pg*(1-.26*np.exp(-(((xx%48)-24)/2.6)**2))[...,None]*(1-.20*np.exp(-(((yy%64)-32)/4.)**2))[...,None]; fi=np.linspace(0,2*pi,49); t=np.linspace(.01,1,15); rr=raggio*t; zz=-alto*(t**1.12)-.010*t**6; P=np.stack([np.outer(rr,np.sin(fi)),y0-np.outer(rr,np.cos(fi)),top+np.repeat(zz[:,None],49,1)],-1); P[...,2]-=(P[...,1]-y0)*-inclina; P[...,2]+=.0025*np.sin(fi*16)*t[:,None]
    s.vesti('Cono',P,pg,doppio=.006,W_=testa_w(P)); p,f,u=tubo(P[-1],.0065,6,tappi=False,rip=8); s.capo('Orlo',p,f,u,corda('#8E6E36',256,48,30)[0],W_=peso1('DEF-head',len(p))); p,f,u=tubo(np.array([P[0].mean(0)-[0,0,.012],P[0].mean(0)+[0,0,.006],P[0].mean(0)+[0,0,.020]]),np.array([.020,.017,.004]),9); s.capo('Punta',p,f,u,pg,W_=peso1('DEF-head',len(p)))
    # i capelli che bucherebbero la paglia si schiacciano sotto il cono
    q=np.nonzero(s.V[:,O('DEF-head')]>.4)[0]; v=s.P[q]; ro=np.hypot(v[:,0],v[:,1]-y0); lim=np.interp(ro,rr,top+zz)+(v[:,1]-y0)*inclina-.014; k=(ro<raggio*.97)&(v[:,2]>lim); s.P[q[k],2]=lim[k]
    laccio(s,c,h,top,y0,rr,zz,inclina,nastro_)
def laccio(s,c,h,top,y0,rr,zz,inclina,nastro_):
    """nastro teso dal cappello a sotto il mento, davanti alle orecchie: inviluppo convesso della sezione della testa"""
    from scipy.spatial import ConvexHull
    H=s.P[s.V[:,O('DEF-head')]>.5]; me=H[(abs(H[:,0])<.03)&(H[:,1]<c[1]-.06)]; mz=me[me[:,1]<np.quantile(me[:,1],.7)][:,2].min(); yo=H[abs(H[:,0])>.93*abs(H[:,0]).max()][:,1].min()-.012; ym=me[me[:,2]<mz+.02][:,1].min()+.040; zt=c[2]+.12*h
    py=lambda z: ym+(yo-ym)*np.clip((z-mz)/(zt-mz),0,1.15)          # il piano scende verso il mento
    k=(abs(H[:,1]-py(H[:,2]))<.012)&(H[:,2]<zt)&(H[:,2]>mz-.02); Q=np.c_[abs(H[k,0]),H[k,2]]; Q=np.r_[Q,Q*[-1,1]]; q=Q[ConvexHull(Q).vertices]; q=q[np.argsort(np.arctan2(q[:,0],-(q[:,1]-(mz+zt)/2)))]; q=q[q[:,1]<zt-.004]
    n=q-[0,(mz+zt)/2]; n/=np.linalg.norm(n,axis=1,keepdims=True); q=q+n*.0055; x=max(q[:,0].max(),.05)
    def alto(x): z=zt+.06; return np.array([x,min(top+np.interp(np.hypot(x,py(z)-y0),rr,zz)+(py(z)-y0)*inclina-.006,z+.09)])
    q=np.r_[[alto(-x-.004)],q,[alto(x+.004)]]; L=np.c_[q[:,0],py(q[:,1]),q[:,1]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; t=np.linspace(0,d[-1],44); L=np.stack([gaussian_filter1d(np.interp(t,d,L[:,i]),1.,mode='nearest') for i in range(3)],1); p,f,u=tubo(L,.0048,6,schiaccia=1.5); s.capo('Sottogola',p,f,u,tela(nastro_,128,32,7,.08)[0],W_=peso1('DEF-head',len(p)))
def cono_schiena(s,raggio=.21,alto=.11,seme=18,col='#C8AA66',nastro_='#3F7D64',giu=.15):
    """cappello a cono portato sulla schiena, appeso al collo con il suo nastro"""
    pg,_=paglia(col,768,768,seme); yy,xx=np.mgrid[0:768,0:768]; pg=pg*(1-.26*np.exp(-(((xx%48)-24)/2.6)**2))[...,None]*(1-.20*np.exp(-(((yy%64)-32)/4.)**2))[...,None]; fi=np.linspace(0,2*pi,49); t=np.linspace(.01,1,15)
    zs=s.R['DEF-upper_arm.L'][0][2]; bv=s.bvh(tronco(s,.4),[q for q in s.pz if q['nome'] in('Giacca','Falde','Fascia') or q['nome'].startswith('Collo')]); zc=zs-giu; n=np.array([0,.985,.17]); n/=np.linalg.norm(n); su=np.cross((1,0,0),n); su*=np.sign(su[2])
    g=np.array([[x,1.,zc+z] for x in np.linspace(-raggio*.8,raggio*.8,9) for z in np.linspace(-raggio*.8,raggio*.8,9)]); y=[ (bv.ray_cast(Vector(q),Vector((0,-1,0)))[0],q) for q in g]; b0=max(v[1]-(q[2]-zc)*(-n[2]/n[1]) for v,q in y if v)+.004; o=np.array([0,b0,zc])
    F=lambda r,f,z: o+np.multiply.outer(r*np.sin(f),(1,0,0))+np.multiply.outer(r*np.cos(f),su)+np.multiply.outer(z,n)
    rr=np.repeat((raggio*t)[:,None],49,1); zz=np.repeat((alto*(1-t**1.12))[:,None],49,1)+.0025*np.sin(fi*16)*t[:,None]; P=F(rr,np.broadcast_to(fi,rr.shape),zz); W_=peso1('DEF-spine.003',P.shape[0]*P.shape[1]); s.vesti('Cono',P,pg,doppio=.006,W_=W_); p,f,u=tubo(P[-1],.0060,6,tappi=False,rip=8,su=tuple(n)); s.capo('Orlo',p,f,u,corda('#8E6E36',256,48,30)[0],W_=peso1('DEF-spine.003',len(p))); a=P[0].mean(0); p,f,u=tubo(np.array([a-n*.012,a+n*.006,a+n*.020]),np.array([.018,.015,.004]),9,su=(1,0,0)); s.capo('Punta',p,f,u,pg,W_=peso1('DEF-spine.003',len(p)))
    zn=s.R['DEF-neck'][0][2]; Q,D=superficie(s,[(178,zn-.03),(140,zn+.012),(95,zn+.008),(50,zn-.020),(18,zn-.062),(0,zn-.074),(-18,zn-.062),(-50,zn-.020),(-95,zn+.008),(-140,zn+.012),(-178,zn-.03)],.010,bv,60); p,f,u=tubo(Q,.0052,6,schiaccia=1.4); s.capo('Nastro_cono',p,f,u,tela(nastro_,128,32,7,.08)[0],W_=s.pesi_vicini(p,sel=tronco(s,.4))); return P
def ciocche_su(s,P,ims,lung,largo,alto,giri,seme,nome,sparsi=.14,salta=1,sel=None):
    """ciuffi ordinati sopra un telo (paglia, vello)"""
    rg=RNG(seed=seme); L=[]; N=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N*=np.sign((N*(P-P.mean((0,1)))).sum(2).mean()); nv,nu=P.shape[:2]
    for a in range(0,nv,salta):
        for b in range(nu-1):
            for _ in range(giri):
                u=rg.uniform(0,1); p0=P[a,b]*(1-u)+P[a,b+1]*u; n=N[a,b]; g=P[min(a+1,nv-1),b]-P[max(a-1,0),b]; g/=np.linalg.norm(g)+1e-9; g=g+np.array([rg.normal(0,sparsi),rg.normal(0,sparsi),0]); g/=np.linalg.norm(g); l=lung*rg.uniform(.75,1.25); C=[p0-g*l*.2-n*.001,p0+n*alto+g*l*.15,p0+g*l*.5+n*alto*1.15,p0+g*l*.85+n*alto*.8,p0+g*l+n*alto*.5]; pp,ff,uu=ciocca(np.array(C),largo*rg.uniform(.7,1.2),alto*.8,n,4); fn=np.cross(pp[ff[:,1]]-pp[ff[:,0]],pp[ff[:,2]]-pp[ff[:,0]]).sum(0)@n; L.append(pezzo('l',pp,ff if fn>0 else ff[:,::-1],uu*.9+.05,ims[int(rg.integers(len(ims)))]))
    for i in ims:
        k=[l for l in L if l['img'] is i]
        if k: q=unisci(nome,k); q['W']=s.pesi_vicini(q['P'],sel=sel) if sel is not None else s.pesi_vicini(q['P']); s.pz.append(q)
def paglia_mantella(s,lati=.16,dietro=.26,davanti=.06,seme=31):
    """mantella di paglia contro la pioggia: tre balze di steli"""
    fi=np.linspace(-pi*.93,pi*.93,45)+pi; P=mantello(s,interp_fi(fi,{0:46,40:38,90:29,180:28}),lembo(fi,lati,dietro,davanti),.048,fi,8,9,allarga=.03); s.vesti('Mantella',P,dipinto('#7E6636',256,256,.12,seme,3,20),giro=False,doppio=.006); ims=[capello(c,seme+k,128,48,.24) for k,c in enumerate(('#B8965A','#A3824A','#CBAA6A'))]; ciocche_su(s,P,ims,.125,.022,.010,4,seme,'Paglia',.10,2)
    p,f,u=tubo(P[0]+[0,0,.004],.013,7,tappi=False,rip=9,schiaccia=1.2); s.capo('Corda_collo',p,f,u,corda('#8E6E3A',256,64,24)[0]); return P
def fasce_gambe(s,col,col2):
    s.tinta('stivali','#4A3A2A'); s.gambali=(col,col2)
def gambali(s):
    """strisce di stoffa avvolte attorno allo stinco, con il laccio sotto il ginocchio"""
    if not hasattr(s,'gambali'): return
    col,col2=s.gambali; h=512; y,x=np.mgrid[0:h,0:256]; g=((y+x*.25)/64)%1; im=tela(col,h,256,7,.08,51)[0]*(1-.34*np.exp(-(np.minimum(g,1-g)/.05)**2)+.06*g)[...,None]
    for l in 'LR':
        A_,B_=s.R['DEF-shin.'+l][0],s.R['DEF-foot.'+l][0]; q=np.linspace(.52 if s.nome in GONNE else .10,.94,15); C=A_+(B_-A_)*q[:,None]; fi=np.linspace(0,2*pi,25); D=np.broadcast_to(np.stack([np.sin(fi),-np.cos(fi),0*fi],-1),(15,25,3)); w=s.V[:,O('DEF-shin.'+l)]+s.V[:,O('DEF-foot.'+l)]; bv=s.bvh(w>.4); r=s.guscio(bv,np.broadcast_to(C[:,None],D.shape),D,.007,(1.2,1.4),3,.03); r=np.minimum(r,np.median(r)*1.5); v=((np.linspace(0,8*15/16,15)[:,None]+fi/(2*pi))%1); r=r+.004*(1-v); P=C[:,None]+D*r[...,None]; s.vesti('Gambale_'+l,P,im,doppio=.003,W_=s.pesi_vicini(P.reshape(-1,3),sel=w>.35))
        p,f,u=tubo(P[1]+[0,0,.002],.0070,6,tappi=False,rip=6,schiaccia=1.6); s.capo('Laccio_'+l,p,f,u,tela(col2,128,64,7,.08)[0],W_=s.pesi_vicini(p,sel=w>.35))
def crocchia(s,col,z=.30,ind=.02,r=.050,nastro_=VERMIGLIO):
    c,h=testa_c(s); Q=s.P[s.V[:,O('DEF-head')]>.6]; k=Q[(abs(Q[:,2]-(c[2]+z*h))<.02)]; b=np.array([0,k[:,1].max()+ind,c[2]+z*h]); im=corda(col,384,64,9)[0]; t=np.linspace(0,2*pi*2.6,46); R=np.linspace(r*.62,.004,46); C=np.stack([R*np.cos(t),np.linspace(0,r*.75,46),R*np.sin(t)],1)+b; p,f,u=tubo(C,np.linspace(r*.42,r*.30,46),8,rip=5,su=(0,1,0)); s.capo('Crocchia',p,f,u,im,W_=peso1('DEF-head',len(p)))
    q=np.linspace(0,2*pi,25); p,f,u=tubo(np.stack([np.cos(q)*r*.80,0*q,np.sin(q)*r*.80],1)+b+[0,-.006,0],.009,7,tappi=False,rip=5,su=(0,1,0)); s.capo('Nastro',p,f,u,tela(nastro_,128,64,7,.08)[0],W_=peso1('DEF-head',len(p))); return b
# ================= la storia
def maren():
    """ottava figlia, diciassette anni: base giovane allungata, viso calmo"""
    s=Fig('maren','pim',31)
    s.tinta('pelle','#CC9670'); s.tinta('capelli','#2E201B',1.); s.tinta('tunica','#DDD3BC',.8); s.tinta('calzoni','#46586E'); s.iride('#4A3A24')
    s.volto(VOLTO_M); s.velo((.085,-.15,.975),(.035,.05,.022),'#D0604A',.26); s.velo((0,-.21,.985),(.018,.04,.013),'#C85A40',.14)
    s.corpo(**CORPO_M); hz=s.R['DEF-hips'][0][2]; print('teste',[round(float(v),3) for v in testa_c(s)[0]],testa_c(s)[1],hz)
    go=tela('#46505F',512,768,8,.08,3)[0]; yy,xx=np.mgrid[0:512,0:768]; go[(yy>424)&(yy<440)]=hexc('#C9B98C'); go[(yy>452)&(yy<458)]=hexc('#C9B98C'); go=orlo(go,10,.72,None,'b'); fi=np.linspace(0,2*pi,57); zk=s.R['DEF-shin.L'][0][2]; P=cilindro(s,fi,hz+.06,zk-.13,.014,18,cade=True,liscio=(1,2)); r=np.linspace(0,1,18)[:,None]; c=np.stack([0*fi,asse(s,hz)+0*fi],-1); P[...,:2]=c+(P[...,:2]-c)*(1+.22*r[...,None]+.035*r[...,None]*np.sin(fi*11)[None,:,None]); s.vesti('Gonna',P,go,doppio=.005,W_=s.pesi_telo(P.reshape(-1,3),.20,.5))
    s.gambali=('#C9B98C','#8E7C56')
    def onda(im): y,x=np.mgrid[0:768,0:768]; k=((y>640)&(((x%64-32)**2+((y-700+((x//64)%2)*26)*1.3)**2)**.5%22<5)); im[k]=im[k]*.35+hexc('#CFE0CF')*.65; return im
    giacca(s,GIADA,'#E3D7B8',.20,.84,.042,VERMIGLIO,3,onda,14,'dietro',.090)
    te=tela('#A5452F',384,384,8,.08)[0]; te=orlo(te,16,.75,'#D8C89A','b'); P,_=cuffia(s,{0:46,35:58,70:96,100:120,140:128,180:132},.006,19,57,liscio=(.8,1.0),orecchie=True); s.vesti('Fazzoletto',P,te,W_=testa_w(P)); b=P[-1][28]; c0,h=testa_c(s); tr=corda('#2E201B',384,64,15)[0]
    a=b+[0,-.004,.02]; bv=s.bvh(tronco(s,.6),[q for q in s.pz if q['nome']=='Giacca']); L=[a,a+[.006,.030,-.05]]
    for q in(.13,.22,.31): z=a[2]-q; x=.012+.10*q; y=bv.ray_cast(Vector((x,1,z)),Vector((0,-1,0)))[0]; L.append(np.array([x,(y.y if y else L[-1][1])+.026,z]))
    C=spline(L,18); t=np.linspace(0,1,18); p,f,u=tubo(C,(.026*(1-.40*t))*(1+.16*np.sin(t*52)),9,rip=1); g=np.clip((a[2]-.05-p[:,2])/.10,0,1)[:,None]; s.capo('Treccia',p,f,u,tr,W_=peso1('DEF-head',len(p))*(1-g)+s.pesi_vicini(p)*g); p,f,u=tubo(np.array([C[-1]+[0,0,.02],C[-1],C[-1]-[0,0,.018],C[-1]-[0,0,.05]]),np.array([.016,.019,.015,.005]),8); s.capo('Fermo',p,f,u,tela('#4C7864',64,64,7)[0],W_=s.pesi_vicini(p)); return s
VOLTO_M=[((0,-.21,.985),(.030,.06,.026),(0,.014,.002),(.72,.80,.78)),((0,-.12,.90),(.06,.07,.04),(0,.004,-.012),(.84,1,1.05))]
CORPO_M=dict(busto=(1.10,.88,.92),anche=(1.06,.98,1.0),braccia=(1.12,.86),mani=(.98,.84),cosce=(1.16,.90),gambe=(1.16,.86),piedi=(1.,.86),collo=(1.35,.86),testa=(.76,.74,.76),tutto=1.20)
def old_tam():
    s=Fig('old_tam','uomo',32)
    s.tinta('pelle','#B58460'); s.tinta('capelli','#C2BCAF',1.); s.tinta('camicia','#CFC3A4',.85); s.tinta('gilet','#CFC3A4',.85); s.tinta('calzoni','#5E5A4C'); s.tinta('cintura','#5E5A4C'); fasce_gambe(s,'#A8976E','#6E6040'); s.iride('#5A4632')
    s.rughe(RUGHE_U+[((.076,1.560),(.088,1.571),(.095,1.577)),((.034,1.519),(.052,1.512),(.070,1.517)),((.020,1.617),(.045,1.622),(.070,1.614)),((.018,1.630),(.045,1.636),(.068,1.629)),((.052,1.488),(.066,1.500),(.074,1.515)),((.050,1.480),(.060,1.466),(.064,1.450))],.0013,.60)
    s.volto([((0,-.19,1.51),(.036,.07,.036),(0,.004,-.008),(.92,1.0,1.10)),((.080,-.11,1.495),(.035,.06,.035),(-.014,.018,0),(1,1,1)),((.09,-.05,1.43),(.05,.08,.05),(-.014,.004,.004),(1,1,1)),((.135,-.01,1.53),(.03,.05,.05),(.004,0,-.006),(1,1.1,1.22))]); s.velo((0,-.19,1.515),(.03,.05,.02),'#A8503E',.20)
    s.barba(.012,.86,-.004,1.440,1.37); s.baffo=1.481; barba_ciocche(s,60,1.440,1.36,'#C8C2B6',.085,.018,33,.036); baffi(s,'#CCC6BA',.070,.062,6,.013)
    s.corpo(busto=(.98,.78,.72),anche=(1.0,.82,.82),braccia=(1.02,.74),mani=(1.0,.84),cosce=(1.0,.78),gambe=(1.0,.78),piedi=(.95,.90),collo=(1.05,.80),testa=(.96,.93,.96),tutto=.955); s.curva({'DEF-spine.001':4,'DEF-spine.002':10,'DEF-spine.003':12,'DEF-neck':6,'DEF-head':-24})
    giacca(s,'#6E6A52','#3E4A3E',.20,.86,.030,'#4A4636',4,None,18,'davanti',.070); P=paglia_mantella(s)
    lg,_=legno('#6E5232',seed=32); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.14,9,.0140,lg,storta=.009,seme=7); s.rigido('Bastone',orienta(tubi([T_],lg)),'DEF-hand.R',True); return s
def old_edda():
    s=Fig('old_edda','donna',33)
    s.tinta('pelle','#BC8A64'); s.tinta('capelli','#B0AAA2',1.0); s.tinta('camicia','#CFC3A8',.85); s.tinta('corpetto','#CFC3A8',.85); s.tinta('gonna','#5C4A56',1,fasce([(.35,.008,'#B79A62')])); fasce_gambe(s,'#B0A07A','#6E6040'); s.iride('#54402C')
    s.rughe(RUGHE_D+[((.004,1.668),(.025,1.671),(.050,1.666)),((.006,1.677),(.028,1.681),(.048,1.676)),((.010,1.536),(.010,1.530),(.009,1.526)),((.036,1.548),(.044,1.534),(.046,1.516))],.0012,.52)
    s.volto([((0,-.13,1.572),(.028,.05,.036),(0,.006,-.004),(1.10,1.0,1.0)),((.062,-.07,1.553),(.042,.06,.038),(.010,-.006,-.006),(1,1,1)),((.055,-.03,1.480),(.045,.06,.036),(.008,-.002,-.002),(1,1,1)),((0,-.12,1.525),(.030,.04,.016),(0,.006,-.002),(1,1,.9))]); s.velo((.060,-.10,1.565),(.026,.05,.020),'#B8584A',.26); s.velo((.044,-.10,1.592),(.024,.04,.010),'#A04A40',.20)
    s.corpo(busto=(.92,1.16,1.26),anche=(1,1.18,1.26),braccia=(.94,1.18),mani=(.98,1.02),cosce=(.90,1.14),gambe=(.90,1.08),collo=(.85,1.16),testa=(.98,1.06,1.03),tutto=.945); s.curva({'DEF-spine.001':3,'DEF-spine.002':8,'DEF-spine.003':9,'DEF-neck':5,'DEF-head':-20})
    giacca(s,'#54607A','#C4B48A',.22,.84,.040,'#8A4A3A',5,None,14,'davanti',.090); crocchia(s,'#B0AAA2',.10,.012,.050,'#54607A')
    te=tela('#D6CBB0',512,384,6,.05,3)[0]; te=orlo(te,12,.76,'#54607A','blr'); k=s.R['DEF-hips'][0][2]; bv=s.bvh(tronco(s,.55),[q for q in s.pz if q['nome'] in('Falde','Fascia')]); fi=np.radians(np.linspace(-50,50,23)); P=cilindro(s,fi,k+.075,k-.34,.008,16,bv=bv,cade=True); s.vesti('Grembiule',P,te,giro=False,W_=s.pesi_telo(P.reshape(-1,3),.10,.4)); fazzoletto_collo(s,'#7A3E36','#D8C08A',16,26,30,.062,{0:52,40:44,90:32,180:30}); return s
def vales_elder():
    s=Fig('vales_elder','uomo',34)
    s.tinta('pelle','#B27E58'); s.tinta('capelli','#8A857C',1.); s.tinta('camicia','#D2C8AE',.85); s.tinta('gilet','#D2C8AE',.85); s.tinta('calzoni','#3E4656'); s.tinta('cintura','#3E4656'); s.tinta('stivali','#2E2A28'); s.iride('#3C342A')
    s.rughe(RUGHE_U+[((.006,1.590),(.008,1.602),(.007,1.612)),((.020,1.617),(.045,1.622),(.070,1.614)),((.052,1.488),(.066,1.500),(.074,1.515))],.0013,.55)
    s.volto([((0,-.19,1.512),(.034,.07,.034),(0,-.004,-.006),(.84,1.1,1.05)),((.10,-.05,1.43),(.055,.08,.05),(.012,0,-.006),(1,1,1)),((.055,-.12,1.60),(.05,.05,.03),(0,-.004,-.006),(1,1,1)),((.080,-.11,1.495),(.035,.06,.035),(.004,-.002,-.006),(1,1,1))])
    s.barba(-.004,.90,-.006,1.440,1.37); s.baffo=1.481; barba_ciocche(s,80,1.436,1.30,'#8E897F',.120,.017,34,.026); baffi(s,'#98938A',.105,.090,6,.012)
    s.corpo(busto=(1.0,1.10,1.12),anche=(1.0,1.10,1.12),braccia=(1.0,1.0),mani=(1.0,.94),cosce=(1.0,1.0),gambe=(1.0,.94),piedi=(.98,.88),testa=(.96,.96,.96),tutto=.985)
    def losanghe(im): y,x=np.mgrid[0:768,0:768]; k=((abs(x%96-48)+abs(y%96-48))<13)&((abs(x%96-48)+abs(y%96-48))>7); im[k]=im[k]*.45+hexc('#A8B4C8')*.55; return im
    giacca(s,ARDESIA,VERMIGLIO,.62,.96,.085,'#2E3444',6,losanghe,20,'davanti',.080,.024)
    fe=tela('#2E3444',256,384,7,.07,8)[0]; P,_=cuffia(s,{0:52,60:60,110:80,180:92},.010,12,41); t=np.linspace(1,0,12)[:,None]; P[...,2]+=.060*sm(t,.0,.7); c0=P[-1].mean(0); P[...,:2]+=(P[...,:2]-c0[:2])*(.10*sm(t,.1,.6)*(1-sm(t,.7,1)))[...,None]; s.vesti('Copricapo',P,fe,W_=testa_w(P)); p,f,u=tubo(P[-1]+[0,0,.012],.014,8,tappi=False,rip=5,schiaccia=1.8); s.capo('Bordo',p,f,u,tela(VERMIGLIO,256,64,7,.08)[0],W_=peso1('DEF-head',len(p))); e=P[-1][0]+[0,-.010,.014]; p,f,u=tubo(np.array([e+[0,.004,0],e+[0,-.006,0],e+[0,-.012,0]]),np.array([.020,.019,.008]),12,su=(0,0,1)); s.capo('Placca',p,f,u,dipinto('#6FA98C',32,32,.08),W_=peso1('DEF-head',len(p)))
    lg,_=legno('#3E2A1E',seed=35); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.34,9,.0140,lg,storta=.003,seme=9); L=tubi([T_],lg); ot=dipinto('#B8944A',32,32,.08); q=np.linspace(0,2*pi,21); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); n=np.cross(x,d); e=P[-1]; L.append((*tubo(np.array([e+d*.045+(x*np.cos(a)+d*np.sin(a))*.045 for a in q]),.0065,7,tappi=False,rip=3,su=tuple(n)),ot)); L.append((*tubo(np.array([e-d*.02,e,e+d*.012]),np.array([.016,.018,.012]),9),ot)); s.rigido('Bastone',orienta(L),'DEF-hand.R',True); return s
def goatherd():
    s=Fig('goatherd','uomo',35)
    s.liscia(.6,1.585,1.68); s.tinta('pelle','#A86F48'); s.tinta('capelli','#4A2E1E',1.); s.tinta('camicia','#7E4634',.9); s.tinta('gilet','#7E4634',.9); s.tinta('calzoni','#6A5C42'); s.tinta('cintura','#4A3020'); fasce_gambe(s,'#8E7A54','#4E3E28'); s.iride('#5E7048')
    s.volto([((0,-.19,1.515),(.034,.06,.030),(0,.006,.008),(.90,1.05,.85)),((.09,-.05,1.43),(.055,.08,.05),(-.008,.004,0),(1,1,1)),((.048,-.12,1.545),(.036,.05,.036),(0,0,0),(1.08,1,1.06))]); s.velo((0,-.18,1.52),(.03,.05,.02),'#B84E34',.32); s.velo((.075,-.12,1.505),(.03,.05,.02),'#B84E34',.28)
    s.barba(-.010,.94,-.004,1.440,1.37); s.baffo=1.482; baffi(s,'#543422',.060,.034,6,.014)
    s.corpo(busto=(.98,.90,.82),anche=(1.0,.90,.86),braccia=(1.02,.86),mani=(1.0,.92),cosce=(1.06,.92),gambe=(1.06,.92),piedi=(.98,.88),collo=(1.04,.88),testa=(.96,.94,.95),tutto=.99)
    giacca(s,'#8A4A34','#D0BC8C',.16,.70,.018,'#3F6A56',7,None,20,'fianco',.080)
    la=dipinto('#C9BD9C',512,512,.12,4,7,7); fi=np.linspace(np.radians(26),np.radians(334),45); zs=s.R['DEF-upper_arm.L'][0][2]; sel=tronco(s,.55); P=mantello(s,interp_fi(fi,{0:50,40:40,90:27,180:26}),.36,.040,fi,8,9,liscio=(1.,1.4),sel=sel); s.vesti('Vello',P,la,giro=False,doppio=.010,W_=s.pesi_vicini(P.reshape(-1,3),sel=tronco(s,.8))); ciocche_su(s,P,[dipinto(c,96,64,.10,3,9,14) for c in('#CDC1A1','#DACFB2','#BBAE8C')],.060,.050,.016,1,36,'Lana',.30,sel=tronco(s,.8))
    fe=dipinto('#5A6A4A',384,512,.07,3,14,14); P,fi=cuffia(s,{0:62,60:70,120:86,180:96},.012,12,41); t=np.linspace(1,0,12)[:,None]; P[...,2]+=.050*t**1.5; e=P[-1]; o_=e-e.mean(0); o_[:,2]=0; o_/=np.linalg.norm(o_,axis=1,keepdims=True); br=[e+o_*(.075*k)+[0,0,1]*np.array((.020*k*(1+np.cos(fi*2+.4)*.7))[:,None]) for k in np.linspace(.2,1,5)]; P=np.r_[P,np.array(br)]; s.vesti('Cappello',P,fe,doppio=.006,W_=testa_w(P)); p,f,u=tubo(e+o_*.005+[0,0,.012],.010,6,tappi=False,rip=4,schiaccia=1.6); s.capo('Nastro',p,f,u,corda(VERMIGLIO,256,48,40)[0],W_=peso1('DEF-head',len(p))); b=e[31]+[0,0,.012]; C=spline([b,b+[-.012,.010,.05],b+[-.010,.030,.10],b+[-.002,.055,.145]],6); p,f,u=ciocca(C,.026,.004,(-1,0,.1),4); s.capo('Penna',np.r_[p,p+[.002,0,0]],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],capello('#D8D2C2',5,64,48,.2),W_=peso1('DEF-head',2*len(p)))
    lg,_=legno('#7A5C38',seed=36); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.46,9,.0150,lg,storta=.006,seme=11); L=tubi([T_],lg); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); e=P[-1]
    for sx in(-1,1): L.append((*tubo(spline([e-d*.03,e+d*.03+x*sx*.022,e+d*.10+x*sx*.034],7),np.linspace(.013,.008,7),7),lg))
    L.append((*tubo(np.array([c+d*k for k in(.10,.12,.14,.16)]),.0185,8,rip=2),corda('#A08450',128,48,12)[0])); s.rigido('Forcella',orienta(L),'DEF-hand.R',True); return s
# ================= i mestieri
def vat_brewer():
    s=Fig('vat_brewer','uomo',36)
    s.tinta('pelle','#B87C56'); s.tinta('capelli','#2A2220',1.); s.tinta('camicia','#C8BC9C',.85); s.tinta('gilet','#C8BC9C',.85); s.tinta('calzoni','#454E60'); s.tinta('cintura','#454E60'); fasce_gambe(s,'#5E687C','#363E4E'); s.iride('#4A3422'); s.rughe(RUGHE_U,.0010,.38)
    s.volto([((0,-.19,1.515),(.038,.06,.034),(0,.012,-.002),(1.18,.95,1.0)),((.10,-.05,1.43),(.060,.08,.055),(.020,-.002,-.004),(1,1,1)),((.080,-.11,1.495),(.040,.06,.038),(.010,-.008,0),(1,1,1))]); s.velo((0,-.19,1.515),(.035,.05,.022),'#C04E38',.40); s.velo((.078,-.12,1.505),(.034,.05,.024),'#C04E38',.34); s.velo((.05,-.10,1.44),(.06,.07,.03),'#3A2A24',.10)
    s.barba(-.018,.94,-.008,1.440,1.37)
    s.corpo(busto=(1.0,1.32,1.40),anche=(1.0,1.26,1.34),braccia=(1.0,1.28),mani=(1.,1.06),cosce=(.94,1.16),gambe=(.94,1.10),piedi=(1.,.88),collo=(.86,1.16),testa=(.96,1.02,1.0),tutto=.985)
    def righe_(im): y,x=np.mgrid[0:768,0:768]; k=(y>560)&(y<640); im[k]=hexc('#D8CCAC')*(im[k].mean(1,keepdims=True)/100).clip(.8,1.1); k=(y>585)&(y<615)&((x%80)<40); im[k]=hexc(VERMIGLIO); return im
    giacca(s,'#44586C','#D8CCAC',.18,.62,.040,'#D8CCAC',8,righe_,24,'davanti',.075)
    P,_=cuffia(s,{0:54,60:62,120:86,180:98},.006,12,49); e=P[-1]; p,f,u=tubo(e,.0105,8,tappi=False,rip=6,schiaccia=1.7); s.capo('Fascia_testa',p,f,u,corda('#DCD2B8',384,64,14)[0],W_=peso1('DEF-head',len(p))); b=e[3]+[0,-.006,.0]
    for sx in(-1,1): C=spline([b,b+[sx*.018,-.008,.012],b+[sx*.036,-.004,.024],b+[sx*.052,.002,.028]],8); p,f,u=tubo(C,np.array([.007,.010,.013,.015,.016,.015,.012,.006]),8,schiaccia=1.5); s.capo('Nodo',p,f,u,tela('#DCD2B8',128,128,7)[0],W_=peso1('DEF-head',len(p)))
    p,f,u=tubo(np.array([b+[-.013,-.010,.004],b+[0,-.016,.004],b+[.013,-.010,.004]]),np.array([.009,.013,.009]),8); s.capo('Nodo',p,f,u,tela('#D2C6A8',128,128,7)[0],W_=peso1('DEF-head',len(p)))
    paletta(s,.66,'#A07E4E',(.060,.013,.16)); return s
def vales_baker():
    s=Fig('vales_baker','donna',37)
    s.liscia(.55,1.50,1.70); s.tinta('pelle','#C08A62'); s.tinta('capelli','#4A2A1C',.95); s.tinta('camicia','#D8CDB4',.85); s.tinta('corpetto','#D8CDB4',.85); s.tinta('gonna','#7A4A34',1,fasce([(.34,.010,'#D8C08A')])); fasce_gambe(s,'#C4B690','#86754E'); s.iride('#5A4028')
    s.volto([((0,-.13,1.572),(.028,.05,.036),(0,.016,.002),(1.08,.80,.84)),((.062,-.07,1.553),(.042,.06,.040),(.018,-.012,-.002),(1,1,1)),((.055,-.03,1.480),(.045,.06,.036),(.010,-.002,.002),(1,1,1)),((0,-.13,1.522),(.034,.04,.014),(0,-.002,0),(1.10,1,1.12))]); s.velo((.064,-.10,1.565),(.028,.05,.022),'#CC5238',.42); s.velo((.03,-.13,1.60),(.030,.05,.014),'#EDE4D0',.22)
    s.corpo(busto=(.94,1.26,1.40),anche=(1.,1.26,1.36),braccia=(.95,1.48),mani=(.97,1.08),cosce=(.94,1.24),gambe=(.94,1.18),collo=(.80,1.38),testa=(.97,1.10,1.06),tutto=.965)
    giacca(s,'#B5583A','#E3D7B8',.20,.60,.030,'#E3D7B8',9,None,14,'dietro',.075)
    te=tela('#E0D6BE',512,384,6,.05,4)[0]; y,x=np.mgrid[0:512,0:384]; rg=RNG(5)
    for _ in range(22): cx,cy,r=rg.uniform(30,354),rg.uniform(60,470),rg.uniform(8,30); m_=np.exp(-(((x-cx)**2+(y-cy)**2)/r**2))[...,None]*rg.uniform(.2,.5); te=te*(1-m_)+hexc('#F6F0E2')*m_
    te=orlo(te,12,.76,'#B5583A','blr'); k=s.R['DEF-hips'][0][2]; bv=s.bvh(tronco(s,.55),[q for q in s.pz if q['nome'] in('Falde','Fascia')]); fi=np.radians(np.linspace(-58,58,25)); P=cilindro(s,fi,k+.09,k-.36,.008,16,bv=bv,cade=True); s.vesti('Grembiule',P,te,giro=False,W_=s.pesi_telo(P.reshape(-1,3),.08,.5))
    li=tela('#E3D7B8',384,384,7,.05)[0]; li=orlo(li,12,.78,'#B5583A','b'); P,_=cuffia(s,{0:58,45:70,90:96,135:116,180:124},.010,16,49,orecchie=True); s.vesti('Fazzoletto',P,li,W_=testa_w(P)); b=P[-1][24]
    for sx in(-1,1): C=spline([b+[0,.004,.01],b+[sx*.03,.028,-.02],b+[sx*.055,.030,-.085]],7); p,f,u=ciocca(C,.055,.010,(0,1,0),5); s.capo('Nodo',np.r_[p,p-[0,.003,0]],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],li,W_=peso1('DEF-head',2*len(p)))
    lg,_=legno('#A47E4C',seed=37); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.56,9,.0145,lg); L=tubi([T_],lg); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); n=np.cross(x,d); t=np.linspace(0,1,9); w=.095*np.sin(pi*np.clip(t*.62+.10,0,1))**.45; w[-1]*=.55; q=np.linspace(0,2*pi,13); e=c+d*.53; B=np.array([[e+d*.30*k+x*a*np.cos(v)+n*.008*np.sin(v) for v in q] for k,a in zip(t,w)]); pp=np.r_[B.reshape(-1,3),B[0,:-1].mean(0)[None],B[-1,:-1].mean(0)[None]]; L.append((pp,np.r_[griglia(13,9),[(117,i+1,i) for i in range(12)],[(118,104+i,105+i) for i in range(12)]],np.r_[quad_uv(13,9),[[.5,0],[.5,1]]],lg)); s.rigido('Pala',orienta(L),'DEF-hand.R',True); return s
def rice_farmer():
    s=Fig('rice_farmer','donna',38)
    s.liscia(.75,1.50,1.71); s.tinta('pelle','#AE7850'); s.tinta('capelli','#2A201C',.95); s.tinta('camicia','#C9BE9E',.85); s.tinta('corpetto','#C9BE9E',.85); s.tinta('gonna','#5E6A48',1); fasce_gambe(s,'#8E8258','#565034'); s.iride('#3E2E20')
    s.volto([((0,-.13,1.572),(.026,.05,.036),(0,.014,.004),(.94,.86,.88)),((.062,-.07,1.553),(.038,.06,.036),(.014,-.008,.002),(1,1,1)),((.055,-.03,1.480),(.036,.06,.030),(.002,0,.004),(1,1,1)),((0,-.13,1.522),(.03,.04,.012),(0,-.003,0),(1.05,1,1.15))]); s.velo((.062,-.10,1.565),(.028,.05,.022),'#B04E34',.36)
    s.corpo(busto=(.97,1.04,1.04),anche=(1,1.06,1.10),braccia=(.98,1.16),mani=(.98,1.04),cosce=(1.0,1.08),gambe=(1.0,1.06),collo=(.92,1.12),testa=(.97,1.04,1.02),tutto=.97)
    def crocette(im): y,x=np.mgrid[0:768,0:768]; a,b=x%64-32,y%64-32; k=((abs(a)<2.5)&(abs(b)<9))|((abs(b)<2.5)&(abs(a)<9)); im[k]=im[k]*.3+hexc('#DAD2B4')*.7; return im
    giacca(s,'#424F66','#8E3A2A',.20,.74,.024,'#8E3A2A',10,crocette,16,'dietro',.075); cono(s,.275,.150,.022,17,'#C0A05C',-.13)
    vi,_=vimini('#A8854E',256,512,30,12); hz=s.R['DEF-hips'][0][2]; L=cesto(np.array([.215,-.03,hz-.13]),.085,.075,.15,vi,1.05); er=capello('#8FA04E',3,96,48,.2); rg=RNG(9)
    for i in range(26): a=rg.uniform(0,2*pi); q=np.array([.215+.05*np.cos(a),-.03+.045*np.sin(a),hz-.02]); di=np.array([np.cos(a)*.35,np.sin(a)*.35,1]); l=rg.uniform(.08,.14); C=np.array([q+di*l*k for k in np.linspace(0,1,5)]); n=np.array([np.cos(a),np.sin(a),.1]); p,f,u=ciocca(C,.014,.003,n,3); L.append((np.r_[p,p-n*.001],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],er))
    s.rigido('Cestino',L,'DEF-hips'); return s
def bridge_porter():
    s=Fig('bridge_porter','uomo',39)
    s.liscia(.85,1.585,1.69); s.tinta('pelle','#B47A52'); s.tinta('capelli','#241C1A',1.); s.liscia(.85,1.36,1.60); s.tinta('camicia','#CFC4A6',.85); s.tinta('gilet','#CFC4A6',.85); s.tinta('calzoni','#6E5A40'); s.tinta('cintura','#6E5A40'); fasce_gambe(s,'#3E4A5E','#28303E'); s.iride('#3E2E20')
    s.volto([((0,-.19,1.51),(.038,.07,.036),(0,.028,.010),(.82,.78,.76)),((.09,-.05,1.43),(.055,.08,.05),(-.004,.004,.004),(1,1,1)),((.135,-.01,1.53),(.03,.05,.05),(-.004,0,0),(.92,.95,.92)),((.048,-.12,1.545),(.036,.05,.036),(0,0,0),(1.10,1,1.10))]); s.velo((.074,-.12,1.505),(.03,.05,.02),'#C05A3E',.28); s.barba(-.026,.90,-.012,1.440,1.37)
    s.corpo(busto=(1.02,1.02,.90),anche=(1.0,.92,.88),braccia=(1.02,1.06),mani=(1.0,.98),cosce=(1.06,1.02),gambe=(1.06,1.04),piedi=(.97,.90),collo=(1.02,.98),testa=(.96,.94,.95),tutto=1.0)
    giacca(s,'#4A7A66','#2E3A44',.14,.50,.022,'#B5432E',11,None,22,'fianco',.070)
    P,_=cuffia(s,{0:52,45:62,100:92,180:112},.008,14,49); te=tela('#D8CDB0',384,384,7,.06)[0]; yy,xx=np.mgrid[0:384,0:384]; k=((yy>300)&(yy<318))|((yy>330)&(yy<340)); te[k]=hexc('#3E5A7A'); te=orlo(te,14,.76,None,'b'); s.vesti('Telo_testa',P,te,W_=testa_w(P)); b=P[-1][24]
    for sx in(-1,1): C=spline([b+[0,.004,.01],b+[sx*.026,.026,-.02],b+[sx*.044,.028,-.080]],7); p,f,u=ciocca(C,.045,.010,(0,1,0),5); s.capo('Nodo',np.r_[p,p-[0,.003,0]],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],te,W_=peso1('DEF-head',2*len(p)))
    # telaio da spalla con sacchi, cassa e stuoia arrotolata
    lg,_=legno('#7E5E3A',seed=39); lg2,_=legno('#A27C4C',seed=40); co=corda('#B09458',256,48,22)[0]; bv=s.bvh(tronco(s,.6),[q for q in s.pz if q['nome']=='Giacca']); z=s.R['DEF-spine.003'][0][2]; y=max(bv.ray_cast(Vector((0,1,q)),Vector((0,-1,0)))[0].y for q in(z-.15,z,z+.12))+.022; L=[]
    for sx in(-1,1): L.append((*tubo(np.array([[sx*.15,y,z-.36],[sx*.15,y,z-.05],[sx*.14,y+.005,z+.42]]),.014,8,rip=2,su=(1,0,.1)),lg)); L.append((*tubo(np.array([[sx*.15,y,z-.30],[sx*.15,y+.12,z-.31],[sx*.15,y+.24,z-.30]]),.012,7,su=(0,0,1)),lg))
    for q in(-.28,-.02,.22,.38): L.append((*tubo(np.array([[-.17,y+.004,z+q],[0,y+.006,z+q],[.17,y+.004,z+q]]),.011,7,su=(0,0,1)),lg))
    def scatola(c,a,b,h,im):
        V_=np.array([[x*a,y_*b,z_*h] for z_ in(-1,1) for x,y_ in((-1,-1),(1,-1),(1,1),(-1,1))])/2+c; PP=[];FF=[];UU=[]
        for i,q in enumerate(((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0))): PP+=list(V_[list(q)]); FF+=[(4*i,4*i+1,4*i+2),(4*i,4*i+2,4*i+3)]; UU+=[[0,0],[1,0],[1,1],[0,1]]
        return np.array(PP),np.array(FF),np.array(UU,float),im
    L.append(scatola(np.array([0,y+.125,z-.21]),.29,.20,.17,lg2)); L+= [scatola(np.array([0,y+.125,z-.21+q]),.30,.21,.018,lg) for q in(-.070,.070)]
    sa=tela('#C2AE80',128,128,7,.10)[0]
    for x_,zz,h_ in((-.075,.01,.24),(.078,.0,.22)): t=np.linspace(0,1,9); r=.080*np.array([.55,.92,1.0,1.02,1.0,.92,.74,.34,.42]); C=np.stack([x_+0*t,y+.115+.010*np.sin(t*3),z-.125+zz+h_*t],1); L.append((*tubo(C,r,13,rip=1,su=(1,0,.1)),sa)); q=np.linspace(0,2*pi,15); L.append((*tubo(np.stack([x_+.032*np.cos(q),C[7,1]+.032*np.sin(q),0*q+C[7,2]],1),.007,6,tappi=False,rip=2),co))
    st=paglia('#B4A05C',128,128,5)[0]; L.append((*tubo(np.array([[-.22,y+.09,z+.21],[0,y+.09,z+.215],[.22,y+.09,z+.21]]),.060,13,rip=1,su=(0,0,1)),st)); 
    for x_ in(-.13,.13): q=np.linspace(0,2*pi,17); L.append((*tubo(np.stack([0*q+x_,y+.09+.064*np.cos(q),z+.212+.064*np.sin(q)],1),.007,6,tappi=False,rip=2,su=(1,0,0)),co))
    s.rigido('Telaio',orienta(L),'DEF-spine.003'); cu=tela('#8E3A2A',64,256,7)[0].transpose(1,0,2); sel=tronco(s,.62); bv=s.bvh(sel,[q for q in s.pz if q['nome']=='Giacca']); zn=s.R['DEF-neck'][0][2]
    for sx in(-1,1): Q,D=superficie(s,[(150*sx,z+.02),(128*sx,zn-.02),(96*sx,zn-.012),(60*sx,zn-.05),(46*sx,z-.03),(62*sx,z-.14),(110*sx,z-.21),(150*sx,z-.24)],.018,bv,40); p,f,u=nastro(Q,D,.040,.007); s.capo('Spallaccio',p,f,u,cu,W_=s.pesi_vicini(p,sel=sel))
    lg3,_=legno('#6E5232',seed=41); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.30,9,.0140,lg3,storta=.006,seme=5); s.rigido('Bastone',orienta(tubi([T_],lg3)),'DEF-hand.R',True); return s
def vales_child():
    s=Fig('vales_child','pim',40)
    s.tinta('pelle','#C08A62'); s.tinta('capelli','#2A201C',1.); s.tinta('tunica','#D2C7AA',.85); s.tinta('calzoni','#4C5A70'); s.iride('#4A3424'); s.corpo(piedi=(1.,.86),testa=(.98,1.0,1.0),tutto=.92); s.velo((.085,-.15,.975),(.035,.05,.022),'#D0604A',.38); s.velo((0,-.21,.985),(.018,.04,.013),'#C85A40',.22)
    giacca(s,VERMIGLIO,'#E3D7B8',.13,.66,.030,'#3F7D64',12,None,20,'dietro',.060,.016); cono_schiena(s)
    return s
CAPI=('Giacca','Falde','Manica_','Fascia','Gonna','Mantella','Gambale_')
def togli_coperte(s,anelli=1):
    """toglie le facce del corpo sempre nascoste sotto la giacca: nei gesti ampi la bucherebbero"""
    bv=s.bvh(np.zeros(len(s.P),bool),[q for q in s.pz if q['nome'].startswith(CAPI)]); p=s.P[s.F]; c=p.mean(1); n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; K=[i for i,o in enumerate(OSSA) if any(k in o for k in('head','neck','hand','f_','thumb','foot','toe','shin','forearm'))]; W=s.V[s.F].mean(1); cop=(W[:,K].sum(1)<.12); a=np.cross(n,(.3,.2,.9)); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b=np.cross(n,a)
    N=np.zeros_like(s.P); [np.add.at(N,s.F[:,j],n) for j in range(3)]; _,iv=np.unique(np.round(s.P*1e5).astype(int),axis=0,return_inverse=True); iv=iv.ravel(); M=np.zeros((iv.max()+1,3)); np.add.at(M,iv,N); M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-9; n=M[iv[s.F]].mean(1); print('prima',int(cop.sum()))
    for f in np.nonzero(cop)[0]: cop[f]=sum(bv.ray_cast(Vector(c[f]-n[f]*.004),Vector(d).normalized(),.20)[0] is not None for d in(n[f],n[f]+a[f]*.8,n[f]-a[f]*.8,n[f]+b[f]*.8,n[f]-b[f]*.8))>=3
    v=np.zeros(iv.max()+1); w=v.copy(); F=iv[s.F]; [np.add.at(v,F[:,j],cop*1.) for j in range(3)]; [np.add.at(w,F[:,j],1.) for j in range(3)]; cop=(v/np.maximum(w,1))[F].mean(1)>.5; print('dopo',int(cop.sum()))
    for _ in range(anelli): v=np.zeros(iv.max()+1,bool); v[F[~cop].ravel()]=True; cop&=~v[F].any(1)
    ar=W[:,[i for i,o in enumerate(OSSA) if 'arm' in o]].sum(1); hz=s.R['DEF-hips'][0][2]; zs=s.R['DEF-upper_arm.L'][0][2]; cop|=(ar<.38)&(c[:,2]>hz+.02)&(c[:,2]<zs-.10)&((abs(c[:,0])>.17)|(c[:,1]>asse(s,zs-.2)+.03))&(W[:,[i for i,o in enumerate(OSSA) if any(k in o for k in('hand','f_','thumb'))]].sum(1)<.02)
    print('facce coperte tolte',int(cop.sum()),'su',len(cop)); k=~cop; s.F,s.UV,s.T=s.F[k],s.UV[k],s.T[k]
CAMBI3=dict(rice_helper=('rice_farmer',dict(pelle='#C08C64',capelli='#5A3A26',camicia='#D8CDB0',corpetto='#D8CDB0',gonna='#465670'),'#5E6E4A',{'#424F66':'#9A5038','#8E3A2A':'#D9CCA6','#DAD2B4':'#E8D8A8','#C0A05C':'#B09258','#8E8258':'#6A7488','#565034':'#343E50','#B04E34':'#C8583C'}))
def cambio3(n):
    """stessa geometria, altre tinte (come paesani2.cambio)"""
    import parti,figure as M,paesani2 as B
    da,T,iri,H=CAMBI3[n]; t0,i0,h0=Fig.tinta,Fig.iride,A.hexc; hx=lambda c:h0(H.get(c,c)); Fig.tinta=lambda s,z,col=None,k=1.,disegno=None,tav=True:t0(s,z,T.get(z,col),k,disegno,tav); Fig.iride=lambda s,c:i0(s,iri)
    for m in(parti,M,A,B): m.hexc=hx
    globals()['hexc']=hx; f=globals()[da](); f.nome=n; return f
TUTTI3=['old_tam','old_edda','vales_elder','goatherd','vat_brewer','vales_baker','rice_farmer','bridge_porter','vales_child']
if __name__=='__main__':
    for n in sys.argv[1:]: f=cambio3(n) if n in CAMBI3 else globals()[n](); togli_coperte(f); f.salva()
