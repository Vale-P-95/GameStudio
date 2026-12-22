"""Paesani delle Pianure e di Cedar Deep: nove figure nuove e cinque cambi di volto e vestito sulle forme esistenti."""
import paesani as A
from paesani import *
def testa_w(P): return peso1('DEF-head',P.shape[0]*P.shape[1])
def rasa(s,z0,forza=.85,ombra=.90,avanti=.045):
    """barba dipinta -> pelle con un'ombra di ricrescita: la zona capelli davanti e sotto z0 prende il colore della guancia"""
    m,jj,ii,p=s.tex['testa']; zo=s.Z['testa'][jj,ii]; q=(zo==1)&(p[:,2]<z0)&(p[:,1]<avanti); M=np.zeros(m.shape,'f'); M[jj[q],ii[q]]=1; M=cv2.GaussianBlur(M,(0,0),7)*(m>=0); g=(zo==0)&(p[:,1]<-.03)&(p[:,2]>1.47)&(p[:,2]<1.56); c=np.median(s.img['testa'][jj[g],ii[g]],0)*ombra
    im=s.img['testa']; l=im.mean(2,keepdims=True); d=cv2.GaussianBlur(im,(0,0),9).mean(2,keepdims=True); im[:]=im*(1-M[...,None]*forza)+(c+(l-d)*.35)*M[...,None]*forza; Z=s.Z['testa'].copy(); Z[jj[q],ii[q]]=0; s.Z['testa']=Z
def mozza(s,dita,l='L'):
    """dita perse da tempo: la seconda e terza falange rientrano nella prima, con la punta tonda"""
    for f in dita:
        J=s.R[f'DEF-{f}.02.{l}'][0]; e=s.R[f'DEF-{f}.03.{l}'][1]; ax=(e-J)/np.linalg.norm(e-J); q=s.V[:,O(f'DEF-{f}.02.{l}')]+s.V[:,O(f'DEF-{f}.03.{l}')]; k=np.nonzero(q>.05)[0]; v=s.P[k]-J; a=v@ax; w=np.clip(q[k]*1.3,0,1)*(a>0); L=v-np.outer(a,ax); t=np.clip(a/.05,0,1); nuovo=J+np.outer(.010*t,ax)+L*np.sqrt(1-.85*t**2)[:,None]; s.P[k]+=(nuovo-s.P[k])*w[:,None]
def fazzoletto_collo(s,col,bordo=None,lati=13,davanti=34,dietro=22,off=.012,t0=None,coda=0.):
    """fazzoletto annodato: solo la parte alta della cupola, piu' lunga davanti (gradi di discesa dal collo)"""
    te=tela(col,384,384,8,.09,5)[0]; te=orlo(te,14,.72,bordo,'b'); fi=np.linspace(0,2*pi,49); zs=s.R['DEF-upper_arm.L'][0][2]; c0=np.array([0,asse(s,zs-.10),zs-.10]); a=sum(s.V[:,i] for i,o in enumerate(OSSA) if any(k in o for k in('forearm','hand','f_','thumb'))); bv=s.bvh((a<.35)&(s.V[:,O('DEF-head')]<.3))
    T0=np.radians(interp_fi(fi,t0 or {0:46,40:38,90:27,180:26})); T1=T0+np.radians(lembo(fi,lati,dietro,davanti)); t=np.linspace(0,1,10)[:,None]; th=T0*(1-t)+T1*t; D=np.stack([np.sin(th)*np.sin(fi),-np.sin(th)*np.cos(fi),np.cos(th)],-1); C=np.broadcast_to(c0,D.shape); R_=s.guscio(bv,C,D,off,(1,1.4),3,.05); P=C+D*(R_+.004*np.sin(fi*7)*t)[...,None]; s.vesti('Mantella',P,te,doppio=.005)
    p,f,u=tubo(P[0]+[0,0,.002],.012,7,tappi=False,rip=8,schiaccia=1.3); s.capo('Giro',p,f,u,te)
def pettorina(s,img,z1,z0,mezzo=30,off=.016):
    fi=np.radians(np.linspace(-mezzo,mezzo,17)); P=cilindro(s,fi,z1,z0,off,12); s.vesti('Pettorina',P,img,giro=False); return P
def falda(s,img,z1,z0,mezzo=64,off=.014,anche=.3,gin=0.,nv=14):
    fi=np.radians(np.linspace(-mezzo,mezzo,25)); P=cilindro(s,fi,z1,z0,off,nv,cade=True); s.vesti('Grembiule',P,img,giro=False,W_=s.pesi_telo(P.reshape(-1,3),anche,gin)); return P
def martello(s,lungo=.27):
    lg,_=legno('#7A5530',seed=5); fe=dipinto('#5E6064',64,64,.12); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',lungo,-.10,.0135,lg); L=tubi([T_],lg); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); b=c+d*lungo; t=np.array([-.075,-.066,-.030,.030,.066,.075]); r=np.array([.022,.030,.027,.027,.030,.022]); p,f,u=tubo(np.array([b+x*k for k in t]),r,8,su=tuple(d)); L.append((p,f,u,fe)); s.rigido('Martello',orienta(L),'DEF-hand.R',True)
def ascia(s):
    lg,_=legno('#80592F',seed=7); fe=dipinto('#86888A',64,64,.10); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.36,-.40,.0155,lg); L=tubi([T_],lg); x=np.cross(d,(1,0,0)); x/=np.linalg.norm(x); n=np.cross(x,d); b=c+d*.32
    pr=[(-.045,.030,.017),(.0,.030,.019),(.05,.034,.013),(.10,.058,.006),(.125,.072,.0012)]; ang=np.linspace(0,2*pi,9)[:-1]+pi/8; q=np.array([[b+x*a+d*h*np.sign(np.cos(t))*min(1,abs(np.cos(t))*1.4)+n*w_*np.sign(np.sin(t))*min(1,abs(np.sin(t))*1.4) for t in np.r_[ang,ang[:1]]] for a,h,w_ in pr]); pp=np.r_[q.reshape(-1,3),q[0,:-1].mean(0)[None],q[-1,:-1].mean(0)[None]]; ff=np.r_[griglia(9,5),[(45,i+1,i) for i in range(8)],[(46,36+i,37+i) for i in range(8)]]; L.append((pp,ff,np.r_[quad_uv(9,5),[[.5,0],[.5,1]]],fe)); s.rigido('Ascia',orienta(L),'DEF-hand.R',True)
def sega(s):
    """sega a telaio: il pugno stringe il montante, la lama corre in avanti e sotto"""
    lg,_=legno('#8A6236',seed=8); fe=dipinto('#9A9C9A',64,128,.08); c,_=presa(s); d=verticale(s,'Idle_Staff_Loop'); d/=np.linalg.norm(d); x=avanti_mano(s,d); n=np.cross(x,d); L=[]
    A0,B0=c,c+x*.62; L.append((*tubo(np.array([A0-d*.20,A0-d*.08,A0+d*.06,A0+d*.15]),np.array([.013,.016,.015,.012]),8,rip=1),lg)); L.append((*tubo(np.array([B0-d*.20,B0-d*.05,B0+d*.08,B0+d*.15]),np.array([.013,.015,.014,.012]),8,rip=1),lg)); L.append((*tubo(np.array([A0-d*.01+x*.01,(A0+B0)/2,B0-d*.01-x*.01]),.012,8,rip=2,su=tuple(d)),lg)); L.append((*tubo(np.array([A0+d*.135,(A0+B0)/2+d*.130,B0+d*.135]),.006,6,rip=6,su=tuple(d)),corda('#B08A54',256,32,20)[0]))
    k=61; t=np.linspace(-.01,.63,k); dn=np.where(np.arange(k)%2,.010,0); up=A0+np.outer(t,x)-d*.155; lo=A0+np.outer(t,x)-d*(.188+dn)[:,None]; P=np.r_[up+n*.0012,lo+n*.0012,up-n*.0012,lo-n*.0012]; g=griglia(k,2); L.append((P,np.r_[g,g[:,::-1]+2*k],np.r_[quad_uv(k,2),quad_uv(k,2)],fe)); s.rigido('Sega',orienta(L[:4])+L[4:],'DEF-hand.R',True)
def avanti_mano(s,d):
    """direzione dello sguardo riportata nella mano destra di legame, ortogonale all'asta (posa di attesa col bastone)"""
    BR,BT,_=lega(s.R); tt,Q,H,_=clip('Idle_Staff_Loop'); GR,_=fk(q2m(Q[0]),riposo(BR,BT)); h=O('DEF-hand.R'); v=G@(BR[h]@GR[h].T@np.array([0,0,1.])); v-=d*(v@d); return v/np.linalg.norm(v)
def paletta(s,lungo,col='#8C6A42',testa=(.045,.014,.13),mestolo=False):
    """palo per girare: il pugno sta in alto, la testa pende in basso"""
    lg,_=legno(col,seed=11); c,_=presa(s); d=verticale(s,'Idle_Staff_Loop'); d/=np.linalg.norm(d); x=avanti_mano(s,d); n=np.cross(x,d); L=[(*tubo(np.array([c+d*k for k in np.linspace(-lungo,.14,12)]),.0115,8,rip=2),lg)]; b=c-d*lungo; ang=np.linspace(0,2*pi,13)
    if mestolo: r=np.array([.004,.030,.042,.045,.040,.004]); z=np.array([-.040,-.034,-.018,.0,.0,-.024]); P=np.array([[b+(n*np.cos(a)+x*np.sin(a))*k+d*q for a in ang] for k,q in zip(r,z)]); fe=dipinto('#6A6258',64,64,.10); L.append((P.reshape(-1,3),griglia(13,6),quad_uv(13,6),fe))
    else: w,h,l=testa; t=np.linspace(0,1,8); pr=np.sin(pi*np.clip(t*.80+.12,0,1))**.5; pr[0]*=.4; pr[-1]*=.6; P=np.array([[b-d*(l*k-.02)+n*w*q*np.cos(a)+x*h*np.sin(a)*q for a in ang] for k,q in zip(t,pr)]); pp=np.r_[P.reshape(-1,3),P[0,:-1].mean(0)[None],P[-1,:-1].mean(0)[None]]; e=7*13; L.append((pp,np.r_[griglia(13,8),[(104,i+1,i) for i in range(12)],[(105,e+i,e+i+1) for i in range(12)]],np.r_[quad_uv(13,8),[[.5,0],[.5,1]]],lg))
    s.rigido('Mestolo' if mestolo else 'Paletta',orienta(L),'DEF-hand.R',True)
# ================= Pianure
def smith():
    s=Fig('smith','uomo',12)
    s.tinta('pelle','#A06A48'); s.tinta('capelli','#2A211C',1.); s.tinta('camicia','#8E7A58',.9); s.tinta('gilet','#5E4A34',1.05); s.tinta('calzoni','#3E4650'); s.tinta('cintura','#241812'); s.tinta('stivali','#2E231C'); s.iride('#5A4028'); s.rughe(RUGHE_U,.0010,.40)
    s.volto([((0,-.19,1.515),(.036,.06,.032),(0,.004,-.002),(1.18,1,.92)),((.10,-.05,1.43),(.055,.08,.05),(.016,0,-.004),(1,1,1)),((0,-.13,1.40),(.06,.06,.04),(0,-.010,0),(1.05,1,1)),((.135,-.01,1.53),(.03,.05,.05),(-.004,0,0),(.9,.92,.88))])
    s.velo((0,-.19,1.515),(.035,.05,.022),'#8E3E28',.26); s.velo((.082,-.11,1.52),(.035,.05,.022),'#3A2A22',.20); s.velo((.03,-.14,1.63),(.05,.05,.014),'#3A2A22',.14)      # fuliggine
    s.barba(.030,1.04,.010,1.440,1.37); s.baffo=1.482; baffi(s,'#2C221C',.088,.052,7,.019)
    s.corpo(busto=(.98,1.10,1.02),anche=(1.,.98,.95),braccia=(1.,1.16),mani=(1.,1.04),cosce=(.96,1.02),gambe=(.96,1.0),piedi=(1.,.86),testa=(.94,.96,.95),tutto=1.0)
    te=tela('#7E3A2A',384,384,8,.08)[0]; te=orlo(te,14,.72,'#C9A76A','b'); P,_=cuffia(s,{0:62,50:70,100:96,180:112},.013,13,49); s.vesti('Bandana',P,te,W_=testa_w(P)); b=P[-1][24]
    for sx in(-1,1): C=spline([b+[0,.004,.01],b+[sx*.028,.026,-.02],b+[sx*.045,.028,-.075]],7); p,f,u=ciocca(C,.045,.010,(0,1,0),5); s.capo('Nodo',np.r_[p,p-[0,.003,0]],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],te,W_=peso1('DEF-head',2*len(p)))
    cu,_=cuoio('#4A2F1C',384,384,3); y,x=np.mgrid[0:384,0:384]; rg=RNG(4)
    for _ in range(26): cx,cy,r=rg.uniform(40,344),rg.uniform(30,350),rg.uniform(3,9); m=np.exp(-(((x-cx)**2+(y-cy)**2)/r**2))[...,None]; cu=cu*(1-m*.55)       # bruciature
    cu=orlo(cu,12,.7,'#A5824E'); hz=s.R['DEF-hips'][0][2]; pettorina(s,cu,s.R['DEF-spine.003'][0][2]+.13,hz+.03,31,.020); falda(s,cu,hz+.075,hz-.45,66,.018,.28)
    st=cuoio('#33211A',64,256)[0].transpose(1,0,2); corda_corpo(s,-1.05,s.R['DEF-spine.003'][0][2]-.02,.005,.008,st,'Bretella_0'); corda_corpo(s,1.05,s.R['DEF-spine.003'][0][2]-.02,.006,.008,st,'Bretella_1')
    martello(s); return s
def headman():
    s=Fig('headman','uomo',13)
    s.tinta('pelle','#B07C5A'); s.tinta('capelli','#8E877C',1.); s.tinta('camicia','#B8A67E',.9); s.tinta('gilet','#5A2C2A',1.05); s.tinta('calzoni','#4A4238'); s.tinta('cintura','#3A2416'); s.tinta('stivali','#33261C'); s.iride('#5E6E58')
    s.rughe(RUGHE_U+[((.020,1.617),(.045,1.622),(.070,1.614)),((.052,1.488),(.066,1.500),(.074,1.515)),((.006,1.590),(.008,1.602),(.007,1.612))],.0012,.52)
    s.volto([((0,-.19,1.512),(.034,.07,.034),(0,-.010,-.004),(.78,1.05,1.10)),((.09,-.05,1.43),(.05,.08,.05),(.006,0,-.008),(1,1,1)),((.080,-.11,1.495),(.035,.06,.035),(-.006,.008,-.004),(1,1,1))]); s.velo((.075,-.12,1.505),(.03,.05,.02),'#A8503A',.20)
    s.barba(.060,.94,.012,1.442,1.37); s.baffo=1.481; barba_ciocche(s,90,1.452,1.33,'#8B8479',.075,.024,14,.085); baffi(s,'#97907F',.082,.050)
    s.corpo(busto=(1.02,.94,1.02),anche=(1.0,.92,1.0),braccia=(1.02,.86),mani=(1.0,.88),cosce=(1.06,.86),gambe=(1.06,.86),piedi=(.96,.90),collo=(1.0,.90),testa=(.96,.93,.95),tutto=1.0)
    hz=s.R['DEF-hips'][0][2]; pn=tela('#3E4A5C',512,512,9,.08,4)[0]; yy,xx=np.mgrid[0:512,0:512]; pn[(yy>452)&(yy<464)]=hexc('#B5934E'); pn[(yy>472)&(yy<478)]=hexc('#B5934E'); pn=orlo(pn,12,.72,None,'blr')
    fi=np.linspace(np.radians(20),np.radians(340),51); P=cilindro(s,fi,hz+.10,hz-.42,.016,16,cade=True,liscio=(1,1.6)); r=np.linspace(0,1,16)[:,None]; c=np.stack([0*fi,asse(s,hz)+0*fi],-1); P[...,:2]=c+(P[...,:2]-c)*(1+.16*r[...,None]+.030*r[...,None]*np.sin(fi*9)[None,:,None]); s.vesti('Gonnella',P,pn,giro=False,doppio=.006,W_=s.pesi_telo(P.reshape(-1,3),.30,.0))
    fi=np.linspace(-pi*.95,pi*.95,49)+pi; P=mantello(s,interp_fi(fi,{0:44,40:38,90:29,180:28}),lembo(fi,.13,.10,.04),.022,fi,9,8,onde=.004); s.vesti('Mantella',P,pn,giro=False,doppio=.007)
    pe=capello('#6E5238',21,96,64,.22); rg=RNG(8); L=[]; e=P[0]
    for i in range(len(e)-1):
        for k in range(5): u=rg.uniform(0,1); a=e[i]*(1-u)+e[i+1]*u; o_=a-np.array([0,asse(s,a[2]),a[2]]); o_/=np.linalg.norm(o_)+1e-9; g=o_*.55+np.array([rg.normal(0,.35),rg.normal(0,.35),-.75+.35*(k-2)]); g/=np.linalg.norm(g); l=.050*rg.uniform(.8,1.2); C=np.array([a-g*.010,a+o_*.012+g*l*.35,a+o_*.012+g*l*.7,a+o_*.004+g*l]); pp,ff,uu=ciocca(C,.026,.010,o_+np.array([0,0,.4]),4); fn=np.cross(pp[ff[:,1]]-pp[ff[:,0]],pp[ff[:,2]]-pp[ff[:,0]]).sum(0)@(o_+[0,0,.4]); L.append(pezzo('l',pp,ff if fn>0 else ff[:,::-1],uu*.9+.05,pe))
    q=unisci('Collo',L); q['W']=s.pesi_vicini(q['P']); s.pz.append(q)
    fe=dipinto('#5A2C2A',256,384,.06,3,10,10); P,_=cuffia(s,{0:60,60:68,110:86,180:100},.012,13,41); P[:6,:,2]+=np.array([.030,.028,.022,.015,.008,.003])[:,None]; s.vesti('Berretta',P,fe,W_=testa_w(P)); e=P[-1]; p,f,u=tubo(e+[0,0,.010],.019,8,tappi=False,rip=6,schiaccia=1.5); s.capo('Pelliccia',p,f,u,capello('#6E5238',22,192,64,.24),W_=peso1('DEF-head',len(p)))
    p,f,u=tubo(np.array([e[0]+[0,-.022,.030],e[0]+[0,-.027,.030]]),np.array([.017,.012]),10); s.capo('Fermaglio',p,f,u,dipinto('#C09A4A',32,32,.08),W_=peso1('DEF-head',len(p)))
    lg,_=legno('#4E3420',seed=12); (T_,P),c,d=attrezzo_asta(s,'Idle_Staff_Loop',.16,9,.0135,lg,storta=.003,seme=6); L=tubi([T_],lg); ot=dipinto('#C09A4A',32,32,.08); p,f,u=tubo(np.array([P[-1]-d*.015,P[-1]+d*.0,P[-1]+d*.025,P[-1]+d*.045]),np.array([.014,.026,.026,.010]),10); L.append((p,f,u,ot)); s.rigido('Bastone',orienta(L),'DEF-hand.R',True); return s
def market_woman():
    s=Fig('market_woman','donna',14)
    s.liscia(.45,1.50,1.70); s.tinta('pelle','#C78E6A'); s.tinta('capelli','#6A4424',.95); s.tinta('camicia','#D2C6A8',.85); s.tinta('corpetto','#6E3E2A',1.); s.tinta('gonna','#8A6A34',1,fasce([(.345,.010,'#5A3A24'),(.375,.004,'#5A3A24')])); s.tinta('stivali','#4E3626'); s.iride('#5C6E46')
    s.volto([((0,-.13,1.572),(.028,.05,.036),(0,.014,.004),(1.05,.85,.80)),((.062,-.07,1.553),(.042,.06,.040),(.016,-.012,-.004),(1,1,1)),((.055,-.03,1.480),(.045,.06,.036),(.012,-.002,0),(1,1,1)),((0,-.09,1.478),(.05,.06,.035),(0,.0,.004),(1.05,1,1)),((0,-.13,1.522),(.034,.04,.014),(0,-.002,0),(1.08,1,1.1))])
    s.velo((.064,-.10,1.565),(.028,.05,.022),'#C8503A',.40); s.velo((0,-.14,1.568),(.016,.04,.012),'#C0543E',.25); s.velo((0,-.13,1.522),(.024,.04,.007),'#A84436',.25)
    s.corpo(busto=(.93,1.34,1.52),anche=(1.,1.30,1.42),braccia=(.94,1.55),mani=(.96,1.08),cosce=(.92,1.30),gambe=(.92,1.22),collo=(.78,1.45),testa=(.96,1.12,1.08),tutto=.97)
    li=tela('#D8CDB0',384,384,7,.05)[0]; li=orlo(li,12,.78,None,'b'); P,_=cuffia(s,{0:62,45:74,90:100,135:118,180:126},.012,16,49,orecchie=True); P[2:9,20:29,1]+=.012; s.vesti('Cuffia',P,li,W_=testa_w(P)); p,f,u=tubo(P[-1],.0075,6,tappi=False,rip=10,schiaccia=1.8); s.capo('Bordo',p,f,u,tela('#C0B48E',128,64,8)[0],W_=peso1('DEF-head',len(p)))
    gr=tela('#C9B88E',512,384,6,.05,2)[0]; yy,xx=np.mgrid[0:512,0:384]; gr[(xx//24)%4==0]=gr[(xx//24)%4==0]*.35+hexc('#3E5A6E')*.65; gr=orlo(gr,12,.74,None,'blr'); k=s.R['DEF-hips'][0][2]/.915; zv=1.035*k; fi=np.radians(np.linspace(-64,64,27)); P=cilindro(s,fi,zv,.44*k+.04*(fi/1.15)**2,.011,18,cade=True); s.vesti('Grembiule',P,gr,giro=False,W_=s.pesi_telo(P.reshape(-1,3),.0,.8)); f2=np.linspace(0,2*pi,49); B=cilindro(s,f2,zv+.004,zv-.004,.014,2)[0]; p,f,u=tubo(B,.0105,6,tappi=False,rip=8,schiaccia=1.7); s.capo('Laccio',p,f,u,tela('#3E5A6E',128,64,8)[0])
    fazzoletto_collo(s,'#A8452E','#D8C08A',20,30,26,.012,{0:50,40:42,90:32,180:30})
    vi,_=vimini('#A8854E',256,512,30,12); cc=np.array([0,-.375,.965*k]); L=cesto(cc,.200,.140,.15,vi); rg=RNG(6); im=[dipinto('#A83A28',64,64,.10,1),dipinto('#B8602C',64,64,.10,2),dipinto('#8E8A3A',64,64,.10,3)]; a=np.linspace(0,2*pi,11); 
    for i in range(20): r=.036; an=i*2.4; R_=np.sqrt((i%14+.5)/14); o_=cc+[.150*R_*np.cos(an),.095*R_*np.sin(an),.115+.040*(i>13)+rg.uniform(0,.012)]; t=np.linspace(.05,pi-.05,8); P=np.array([[o_+[r*np.sin(v)*np.cos(b),r*np.sin(v)*np.sin(b),r*.92*np.cos(v)-.008*np.exp(-(v/.5)**2)] for b in a] for v in t]); L.append((P.reshape(-1,3),griglia(11,8),quad_uv(11,8),im[i%3]))
    s.rigido('Cesta',orienta(L),'DEF-spine.003',True); return s
def dyer():
    s=Fig('dyer','donna',15)
    s.liscia(.70,1.50,1.71); s.tinta('pelle','#B47C56'); s.tinta('capelli','#2E211C',.95); s.tinta('camicia','#A9A890',.9); s.tinta('corpetto','#7A5A2E',1.); s.tinta('gonna','#3C4F6C',1,fasce([(.33,.014,'#24344E'),(.40,.004,'#A9A890')])); s.tinta('stivali','#3E2E24'); s.iride('#3E2C1E')
    s.volto([((0,-.13,1.572),(.026,.05,.036),(0,.008,.004),(.92,.92,.92)),((.062,-.07,1.553),(.036,.06,.034),(.006,-.008,.006),(1,1,1)),((.055,-.03,1.480),(.035,.06,.030),(.004,0,.002),(1,1,1)),((.044,-.09,1.609),(.034,.06,.034),(0,0,0),(1.12,1.0,1.10)),((0,-.13,1.522),(.03,.04,.012),(0,-.004,0),(1.0,1,1.35))])
    s.velo((.060,-.10,1.565),(.026,.05,.020),'#A84A34',.24); s.velo((0,-.13,1.522),(.024,.04,.007),'#8E3A30',.32)
    m,jj,ii,p=s.tex['corpo']; h=(abs(p[:,0])>.24)&(p[:,2]<1.02)&(p[:,2]>.70)&(s.Z['corpo'][jj,ii]==0); w=(sm(-p[h][:,2],-1.0,-.86)*.62)[:,None]; im=s.img['corpo']; l=im[jj[h],ii[h]].mean(1,keepdims=True)/110; im[jj[h],ii[h]]=im[jj[h],ii[h]]*(1-w)+hexc('#3A5490')*l*w       # mani blu d'indaco
    s.corpo(busto=(.97,1.12,1.14),anche=(1,1.12,1.14),braccia=(.98,1.20),mani=(.98,1.04),cosce=(.98,1.12),gambe=(.98,1.10),collo=(.90,1.20),testa=(.96,1.04,1.02),tutto=.975)
    k=s.R['DEF-hips'][0][2]/.915; gr=tela('#8E8C78',512,384,6,.06,7)[0]; y,x=np.mgrid[0:512,0:384]; rg=RNG(3)
    for _ in range(34): cx,cy,r=rg.uniform(20,364),512*rg.beta(2.6,1.3),rg.uniform(6,30); m_=np.exp(-((((x-cx+4*np.sin(y*.21+cx))**2+((y-cy)*.7+3*np.sin(x*.27+cy))**2)/r**2)**4))[...,None]*rg.uniform(.35,.8); gr=gr*(1-m_)+hexc(['#2F4676','#2F4676','#7A3A34'][int(rg.integers(3))])*m_
    gr=orlo(gr,12,.72,None,'blr'); pett=gr[:256]; zv=1.035*k; fi=np.radians(np.linspace(-66,66,27)); P=cilindro(s,fi,zv,.42*k+.04*(fi/1.15)**2,.011,18,cade=True); s.vesti('Grembiule',P,gr,giro=False,W_=s.pesi_telo(P.reshape(-1,3),.0,.8)); pettorina(s,pett,1.31*k,zv-.03,34,.014); f2=np.linspace(0,2*pi,49); B=cilindro(s,f2,zv+.004,zv-.004,.016,2)[0]; p,f,u=tubo(B,.0105,6,tappi=False,rip=8,schiaccia=1.7); s.capo('Laccio',p,f,u,tela('#8E8C78',128,64,8)[0])
    te=tela('#2F4676',384,384,8,.09,2)[0]; te=orlo(te,16,.72,'#B9AE86','b'); P,_=cuffia(s,{0:58,50:66,100:90,180:116},.008,14,49); P[:8,:,2]+=np.array([.040,.039,.036,.031,.025,.018,.011,.005])[:,None]; s.vesti('Turbante',P,te,W_=testa_w(P)); e=P[-1]
    for j,dz in enumerate((.0,.022)): p,f,u=tubo(e+(e-e.mean(0))*[.02*(2-j),.02*(2-j),0]+[0,0,.010+dz],.0165-.002*j,8,tappi=False,rip=7,schiaccia=1.3); s.capo('Giro',p,f,u,corda('#38528A' if j else '#2F4676',384,64,9)[0],W_=peso1('DEF-head',len(p)))
    ca=corda('#33251F',384,64,16)[0]; b=e[24]; C=spline([b+[0,-.012,.0],b+[.012,.030,-.05],b+[.030,.040,-.15],b+[.034,.030,-.27]],16); t=np.linspace(0,1,16); p,f,u=tubo(C,(.024*(1-.45*t))*(1+.16*np.sin(t*46)),9,rip=1); w=peso1('DEF-head',len(p)); v=s.pesi_vicini(p); g=np.clip((b[2]-.05-p[:,2])/.12,0,1)[:,None]; s.capo('Treccia',p,f,u,ca,W_=w*(1-g)+v*g); p,f,u=tubo(np.array([C[-1]+[0,0,.02],C[-1],C[-1]-[0,0,.02]]),np.array([.017,.019,.015]),8); s.capo('Nastro',p,f,u,te,W_=s.pesi_vicini(p))
    paletta(s,.62); return s
def farm_girl():
    s=Fig('farm_girl','pim',16)
    s.tinta('pelle','#C98E68'); s.tinta('capelli','#8A5A2C',1.); s.tinta('tunica','#A44A30',1.,fasce([(.60,.004,'#D8C08A')])); s.tinta('calzoni','#6A5236'); s.iride('#5A7EA0'); s.corpo(piedi=(1.,.86),testa=(.98,1.0,1.0),tutto=.96)
    rg=RNG(18); m,jj,ii,p=s.tex['testa']; q=np.nonzero((p[:,1]<-.12)&(p[:,2]>.93)&(p[:,2]<1.04)&(s.Z['testa'][jj,ii]==0))[0]; f=np.array([(sx*(.014+abs(rg.normal(0,.026))),.996+rg.normal(0,.008)) for sx in(-1,1) for _ in range(16)]); dd,k=cKDTree(f).query(p[q][:,[0,2]]); w=(np.clip((.0015-dd)/.0006,0,1)*.36)[:,None]; s.img['testa'][jj[q],ii[q]]=s.img['testa'][jj[q],ii[q]]*(1-w)+hexc('#8A4A22')*w
    s.velo((.085,-.15,.975),(.035,.05,.022),'#D0604A',.34); s.velo((0,-.21,.985),(.018,.04,.013),'#C85A40',.22)
    te=tela('#3E5A72',384,384,9,.08)[0]; yy,xx=np.mgrid[0:384,0:384]; k=(((xx+24)%64-32)**2+((yy+((xx+24)//64%2)*32)%64-32)**2)<36; te[k]=hexc('#D8C89A'); te=orlo(te,16,.75,'#D8C89A','b'); P,_=cuffia(s,{0:50,35:62,70:98,100:120,140:128,180:132},.006,19,57,liscio=(.8,1.0),orecchie=True); s.vesti('Fazzoletto',P,te,W_=testa_w(P)); b=P[-1]
    c0,h=testa_c(s); tr=corda('#8A5A2C',384,64,13)[0]; na=dipinto('#8E3A2A',32,32,.08)
    for sx in(-1,1):
        a=np.array([sx*abs(s.P[s.V[:,O('DEF-head')]>.6][:,0]).max()*.80,c0[1]+.02,c0[2]-.20*h]); C=spline([a+[0,0,.02],a+[sx*.016,.004,-.05],a+[sx*.012,-.006,-.12],a+[sx*.004,-.014,-.18]],14); t=np.linspace(0,1,14); p,f,u=tubo(C,.023*(1-.30*t)*(1+.18*np.sin(t*40)),9,rip=1); s.capo('Treccia',p,f,u,tr,W_=peso1('DEF-head',len(p))); p,f,u=tubo(np.array([C[-1]+[0,0,.012],C[-1],C[-1]-[0,0,.012]]),np.array([.019,.022,.019]),9); s.capo('Fiocco',p,f,u,na,W_=peso1('DEF-head',len(p))); p,f,u=tubo(np.array([C[-1]-[0,0,.008],C[-1]-[0,0,.030],C[-1]-[0,0,.050]]),np.array([.014,.020,.004]),8); s.capo('Punta',p,f,u,capello('#8A5A2C',4,64,64,.2),W_=peso1('DEF-head',len(p)))
    hz=s.R['DEF-hips'][0][2]; go=tela('#5E6E4E',384,512,8,.08,3)[0]; yy,xx=np.mgrid[0:384,0:512]; go[(yy>316)&(yy<326)]=hexc('#D8C08A'); go[(yy>338)&(yy<342)]=hexc('#D8C08A'); go=orlo(go,10,.72,None,'b'); fi=np.linspace(0,2*pi,57); P=cilindro(s,fi,hz+.045,hz-.27,.014,14,cade=True,liscio=(1,2)); r=np.linspace(0,1,14)[:,None]; c=np.stack([0*fi,asse(s,hz)+0*fi],-1); P[...,:2]=c+(P[...,:2]-c)*(1+.26*r[...,None]+.05*r[...,None]*np.sin(fi*10)[None,:,None]); s.vesti('Gonna',P,go,doppio=.005,W_=s.pesi_telo(P.reshape(-1,3),.34,.0))
    gr=tela('#D0C4A4',256,256,7,.05,8)[0]; gr=orlo(gr,12,.76,'#8E3A2A','blr'); g=np.radians(np.linspace(-40,40,17)); P2=np.stack([np.stack([np.interp((a%(2*pi)),fi,P[j,:,k]) for a in g],0) for j in range(12) for k in range(3)],0).reshape(12,3,17).transpose(0,2,1); o_=P2-np.stack([0*P2[...,0],0*P2[...,0]+asse(s,hz),P2[...,2]],-1); o_/=np.linalg.norm(o_,axis=2,keepdims=True); P2=P2+o_*.012; s.vesti('Grembiulino',P2,gr,giro=False,W_=s.pesi_telo(P2.reshape(-1,3),.34,.0)); return s
# ================= Cedar Deep
def sawyer():
    s=Fig('sawyer','uomo',17)
    s.tinta('pelle','#AE7650'); s.tinta('capelli','#3A281C',1.); s.tinta('camicia','#5E6B48',.95,quadri('#2C3426',.09,.5)); s.tinta('gilet','#6A4426',1.05); s.tinta('calzoni','#5A4A36'); s.tinta('cintura','#2C1C12'); s.tinta('stivali','#4A3322'); s.iride('#4E6E50'); s.rughe(RUGHE_U,.0010,.42)
    s.volto([((0,-.19,1.515),(.036,.06,.032),(.0,.0,.004),(1.05,1.05,1.0)),((.10,-.05,1.43),(.055,.08,.05),(.010,.0,0),(1,1,1)),((.055,-.12,1.60),(.05,.05,.03),(0,-.006,-.004),(1,1,1))]); s.velo((0,-.19,1.515),(.035,.05,.022),'#B04E36',.30); s.velo((.075,-.12,1.505),(.03,.05,.02),'#B0583C',.22)
    s.barba(.085,1.14,.014,1.442,1.36); s.baffo=1.482; barba_ciocche(s,34,1.464,1.436,'#432E20',.070,.024,18,.036); barba_ciocche(s,150,1.452,1.295,'#432E20',.085,.030,19,.105); baffi(s,'#4A3222',.080,.040)
    s.corpo(busto=(1.0,1.14,1.06),anche=(1.0,1.04,1.02),braccia=(1.02,1.14),mani=(1.,1.03),cosce=(1.02,1.06),gambe=(1.02,1.04),piedi=(1.,.88),testa=(.94,.95,.95),tutto=1.03)
    fazzoletto_collo(s,'#A8482E','#E0C88E')
    P,_=cuffia(s,{0:60,60:68,120:86,180:98},.006,6,49); e=P[-1]; fa=tela('#A8482E',256,64,8,.08)[0]; p,f,u=tubo(e,.007,7,tappi=False,rip=5,schiaccia=2.6); s.capo('Fascia',p,f,u,fa,W_=peso1('DEF-head',len(p))); sega(s); return s
def young_cutter():
    s=Fig('young_cutter','uomo',18)
    s.liscia(.90,1.585,1.69); s.tinta('pelle','#CB9672'); s.tinta('capelli','#7A4A26',1.); s.liscia(.85,1.36,1.60); rasa(s,1.555,.94); s.tinta('camicia','#B59A62',.9); s.tinta('gilet','#3F5640',1.05); s.tinta('calzoni','#5C4632'); s.tinta('cintura','#4A301C'); s.tinta('stivali','#54402C'); s.iride('#5E7A4A')
    s.volto([((0,-.19,1.51),(.038,.07,.036),(0,.030,.012),(.66,.78,.72)),((.09,-.05,1.43),(.055,.08,.05),(-.020,.006,.006),(1,1,1)),((.135,-.01,1.53),(.03,.05,.05),(.002,0,0),(.95,.98,.94)),((0,-.10,1.39),(.06,.06,.04),(0,.008,.016),(.92,1,1)),((.048,-.12,1.545),(.036,.05,.036),(0,-.002,0),(1.16,1,1.16))]); s.velo((0,-.17,1.52),(.03,.05,.02),'#CC6A50',.26); s.velo((.072,-.12,1.505),(.03,.05,.02),'#CC6A50',.30); s.barba(-.026,.88,-.012,1.440,1.37)
    s.corpo(busto=(.96,.74,.64),anche=(1.0,.80,.76),braccia=(1.03,.68),mani=(1.0,.82),cosce=(1.10,.80),gambe=(1.10,.80),piedi=(.95,.90),collo=(1.10,.76),testa=(.98,.94,.97),tutto=.985)
    im,_=maglia('#8E6A30',384,768,60,26); P,fi=cuffia(s,{0:66,60:74,110:94,180:108},.013,14,41); t=np.linspace(1,0,14)[:,None]**1.2; P[...,2]+=.022*t; P[...,1]+=.030*t; s.vesti('Berretto',P,im,W_=testa_w(P)); e=P[-1]; p,f,u=tubo(e+[0,0,.012],.0185,8,tappi=False,rip=6,schiaccia=1.5); s.capo('Risvolto',p,f,u,maglia('#6E4E26',256,96,8,30)[0],W_=peso1('DEF-head',len(p)))
    im,_=corda('#A5824E',512,64,30); bv=s.bvh(tronco(s,.62)); z=s.R['DEF-spine.002'][0][2]+.06
    for i in range(3): corda_corpo(s,.98+.03*i,z+.028*i,.012+.009*(i%2),.0115,im,f'Corda_{i}',bv=bv)
    ascia(s); return s
def old_cutter():
    s=Fig('old_cutter','uomo',19)
    s.tinta('pelle','#B8805E'); s.tinta('capelli','#B4AC9C',1.); s.tinta('camicia','#8A7A56',.9,quadri('#4E4632',.085,.45)); s.tinta('gilet','#54483A',1.); s.tinta('calzoni','#4E5648'); s.tinta('cintura','#3E2818'); s.tinta('stivali','#3E3024'); s.iride('#6A92A4')
    s.rughe(RUGHE_U+[((.076,1.560),(.088,1.571),(.095,1.577)),((.034,1.519),(.052,1.512),(.070,1.517)),((.020,1.617),(.045,1.622),(.070,1.614)),((.018,1.630),(.045,1.636),(.068,1.629)),((.052,1.488),(.066,1.500),(.074,1.515))],.0013,.58)
    s.volto([((0,-.19,1.51),(.040,.07,.038),(0,-.010,-.008),(1.20,1.12,1.12)),((.080,-.11,1.495),(.035,.06,.035),(-.004,.008,-.004),(1,1,1)),((.135,-.01,1.53),(.03,.05,.05),(.006,0,-.008),(1,1.15,1.30))]); s.velo((0,-.20,1.51),(.034,.05,.024),'#B0503E',.26); s.velo((.078,-.12,1.505),(.03,.05,.02),'#B8584A',.28)
    s.barba(.105,1.08,.020,1.445,1.36); s.baffo=1.480; barba_ciocche(s,34,1.462,1.436,'#B0A898',.08,.022,28,.034); barba_ciocche(s,170,1.452,1.27,'#B0A898',.095,.028,29,.098); baffi(s,'#BAB2A2',.092,.062,7,.019)
    mozza(s,('f_ring','f_pinky')); s.corpo(busto=(.94,.98,1.02),anche=(1.0,.98,1.02),braccia=(.98,.86),mani=(1.0,.92),cosce=(.96,.90),gambe=(.96,.88),piedi=(.98,.90),collo=(.95,.90),testa=(.97,.97,.98),tutto=.965); s.curva({'DEF-spine.002':6,'DEF-spine.003':9,'DEF-neck':4,'DEF-head':-15})
    im,_=maglia('#4A5A4A',384,768,56,24); P,fi=cuffia(s,{0:66,60:76,110:96,180:108},.013,14,41); t=np.linspace(1,0,14)[:,None]**1.4; P[...,2]+=.020*t; P[...,1]+=.025*t; s.vesti('Berretto',P,im,W_=testa_w(P)); e=P[-1]; p,f,u=tubo(e+[0,0,.012],.0195,8,tappi=False,rip=6,schiaccia=1.5); s.capo('Risvolto',p,f,u,maglia('#3A483C',256,96,8,30)[0],W_=peso1('DEF-head',len(p)))
    la=dipinto('#6A4E34',512,512,.14,4,5,12); fi=np.linspace(-pi*.90,pi*.90,45)+pi; P=mantello(s,interp_fi(fi,{0:46,40:38,90:29,180:28}),lembo(fi,.09,.20,.05),.022,fi,8,8,onde=.005); s.vesti('Mantella',P,la,giro=False,doppio=.008)
    rg=RNG(26); L=[]; N=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N*=np.sign((N*(P-P.mean((0,1)))).sum(2).mean()); ims=[capello(c,k,128,48,.22) for k,c in enumerate(('#6E5034','#5C422C','#80603E'))]
    for a in range(0,P.shape[0]):
        for b in range(0,44):
            u=rg.uniform(0,1); p0=P[a,b]*(1-u)+P[a,b+1]*u; n=N[a,b]; g=P[min(a+1,P.shape[0]-1),b]-P[max(a-1,0),b]; g/=np.linalg.norm(g)+1e-9; g=g+np.array([rg.normal(0,.16),rg.normal(0,.16),0]); g/=np.linalg.norm(g); l=.082*rg.uniform(.8,1.2); C=[p0-g*l*.2-n*.001,p0+n*.010+g*l*.15,p0+g*l*.5+n*.012,p0+g*l*.85+n*.007,p0+g*l+n*.002]; pp,ff,uu=ciocca(np.array(C),.034,.010,n,4); fn=np.cross(pp[ff[:,1]]-pp[ff[:,0]],pp[ff[:,2]]-pp[ff[:,0]]).sum(0)@n; L.append(pezzo('l',pp,ff if fn>0 else ff[:,::-1],uu*.9+.05,ims[int(rg.integers(3))]))
    for q in [unisci('Pelo',[l for l in L if l['img'] is i]) for i in ims]: q['W']=s.pesi_vicini(q['P']); s.pz.append(q)
    # coltellino nella destra, bastoncino nella sinistra
    lg,_=legno('#5A3C22',seed=14); fe=dipinto('#A0A2A0',32,64,.07); c,_=presa(s); d=verticale(s,'Idle_Staff_Loop'); d/=np.linalg.norm(d); x=avanti_mano(s,d); n=np.cross(x,d); L=[(*tubo(np.array([c-d*.055,c,c+d*.050]),np.array([.011,.013,.011]),8),lg)]; t=np.linspace(0,1,7); w=.012*np.sqrt(np.clip(1-t**2.2,.01,1)); b=c+d*.048; P=np.array([[b+d*.10*k+x*q,b+d*.10*k+n*.0018,b+d*.10*k-x*q*.6,b+d*.10*k-n*.0018,b+d*.10*k+x*q] for k,q in zip(t,w)]).reshape(-1,3); L.append((P,griglia(5,7),quad_uv(5,7),fe)); s.rigido('Coltello',orienta(L),'DEF-hand.R',True)
    lg2,_=legno('#C09A62',seed=15); c,_=presa(s,'L'); k=verticale(s,'Idle_Torch_Loop','L'); k/=np.linalg.norm(k); s.rigido('Legnetto',orienta([(*tubo(np.array([c-k*.09,c,c+k*.09,c+k*.17]),np.array([.011,.012,.011,.005]),7),lg2)]),'DEF-hand.L',True); return s
def camp_cook():
    s=Fig('camp_cook','donna',20)
    s.liscia(.40,1.50,1.70); s.tinta('pelle','#BE8460'); s.tinta('capelli','#7A3E22',.95); s.tinta('camicia','#8E5A3A',.9,quadri('#5A3424',.085,.45)); s.tinta('corpetto','#3E4E38',1.); s.tinta('gonna','#5A4634',1,fasce([(.35,.012,'#3E4E38')])); s.tinta('stivali','#3A2A20'); s.iride('#5A7A5A'); s.rughe(RUGHE_D,.0009,.30)
    s.volto([((0,-.13,1.572),(.028,.05,.036),(0,.004,-.004),(1.12,1.0,1.0)),((.062,-.07,1.553),(.036,.06,.034),(.008,-.006,0),(1,1,1)),((.055,-.03,1.480),(.040,.06,.034),(.012,0,-.004),(1,1,1)),((0,-.09,1.478),(.05,.06,.035),(0,-.006,-.002),(1.08,1,1))]); s.velo((.062,-.10,1.568),(.028,.05,.022),'#C2543A',.36); s.velo((0,-.14,1.565),(.018,.04,.014),'#C04E38',.30)
    s.corpo(busto=(.96,1.24,1.34),anche=(1,1.20,1.28),braccia=(.97,1.46),mani=(.98,1.10),cosce=(.96,1.20),gambe=(.96,1.20),collo=(.84,1.34),testa=(.96,1.08,1.05),tutto=1.0)
    te=tela('#5A7048',384,384,8,.08,2)[0]; te=orlo(te,14,.75,'#D8C08A','b'); P,_=cuffia(s,{0:60,45:70,90:94,135:114,180:122},.009,15,49,orecchie=True); s.vesti('Fazzoletto',P,te,W_=testa_w(P)); b=P[-1][24]
    for sx in(-1,1): C=spline([b+[0,.004,.01],b+[sx*.03,.028,-.02],b+[sx*.050,.030,-.09]],7); p,f,u=ciocca(C,.055,.010,(0,1,0),5); s.capo('Nodo',np.r_[p,p-[0,.003,0]],np.r_[f,f[:,::-1]+len(p)],np.r_[u,u],te,W_=peso1('DEF-head',2*len(p)))
    k=s.R['DEF-hips'][0][2]/.915; gr=tela('#B9A67E',512,384,6,.06,9)[0]; y,x=np.mgrid[0:512,0:384]; rg=RNG(5)
    for _ in range(16): cx,cy,r=rg.uniform(40,344),rg.uniform(60,430),rg.uniform(5,20); m_=np.exp(-(((x-cx)**2+(y-cy)**2)/r**2))[...,None]*rg.uniform(.2,.5); gr=gr*(1-m_)+hexc('#6A3A20')*m_
    gr=orlo(gr,12,.74,None,'blr'); zv=1.035*k; fi=np.radians(np.linspace(-66,66,27)); P=cilindro(s,fi,zv,.46*k+.04*(fi/1.15)**2,.011,18,cade=True); s.vesti('Grembiule',P,gr,giro=False,W_=s.pesi_telo(P.reshape(-1,3),.0,.8)); f2=np.linspace(0,2*pi,49); B=cilindro(s,f2,zv+.004,zv-.004,.014,2)[0]; p,f,u=tubo(B,.0105,6,tappi=False,rip=8,schiaccia=1.7); s.capo('Laccio',p,f,u,tela('#A08E68',128,64,8)[0])
    fi=np.linspace(-pi*.93,pi*.93,45)+pi; sc=maglia('#7E6A4A',512,512,46,42)[0]; sc=orlo(sc,24,.8,None,'b'); P=mantello(s,interp_fi(fi,{0:50,40:40,90:32,180:30}),lembo(fi,.09,.17,.10),.020,fi,9,8,onde=.004); s.vesti('Scialle',P,sc,giro=False,doppio=.006); paletta(s,.74,'#7A5A38',mestolo=True); return s
# ================= stesso modello, altro volto e altri vestiti: cambiano solo le tinte (nome: figura di partenza, tinte, tinte dei capi)
CAMBI=dict(
 cartwright=('woodcutter',dict(pelle='#B07A54',capelli='#2E241E',camicia='#46607A',gilet='#6E4E2E',calzoni='#5E5240',cintura='#2E1D12',stivali='#4A3626'),'#5A4028',{'#4C5E3E':'#A8833E','#3F5034':'#8E6A2E','#5A3A22':'#7A5632','#6E3218':'#332821','#743619':'#382C24','#2E2A24':'#2C4258'}),
 spinner=('net_mender',dict(pelle='#BC845E',capelli='#33261E',camicia='#C9BFA6',corpetto='#7A5A30',gonna='#56683E',stivali='#4E3626'),'#4A6A5A',{'#C9A24C':'#C8BC9C','#7A3826':'#4A5C74','#8E4A3A':'#A8853C','#3E6072':'#8E3A2A'}),
 farm_boy=('pim',dict(pelle='#C08058',capelli='#3E2C20',tunica='#B08A3E',calzoni='#4A5A4A'),'#5A4028',{}),
 hauler=('boatman',dict(pelle='#C08A66',capelli='#8E5E2E',camicia='#7E3E2E',gilet='#46523A',calzoni='#6A5A44',cintura='#3A2416',stivali='#4A3422'),'#5E7E9A',{'#B08A54':'#8E7A54'}),
 herb_gatherer=('basket_elder',dict(pelle='#A87650',capelli='#8A8074',camicia='#8E7A5A',corpetto='#5A3A28',gonna='#6A4632',stivali='#33261C'),'#4E3A26',{'#5F4A56':'#7E4A30','#6B5560':'#44583C','#93703E':'#7A5C36','#6E7A46':'#4E6A3A','#A9A06A':'#B0502E'}))
def cambio(n):
    """rifa' la figura con altre tinte: stessa geometria, quindi in gioco si riusa il suo .glb"""
    da,T,iri,H=CAMBI[n]; t0,i0,h0=Fig.tinta,Fig.iride,A.hexc; import parti
    def tinta(s,z,col=None,k=1.,disegno=None,tav=True): return t0(s,z,T.get(z,col),k,disegno,tav)
    hx=lambda c:h0(H.get(c,c)); Fig.tinta=tinta; Fig.iride=lambda s,c:i0(s,iri)
    import figure as M; vecchi=[(m,m.hexc) for m in(parti,M,A)]
    for m,_ in vecchi: m.hexc=hx
    try:
        s=getattr(A,da)()
        if da in('pim','boatman'): i0(s,iri)
    finally:
        Fig.tinta,Fig.iride=t0,i0
        for m,h in vecchi: m.hexc=h
    occhi=[q for q in s.pz if 'Occhio' in q['nome']]
    if da in('pim','boatman'): occhi[1]['img']=occhi[0]['img']      # Pim e il barcaiolo hanno una sola immagine per i due occhi: stessa tavola, stesse UV
    s.nome=n; return s
NUOVI=['smith','headman','market_woman','dyer','farm_girl','sawyer','young_cutter','old_cutter','camp_cook']
if __name__=='__main__':
    for n in sys.argv[1:]: (cambio(n) if n in CAMBI else globals()[n]()).salva()
