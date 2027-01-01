"""Contorno del gomito: a riposo senza scalino fra braccio e avambraccio, piegato con la punta tonda. Usato da 07_correzioni.py"""
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import griddata
from ossa import G,J0,u
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def riposo(V,braccio,mi,sigma=.024):
    """Raggio del braccio attorno al suo asse, lisciato lungo l'asse da 8 cm sopra a 9 cm sotto il gomito. Ritorna lo spostamento di tutti i punti."""
    S,E,P=G['spalla'],G['gomito'],G['polso'];q=np.linspace(-.16,.16,321)
    asse=np.where(q[:,None]<0,E+q[:,None]*u(E-S),E+q[:,None]*u(P-E));asse=gf(asse,25,axis=0,mode='nearest');tan=np.gradient(asse,axis=0);tan/=np.linalg.norm(tan,axis=1)[:,None]
    i=np.where((braccio>.5)&(V[:,0]>0)&(np.linalg.norm(V-E,axis=1)<.17))[0];X=V[i]
    k=((X[:,None]-asse[None])**2).sum(2).argmin(1);s=q[k];r=X-asse[k];a=J0['gomito_avanti'];a=a-tan[k]*(tan[k]@a)[:,None];a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(tan[k],a)
    th=np.arctan2((r*b).sum(1),(r*a).sum(1));R=np.linalg.norm(r,axis=1);m=72;ct=(np.arange(m)+.5)/m*2*np.pi-np.pi;gs=np.arange(-.15,.1501,.002)
    p=np.concatenate([np.c_[s,(th+o)*.04] for o in(-2*np.pi,0,2*np.pi)]);g=np.stack(np.meshgrid(gs,ct*.04,indexing='ij'),-1);M=griddata(p,np.tile(R,3),g,method='linear');M=np.where(np.isfinite(M),M,griddata(p,np.tile(R,3),g,method='nearest'))
    lp=lambda x:gf(x,sigma/.002,axis=0,mode='nearest');L=lp(M);L=2*L-lp(L);D=gf(L-M,1.,axis=1,mode='wrap')
    D*=(1-.45*np.clip(-np.cos(ct),0,1)**2)[None]                      # dietro, l'osso del gomito si deve ancora vedere
    D*=(ls((gs+.085)/.04)*(1-ls((gs-.055)/.04)))[:,None]
    from scipy.ndimage import map_coordinates as mc
    d=mc(D,[(s-gs[0])/.002,(th+np.pi)/(2*np.pi)*m-.5],order=1,mode='grid-wrap');o=np.zeros_like(V);o[i]=r/np.maximum(R,1e-6)[:,None]*d[:,None]
    de=V[:,0]<0;o[de]=o[mi[de]]*[-1,1,1];print('gomito a riposo, ritocco mm min/max',(d.min()*1000).round(1),(d.max()*1000).round(1));return o
def tonda(y,E,o,lat,forza,s0=-.045,p=2.0):
    """y: pelle nella posa piegata; o: verso la punta; lat: asse del gomito. La larghezza segue un arco invece di chiudersi a cuneo."""
    s,t=(y-E)@o,(y-E)@lat;v=np.linalg.norm(y-E,axis=1)<.085;z=np.arange(s0,s[v].max(),.002);lo,hi=[],[]
    for a in z:k=v&(np.abs(s-a)<.003);lo.append(t[k].min() if k.any() else np.nan);hi.append(t[k].max() if k.any() else np.nan)
    lo,hi=np.array(lo),np.array(hi);ok=np.isfinite(lo);z,lo,hi=z[ok],gf(lo[ok],1.5,mode='nearest'),gf(hi[ok],1.5,mode='nearest');c=(lo[0]+hi[0])/2;f=np.clip((z-s0)/(s[v].max()+.0015-s0),0,1);arco=(1-f**p)**(1/p)
    k=s>s0;q=np.interp(s,z,lo),np.interp(s,z,hi);ar=np.interp(s,z,arco);A=c+(lo[0]-c)*ar,c+(hi[0]-c)*ar
    w=forza*ls((s-s0)/.012)*(1-ls((np.linalg.norm(y-E,axis=1)-.07)/.03));x=(t-q[0])/np.maximum(q[1]-q[0],.004);n=A[0]+x*(A[1]-A[0]);d=np.clip(n-t,-.009,.009)*w*k
    print('  punta: semilarghezze mm prima',np.round((hi-lo)[::4]*500).astype(int).tolist(),'arco',np.round((hi[0]-lo[0])*arco[::4]*500).astype(int).tolist());return y+d[:,None]*lat
