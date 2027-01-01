"""Braccio anatomico: ogni muscolo e' un'ellisse che cambia lungo il braccio, a braccio teso e pollice avanti (la posa di 1-corpo.png).
Quote in mm dal gomito (negative verso la spalla); D = davanti (piega del gomito), E = esterno."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
# quota: (D, E, raggio D, raggio E)
M={
'fascia':{-320:(0,2,35,31),-262:(1,2,35,30),-210:(1,1,38,29),-150:(1,1,40,28),-100:(1,1,35,26),-60:(1,0,31,29),-25:(1,0,28,31),10:(2,0,27,32),45:(3,0,27,31),80:(3,0,25,26),120:(2,0,22,20),160:(2,0,21,15),200:(1,0,22,13),262:(1,0,23,12)},
'omero':{-300:(0,0,16,16),-130:(0,0,16,20),-90:(0,0,16,24),-58:(0,0,15,27),-30:(0,-.5,16,28.5),-12:(2,-1,18,29),4:(3,-1,17,27),16:(3,-1,12,20)},
'bicipite':{-262:(16,-8,14,15),-225:(23,-8,19,22),-180:(28,-6,23,28),-135:(31,-4,25,30),-95:(31,-3,23,28),-60:(28,-2,17,22),-32:(23,-1,11,14),-8:(20,-1,8,8),14:(15,0,5,6)},
'brachiale':{-140:(8,14,9,10),-105:(11,14,15,17),-70:(14,11,19,22),-38:(15,7,19,25),-8:(13,2,19,22),14:(9,0,15,16),34:(4,0,9,9)},
'tric_lungo':{-262:(-20,-14,15,15),-225:(-25,-13,19,19),-185:(-27,-12,22,20),-145:(-27,-12,22,20),-110:(-25,-13,18,18),-75:(-20,-14,13,15),-45:(-14,-14,10,13)},
'tric_laterale':{-235:(-17,17,13,12),-200:(-22,18,18,17),-160:(-24,17,20,18),-125:(-23,16,17,16),-90:(-18,15,12,13),-60:(-14,14,9,11)},
'tric_tendine':{-150:(-26,0,13,18),-110:(-25,0,12,20),-70:(-22,0,11,19),-40:(-21,-1,9,17),-18:(-20,-2,8,13)},
'deltoide':{-300:(0,14,46,40),-262:(0,19,44,34),-225:(1,24,35,25),-190:(3,27,25,18),-160:(5,27,16,13),-135:(6,23,10,9)},
'epi_mediale':{-48:(-3,-24,6,5),-19:(-4,-28,10,7),6:(-3,-25,7,6)},
'epi_laterale':{-28:(-2,24,5,5),-13:(-3,28,8,7),2:(-3,26,6,5)},
'olecrano':{-26:(-19,-3,4,7),-14:(-20,-3,9,11),0:(-20,-3,10.5,11.5),18:(-20,-3,10,10.5),40:(-20,-3,9,9)},
'ulna':{20:(-20,-3,9,9),80:(-21,-3,8,8),140:(-21,-2,7.5,7),200:(-22,0,7,7),232:(-23,2,8,8),250:(-22,2,7,7)},
'radio':{14:(6,13,9,9),80:(10,12,8,8),150:(13,6,9,8),205:(14,2,13,10),235:(14,1,17,11),250:(14,0,17,11)},
'brachioradiale':{-88:(5,27,5,5),-60:(8,28,11,9),-30:(14,29,16,13),0:(20,28,19,15),30:(24,24,20,15),60:(26,18,19,14),92:(26,12,15,12),125:(25,7,9,9),160:(25,4,6,7),205:(24,2,5,6),240:(26,1,4,6)},
'estens_radiali':{-45:(-1,28,6,5),-15:(0,31,12,10),20:(3,31,17,12),55:(5,27,18,12.5),90:(8,21,14,11),125:(10,16,9,9),170:(11,13,7,6.5),240:(9,12,8,5)},
'estensori':{-16:(-6,26,6,6),15:(-9,26,12,11),50:(-11,23,15,12.5),90:(-11,20,14,12),130:(-10,17,11,10),170:(-9,14,9,7.5),240:(-8,12,9,5)},
'anconeo':{-8:(-14,18,6,7),15:(-18,13,8,10),38:(-20,8,6,8),55:(-20,5,4,5)},
'flessori':{-24:(0,-26,7,6),5:(6,-26,15,12),35:(9,-24,21,15),65:(9,-21,23,16),100:(9,-17,21,15),135:(8,-14,17,13),170:(6,-12,14,10.5),205:(4,-11,13,9),245:(3,-11,14,8)},
'fless_ulnare':{-4:(-10,-23,8,8),30:(-12,-22,12,12),70:(-13,-18,13,13),110:(-14,-13,11,11),150:(-14,-10,8.5,9),195:(-14,-8,7,7.5),245:(-14,-7,7,7)},
}
PELLE=3.0; FUSIONE=6.0; SFUMA=26.0
T=np.arange(-300,256,3.0); NA=96; A=np.arange(NA)*2*np.pi/NA   # A=0 davanti, 90 esterno
def centro(t):
    return np.stack([np.interp(t,[-300,-150,-60,0,60,235],[0,1,1,3,2,0]),np.interp(t,[-300,-150,0,60,235],[2,0,0,1,0])],-1)
def raggi(M=M,pelle=PELLE,k=FUSIONE,liscio=(2.2,1.5)):
    C=centro(T); R=np.linspace(6,76,71); d=np.stack([np.cos(A),np.sin(A)],1)
    P=C[:,None,None]+R[None,None,:,None]*d[None,:,None]   # t,a,r,2
    campi=[]
    for nome,m in M.items():
        q=np.array(sorted(m)); v=PchipInterpolator(q,np.array([m[x] for x in q],float),axis=0)(np.clip(T,q[0],q[-1]))
        fuori=np.maximum(q[0]-T,T-q[-1]).clip(0)   # le punte finiscono tonde
        b=v[:,None,None,2:]; z=(P-v[:,None,None,:2])/b; n=np.linalg.norm(z,axis=-1); n2=np.linalg.norm(z/b,axis=-1)
        punta=np.minimum(T-q[0],q[-1]-T) if nome not in('omero','ulna','radio') else np.full(len(T),99.)
        x=np.clip(1-punta/SFUMA,0,None); campi.append(n*(n-1)/np.maximum(n2,1e-6)+(9*x**2)[:,None,None]+.8*fuori[:,None,None])
    S=np.array(campi); s=-k*np.log(np.exp(-np.clip(S,-60,200)/k).sum(0))+ k*.35-pelle
    dentro=s<0; i=len(R)-1-dentro[:,:,::-1].argmax(2); i=np.minimum(i,len(R)-2)
    a=np.take_along_axis(s,i[...,None],2)[...,0]; b=np.take_along_axis(s,i[...,None]+1,2)[...,0]
    r=R[i]+(R[1]-R[0])*a/(a-b); r=gaussian_filter(r,liscio,mode=('nearest','wrap')); return r+.8*(r-gaussian_filter(r,(5,6),mode=('nearest','wrap')))
GIRO=np.array([(-300,305),(-240,306),(-190,309),(-145,308),(-100,290),(-62,270),(-30,262),(0,266),(28,275),(52,274),(88,251),(120,223),(150,198),(180,179),(205,169),(262,167)],float)
def tara(r):
    "porta ogni quota alla circonferenza voluta"
    c=circ(r); k=np.array([PchipInterpolator(*GIRO.T)(t)/c[int(t)][0] for t in T]); return r*gaussian_filter(k,3)[:,None]
def punti(r): 
    C=centro(T); return np.c_[np.repeat(T,NA),(C[:,None]+r[...,None]*np.stack([np.cos(A),np.sin(A)],1)).reshape(-1,2)]  # t,D,E
def facce(n=None):
    n=n or len(T); i,k=np.meshgrid(np.arange(n-1),np.arange(NA),indexing='ij'); i,k=i.ravel(),k.ravel(); k2=(k+1)%NA
    a,b,c,d=i*NA+k,i*NA+k2,(i+1)*NA+k2,(i+1)*NA+k; return np.r_[np.c_[a,b,c],np.c_[a,c,d]]
def circ(r):
    from scipy.spatial import ConvexHull
    o={}
    C=centro(T)
    for i,t in enumerate(T):
        q=C[i]+r[i][:,None]*np.stack([np.cos(A),np.sin(A)],1); o[int(t)]=(ConvexHull(q).area,np.ptp(q[:,0]),np.ptp(q[:,1]),-q[:,0].min(),q[:,0].max())
    return o
if __name__=='__main__':
    import rend
    r=tara(raggi()); c=circ(r)
    for t in range(-240,250,30): print(t,np.round(c[t]).astype(int))
    for t in (-12,-18,45): print(t,np.round(c[t]).astype(int))
    P=punti(r)/1000; P=np.c_[P[:,2],P[:,1],-P[:,0]]   # E,D,su
    s=rend.scena(480); rend.maglia(P,facce()[:,::-1],rend.mat((.5,.42,.37))); f=[]
    for i,v in enumerate(((0,1,0),(1,0,0),(0,-1,0),(-1,0,0),(.7,.7,0),(.7,-.7,0),(-.7,-.7,0),(-.7,.7,0))): rend.foto(s,(0,0,.02),v,(0,0,1),.58,f'/tmp/w/s{i}.png'); f.append(f'/tmp/w/s{i}.png')
    rend.griglia([f[:4],f[4:]],['davanti fuori dietro dentro',''],'sc.png')
